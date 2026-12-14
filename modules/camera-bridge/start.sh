#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PORT="${CAMERA_BRIDGE_PORT:-8765}"
HOST="${CAMERA_BRIDGE_HOST:-127.0.0.1}"
VENV_DIR="$SCRIPT_DIR/.venv"

if [[ ! -d "$VENV_DIR" ]]; then
  echo "Creating virtual environment in $VENV_DIR..."
  python3 -m venv "$VENV_DIR"
  "$VENV_DIR/bin/pip" install --upgrade pip >/dev/null
  "$VENV_DIR/bin/pip" install -r "$SCRIPT_DIR/requirements.txt"
fi

echo "Starting USB Camera Bridge on http://${HOST}:${PORT}"
exec "$VENV_DIR/bin/uvicorn" server:app --app-dir "$SCRIPT_DIR" --host "$HOST" --port "$PORT"
