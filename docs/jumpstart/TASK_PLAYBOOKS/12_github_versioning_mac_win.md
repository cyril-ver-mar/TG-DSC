# Playbook 12 — GitHub push + version handling (macOS & Windows)

Use after local `git init` when the user wants a **remote GitHub repo**, **semver tags**, and Cursor able to `git push` / create Releases.

Related: `AI-agent-bootstrap/GITHUB_CLI_SETUP.md` (machine-level `gh` login).  
Ask via `DEPLOY_CHECKLIST` **A5 / F5 / I1–I4**.

---

## Goals

1. Terminal + Cursor agent can **push** to GitHub (not only “Connect GitHub” in the Cursor UI)  
2. Clear **VERSION** → tag → CHANGELOG → Release workflow on **macOS and Windows**  
3. Never commit secrets / `venv/` / runtime `data/`

---

## 1. One-time: GitHub CLI on the machine (Option A)

Connecting GitHub inside Cursor ≠ `git push` credentials. Install **GitHub CLI** (`gh`).

### macOS

```bash
brew install gh
gh auth login
# GitHub.com → HTTPS → Yes (git credentials) → Login with a web browser
gh auth setup-git
gh auth status
```

### Windows

1. Install Git for Windows if missing: https://git-scm.com/download/win  
2. Install GitHub CLI:
   - `winget install --id GitHub.cli`  
   - or download: https://cli.github.com/  
3. Open **PowerShell** or **cmd**:

```bat
gh auth login
rem GitHub.com → HTTPS → Yes → Login with a web browser
gh auth setup-git
gh auth status
```

### Confirm

```bash
gh auth status
```

Expect: logged in, **token valid**, protocol **https**, scopes include **`repo`**.

If “token in keyring is invalid”:

```bash
gh auth refresh -h github.com
# or: gh auth logout && gh auth login && gh auth setup-git
```

---

## 2. Create / link a GitHub repository

### A. Empty repo on github.com

1. github.com → **New repository**  
2. Name = product slug (e.g. `XPS_deconv`)  
3. **Public** (needed for unauthenticated release downloads / bootstrapper) or Private + token  
4. **Do not** add README / .gitignore / license if the local project already has commits (avoids divergent histories)

`owner/name` = URL path, e.g. `cyril-ver-mar/XPS_deconv`.

### B. Point local git at origin

**macOS / Linux / Git Bash / PowerShell:**

```bash
cd /path/to/project
git remote remove origin 2>/dev/null
git remote add origin https://github.com/<owner>/<name>.git
git remote -v
git branch -M master
# or: git branch -M main
git push -u origin HEAD
git push origin --tags
```

Windows tip: run the same commands in **Git Bash** or PowerShell after `gh auth setup-git`.

### C. First push checklist

| Check | Command |
|-------|---------|
| Auth works | `gh auth status` |
| Remote set | `git remote -v` |
| Clean or intentional commit | `git status` |
| Upstream | `git push -u origin master` (or `main`) |

---

## 3. Version handling (semver)

Lock in `docs/DECISIONS.md` when the user says yes to F5 / I1.

| Piece | Rule |
|-------|------|
| Source of truth | Root file `VERSION` — one line, e.g. `1.0.5` |
| Git tag | `v` + same number (`v1.0.5`) — annotated tag preferred |
| Human history | Root `CHANGELOG.md` (Keep a Changelog style) |
| Code helper (optional) | `src/utils/version.py` → `get_version()` reading `VERSION` |
| UI | Settings / sidebar caption shows version |
| Bump | **PATCH** fixes/polish; **MINOR** features; **MAJOR** breaking |
| Agent | Bump only when the user asks (“commit as 1.0.5”) |

### Release ritual (agent + human)

1. Update `VERSION`  
2. Move notes from Unreleased → `## [X.Y.Z] — YYYY-MM-DD` in `CHANGELOG.md`  
3. Sync standalone / dist if the project ships them  
4. Commit: `Release <App> X.Y.Z`  
5. Tag: `git tag -a vX.Y.Z -m "<App> X.Y.Z"`  
6. Push: `git push origin <branch>` and `git push origin vX.Y.Z`  
7. Optional GitHub Release + assets:

```bash
gh release create vX.Y.Z \
  --title "<App> X.Y.Z" \
  --notes-file - \
  path/to/asset.zip
```

(paste changelog section as notes)

### Standalone / bootstrapper projects

If end users get **one installer file** (not the dev repo):

→ Full steps: **`TASK_PLAYBOOKS/13_standalone_end_user_distribution.md`**

Summary:

- Build: `scripts/build_standalone.py` → `standalone/<AppDir>/`
- Zip: `scripts/pack_standalone_release.py` → `dist/<App>-standalone-X.Y.Z.zip`
- Ship: `standalone_version/install_<slug>.sh` / `.bat` + `.ps1`
- Attach zip to each GitHub Release; bootstrap downloads latest via API
- Templates: `TEMPLATES/scripts/*.template`, `TEMPLATES/standalone_version/`
- Env override examples: `XPS_DECONV_GITHUB_REPO`, `VIRTUAL_SCREENING_GITHUB_REPO`

---

## 4. What the agent must / must not do

**Do**

- Use `gh` + `git push` after auth works  
- Ask before first push / force push / rewriting published tags  
- Keep `VERSION`, tags, and CHANGELOG aligned  
- Document `owner/name` in DECISIONS  

**Don’t**

- Commit PATs, `.streamlit/secrets.toml`, `venv/`, bulky `data/`  
- Assume Cursor UI “GitHub connected” means push works  
- Use `$HOME` as the git root  
- `git push --force` to `main`/`master` unless the user explicitly asks  

---

## 5. Windows vs macOS quick map

| Task | macOS | Windows |
|------|--------|---------|
| Install `gh` | `brew install gh` | `winget install --id GitHub.cli` |
| Shell | Terminal / zsh | PowerShell, cmd, or Git Bash |
| Auth | `gh auth login` (browser) | same |
| Push | `git push -u origin master` | same (after `gh auth setup-git`) |
| Path style | `/Users/.../project` | `D:\Programing\project` — quote paths with spaces |

---

## 6. Paste-ready chat for a new repo

See kit file: **`PROMPTS/SETUP_GITHUB_REPO_CHAT.md`** (GitHub + semver only) or **`PROMPTS/SETUP_GITHUB_AND_STANDALONE_CHAT.md`** (includes bootstrap + Release zip).
