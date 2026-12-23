"""Stage deconvolution with an editable peak table."""

from __future__ import annotations

import src.ui.bootstrap  # noqa: F401

import numpy as np
import pandas as pd
import streamlit as st

from src.core.calibration import is_uncalibrated_dta
from src.core.models import PEAK_MODELS, FitConstraints
from src.core.peaks import seed_peak_table
from src.services.fit_service import peaks_from_editor, run_fit

EDITOR_TO_RU = {
    "name": "Название",
    "center": "Центр, °C",
    "tolerance": "Допуск, °C",
    "sigma": "Сигма, °C",
    "amplitude": "Амплитуда",
    "fraction": "Доля",
    "asymmetry": "Асимметрия",
    "fix_center": "Фикс. центр",
    "fix_fwhm": "Фикс. ширина",
}
RU_TO_EDITOR = {v: k for k, v in EDITOR_TO_RU.items()}
PEAK_RU = {
    "peak": "Пик",
    "center": "Центр, °C",
    "center_err": "Ошибка центра",
    "height": "Высота",
    "sigma": "Сигма, °C",
    "fwhm": "ПШПВ, °C",
    "area": "Площадь",
    "asymmetry": "Асимметрия",
    "area_percent": "Доля, %",
}
STAGE_RU = {
    "stage": "Стадия",
    "t_onset_c": "T онсет, °C",
    "t_peak_c": "T пика, °C",
    "t_endset_c": "T эндсет, °C",
    "area": "Площадь",
    "share_pct": "Доля, %",
    "delta_m_pct": "Δm, %",
    "delta_h": "ΔH",
    "delta_h_unit": "Ед. ΔH",
    "dtg_area": "Площадь ДТГ",
    "source_channel": "Источник",
    "projected_to": "Проекция",
}


def _editor_ru(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns={k: v for k, v in EDITOR_TO_RU.items() if k in df.columns})


def _editor_en(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns={k: v for k, v in RU_TO_EDITOR.items() if k in df.columns})
from src.ui.components.help import labeled_help
from src.ui.components.plots import deconvolution_figure
from src.ui.state import applied_baseline, get_curve, working_signal
from src.utils.cancel import CancelToken
from src.utils.i18n import t


st.header("Деконволюция стадий")
curve = get_curve()
if curve is None:
    st.info(t("need_sample"))
    st.stop()

fit = st.session_state.get("fit_result") or {}
channel_now = st.session_state.get("fit_channel_widget") or "dtg"
observed, _base = working_signal(curve, channel_now)
observed = np.asarray(observed, dtype=float)
if channel_now == "dtg":
    observed_plot = -observed
else:
    observed_plot = observed
fig = deconvolution_figure(
    curve,
    observed=observed_plot if fit.get("sample_id") != curve.sample_id else np.asarray(fit.get("observed", observed_plot)),
    fit=fit.get("best_fit") if fit.get("sample_id") == curve.sample_id else None,
    components=fit.get("components") if fit.get("sample_id") == curve.sample_id else None,
    invert_x=bool(st.session_state.get("plot_invert_x")),
    ylabel="ДТГ, %/мин (знак обращён)" if channel_now == "dtg" else "ДСК/ДТА",
)
st.plotly_chart(fig, alt="Подгонка стадий с остатком и отдельными компонентами")

if st.session_state.get("fit_peaks_table") is None:
    tmid = float(np.median(curve.temperature_c))
    st.session_state["fit_peaks_table"] = _editor_ru(
        pd.DataFrame(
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
    )

with st.expander("Пики и модель", expanded=False):
    labeled_help("Фрейзер–Сазуки", "fraser")
    channel = st.selectbox(
        "Кривая для разложения",
        options=["dtg", "dsc"],
        format_func=lambda k: {"dtg": "ДТГ", "dsc": "ДСК/ДТА"}[k],
        key="fit_channel_widget",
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
    p1, p2 = st.columns(2)
    prominence = p1.number_input("Порог выраженности пика", min_value=0.0, value=0.2, step=0.05)
    min_distance = p2.number_input("Мин. расстояние между пиками, °C", min_value=1.0, value=20.0, step=1.0)
    if st.button("Автопоиск пиков"):
        y_seed, _ = working_signal(curve, channel)
        y_seed = np.asarray(y_seed, dtype=float)
        if channel == "dtg":
            y_seed = -y_seed
        st.session_state["fit_peaks_table"] = _editor_ru(seed_peak_table(
            curve.temperature_c,
            y_seed,
            prominence=float(prominence),
            min_distance_c=float(min_distance),
        ))
        st.session_state["fit_seed_rev"] = int(st.session_state.get("fit_seed_rev") or 0) + 1
        st.rerun()
    edited = st.data_editor(
        _editor_ru(st.session_state["fit_peaks_table"]),
        num_rows="dynamic",
        key=f"fit_peak_editor_{int(st.session_state.get('fit_seed_rev') or 0)}",
        alt="Таблица начальных параметров пиков для подгонки",
    )
    shared = st.checkbox("Общая ширина пиков", value=False)
    cancel_clicked = st.button(t("cancel_fit"))
    if cancel_clicked:
        st.session_state["fit_cancel"] = True
        st.info(t("fit_cancelled"))
    if st.button("Подогнать", type="primary"):
        st.session_state["fit_peaks_table"] = _editor_en(edited)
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
            peaks_from_editor(_editor_en(edited)),
            peak_model=model,
            constraints=FitConstraints(shared_sigma=shared),
            cancel=token,
            progress=_cb,
            dsc_signal=curve.heat_flow,
            dsc_baseline=dsc_base,
            allow_negative=False,
            source_channel=channel,
            area_unit=(
                "uV*s/mg"
                if is_uncalibrated_dta(curve) and not st.session_state.get("sensitivity_factor")
                else "J/g"
            ),
        )
        st.session_state["fit_cancel"] = False
        if out.get("error"):
            st.error(out["error"])
        else:
            names = list(_editor_en(edited)["name"]) if "name" in _editor_en(edited).columns or "Название" in edited.columns else []
            renamed = {}
            for i, (_key, values) in enumerate((out.get("components") or {}).items()):
                label = names[i] if i < len(names) else f"Стадия {i + 1}"
                renamed[label] = values
            out["components"] = renamed
            out["sample_id"] = curve.sample_id
            out["observed"] = y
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
    st.dataframe(
        fit["peaks"].fillna("—").rename(columns=PEAK_RU),
        hide_index=True,
        alt="Параметры подогнанных пиков",
    )
    st.dataframe(
        fit["stages"].assign(
            delta_h_unit=fit["stages"]["delta_h_unit"].replace({"J/g": "Дж/г", "uV*s/mg": "мкВ·с/мг"}),
            source_channel=fit["stages"]["source_channel"].replace({"dtg": "ДТГ", "dsc": "ДСК/ДТА"}),
            projected_to=fit["stages"]["projected_to"].replace({"dtg": "ДТГ", "dsc": "ДСК/ДТА"}),
        ).rename(columns=STAGE_RU),
        hide_index=True,
        alt="Сводка стадий: температуры, доля площади, потеря массы и энтальпия",
    )
