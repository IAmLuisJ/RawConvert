cask "rawconvert" do
  version "1.1.0"
  sha256 "a2adedb1bae1ab6735e9de1355ec1c0c6772caac618f4bae421e702e42192037"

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
