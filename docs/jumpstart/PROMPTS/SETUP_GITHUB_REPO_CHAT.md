# Chat prompt — set up GitHub repo + versioning (copy into a new Cursor chat)

For **standalone bootstrap + Release zip**, use instead: **`PROMPTS/SETUP_GITHUB_AND_STANDALONE_CHAT.md`**

Copy everything below the line for GitHub + semver only.

---

```text
You are working in this project’s root (confirm the path first; never use $HOME as the git root).

Goal: set up GitHub remote + semver versioning so you (the agent) can commit, tag, push, and optionally create GitHub Releases on both macOS and Windows workflows.

Follow the kit playbook if present:
- docs/jumpstart/TASK_PLAYBOOKS/12_github_versioning_mac_win.md
- or the kit playbook `TASK_PLAYBOOKS/12_github_versioning_mac_win.md` (docs/jumpstart/)

Do this in order:

1) Diagnose
- Run: git status, git remote -v, git branch -vv, gh auth status (if gh exists)
- Tell me what is missing (no remote, no auth, no VERSION, etc.)

2) Machine auth (if push will fail)
- Prefer GitHub CLI Option A:
  - macOS: brew install gh → gh auth login → HTTPS → browser → gh auth setup-git
  - Windows: winget install GitHub.cli → same gh auth login flow in PowerShell
- Do NOT invent tokens. Ask me to complete browser login if needed, then re-check gh auth status.

3) GitHub repository
- Ask me for owner/name (or help me create one with: gh repo create)
- Prefer an empty remote (no README) if this repo already has commits
- Set: git remote add origin https://github.com/<owner>/<name>.git
- Push current branch with -u; push tags if any

4) Version handling (if not already locked)
- Add root VERSION (one line semver)
- Add CHANGELOG.md
- Optional: src/utils/version.py reading VERSION; show in Settings/sidebar
- Record in docs/DECISIONS.md:
  VERSION file + tag vX.Y.Z + CHANGELOG; PATCH/MINOR/MAJOR rules
- Only bump version when I explicitly ask (e.g. “commit as 1.0.5”)

5) Release ritual when I ask to release
- Bump VERSION + CHANGELOG
- Commit message like: Release <App> X.Y.Z
- Annotated tag vX.Y.Z
- git push + git push origin vX.Y.Z
- Optional: gh release create with notes + assets (standalone zip if playbook 13 is enabled)

6) Safety
- Never commit venv/, secrets, or bulky data/
- Never force-push main/master unless I explicitly request it
- Connecting GitHub in the Cursor UI alone is not enough — gh/git credentials must work in Terminal

Start by confirming the project path and reporting git/gh status, then ask only the missing questions (owner/name, public vs private, master vs main).
```
