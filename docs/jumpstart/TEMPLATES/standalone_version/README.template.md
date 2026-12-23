# {{APP_TITLE}} — one-file installer (bootstrap)

Share **only** these files with end users:

| File | Platform |
|------|----------|
| `{{BOOTSTRAP_PREFIX}}.sh` | macOS / Linux |
| `{{BOOTSTRAP_PREFIX}}.bat` + `{{BOOTSTRAP_PREFIX}}.ps1` | Windows |

## What it does

1. Warning + type `YES`
2. Pick install folder
3. Download latest GitHub Release zip (`*-standalone-*.zip`)
4. Unpack to `{{APP_DIR_NAME}}/` (keeps `data/`, `exports/`, `venv/` on re-run)
5. User runs `install` + `run` inside that folder

Repo: `{{GITHUB_REPO}}` (override: env `{{ENV_REPO_VAR}}`).

## macOS / Linux

```bash
chmod +x {{BOOTSTRAP_PREFIX}}.sh
./{{BOOTSTRAP_PREFIX}}.sh
cd {{APP_DIR_NAME}}
./install.sh
./run.sh
```

## Windows

```bat
{{BOOTSTRAP_PREFIX}}.bat
cd {{APP_DIR_NAME}}
install.bat
run.bat
```

Browser: http://localhost:8501

## Maintainer

Each Release: attach `dist/<App>-standalone-{VERSION}.zip` from `build_standalone.py` + `pack_standalone_release.py`.

See playbook 13 in the jumpstart kit.
