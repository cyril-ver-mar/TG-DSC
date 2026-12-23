# Playbook 08 — Testing

**Checklist ID:** F1  
**Ask user:** implement yes / no / later?

## Goal

Fast feedback for domain + services; optional UI smoke.

## Pattern

```bash
./venv/bin/python -m pytest tests/ -q -m "not slow"
```

- Unit-test `core` and `services` without Streamlit when possible.  
- Mark heavy tests `@pytest.mark.slow`.  
- Optional: Streamlit `AppTest` for critical pages.  

### Install smoke-test (optional runtime deps)

If v1 ships Excel/image/science exports, `install.sh` / `install.bat` should import those packages after `pip install`, not only `streamlit` + core stack — otherwise upgrades that add exports fail with `ModuleNotFoundError` until manual `pip install`.

Example extra imports: `openpyxl`, `scipy`, `PIL`, `matplotlib`.

UI should **soft-fail** export buttons when an optional dep is missing (caption + install hint), not crash the page.

### Plot export tests (matplotlib path)

If the app exports Plotly-style figures via matplotlib (playbook 11 §8):

- PNG magic bytes, JPEG/TIFF round-trip  
- Legend language follows `lang` argument  
- Mismatched overlay length is not drawn  
- Optional: peak BE annotation at component maximum  

Reference: `tests/test_plot_export.py` in **XPS-Deconv**.

### Runtime deps guard + obsolete packages

Single module (e.g. `src/utils/deps_check.py`):

- `RUNTIME_DEPS` — import name, pip name, used by `install.*`, `run.sh --ensure`, app startup guard  
- `OBSOLETE_PIP_PACKAGES` — uninstall on ensure when you **remove** an export engine (e.g. kaleido after switching to matplotlib)  

End users on old venvs should get a clean state after one **run**, not manual `pip uninstall`.

## Templates

`TEMPLATES/tests/test_smoke_example.py`
