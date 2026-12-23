"""Peak fitting / deconvolution with lmfit (Layer 2)."""

from __future__ import annotations

import time
import traceback
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
from lmfit import Model
from lmfit.models import (
    GaussianModel,
    LorentzianModel,
    PseudoVoigtModel,
    VoigtModel,
)

from src.core.analysis import analyze_dsc_peak, mass_loss_in_window
from src.core.models import FitConstraints, PeakConfig
from src.utils.cancel import CancelToken

ProgressCb = Optional[Callable[[int, str], None]]


def fraser_suzuki(
    x: np.ndarray,
    height: float,
    center: float,
    width: float,
    asymmetry: float,
) -> np.ndarray:
    """Fraser–Suzuki peak. ``width`` is the FWHM-like width parameter."""
    x = np.asarray(x, dtype=float)
    a = float(asymmetry)
    w = max(float(width), 1e-9)
    h = float(height)
    c = float(center)
    if abs(a) < 1e-6:
        sigma = w / (2.0 * np.sqrt(2.0 * np.log(2.0)))
        return h * np.exp(-0.5 * ((x - c) / sigma) ** 2)
    arg = 1.0 + 2.0 * a * (x - c) / w
    out = np.zeros_like(x, dtype=float)
    valid = arg > 1e-12
    out[valid] = h * np.exp(-np.log(2.0) * (np.log(arg[valid]) / a) ** 2)
    return out


def fraser_suzuki_model(prefix: str = "") -> Model:
    model = Model(fraser_suzuki, prefix=prefix, independent_vars=["x"])
    model.set_param_hint("height", min=None)
    model.set_param_hint("width", min=1e-6)
    return model


_MODEL_MAP = {
    "gaussian": GaussianModel,
    "lorentzian": LorentzianModel,
    "voigt": VoigtModel,
    "pseudovoigt": PseudoVoigtModel,
}


def _component_area(x: np.ndarray, y: np.ndarray) -> float:
    order = np.argsort(x)
    return float(np.trapezoid(y[order], x[order]))


def perform_deconvolution(
    x: np.ndarray,
    intensity: np.ndarray,
    peak_configs: List[PeakConfig],
    peak_model: str = "pseudovoigt",
    constraints: Optional[FitConstraints] = None,
    cancel: Optional[CancelToken] = None,
    progress: ProgressCb = None,
    allow_negative: bool = False,
) -> Tuple[Optional[Any], Optional[pd.DataFrame], Optional[Dict[str, Any]], Optional[str]]:
    """Fit peaks to an already baseline-corrected curve.

    Returns (lmfit result, peaks dataframe, metrics dict, error_message).
    """
    constraints = constraints or FitConstraints()

    def set_progress(value: int, desc: str) -> None:
        if progress is not None:
            progress(value, desc)

    try:
        set_progress(10, "Проверка входных данных…")
        if not peak_configs:
            return None, None, None, "Не задано ни одного пика."
        if cancel and cancel.is_cancelled:
            return None, None, None, "Подгонка остановлена."

        x = np.asarray(x, dtype=float)
        y = np.asarray(intensity, dtype=float)
        set_progress(40, "Сборка модели…")
        model = None
        for i, _cfg in enumerate(peak_configs):
            prefix = f"p{i}_"
            if peak_model == "fraser_suzuki":
                peak_model_i = fraser_suzuki_model(prefix=prefix)
            else:
                ModelClass = _MODEL_MAP.get(peak_model)
                if ModelClass is None:
                    return None, None, None, f"Неизвестная модель пика: {peak_model}"
                peak_model_i = ModelClass(prefix=prefix)
            model = peak_model_i if model is None else model + peak_model_i

        assert model is not None
        params = model.make_params()
        height_guess = float(np.max(np.abs(y)) * 0.5) if y.size else 1.0
        if not allow_negative and y.size and float(np.median(y)) < 0:
            allow_negative = True
        sign = -1.0 if allow_negative and float(np.min(y)) < -abs(float(np.max(y))) else 1.0

        for i, config in enumerate(peak_configs):
            prefix = f"p{i}_"
            center_guess = float(config.center)
            tolerance = float(config.tolerance)

            if config.fix_center or tolerance <= 0:
                params[f"{prefix}center"].set(value=center_guess, vary=False)
            else:
                params[f"{prefix}center"].set(
                    value=center_guess,
                    min=center_guess - tolerance,
                    max=center_guess + tolerance,
                    vary=True,
                )

            amp0 = config.amplitude if config.amplitude is not None else sign * height_guess
            if f"{prefix}height" in params:
                if allow_negative:
                    params[f"{prefix}height"].set(value=float(amp0))
                else:
                    params[f"{prefix}height"].set(value=float(amp0), min=0)
            elif f"{prefix}amplitude" in params:
                if allow_negative:
                    params[f"{prefix}amplitude"].set(value=float(amp0) * 2.5)
                else:
                    params[f"{prefix}amplitude"].set(value=float(amp0) * 2.5, min=0)

            sigma0 = max(constraints.sigma_min, float(config.sigma))
            vary_sigma = not constraints.enable_fix_fwhm and not config.fix_fwhm
            if f"{prefix}sigma" in params:
                params[f"{prefix}sigma"].set(
                    value=sigma0,
                    min=constraints.sigma_min,
                    max=constraints.sigma_max,
                    vary=vary_sigma,
                )
            if f"{prefix}width" in params:
                width0 = max(constraints.sigma_min, float(config.sigma) * 2.355)
                params[f"{prefix}width"].set(
                    value=width0,
                    min=constraints.sigma_min,
                    max=constraints.sigma_max * 2.355,
                    vary=vary_sigma,
                )
            if f"{prefix}asymmetry" in params:
                params[f"{prefix}asymmetry"].set(
                    value=float(config.asymmetry),
                    min=-0.8,
                    max=0.8,
                )
            if f"{prefix}fraction" in params:
                params[f"{prefix}fraction"].set(
                    value=float(np.clip(config.fraction, 0.0, 1.0)),
                    min=0.0,
                    max=1.0,
                )
            if f"{prefix}gamma" in params:
                params[f"{prefix}gamma"].set(
                    value=sigma0,
                    min=constraints.sigma_min,
                    max=constraints.sigma_max,
                )

        if constraints.shared_sigma and len(peak_configs) > 1:
            for i in range(1, len(peak_configs)):
                if f"p{i}_sigma" in params and "p0_sigma" in params:
                    params[f"p{i}_sigma"].set(expr="p0_sigma")
                if f"p{i}_width" in params and "p0_width" in params:
                    params[f"p{i}_width"].set(expr="p0_width")

        if cancel and cancel.is_cancelled:
            return None, None, None, "Подгонка остановлена."

        set_progress(70, "Подгонка lmfit…")
        t0 = time.time()
        result = model.fit(y, params, x=x)
        fit_time = time.time() - t0

        if cancel and cancel.is_cancelled:
            return None, None, None, "Подгонка остановлена."

        set_progress(90, "Таблица пиков…")
        peak_rows = []
        components = result.eval_components(x=x)
        total_area = 0.0
        areas: List[float] = []
        for i, config in enumerate(peak_configs):
            prefix = f"p{i}_"
            p = result.params
            center = float(p[f"{prefix}center"].value)
            center_err = float(p[f"{prefix}center"].stderr or 0.0)
            if f"{prefix}sigma" in p:
                sigma = float(p[f"{prefix}sigma"].value)
                fwhm = float(p[f"{prefix}fwhm"].value) if f"{prefix}fwhm" in p else 2.355 * sigma
            elif f"{prefix}width" in p:
                fwhm = float(p[f"{prefix}width"].value)
                sigma = fwhm / 2.355
            else:
                sigma = float(config.sigma)
                fwhm = 2.355 * sigma

            if f"{prefix}height" in p:
                height = float(p[f"{prefix}height"].value)
            else:
                amplitude = float(p[f"{prefix}amplitude"].value)
                height = amplitude / (sigma * np.sqrt(2 * np.pi) + 1e-18)

            comp = np.asarray(components.get(prefix, np.zeros_like(y)), dtype=float)
            area = _component_area(x, comp)
            areas.append(area)
            total_area += area
            peak_rows.append(
                {
                    "peak": config.name,
                    "center": round(center, 4),
                    "center_err": round(center_err, 5),
                    "height": round(height, 6),
                    "sigma": round(sigma, 4),
                    "fwhm": round(fwhm, 4),
                    "area": round(area, 6),
                    "asymmetry": round(float(p[f"{prefix}asymmetry"].value), 4)
                    if f"{prefix}asymmetry" in p
                    else None,
                }
            )

        df = pd.DataFrame(peak_rows)
        abs_total = float(np.sum(np.abs(areas))) if areas else 0.0
        if abs_total > 0:
            df["area_percent"] = (np.abs(df["area"]) / abs_total * 100).round(2)
        else:
            df["area_percent"] = 0.0

        residuals = result.residual
        rmse = float(np.sqrt(np.mean(residuals**2)))
        ss_res = float(np.sum(residuals**2))
        ss_tot = float(np.sum((y - np.mean(y)) ** 2))
        r_squared = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
        yhat = np.asarray(result.best_fit, dtype=float)
        if y.size > 1 and np.std(y) > 0 and np.std(yhat) > 0:
            r_corr = float(np.corrcoef(y, yhat)[0, 1])
        else:
            r_corr = 0.0

        metrics = {
            "chi_square": float(result.redchi) if result.redchi is not None else None,
            "rmse": rmse,
            "R": r_corr,
            "R_squared": r_squared,
            "total_area": float(total_area),
            "n_iterations": int(result.nfev),
            "fit_time_s": fit_time,
            "success": bool(result.success),
            "message": str(result.message),
            "peak_model": peak_model,
            "best_fit": yhat,
            "components": {k: np.asarray(v, dtype=float) for k, v in components.items()},
        }
        set_progress(100, "Готово")
        return result, df, metrics, None
    except Exception as exc:  # noqa: BLE001 — surface to UI
        return None, None, None, f"{exc}\n{traceback.format_exc()}"


def _stage_bounds_from_component(
    x: np.ndarray,
    comp: np.ndarray,
    time_min: np.ndarray,
    peak: pd.Series,
    area_unit: str,
) -> tuple[float, float, float]:
    try:
        analysis = analyze_dsc_peak(
            x,
            comp,
            np.zeros_like(comp),
            time_min if len(time_min) == len(x) else np.linspace(0, 1, len(x)),
            exo_up=float(peak["height"]) >= 0,
            area_unit=area_unit,
        )
        return analysis.t_onset_c, analysis.t_peak_c, analysis.t_endset_c
    except Exception:
        t_pk = float(peak["center"])
        half = 0.5 * float(peak["fwhm"] or 10.0)
        return t_pk - 2 * half, t_pk, t_pk + 2 * half


def project_stages_across_curves(
    stages: pd.DataFrame,
    *,
    temperature_c: np.ndarray,
    mass_pct: np.ndarray,
    time_min: np.ndarray,
    dsc_signal: Optional[np.ndarray] = None,
    dsc_baseline: Optional[np.ndarray] = None,
    dtg_signal: Optional[np.ndarray] = None,
    area_unit: str = "J/g",
    source_channel: str = "dtg",
) -> pd.DataFrame:
    """Fill TG Δm and DSC/DTA ΔH for every stage using shared temperature bounds."""
    rows = []
    t = np.asarray(temperature_c, dtype=float)
    for _, stage in stages.iterrows():
        t_on = float(stage["t_onset_c"])
        t_pk = float(stage["t_peak_c"])
        t_end = float(stage["t_endset_c"])
        t_lo, t_hi = (t_on, t_end) if t_on <= t_end else (t_end, t_on)
        delta_m = mass_loss_in_window(t, mass_pct, t_lo, t_hi)
        delta_h = None
        if dsc_signal is not None:
            mask = (t >= t_lo) & (t <= t_hi)
            if np.count_nonzero(mask) >= 2:
                y = np.asarray(dsc_signal, dtype=float)[mask]
                if dsc_baseline is not None:
                    y = y - np.asarray(dsc_baseline, dtype=float)[mask]
                delta_h = float(np.trapezoid(y, np.asarray(time_min, dtype=float)[mask] * 60.0))
        dtg_area = None
        if dtg_signal is not None:
            mask = (t >= t_lo) & (t <= t_hi)
            if np.count_nonzero(mask) >= 2:
                dtg_area = float(
                    np.trapezoid(
                        np.asarray(dtg_signal, dtype=float)[mask],
                        t[mask],
                    )
                )
        rows.append(
            {
                "stage": stage.get("stage"),
                "t_onset_c": round(t_on, 3),
                "t_peak_c": round(t_pk, 3),
                "t_endset_c": round(t_end, 3),
                "area": stage.get("area"),
                "share_pct": stage.get("share_pct"),
                "delta_m_pct": round(float(delta_m), 4),
                "delta_h": None if delta_h is None else round(float(delta_h), 4),
                "delta_h_unit": area_unit,
                "dtg_area": None if dtg_area is None else round(float(dtg_area), 4),
                "source_channel": source_channel,
                "projected_to": "dsc" if source_channel == "dtg" else "dtg",
            }
        )
    return pd.DataFrame(rows)


def build_stages_table(
    peaks: pd.DataFrame,
    x: np.ndarray,
    components: Dict[str, np.ndarray],
    *,
    temperature_c: np.ndarray,
    mass_pct: np.ndarray,
    time_min: np.ndarray,
    dsc_signal: Optional[np.ndarray] = None,
    dsc_baseline: Optional[np.ndarray] = None,
    dtg_signal: Optional[np.ndarray] = None,
    area_unit: str = "J/g",
    source_channel: str = "dtg",
) -> pd.DataFrame:
    """Link each resolved stage to TG mass loss and DSC/DTA enthalpy."""
    rows = []
    x = np.asarray(x, dtype=float)
    for i, peak in peaks.iterrows():
        prefix = f"p{int(i)}_"
        comp = np.asarray(components.get(prefix, np.zeros_like(x)), dtype=float)
        t_on, t_pk, t_end = _stage_bounds_from_component(x, comp, time_min, peak, area_unit)
        rows.append(
            {
                "stage": peak["peak"],
                "t_onset_c": round(float(t_on), 3),
                "t_peak_c": round(float(t_pk), 3),
                "t_endset_c": round(float(t_end), 3),
                "area": peak["area"],
                "share_pct": peak["area_percent"],
            }
        )
    base = pd.DataFrame(rows)
    return project_stages_across_curves(
        base,
        temperature_c=temperature_c,
        mass_pct=mass_pct,
        time_min=time_min,
        dsc_signal=dsc_signal,
        dsc_baseline=dsc_baseline,
        dtg_signal=dtg_signal,
        area_unit=area_unit,
        source_channel=source_channel,
    )
