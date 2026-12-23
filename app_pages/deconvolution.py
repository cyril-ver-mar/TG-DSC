"""Stage deconvolution with an editable peak table."""

from __future__ import annotations

import src.ui.bootstrap  # noqa: F401

import numpy as np
import pandas as pd
import streamlit as st

from src.core.models import PEAK_MODELS, FitConstraints
from src.services.fit_service import peaks_from_editor, run_fit
from src.ui.components.help import labeled_help
from src.ui.components.plots import workspace_figure
from src.ui.state import applied_baseline, get_curve, working_signal
from src.utils.cancel import CancelToken
from src.utils.i18n import t


st.header("Деконволюция стадий")
curve = get_curve()
if curve is None:
    st.info(t("need_sample"))
    st.stop()

fit = st.session_state.get("fit_result") or {}
fig = workspace_figure(
    curve,
    invert_x=bool(st.session_state.get("plot_invert_x")),
    fit=fit.get("best_fit") if fit.get("sample_id") == curve.sample_id else None,
    components=fit.get("components") if fit.get("sample_id") == curve.sample_id else None,
)
st.plotly_chart(fig, alt="Подгонка пиков разложения на кривой ДТГ или ДСК")

if st.session_state.get("fit_peaks_table") is None:
    tmid = float(np.median(curve.temperature_c))
    st.session_state["fit_peaks_table"] = pd.DataFrame(
        [
            {
                "name": "Стадия 1",
                "center": tmid,
                "tolerance": 15.0,
                "sigma": 8.0,
                "amplitude": None,
                "fraction": 0.5,
                "asymmetry": 0.1,
                "fix_center": False,
                "fix_fwhm": False,
            }
        ]
    )

with st.expander("Пики и модель", expanded=False):
    labeled_help("Фрейзер–Сазуки", "fraser")
    channel = st.selectbox(
        "Кривая для разложения",
        options=["dtg", "dsc"],
        format_func=lambda k: {"dtg": "ДТГ", "dsc": "ДСК/ДТА"}[k],
    )
    model = st.selectbox(
        "Модель пика",
        options=list(PEAK_MODELS),
        format_func=lambda k: {
            "gaussian": "Гаусс",
            "lorentzian": "Лоренц",
            "voigt": "Фойгт",
            "pseudovoigt": "Псевдо-Фойгт",
            "fraser_suzuki": "Фрейзер–Сазуки",
        }[k],
    )
    edited = st.data_editor(
        st.session_state["fit_peaks_table"],
        num_rows="dynamic",
        key="fit_peak_editor",
        alt="Таблица начальных параметров пиков для подгонки",
    )
    shared = st.checkbox("Общая ширина пиков", value=False)
    cancel_clicked = st.button(t("cancel_fit"))
    if cancel_clicked:
        st.session_state["fit_cancel"] = True
        st.info(t("fit_cancelled"))
    if st.button("Подогнать", type="primary"):
        st.session_state["fit_peaks_table"] = edited
        y, _base = working_signal(curve, channel)
        y = np.asarray(y, dtype=float)
        if channel == "dtg":
            y = -y  # mass-loss peaks become positive
        token = CancelToken()
        if st.session_state.get("fit_cancel"):
            token.cancel()
        progress = st.progress(0, text="Подгонка…")

        def _cb(value: int, desc: str) -> None:
            progress.progress(min(100, int(value)), text=desc)

        dsc_applied = applied_baseline(curve.sample_id, "dsc")
        dsc_base = None if dsc_applied is None else dsc_applied["baseline"]
        out = run_fit(
            curve,
            y,
            peaks_from_editor(edited),
            peak_model=model,
            constraints=FitConstraints(shared_sigma=shared),
            cancel=token,
            progress=_cb,
            dsc_signal=curve.heat_flow,
            dsc_baseline=dsc_base,
            allow_negative=False,
        )
        st.session_state["fit_cancel"] = False
        if out.get("error"):
            st.error(out["error"])
        else:
            out["sample_id"] = curve.sample_id
            st.session_state["fit_result"] = out
            st.rerun()

fit = st.session_state.get("fit_result") or {}
if fit.get("sample_id") == curve.sample_id and fit.get("metrics"):
    metrics = fit["metrics"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("R", f"{metrics.get('R', 0):.4f}")
    c2.metric("R²", f"{metrics.get('R_squared', 0):.4f}")
    c3.metric("RMSE", f"{metrics.get('rmse', 0):.4g}")
    chi = metrics.get("chi_square")
    c4.metric("χ² привед.", "—" if chi is None else f"{chi:.4g}")
    st.dataframe(fit["peaks"], hide_index=True, alt="Параметры подогнанных пиков")
    st.dataframe(fit["stages"], hide_index=True, alt="Сводка стадий разложения с потерей массы и энтальпией")
