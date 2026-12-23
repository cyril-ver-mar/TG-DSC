"""Import-direction smoke: core must not import Streamlit or sqlite."""

from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "src" / "core"


def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                names.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module.split(".")[0])
    return names


def test_core_has_no_streamlit_or_sql():
    forbidden = {"streamlit", "sqlite3"}
    for path in CORE.glob("*.py"):
        found = _imports(path) & forbidden
        assert not found, f"{path.name} imports {found}"
        text = path.read_text(encoding="utf-8")
        assert "import streamlit" not in text
        assert "sqlite3" not in text
