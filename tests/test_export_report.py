"""Dual-axis Matplotlib export and multi-sheet Excel report."""

from __future__ import annotations

import io

import pandas as pd
from PIL import Image

from src.core.parser import parse_netzsch_file
from src.services.analysis_service import run_dsc_integration, run_tg_step
from src.services.export_service import build_report_workbook
from src.services.plot_export import dual_axis_figure_bytes, figure_bytes
from tests.conftest import FIXTURES


def test_dual_axis_png_tiff_svg():
    curve = parse_netzsch_file(FIXTURES / "sample_PVT.txt")
    kwargs = dict(
        x=curve.temperature_c,
        mass=curve.mass_pct,
        right_traces=[
            {"x": curve.temperature_c, "y": curve.heat_flow, "name": "ДТА", "color": "#b45309"},
            {"x": curve.temperature_c, "y": curve.dtg_per_min, "name": "ДТГ", "color": "#0f766e"},
        ],
        dpi=300,
        annotations=[{"x": 270.0, "text": "Стадия 1", "y": 90.0}],
    )
    png = dual_axis_figure_bytes(fmt="png", **kwargs)
    tif = dual_axis_figure_bytes(fmt="tif", dpi=600, **{k: v for k, v in kwargs.items() if k != "dpi"})
    svg = dual_axis_figure_bytes(fmt="svg", **kwargs)
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    Image.open(io.BytesIO(png)).load()
    Image.open(io.BytesIO(tif)).load()
    assert b"<svg" in svg[:300] or b"<?xml" in svg[:300]


def test_diagnostic_export_contains_image():
    curve = parse_netzsch_file(FIXTURES / "sample_Ag_PVT.txt")
    dsc = run_dsc_integration(
        curve,
        baseline=None,
        t_start_c=300.0,
        t_end_c=400.0,
        exo_up=True,
    )
    png = figure_bytes(
        [{"x": curve.temperature_c, "y": curve.heat_flow, "name": "ДТА"}],
        fmt="png",
        diagnostics={
            "kind": "dsc",
            "peak": dsc["peak"],
            "integral": dsc["integral"],
            "temperature_c": curve.temperature_c,
            "heat_flow": dsc["heat_flow"],
            "baseline": dsc["baseline"],
        },
    )
    assert png[:8] == b"\x89PNG\r\n\x1a\n"


def test_multisheet_xlsx_report_on_real_fixture():
    curve = parse_netzsch_file(FIXTURES / "sample_Ag_PVT.txt")
    dsc = run_dsc_integration(
        curve, baseline=None, t_start_c=300.0, t_end_c=400.0, exo_up=True
    )
    tg = run_tg_step(curve, t_start_c=280.0, t_end_c=420.0)
    dsc["sample_id"] = curve.sample_id
    tg["sample_id"] = curve.sample_id
    payload = build_report_workbook(curve, dsc_result=dsc, tg_result=tg)
    book = pd.read_excel(io.BytesIO(payload), sheet_name=None)
    assert "Метаданные и калибровка" in book
    assert "Интегрирование ДСК и ТГ" in book
    assert "Этапы и метрики фита" in book
    assert "Обработанные кривые" in book
    curves = book["Обработанные кривые"]
    assert list(curves.columns[:5]) == ["T_C", "t_min", "TG_pct", "DTG", "DSC_DTA"]
    assert len(curves) == curve.n_points
