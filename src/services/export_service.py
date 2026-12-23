"""CSV / Excel table export (Layer 4)."""

from __future__ import annotations

from io import BytesIO
from typing import Dict, Mapping

import pandas as pd


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8-sig")


def tables_to_xlsx_bytes(tables: Mapping[str, pd.DataFrame]) -> bytes:
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        for name, df in tables.items():
            sheet = str(name)[:31] or "Sheet"
            df.to_excel(writer, sheet_name=sheet, index=False)
            worksheet = writer.sheets[sheet]
            from openpyxl.styles import Font

            for cell in worksheet[1]:
                cell.font = Font(bold=True)
            worksheet.freeze_panes = "A2"
    return buf.getvalue()


def curve_frame(payload: Dict[str, object]) -> pd.DataFrame:
    return pd.DataFrame(payload)
