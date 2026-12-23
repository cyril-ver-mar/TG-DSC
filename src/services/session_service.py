"""Save / load analysis sessions as JSON + SQLite index (Layer 4)."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

from src.core.models import ThermalCurve
from src.db.sessions_repo import delete_session, list_sessions, upsert_session
from src.utils.paths import SESSIONS_DIR, ensure_runtime_dirs


def _json_default(value: Any) -> Any:
    if hasattr(value, "tolist"):
        return value.tolist()
    if hasattr(value, "to_dict"):
        return value.to_dict()
    raise TypeError(f"Нельзя сериализовать {type(value)!r}")


def save_session(
    name: str,
    payload: Dict[str, Any],
    *,
    sample_name: str = "",
    source_path: str = "",
    notes: str = "",
    sessions_dir: Optional[Path] = None,
    db_path: Optional[Path] = None,
) -> Path:
    ensure_runtime_dirs()
    folder = Path(sessions_dir) if sessions_dir is not None else SESSIONS_DIR
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    safe = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in name).strip("_") or "session"
    path = folder / f"{safe}_{stamp}.json"
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, default=_json_default),
        encoding="utf-8",
    )
    upsert_session(
        name=name,
        json_path=path,
        sample_name=sample_name,
        source_path=source_path,
        notes=notes,
        db_path=db_path,
    )
    return path


def load_session(path: Path) -> Dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def restore_curves(payload: Dict[str, Any]) -> list[ThermalCurve]:
    curves = []
    for item in payload.get("curves") or []:
        curves.append(ThermalCurve.from_serializable(item))
    return curves


def list_saved_sessions(db_path: Optional[Path] = None) -> list[dict]:
    return list_sessions(db_path)


def remove_session(session_id: int, db_path: Optional[Path] = None) -> None:
    delete_session(session_id, db_path=db_path)
