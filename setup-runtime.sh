#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ "$#" -gt 1 ] || { [ "$#" -eq 1 ] && [ "$1" != "--mlx" ]; }; then
    echo 'Usage: ./setup-runtime.sh [--mlx]' >&2; exit 64
fi
python="${TRASCRIVI_PYTHON:-/opt/homebrew/bin/python3.12}"
runtime="$HOME/Library/Application Support/Trascrivi/Runtime MLX"
"$python" -c 'import tkinter; assert tkinter.TkVersion >= 8.6, "Tk 8.6+ required"'
if [ ! -x "$runtime/bin/python" ]; then "$python" -m venv "$runtime"; fi
"$runtime/bin/python" -m pip --disable-pip-version-check install -r requirements.txt
if [ "${1-}" = "--mlx" ]; then "$runtime/bin/python" -m pip --disable-pip-version-check install -r requirements-mlx.txt; fi
echo 'Runtime ready. No model weights have been downloaded.'
