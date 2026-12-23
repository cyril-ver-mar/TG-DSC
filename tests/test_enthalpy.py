"""Analytical enthalpy / area checks on synthetic peaks."""

from __future__ import annotations

import numpy as np

from src.core.analysis import integrate_enthalpy, integrate_vs_time
from src.core.fitting import fraser_suzuki
from tests.conftest import gaussian, make_curve_from_arrays


def test_gaussian_enthalpy_joule_per_gram():
    time_min = np.linspace(0.0, 20.0, 2001)
    temp = 40.0 + 8.0 * time_min
    height = 2.0
    sigma_min = 0.6
    heat = gaussian(time_min, height, 10.0, sigma_min)
    mass = np.full_like(time_min, 100.0)
    curve = make_curve_from_arrays(temp, time_min, heat, mass, kind="dsc")
    result = integrate_enthalpy(curve, baseline=np.zeros_like(heat), exo_up=True)
    analytical = height * sigma_min * np.sqrt(2.0 * np.pi) * 60.0  # mW/mg * s = J/g
    assert result.unit == "J/g"
    assert result.calibrated is True
    assert abs(result.area - analytical) / analytical < 0.002


def test_fraser_suzuki_area_matches_numeric_integral():
    time_min = np.linspace(0.0, 30.0, 3001)
    temp = 50.0 + 5.0 * time_min
    # FS on temperature axis; convert via time for enthalpy
    heat = fraser_suzuki(temp, height=1.5, center=120.0, width=12.0, asymmetry=0.2)
    mass = np.full_like(temp, 100.0)
    curve = make_curve_from_arrays(temp, time_min, heat, mass, kind="dsc")
    result = integrate_enthalpy(curve, baseline=np.zeros_like(heat), exo_up=True)
    expected = integrate_vs_time(time_min, heat, np.zeros_like(heat))
    assert abs(result.area - expected) < 1e-9
    assert result.area > 0


def test_uncalibrated_dta_reports_microvolt_area():
    time_min = np.linspace(0.0, 10.0, 501)
    temp = 40.0 + 10.0 * time_min
    heat = gaussian(time_min, 3.0, 5.0, 0.4)
    mass = np.linspace(100.0, 90.0, time_min.size)
    curve = make_curve_from_arrays(
        temp, time_min, heat, mass, kind="dta", sensitivity=1.0
    )
    curve.metadata["SENSITIVITY"] = "SENSZERO.EXX"
    raw = integrate_enthalpy(curve, baseline=np.zeros_like(heat), exo_up=True)
    assert raw.unit == "uV*s/mg"
    calibrated = integrate_enthalpy(
        curve,
        baseline=np.zeros_like(heat),
        exo_up=True,
        sensitivity_factor=2.0,
    )
    assert calibrated.unit == "J/g"
    assert abs(calibrated.area - raw.area / 2.0) / abs(raw.area / 2.0) < 1e-9


def test_tg_mass_loss_percent():
    temp = np.linspace(40.0, 200.0, 321)
    time_min = (temp - 40.0) / 10.0
    # logistic step: 100 → 70, Δm = 30 %
    mass = 100.0 - 30.0 / (1.0 + np.exp(-(temp - 120.0) / 4.0))
    heat = np.zeros_like(temp)
    curve = make_curve_from_arrays(temp, time_min, heat, mass)
    delta = float(curve.mass_pct[0] - curve.mass_pct[-1])
    assert abs(delta - 30.0) < 0.05
