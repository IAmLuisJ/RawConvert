#!/bin/zsh
# Source / legacy launcher. The app release is easier: drag RawConvert.app
# to Applications and open it from Spotlight. See LAUNCH.md.
cd "$(dirname "$0")" || exit 1

# Prefer an existing Python instead of installing Apple's developer tools
# unnecessarily. Don't probe Apple's stub until the tools are installed.
for CANDIDATE in /opt/homebrew/bin/python3 /usr/local/bin/python3 \
                 "$(command -v python3)" /usr/bin/python3; do
  [[ -x "$CANDIDATE" ]] || continue
  if [[ "$CANDIDATE" == /usr/bin/python3 ]] && ! xcode-select -p >/dev/null 2>&1; then
    continue
  fi
  if "$CANDIDATE" -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>/dev/null; then
    exec "$CANDIDATE" rawconvert_gui.py "$@"
  fi
done

# One-time setup on a brand-new Mac: python3 needs Apple's free
# Command Line Tools. Explain before macOS shows its installer.
osascript -e 'display dialog "This source download needs Python 3.9 or later.\n\nThe RawConvert.app download includes Python and is easier to install (see LAUNCH.md).\n\nTo use this command file instead, install Apple’s free Command Line Tools, wait for installation to finish, then open RawConvert.command again. This can be a large download." buttons {"Cancel", "Install Apple Tools"} default button 2 with title "RawConvert — Python needed"' >/dev/null || exit 0
xcode-select --install
