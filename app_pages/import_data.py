"""Import NETZSCH ASCII files and choose overlay samples."""

from __future__ import annotations

import src.ui.bootstrap  # noqa: F401

import pandas as pd
import streamlit as st

from src.core.parser import NetzschParseError
from src.services.import_service import import_netzsch_bytes
from src.ui.components.plots import overlay_figure
from src.ui.state import add_curves, curves, working_curves
from src.utils.i18n import t


st.header("Импорт")
st.caption("Файлы NETZSCH STA 449F3: кодировка cp1251, разделитель `;`, десятичная точка.")

uploads = st.file_uploader(
    "Файлы NETZSCH ASCII",
    type=["txt", "csv", "asc"],
    accept_multiple_files=True,
)

if st.button("Загрузить выбранные файлы", type="primary") and uploads:
    loaded = []
    for uploaded in uploads:
        try:
            loaded.append(import_netzsch_bytes(uploaded.getvalue(), filename=uploaded.name))
        except NetzschParseError as exc:
            st.error(f"{uploaded.name}: {exc}")
        except Exception as exc:  # noqa: BLE001
            st.error(f"{uploaded.name}: не удалось прочитать файл ({exc}).")
    if loaded:
        add_curves(loaded)
        st.success(f"Добавлено файлов: {len(loaded)}.")

items = curves()
if not items:
    st.info("Загрузите хотя бы один файл. Примеры лежат в `tests/fixtures/`.")
    st.stop()

rows = []
for curve in items:
    rows.append(
        {
            "id": curve.sample_id,
            "файл": curve.sample_name,
            "точек": curve.n_points,
            "тип": curve.heat_flow_kind.upper(),
            "масса, мг": curve.sample_mass_mg,
            "ΔT медиана, °C": round(curve.median_delta_t_c, 3),
            "кодировка": curve.encoding,
        }
    )
st.dataframe(pd.DataFrame(rows), hide_index=True, alt="Список загруженных образцов NETZSCH")

for curve in items:
    for warning in curve.warnings:
        st.warning(f"{curve.sample_name}: {warning}")
    if curve.coarse_spacing:
        st.warning(t("coarse_warning", dt=curve.median_delta_t_c))

meta_curve = next((c for c in items if c.sample_id == st.session_state.get("active_id")), items[0])
with st.expander("Метаданные активного файла", expanded=False):
    meta_df = pd.DataFrame(
        [{"ключ": k, "значение": v} for k, v in meta_curve.metadata.items()]
    )
    st.dataframe(meta_df, hide_index=True, alt="Метаданные NETZSCH активного образца")

channel = st.segmented_control(
    "Канал сравнения",
    options=["tg", "dtg", "dsc"],
    default="tg",
    format_func=lambda k: {"tg": "ТГ", "dtg": "ДТГ", "dsc": "ДСК/ДТА"}[k],
)
overlay_ids = st.multiselect(
    "Образцы на общем графике",
    options=[c.sample_id for c in items],
    default=st.session_state.get("overlay_ids") or [c.sample_id for c in items],
    format_func=lambda sid: next(c.sample_name for c in items if c.sample_id == sid),
)
st.session_state["overlay_ids"] = overlay_ids
working = working_curves()
selected = [c for c in working if c.sample_id in overlay_ids]
if selected:
    fig = overlay_figure(selected, channel=channel or "tg", invert_x=bool(st.session_state.get("plot_invert_x")))
    st.plotly_chart(fig, alt="Сравнение выбранных кривых ТГ, ДТГ или ДСК")
