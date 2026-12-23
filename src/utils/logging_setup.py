"""File + console logging (Layer 1)."""

from __future__ import annotations

import logging
from pathlib import Path

from src.utils.paths import LOG_DIR, ensure_runtime_dirs

_CONFIGURED = False


def get_logger(name: str = "tg_dsc") -> logging.Logger:
    global _CONFIGURED
    logger = logging.getLogger(name)
    if _CONFIGURED:
        return logger
    ensure_runtime_dirs()
    logger.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    stream = logging.StreamHandler()
    stream.setFormatter(formatter)
    logger.addHandler(stream)
    log_path = Path(LOG_DIR) / "tg_dsc.log"
    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    logger.propagate = False
    _CONFIGURED = True
    return logger
