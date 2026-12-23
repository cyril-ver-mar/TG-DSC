# Page map example — TEM Analyser

Reference: `TEM_imaging/app.py` + `pages/`.

## Navigation (8 pages)

| Page file | User label (EN) | Layer role |
|-----------|-----------------|------------|
| `pages/1_Projects.py` | Projects | Import DM4, pick active project/image, catalog table |
| `pages/4_Simulate.py` | Simulate | 3D particle preview + abTEM run + save to project |
| `pages/2_Annotate.py` | Annotate | Click origin + draw particle outline polygon |
| `pages/3_Analyze.py` | Analyze | Ray lattice analysis, profiles, library match |
| `pages/7_Profile_Scan.py` | Profile Scan | Grid scan along profiles |
| `pages/10_Multiphase.py` | Multiphase | Single-point ray analysis (periodicity tuning) |
| `pages/11_Multiscan.py` | Multiscan | Grid multiscan → region map + expand |
| `pages/12_Multiscan_Territory.py` | Multiscan · territories | Ray-territory rectangles + ⊥ expand |

## Session keys (entrypoint pattern)

Initialize in `app.py` `SESSION_DEFAULTS` before pages load:

- `active_project_id`, `active_image_id`
- `annotation_*`, `analysis_*` (cleared on image switch)
- `multiscan_*`, `mst_*` (territory prefix)
- `test_tem_texture` (optional global HRTEM for 3D hull wrap)
- `ui_language` (RU default)

## Workflow order (typical user)

```text
Projects → import DM4 or pick simulation
    → Annotate (origin + outline)
    → Analyze (rays, d-spacings, library)
    → Multiphase / Multiscan (optional bulk mapping)
Simulate → 3D preview → run abTEM → save as new catalog image
```

## Implemented but not in nav (v1)

Core + services + UI exist; add pages when product scope expands:

- Full-image phase search — `phase_search.py`, `phase_search_service.py`
- Guided phase search — `guided_phase_search.py`

## UI components per concern

| Concern | Component module |
|---------|------------------|
| 3D particle | `particle_viewer.py` |
| 2D annotation | `image_annotator.py` |
| Analysis plots | `analysis_views.py` |
| Multiscan | `multiscan_views.py` + `contrast_cache_ui.py` |
| Territory multiscan | `multiscan_territory_views.py` |
| Sim overlays on 2D | `sim_overlays.py` |
| Shared plot layout | `plot_layout.py` |
| Long jobs | `cancellable_job.py` |
