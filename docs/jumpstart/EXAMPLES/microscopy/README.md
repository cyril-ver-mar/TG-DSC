# Microscopy / TEM imaging examples (optional)

Use when deploy checklist **G3 = microscopy / imaging / simulation** and/or **G4 = scientific plots**.

Reference app that shaped these patterns: **TEM Analyser**  
(`TEM_imaging repo`, v1.0.3+).

Copy ideas into a new project only when the user locks the relevant checklist items.

## What this pack covers

| Topic | Doc | Reference files (TEM Analyser) |
|-------|-----|--------------------------------|
| **3D Plotly viewer** — atoms, hull, TEM texture drape, payload limits | [`3d_plotly_patterns.md`](3d_plotly_patterns.md) | `src/ui/components/particle_viewer.py`, `src/core/tem_texture_projection.py` |
| **Simulation** — ASE build + abTEM run, preview-then-save | [`simulation_patterns.md`](simulation_patterns.md) | `src/services/tem_simulator.py`, `pages/4_Simulate.py` |
| **Image analysis** — rays, multiscan, contrast cache, territories | [`image_analysis_patterns.md`](image_analysis_patterns.md) | `src/core/multiscan_region.py`, `src/core/multiscan_territory.py` |
| **Page map** | [`pages_map.example.md`](pages_map.example.md) | `app.py`, `pages/` |

## Suggested stack extras

| Topic | Hint |
|-------|------|
| Python | **3.11** (abTEM / ASE / hyperspy ecosystem) |
| 2D plots | **Plotly** (`go.Scatter`, `go.Image`, shared `legend_below_layout`) |
| 3D plots | **Plotly only** — `Scatter3d`, `Mesh3d`, `Cone` (no PyVista/Three.js in reference app) |
| Simulation | **ASE** (structures) + **abTEM** (multislice HRTEM, CPU) |
| Real data | **hyperspy** / **rosettasciio** for `.dm4` import |
| Geometry | **Shapely** for region/territory polygons |
| Storage | Filesystem **projects** (no SQLite v1): `catalog.json`, per-image `.npz`, analyses |
| i18n | RU default + EN toggle — same playbook as `07_i18n.md` |
| Long jobs | Soft cancel + progress log — playbook `04` (multiscan, contrast, expand) |

## Architecture (validated by TEM Analyser)

```
pages/ + app.py          # nav, SESSION_DEFAULTS
src/ui/components/       # Plotly viewers, annotator, contrast cache UI
src/services/            # tem_simulator, dm4_loader, lattice_analysis, multiscan_*
src/db/                  # projects_fs, contrast_cache_store, multiscan_store
src/core/                # lattice, multiphase_ray, multiscan, polyhedra, projection
src/utils/               # cancel, logging, paths
```

**Import rule:** UI → services → db → core → utils. No Streamlit in core.

## Cross-playbook links

- Plot UX (retain zoom, preview ≠ apply, tables not JSON): [`../../TASK_PLAYBOOKS/11_scientific_plots_ux.md`](../../TASK_PLAYBOOKS/11_scientific_plots_ux.md)
- Long jobs: [`../../TASK_PLAYBOOKS/04_long_jobs_soft_cancel.md`](../../TASK_PLAYBOOKS/04_long_jobs_soft_cancel.md)
- Files vs SQLite: checklist **D1** — TEM uses **files-only** projects (alternative to playbook 05)
- Session state: [`../../TASK_PLAYBOOKS/01_multipage_session_state.md`](../../TASK_PLAYBOOKS/01_multipage_session_state.md)

## Checklist quick map (TEM Analyser answers)

| ID | Choice |
|----|--------|
| G3 | HRTEM / microscopy |
| G4 | yes — profiles, angular plots, region maps |
| C4 | yes — multiscan/contrast/expand |
| C5 | yes — RU/EN |
| C6 | yes — playbook 11 |
| D1 | files / projects (not SQLite) |

## Skills (personal, on your machine)

No dedicated “microscopy” skill yet — reuse:

- `streamlit-chemistry-app` → layering habits (rename mentally to imaging app)
- `clarify-algorithm` → before lattice / multiscan / territory algorithms
- `capture-project-decisions` → lock ray algorithm, merge tolerances, contrast params
- `standalone-distribution` / playbook 13 → when shipping installers

## Do / don’t (microscopy extras)

**Do**

- [ ] Separate **3D preview** (fast ASE build) from **abTEM run** (slow)  
- [ ] **Preview simulation → checkbox → save** (never auto-overwrite catalog)  
- [ ] Downsample for display; keep full-res arrays for analysis (`display_preview`, `preview.py`)  
- [ ] **Fingerprint** preprocessing (contrast) and reuse on scan if user applied preview  
- [ ] Log merge/unmerge stats when regions overlap (Δd, Δθ mod 180°) for threshold tuning  
- [ ] Cap Plotly 3D payload (`maxMessageSize`, mesh `max_side`, quality slider)  

**Don’t**

- [ ] Put abTEM or Shapely loops in Streamlit pages  
- [ ] Auto-run heavy analysis on every widget change — use explicit buttons  
- [ ] Send full-resolution Plotly meshes to the browser without budgeting  
