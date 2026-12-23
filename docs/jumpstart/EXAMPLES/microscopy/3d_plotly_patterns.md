# 3D Plotly patterns — TEM Analyser

Reference: `src/ui/components/particle_viewer.py`, `src/core/tem_texture_projection.py`, `src/core/polyhedra.py`.

## Goal

Interactive **3D nanoparticle preview** on the Simulate page:

- Space-fill atoms (`go.Scatter3d`)
- Convex hull + fitted ideal polyhedron (`go.Mesh3d`)
- Green TEM support table plane
- Optional **HRTEM image draped** on upward-facing hull facets
- Optional atomistic polymer film (display-capped)
- Lab RGB axes + beam cone (−z)

**Library choice:** Plotly only — keeps one viz stack with 2D analysis plots.

## Layer split

| Layer | Responsibility |
|-------|----------------|
| **L2 core** | Hull mesh, ideal polyhedron fit, orthographic TEM projection onto facets, vertex intensity |
| **L5 UI** | Assemble traces, quality slider, `@st.cache_data` for polymer subsample |

Never import Streamlit in core.

## Payload budgeting (critical)

Plotly sends figure JSON to the browser. Large `Mesh3d` + texture vertices exceed Streamlit default message size.

**Patterns that worked:**

1. **`.streamlit/config.toml`**
   ```toml
   [server]
   maxMessageSize = 250   # MB; default 200 is tight for textured meshes
   ```

2. **Display ≠ compute**
   - Build texture on full hull in core
   - Downsample mesh for Plotly (`DEFAULT_MAX_SIDE_3D ≈ 160`, user quality slider 0–100%)

3. **`safe_max_side_3d()`** — derive max edge length from atom count / quality

4. **Polymer atoms** — compute full placement in core; cap display to ~2500 atoms in UI

5. **`aspectmode="cube"`** — toggling table/TEM plane must not squash the particle

## TEM texture on hull

Flow:

1. User runs simulation **or** loads a saved “test TEM” wrap image (`data/test_tem_texture.npz`)
2. `build_polyhedron_tem_mesh()` — project 2D HRTEM intensities onto upward hull triangles
3. `downsample_tem_for_3d()` before adding to figure
4. Untextured facets use flat fill mesh (`build_untextured_fill_mesh`)

Sidecar persistence: `test_tem_store.py` + hydrate on app start → 3D wrap works without re-simulating.

## Trace cheat sheet

| Visual | Plotly type | Notes |
|--------|-------------|-------|
| Atoms | `Scatter3d` mode=`markers` | Element colors, size by covalent radius |
| Hull / polyhedron / table | `Mesh3d` | `opacity` ~0.3–0.85, `flatshading` |
| Textured hull | `Mesh3d` + `intensity` per vertex | From projected TEM gray values |
| Axes | `Scatter3d` lines + `Cone` tips | Hover off |
| Beam | `Cone` along −z | Semi-transparent |

## UX patterns

- **Live 3D preview** updates from ASE build only (milliseconds) — no abTEM until user clicks Run
- Checkboxes: show hull, ideal polyhedron, table, TEM wrap, polymer
- Same figure reused; `st.plotly_chart(..., key=...)` per page section

## When starting a new microscopy app

Ask the user:

1. 3D needed at all, or 2D-only analysis?
2. If 3D: Plotly vs dedicated GL viewer (this kit documents Plotly path)
3. Max atoms / mesh resolution acceptable in browser
4. Whether simulation texture on 3D is required day one

Install rule template **scientific-plots** for 2D; add a project rule snippet for **3D payload caps** if G3=yes.
