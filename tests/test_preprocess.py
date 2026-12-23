"""Blank subtraction and TG mass normalization."""

from __future__ import annotations

import numpy as np

from src.core.parser import parse_netzsch_file
from src.core.preprocess import (
    apply_preprocess,
    normalize_mass_at_temperature,
    subtract_blank_curve,
)
from tests.conftest import FIXTURES, make_curve_from_arrays


def test_normalize_ag_sample_to_100_after_buoyancy():
    curve = parse_netzsch_file(FIXTURES / "sample_Ag_PVT.txt")
    assert float(np.max(curve.mass_pct)) > 102.0
    # After buoyancy rise, mass is still above 100 % near 80 °C.
    t_ref = 80.0
    mass_ref = float(np.interp(t_ref, curve.temperature_c, curve.mass_pct))
    assert mass_ref > 100.0
    norm = normalize_mass_at_temperature(curve, t_ref)
    assert abs(float(np.interp(t_ref, norm.temperature_c, norm.mass_pct)) - 100.0) < 1e-9
    assert norm.dtg_computed is True
    # Original fixture object is unchanged.
    assert float(np.max(curve.mass_pct)) > 102.0


def test_blank_subtraction_interpolated_grid():
    sample = parse_netzsch_file(FIXTURES / "sample_Ag_PVT.txt")
    # Synthetic blank on a coarser grid: mild buoyancy drift.
    blank_t = np.array([40.0, 200.0, 490.0])
    blank_m = np.array([100.0, 100.4, 100.2])
    blank = make_curve_from_arrays(
        blank_t,
        (blank_t - 40.0) / 10.0,
        np.array([0.1, 0.2, 0.0]),
        blank_m,
        kind="dta",
        sensitivity=1.0,
    )
    out = subtract_blank_curve(sample, blank, subtract_tg=True, subtract_heat=True)
    assert out.n_points == sample.n_points
    blank_at_start = float(np.interp(sample.temperature_c[0], blank.temperature_c, blank.mass_pct))
    expected = float(sample.mass_pct[0]) - (blank_at_start - 100.0)
    assert abs(float(out.mass_pct[0]) - expected) < 1e-9
    # Heat flow is reduced by interpolated blank.
    assert float(out.heat_flow[0]) < float(sample.heat_flow[0])


def test_apply_preprocess_chain_on_pvt_fixture():
    sample = parse_netzsch_file(FIXTURES / "sample_PVT.txt")
    blank = parse_netzsch_file(FIXTURES / "sample_Ag_PVT.txt")
    out = apply_preprocess(
        sample,
        blank=blank,
        subtract_tg=True,
        subtract_heat=False,
        normalize_mass=True,
        t_ref_c=float(sample.temperature_c[0]),
    )
    assert abs(float(out.mass_pct[0]) - 100.0) < 1e-6
    assert out.dtg_per_min.shape == sample.dtg_per_min.shape
