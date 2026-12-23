"""Baseline and smoothing: Preview → Apply."""

from __future__ import annotations

import src.ui.bootstrap  # noqa: F401

import numpy as np
import streamlit as st

from src.core.models import BASELINE_METHODS, BaselineSettings
from src.services.analysis_service import channel_xy, preview_baseline, preview_smooth, suggested_windows
from src.ui.components.help import labeled_help
from src.ui.components.plots import workspace_figure
from src.ui.state import applied_baseline, get_curve, set_applied_baseline
from src.utils.i18n import t


st.header("Базовая линия")
curve = get_curve()
if curve is None:
    st.info(t("need_sample"))
    st.stop()

flash = st.session_state.pop("flash_success", None)
if flash:
    st.success(flash)

preview = st.session_state.get("preview_baseline")
preview_corr = None
preview_base = None
corrected = None
channel_guess = st.session_state.get("baseline_channel_widget") or "dsc"
applied = applied_baseline(curve.sample_id, channel_guess)
if preview and preview.get("sample_id") == curve.sample_id:
    preview_corr = preview.get("corrected")
    preview_base = preview.get("baseline")
    st.caption(t("preview_caption"))
elif applied:
    preview_base = applied.get("baseline")
    corrected = applied.get("corrected")
    st.caption(t("applied_caption"))
else:
    st.caption("Задайте метод и окна, затем нажмите «Предпросмотр». Данные записываются только после «Применить».")

fig = workspace_figure(
    curve,
    invert_x=bool(st.session_state.get("plot_invert_x")),
    baseline=preview_base,
    corrected=corrected,
    preview=preview_corr,
)
st.plotly_chart(fig, alt="Предпросмотр базовой линии на кривой активного образца")

windows = suggested_windows(curve)
with st.expander("Сглаживание и базовая линия", expanded=False):
    labeled_help("Сглаживание", "baseline")
    smooth_method = st.selectbox(
        "Метод сглаживания",
        options=["none", "savgol", "median", "moving_average"],
        format_func=lambda k: {
            "none": "Без сглаживания",
            "savgol": "Савицкий–Голей",
            "median": "Медианный фильтр",
            "moving_average": "Скользящее среднее",
        }[k],
        key="smooth_method_widget",
    )
    smooth_window = st.number_input("Окно сглаживания", min_value=3, max_value=51, value=7, step=2)
    channel = st.selectbox(
        "Канал",
        options=["dsc", "dtg", "tg"],
        format_func=lambda k: {"dsc": "ДСК/ДТА", "dtg": "ДТГ", "tg": "ТГ"}[k],
        key="baseline_channel_widget",
    )
    method = st.selectbox(
        "Метод базовой линии",
        options=list(BASELINE_METHODS),
        index=list(BASELINE_METHODS).index("linear"),
        format_func=lambda k: {
            "none": "Нет",
            "linear": "Линейная",
            "polynomial": "Полином",
            "asls": "AsLS",
            "snip": "SNIP",
            "rolling_median": "Скользящая медиана",
            "tangential": "Касательная (сигмоида)",
            "spline": "Кубический сплайн",
            "bezier": "Безье",
        }[k],
    )
    c1, c2, c3, c4 = st.columns(4)
    left0 = c1.number_input("Левое окно, от °C", value=float(windows["left"][0]))
    left1 = c2.number_input("Левое окно, до °C", value=float(windows["left"][1]))
    right0 = c3.number_input("Правое окно, от °C", value=float(windows["right"][0]))
    right1 = c4.number_input("Правое окно, до °C", value=float(windows["right"][1]))
    poly_degree = st.number_input("Степень полинома", min_value=1, max_value=5, value=2)
    labeled_help("Касательная линия", "tangential")

    settings = BaselineSettings(
        method=method,
        left_window=(float(left0), float(left1)),
        right_window=(float(right0), float(right1)),
        poly_degree=int(poly_degree),
    )

    b1, b2, b3 = st.columns(3)
    if b1.button("Предпросмотр", type="primary"):
        _x, y, _k = channel_xy(curve, channel)
        y_work = preview_smooth(y, smooth_method, int(smooth_window))
        result = preview_baseline(curve, channel, settings, y_override=y_work)
        result["sample_id"] = curve.sample_id
        result["smooth_method"] = smooth_method
        st.session_state["preview_baseline"] = result
        st.rerun()
    if b2.button("Применить"):
        current = st.session_state.get("preview_baseline")
        if not current or current.get("sample_id") != curve.sample_id:
            _x, y, _k = channel_xy(curve, channel)
            y_work = preview_smooth(y, smooth_method, int(smooth_window))
            current = preview_baseline(curve, channel, settings, y_override=y_work)
            current["sample_id"] = curve.sample_id
        set_applied_baseline(
            curve.sample_id,
            channel,
            {
                "baseline": np.asarray(current["baseline"], dtype=float),
                "corrected": np.asarray(current["corrected"], dtype=float),
                "settings": current["settings"],
            },
        )
        if smooth_method != "none":
            store = dict(st.session_state.get("smooth_applied") or {})
            per = dict(store.get(curve.sample_id) or {})
            _x, y, _k = channel_xy(curve, channel)
            per[channel] = preview_smooth(y, smooth_method, int(smooth_window))
            store[curve.sample_id] = per
            st.session_state["smooth_applied"] = store
        st.session_state["preview_baseline"] = None
        st.session_state["flash_success"] = "Базовая линия применена."
        st.rerun()
    if b3.button("Сбросить предпросмотр"):
        st.session_state["preview_baseline"] = None
        st.rerun()
