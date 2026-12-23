# Task playbooks index

Ask the user (DEPLOY_CHECKLIST) before implementing each.

| File | Topic |
|------|--------|
| `01_multipage_session_state.md` | Pages + session_state |
| `02_five_layer_architecture.md` | Layering |
| `03_widget_pending_keys.md` | Streamlit widget state |
| `04_long_jobs_soft_cancel.md` | Long jobs |
| `05_sqlite_and_backups.md` | Persistence |
| `06_secrets_and_local_data.md` | Secrets (always clarify) |
| `07_i18n.md` | Translations |
| `08_testing.md` | pytest |
| `09_polish_pipeline.md` | Phased polish |
| `10_packaging_deferred.md` | Scripts-first shipping |
| `11_scientific_plots_ux.md` | Spectra/plots: retain view, preview/apply, ❔ helpers |
| `12_github_versioning_mac_win.md` | GitHub CLI push + VERSION/tags/CHANGELOG/Releases (macOS & Windows) |
| `13_standalone_end_user_distribution.md` | Bootstrap installers + Release zip (end users never clone dev repo) |
| `14_lean_github_and_in_app_updates.md` | Lean GitHub source (no standalone/ in git) + in-app update preserving SECRETS/data/venv |

**Domain examples:** `EXAMPLES/chemistry/`, `EXAMPLES/microscopy/` (TEM Analyser), `EXAMPLES/spectroscopy/` → playbook 11.
