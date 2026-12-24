"""The update check at sign-in: when it speaks, what it says, and that it stays off when told so."""

import os
import sys
import unittest
from types import SimpleNamespace as App
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from app_hub import ai, cli, core, login_check, updates, winsys  # noqa: E402


def app(name, update=False, error="", installed="1"):
    return App(id=name, name=name, update_available=update, error=error, installed=installed,
               release=App(stale=0, version="2"))


class LoginCheck(unittest.TestCase):
    def setUp(self):
        self.apps, self.asked, self.shown, self.waits = [], [], [], []
        self.settings = {}
        self.check = lambda apps: self.asked.append([a.name for a in apps])
        for target, name, new in (
                (core, "load_catalog", lambda: self.apps),
                (core, "refresh_installed", lambda a: None),
                (core, "check_all", lambda a: self.check(a)),
                (updates, "_ignored", lambda: {"hub:Skipped": {"version": "*"}}),
                (ai, "load_settings", lambda: self.settings),
                (login_check, "notify", lambda *a: self.shown.append(a) or True)):
            patch = mock.patch.object(target, name, new)
            patch.start()
            self.addCleanup(patch.stop)

    def run_check(self):
        return login_check.run(self.waits.append)

    def test_tells_about_installed_apps_only(self):
        self.apps = [app("Fetch", True), app("Skipped", True), app("Scan"), app("Player", True, installed="")]
        self.assertEqual(self.run_check(), 0)
        self.assertEqual(self.shown, [("1 app update", "Fetch")])
        self.assertEqual(self.asked, [["Fetch", "Skipped", "Scan"]])

    def test_quiet_without_updates_and_when_switched_off(self):
        self.apps = [app("Scan")]
        self.run_check()
        self.apps, self.settings = [app("Fetch", True)], {login_check.SETTING: False}
        self.run_check()
        self.assertEqual((self.shown, len(self.asked)), ([], 1))

    def test_waits_for_the_network_then_gives_up(self):
        self.apps = [app("Fetch", error="offline")]
        self.assertEqual(self.run_check(), 0)
        self.assertEqual(len(self.asked), login_check.TRIES)
        self.assertEqual(self.waits, [login_check.DELAY] + [login_check.PAUSE] * (login_check.TRIES - 1))
        self.assertEqual(self.shown, [])

    def test_long_lists_are_shortened(self):
        found = [App(label=n) for n in "ABCDEFG"]
        self.assertEqual(login_check.message(found), ("7 app updates", "A, B, C, D, E and 2 more"))

    def test_command_line(self):
        with mock.patch.object(login_check, "run", lambda: 7):
            self.assertEqual(cli.main(["--login-check"]), 7)

    @unittest.skipUnless(sys.platform == "win32", "Windows only")
    def test_windows_takes_the_notification(self):
        r = winsys.powershell(login_check._TOAST_PS, env=dict(
            os.environ, AH_ID=login_check.TOAST_ID, AH_LINK=login_check.LINK,
            AH_TITLE="1 app update", AH_BODY="A & B <test>"))
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
