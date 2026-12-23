"""Automatic peak seeding for stage deconvolution (Layer 2)."""

from __future__ import annotations

from typing import List

import numpy as np
import pandas as pd
from scipy.signal import find_peaks

from src.core.models import PeakConfig


def seed_peak_table(
    temperature_c: np.ndarray,
    signal: np.ndarray,
    *,
    prominence: float = 0.05,
    min_distance_c: float = 15.0,
    max_peaks: int = 8,
) -> pd.DataFrame:
    """Return an editable peak table from ``scipy.signal.find_peaks``."""
    x = np.asarray(temperature_c, dtype=float)
    y = np.asarray(signal, dtype=float)
    if x.size < 3:
        raise ValueError("Для поиска пиков нужно не меньше трёх точек.")
    median_dt = float(np.median(np.abs(np.diff(x)))) if x.size > 1 else 1.0
    distance = max(1, int(round(float(min_distance_c) / max(median_dt, 1e-9))))
    work = y.copy()
    # Mass-loss DTG is negative: seed on the inverted curve.
    if float(np.nanmin(work)) < 0 and abs(float(np.nanmin(work))) > abs(float(np.nanmax(work))):
        work = -work
    idx, props = find_peaks(work, prominence=max(float(prominence), 0.0), distance=distance)
    if idx.size == 0:
        # Fall back to the global extremum so the editor is never empty.
        idx = np.array([int(np.nanargmax(work))])
        prominences = np.array([float(np.nanmax(work) - np.nanmedian(work))])
    else:
        prominences = np.asarray(props.get("prominences", np.ones(idx.size)), dtype=float)
    order = np.argsort(prominences)[::-1][: max(1, int(max_peaks))]
    idx = idx[order]
    idx = idx[np.argsort(x[idx])]
    rows = []
    span = float(np.nanmax(x) - np.nanmin(x))
    default_sigma = max(span / 20.0, median_dt * 1.5, 2.0)
    for i, peak_i in enumerate(idx, start=1):
        rows.append(
            {
                "name": f"Стадия {i}",
                "center": float(x[peak_i]),
                "tolerance": max(10.0, 2.0 * median_dt),
                "sigma": default_sigma,
                "amplitude": float(work[peak_i]),
                "fraction": 0.5,
                "asymmetry": 0.1,
                "fix_center": False,
                "fix_fwhm": False,
            }
        )
    return pd.DataFrame(rows)


def configs_from_seed_table(table: pd.DataFrame) -> List[PeakConfig]:
    configs: List[PeakConfig] = []
    for i, row in table.iterrows():
        configs.append(
            PeakConfig(
                name=str(row.get("name") or f"Стадия {int(i) + 1}"),
                center=float(row["center"]),
                tolerance=float(row.get("tolerance", 10.0)),
                sigma=float(row.get("sigma", 8.0)),
                amplitude=None if pd.isna(row.get("amplitude")) else float(row.get("amplitude")),
            )
        )
    return configs
