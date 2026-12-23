# Playbook 14 — Lean GitHub source + in-app updates

Use when the app ships **standalone zips on GitHub Releases** and may **update itself** from those assets (Settings → Check for updates).

Reference: **Quanta** (`cyril-ver-mar/quanta`) — lean source from 1.0.23+, in-app updater hardened in 1.0.24.

Ask via `DEPLOY_CHECKLIST` **I6 / I7**.

---

## Goals

1. **GitHub repo** = developer source only (small, one truth for `src/`).  
2. **Release zip** = end-user runnable tree (built locally, attached to Releases — **not** committed to default branch).  
3. **In-app update** merges zip over install folder **without** wiping secrets, data, or venv.

---

## Lean GitHub source

### Track in git

- `app.py`, `pages/`, `src/`, `tests/`, install/run scripts  
- `scripts/build_standalone.py`, `VERSION`, `CHANGELOG.md`, user-facing `docs/`  
- `SECRETS.example` (never real `SECRETS`)

### Gitignore (do not commit)

```gitignore
standalone/
standalone_version/          # optional — prefer bootstrap outside repo or release-only
docs/jumpstart/          # if kit was copied into project during bootstrap
.cursor/
data/
exports/
venv/
Sources/                     # local PDFs / scratch inputs
```

### Release ritual

```bash
python scripts/build_standalone.py
# zip standalone/<AppDir>/ → attach to gh release create
```

Document in `docs/DECISIONS.md`: *lean source on GitHub; distributables via Releases only.*

**Why:** Duplicating `standalone/<App>/` in git doubles maintenance and confuses “which folder is the app?”

---

## In-app update merge (`apply_standalone_zip`)

Pattern (services layer, not Streamlit pages):

1. Extract zip → find folder with `app.py` + `VERSION`.  
2. For each **top-level** item in the zip app root:  
   - If name is in **preserve set** → skip entirely.  
   - Else delete existing top-level file/dir → copy from zip.  
3. **Never** wipe the whole install directory.

### Default preserve set (customize per project)

```python
PRESERVE_TOP_LEVEL = frozenset({
    "data",
    "exports",
    "venv",
    ".venv",
    ".git",
    "SECRETS",      # app-root secrets file (see playbook 06)
    ".env",
    "__pycache__",
    ".pytest_cache",
})
```

### Case-insensitive matching (Windows)

Compare preserve names with `.lower()`. A zip entry `secrets` must **not** replace local `SECRETS`.

### Backup / restore critical files

Before merge, read bytes of `SECRETS` / `.env` if present. After merge, write back if missing or changed.

### UI after update

- Clear version / secrets caches.  
- If `SECRETS` missing → warn with path to `SECRETS.example`.  
- Tell user to **restart** the app (Streamlit reload may not pick up all file changes).

**Why:** Quanta 1.0.23 update path could delete `SECRETS` on Windows standalone installs.

### Update-check error UX (Settings)

When the app calls GitHub Releases API from Settings:

- Return **typed** failures from the service layer (`network`, `ssl`, `http_status`, `parse`, …) — not bare `Exception` strings in UI.  
- Show a **dismissible** `st.warning` / banner with a short user message + optional detail expander.  
- Do not fail silently; do not block the rest of Settings.

Reference: XPS-Deconv `src/services/update_check.py` (1.0.7).

---

## Post-update user actions (science apps)

When update changes **parsers** or **curation** logic:

- Show **Re-analyze / Re-curate** on Results (or equivalent) — old `summary.json` may be stale or empty.  
- For workflow jobs: **Restart** core-hole steps if input generator logic changed (e.g. Guess=Alter pairs).

---

## Agent checklist

```text
- [ ] standalone/ and kit paths in .gitignore
- [ ] build_standalone.py does not say "commit standalone to git"
- [ ] Updater preserve list includes data/, venv/, SECRETS
- [ ] Case-insensitive preserve + backup/restore for SECRETS
- [ ] Test: apply zip with fake secrets entry; local SECRETS unchanged
- [ ] Release attaches zip; bootstrap/fetch prefers Release asset over source archive
- [ ] DECISIONS.md records lean-source model
```

---

## Related

- Playbook 12 — semver, tags, `gh release create`  
- Playbook 13 — bootstrap installers + zip layout  
- Playbook 06 — where `SECRETS` lives  
- `EXAMPLES/chemistry/gaussian_dscf_xps.md` — log parsing + Results curation
