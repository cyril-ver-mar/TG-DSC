"""Heat-flow calibration helpers (Layer 2)."""

from __future__ import annotations

from typing import Optional, Sequence

import numpy as np

from src.core.models import ThermalCurve

SENSZERO_TOL = 1e-6


def sensitivity_is_unity(sensitivity: np.ndarray, tol: float = 1e-3) -> bool:
    sens = np.asarray(sensitivity, dtype=float)
    if sens.size == 0:
        return True
    return bool(np.nanmax(np.abs(sens - 1.0)) <= tol)


def is_uncalibrated_dta(curve: ThermalCurve) -> bool:
    if curve.heat_flow_kind != "dta":
        return False
    meta = str(curve.metadata.get("SENSITIVITY", "")).upper()
    if "SENSZERO" in meta:
        return True
    return sensitivity_is_unity(curve.sensitivity)


def evaluate_sensitivity_polynomial(
    temperature_c: np.ndarray,
    coefficients: Sequence[float],
) -> np.ndarray:
    """S(T) with coefficients in numpy order (highest degree first) or constant [S]."""
    coeffs = [float(c) for c in coefficients]
    if not coeffs:
        raise ValueError("Нужен хотя бы один коэффициент чувствительности S(T).")
    return np.polyval(coeffs, np.asarray(temperature_c, dtype=float))


def heat_flow_mw_per_mg(
    curve: ThermalCurve,
    *,
    sensitivity_factor: Optional[float] = None,
    sensitivity_poly: Optional[Sequence[float]] = None,
) -> tuple[np.ndarray, str]:
    """Return heat flow in mW/mg and a unit label.

    DSC is already mW/mg. Calibrated DTA is divided by Sensit./(uV/mW).
    Uncalibrated DTA needs a user factor or polynomial; otherwise the raw
    µV/mg signal is returned with unit ``uV/mg``.
    """
    y = np.asarray(curve.heat_flow, dtype=float)
    if curve.heat_flow_kind == "dsc":
        return y.copy(), "mW/mg"

    if sensitivity_poly:
        sens = evaluate_sensitivity_polynomial(curve.temperature_c, sensitivity_poly)
        if np.any(np.abs(sens) < 1e-12):
            raise ValueError("Полином S(T) обращается в ноль — деление невозможно.")
        return y / sens, "mW/mg"

    if sensitivity_factor is not None:
        if abs(float(sensitivity_factor)) < 1e-12:
            raise ValueError("Коэффициент чувствительности не должен быть нулём.")
        return y / float(sensitivity_factor), "mW/mg"

    if not is_uncalibrated_dta(curve):
        sens = np.asarray(curve.sensitivity, dtype=float)
        if np.any(np.abs(sens) < 1e-12):
            raise ValueError("В столбце чувствительности есть нули.")
        return y / sens, "mW/mg"

    return y.copy(), "uV/mg"
