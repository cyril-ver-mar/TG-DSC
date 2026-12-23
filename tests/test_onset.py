"""Onset / endset tangent tests on synthetic peaks and TG steps."""

from __future__ import annotations

import numpy as np

from src.core.analysis import analyze_dsc_peak, analyze_tg_step
from tests.conftest import gaussian


def test_gaussian_dsc_onset_endset():
    # For a Gaussian, inflection at μ±σ; tangent intersects baseline at μ±2σ.
    temp = np.linspace(80.0, 160.0, 801)
    time_min = (temp - 80.0) / 10.0
    mu = 120.0
    sigma = 6.0
    heat = gaussian(temp, 4.0, mu, sigma)
    baseline = np.zeros_like(heat)
    peak = analyze_dsc_peak(temp, heat, baseline, time_min, exo_up=True, area_unit="J/g")
    assert abs(peak.t_peak_c - mu) < 0.3
    assert abs(peak.t_onset_c - (mu - 2.0 * sigma)) < 1.0
    assert abs(peak.t_endset_c - (mu + 2.0 * sigma)) < 1.0
    assert peak.peak_height > 3.5


def test_tg_step_onset_endset():
    temp = np.linspace(40.0, 220.0, 901)
    # symmetric logistic, midpoint 130 °C
    mass = 100.0 - 25.0 / (1.0 + np.exp(-(temp - 130.0) / 3.5))
    dtg = np.gradient(mass, temp) * 10.0  # dummy %/min at 10 K/min
    step = analyze_tg_step(temp, mass, dtg, t_start_c=50.0, t_end_c=210.0)
    assert abs(step.t_mid_c - 130.0) < 1.5
    assert step.t_onset_c < step.t_mid_c < step.t_endset_c
    assert abs(step.delta_m_pct - 25.0) < 0.4
    assert abs(step.residual_mass_pct - mass[-1]) < 1e-6
    # extrapolated onset should sit near the start of the drop
    assert 110.0 < step.t_onset_c < 130.0
    assert 130.0 < step.t_endset_c < 150.0
