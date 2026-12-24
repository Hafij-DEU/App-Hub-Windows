"""The update check at sign-in: one Windows notification when installed apps have updates.

The installer registers `AppHub.exe --login-check` to run at sign-in. It never opens a window,
installs nothing and ends after the check, so nothing stays in memory. A click on the
notification opens the Updates page through the reefora-hub: link the installer registers.
"""

import os
import time

from . import ai, core, updates, winsys

SETTING = "check_at_login"
TOAST_ID = "Reefora.Hub"      # HKLM\\Software\\Classes\\AppUserModelId (see installer.iss)
LINK = "reefora-hub:updates"
DELAY = 45         # seconds after sign-in, so Windows can finish starting
TRIES = 4          # the network may come up late
PAUSE = 45         # seconds between tries
SHOWN = 5          # names in the notification

# The texts come through the environment and are escaped as XML, never run as code.
_TOAST_PS = r"""
$ErrorActionPreference = 'Stop'
[void][Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime]
[void][Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime]
$e = { param($t) [Security.SecurityElement]::Escape($t) }
$x = New-Object Windows.Data.Xml.Dom.XmlDocument
$x.LoadXml('<toast activationType="protocol" launch="' + (& $e $env:AH_LINK) + '"><visual><binding template="ToastGeneric"><text>' +
  (& $e $env:AH_TITLE) + '</text><text>' + (& $e $env:AH_BODY) + '</text></binding></visual></toast>')
$t = New-Object Windows.UI.Notifications.ToastNotification $x
$t.Tag = 'updates'
[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($env:AH_ID).Show($t)
"""


def enabled():
    return ai.load_settings().get(SETTING, True) is not False


def unanswered(apps):
    """Whether GitHub could not be asked about any app (no network yet)."""
    return bool(apps) and all(a.error or (a.release and a.release.stale) for a in apps)


def pending(sleep=time.sleep):
    """Updates of the installed apps from My Apps and the Library, without the ignored ones."""
    apps = core.load_catalog()
    core.refresh_installed(apps)
    apps = [a for a in apps if a.installed]   # only these cost a GitHub request
    for left in reversed(range(TRIES)):
        core.check_all(apps)
        if not unanswered(apps) or not left:
            break
        sleep(PAUSE)
    return updates.collect(apps, [])


def message(found):
    names = list(dict.fromkeys(p.label for p in found))
    title = "1 app update" if len(names) == 1 else f"{len(names)} app updates"
    more = len(names) - SHOWN
    return title, ", ".join(names[:SHOWN]) + (f" and {more} more" if more > 0 else "")


def notify(title, body):
    r = winsys.powershell(_TOAST_PS, timeout=60, env=dict(
        os.environ, AH_ID=TOAST_ID, AH_LINK=LINK, AH_TITLE=title, AH_BODY=body))
    return r.returncode == 0


def run(sleep=time.sleep):
    if not enabled():
        return 0
    sleep(DELAY)
    found = pending(sleep)
    return 0 if not found or notify(*message(found)) else 1
