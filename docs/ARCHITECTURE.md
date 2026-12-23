# Architecture — TG-DSC Analyzer

Five layers, imports only downward:

```text
pages / app.py  →  src/ui  →  src/services  →  src/db  →  src/core  →  src/utils
```

| Layer | Path | Role |
|-------|------|------|
| 1 | `src/utils/` | paths, logging, cancel, i18n, version |
| 2 | `src/core/` | parser, baseline, calibration, analysis, fitting — no Streamlit, no SQL |
| 3 | `src/db/` | SQLite session index, backup before delete |
| 4 | `src/services/` | import, analysis, fit, export, sessions, Matplotlib figures |
| 5 | `src/ui/`, `pages/`, `app.py` | Streamlit only |

`app.py` sets page config, initializes `session_state`, renders the sidebar, and runs `st.navigation`. Pages in `app_pages/` stay thin and call services.

Scientific processing uses Preview → Apply. Plot export is Matplotlib Agg, never Kaleido.

See `docs/DECISIONS.md` and `docs/jumpstart/ARCHITECTURE.md`.
