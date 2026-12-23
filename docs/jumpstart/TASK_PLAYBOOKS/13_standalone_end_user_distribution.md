# Playbook 13 — Standalone end-user distribution (bootstrap + Release zip)

Use when end users must **not** clone the developer repository. They receive **one installer file** (or a small set); it downloads the latest **Release zip** from GitHub and runs `install` + `run` inside a clean app folder.

Reference implementations:

| Project | Bootstrap | Build scripts |
|---------|-----------|---------------|
| XPS-Deconv | `standalone_version/install_xps_deconv.*` | `scripts/build_standalone.py` |
| Virtual Screening | `standalone_version/install_virtual_screening.*` | same pattern |

Ask via `DEPLOY_CHECKLIST` **I3 / I5**. Requires **public** GitHub repo (or token) for unauthenticated Release downloads — see playbook 12.

---

## Goals

1. **Developer repo** — full tree (tests, Cursor rules, docs, playbooks) **or lean source** (runtime + tests only — see playbook 14).  
2. **Release zip** — runtime app only (`standalone/<AppDir>/` → `dist/<App>-standalone-{VERSION}.zip`).  
3. **Bootstrap** — `standalone_version/install_<slug>.*` downloads zip, unpacks, preserves `data/` / `venv/` / `SECRETS` on update.  
4. **No AI fingerprint** in shipped text (see personal skill `standalone-distribution`).

### Lean source variant (recommended for public GitHub)

Do **not** commit `standalone/<AppDir>/` to the default branch. Build locally, attach zip to Releases only. Gitignore `standalone/`, `.cursor/`, relocated `docs/jumpstart/`.

→ **`TASK_PLAYBOOKS/14_lean_github_and_in_app_updates.md`**

---

## Layout (after setup)

```text
<dev-repo>/
  VERSION, CHANGELOG.md
  install.sh, install.bat, run.sh, run.bat    # inside app after bootstrap too
  scripts/build_standalone.py
  scripts/pack_standalone_release.py
  standalone_version/
    README.md
    install_<slug>.sh
    install_<slug>.bat
    install_<slug>.ps1
  standalone/<AppDir>/     # gitignored — build output
  dist/                      # gitignored — zip for Releases
```

---

## Step 1 — Configure names (lock in DECISIONS)

| Setting | Example | Used in |
|---------|---------|---------|
| App display name | Virtual Screening | README, Release title |
| App folder / zip root | `Virtual-Screening` | zip internal path, bootstrap unpack |
| Zip file prefix | `Virtual-Screening-standalone` | `dist/Virtual-Screening-standalone-1.0.0.zip` |
| GitHub repo | `cyril-ver-mar/virtual-screening` | bootstrap API, `GITHUB_REPO.example` |
| Env override | `VIRTUAL_SCREENING_GITHUB_REPO` | bootstrap scripts |
| Bootstrap script base | `install_virtual_screening` | filenames in `standalone_version/` |

**Slug rule:** folder and zip names use **hyphens**, no spaces (Windows-safe).

---

## Step 2 — `scripts/build_standalone.py`

Copy `TEMPLATES/scripts/build_standalone.py.template` → `scripts/build_standalone.py` and set the `CONFIG` block:

- `APP_DIR_NAME`, `COPY_TREES`, `COPY_FILES`, `RUNTIME_DATA_DIRS`
- User-facing `USER_README` and `USER_GUIDE` (install/run only — no architecture essays)

Run:

```bash
python scripts/build_standalone.py
```

Verify: no `tests/`, `.cursor/`, `Legacy/`, absolute `/Users/` paths.

Add to `.gitignore`:

```gitignore
standalone/<AppDir>/
dist/
# Lean source (playbook 14):
.cursor/
docs/jumpstart/
```

---

## Step 3 — `scripts/pack_standalone_release.py`

Copy `TEMPLATES/scripts/pack_standalone_release.py.template` → `scripts/pack_standalone_release.py`, set `APP_DIR_NAME` and `ZIP_BASENAME`.

```bash
python scripts/pack_standalone_release.py
# → dist/<App>-standalone-{VERSION}.zip
```

---

## Step 4 — Bootstrap (`standalone_version/`)

Copy `TEMPLATES/standalone_version/` → project `standalone_version/` and follow **`BOOTSTRAP_REPLACE.md`** (replace repo id, app dir name, zip keywords, env var, raw GitHub URL for `.ps1` download).

Test locally:

```bash
chmod +x standalone_version/install_<slug>.sh
./standalone_version/install_<slug>.sh
```

---

## Step 5 — Release ritual (with zip asset)

After playbook 12 version bump:

```bash
python scripts/build_standalone.py
python scripts/pack_standalone_release.py
git add … && git commit && git push origin master
git tag -a vX.Y.Z -m "<App> X.Y.Z" && git push origin vX.Y.Z
gh release create vX.Y.Z --title "<App> X.Y.Z" --notes "…"
gh release upload vX.Y.Z dist/<App>-standalone-X.Y.Z.zip --clobber
```

Bootstrap **requires** a `.zip` asset on the latest Release (name should contain `standalone` and app slug).

---

## What end users receive

| Platform | Ship these files only |
|----------|------------------------|
| macOS / Linux | `install_<slug>.sh` |
| Windows | `install_<slug>.bat` + `install_<slug>.ps1` (keep together) |

User flow: bootstrap → `cd <AppDir>` → `install` → `run` → http://localhost:8501

---

## Agent checklist

```text
- [ ] CONFIG filled in build + pack scripts
- [ ] Bootstrap scripts point at correct owner/name
- [ ] standalone/ and dist/ gitignored
- [ ] Release zip attached to tag
- [ ] standalone_version/README.md documents user steps
- [ ] DECISIONS.md records distribution model
- [ ] No tests / AI kits in zip (scan build output)
```

---

## Optional later

- In-app update check (`GITHUB_REPO` file + Releases API) — see XPS / **Quanta** `src/utils/github_updates.py` + playbook **14** (preserve `SECRETS` on merge)
- Private repo: bootstrap needs token (not covered in v1 template; prefer public Releases)
