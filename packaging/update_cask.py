#!/usr/bin/env python3
"""Pin the Homebrew cask to the exact, final app archive being published."""
import argparse
import hashlib
from pathlib import Path
import plistlib
import re
import zipfile


def update_cask(archive: Path, destination: Path) -> None:
    with zipfile.ZipFile(archive) as package:
        info = plistlib.loads(package.read("RawConvert.app/Contents/Info.plist"))
    version = info["CFBundleShortVersionString"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Expected a three-part app version, got %r" % version)
    if archive.name != "RawConvert-%s-app.zip" % version:
        raise ValueError("Archive name does not match the app version")
    checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text('''cask "rawconvert" do
  version "%s"
  sha256 "%s"

  url "https://github.com/IAmLuisJ/RawConvert/releases/download/v#{version}/RawConvert-#{version}-app.zip"
  name "RawConvert"
  desc "Safely convert Canon RAW photos to DNG, HEIC, or JPEG"
  homepage "https://iamluisj.github.io/RawConvert/"

  depends_on formula: "exiftool"
  depends_on macos: :monterey

  app "RawConvert.app"
  binary "#{appdir}/RawConvert.app/Contents/MacOS/RawConvert", target: "rawconvert"

  caveats <<~EOS
    Open RawConvert from Applications or Spotlight, or run: rawconvert
    Python is included. Adobe DNG Converter is a separate, optional download.
    If macOS blocks the first launch, see the guide:
      https://iamluisj.github.io/RawConvert/#install
  EOS
end
''' % (version, checksum))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    update_cask(args.archive, Path(__file__).resolve().parent.parent /
                "Casks" / "rawconvert.rb")
