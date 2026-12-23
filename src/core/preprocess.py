"""Blank subtraction and TG mass normalization (Layer 2)."""

from __future__ import annotations

from typing import Optional

import numpy as np

from src.core.models import ThermalCurve
from src.core.parser import compute_dtg


def interpolate_to_grid(
    source_t: np.ndarray,
    source_y: np.ndarray,
    target_t: np.ndarray,
) -> np.ndarray:
    src_t = np.asarray(source_t, dtype=float)
    src_y = np.asarray(source_y, dtype=float)
    dst = np.asarray(target_t, dtype=float)
    order = np.argsort(src_t)
    return np.interp(dst, src_t[order], src_y[order])


def _refresh_dtg(curve: ThermalCurve) -> None:
    dtg_dt, dtg_dT = compute_dtg(curve.mass_pct, curve.time_min, curve.temperature_c)
    curve.dtg_per_min = dtg_dt
    curve.dtg_dT = dtg_dT
    curve.dtg_computed = True


def subtract_blank_curve(
    sample: ThermalCurve,
    blank: ThermalCurve,
    *,
    subtract_tg: bool = True,
    subtract_heat: bool = True,
) -> ThermalCurve:
    """Subtract an empty-crucible curve on the sample temperature grid."""
    if sample.sample_id == blank.sample_id:
        raise ValueError("Нельзя вычитать кривую образца из самой себя.")
    out = sample.copy()
    notes = list(out.warnings)
    if subtract_tg:
        blank_mass = interpolate_to_grid(blank.temperature_c, blank.mass_pct, sample.temperature_c)
        # Keep the sample mass scale: remove blank drift relative to 100 %.
        out.mass_pct = np.asarray(sample.mass_pct, dtype=float) - (blank_mass - 100.0)
        _refresh_dtg(out)
        notes.append("Вычтена ТГ холостого опыта (интерполяция по температуре).")
    if subtract_heat:
        blank_heat = interpolate_to_grid(blank.temperature_c, blank.heat_flow, sample.temperature_c)
        out.heat_flow = np.asarray(sample.heat_flow, dtype=float) - blank_heat
        notes.append("Вычтен тепловой сигнал холостого опыта.")
    out.warnings = notes
    return out


def normalize_mass_at_temperature(
    curve: ThermalCurve,
    t_ref_c: float,
) -> ThermalCurve:
    """Scale Mass/% so that the value at ``t_ref_c`` becomes 100 %."""
    out = curve.copy()
    mass_ref = float(np.interp(float(t_ref_c), out.temperature_c, out.mass_pct))
    if not np.isfinite(mass_ref) or abs(mass_ref) < 1e-12:
        raise ValueError("Масса в опорной точке равна нулю или не определена.")
    out.mass_pct = np.asarray(out.mass_pct, dtype=float) / mass_ref * 100.0
    _refresh_dtg(out)
    out.warnings = list(out.warnings) + [
        f"Масса нормирована к 100 % при T = {float(t_ref_c):.2f} °C."
    ]
    return out


def apply_preprocess(
    sample: ThermalCurve,
    *,
    blank: Optional[ThermalCurve] = None,
    subtract_tg: bool = False,
    subtract_heat: bool = False,
    normalize_mass: bool = False,
    t_ref_c: Optional[float] = None,
) -> ThermalCurve:
    out = sample.copy()
    if blank is not None and (subtract_tg or subtract_heat):
        out = subtract_blank_curve(
            out,
            blank,
            subtract_tg=subtract_tg,
            subtract_heat=subtract_heat,
        )
    if normalize_mass:
        if t_ref_c is None:
            raise ValueError("Для нормировки массы нужна опорная температура.")
        out = normalize_mass_at_temperature(out, float(t_ref_c))
    return out
