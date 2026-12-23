"""Sessions, table export, and publication figures."""

from __future__ import annotations

import src.ui.bootstrap  # noqa: F401

from pathlib import Path

import pandas as pd
import streamlit as st

from src.services.export_service import dataframe_to_csv_bytes, tables_to_xlsx_bytes
from src.services.plot_export import ext_for, figure_bytes, mime_for
from src.services.session_service import (
    list_saved_sessions,
    load_session,
    remove_session,
    restore_curves,
    save_session,
)
from src.ui.state import curves, get_curve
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
tables = {"curve": raw}
fit = st.session_state.get("fit_result") or {}
if fit.get("peaks") is not None:
    tables["peaks"] = fit["peaks"]
if fit.get("stages") is not None:
    tables["stages"] = fit["stages"]
st.download_button(
    "Скачать Excel",
    data=tables_to_xlsx_bytes(tables),
    file_name=f"{curve.sample_id}_tables.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)

st.subheader("График для публикации")
fmt = st.selectbox("Формат рисунка", options=["png", "tif", "svg"], format_func=str.upper)
if st.button("Подготовить рисунок"):
    data = figure_bytes(
        [
            {"x": curve.temperature_c, "y": curve.mass_pct, "name": "ТГ", "color": "#1f4e79"},
            {"x": curve.temperature_c, "y": curve.heat_flow, "name": "ДСК/ДТА", "color": "#b45309"},
        ],
        fmt=fmt,  # type: ignore[arg-type]
        ylabel="Сигнал",
        title=curve.sample_name,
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
