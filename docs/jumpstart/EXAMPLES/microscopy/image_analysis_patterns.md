# Image analysis patterns — TEM Analyser

Reference: `src/core/lattice_analysis.py`, `multiphase_ray.py`, `multiscan_region.py`, `multiscan_territory.py`.

## Analysis pipeline overview

```text
Import image (DM4 or simulation)
    → Annotate: origin + particle outline polygon
    → Analyze: rays 0–360°, profiles, primary spacing, preferred angles, FCC library match
    → (optional) Multiphase point-ray / Profile scan / Multiscan / Territory multiscan
```

All heavy logic in **L2 core**; pages call **L4 services**; Plotly in **L5 components**.

## v1 lattice analysis (Analyze page)

| Step | Module | Idea |
|------|--------|------|
| Clip to polygon | `geometry.py` | Rays from origin, intersect outline |
| Profiles | `profiles.py` | Raw intensity vs distance (Å) |
| Peaks | smoothing + prominence + min distance | First N maxima from origin → primary spacing |
| Angular plot | `angular.py` | Angle vs spacing; circular smooth for extrema |
| Library | `library_search.py` | Match to FCC {111,200,220,311} |

**UX:** downsampled overview + ray inspector; metrics in dataframes; column `?` help — playbook 11.

## Multiphase ray engine

`multiphase_ray.py` — shared by Multiphase, Multiscan, Territory:

- `analyze_point_ray()` — periodicity, plane, d, θ
- `extend_point_ray()` — extend until periodicity vanishes (territory)
- Periodicity strictness slider → peak-picking params

## Multiscan (region map)

**Stage 1:** grid seeds → point-ray → cluster compatible rays (d, plane, θ mod 180°) → region polygons

**Stage 2:** expand from region edges (optional)

Key modules:

- `multiscan_region.py` — adaptive local contrast, grid, clustering, `enhance_scan_contrast_adaptive()`
- `multiscan_service.py` — orchestration
- `multiscan_views.py` — contrast preview, explicit Run buttons, progress + log

### Adaptive contrast (not global stretch)

- Gaussian-smoothed local gain where white–black span is weak
- Highlight compression near white; anchor percentiles (lo 1%, hi 99.5%)
- **Preview ≠ scan:** Apply contrast button → fingerprint → scan reuses cached frame if match

Persistence:

- `contrast_cache_store.py` — `{image_id}_contrast.npz` + JSON fingerprint under project
- `contrast_cache_ui.py` — shared L5 component (Multiscan + Territory)

## Multiscan · territories

Alternative zoning algorithm (`multiscan_territory.py`):

1. Extended rays → rectangle strip along ray (Shapely)
2. Overlap resolve: **merge if compatible**, else clip + diagnostics
3. Perpendicular expansion from maxima (`TerritoryExpandRunner` — batched for Streamlit reruns)

**Merge tolerances:** `d_match_tol_A`, `angle_match_tol_deg` (θ compared mod 180° — N° and N+180° equivalent)

**Diagnostics when overlaps do not merge:**

- Log: merged / clipped / remaining overlaps
- UI scatter: Δd vs Δθ for rejected pairs + reason (`plane`, `d_tol`, `angle_tol`, `probe_*`)
- Use plot to tune thresholds

## Long jobs pattern (playbook 04)

Used on Multiscan contrast, stage 1/2 scan, territory expand:

- `begin_job` / `end_job` / `cancel_token`
- Progress bar + append-only step log (not auto-run on widget change)
- `TerritoryExpandRunner` — partial results across reruns (`max_work` probes per batch)

## Display performance

- `display_preview()` / `preview.py` — downsample for Plotly `go.Image`
- Full-resolution arrays stay in session/disk for analysis
- `uirevision` on multiphase plots to retain zoom on toggle

## Filesystem vs session

| Data | Where |
|------|-------|
| Active image array | Session + `.npz` on disk |
| Contrast cache | Per-image NPZ under project |
| Multiscan results | Session (+ optional store pattern) |
| Annotations | JSON per image |

## Checklist for new imaging analysis

1. **clarify-algorithm** — inputs, outputs, edge cases (non-periodic, overlapping regions)
2. Lock in `DECISIONS.md`: angular step, library tolerance, merge tolerances
3. C6 / playbook 11: tables, collapsed logs, preview/apply for preprocessing
4. C4 if grid scan > ~20s
5. Copy `contrast_cache_ui` pattern if any expensive preprocessing repeats in downstream stages
