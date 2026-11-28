# Building and shipping RawConvert

The recommended download is **`RawConvert-<version>-app.zip`**, containing
a self-contained **RawConvert.app** for both Apple Silicon and Intel.
The source zip remains available for developers and older workflows.
User-facing installation steps are in [LAUNCH.md](../LAUNCH.md).

## Build a release on macOS

The build machine needs Python, Apple's build tools, and PyInstaller.
**End users need none of those.** A universal2 Python runtime is required
to build the app for both processor families. For release builds, use a
maintained universal2 Python from [python.org](https://www.python.org/downloads/macos/).
Apple's bundled Python also works for local builds where available.

`make_app.sh` creates `build/venv` and installs a pinned PyInstaller if
needed. To select a different build Python, set
`RAWCONVERT_BUILD_PYTHON=/path/to/python3` before creating that environment.
If switching interpreters, recreate `build/venv` first.

1. Update `rawconvert.__version__` and `CHANGELOG.md`.
2. Run tests: `python3 -m unittest -v`.
3. Run `packaging/make_release.sh`.

This creates:

- `dist/RawConvert-<version>-app.zip` — the recommended download, with
  Python and its license inside the app.
- `dist/RawConvert-<version>.zip` — the legacy/source download, with its
  command launcher and launch guide.
- `dist/SHA256SUMS.txt` — checksums for the exact two archives.
- `Casks/rawconvert.rb` — updated to the app's version and SHA-256.

The app's executable is checked for **both** architectures, the bundle
version is set to the release version, and its signature is verified.
Build just the app with `packaging/make_app.sh`; build just the source zip
with `packaging/make_release.sh --source-only`.

Without a Developer ID, builds are ad-hoc signed and not notarized. Users
must approve first launch in **Privacy & Security → Open Anyway**.

## Optional: Developer ID signing and notarization

This removes the unidentified-developer hurdle. It needs an
[Apple Developer Program](https://developer.apple.com/programs/) membership.

1. Install a **Developer ID Application** certificate in your keychain.
   Find its name with `security find-identity -v -p codesigning`.
2. Store notarization credentials using `xcrun notarytool store-credentials`
   with the keychain profile name `rawconvert-notary`.
3. Build and sign, then notarize and staple:

```sh
packaging/make_release.sh --sign "Developer ID Application: Luis Juarez (TEAMID)"
xcrun notarytool submit dist/RawConvert-<version>-app.zip \
    --keychain-profile rawconvert-notary --wait
xcrun stapler staple dist/RawConvert.app
xcrun stapler validate dist/RawConvert.app
ditto -c -k --keepParent dist/RawConvert.app dist/RawConvert-<version>-app.zip
python3 packaging/update_cask.py dist/RawConvert-<version>-app.zip
```

**Stapling changes the app archive.** Regenerate `dist/SHA256SUMS.txt`
after the final zip, too. The cask checksum must match the final uploaded
archive, not the pre-notarization build.

## Publish the app and the Homebrew cask together

This repository doubles as the Homebrew tap via its `Casks/` directory.
No separate `homebrew-*` repository is needed; users tap the explicit URL.

After building (and optionally notarizing):

1. Verify the packaged app's checkup, compare, conversion, quit, and
   reopen flows on a Mac. Test a fresh download to exercise Gatekeeper.
2. Commit the release code and generated `Casks/rawconvert.rb` to `main`.
3. Tag that commit `v<version>` and push the commit and tag.
4. Publish a GitHub release with the **exact** app zip, source zip, and
   checksum file built above. Do not rebuild the archive after recording
   its cask checksum.
5. Test the documented install from a clean Homebrew setup:

```sh
brew tap iamluisj/rawconvert https://github.com/IAmLuisJ/RawConvert
brew install --cask iamluisj/rawconvert/rawconvert
rawconvert doctor
```

The app download and the cask require the app asset to exist on the tagged
GitHub release. Until that first app release is published, the website
detects the older zip and shows its command-file instructions. The download
button prefers `-app.zip` over a source zip even when both are attached.

## Runtime behavior

- PyInstaller bundles Python and the browser wizard. The outer launch
  process starts a detached server and exits so another Spotlight launch
  can reopen the wizard. `--serve` is its internal foreground-server flag.
- The server stores its browser URL in an owner-only session file under
  `~/Library/Application Support/RawConvert/`. Relaunch checks its token
  against the running server before opening that URL. The same directory
  holds `launch.log`; startup failures also appear in a Mac dialog.
- The Homebrew cask exposes the bundled executable as `rawconvert`.
  No arguments opens the wizard; `rawconvert doctor`, `scan`, `process`,
  etc. dispatch to the CLI. Conversion and compare subprocesses reuse the
  same executable with `RAWCONVERT_RUN_CLI=1`.
- The wizard's **Quit RawConvert** action cancels any active conversion
  and stops the local server. Closing just the browser tab keeps it running.
- exiftool is discovered from PATH and standard Apple Silicon/Intel
  Homebrew locations, since Finder doesn't inherit the user's shell PATH.
  The cask installs it as a dependency. The optional
  `packaging/vendor/exiftool` bundle path remains supported; include the
  tool's license and attribution when vendoring it.
- Adobe DNG Converter is a separate user-installed dependency. Do not
  include it in the release archive.
