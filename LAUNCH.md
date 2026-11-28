# Install and launch RawConvert on a Mac

## Download the app

App downloads are available starting with **v1.1.0**. If your release has
only `RawConvert-x.y.z.zip`, use the [older download instructions](#source-or-older-downloads).

1. Open [the latest release](https://github.com/IAmLuisJ/RawConvert/releases/latest).
2. Under **Assets**, download **`RawConvert-x.y.z-app.zip`**. GitHub's
   automatically generated **Source code** archives are for developers.
3. Double-click the zip in **Downloads** to unzip it.
4. Drag **RawConvert.app** into **Applications** in Finder.
5. Press **⌘ Space**, type **RawConvert**, and press **Return**. You can
   also double-click it in Applications or drag it into the Dock for next time.

Your browser opens with the RawConvert wizard. Python is included, so
you do not need Homebrew, Python packages, or Apple's Command Line Tools
to launch the app. Both Apple Silicon and Intel Macs are supported,
with macOS 12 or later.

### If macOS blocks the first launch

Current builds are not signed with an Apple Developer ID or notarized.
For the app you downloaded from **IAmLuisJ/RawConvert**:

1. Try to open **RawConvert.app** once and dismiss the blocked-app message.
2. Go to **Apple menu → System Settings → Privacy & Security**.
3. Scroll to **Security**, find the message about RawConvert, and click
   **Open Anyway**. Authenticate if asked, then confirm **Open**.
4. Open RawConvert again if the browser has not appeared.

This approves this app. A right-click → Open alone may not work on newer
macOS versions. See [Apple's first-launch instructions](https://support.apple.com/en-us/102445).

## Homebrew

Requires [Homebrew](https://brew.sh) and a published v1.1.0+ app release.
In Terminal, run:

```sh
brew tap iamluisj/rawconvert https://github.com/IAmLuisJ/RawConvert
brew install --cask iamluisj/rawconvert/rawconvert
```

Homebrew installs **RawConvert.app** into **Applications**, adds the
`rawconvert` command, and installs **exiftool** for the best JPEGs and
metadata preservation. Python is already inside the app. Launch with
Spotlight, Applications, or:

```sh
rawconvert
```

The same macOS first-launch approval may be needed. Homebrew follows its
own [supported macOS versions](https://docs.brew.sh/Installation).

To update:

```sh
brew update
brew upgrade --cask rawconvert
```

To uninstall the app, quit it in the wizard, then run
`brew uninstall --cask rawconvert`.

## Reopen or quit

- **Return to the wizard:** open RawConvert from Spotlight or Applications
  again. It reopens the running session in your browser.
- **Close the browser tab:** conversions continue running in the background.
- **Stop the app:** click **Quit RawConvert** at the top of the wizard.
  If a conversion is running, the wizard asks you to confirm before quitting.
- **Resume later:** open the app and choose the same photo folder. Finished
  conversions are remembered and skipped.

## Optional conversion tools

The wizard starts with a checkup. You can launch it before installing these.

| Tool | When you need it | How to install |
|---|---|---|
| Adobe DNG Converter | DNG conversions (the default format) | [Free download from Adobe](https://helpx.adobe.com/camera-raw/using/adobe-dng-converter.html); open its installer and complete installation |
| exiftool | Camera-rendered JPEGs and full metadata preservation | Included with the Homebrew install; otherwise `brew install exiftool` or [download from exiftool.org](https://exiftool.org) |
| Apple's `sips` | HEIC and re-rendered JPEGs | Already on your Mac |

Click **Re-check tools** in the wizard after installing a tool. Adobe DNG
Converter is installed separately and is not bundled with RawConvert.

## Source or older downloads

Use this for **v1.0.x**, `RawConvert-x.y.z.zip` (without `-app`), GitHub's
**Code → Download ZIP**, or a Git clone.

1. Unzip the download and open the extracted **RawConvert** folder.
2. Keep **all the files together**. `RawConvert.command` needs
   `rawconvert_gui.py`, `rawconvert.py`, and the `gui` folder beside it.
3. Double-click **RawConvert.command**. If blocked, follow the
   **Privacy & Security → Open Anyway** steps above for that file.
4. If prompted to install Apple's Command Line Tools, let installation
   finish, then open **RawConvert.command** again. An existing Python 3.9+
   from Homebrew or python.org also works with the current source launcher.
5. A Terminal window and the browser wizard open. **Keep that Terminal
   window open** while using this source version.

If the command file opens as text, right-click it and choose **Open With →
Terminal**. If macOS says it lacks execution permissions, open Terminal,
type `chmod +x ` (with a trailing space), drag **RawConvert.command** into
Terminal, and press Return. Then open the command file again.

Developers can also run `python3 rawconvert_gui.py` from the project folder.

## Troubleshooting

| What you see | What to do |
|---|---|
| No RawConvert result in Spotlight | Open **Finder → Applications** and double-click **RawConvert.app**. Check that you moved the app there after unzipping. |
| Browser says it cannot connect | Open RawConvert again; an old browser bookmark points at a server that may have quit. |
| App opens but an optional tool is missing | Follow the checkup's install link and click **Re-check tools**. |
| Permission denied for your photo folder or drive | Allow folder/drive access when macOS asks. Review **System Settings → Privacy & Security → Files and Folders** for RawConvert (or Terminal for the source launcher). |
| An older RawConvert session is already running | Open its browser tab, choose **Quit RawConvert**, then open the new app. |
| App reports a startup error | Read `~/Library/Application Support/RawConvert/launch.log` using **Finder → Go → Go to Folder**. Include the error when [reporting an issue](https://github.com/IAmLuisJ/RawConvert/issues). |

The wizard and conversions run on your Mac. Originals are only set aside
after verification; deleting the staging folder is always your choice.
