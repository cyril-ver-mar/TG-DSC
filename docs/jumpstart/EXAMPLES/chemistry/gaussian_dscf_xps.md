# Gaussian 09 ΔSCF XPS (optional — G1 + external calc)

Domain notes distilled from **Quanta**. Product constants (284.3 eV C1s ref, functional/basis) stay in that repo’s `docs/DECISIONS.md`.

Use when checklist **G1 = yes** and the app drives **Gaussian** (or similar) for core-level binding energies.

---

## Workflow shape

```text
OPT → neutral SP (E₀) → core-hole SP per atom (Eᵢ) → BEᵢ = (Eᵢ − E₀) × 27.211 eV
```

- Store steps in job metadata (`meta_json["steps"]`).  
- Runner writes `.gjf` after neutral SP when orbital map is known.  
- **Results curation** reads logs only — not Alter indices in the UI table.

---

## Core-hole 1s (Guess=Alter)

For closed-shell neutral → cation doublet:

- Guess=Read leaves the β vacancy on MO **n_occ** (former HOMO index).  
- Alter must swap **occupied 1s** with **n_occ**, not two occupied MOs (e.g. ethane: `1 9`, not `1 8`).

Implementation hints:

- `vacancy_index = len(occupied)` from neutral SP eigenvalues.  
- `assign_core_orbitals`: deepest occupied MOs → atom 1s (input atom order).  
- GJF: empty α section; β line `core_mo vacancy_mo`.

**Eigenvalue parsing:** Gaussian wraps long eigenvalue lines with continuation ` --  ...`. Under-counting `n_occ` reproduces the valence-hole bug.

---

## Log parsing pitfalls

### `SCF Done` energy

Gaussian may print Fortran notation:

```text
SCF Done:  E(UPBE-PBE) =  -0.79123456789D+02     A.U.
```

Regex must capture full token (`D`/`E` exponent). Mantissa-only parse → wrong ΔSCF BEs or empty Results.

Method labels may include hyphens: `E(RPBE-PBE)`, `E(UPBE-PBE)`.

### Where logs live

Runner may copy logs to `data/jobs/<id>/raw/` **and** leave copies in Gaussian work dir. Curation should search both (case-insensitive `.log` / `.LOG`).

### Fallback

If log parse fails but step completed, use `step.energy_ha` saved at run time.

---

## Results curation

Build `summary.json` when all steps complete (or on **Re-analyze** button):

| Field | Source |
|-------|--------|
| `e0_ha` | neutral SP log (or step energy) |
| `core_levels[]` | each completed core-hole log |
| `curation_skipped[]` | steps with missing log / no SCF energy |
| `homo_ev` / `gap` | OPT log, else neutral SP |

**UI warnings:**

- Empty `core_levels` → show skipped reasons.  
- Raw BE &lt; ~50 eV for C/N/O 1s → likely valence hole or bad parse — suggest restart core-hole steps.

**Tests:** synthetic log with `D+02` energy; Alter pair `(1, n_occ)`; preserve data on zip apply (playbook 14).

---

## Optional export deps

Excel / TIFF exports may need `openpyxl`, `pillow`, `scipy`:

- Soft-fail in UI with `pip install …` hint.  
- Include in `install.sh` / `install.bat` smoke-test imports (playbook 08).

---

## Reference

- App: **Quanta** — `src/core/dscf.py`, `src/services/results_service.py`, `src/services/gaussian_parser.py`  
- Not shipped in lean GitHub tree: full standalone folder (Release zip only)
