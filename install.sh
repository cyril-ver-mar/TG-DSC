#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
PYTHON="${PYTHON:-}"
if [[ -z "$PYTHON" ]]; then
  if command -v python3.11 >/dev/null 2>&1; then
    PYTHON=python3.11
  else
    PYTHON=python3
  fi
fi
"$PYTHON" -m venv venv
./venv/bin/pip install --upgrade pip
./venv/bin/pip install -r requirements.txt
./venv/bin/python - <<'PY'
from src.utils.deps_check import missing_runtime_deps
missing = missing_runtime_deps()
if missing:
    raise SystemExit("Missing packages: " + ", ".join(missing))
print("Runtime imports OK")
PY
echo "Install finished. Run ./run.sh"
