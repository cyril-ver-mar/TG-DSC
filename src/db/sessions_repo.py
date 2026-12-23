"""SQLite session index (Layer 3)."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterator, List, Optional

from src.utils.paths import SESSION_DB_PATH, ensure_runtime_dirs

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    created_at TEXT NOT NULL,
    sample_name TEXT,
    source_path TEXT,
    json_path TEXT NOT NULL UNIQUE,
    notes TEXT
);
"""


@contextmanager
def connect(db_path: Optional[Path] = None) -> Iterator[sqlite3.Connection]:
    ensure_runtime_dirs()
    path = Path(db_path) if db_path is not None else SESSION_DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        conn.executescript(SCHEMA)
        yield conn
        conn.commit()
    finally:
        conn.close()


def backup_db(db_path: Optional[Path] = None) -> Optional[Path]:
    ensure_runtime_dirs()
    path = Path(db_path) if db_path is not None else SESSION_DB_PATH
    if not path.exists():
        return None
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    dest = path.with_suffix(f".{stamp}.bak")
    dest.write_bytes(path.read_bytes())
    return dest


def upsert_session(
    name: str,
    json_path: Path,
    sample_name: str = "",
    source_path: str = "",
    notes: str = "",
    db_path: Optional[Path] = None,
) -> int:
    with connect(db_path) as conn:
        existing = conn.execute(
            "SELECT id FROM sessions WHERE json_path = ?", (str(json_path),)
        ).fetchone()
        now = datetime.now(timezone.utc).isoformat()
        if existing:
            conn.execute(
                """
                UPDATE sessions
                SET name=?, sample_name=?, source_path=?, notes=?, created_at=?
                WHERE id=?
                """,
                (name, sample_name, source_path, notes, now, existing["id"]),
            )
            return int(existing["id"])
        cur = conn.execute(
            """
            INSERT INTO sessions (name, created_at, sample_name, source_path, json_path, notes)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (name, now, sample_name, source_path, str(json_path), notes),
        )
        return int(cur.lastrowid)


def list_sessions(db_path: Optional[Path] = None) -> List[Dict]:
    with connect(db_path) as conn:
        rows = conn.execute("SELECT * FROM sessions ORDER BY created_at DESC").fetchall()
        return [dict(r) for r in rows]


def delete_session(session_id: int, db_path: Optional[Path] = None) -> None:
    backup_db(db_path)
    with connect(db_path) as conn:
        row = conn.execute(
            "SELECT json_path FROM sessions WHERE id = ?", (session_id,)
        ).fetchone()
        if row:
            path = Path(row["json_path"])
            if path.exists():
                path.unlink()
        conn.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
