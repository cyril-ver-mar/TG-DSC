"""In-app Russian user guide."""

from __future__ import annotations

import src.ui.bootstrap  # noqa: F401

from pathlib import Path

import streamlit as st

from src.utils.paths import ROOT


st.header("Документация")
guide = Path(ROOT) / "docs" / "USER_GUIDE_ru.md"
if guide.exists():
    st.markdown(guide.read_text(encoding="utf-8"))
else:
    st.error("Файл docs/USER_GUIDE_ru.md не найден.")
