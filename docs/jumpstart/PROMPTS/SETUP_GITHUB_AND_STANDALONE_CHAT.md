# Chat prompt — GitHub + semver + standalone distribution

Copy everything below the line into a Cursor chat when the app is ready to publish.

---

```text
You are in this project’s root (confirm path; never use $HOME as git root).

Goal: GitHub remote + VERSION/CHANGELOG/tags/Releases + optional standalone zip for end users (bootstrap installers).

Read kit playbooks (if present under docs/jumpstart/ or pasted jumpstart kit):
- TASK_PLAYBOOKS/12_github_versioning_mac_win.md
- TASK_PLAYBOOKS/13_standalone_end_user_distribution.md
- PROMPTS/SETUP_GITHUB_AND_STANDALONE_CHAT.md (this file)

Phase A — Diagnose
- git status, git remote -v, git branch -vv, gh auth status
- Report gaps: remote, auth, VERSION, CHANGELOG, build scripts, bootstrap

Phase B — Ask me (only if missing)
- GitHub owner/name, public vs private, default branch (master/main)
- First semver (e.g. 1.0.0)
- End-user model:
  (1) standalone bootstrap + Release zip only  [recommended for desktop apps]
  (2) clone dev repo + install.sh only
  (3) both
- App folder name for zip (hyphens, e.g. My-App)
- Bootstrap script prefix (e.g. install_my_app)

Phase C — GitHub CLI auth (if push fails)
- macOS: brew install gh → gh auth login → gh auth setup-git
- Windows: winget install GitHub.cli → same
- Never invent tokens; I complete browser login

Phase D — Version files
- Root VERSION, CHANGELOG.md, src/utils/version.py (template in kit)
- Show version in Settings/sidebar if applicable
- Record rules in docs/DECISIONS.md
- Bump only when I explicitly ask

Phase E — GitHub repo
- gh repo create (empty, no README if commits exist) or link existing remote
- git push -u origin <branch>; push tags

Phase F — Standalone (if I chose bootstrap model)
- scripts/build_standalone.py from TEMPLATES/scripts/build_standalone.py.template
- scripts/pack_standalone_release.py from pack template
- standalone_version/ bootstrap scripts (see BOOTSTRAP_REPLACE.md)
- .gitignore: standalone/<AppDir>/, dist/
- Developer README: maintainer build steps; end-user README in standalone_version/

Phase G — Release
- python scripts/build_standalone.py && python scripts/pack_standalone_release.py
- Commit: Release <App> X.Y.Z
- git tag -a vX.Y.Z; git push; gh release create
- gh release upload vX.Y.Z dist/*-standalone-X.Y.Z.zip --clobber

Safety: no venv/secrets/data in git; no force-push master unless I ask.

Start with diagnose + Phase B questions.
```
