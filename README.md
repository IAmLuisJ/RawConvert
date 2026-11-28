# RawConvert

Safely convert Canon **CR2/CR3** RAW files to **JPEG**, **HEIC**, or **lossy
DNG** on macOS to reclaim disk space — with verification before anything is
removed, and **no automatic deletion, ever**.

The Mac app includes Python; nothing to `pip install`.

![The RawConvert wizard converting a folder of RAW photos](assets/RawConvertScreenshot.png)

## ⚠️ Understand the trade first

RAW → JPEG/HEIC is one-way. You permanently lose the RAW editing latitude
(highlight recovery, white balance, etc.). Lossy DNG stays a RAW file
(editable) and shrinks files an estimated 45–95% depending on the camera —
real-world 45 MP CR3s measured at ~6% of original size, beating JPEG/HEIC
while staying editable. JPEG/HEIC are "developed" but save a predictable
~75–90%. Back up the drive before the final cleanup step if you can.

**[FORMATS.md](FORMATS.md) explains the trade-offs in depth** — what each
format keeps and loses, size expectations, compatibility, and how to decide.

## Install and launch

**Photographers: start at the [RawConvert page](https://iamluisj.github.io/RawConvert/)** —
what it does, why it's safe, and how to get started.

### Download the Mac app (recommended, v1.1.0+)

1. Download **`RawConvert-x.y.z-app.zip`** from
   [Releases](https://github.com/IAmLuisJ/RawConvert/releases/latest) and unzip it.
2. Drag **RawConvert.app** into **Applications**.
3. Press **⌘ Space**, type **RawConvert**, and press **Return**.
4. The wizard opens in your browser. Its checkup screen explains any
   optional conversion tools you need.

Python is bundled. There is no command file to find or Terminal window to
keep open. The app runs on Apple Silicon and Intel Macs, macOS 12 or later.

**First launch blocked?** For an app you downloaded from this repository,
try opening it once, then go to **System Settings → Privacy & Security →
Open Anyway** and confirm. Current builds are not Apple-notarized.
[Apple's instructions](https://support.apple.com/en-us/102445) explain this
per-app approval.

If the release only contains `RawConvert-x.y.z.zip`, it is the older source
download. Follow the [command-file launch guide](LAUNCH.md#source-or-older-downloads).

### Install with Homebrew

[Homebrew](https://brew.sh) installs the app and exiftool together:

```sh
brew tap iamluisj/rawconvert https://github.com/IAmLuisJ/RawConvert
brew install --cask iamluisj/rawconvert/rawconvert
```

Then open **RawConvert** from **Applications** or **Spotlight**, or run
`rawconvert`. Update with `brew update` followed by
`brew upgrade --cask rawconvert`. This repository is the tap; no separate
Homebrew repository is required.

**[Full launch guide and troubleshooting](LAUNCH.md)** — first launch,
reopening the browser, quitting, older downloads, and optional tools.

The wizard walks through tool checkup → choose folder → compare one photo
→ convert → review originals in Finder. Its page is served only to your
own Mac (`127.0.0.1`) with a per-session token. Closing the browser leaves
the app running; open RawConvert again to return to it. Use **Quit
RawConvert** in the wizard to stop the app.

## Requirements

| Tool | Needed for | Install |
|---|---|---|
| macOS `sips` | everything | built in |
| Python 3.9+ | source download only | included in the Mac app; otherwise [python.org](https://www.python.org/downloads/macos/) or `brew install python` |
| [exiftool](https://exiftool.org) | best JPEGs (camera-rendered, full metadata) | macOS package from exiftool.org, or `brew install exiftool` |
| [Adobe DNG Converter](https://helpx.adobe.com/camera-raw/using/adobe-dng-converter.html) | `--to dng` only | free download |

Check what you have:

```sh
python3 rawconvert.py doctor
```

With the Homebrew install, use `rawconvert doctor`. The same `rawconvert`
prefix works for all CLI commands below in place of `python3 rawconvert.py`.

## Commands

| Command | What it does | Key options |
|---|---|---|
| `doctor` | Check which external tools are installed, with install links | |
| `scan FOLDER` | Inventory RAW files: counts, sizes, estimated savings | `--no-recurse` |
| `compare RAWFILE` | Convert **one** file to every available format — JPEG via *both* engines (camera-embedded and sips re-render) — and open the results in Preview | `--quality` |
| `convert FOLDER` | Convert all RAW files with per-file progress and ETA (idempotent — re-run to resume) | `--to FMT`, `--sample N`, `--quality`, `--render`, `--output DIR`, `--no-recurse`, `--batch-size N`, `--quiet`, `--dry-run` |
| `process FOLDER` | **One-shot pipeline**: scan → convert → verify → stage originals for manual deletion | same options as `convert` |
| `verify FOLDER` | Validate outputs: existence, readability, pixel dimensions | `--to FMT` |
| `status FOLDER` | Per-format size comparison table from the manifest | |
| `cleanup FOLDER` | Stage verified originals + rejected-format outputs for manual deletion | `--keep FMT`, `--dry-run` |

`FMT` is `jpeg`, `heic`, or `dng` — **`dng` is the default everywhere**
(it measured best on real CR3s; see [FORMATS.md](FORMATS.md)). All folder
commands recurse into subfolders by default and skip hidden files (including
the `._*` metadata sidecars macOS scatters on FAT/exFAT drives).

## Workflow

```sh
# 1. See what's on the drive
python3 rawconvert.py scan /Volumes/MyDrive/Photos

# 2. Pick one representative photo and compare all formats side by side —
#    converts it to every available format (JPEG via both engines: the
#    camera's embedded JPEG and a sips re-render at --quality) and opens
#    everything in Preview
python3 rawconvert.py compare /Volumes/MyDrive/Photos/2023/IMG_0421.CR3

# (optional) trial a larger sample per format and compare aggregate sizes
python3 rawconvert.py convert /Volumes/MyDrive/Photos --to jpeg --sample 10
python3 rawconvert.py convert /Volumes/MyDrive/Photos --to heic --sample 10
python3 rawconvert.py convert /Volumes/MyDrive/Photos --to dng  --sample 10
python3 rawconvert.py status  /Volumes/MyDrive/Photos

# 3. Once you've picked a format, run the whole pipeline in one command —
#    scan, convert, verify, and stage originals (dng is the default;
#    add --to heic/jpeg to override). Safe to interrupt & re-run.
python3 rawconvert.py process /Volumes/MyDrive/Photos

# 4. Spot-check, then empty the staging folder YOURSELF
#    /Volumes/MyDrive/Photos/_rawconvert_trash/
```

Prefer step-by-step control? The pipeline stages are also standalone
commands: `convert`, then `verify`, then `cleanup` (same defaults and
options). Failed files never have their originals staged either way.

Add `--dry-run` to `convert` or `cleanup` to preview without changing
anything, and `--no-recurse` to `scan` or `convert` to limit a run to the top
level of a folder.

### Writing outputs to a different drive

By default outputs sit next to their RAW files. Use `--output DIR` to mirror
the source folder structure somewhere else — for example a second external
drive:

```sh
python3 rawconvert.py convert /Volumes/MyDrive/Photos --to heic \
    --output /Volumes/OtherDrive/PhotosConverted
# /Volumes/MyDrive/Photos/2021/trip/IMG_001.CR3
#   -> /Volumes/OtherDrive/PhotosConverted/2021/trip/IMG_001.heic
```

The manifest remembers where each output went, so `verify`, `status`, and
`cleanup` are unchanged — you still point them at the *source* folder.
During `cleanup`, rejected-format outputs are staged in a
`_rawconvert_trash/` on the drive they live on (moves never cross volumes).

## When conversions fail

Each failure is classified with an error code and appended to
`_rawconvert_errors.log` in the scanned folder, including the raw engine
output, a diagnosis, and concrete debug steps:

| Code | Meaning |
|---|---|
| RC01 | macOS `._*` metadata sidecar, not a real photo (now skipped automatically) |
| RC02 | File under 1 MB — truncated or not a real RAW |
| RC03 | macOS can't decode this RAW (corrupt file, or camera not supported by this macOS) |
| RC04 | Required tool not installed (see `doctor`) |
| RC05 | Destination drive full |
| RC06 | Permission denied (check Privacy & Security settings / read-only mount) |
| RC99 | Unknown — engine output preserved in the log |

Failed files are never touched by `cleanup`, so nothing is at risk while you
investigate.

## Safety model

- Outputs are written next to their RAW (`IMG_0001.CR3` → `IMG_0001.heic`),
  or mirrored under `--output DIR`, via a `.partial` temp name —
  interruptions never leave corrupt outputs.
- State lives in `_rawconvert_manifest.csv` in the target folder; re-running
  `convert` skips finished files, so a mid-batch drive disconnect is harmless.
- Existing files the tool didn't create are **never overwritten** (reported
  as collisions).
- `cleanup` only touches originals whose output passed `verify`, and it only
  *moves* them into `_rawconvert_trash/` on the same drive. Deleting that
  folder is always a manual, human step.

## Files the tool creates

| File | Where | Purpose |
|---|---|---|
| `_rawconvert_manifest.csv` | scanned folder | Per-file conversion state (drives resume, `verify`, `status`, `cleanup`) |
| `_rawconvert_errors.log` | scanned folder | Classified failures with diagnosis and debug steps |
| `_rawconvert_trash/` | scanned folder (and output drive, for rejected formats) | Staging area for `cleanup` — emptied only by you |
| `rawconvert_compare_*/` | system temp folder | Throwaway outputs from `compare` |

## Notes

- JPEG uses the full-resolution JPEG your camera already embedded in the RAW
  (via exiftool) — camera-accurate colors, very fast, but its quality was
  fixed at shoot time, so `--quality` doesn't apply. If the embedded JPEG is
  missing or small, the file is re-rendered with Apple's RAW engine (`sips`),
  where `--quality` does apply. Pass `--render` to force the re-render path
  for every JPEG and take full control of quality/size (HEIC is always
  rendered, so `--quality` always applies there).
- HEIC (`sips`) is typically smaller than JPEG at similar quality; CR3
  support depends on your macOS version / camera model.
- DNG uses Adobe DNG Converter with lossy compression (`-lossy`). By default
  the converter app is launched once per file. `--batch-size N` converts N
  files per launch instead — but benchmarks on real 82 MB CR3s (DNG
  Converter 16.x, M-series Mac) found batching **slower** than per-file
  (~19 s vs ~25 s per 10 files) with ~50% more CPU: the converter is heavily
  multithreaded per conversion, so launch overhead (~0.2 s) is negligible and
  batch mode schedules work less efficiently. **Recommendation: keep the
  default.** The flag remains for machines where the trade-off differs —
  measure with `--sample` before using it. Batched outputs go through a
  hidden staging folder, so interrupt-safety is unchanged and per-file
  failures within a batch are still detected and logged individually.
- EXIF/GPS/capture-date metadata and file modification times are preserved
  (fully with exiftool installed).

## Development

```sh
python3 -m unittest -v   # no external tools or network needed
```
