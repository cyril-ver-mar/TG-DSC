"""L1 — paths and runtime dirs."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
EXPORTS_DIR = ROOT / "exports"
SESSIONS_DIR = DATA_DIR / "sessions"
SESSION_DB_PATH = DATA_DIR / "sessions.db"
LOG_DIR = DATA_DIR / "logs"
FIXTURES_DIR = ROOT / "tests" / "fixtures"


def ensure_runtime_dirs() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
