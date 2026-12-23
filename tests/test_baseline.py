"""Baseline methods smoke tests."""

from __future__ import annotations

import numpy as np

from src.core.baseline import compute_baseline
from src.core.models import BaselineSettings
from tests.conftest import gaussian


def test_linear_and_tangential_baselines():
    x = np.linspace(40.0, 200.0, 321)
    y = 0.01 * (x - 40.0) + gaussian(x, 2.0, 120.0, 8.0)
    settings = BaselineSettings(
        method="linear",
        left_window=(40.0, 60.0),
        right_window=(180.0, 200.0),
    )
    corrected, baseline = compute_baseline(x, y, settings)
    assert baseline.shape == y.shape
    assert float(np.max(corrected)) > 1.5

    settings.method = "tangential"
    _c, tang = compute_baseline(x, y, settings)
    assert tang.shape == y.shape

    for method in ("polynomial", "asls", "snip", "rolling_median", "spline", "bezier"):
        settings.method = method
        _corr, base = compute_baseline(x, y, settings)
        assert base.shape == y.shape
        assert np.isfinite(base).all()
