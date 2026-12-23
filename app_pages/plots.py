"""Interactive TG/DTG/DSC workspace."""

from __future__ import annotations

import src.ui.bootstrap  # noqa: F401

import streamlit as st

from src.ui.components.plots import workspace_figure
from src.ui.state import applied_baseline, get_curve
from src.utils.i18n import t


st.header("Графики")
curve = get_curve()
if curve is None:
    st.info(t("need_sample"))
    st.stop()

invert = st.checkbox("Инвертировать ось температуры", key="plot_invert_x")
applied = applied_baseline(curve.sample_id, "dsc")
preview = st.session_state.get("preview_baseline")
baseline = None
corrected = None
preview_y = None
if preview and preview.get("sample_id") == curve.sample_id:
    preview_y = preview.get("corrected")
    baseline = preview.get("baseline")
    st.caption(t("preview_caption"))
elif applied:
    baseline = applied.get("baseline")
    corrected = applied.get("corrected")
    st.caption(t("applied_caption"))

fit = st.session_state.get("fit_result") or {}
fig = workspace_figure(
    curve,
    invert_x=bool(invert),
    baseline=baseline,
    corrected=corrected,
    preview=preview_y,
    fit=fit.get("best_fit") if fit.get("sample_id") == curve.sample_id else None,
    components=fit.get("components") if fit.get("sample_id") == curve.sample_id else None,
)
st.plotly_chart(fig, alt="Рабочее пространство кривых ТГ, ДТГ и ДСК активного образца")

with st.expander("Настройки графика", expanded=False):
    st.caption("Масштаб Plotly сохраняется при переключении инверсии оси.")
    st.write(f"Точек: {curve.n_points}. Медиана шага ΔT: {curve.median_delta_t_c:.3f} °C.")
    if curve.dtg_computed:
        st.write("ДТГ рассчитана численно: dMass/dt и dMass/dT.")
