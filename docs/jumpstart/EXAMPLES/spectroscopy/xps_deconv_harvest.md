# XPS-Deconv — patterns worth copying (spectroscopy)

Harvested from **XPS-Deconv 1.0.7** (`cyril-ver-mar/XPS_deconv`).  
General plot UX lives in playbook **11**; this file is **domain + product** detail.

## When to read

Deploy checklist **G4** = yes, and the app handles **1D binding-energy spectra**, baseline subtraction, and peak fitting.

## Workflow the reference app encodes

```text
Import VGD → project with many spectra → pick active
  → region crop → baseline (Preview ≠ Apply) → deconvolution
  → fit sequence compare → sessions/export
```

## Multi-spectrum state (critical)

| Event | Must happen |
|-------|-------------|
| User sets another spectrum active | Clear `baseline` / `corrected` / `fit_*` / `preview_*` from session |
| Reload entry from disk | Restore last fit **only** if array lengths match new BE axis |
| Draw overlays | Drop series where `len(y) != len(be)` |

Without this, baseline/fit curves from spectrum A appear on spectrum B until the user re-applies processing.

## Plot & export (1.0.7)

- **Style tab:** fonts, axis titles, colors, grid, element BE bands, optional compact Y ticks (default off).  
- **Export tab:** PNG/JPEG/TIFF via matplotlib — **not** Kaleido (Chrome crash class on some installs).  
- **Peak labels:** optional BE at component maximum; decimal digits user-set.  
- **i18n:** trace legend + default axis names follow sidebar language (`t("trace_*")`, `plot_default_x/y`).

## Runtime deps

- Single `RUNTIME_DEPS` list in `src/utils/deps_check.py`.  
- `run.sh` / `launch.py` `--ensure`: pip install missing packages; **uninstall** obsolete names when export engine changes (e.g. drop kaleido).  
- Update-check failures: typed errors (network / SSL / HTTP) → dismissible banner, not silent failure.

## What stays in the product repo (not the kit)

- Specific BE presets (C1s, Ag3d, 4d metals, …)  
- Thermo VGD parser field layout  
- Default peak library numbers  
- GitHub repo id (`GITHUB_REPO` file)

## Reference paths (developer clone)

```text
src/ui/components/spectrum_viewer.py
src/ui/components/plots.py
src/ui/components/plot_settings.py
src/ui/components/plot_export.py
src/ui/project_state.py
src/utils/deps_check.py
src/utils/i18n.py
tests/test_plot_export.py
```
