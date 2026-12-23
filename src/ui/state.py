"""Session defaults, pending widget keys, sample switching (Layer 5)."""

from __future__ import annotations

from typing import Any, Dict, Optional

import streamlit as st

from src.core.models import ThermalCurve

SESSION_DEFAULTS: Dict[str, Any] = {
    "curves": [],
    "active_id": None,
    "overlay_ids": [],
    "exo_up": True,
    "sensitivity_factor": None,
    "sensitivity_poly_text": "",
    "smooth_method": "none",
    "smooth_window": 7,
    "smooth_applied": {},
    "baseline_channel": "dsc",
    "baseline_settings": None,
    "baseline_applied": {},
    "preview_baseline": None,
    "preview_smooth": None,
    "dsc_result": None,
    "tg_result": None,
    "fit_peaks_table": None,
    "fit_result": None,
    "fit_cancel": False,
    "plot_invert_x": False,
    "viewer_ranges_initialized": False,
    "lang": "ru",
    "preprocess_applied": {},
    "preview_preprocess": None,
}


def init_session_state() -> None:
    for key, value in SESSION_DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = value if not isinstance(value, (dict, list)) else (
                dict(value) if isinstance(value, dict) else list(value)
            )


def apply_pending(widget_key: str) -> None:
    pending = f"{widget_key}_pending"
    if pending in st.session_state:
        st.session_state[widget_key] = st.session_state.pop(pending)


def queue_value(widget_key: str, value: Any) -> None:
    st.session_state[f"{widget_key}_pending"] = value


def curves() -> list[ThermalCurve]:
    return list(st.session_state.get("curves") or [])


def working_curves() -> list[ThermalCurve]:
    out: list[ThermalCurve] = []
    for curve in curves():
        working = get_curve(curve.sample_id)
        if working is not None:
            out.append(working)
    return out


def get_raw_curve(sample_id: Optional[str] = None) -> Optional[ThermalCurve]:
    sid = sample_id or st.session_state.get("active_id")
    for curve in curves():
        if curve.sample_id == sid:
            return curve
    items = curves()
    return items[0] if items else None


def get_curve(sample_id: Optional[str] = None) -> Optional[ThermalCurve]:
    raw = get_raw_curve(sample_id)
    if raw is None:
        return None
    preview = st.session_state.get("preview_preprocess")
    if preview and preview.get("sample_id") == raw.sample_id:
        return ThermalCurve.from_serializable(preview["curve"])
    applied = (st.session_state.get("preprocess_applied") or {}).get(raw.sample_id)
    if applied:
        return ThermalCurve.from_serializable(applied["curve"])
    return raw


def clear_transient_analysis() -> None:
    st.session_state["preview_baseline"] = None
    st.session_state["preview_smooth"] = None
    st.session_state["dsc_result"] = None
    st.session_state["tg_result"] = None
    st.session_state["fit_result"] = None
    st.session_state["preview_preprocess"] = None
    st.session_state["viewer_ranges_initialized"] = False


def set_active(sample_id: str) -> None:
    if st.session_state.get("active_id") != sample_id:
        st.session_state["active_id"] = sample_id
        clear_transient_analysis()


def add_curves(new_curves: list[ThermalCurve]) -> None:
    existing = curves()
    existing.extend(new_curves)
    st.session_state["curves"] = existing
    if new_curves and not st.session_state.get("active_id"):
        st.session_state["active_id"] = new_curves[0].sample_id
    overlay = list(st.session_state.get("overlay_ids") or [])
    for curve in new_curves:
        if curve.sample_id not in overlay:
            overlay.append(curve.sample_id)
    st.session_state["overlay_ids"] = overlay


def applied_baseline(sample_id: str, channel: str):
    store = st.session_state.get("baseline_applied") or {}
    return (store.get(sample_id) or {}).get(channel)


def set_applied_baseline(sample_id: str, channel: str, payload: dict) -> None:
    store = dict(st.session_state.get("baseline_applied") or {})
    per = dict(store.get(sample_id) or {})
    per[channel] = payload
    store[sample_id] = per
    st.session_state["baseline_applied"] = store


def working_signal(curve: ThermalCurve, channel: str):
    applied = applied_baseline(curve.sample_id, channel)
    smooth_store = st.session_state.get("smooth_applied") or {}
    smoothed = (smooth_store.get(curve.sample_id) or {}).get(channel)
    if applied is not None:
        y = applied["corrected"]
        baseline = applied["baseline"]
    else:
        if channel == "tg":
            y = curve.mass_pct
        elif channel == "dtg":
            y = curve.dtg_per_min
        else:
            y = curve.heat_flow
        baseline = None
    if smoothed is not None and applied is None:
        y = smoothed
    return y, baseline
