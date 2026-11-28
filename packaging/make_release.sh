#!/bin/zsh
# Build the distributable zip: packaging/make_release.sh
# Output: app + source zips, SHA256SUMS.txt, and an updated Homebrew cask.
# --source-only preserves the legacy source distribution without building an app.
# Other arguments are passed to make_app.sh (e.g. --sign <identity>).
set -euo pipefail
cd "$(dirname "$0")/.."

BUILD_PYTHON="${RAWCONVERT_BUILD_PYTHON:-/usr/bin/python3}"
VERSION=$("$BUILD_PYTHON" -c "import rawconvert; print(rawconvert.__version__)")
NAME="RawConvert-$VERSION"
STAGE="dist/$NAME"

rm -rf "$STAGE" "dist/$NAME.zip"
mkdir -p "$STAGE/gui"

cp rawconvert.py rawconvert_gui.py rawconvert_launch.py RawConvert.command \
   README.md LAUNCH.md FORMATS.md CHANGELOG.md LICENSE "$STAGE/"
cp gui/index.html "$STAGE/gui/"
chmod +x "$STAGE/RawConvert.command"

# ditto preserves the launcher's executable bit (Finder-unzip safe)
ditto -c -k --keepParent "$STAGE" "dist/$NAME.zip"

echo "Built dist/$NAME.zip"
if [[ "${1:-}" == "--source-only" ]]; then
  shasum -a 256 "dist/$NAME.zip"
  exit 0
fi

packaging/make_app.sh "$@"
"$BUILD_PYTHON" packaging/update_cask.py "dist/$NAME-app.zip"
(
  cd dist
  shasum -a 256 "$NAME-app.zip" "$NAME.zip" > SHA256SUMS.txt
  cat SHA256SUMS.txt
)
echo "Upload these exact archives; rebuilding changes their checksums."
