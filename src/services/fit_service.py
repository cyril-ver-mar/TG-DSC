"""Deconvolution use-case (Layer 4)."""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional

import numpy as np
import pandas as pd

from src.core.fitting import build_stages_table, perform_deconvolution
from src.core.models import FitConstraints, PeakConfig, ThermalCurve
from src.utils.cancel import CancelToken


def run_fit(
    curve: ThermalCurve,
    y: np.ndarray,
    peaks: List[PeakConfig],
    *,
    peak_model: str,
    constraints: Optional[FitConstraints] = None,
    cancel: Optional[CancelToken] = None,
    progress: Optional[Callable[[int, str], None]] = None,
    dsc_signal: Optional[np.ndarray] = None,
    dsc_baseline: Optional[np.ndarray] = None,
    area_unit: str = "J/g",
    allow_negative: bool = False,
    source_channel: str = "dtg",
) -> Dict[str, Any]:
    result, table, metrics, error = perform_deconvolution(
        curve.temperature_c,
        y,
        peaks,
        peak_model=peak_model,
        constraints=constraints,
        cancel=cancel,
        progress=progress,
        allow_negative=allow_negative,
    )
    if error:
        return {"error": error}
    assert table is not None and metrics is not None
    stages = build_stages_table(
        table,
        curve.temperature_c,
        metrics.get("components") or {},
        temperature_c=curve.temperature_c,
        mass_pct=curve.mass_pct,
        time_min=curve.time_min,
        dsc_signal=dsc_signal,
        dsc_baseline=dsc_baseline,
        dtg_signal=curve.dtg_per_min,
        area_unit=area_unit,
        source_channel=source_channel,
    )
    serial_metrics = {
        k: v
        for k, v in metrics.items()
        if k not in {"best_fit", "components"}
    }
    return {
        "peaks": table,
        "stages": stages,
        "metrics": serial_metrics,
        "best_fit": metrics["best_fit"],
        "components": metrics["components"],
        "error": None,
    }


def peaks_from_editor(rows: pd.DataFrame) -> List[PeakConfig]:
    configs: List[PeakConfig] = []
    for i, row in rows.iterrows():
        name = str(row.get("name") or row.get("peak") or f"Пик {int(i) + 1}")
        configs.append(
            PeakConfig(
                name=name,
                center=float(row.get("center", 0.0)),
                tolerance=float(row.get("tolerance", 5.0)),
                sigma=float(row.get("sigma", 8.0)),
                amplitude=None
                if pd.isna(row.get("amplitude"))
                else float(row.get("amplitude")),
                fraction=float(row.get("fraction", 0.5) or 0.5),
                asymmetry=float(row.get("asymmetry", 0.1) or 0.1),
                fix_center=bool(row.get("fix_center", False)),
                fix_fwhm=bool(row.get("fix_fwhm", False)),
            )
        )
    return configs
