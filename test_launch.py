"""Launch behavior that can be tested without opening a browser or a port."""
import errno
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest import mock

import rawconvert_gui


class TestAppLaunch(unittest.TestCase):
    def test_frozen_launch_detaches_without_starting_a_second_server(self):
        with mock.patch.object(rawconvert_gui, "FROZEN", True), \
             mock.patch("rawconvert_gui.launch.start_background") as start, \
             mock.patch.object(rawconvert_gui, "create_server") as server:
            self.assertEqual(rawconvert_gui.main(["--port", "8766"]), 0)
        start.assert_called_once_with(["--port", "8766"])
        server.assert_not_called()

    def test_relaunch_opens_existing_session_in_browser(self):
        url = "http://127.0.0.1:8765/?token=existing-session"
        with mock.patch.object(rawconvert_gui, "create_server",
                               side_effect=OSError(errno.EADDRINUSE, "busy")), \
             mock.patch("rawconvert_gui.launch.running_url", return_value=url), \
             mock.patch.object(rawconvert_gui.webbrowser, "open") as browser:
            self.assertEqual(rawconvert_gui.main([]), 0)
        browser.assert_called_once_with(url)

    def test_relaunch_honors_no_browser(self):
        with mock.patch.object(rawconvert_gui, "create_server",
                               side_effect=OSError(errno.EADDRINUSE, "busy")), \
             mock.patch("rawconvert_gui.launch.running_url",
                        return_value="http://127.0.0.1:8765/?token=existing"), \
             mock.patch.object(rawconvert_gui.webbrowser, "open") as browser:
            self.assertEqual(rawconvert_gui.main(["--no-browser"]), 0)
        browser.assert_not_called()

    def test_unrelated_bind_errors_are_not_treated_as_a_running_app(self):
        with mock.patch.object(rawconvert_gui, "create_server",
                               side_effect=PermissionError(errno.EPERM, "blocked")), \
             mock.patch("rawconvert_gui.launch.running_url") as existing:
            with self.assertRaises(PermissionError):
                rawconvert_gui.main([])
        existing.assert_not_called()

    def test_installed_binary_accepts_cli_commands(self):
        with mock.patch.object(rawconvert_gui.rawconvert, "main", return_value=0) as cli:
            self.assertEqual(rawconvert_gui.main(["doctor"]), 0)
        cli.assert_called_once_with(["doctor"])

    def test_frozen_compare_reinvokes_bundled_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            photo = Path(tmp) / "test.CR3"
            photo.write_bytes(b"raw")
            result = subprocess.CompletedProcess([], 0, '{"format":"jpeg"}\n')
            with mock.patch.object(rawconvert_gui, "FROZEN", True), \
                 mock.patch.object(rawconvert_gui.subprocess, "run", return_value=result) as run:
                report = rawconvert_gui.run_compare(Path(tmp))
            self.assertEqual(report["events"], [{"format": "jpeg"}])
            self.assertEqual(run.call_args.args[0],
                             [sys.executable, "compare", str(photo), "--progress-json"])
            self.assertEqual(run.call_args.kwargs["env"]["RAWCONVERT_RUN_CLI"], "1")


class TestLaunchState(unittest.TestCase):
    def setUp(self):
        # Imported here so existing tests above also run before this module exists.
        import rawconvert_launch
        self.launch = rawconvert_launch
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.env = mock.patch.dict(os.environ, {"RAWCONVERT_STATE_DIR": self.tmp.name})
        self.env.start()
        self.addCleanup(self.env.stop)

    def test_session_token_is_private_and_old_exit_cannot_remove_new_session(self):
        url = "http://127.0.0.1:8765/?token=secret"
        self.launch.remember_url(8765, url)
        session = Path(self.tmp.name) / "session-8765.json"
        self.assertEqual(stat.S_IMODE(session.stat().st_mode), 0o600)
        self.launch.forget_url(8765, "http://127.0.0.1:8765/?token=old")
        self.assertTrue(session.exists())
        self.launch.forget_url(8765, url)
        self.assertFalse(session.exists())

    def test_existing_session_is_authenticated_before_reuse(self):
        url = "http://127.0.0.1:8765/?token=secret"
        self.launch.remember_url(8765, url)
        with mock.patch("urllib.request.urlopen",
                        return_value=io.BytesIO(b'{"running":false}')) as request:
            self.assertEqual(self.launch.running_url(8765), url)
        req = request.call_args.args[0]
        self.assertEqual(req.full_url, "http://127.0.0.1:8765/api/job")
        self.assertEqual(req.get_header("X-rawconvert-token"), "secret")

    def test_external_or_wrong_port_session_is_never_opened(self):
        for url in ("https://example.com/?token=secret",
                    "http://127.0.0.1:9999/?token=secret",
                    "http://user@127.0.0.1:8765/?token=secret",
                    "http://127.0.0.1:8765/"):
            with self.subTest(url=url):
                self.launch.remember_url(8765, url)
                with mock.patch("urllib.request.urlopen") as request:
                    self.assertIsNone(self.launch.running_url(8765))
                request.assert_not_called()

    def test_stale_session_is_ignored(self):
        self.launch.remember_url(8765, "http://127.0.0.1:8765/?token=stale")
        with mock.patch("urllib.request.urlopen", side_effect=OSError("offline")):
            self.assertIsNone(self.launch.running_url(8765))

    def test_background_app_uses_a_detached_process_and_private_log(self):
        with mock.patch.object(self.launch.subprocess, "Popen") as popen:
            self.launch.start_background(["--port", "8766"])
        args, kwargs = popen.call_args
        self.assertEqual(args[0], [sys.executable, "--serve", "--port", "8766"])
        self.assertTrue(kwargs["start_new_session"])
        self.assertEqual(kwargs["env"]["PYINSTALLER_RESET_ENVIRONMENT"], "1")
        self.assertEqual(stat.S_IMODE((Path(self.tmp.name) / "launch.log").stat().st_mode),
                         0o600)


class TestAppQuit(unittest.TestCase):
    def test_quit_stops_active_conversion_before_server_exits(self):
        manager = rawconvert_gui.JobManager()
        proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        def stop_process():
            if proc.poll() is None:
                proc.kill()
            proc.wait(timeout=2)
        self.addCleanup(stop_process)
        manager.proc = proc
        manager.state = {"running": True}
        handler = object.__new__(rawconvert_gui.Handler)
        handler.path = "/api/quit"
        handler.headers = {"X-RawConvert-Token": rawconvert_gui.TOKEN}
        handler._json = mock.Mock()
        stopped = threading.Event()
        handler.server = SimpleNamespace(shutdown=stopped.set)
        with mock.patch.object(rawconvert_gui, "JOBS", manager):
            handler.do_POST()
        self.assertTrue(stopped.wait(timeout=2))
        self.assertLess(proc.wait(timeout=2), 0)
        self.assertTrue(manager.state["cancelled"])


if __name__ == "__main__":
    unittest.main()
