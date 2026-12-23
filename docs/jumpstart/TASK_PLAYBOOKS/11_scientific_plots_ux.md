# Playbook 11 — Scientific plots & dense analysis UX

Harvested from XPS-Deconv polish (projects with multi-trace spectra, baselines, fits).  
Ask via `DEPLOY_CHECKLIST` **C6 / G3 (spectroscopy plots)** before adopting wholesale.

## When to use

- Streamlit apps that show **1D spectra / chromatograms / curves** with overlays  
- Users iterate: preview vs apply, toggle traces, zoom, invert axes  
- Dense side panels would otherwise hide the graph  

## Goals

1. Graph is the primary surface — controls stay out of the way  
2. Axis / trace settings **survive** invert, toggle, and page reruns  
3. Preview experimental processing without locking session state  
4. Prefer **tables + metrics** over raw JSON dumps in the UI  

---

## 1. Shared spectrum viewer (L5)

Put plotting in `src/ui/components/` (e.g. `spectrum_viewer.py` + `plots.py`):

| Concern | Pattern |
|---------|---------|
| Build figure | Pure helper (`spectrum_figure`) — no Streamlit |
| Widget chrome | `render_spectrum_viewer(...)` — Streamlit only |
| View state | `PlotViewState` + keyed `session_state` (`{viewer}_xmin`, …) |
| Init once | Flag `{viewer}_ranges_initialized` — **never** reset on invert / trace toggle |
| Y bounds | On first init / “Fit all data”, use **all** series (raw, baseline, corrected, fit, components), not raw alone |
| Invert X | Compact control **outside** the settings accordion; must not clear ranges |
| Dense settings | Collapsed `st.expander("Plot settings", expanded=False)` **below** the plot |
| Trace toggles | Checkboxes with stable keys; no `value=` after first seed (avoids reset fights) |
| Plotly | Constant `uirevision` per viewer; enforce stored axis ranges every redraw |

### Anti-patterns

- Putting invert + axis numbers + toggles above the plot (steals first viewport)  
- Re-seeding xmin/xmax/ymin/ymax whenever any checkbox changes  
- Nesting critical editors under `if pending_delete:` / one-shot branches (they vanish)  
- Dumping full metrics/peak JSON with `st.code` / `st.json` when a table already exists  

---

## 2. Preview vs Apply (processing steps)

For baseline / denoise / similar pipelines:

1. **Preview** → write `preview_*` arrays + settings (do not mutate applied session/project yet)  
2. **Apply** → recompute from current widgets → copy into applied keys + persist project  
3. Plot prefers `preview_*` when present, else applied  
4. Optional **Clear preview**  

Caption should say whether the user is viewing preview or applied.

---

## 3. Parameter helpers (❔)

- Short EN/RU (or project i18n) blurbs in `src/ui/components/help.py`  
- `labeled_help(title, key)` + `st.popover("❔")` next to non-obvious parameters  
- Method galleries: synthetic demo curves for each algorithm (e.g. baseline methods) in a collapsed expander  

---

## 4. Dense workspace layout

Interactive / “all-in-one” pages:

- Left column: **collapsed expanders** by default (Denoise, Baseline, Peaks, …)  
- Right column: plot + metrics  
- Peak editors: expanders **collapsed**; Delete / Clear all / Add from library  
- Fit sequence: keep history; overlay selected runs; load one into session  

---

## 5. Human data in UI vs on disk

| Surface | Prefer |
|---------|--------|
| Peak library page | `st.data_editor` table (name, energy) |
| Fit results | Metric cards (R, R², RMSE, χ²) + `st.dataframe` |
| On-disk JSON | Indent + list-of-objects (`{"name", "be_ev"}`, peak records) for reloadable files — **not** shown as primary UI |

---

## 6. Projects with many spectra

- Reloadable **project** JSON + SQLite index  
- Upload many files; **one active spectrum** for analysis  
- Persist per-spectrum work state (region, baseline, peaks, fit history) when switching  

---

## 7. Checklist for agents

- [ ] Plot first; settings accordion below, collapsed  
- [ ] Invert X does not reset ranges / traces  
- [ ] Axis init uses all overlaid series  
- [ ] Preview ≠ Apply for destructive or committing steps  
- [ ] ❔ helpers on non-obvious parameters  
- [ ] No duplicate JSON dumps next to tables  
- [ ] Interactive panels collapsed by default  
- [ ] Peak/list editors never nested under one-shot `if` branches  
- [ ] Overlay arrays **length-match** current spectrum before draw  
- [ ] Switching active dataset clears stale preview/applied curves unless restored from that entry’s saved state  

---

## 8. Plot style & raster export (Style / Export tabs)

Harvested from **XPS-Deconv 1.0.7** when users need publication figures without fighting the browser.

### Style tab (live preview)

| Pattern | Why |
|---------|-----|
| `PlotStyle` dataclass + `{viewer}_*` keys in `session_state` | Widget change → rerun → plot above updates immediately |
| Style tab separate from View (ranges/traces) and Export | Users tune fonts/colors without scrolling past axis numbers |
| Default axis titles via i18n keys; sync on language change unless user typed custom text | RU default must not leave English “Binding energy (eV)” in widgets |
| Optional **compact Y ticks** (e.g. `25k`) — **off by default** | English SI suffixes are awkward in Russian UI |
| Trace names via `t("trace_*", lang)` in pure `spectrum_figure()` | Legend language follows sidebar, not hard-coded Plotly strings |

### Export tab — prefer matplotlib over Kaleido

| Do | Don’t |
|----|--------|
| Raster PNG/JPEG/TIFF via **matplotlib Agg** + Pillow | `fig.to_image()` / Kaleido / headless Chrome for Streamlit science apps |
| Reuse the same `PlotStyle` + layout (fonts pt-scale, major+minor grid, shapes, annotations) in `build_matplotlib_figure()` | Assume Kaleido matches Streamlit preview fonts/grid |
| Test export with `tests/test_plot_export.py` (formats + language + grid) | Ship Kaleido then fight “Chrome crashed” on end-user machines |

Remove obsolete export deps on `--ensure` / launch when you drop Kaleido (e.g. `kaleido`, `choreographer`).

---

## 9. Multi-spectrum session hygiene

When a project holds **many spectra** in one session (playbook §6):

1. On **active spectrum change** (`sync_active_to_session` or equivalent):  
   - Clear working curves: `baseline`, `corrected`, `smoothed`, `best_fit`, `fit_components`, …  
   - Clear **preview_*** keys (baseline page preview must not follow the previous file)  
   - Reset `{viewer}_ranges_initialized` flags so axis limits refit the new data  
2. Restore curves **only** from the target entry’s last fit snapshot **after** length-check (`len(array) == len(be)`).  
3. In `spectrum_figure()`, drop any overlay array whose length ≠ current BE axis (belt-and-suspenders).

**Symptom without this:** user switches VGD file; old baseline/fit still drawn until they click Apply again.

Centralize in `src/ui/project_state.py` (`clear_transient_analysis_curves()`, `reset_plot_range_flags()`).

---

## 10. Annotations & reference bands (spectroscopy)

Optional overlays — keep behind toggles / Style or fit panel:

| Feature | Pattern |
|---------|---------|
| **Element BE windows** | Shaded `vrect` + paper-referenced label; per-band color in Style tab; ranges from shared presets (same as region crop) |
| **Peak BE at maximum** | After fit, annotate each component at `argmax(y)` with `{be:.{digits}f}`; digit count in UI; export must draw data-referenced annotations (not only paper bands) |
| **Element band headers** | Extra top margin when bands on (`layout.margin.t`) |

Domain constants (284.8 eV, C1s window) stay in the **app’s** `docs/DECISIONS.md`, not the kit.

---

## Reference implementation

| Topic | XPS-Deconv (reference) |
|-------|-------------------------|
| Viewer + view state | `src/ui/components/spectrum_viewer.py`, `plots.py` |
| Style / Export widgets | `plot_settings.py`, `plot_export.py` |
| Multi-spectrum sync | `src/ui/project_state.py` |
| i18n + plot legends | `src/utils/i18n.py` |
| Runtime deps + prune | `src/utils/deps_check.py`, `run.sh` `--ensure` |
| Pages | Baseline (preview≠apply), Deconvolution, Interactive, Import |

See also: `EXAMPLES/spectroscopy/xps_deconv_harvest.md`.
