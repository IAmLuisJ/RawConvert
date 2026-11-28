# Changelog

## 1.1.0 — 2026-11-28

- A self-contained Mac app for Apple Silicon and Intel: drag it into
  Applications and launch it from Spotlight. Python is included, with no
  Terminal window or Command Line Tools required for end users.
- A Homebrew cask installs the app, the `rawconvert` command, and exiftool.
  Release packaging pins the cask to the exact app archive's SHA-256.
- Reopening the app returns to the existing browser session; closing the
  tab leaves conversions running. Startup errors appear in a Mac dialog.
- Fixed the compare step in packaged apps and exiftool detection when
  launching from Finder instead of a shell.
- Added an install and launch guide to the README and GitHub Pages site,
  including current macOS first-launch approval and older command downloads.

## 1.0.2 — 2026-07-08

- Fixed a crash when setting aside originals from folders whose names
  contain a Finder-typed "/" (stored as ":" on disk) on FAT/exFAT drives:
  cleanup now stages those files under an adjusted folder name
  (":" becomes "_") and records where they went.
- One blocked file (locked, illegal name, permissions) no longer aborts
  cleanup — it's logged with a fix suggestion and the batch continues;
  re-running retries it.
- New RC07 ILLEGAL_NAME error classification; RC06 now suggests checking
  Finder's "Locked" flag.
- Convert is equally resilient when a destination folder can't be created
  (e.g. mirroring awkward names onto another drive with --output).

## 1.0.1 — 2026-07-07

- Live progress during the verify and set-aside (cleanup) steps: the
  progress bar now resets and fills for each phase, with counts, the
  current file, and a time estimate — no more silent "Double-checking…"
  on big folders.
- Terminal `verify` prints a heartbeat with ETA every 200 files.
- Verification failures appear in the wizard as they're found, with the
  reassurance that the original was kept.

## 1.0.0 — 2026-07-07

First public release.

- Convert Canon CR2/CR3 to lossy DNG (default), HEIC, or JPEG.
- Safety-first pipeline: convert → verify → stage originals for *manual*
  deletion; nothing is ever deleted automatically.
- `process` one-shot command; idempotent, resumable conversions.
- `compare` command: one photo in every format (both JPEG engines),
  opened side by side in Preview.
- Classified error log with plain-English debug steps.
- Convert to another drive with `--output`; `--sample`, `--quality`,
  `--render`, `--no-recurse`, `--batch-size`, `--quiet` options.
- Browser-based wizard for non-technical users (`RawConvert.command`).
