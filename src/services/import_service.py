"""Import NETZSCH files into ThermalCurve objects (Layer 4)."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, List, Union

from src.core.models import ThermalCurve
from src.core.parser import NetzschParseError, parse_netzsch_bytes, parse_netzsch_file
from src.utils.logging_setup import get_logger

logger = get_logger()


def import_netzsch_file(path: Union[str, Path]) -> ThermalCurve:
    try:
        curve = parse_netzsch_file(path)
    except Exception:
        logger.exception("Не удалось разобрать файл %s", path)
        raise
    logger.info("Импортирован файл %s (%s точек)", path, curve.n_points)
    return curve


def import_netzsch_bytes(raw: bytes, filename: str = "") -> ThermalCurve:
    try:
        curve = parse_netzsch_bytes(raw, source_path=filename)
    except NetzschParseError:
        logger.exception("Ошибка разбора загруженного файла %s", filename)
        raise
    except Exception:
        logger.exception("Неожиданная ошибка импорта %s", filename)
        raise
    logger.info("Импортирован загруженный файл %s (%s точек)", filename, curve.n_points)
    return curve


def import_many_files(paths: Iterable[Union[str, Path]]) -> List[ThermalCurve]:
    return [import_netzsch_file(path) for path in paths]
