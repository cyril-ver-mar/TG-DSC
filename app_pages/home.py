"""Home page."""

from __future__ import annotations

import streamlit as st

from src.ui.state import curves
from src.utils.i18n import t
from src.utils.version import version_label

st.title(t("app_name"))
st.caption(t("app_tagline"))
st.write(version_label())

items = curves()
if not items:
    st.info("Откройте страницу «Импорт» и загрузите ASCII-файлы NETZSCH (`#FORMAT:NETZSCH5`).")
else:
    st.success(f"Загружено образцов: {len(items)}.")
    for curve in items:
        mark = " ← активный" if curve.sample_id == st.session_state.get("active_id") else ""
        st.write(f"- {curve.sample_name} ({curve.n_points} точек){mark}")

st.markdown(
    """
Порядок работы: **Импорт** → **Графики** → **Базовая линия** (предпросмотр, затем применить) →
**Интегрирование** → **Деконволюция** → **Сессии и экспорт**.
"""
)
