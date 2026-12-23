"""Export and session persistence tests."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from PIL import Image
import io

from src.core.parser import parse_netzsch_file
from src.services.export_service import dataframe_to_csv_bytes, tables_to_xlsx_bytes
from src.services.plot_export import figure_bytes
from src.services.session_service import load_session, restore_curves, save_session
from tests.conftest import FIXTURES


def test_matplotlib_png_tiff_svg():
    x = [1.0, 2.0, 3.0]
    y = [3.0, 2.0, 4.0]
    traces = [{"x": x, "y": y, "name": "ТГ", "color": "#1f4e79"}]
    png = figure_bytes(traces, fmt="png", ylabel="Масса, %", title="тест")
    tif = figure_bytes(traces, fmt="tif", ylabel="Масса, %")
    svg = figure_bytes(traces, fmt="svg", ylabel="Масса, %")
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    Image.open(io.BytesIO(png)).load()
    Image.open(io.BytesIO(tif)).load()
    assert b"<svg" in svg[:200] or b"<?xml" in svg[:200]


def test_csv_and_xlsx_export():
    df = pd.DataFrame({"T": [1, 2], "mass": [100.0, 99.5]})
    csv = dataframe_to_csv_bytes(df)
    assert "mass" in csv.decode("utf-8-sig")
    xlsx = tables_to_xlsx_bytes({"curve": df, "peaks": df})
    book = pd.read_excel(io.BytesIO(xlsx), sheet_name=None)
    assert "curve" in book and "peaks" in book
    assert list(book["curve"]["mass"]) == [100.0, 99.5]


def test_sqlite_json_session_roundtrip(tmp_path: Path):
    curve = parse_netzsch_file(FIXTURES / "sample_PVT.txt")
    db = tmp_path / "sessions.db"
    folder = tmp_path / "sessions"
    payload = {"curves": [curve.to_serializable()], "active_id": curve.sample_id}
    path = save_session(
        "проба",
        payload,
        sample_name=curve.sample_name,
        source_path=curve.source_path,
        sessions_dir=folder,
        db_path=db,
    )
    loaded = load_session(path)
    restored = restore_curves(loaded)
    assert len(restored) == 1
    assert restored[0].n_points == curve.n_points
    assert restored[0].metadata["FORMAT"] == "NETZSCH5"
    from src.db.sessions_repo import list_sessions

    rows = list_sessions(db)
    assert len(rows) == 1
    assert rows[0]["name"] == "проба"
