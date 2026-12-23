"""Baseline, smoothing, integration orchestration (Layer 4)."""

from __future__ import annotations

from typing import Any, Dict, Optional, Sequence

import numpy as np

from src.core.analysis import (
    analyze_dsc_peak,
    analyze_tg_step,
    apply_exo_orientation,
    curve_is_uncalibrated,
    default_axis_windows,
    integrate_enthalpy,
)
from src.core.baseline import compute_baseline
from src.core.calibration import heat_flow_mw_per_mg
from src.core.models import BaselineSettings, ThermalCurve
from src.core.smoothing import smooth_curve


def channel_xy(curve: ThermalCurve, channel: str) -> tuple[np.ndarray, np.ndarray, str]:
    x = np.asarray(curve.temperature_c, dtype=float)
    if channel == "tg":
        return x, np.asarray(curve.mass_pct, dtype=float), "mass"
    if channel == "dtg":
        return x, np.asarray(curve.dtg_per_min, dtype=float), "dtg"
    if channel == "dsc":
        return x, np.asarray(curve.heat_flow, dtype=float), "heat"
    raise ValueError(f"Неизвестный канал: {channel}")


def preview_smooth(
    y: np.ndarray,
    method: str,
    window_size: int,
    savgol_poly: int = 2,
) -> np.ndarray:
    return smooth_curve(y, method=method, window_size=window_size, savgol_poly=savgol_poly)


def preview_baseline(
    curve: ThermalCurve,
    channel: str,
    settings: BaselineSettings,
    y_override: Optional[np.ndarray] = None,
) -> Dict[str, Any]:
    x, y, _kind = channel_xy(curve, channel)
    if y_override is not None:
        y = np.asarray(y_override, dtype=float)
    corrected, baseline = compute_baseline(x, y, settings)
    return {
        "x": x,
        "y": y,
        "baseline": baseline,
        "corrected": corrected,
        "settings": settings.to_dict(),
        "channel": channel,
    }


def working_heat_flow(
    curve: ThermalCurve,
    *,
    exo_up: bool,
    sensitivity_factor: Optional[float] = None,
    sensitivity_poly: Optional[Sequence[float]] = None,
) -> tuple[np.ndarray, str, bool]:
    y, unit = heat_flow_mw_per_mg(
        curve,
        sensitivity_factor=sensitivity_factor,
        sensitivity_poly=sensitivity_poly,
    )
    y = apply_exo_orientation(y, exo_up=exo_up, file_exo_sign=curve.exo_sign)
    calibrated = unit == "mW/mg"
    return y, ("mW/mg" if calibrated else "uV/mg"), calibrated


def run_dsc_integration(
    curve: ThermalCurve,
    *,
    baseline: Optional[np.ndarray],
    t_start_c: float,
    t_end_c: float,
    exo_up: bool,
    sensitivity_factor: Optional[float] = None,
    sensitivity_poly: Optional[Sequence[float]] = None,
) -> Dict[str, Any]:
    y, unit, calibrated = working_heat_flow(
        curve,
        exo_up=exo_up,
        sensitivity_factor=sensitivity_factor,
        sensitivity_poly=sensitivity_poly,
    )
    base = np.zeros_like(y) if baseline is None else np.asarray(baseline, dtype=float)
    if baseline is not None:
        base = apply_exo_orientation(base, exo_up=exo_up, file_exo_sign=curve.exo_sign)
        # If baseline was computed on raw heat_flow, orientation already applied above
        # only when the stored baseline matches raw orientation. Stored baselines are raw.
    integral = integrate_enthalpy(
        curve,
        baseline=baseline,
        t_start_c=t_start_c,
        t_end_c=t_end_c,
        exo_up=exo_up,
        sensitivity_factor=sensitivity_factor,
        sensitivity_poly=sensitivity_poly,
    )
    peak = analyze_dsc_peak(
        curve.temperature_c,
        y,
        apply_exo_orientation(
            np.zeros_like(y) if baseline is None else baseline,
            exo_up=exo_up,
            file_exo_sign=curve.exo_sign,
        ),
        curve.time_min,
        t_start_c=t_start_c,
        t_end_c=t_end_c,
        exo_up=True,  # y already oriented
        area_unit=integral.unit,
    )
    peak.area = integral.area
    peak.area_unit = integral.unit
    base_plot = apply_exo_orientation(
        np.zeros_like(y) if baseline is None else baseline,
        exo_up=exo_up,
        file_exo_sign=curve.exo_sign,
    )
    return {
        "peak": peak.to_dict(),
        "integral": integral.to_dict(),
        "calibrated": calibrated,
        "signal_unit": unit,
        "uncalibrated_dta": curve_is_uncalibrated(curve) and not calibrated,
        "heat_flow": y,
        "baseline": base_plot,
        "temperature_c": np.asarray(curve.temperature_c, dtype=float),
    }


def run_tg_step(
    curve: ThermalCurve,
    *,
    t_start_c: float,
    t_end_c: float,
) -> Dict[str, Any]:
    result = analyze_tg_step(
        curve.temperature_c,
        curve.mass_pct,
        curve.dtg_per_min,
        t_start_c=t_start_c,
        t_end_c=t_end_c,
    )
    return result.to_dict()


def suggested_windows(curve: ThermalCurve) -> Dict[str, list]:
    left, right = default_axis_windows(curve)
    return {"left": list(left), "right": list(right)}
