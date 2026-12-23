"""Streamlit entry and pages import / AppTest smoke."""

from __future__ import annotations

import importlib
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def test_core_and_app_modules_import():
    modules = [
        "src.core.parser",
        "src.core.baseline",
        "src.core.analysis",
        "src.core.fitting",
        "src.services.import_service",
        "src.services.plot_export",
        "src.ui.state",
        "app",
    ]
    for name in modules:
        importlib.import_module(name)


def test_streamlit_home_runs():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15).run()
    assert not at.exception
    for page in [
        "app_pages/import_data.py",
        "app_pages/plots.py",
        "app_pages/baseline.py",
        "app_pages/integrate.py",
        "app_pages/deconvolution.py",
        "app_pages/sessions.py",
        "app_pages/docs.py",
    ]:
        at.switch_page(page).run()
        assert not at.exception, page
