"""Start Streamlit after a runtime-deps check."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.utils.deps_check import missing_runtime_deps


def main() -> int:
    missing = missing_runtime_deps()
    if missing:
        print("Missing packages:", ", ".join(missing), file=sys.stderr)
        print("Run ./install.sh", file=sys.stderr)
        return 1
    cmd = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(ROOT / "app.py"),
        "--server.headless=true",
    ]
    return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main())
