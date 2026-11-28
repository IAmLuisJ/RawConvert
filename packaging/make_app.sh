#!/bin/zsh
# Build the self-contained RawConvert.app with PyInstaller.
# Usage: packaging/make_app.sh [--sign "Developer ID Application: Name (TEAM)"]
# Builds for BOTH Apple Silicon and Intel. Use a universal2 Python runtime;
# RAWCONVERT_BUILD_PYTHON can select one installed from python.org.
# See packaging/APP_NOTES.md for the full signing + notarization flow.
set -euo pipefail
cd "$(dirname "$0")/.."

SIGN_ID=""
if (( $# )); then
  if [[ $# -ne 2 || "$1" != "--sign" || -z "$2" ]]; then
    echo 'Usage: packaging/make_app.sh [--sign "Developer ID Application: Name (TEAM)"]' >&2
    exit 2
  fi
  SIGN_ID="$2"
fi
BUILD_PYTHON="${RAWCONVERT_BUILD_PYTHON:-/usr/bin/python3}"
VERSION=$("$BUILD_PYTHON" -c "import rawconvert; print(rawconvert.__version__)")
export PYINSTALLER_CONFIG_DIR="$PWD/build/pyinstaller-cache"

# Build-machine-only dependency; end users never need Python packages.
if [ ! -x build/venv/bin/pyinstaller ]; then
  "$BUILD_PYTHON" -m venv build/venv
  build/venv/bin/python -m pip install 'pyinstaller==6.21.0'
fi

# Optional: bundle exiftool (redistributable under the Artistic License).
# Place the standalone exiftool directory at packaging/vendor/exiftool
# and it ships inside the app; otherwise the app uses one from PATH.
VENDOR_ARGS=()
if [ -e packaging/vendor/exiftool ]; then
  VENDOR_ARGS=(--add-data "packaging/vendor/exiftool:vendor")
fi
SIGN_ARGS=()
if [[ -n "$SIGN_ID" ]]; then
  SIGN_ARGS=(--codesign-identity "$SIGN_ID")
fi

PYTHON_LICENSE=$(build/venv/bin/python -c 'import sysconfig; from pathlib import Path; print(Path(sysconfig.get_path("stdlib")) / "LICENSE.txt")')
cp "$PYTHON_LICENSE" build/PYTHON_LICENSE.txt

build/venv/bin/pyinstaller --noconfirm --clean --windowed --onedir \
  --name RawConvert \
  --target-architecture universal2 \
  --osx-bundle-identifier com.luisjuarez.rawconvert \
  --add-data "gui/index.html:gui" \
  --add-data "build/PYTHON_LICENSE.txt:." \
  --add-data "LICENSE:." \
  "${VENDOR_ARGS[@]}" \
  "${SIGN_ARGS[@]}" \
  rawconvert_gui.py

APP="dist/RawConvert.app"
# PyInstaller's default bundle version is unrelated to our release version.
build/venv/bin/python - "$APP/Contents/Info.plist" "$VERSION" <<'PY'
import plistlib
import sys
from pathlib import Path
path = Path(sys.argv[1])
info = plistlib.loads(path.read_bytes())
info.update(CFBundleShortVersionString=sys.argv[2], CFBundleVersion=sys.argv[2],
            LSMinimumSystemVersion="12.0")
path.write_bytes(plistlib.dumps(info))
PY
lipo -verify_arch arm64 "$APP/Contents/MacOS/RawConvert"
lipo -verify_arch x86_64 "$APP/Contents/MacOS/RawConvert"
echo "Built $APP (version $VERSION)"

if [ -n "$SIGN_ID" ]; then
  # PyInstaller signed the nested libraries with this identity at build time.
  codesign --force --options runtime --timestamp \
    --sign "$SIGN_ID" "$APP"
  codesign --verify --deep --strict "$APP"
  echo "Signed. Next: notarize (see packaging/APP_NOTES.md):"
  echo "  xcrun notarytool submit dist/RawConvert-$VERSION-app.zip \\"
  echo "    --keychain-profile rawconvert-notary --wait"
  echo "  xcrun stapler staple $APP"
else
  codesign --force --sign - "$APP"
  codesign --verify --deep --strict "$APP"
  echo "Ad-hoc signed build: first launch requires Privacy & Security > Open Anyway."
fi
ditto -c -k --keepParent "$APP" "dist/RawConvert-$VERSION-app.zip"
echo "Created dist/RawConvert-$VERSION-app.zip (includes Python; no Terminal needed)."
