"""Application entry — config, session defaults, navigation."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st

from src.ui.sidebar import render_sidebar
from src.ui.state import init_session_state

st.set_page_config(page_title="TG-DSC Analyzer", layout="wide")
init_session_state()
render_sidebar()

page = st.navigation(
    [
        st.Page("app_pages/home.py", title="Главная", icon=":material/home:", default=True),
        st.Page("app_pages/import_data.py", title="Импорт", icon=":material/upload_file:"),
        st.Page("app_pages/plots.py", title="Графики", icon=":material/show_chart:"),
        st.Page("app_pages/baseline.py", title="Базовая линия", icon=":material/tune:"),
        st.Page("app_pages/integrate.py", title="Интегрирование", icon=":material/functions:"),
        st.Page("app_pages/deconvolution.py", title="Деконволюция", icon=":material/stacked_line_chart:"),
        st.Page("app_pages/sessions.py", title="Сессии и экспорт", icon=":material/save:"),
        st.Page("app_pages/docs.py", title="Документация", icon=":material/menu_book:"),
    ]
)
page.run()
