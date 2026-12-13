#!/bin/sh
set -eu
cd "$(dirname "$0")"
case "$(uname -sm)" in "Darwin arm64") ;; *) echo 'Requires an Apple Silicon Mac.' >&2; exit 1 ;; esac
test -x /usr/bin/xcrun
mkdir -p dist
tmp=$(mktemp -d "${TMPDIR:-/tmp}/trascrivi-build.XXXXXX")
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
app="$tmp/Trascrivi.app"
mkdir -p "$app/Contents/Resources" "$app/Contents/MacOS"
r="$app/Contents/Resources"
m="$app/Contents/MacOS"
for f in lezioni.py interfaccia.py lingue.py preferenze.py trascrivi; do cp "src/python/$f" "$r/$f"; done
chmod 755 "$r/trascrivi"
cp assets/AppIcon.icns "$r/"
for f in AppleSpeech.swift Recorder.swift RecorderInfo.plist; do cp "src/macos/$f" "$r/$f"; done
xcrun swiftc -O -target arm64-apple-macosx26.0 src/macos/Launcher.swift -o "$m/Trascrivi"
xcrun swiftc -O -target arm64-apple-macosx26.0 -parse-as-library src/macos/AppleSpeech.swift -o "$m/AppleSpeech"
xcrun swiftc -O -target arm64-apple-macosx26.0 -parse-as-library src/macos/Recorder.swift -o "$m/Registratore" \
  -Xlinker -sectcreate -Xlinker __TEXT -Xlinker __info_plist -Xlinker src/macos/RecorderInfo.plist
cat > "$app/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>CFBundleName</key><string>Trascrivi</string>
<key>CFBundleDisplayName</key><string>Trascrivi</string>
<key>CFBundleIdentifier</key><string>local.trascrivi.app</string>
<key>CFBundleExecutable</key><string>Trascrivi</string>
<key>CFBundleIconFile</key><string>AppIcon</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleShortVersionString</key><string>1.3</string>
<key>CFBundleVersion</key><string>4</string>
<key>LSMinimumSystemVersion</key><string>26.0</string>
<key>NSHighResolutionCapable</key><true/>
<key>NSMicrophoneUsageDescription</key><string>Records audio only when you start a recording. Audio stays on this Mac.</string>
</dict></plist>
PLIST
for exe in AppleSpeech Registratore; do codesign --force --sign - --timestamp=none "$m/$exe"; done
codesign --force --sign - --timestamp=none "$app"
codesign --verify --deep --strict "$app"
test ! -e dist/Trascrivi.app || { echo 'dist/Trascrivi.app already exists; move it before rebuilding.' >&2; exit 1; }
mv "$app" dist/Trascrivi.app
printf 'Built and verified dist/Trascrivi.app\n'
