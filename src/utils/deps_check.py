"""Runtime dependency list (Layer 1)."""

from __future__ import annotations

RUNTIME_DEPS: tuple[tuple[str, str], ...] = (
    ("streamlit", "streamlit"),
    ("numpy", "numpy"),
    ("pandas", "pandas"),
    ("matplotlib", "matplotlib"),
    ("scipy", "scipy"),
    ("lmfit", "lmfit"),
    ("openpyxl", "openpyxl"),
    ("plotly", "plotly"),
    ("PIL", "pillow"),
)

OBSOLETE_PIP_PACKAGES: tuple[str, ...] = ("kaleido", "choreographer")


def missing_runtime_deps() -> list[str]:
    missing: list[str] = []
    for import_name, pip_name in RUNTIME_DEPS:
        try:
            __import__(import_name)
        except ImportError:
            missing.append(pip_name)
    return missing
