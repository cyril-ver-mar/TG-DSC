"""Enthalpy, DSC onset/endset, and TG step analysis (Layer 2)."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, Optional, Sequence, Tuple

import numpy as np

from src.core.calibration import heat_flow_mw_per_mg, is_uncalibrated_dta
from src.core.models import ThermalCurve


@dataclass
class IntegralResult:
    area: float
    unit: str
    t_start_c: float
    t_end_c: float
    exo_up: bool
    calibrated: bool

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class PeakAnalysis:
    t_onset_c: float
    t_peak_c: float
    t_endset_c: float
    peak_height: float
    area: float
    area_unit: str
    left_inflection_c: float
    right_inflection_c: float
    bound_left_c: float
    bound_right_c: float
    left_inflection_y: float = 0.0
    right_inflection_y: float = 0.0
    left_slope: float = 0.0
    right_slope: float = 0.0
    onset_y: float = 0.0
    endset_y: float = 0.0
    peak_y: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class TgStepResult:
    t_onset_c: float
    t_endset_c: float
    t_mid_c: float
    delta_m_pct: float
    residual_mass_pct: float
    mass_before_pct: float
    mass_after_pct: float
    dtg_peak_c: Optional[float] = None
    pre_slope: float = 0.0
    pre_intercept: float = 0.0
    post_slope: float = 0.0
    post_intercept: float = 0.0
    mid_slope: float = 0.0
    mid_y: float = 0.0
    onset_y: float = 0.0
    endset_y: float = 0.0
    bound_left_c: float = 0.0
    bound_right_c: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def tangent_segment(
    x0: float,
    y0: float,
    slope: float,
    x_left: float,
    x_right: float,
) -> Tuple[np.ndarray, np.ndarray]:
    xs = np.array([float(x_left), float(x_right)], dtype=float)
    ys = float(y0) + float(slope) * (xs - float(x0))
    return xs, ys


def _slice_bounds(
    x: np.ndarray,
    left: Optional[float],
    right: Optional[float],
) -> np.ndarray:
    mask = np.ones(x.shape, dtype=bool)
    if left is not None:
        mask &= x >= min(left, right if right is not None else left)
    if right is not None:
        mask &= x <= max(right, left if left is not None else right)
    if np.count_nonzero(mask) < 2:
        raise ValueError("В выбранных границах меньше двух точек.")
    return mask


def apply_exo_orientation(y: np.ndarray, exo_up: bool, file_exo_sign: int) -> np.ndarray:
    """Flip the signal when the requested exo direction disagrees with #EXO."""
    wanted = 1 if exo_up else -1
    if wanted == file_exo_sign:
        return np.asarray(y, dtype=float).copy()
    return -np.asarray(y, dtype=float)


def integrate_vs_time(
    time_min: np.ndarray,
    y: np.ndarray,
    baseline: Optional[np.ndarray] = None,
) -> float:
    """∫(y − baseline) dt with time converted from minutes to seconds."""
    t_s = np.asarray(time_min, dtype=float) * 60.0
    signal = np.asarray(y, dtype=float)
    if baseline is not None:
        signal = signal - np.asarray(baseline, dtype=float)
    order = np.argsort(t_s)
    return float(np.trapezoid(signal[order], t_s[order]))


def integrate_enthalpy(
    curve: ThermalCurve,
    *,
    baseline: Optional[np.ndarray] = None,
    t_start_c: Optional[float] = None,
    t_end_c: Optional[float] = None,
    exo_up: bool = True,
    sensitivity_factor: Optional[float] = None,
    sensitivity_poly: Optional[Sequence[float]] = None,
    axis: str = "temperature",
) -> IntegralResult:
    x = curve.temperature_c if axis == "temperature" else curve.time_min
    mask = _slice_bounds(np.asarray(x, dtype=float), t_start_c, t_end_c)
    y, unit = heat_flow_mw_per_mg(
        curve,
        sensitivity_factor=sensitivity_factor,
        sensitivity_poly=sensitivity_poly,
    )
    y = apply_exo_orientation(y, exo_up=exo_up, file_exo_sign=curve.exo_sign)
    base = None
    if baseline is not None:
        base = apply_exo_orientation(baseline, exo_up=exo_up, file_exo_sign=curve.exo_sign)
        if base.shape != curve.heat_flow.shape:
            raise ValueError("Длина базовой линии не совпадает с кривой.")
        base = base[mask]
    area = integrate_vs_time(curve.time_min[mask], y[mask], base)
    calibrated = unit == "mW/mg"
    out_unit = "J/g" if calibrated else "uV*s/mg"
    t_vals = curve.temperature_c[mask]
    return IntegralResult(
        area=area,
        unit=out_unit,
        t_start_c=float(np.min(t_vals)),
        t_end_c=float(np.max(t_vals)),
        exo_up=exo_up,
        calibrated=calibrated,
    )


def _interp_x(x: np.ndarray, y: np.ndarray, x0: float) -> float:
    return float(np.interp(x0, x, y))


def _line_intersection(
    x1: float,
    y1: float,
    slope1: float,
    x2: float,
    y2: float,
    slope2: float,
) -> Tuple[float, float]:
    if abs(slope1 - slope2) < 1e-15:
        return float("nan"), float("nan")
    # y1 + s1 (x - x1) = y2 + s2 (x - x2)
    x = (y2 - y1 + slope1 * x1 - slope2 * x2) / (slope1 - slope2)
    y = y1 + slope1 * (x - x1)
    return float(x), float(y)


def _tangent_at(x: np.ndarray, y: np.ndarray, index: int) -> Tuple[float, float, float]:
    i = int(np.clip(index, 1, len(x) - 2))
    slope = float((y[i + 1] - y[i - 1]) / (x[i + 1] - x[i - 1] + 1e-18))
    return float(x[i]), float(y[i]), slope


def analyze_dsc_peak(
    temperature_c: np.ndarray,
    heat_flow: np.ndarray,
    baseline: np.ndarray,
    time_min: np.ndarray,
    *,
    t_start_c: Optional[float] = None,
    t_end_c: Optional[float] = None,
    exo_up: bool = True,
    area_unit: str = "J/g",
) -> PeakAnalysis:
    """Proteus-style onset/endset: inflection tangents vs baseline."""
    t = np.asarray(temperature_c, dtype=float)
    y = np.asarray(heat_flow, dtype=float)
    base = np.asarray(baseline, dtype=float)
    mask = _slice_bounds(t, t_start_c, t_end_c)
    t_w, y_w, b_w = t[mask], y[mask], base[mask]
    time_w = np.asarray(time_min, dtype=float)[mask]
    signal = y_w - b_w
    if not exo_up:
        # peak search uses the visual orientation
        search = -signal
    else:
        search = signal
    peak_i = int(np.argmax(search))
    t_peak = float(t_w[peak_i])
    peak_height = float(signal[peak_i])

    dy = np.gradient(signal, t_w)
    left_region = np.arange(1, max(2, peak_i))
    right_region = np.arange(min(len(t_w) - 2, peak_i + 1), len(t_w) - 1)
    if left_region.size == 0:
        left_i = max(1, peak_i)
    else:
        left_i = int(left_region[np.argmax(np.abs(dy[left_region]))])
    if right_region.size == 0:
        right_i = min(len(t_w) - 2, peak_i)
    else:
        right_i = int(right_region[np.argmax(np.abs(dy[right_region]))])

    x_l, y_l, s_l = _tangent_at(t_w, signal, left_i)
    x_r, y_r, s_r = _tangent_at(t_w, signal, right_i)
    # baseline in residual space is ~0; intersect tangent with y=0
    t_onset = x_l - y_l / s_l if abs(s_l) > 1e-15 else float(t_w[0])
    t_endset = x_r - y_r / s_r if abs(s_r) > 1e-15 else float(t_w[-1])
    y_left_abs = float(y_w[left_i])
    y_right_abs = float(y_w[right_i])
    slope_left_abs = float(np.gradient(y_w, t_w)[left_i])
    slope_right_abs = float(np.gradient(y_w, t_w)[right_i])
    onset_y = float(np.interp(t_onset, t_w, b_w))
    endset_y = float(np.interp(t_endset, t_w, b_w))
    peak_y = float(y_w[peak_i])

    area = integrate_vs_time(time_w, signal, None)
    return PeakAnalysis(
        t_onset_c=float(t_onset),
        t_peak_c=t_peak,
        t_endset_c=float(t_endset),
        peak_height=peak_height,
        area=area,
        area_unit=area_unit,
        left_inflection_c=x_l,
        right_inflection_c=x_r,
        bound_left_c=float(t_w[0]),
        bound_right_c=float(t_w[-1]),
        left_inflection_y=y_left_abs,
        right_inflection_y=y_right_abs,
        left_slope=slope_left_abs,
        right_slope=slope_right_abs,
        onset_y=onset_y,
        endset_y=endset_y,
        peak_y=peak_y,
    )


def _fit_plateau(x: np.ndarray, y: np.ndarray) -> Tuple[float, float]:
    if x.size < 2:
        return 0.0, float(y[0]) if y.size else 0.0
    slope, intercept = np.polyfit(x, y, 1)
    return float(slope), float(intercept)


def analyze_tg_step(
    temperature_c: np.ndarray,
    mass_pct: np.ndarray,
    dtg_per_min: Optional[np.ndarray] = None,
    *,
    t_start_c: Optional[float] = None,
    t_end_c: Optional[float] = None,
    plateau_fraction: float = 0.18,
) -> TgStepResult:
    """TG step: pre/post tangents vs steepest-slope tangent."""
    t = np.asarray(temperature_c, dtype=float)
    m = np.asarray(mass_pct, dtype=float)
    mask = _slice_bounds(t, t_start_c, t_end_c)
    t_w, m_w = t[mask], m[mask]
    n = t_w.size
    n_plat = max(2, int(round(n * plateau_fraction)))
    slope_pre, intercept_pre = _fit_plateau(t_w[:n_plat], m_w[:n_plat])
    slope_post, intercept_post = _fit_plateau(t_w[-n_plat:], m_w[-n_plat:])

    dm_dt = np.gradient(m_w, t_w)
    # mass loss → most negative slope
    mid_i = int(np.argmin(dm_dt))
    x_m, y_m, s_m = _tangent_at(t_w, m_w, mid_i)

    t_onset, y_onset = _line_intersection(
        float(t_w[0]),
        intercept_pre + slope_pre * float(t_w[0]),
        slope_pre,
        x_m,
        y_m,
        s_m,
    )
    t_endset, y_endset = _line_intersection(
        float(t_w[-1]),
        intercept_post + slope_post * float(t_w[-1]),
        slope_post,
        x_m,
        y_m,
        s_m,
    )

    mass_before = float(np.median(m_w[:n_plat]))
    mass_after = float(np.median(m_w[-n_plat:]))
    dtg_peak = None
    if dtg_per_min is not None:
        dtg_w = np.asarray(dtg_per_min, dtype=float)[mask]
        dtg_peak = float(t_w[int(np.argmin(dtg_w))])

    return TgStepResult(
        t_onset_c=float(t_onset),
        t_endset_c=float(t_endset),
        t_mid_c=float(t_w[mid_i]),
        delta_m_pct=mass_before - mass_after,
        residual_mass_pct=float(m_w[-1]),
        mass_before_pct=mass_before,
        mass_after_pct=mass_after,
        dtg_peak_c=dtg_peak,
        pre_slope=slope_pre,
        pre_intercept=intercept_pre,
        post_slope=slope_post,
        post_intercept=intercept_post,
        mid_slope=s_m,
        mid_y=y_m,
        onset_y=float(y_onset),
        endset_y=float(y_endset),
        bound_left_c=float(t_w[0]),
        bound_right_c=float(t_w[-1]),
    )


def mass_loss_in_window(
    temperature_c: np.ndarray,
    mass_pct: np.ndarray,
    t_start_c: float,
    t_end_c: float,
) -> float:
    t = np.asarray(temperature_c, dtype=float)
    m = np.asarray(mass_pct, dtype=float)
    m0 = float(np.interp(t_start_c, t, m))
    m1 = float(np.interp(t_end_c, t, m))
    return m0 - m1


def default_axis_windows(curve: ThermalCurve) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    t = curve.temperature_c
    span = float(t.max() - t.min())
    width = max(span * 0.08, float(curve.median_delta_t_c) * 2.0, 5.0)
    left = (float(t.min()), float(t.min() + width))
    right = (float(t.max() - width), float(t.max()))
    return left, right


def curve_is_uncalibrated(curve: ThermalCurve) -> bool:
    return is_uncalibrated_dta(curve)
