"""Sessions, table export, and publication figures."""

from __future__ import annotations

import src.ui.bootstrap  # noqa: F401

from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from src.services.export_service import build_report_workbook, dataframe_to_csv_bytes
from src.services.plot_export import dual_axis_figure_bytes, ext_for, figure_bytes, mime_for
from src.services.session_service import (
    list_saved_sessions,
    load_session,
    remove_session,
    restore_curves,
    save_session,
)
from src.ui.state import applied_baseline, curves, get_curve
from src.utils.i18n import t
from src.utils.paths import ensure_runtime_dirs

ensure_runtime_dirs()

st.header("Сессии и экспорт")
curve = get_curve()
if curve is None:
    st.info(t("need_sample"))
    st.stop()

st.subheader("Сессия")
name = st.text_input("Имя сессии", value=curve.sample_name)
notes = st.text_area("Заметки", value="")
if st.button("Сохранить сессию", type="primary"):
    payload = {
        "curves": [c.to_serializable() for c in curves()],
        "active_id": st.session_state.get("active_id"),
        "dsc_result": st.session_state.get("dsc_result"),
        "tg_result": st.session_state.get("tg_result"),
        "fit_metrics": (st.session_state.get("fit_result") or {}).get("metrics"),
        "notes": notes,
    }
    path = save_session(
        name,
        payload,
        sample_name=curve.sample_name,
        source_path=curve.source_path,
        notes=notes,
    )
    st.success(f"Сессия сохранена: {path.name}")

sessions = list_saved_sessions()
if sessions:
    st.dataframe(pd.DataFrame(sessions), hide_index=True, alt="Сохранённые сессии анализа")
    ids = [int(row["id"]) for row in sessions]
    chosen = st.selectbox("Сессия", options=ids, format_func=lambda i: next(r["name"] for r in sessions if r["id"] == i))
    c1, c2 = st.columns(2)
    if c1.button("Загрузить сессию"):
        row = next(r for r in sessions if r["id"] == chosen)
        payload = load_session(Path(row["json_path"]))
        restored = restore_curves(payload)
        st.session_state["curves"] = restored
        st.session_state["active_id"] = payload.get("active_id") or (restored[0].sample_id if restored else None)
        st.success("Сессия загружена.")
        st.rerun()
    if c2.button("Удалить сессию"):
        remove_session(int(chosen))
        st.warning("Сессия удалена, резервная копия базы создана.")
        st.rerun()

st.subheader("Таблицы")
raw = pd.DataFrame(
    {
        "Temp_C": curve.temperature_c,
        "Time_min": curve.time_min,
        "Heat": curve.heat_flow,
        "Mass_pct": curve.mass_pct,
        "DTG": curve.dtg_per_min,
        "Sensit": curve.sensitivity,
    }
)
st.download_button(
    "Скачать CSV кривой",
    data=dataframe_to_csv_bytes(raw),
    file_name=f"{curve.sample_id}_curve.csv",
    mime="text/csv",
)
fit = st.session_state.get("fit_result") or {}
dsc_applied = applied_baseline(curve.sample_id, "dsc")
baseline = None if dsc_applied is None else np.asarray(dsc_applied["baseline"], dtype=float)
st.download_button(
    "Скачать Excel-отчёт",
    data=build_report_workbook(
        curve,
        dsc_result=st.session_state.get("dsc_result"),
        tg_result=st.session_state.get("tg_result"),
        fit_result=fit if fit.get("sample_id") == curve.sample_id else None,
        baseline=baseline,
        sensitivity_factor=st.session_state.get("sensitivity_factor"),
        sensitivity_poly_text=st.session_state.get("sensitivity_poly_text") or "",
    ),
    file_name=f"{curve.sample_id}_report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)

st.subheader("График для публикации")
fmt = st.selectbox("Формат рисунка", options=["png", "tif", "svg"], format_func=str.upper)
dual = st.checkbox("Двухосевой рисунок: ТГ слева, ДСК/ДТГ справа", value=True)
axis = st.segmented_control("Ось X", options=["temp", "time"], default="temp", format_func=lambda k: "T, °C" if k == "temp" else "t, мин")
dpi = st.selectbox("DPI", options=[300, 600])
font_size = st.number_input("Размер шрифта", min_value=8.0, max_value=22.0, value=11.0, step=1.0)
show_legend = st.checkbox("Легенда", value=True)
show_dtg = st.checkbox("Правая ось: ДТГ", value=True)
show_dsc = st.checkbox("Правая ось: ДСК/ДТА", value=True)
annotate = st.checkbox("Подписи стадий", value=False)
if st.button("Подготовить рисунок"):
    x = curve.temperature_c if axis != "time" else curve.time_min
    xlabel = "T, °C" if axis != "time" else "t, мин"
    if dual:
        right = []
        if show_dtg:
            right.append({"x": x, "y": curve.dtg_per_min, "name": "ДТГ", "color": "#0f766e", "ls": ":"})
        if show_dsc:
            right.append({"x": x, "y": curve.heat_flow, "name": "ДСК/ДТА", "color": "#b45309"})
        annotations = []
        if annotate and fit.get("stages") is not None:
            for _, stage in fit["stages"].iterrows():
                annotations.append({"x": float(stage["t_peak_c"]), "text": str(stage["stage"]), "y": float(np.max(curve.mass_pct))})
        data = dual_axis_figure_bytes(
            x=x,
            mass=curve.mass_pct,
            right_traces=right,
            fmt=fmt,  # type: ignore[arg-type]
            xlabel=xlabel,
            title=curve.sample_name,
            dpi=int(dpi),
            font_size=float(font_size),
            show_legend=bool(show_legend),
            invert_x=bool(st.session_state.get("plot_invert_x")),
            annotations=annotations,
        )
    else:
        data = figure_bytes(
            [
                {"x": x, "y": curve.mass_pct, "name": "ТГ", "color": "#1f4e79"},
                {"x": x, "y": curve.heat_flow, "name": "ДСК/ДТА", "color": "#b45309"},
            ],
            fmt=fmt,  # type: ignore[arg-type]
            xlabel=xlabel,
            ylabel="Сигнал",
            title=curve.sample_name,
            dpi=int(dpi),
            font_size=float(font_size),
            show_legend=bool(show_legend),
            invert_x=bool(st.session_state.get("plot_invert_x")),
        )
    st.session_state["export_figure_bytes"] = data
    st.session_state["export_figure_fmt"] = fmt
    st.success(t("export_ready", n=len(data)))

payload = st.session_state.get("export_figure_bytes")
if payload:
    fmt_now = st.session_state.get("export_figure_fmt") or "png"
    st.download_button(
        t("export_download"),
        data=payload,
        file_name=f"{curve.sample_id}.{ext_for(fmt_now)}",
        mime=mime_for(fmt_now),
    )
