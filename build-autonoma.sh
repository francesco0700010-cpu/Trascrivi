#!/bin/sh
set -eu
cd "$(dirname "$0")"
case "$(uname -sm)" in "Darwin arm64") ;; *) echo 'Build: Apple Silicon Mac required.' >&2; exit 1 ;; esac
python="${TRASCRIVI_PYTHON:-/opt/homebrew/bin/python3.12}"
tmp="$(mktemp -d "${TMPDIR:-/tmp}/trascrivi-autonoma.XXXXXX")"
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
"$python" -c 'import tkinter; assert tkinter.TkVersion >= 8.6'
"$python" -m venv "$tmp/env"
"$tmp/env/bin/python" -m pip --disable-pip-version-check install 'pyinstaller==6.22.3' -r requirements.txt -r requirements-mlx.txt
lib=$("$tmp/env/bin/python" -c 'import sysconfig; print(sysconfig.get_paths()["purelib"])')
export HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 TRANSFORMERS_OFFLINE=1
export PYINSTALLER_CONFIG_DIR="$tmp/cache"
"$tmp/env/bin/python" -m PyInstaller --noconfirm --windowed --onedir \
  --name Trascrivi --osx-bundle-identifier local.trascrivi.autonoma \
  --target-architecture arm64 --icon "$PWD/assets/AppIcon.icns" \
  --distpath "$tmp/dist" --workpath "$tmp/work" --specpath "$tmp" \
  --hidden-import interfaccia --hidden-import mlx._reprlib_fix --hidden-import mlx.__array_api_info --hidden-import mlx._distributed_utils \
  --hidden-import reportlab.pdfbase._fontdata --collect-data reportlab \
  --hidden-import mlx_audio.stt.models.cohere_asr_v2 --collect-data mlx_audio.stt.models.cohere_asr_v2 \
  --exclude-module mlx_audio.tts --exclude-module mlx_audio.sts --exclude-module torch --exclude-module tensorflow \
  --collect-binaries mlx --add-data "$lib/mlx/lib/mlx.metallib:mlx/lib" \
  --copy-metadata mlx --copy-metadata mlx_audio --copy-metadata huggingface_hub --copy-metadata tokenizers \
  "$PWD/src/python/avvio_autonomo.py"
app="$tmp/dist/Trascrivi.app"; m="$app/Contents/MacOS"
xcrun swiftc -O -target arm64-apple-macosx26.0 -parse-as-library src/macos/AppleSpeech.swift -o "$m/AppleSpeech"
xcrun swiftc -O -target arm64-apple-macosx26.0 -parse-as-library src/macos/Media.swift -o "$m/MediaTrascrivi"
xcrun swiftc -O -target arm64-apple-macosx26.0 -parse-as-library src/macos/Recorder.swift -o "$m/Registratore" \
  -Xlinker -sectcreate -Xlinker __TEXT -Xlinker __info_plist -Xlinker src/macos/RecorderInfo.plist
/usr/libexec/PlistBuddy -c 'Add :LSMinimumSystemVersion string 27.0' "$app/Contents/Info.plist"
/usr/libexec/PlistBuddy -c 'Set :CFBundleShortVersionString 1.3' "$app/Contents/Info.plist"
/usr/libexec/PlistBuddy -c 'Add :NSMicrophoneUsageDescription string Records audio only when you start a recording. Audio stays on this Mac.' "$app/Contents/Info.plist"
for x in AppleSpeech Registratore MediaTrascrivi; do codesign --force --sign - --timestamp=none "$m/$x"; done
codesign --force --sign - --timestamp=none "$app"
codesign --verify --deep --strict "$app"
mkdir -p dist
test ! -e dist/Trascrivi-Autonoma.app || { echo 'dist/Trascrivi-Autonoma.app already exists' >&2; exit 1; }
mv "$app" dist/Trascrivi-Autonoma.app
