"""CSV / Excel table export (Layer 4)."""

from __future__ import annotations

from io import BytesIO
from typing import Dict, Mapping, Optional

import numpy as np
import pandas as pd

from src.core.models import ThermalCurve


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8-sig")


def _style_header(worksheet) -> None:
    from openpyxl.styles import Font

    for cell in worksheet[1]:
        cell.font = Font(bold=True)
    worksheet.freeze_panes = "A2"


def tables_to_xlsx_bytes(tables: Mapping[str, pd.DataFrame]) -> bytes:
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        for name, df in tables.items():
            sheet = str(name)[:31] or "Sheet"
            df.to_excel(writer, sheet_name=sheet, index=False)
            _style_header(writer.sheets[sheet])
    return buf.getvalue()


def build_report_workbook(
    curve: ThermalCurve,
    *,
    dsc_result: Optional[dict] = None,
    tg_result: Optional[dict] = None,
    fit_result: Optional[dict] = None,
    baseline: Optional[np.ndarray] = None,
    sensitivity_factor: Optional[float] = None,
    sensitivity_poly_text: str = "",
) -> bytes:
    """Structured multi-sheet scientific report."""
    meta_rows = [{"ключ": k, "значение": v} for k, v in (curve.metadata or {}).items()]
    meta_rows.extend(
        [
            {"ключ": "encoding", "значение": curve.encoding},
            {"ключ": "heat_flow_kind", "значение": curve.heat_flow_kind},
            {"ключ": "median_delta_t_c", "значение": curve.median_delta_t_c},
            {"ключ": "sensitivity_factor", "значение": sensitivity_factor},
            {"ключ": "sensitivity_poly", "значение": sensitivity_poly_text},
        ]
    )
    meta = pd.DataFrame(meta_rows)

    integ_rows = []
    if dsc_result:
        peak = dict(dsc_result.get("peak") or {})
        integral = dict(dsc_result.get("integral") or {})
        integ_rows.append({"блок": "ДСК/ДТА", **peak, **{f"integral_{k}": v for k, v in integral.items()}})
    if tg_result:
        integ_rows.append({"блок": "ТГ", **dict(tg_result)})
    integ = pd.DataFrame(integ_rows) if integ_rows else pd.DataFrame([{"блок": "нет данных"}])

    stage_frames = []
    if fit_result and fit_result.get("stages") is not None:
        stage_frames.append(fit_result["stages"])
    metrics = (fit_result or {}).get("metrics") or {}
    metrics_df = pd.DataFrame(
        [
            {
                "R": metrics.get("R"),
                "R_squared": metrics.get("R_squared"),
                "RMSE": metrics.get("rmse"),
                "chi_square": metrics.get("chi_square"),
                "peak_model": metrics.get("peak_model"),
            }
        ]
    )
    stages = pd.concat(stage_frames, ignore_index=True) if stage_frames else pd.DataFrame([{"stage": "нет данных"}])

    processed = pd.DataFrame(
        {
            "T_C": curve.temperature_c,
            "t_min": curve.time_min,
            "TG_pct": curve.mass_pct,
            "DTG": curve.dtg_per_min,
            "DSC_DTA": curve.heat_flow,
            "baseline": np.asarray(baseline, dtype=float) if baseline is not None else np.full(curve.n_points, np.nan),
            "fit": np.asarray((fit_result or {}).get("best_fit"), dtype=float)
            if (fit_result or {}).get("best_fit") is not None
            else np.full(curve.n_points, np.nan),
        }
    )
    components = (fit_result or {}).get("components") or {}
    for i, (_key, values) in enumerate(components.items(), start=1):
        arr = np.asarray(values, dtype=float)
        if len(arr) == curve.n_points:
            processed[f"peak_{i}"] = arr

    tables = {
        "Метаданные и калибровка": meta,
        "Интегрирование ДСК и ТГ": integ,
        "Этапы и метрики фита": stages,
        "Метрики фита": metrics_df,
        "Обработанные кривые": processed,
    }
    # Excel sheet names max 31 chars; keep the four requested groups, metrics sit with stages.
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        meta.to_excel(writer, sheet_name="Метаданные и калибровка", index=False)
        integ.to_excel(writer, sheet_name="Интегрирование ДСК и ТГ", index=False)
        stages.to_excel(writer, sheet_name="Этапы и метрики фита", index=False)
        metrics_df.to_excel(
            writer,
            sheet_name="Этапы и метрики фита",
            index=False,
            startrow=len(stages) + 2,
        )
        processed.to_excel(writer, sheet_name="Обработанные кривые", index=False)
        for sheet in writer.sheets.values():
            _style_header(sheet)
    return buf.getvalue()


def curve_frame(payload: Dict[str, object]) -> pd.DataFrame:
    return pd.DataFrame(payload)
