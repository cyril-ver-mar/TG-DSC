"""NETZSCH ASCII parser (Layer 2)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple, Union

import numpy as np

from src.core.models import ThermalCurve

ENCODINGS: Sequence[str] = ("cp1251", "utf-8-sig", "utf-8", "latin-1")
COARSE_DT_C = 2.0

_META_RE = re.compile(r"^#(?!#)([^:]+):(.*)$")
_SCI_RE = re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$")

COLUMN_ALIASES: Dict[str, Tuple[str, ...]] = {
    "temperature": ("temp./°c", "temp./c", "temp.", "temp", "temperature", "t/°c"),
    "time": ("time/min", "time", "t/min"),
    "dsc": ("dsc/(mw/mg)", "dsc"),
    "dta": ("dta/(uv/mg)", "dta/(µv/mg)", "dta"),
    "mass": ("mass/%", "mass", "tg/%"),
    "dtg": ("dtg/(%/min)", "dtg"),
    "sensitivity": ("sensit./(uv/mw)", "sensit./(µv/mw)", "sensit.", "sensitivity"),
}


class NetzschParseError(ValueError):
    """Raised when a file cannot be interpreted as NETZSCH ASCII."""


def decode_netzsch_bytes(raw: bytes) -> Tuple[str, str]:
    """Return (text, encoding). Prefer cp1251 when Cyrillic bytes are present."""
    scored: List[Tuple[int, str, str]] = []
    for enc in ENCODINGS:
        try:
            text = raw.decode(enc)
        except UnicodeDecodeError:
            continue
        score = 0
        upper = text.upper()
        if "#FORMAT" in upper or "#FILE:" in upper:
            score += 6
        if "##" in text:
            score += 2
        if "NETZSCH" in upper:
            score += 2
        if enc == "cp1251" and any("\u0400" <= ch <= "\u04ff" for ch in text):
            score += 4
        if enc == "utf-8-sig" and raw.startswith(b"\xef\xbb\xbf"):
            score += 5
        scored.append((score, enc, text))
    if not scored:
        return raw.decode("latin-1", errors="replace"), "latin-1"
    scored.sort(key=lambda item: (-item[0], ENCODINGS.index(item[1])))
    _score, enc, text = scored[0]
    return text, enc


def _normalize_header(name: str) -> str:
    return (
        name.strip()
        .replace("µ", "u")
        .replace("μ", "u")
        .replace("º", "°")
        .lower()
    )


def _match_column(header: str) -> Optional[str]:
    key = _normalize_header(header)
    for canonical, aliases in COLUMN_ALIASES.items():
        if key in aliases or any(alias in key for alias in aliases):
            return canonical
    return None


def _parse_number(token: str, decimal: str) -> float:
    text = token.strip()
    if not text:
        return float("nan")
    if decimal == ",":
        text = text.replace(".", "").replace(",", ".")
    if not _SCI_RE.match(text.replace(" ", "")):
        # still try float(); NETZSCH may pad spaces
        pass
    return float(text)


def _detect_delimiter(header_line: str, meta: Dict[str, str]) -> str:
    sep_name = (meta.get("SEPARATOR") or "").strip().upper()
    named = {"SEMICOLON": ";", "COMMA": ",", "TAB": "\t", "TABULATOR": "\t"}
    if sep_name in named:
        return named[sep_name]
    body = header_line.lstrip("#")
    counts = {";": body.count(";"), ",": body.count(","), "\t": body.count("\t")}
    return max(counts, key=counts.get) if max(counts.values()) else ";"


def _detect_decimal(meta: Dict[str, str], sample_tokens: Iterable[str]) -> str:
    flag = (meta.get("DECIMAL") or "").strip().upper()
    if flag in {"COMMA", "DEC_COMMA"}:
        return ","
    if flag in {"POINT", "DOT", "DEC_POINT"}:
        return "."
    comma_hits = sum(1 for tok in sample_tokens if "," in tok and "." not in tok)
    return "," if comma_hits else "."


def _median_delta(values: np.ndarray) -> float:
    if values.size < 2:
        return 0.0
    diffs = np.diff(values.astype(float))
    diffs = diffs[np.isfinite(diffs)]
    if diffs.size == 0:
        return 0.0
    return float(np.median(np.abs(diffs)))


def compute_dtg(
    mass_pct: np.ndarray,
    time_min: np.ndarray,
    temperature_c: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray]:
    """Numeric DTG: dMass/dt (%/min) and dMass/dT (%/°C)."""
    mass = np.asarray(mass_pct, dtype=float)
    time = np.asarray(time_min, dtype=float)
    temp = np.asarray(temperature_c, dtype=float)
    dtg_dt = np.gradient(mass, time, edge_order=1)
    dtg_dT = np.gradient(mass, temp, edge_order=1)
    return dtg_dt, dtg_dT


def parse_netzsch_text(
    text: str,
    *,
    source_path: str = "",
    encoding: str = "",
) -> ThermalCurve:
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    metadata: Dict[str, str] = {}
    header_line = ""
    data_start = 0
    for i, raw_line in enumerate(lines):
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("##"):
            header_line = line
            data_start = i + 1
            break
        match = _META_RE.match(line)
        if match:
            key = match.group(1).strip()
            value = match.group(2).strip()
            metadata[key] = value

    if not header_line:
        raise NetzschParseError(
            "Не найдена строка заголовка столбцов (ожидалась строка, начинающаяся с ##)."
        )

    delimiter = _detect_delimiter(header_line, metadata)
    headers = [h.strip() for h in header_line.lstrip("#").split(delimiter)]
    mapping: Dict[str, int] = {}
    for idx, header in enumerate(headers):
        canonical = _match_column(header)
        if canonical and canonical not in mapping:
            mapping[canonical] = idx

    required = ("temperature", "time", "mass")
    missing = [name for name in required if name not in mapping]
    if missing:
        raise NetzschParseError(
            "В файле нет обязательных столбцов: " + ", ".join(missing)
        )
    if "dsc" not in mapping and "dta" not in mapping:
        raise NetzschParseError("В файле нет столбца DSC/(mW/mg) или DTA/(uV/mg).")

    raw_rows: List[List[str]] = []
    for raw_line in lines[data_start:]:
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        raw_rows.append([cell.strip() for cell in line.split(delimiter)])
    if len(raw_rows) < 3:
        raise NetzschParseError("В файле слишком мало числовых точек.")

    sample_tokens = [cell for row in raw_rows[:8] for cell in row]
    decimal = _detect_decimal(metadata, sample_tokens)

    def col(name: str) -> np.ndarray:
        idx = mapping[name]
        values = []
        for row in raw_rows:
            if idx >= len(row):
                values.append(float("nan"))
            else:
                values.append(_parse_number(row[idx], decimal))
        return np.asarray(values, dtype=float)

    temperature = col("temperature")
    time_min = col("time")
    mass = col("mass")
    if "dsc" in mapping:
        heat = col("dsc")
        kind = "dsc"
        unit = "mW/mg"
    else:
        heat = col("dta")
        kind = "dta"
        unit = "uV/mg"

    n = temperature.size
    if "dtg" in mapping:
        dtg = col("dtg")
        dtg_computed = False
        dtg_dT = np.gradient(mass, temperature, edge_order=1)
    else:
        dtg, dtg_dT = compute_dtg(mass, time_min, temperature)
        dtg_computed = True

    if "sensitivity" in mapping:
        sensitivity = col("sensitivity")
    else:
        sensitivity = np.ones(n, dtype=float)

    finite = (
        np.isfinite(temperature)
        & np.isfinite(time_min)
        & np.isfinite(heat)
        & np.isfinite(mass)
    )
    if int(np.count_nonzero(finite)) < 3:
        raise NetzschParseError("После разбора осталось слишком мало конечных точек.")

    temperature = temperature[finite]
    time_min = time_min[finite]
    heat = heat[finite]
    mass = mass[finite]
    dtg = dtg[finite]
    dtg_dT = dtg_dT[finite]
    sensitivity = sensitivity[finite]

    median_dt = _median_delta(temperature)
    coarse = median_dt > COARSE_DT_C
    warnings: List[str] = []
    if coarse:
        warnings.append(
            "Шаг по температуре крупный "
            f"(медиана ΔT = {median_dt:.2f} °C > {COARSE_DT_C:.0f} °C). "
            "Исходные точки не заменяются."
        )
    if dtg_computed:
        warnings.append("Столбец ДТГ отсутствовал и был рассчитан численно (dMass/dt и dMass/dT).")

    return ThermalCurve(
        temperature_c=temperature,
        time_min=time_min,
        heat_flow=heat,
        mass_pct=mass,
        dtg_per_min=dtg,
        sensitivity=sensitivity,
        heat_flow_kind=kind,
        heat_flow_unit=unit,
        metadata=metadata,
        source_path=source_path,
        encoding=encoding,
        delimiter=delimiter,
        decimal=decimal,
        dtg_computed=dtg_computed,
        dtg_dT=dtg_dT,
        coarse_spacing=coarse,
        median_delta_t_c=median_dt,
        warnings=warnings,
    )


def parse_netzsch_bytes(raw: bytes, *, source_path: str = "") -> ThermalCurve:
    text, encoding = decode_netzsch_bytes(raw)
    return parse_netzsch_text(text, source_path=source_path, encoding=encoding)


def parse_netzsch_file(path: Union[str, Path]) -> ThermalCurve:
    file_path = Path(path)
    raw = file_path.read_bytes()
    return parse_netzsch_bytes(raw, source_path=str(file_path))
