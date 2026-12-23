# GitHub CLI — чтобы агент и терминал могли `git push`

Подключения GitHub только внутри Cursor недостаточно для `git push` из терминала/агента.

## macOS (один раз)
```bash
brew install gh
gh auth login      # GitHub.com → HTTPS → Yes (git credentials) → Login with a web browser
gh auth setup-git
gh auth status
```

## Windows (один раз)
Установить Git for Windows, затем:
```bat
winget install --id GitHub.cli
gh auth login
gh auth setup-git
gh auth status
```

Нужно: «Logged in to github.com as <user>», токен действителен, HTTPS, scope `repo`.
Токен недействителен / просит логин: `gh auth refresh -h github.com` или `gh auth logout && gh auth login && gh auth setup-git`.

## Первый push
```bash
cd /path/to/repo
git remote add origin https://github.com/<owner>/<name>.git
git push -u origin HEAD
git push origin --tags
```
Windows: те же команды в PowerShell/Git Bash, пути с пробелами в кавычках.

## Версии (коротко)
Правка `VERSION` → `CHANGELOG.md` → коммит → тег `vX.Y.Z` → `git push` + `git push origin vX.Y.Z` → при желании `gh release create`. Подробно: профиль `streamlit-app`, плейбук 12.

Не хранить в ките: токены, дампы keyring, приватные SSH-ключи — только процедуру.
