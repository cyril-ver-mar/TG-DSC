# Simulation handling — TEM Analyser

Reference: `src/services/tem_simulator.py`, `src/core/nanoparticle.py`, `pages/4_Simulate.py`, `src/services/project_service.py`.

## Stack

| Package | Role |
|---------|------|
| **ASE** | Build icosahedron / FCC cube / decahedron nanoparticles |
| **abTEM** | Independent-atom potentials, plane-wave multislice, CTF (CPU) |
| **SciPy** | Optional Gaussian blur for amorphous matrix look |
| **NumPy** | Float32 simulated image |

## Layer split

```
L2  nanoparticle.py     NanoparticleSpec, build_nanoparticle(), orientation (Euler / Miller)
L2  polymer_matrix.py   Optional PE-like support atoms
L2  projection.py       Masks / overlays for 2D display
L4  tem_simulator.py    simulate_hrtem(), MicroscopeParams, SimulationResult
L4  project_service.py  run_simulation(), save_simulated_image()
L5  Simulate page       Forms, 3D preview, 2D preview, save checkbox
```

## What is simulated

- **Shapes:** icosahedron, cube `{100}`, decahedron
- **Elements:** Cu, Ag, Au, Ni, Pd, Pt (FCC lattice constants in `lattice_library.py`)
- **Size:** shells or target diameter (nm); atom limit user-configurable (default 8k, UI up to 200k)
- **Microscope:** energy, Scherzer defocus, Cs, semiangle, sampling, slice thickness, vacuum padding (2–80 Å), coherence spreads, optional matrix blur + bottom polymer fill

## Preview-then-save (locked UX)

```text
Configure particle + microscope
    → 3D preview (ASE only, fast)
    → [Run simulation] (abTEM, slow)
    → 2D Plotly preview + optional geometry overlays (sim_overlays.py)
    → User checks agreement
    → [Save simulation to project] → new catalog entry (never replaces silently)
```

Optional: **Save as test TEM** → global wrap texture for 3D hull (separate from project catalog).

Session holds pending result until save; clearing on project switch.

## Real experiment metadata

When importing **DM4** (`dm4_loader.py`):

- Extract pixel size, beam energy when present
- Seed microscope defaults on Simulate page (`dm4_experiment.py`)
- Same catalog stores both `origin=import` and `origin=simulation` images

## Persistence layout (filesystem project)

```text
data/projects/<project_id>/
  meta.json
  images/catalog.json          # list of image entries + metadata
  images/<image_id>.npz        # float32 array + pixel_size_A
  images/<image_id>_meta.json  # simulation params when origin=simulation
  annotations/<image_id>.json  # origin + outline polygon
  analyses/                    # optional saved runs
```

No SQLite in v1 — playbook 05 is optional; this is the **files-only** reference.

## Error handling

- Wrap abTEM in try/except in service; log + user-visible `st.error`
- Validate atom count before run; warn if near limit
- Long runs: consider playbook 04 soft cancel (TEM v1 runs synchronously on button; multiscan uses cancel)

## Starting a new simulation feature

Use **`clarify-algorithm`** skill:

- Inputs (structure builder params, microscope params)
- Outputs (image shape, pixel size, metadata JSON schema)
- CPU-only vs GPU, expected runtime
- Preview vs persisted fields

Record locked choices in `docs/DECISIONS.md` § Simulate.
