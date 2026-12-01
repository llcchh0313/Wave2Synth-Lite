#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
if command -v python >/dev/null 2>&1; then
  exec python main.py "$@"
else
  exec python3 main.py "$@"
fi
