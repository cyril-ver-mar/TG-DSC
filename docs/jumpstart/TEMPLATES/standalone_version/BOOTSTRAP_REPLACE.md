# Bootstrap installer — replace before shipping

When copying `TEMPLATES/standalone_version/` into your project, replace **every** occurrence:

| Placeholder | Example (Virtual Screening) | Example (XPS-Deconv) |
|-------------|----------------------------|----------------------|
| `{{GITHUB_REPO}}` | `cyril-ver-mar/virtual-screening` | `cyril-ver-mar/XPS_deconv` |
| `{{ENV_REPO_VAR}}` | `VIRTUAL_SCREENING_GITHUB_REPO` | `XPS_DECONV_GITHUB_REPO` |
| `{{APP_DIR_NAME}}` | `Virtual-Screening` | `XPS-Deconv` |
| `{{APP_TITLE}}` | `Virtual Screening` | `XPS-Deconv` |
| `{{ZIP_KEYWORD_1}}` | `standalone` | `standalone` |
| `{{ZIP_KEYWORD_2}}` | `virtual-screening` | `xps-deconv` |
| `{{BOOTSTRAP_PREFIX}}` | `install_virtual_screening` | `install_xps_deconv` |
| `{{RAW_PS1_URL}}` | `https://raw.githubusercontent.com/owner/repo/master/standalone_version/install_virtual_screening.ps1` | same pattern |

Files to customize:

- `install_bootstrap.sh.template` → `install_<slug>.sh`
- `install_bootstrap.bat.template` → `install_<slug>.bat`
- `install_bootstrap.ps1.template` → `install_<slug>.ps1`
- `README.template.md` → `README.md`

**Fast path:** copy working scripts from an existing project (Virtual Screening or XPS-deconvolutor) and search-replace the table above.

Test: run bootstrap against a Release that already has `*-standalone-*.zip` attached.
