"""NETZSCH parser tests on real and synthetic files."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from src.core.parser import parse_netzsch_bytes, parse_netzsch_file
from tests.conftest import FIXTURES, write_calibrated_dsc


def test_parse_sample_ag_pvt(sample_ag):
    assert sample_ag.n_points == 46
    assert sample_ag.heat_flow_kind == "dta"
    assert sample_ag.encoding == "cp1251"
    assert sample_ag.delimiter == ";"
    assert sample_ag.decimal == "."
    assert sample_ag.metadata["FORMAT"] == "NETZSCH5"
    assert sample_ag.metadata["INSTRUMENT"] == "NETZSCH STA 449F3"
    assert sample_ag.metadata["SAMPLE MASS /mg"] == "1.034"
    assert sample_ag.metadata["EXO"] == "+1"
    assert "ПВТ" in sample_ag.metadata["FILE"]
    assert sample_ag.coarse_spacing is True
    assert sample_ag.median_delta_t_c > 2.0
    assert np.isclose(sample_ag.temperature_c[0], 40.006)
    assert np.isclose(sample_ag.heat_flow[4], -6.5953e-002)
    assert np.allclose(sample_ag.sensitivity, 1.0)
    assert sample_ag.warnings


def test_parse_sample_pvt(sample_pvt):
    assert sample_pvt.n_points == 46
    assert sample_pvt.heat_flow_kind == "dta"
    assert sample_pvt.metadata["DATE/TIME"].startswith("22.12.2026")
    assert sample_pvt.coarse_spacing is True
    assert np.isclose(sample_pvt.mass_pct[-1], 10.66968)
    assert sample_pvt.dtg_computed is False


def test_parse_calibrated_dsc(tmp_path: Path):
    path = write_calibrated_dsc(tmp_path / "dsc_cal.txt")
    curve = parse_netzsch_file(path)
    assert curve.heat_flow_kind == "dsc"
    assert curve.heat_flow_unit == "mW/mg"
    assert curve.coarse_spacing is False
    assert curve.n_points == 401
    assert np.isclose(curve.sensitivity[0], 12.5)
    assert curve.sample_mass_mg == 10.0


def test_scientific_notation_and_bytes():
    raw = (FIXTURES / "sample_Ag_PVT.txt").read_bytes()
    curve = parse_netzsch_bytes(raw, source_path="sample_Ag_PVT.txt")
    assert np.isfinite(curve.heat_flow).all()
    assert curve.encoding == "cp1251"


def test_dtg_computed_when_missing(tmp_path: Path):
    text = """#FORMAT:NETZSCH5
#DECIMAL:POINT
#SEPARATOR:SEMICOLON
#EXO:+1
##Temp./°C;Time/min;DSC/(mW/mg);Mass/%
40.0;0.0;0.0;100.0
50.0;1.0;0.1;99.0
60.0;2.0;0.0;97.0
70.0;3.0;0.0;96.0
"""
    path = tmp_path / "no_dtg.txt"
    path.write_text(text, encoding="utf-8")
    curve = parse_netzsch_file(path)
    assert curve.dtg_computed is True
    assert curve.dtg_dT is not None
    assert curve.dtg_per_min.shape == curve.mass_pct.shape
    # mass falling → DTG negative
    assert float(np.min(curve.dtg_per_min)) < 0
