"""Private session state and process handoff for the macOS app launcher."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request


def state_dir() -> Path:
    return Path(os.environ.get(
        "RAWCONVERT_STATE_DIR",
        str(Path.home() / "Library" / "Application Support" / "RawConvert")))


def remember_url(port: int, url: str) -> None:
    """Atomically store a browser URL; its session token is owner-readable only."""
    directory = state_dir()
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=directory,
                                     delete=False) as session:
        temporary = Path(session.name)
        try:
            json.dump({"url": url}, session)
            session.close()
            temporary.replace(directory / ("session-%d.json" % port))
        finally:
            temporary.unlink(missing_ok=True)


def forget_url(port: int, url: str) -> None:
    session = state_dir() / ("session-%d.json" % port)
    try:
        if json.loads(session.read_text()).get("url") == url:
            session.unlink()
    except (OSError, ValueError, AttributeError):
        pass


def running_url(port: int):
    """Reuse only a loopback URL whose token the running server still accepts."""
    try:
        session = state_dir() / ("session-%d.json" % port)
        url = json.loads(session.read_text())["url"]
        parsed = urllib.parse.urlsplit(url)
        if (parsed.scheme != "http" or parsed.netloc != "127.0.0.1:%d" % port
                or parsed.path != "/" or parsed.fragment):
            return None
        token = dict(urllib.parse.parse_qsl(parsed.query)).get("token")
        if not token:
            return None
        request = urllib.request.Request(
            "http://127.0.0.1:%d/api/job" % port,
            headers={"X-RawConvert-Token": token})
        with urllib.request.urlopen(request, timeout=1) as response:
            if isinstance(json.load(response).get("running"), bool):
                return url
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass
    return None


def start_background(argv: list) -> None:
    """Let the Finder-launched process exit, so opening the app again works.

    The local server has its own process and log, with no Terminal required.
    Closing the browser leaves conversions running; the wizard's Quit stops it.
    """
    directory = state_dir()
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    log_fd = os.open(str(directory / "launch.log"),
                     os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    with os.fdopen(log_fd, "a") as log:
        subprocess.Popen(
            [sys.executable, "--serve", *argv],
            stdin=subprocess.DEVNULL, stdout=log, stderr=log,
            start_new_session=True,
            env=dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1"))


def show_error(message: str) -> None:
    """Surface startup errors even when the app has no Terminal window."""
    print(message, file=sys.stderr)
    if sys.platform == "darwin":
        subprocess.run([
            "/usr/bin/osascript", "-e",
            'on run argv\n display alert "RawConvert" message (item 1 of argv)'
            ' as critical\nend run', message], check=False)
