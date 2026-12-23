"""NETZSCH-style DSC peak and TG step integration."""

from __future__ import annotations

import src.ui.bootstrap  # noqa: F401

import numpy as np
import pandas as pd
import streamlit as st

from src.core.calibration import is_uncalibrated_dta
from src.services.analysis_service import run_dsc_integration, run_tg_step
from src.ui.components.help import labeled_help
from src.ui.components.plots import workspace_figure
from src.ui.state import applied_baseline, get_curve
from src.utils.i18n import t


st.header("Интегрирование")
curve = get_curve()
if curve is None:
    st.info(t("need_sample"))
    st.stop()

dsc_applied = applied_baseline(curve.sample_id, "dsc")
baseline = None if dsc_applied is None else np.asarray(dsc_applied["baseline"], dtype=float)
result = st.session_state.get("dsc_result")
tg_result = st.session_state.get("tg_result")
vlines = []
if result and result.get("sample_id") == curve.sample_id:
    peak = result["peak"]
    vlines = [peak["t_onset_c"], peak["t_peak_c"], peak["t_endset_c"]]
if tg_result and tg_result.get("sample_id") == curve.sample_id:
    vlines.extend([tg_result["t_onset_c"], tg_result["t_endset_c"]])

fig = workspace_figure(
    curve,
    invert_x=bool(st.session_state.get("plot_invert_x")),
    baseline=baseline,
    vlines=vlines,
)
st.plotly_chart(fig, alt="Кривые с границами интегрирования пика ДСК и ступени ТГ")

if is_uncalibrated_dta(curve):
    st.warning(
        "Сигнал ДТА не калиброван (Sensit. = 1, SENSZERO). "
        "Площадь будет в мкВ·с/мг, пока не задана чувствительность."
    )

tmin = float(curve.temperature_c.min())
tmax = float(curve.temperature_c.max())

with st.expander("Параметры интегрирования", expanded=False):
    labeled_help("Онсет и эндсет", "onset")
    c1, c2 = st.columns(2)
    t_start = c1.number_input("Левая граница, °C", value=tmin, min_value=tmin, max_value=tmax)
    t_end = c2.number_input("Правая граница, °C", value=tmax, min_value=tmin, max_value=tmax)
    labeled_help("Чувствительность", "sensitivity")
    sens_const = st.number_input(
        "Постоянная чувствительность S, мкВ/мВт (0 = не использовать)",
        value=0.0,
        min_value=0.0,
    )
    poly_text = st.text_input(
        "Полином S(T), коэффициенты от старшей степени через пробел",
        value=st.session_state.get("sensitivity_poly_text") or "",
    )
    exo_up = bool(st.session_state.get("exo_up", True))
    labeled_help("Направление экзо", "exo")

    if st.button("Рассчитать пик ДСК/ДТА", type="primary"):
        poly = None
        if poly_text.strip():
            poly = [float(tok.replace(",", ".")) for tok in poly_text.split()]
            st.session_state["sensitivity_poly_text"] = poly_text
        factor = float(sens_const) if sens_const > 0 else None
        st.session_state["sensitivity_factor"] = factor
        out = run_dsc_integration(
            curve,
            baseline=baseline,
            t_start_c=float(t_start),
            t_end_c=float(t_end),
            exo_up=exo_up,
            sensitivity_factor=factor,
            sensitivity_poly=poly,
        )
        out["sample_id"] = curve.sample_id
        st.session_state["dsc_result"] = out
        st.rerun()

    if st.button("Рассчитать ступень ТГ"):
        step = run_tg_step(curve, t_start_c=float(t_start), t_end_c=float(t_end))
        step["sample_id"] = curve.sample_id
        st.session_state["tg_result"] = step
        st.rerun()

result = st.session_state.get("dsc_result")
if result and result.get("sample_id") == curve.sample_id:
    peak = result["peak"]
    integral = result["integral"]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("T онсет, °C", f"{peak['t_onset_c']:.2f}")
    m2.metric("T пика, °C", f"{peak['t_peak_c']:.2f}")
    m3.metric("T эндсет, °C", f"{peak['t_endset_c']:.2f}")
    unit = "Дж/г" if integral["unit"] == "J/g" else "мкВ·с/мг"
    m4.metric(f"ΔH / площадь, {unit}", f"{integral['area']:.4g}")
    st.dataframe(pd.DataFrame([peak]), hide_index=True, alt="Результаты интегрирования пика ДСК или ДТА")

tg_result = st.session_state.get("tg_result")
if tg_result and tg_result.get("sample_id") == curve.sample_id:
    g1, g2, g3, g4 = st.columns(4)
    g1.metric("T онсет ТГ, °C", f"{tg_result['t_onset_c']:.2f}")
    g2.metric("T эндсет ТГ, °C", f"{tg_result['t_endset_c']:.2f}")
    g3.metric("Δm, %", f"{tg_result['delta_m_pct']:.3f}")
    g4.metric("Остаток, %", f"{tg_result['residual_mass_pct']:.3f}")
    st.dataframe(pd.DataFrame([tg_result]), hide_index=True, alt="Результаты ступени потери массы ТГ")
