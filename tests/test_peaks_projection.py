"""Auto peak seeding and cross-curve stage projection."""

from __future__ import annotations

import numpy as np

from src.core.fitting import project_stages_across_curves
from src.core.parser import parse_netzsch_file
from src.core.peaks import seed_peak_table
from tests.conftest import FIXTURES, gaussian


def test_seed_peaks_recovers_two_centers():
    x = np.linspace(50.0, 250.0, 401)
    y = gaussian(x, 3.0, 110.0, 8.0) + gaussian(x, 2.2, 170.0, 9.0)
    table = seed_peak_table(x, y, prominence=0.4, min_distance_c=20.0)
    centers = sorted(table["center"].tolist())
    assert len(centers) >= 2
    assert abs(centers[0] - 110.0) < 3.0
    assert abs(centers[1] - 170.0) < 3.0


def test_seed_peaks_on_real_10c_fixture():
    curve = parse_netzsch_file(FIXTURES / "sample_Ag_PVT.txt")
    table = seed_peak_table(
        curve.temperature_c,
        -curve.dtg_per_min,
        prominence=0.5,
        min_distance_c=20.0,
    )
    assert len(table) >= 1
    assert table["center"].between(curve.temperature_c.min(), curve.temperature_c.max()).all()


def test_cross_curve_projection_fills_mass_and_enthalpy():
    curve = parse_netzsch_file(FIXTURES / "sample_PVT.txt")
    stages = __import__("pandas").DataFrame(
        [
            {
                "stage": "Стадия 1",
                "t_onset_c": 240.0,
                "t_peak_c": 270.0,
                "t_endset_c": 300.0,
                "area": 10.0,
                "share_pct": 100.0,
            }
        ]
    )
    projected = project_stages_across_curves(
        stages,
        temperature_c=curve.temperature_c,
        mass_pct=curve.mass_pct,
        time_min=curve.time_min,
        dsc_signal=curve.heat_flow,
        dtg_signal=curve.dtg_per_min,
        area_unit="uV*s/mg",
        source_channel="dtg",
    )
    assert projected.loc[0, "delta_m_pct"] > 10.0
    assert projected.loc[0, "delta_h"] is not None
    assert projected.loc[0, "projected_to"] == "dsc"
    assert projected.loc[0, "dtg_area"] is not None
