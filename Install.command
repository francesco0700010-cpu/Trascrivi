#!/bin/sh
set -eu
cd "$(dirname "$0")"
mlx=0
launch=1
for arg in "$@"; do case "$arg" in --mlx) mlx=1;; --no-open) launch=0;; *) echo 'Usage: Install.command [--mlx] [--no-open]' >&2; exit 64;; esac; done
case "$(uname -sm)" in "Darwin arm64") ;; *) echo 'Serve un Mac Apple Silicon. / An Apple Silicon Mac is required.' >&2; exit 1 ;; esac
version="$(sw_vers -productVersion)"
[ "${version%%.*}" -ge 26 ] || { echo 'Serve macOS 26 o successivo. / macOS 26 or newer is required.' >&2; exit 1; }
bundle=./Trascrivi.app
[ -d "$bundle" ] || bundle=./dist/Trascrivi.app
test -d "$bundle" || { echo 'Trascrivi.app non trovato. / Trascrivi.app not found.' >&2; exit 1; }
codesign --verify --deep --strict "$bundle"
python="${TRASCRIVI_PYTHON:-/opt/homebrew/bin/python3.12}"
if ! "$python" -c 'import tkinter; assert tkinter.TkVersion>=8.6' 2>/dev/null ||
   [ ! -x /opt/homebrew/bin/ffmpeg ] || [ ! -x /opt/homebrew/bin/ffprobe ]; then
    echo 'Dipendenze mancanti / Missing dependencies. Homebrew: https://brew.sh' >&2
    echo 'brew install ffmpeg python@3.12 python-tk@3.12' >&2
    exit 1
fi
target="$HOME/Applications/Trascrivi.app"
# Never overwrite an existing app automatically.
test ! -e "$target" || { echo 'Trascrivi è già presente in Applicazioni. / Trascrivi already exists in your Applications folder.' >&2; exit 1; }
if [ "$mlx" -eq 1 ]; then ./setup-runtime.sh --mlx; else ./setup-runtime.sh; fi
mkdir -p "$HOME/Applications"
staging="$(mktemp -d "$HOME/Applications/.trascrivi-XXXXXX")"
trap 'rm -rf "$staging"' EXIT HUP INT TERM
ditto "$bundle" "$staging/Trascrivi.app"
codesign --verify --deep --strict "$staging/Trascrivi.app"
mv -n "$staging/Trascrivi.app" "$target"
test ! -e "$staging/Trascrivi.app" || { echo 'Applicazione già presente: nessuna sovrascrittura.' >&2; exit 1; }
printf 'Installata / Installed: %s\n' "$target"
if [ "$launch" -eq 1 ]; then open "$target"; fi
