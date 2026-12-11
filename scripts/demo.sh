#!/usr/bin/env sh
# Demostración en Linux o macOS, sin hardware (entorno virtual simulado).
set -e
cd "$(dirname "$0")/.."
[ -d .venv ] || python3 -m venv .venv
. .venv/bin/activate
python -m pip install --quiet -e .
exec python -m monitoreo demo --campana 7 "$@"
