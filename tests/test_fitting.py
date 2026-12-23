"""Multi-peak deconvolution, including Fraser–Suzuki."""

from __future__ import annotations

import numpy as np

from src.core.fitting import fraser_suzuki, perform_deconvolution
from src.core.models import PeakConfig
from tests.conftest import gaussian


def test_two_gaussian_recovery():
    x = np.linspace(50.0, 250.0, 801)
    y = gaussian(x, 3.0, 110.0, 8.0) + gaussian(x, 2.0, 160.0, 10.0)
    peaks = [
        PeakConfig(name="A", center=108.0, tolerance=12.0, sigma=8.0, amplitude=3.0),
        PeakConfig(name="B", center=162.0, tolerance=12.0, sigma=10.0, amplitude=2.0),
    ]
    result, table, metrics, error = perform_deconvolution(
        x, y, peaks, peak_model="gaussian"
    )
    assert error is None
    assert table is not None and metrics is not None
    centers = sorted(table["center"].tolist())
    assert abs(centers[0] - 110.0) < 0.6
    assert abs(centers[1] - 160.0) < 0.6
    areas = table["area"].to_numpy()
    # analytical Gaussian area = height * sigma * sqrt(2π)
    a0 = 3.0 * 8.0 * np.sqrt(2.0 * np.pi)
    a1 = 2.0 * 10.0 * np.sqrt(2.0 * np.pi)
    recovered = sorted(areas.tolist())
    expected = sorted([a0, a1])
    assert abs(recovered[0] - expected[0]) / expected[0] < 0.05
    assert abs(recovered[1] - expected[1]) / expected[1] < 0.05
    assert metrics["R_squared"] > 0.999


def test_fraser_suzuki_center_and_area():
    x = np.linspace(40.0, 220.0, 901)
    y = fraser_suzuki(x, height=2.4, center=135.0, width=14.0, asymmetry=0.18)
    peaks = [
        PeakConfig(
            name="FS",
            center=132.0,
            tolerance=15.0,
            sigma=6.0,
            amplitude=2.2,
            asymmetry=0.1,
        )
    ]
    result, table, metrics, error = perform_deconvolution(
        x, y, peaks, peak_model="fraser_suzuki"
    )
    assert error is None
    assert table is not None
    assert abs(float(table.loc[0, "center"]) - 135.0) < 0.8
    trap = float(np.trapezoid(y, x))
    assert abs(float(table.loc[0, "area"]) - trap) / trap < 0.03
    assert metrics is not None and metrics["R_squared"] > 0.995
