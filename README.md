<div align="center">

<img src="src/icons/app-hub.png" width="112" alt="Reefora Hub icon">

# Reefora Hub for Windows

*Formerly App Hub.*

**One window to install, update and remove every app on Windows 11:** GitHub releases, winget
and the Microsoft Store, with an IObit-style uninstaller and a single administrator prompt for everything.

![Windows 11](https://img.shields.io/badge/Windows_11-0078D4?logo=windows11&logoColor=white)
![Version 1.0.9](https://img.shields.io/badge/version-1.0.9-3584e4)
![GTK 4 + libadwaita](https://img.shields.io/badge/GTK_4-libadwaita-4a86cf?logo=gnome&logoColor=white)
![Python 3.12+](https://img.shields.io/badge/Python-3.12+-3776ab?logo=python&logoColor=white)

[![Download AppHubSetup-1.0.9.exe](https://img.shields.io/badge/Download-AppHubSetup--1.0.9.exe-0078D4?style=for-the-badge&logo=windows11&logoColor=white)](https://github.com/Hafij-DEU/App-Hub-Windows/releases/download/v1.0.9/AppHubSetup-1.0.9.exe)

[Release notes](https://github.com/Hafij-DEU/App-Hub-Windows/releases/latest) ·
[Features](#features) · [Install](#install) · [Command line](#command-line) · [How it works](#how-it-works)

<img src="docs/screenshots/my-apps.png" width="820" alt="Reefora Hub showing My Apps">

<sub>The pictures show the same window on Ubuntu.</sub>

</div>

The Windows version of [Reefora Hub for Ubuntu](https://github.com/Hafij-DEU/Application-hub): the
same window, tabs and cards, built on Windows' own ways of installing software.

## Features

| | |
|---|---|
| **My Apps** | App cards with icon, status and one button: installs and updates apps straight from their latest GitHub release (Reefora Fetch, Extendo, Reefora Drop, ShiftFix). Only apps with a Windows build are shown. |
| **Updates** | Checks GitHub and winget, and lists every pending update with old → new version and release notes. Update one app, or everything at once, with a live download bar for winget updates too. Also shows whether Windows Update has updates waiting. While anything installs, a bar under the header names the app and step, with **Stop** and **Show Installer**; it also picks up an install that a closed Reefora Hub window or winget outside Reefora Hub started. Installers show their own progress window unless **Preferences ▸ Silent installs** is on. The list re-checks GitHub every 15 minutes while Reefora Hub stays open. If an update installs without an error but the app still reports its old version (a fault in the package: its installer, or winget's entry for it), Reefora Hub hides that update under **Ignored Updates** with a note, instead of offering it again and again. |
| **Library** | Any GitHub project with Windows releases (`.exe`, `.msi` or a portable `.zip`), as cards grouped by owner. Starts with 13 creative apps from [storytold](https://github.com/storytold). Add more by link, by account, or by name with AI. |
| **All Apps** | Every installed app, as Settings ▸ Apps lists them, plus Microsoft Store apps and portable apps, with their real icons. Update, open, open the install folder, star or uninstall each one. **Recently Uninstalled** brings back anything removed in the last 60 days, by any tool. |
| **Uninstaller** | Thorough removal like IObit Uninstaller: optional restore point, the app's own uninstaller (silently when it can), then a **Powerful Scan** for leftovers: folders, registry keys, shortcuts, services and scheduled tasks. **Force Removal** when an uninstaller is missing or fails. Select several apps in All Apps to remove them in one go. Registry keys are saved to a `.reg` backup first; folders go to the Recycle Bin. |
| **AI Install** | Ask Gemini how to install an app. Every answer is checked locally (winget, Microsoft Store, GitHub, the download link) before you confirm. Commands written by the AI are never run. |
| **Cleaner** | Finds folders removed apps left in AppData, ProgramData and Program Files, broken shortcuts, temporary files, crash dumps, Windows temporary files, Windows Update downloads and the Recycle Bin. Folders go to the Recycle Bin, not deleted. |

And more:

- 🔐 **One prompt for everything.** All work that needs administrator rights goes into one plan,
  so Update Everything asks once. Apps installed only for you update without any prompt. One
  failing app does not stop the others.
- 💽 **Free space at a glance.** The bottom bar shows free space on the Windows drive, with
  **Free Up Space** to open the Cleaner.
- 📦 **Install any program file.** Open an `.exe`, `.msi`, `.msix` or portable `.zip`: Reefora Hub shows
  what kind of installer it is, its version and who signed it, then installs it silently when it can.
- 🗂️ **Portable apps become real apps.** A `.zip` or single `.exe` release is unpacked to
  `%LOCALAPPDATA%\Programs\App Hub Apps`, with a Start menu shortcut and an entry in Settings ▸ Apps.
- ⭐ **Favorites.** Star apps, then install them all on a new PC with one click.
- 🎨 **Native look.** GTK 4 and libadwaita, following the Windows light/dark setting and accent colour.

<p align="center"><img src="docs/screenshots/updates.png" width="700" alt="Updates page"><br>
<b>Updates</b>: every pending update, one by one or all at once</p>

## Install

Download `AppHubSetup-<version>.exe` from the
[latest release](https://github.com/Hafij-DEU/App-Hub-Windows/releases/latest) and run it.
SmartScreen may warn because the app isn't code-signed: **More info → Run anyway**.
The installer asks for administrator permission once and installs Reefora Hub for all users. From then
on, a pop-up tells you when a new version is out, and Reefora Hub updates itself when you press **Update**
(also on its own card at the top of My Apps). **Preferences ▸ Updates** turns the pop-up off.

Requires Windows 10 1809 or newer (made for Windows 11), x64 or ARM64 (x64 build).
**winget** ("App Installer", included in Windows 11) adds updates for all your other apps.

## Setup tips

**GitHub sign-in (optional).** Update checks for My Apps and the Library go through the developer's
server, which keeps GitHub's answers for ten minutes and stores nothing about you; the files come from
GitHub itself. Other GitHub apps that you add are checked at GitHub directly, which allows 60 checks per
hour per network. Your GitHub CLI login (`gh auth login`) or a token saved in **Menu ▸ Preferences** (it
needs no permissions) raises that to 5000, and then every check goes to GitHub directly. When neither can
be reached, Reefora Hub shows its last answer and says so.

**AI Install.** Add a free Gemini API key in **Menu ▸ Preferences**
([get one here](https://aistudio.google.com/apikey)), or set `GEMINI_API_KEY`.

**Update check at sign-in.** After you sign in to Windows, Hub looks for updates of your installed apps
once and shows a notification if there are any. Turn it off in **Menu ▸ Preferences ▸ Updates**.

**Open a page directly.** `AppHub.exe --page updates` opens the Updates page, or switches the open
window to it. The Start menu has an **Reefora Hub Updates** shortcut that does this.

## Command line

`app-hub.exe` (next to `AppHub.exe`) does everything from a terminal:

| Command | What it does |
|---|---|
| `app-hub list [--json]` | My Apps and Library: installed vs latest |
| `app-hub install draco` · `update [APP…]` | Install or update GitHub apps |
| `app-hub update-all [-y] [--dry-run] [--json]` | Every app update plus winget, one administrator prompt |
| `app-hub apps [--json] [--updates]` | Every installed app with its updates |
| `app-hub recent` | Recently uninstalled apps |
| `app-hub add owner/repo` | Add a GitHub project to the Library |
| `app-hub ai "pdf editor"` | Ask Gemini; every suggestion is verified |
| `app-hub favorites` | List favorite apps |

## How it works

**Administrator rights.** Everything that needs them goes through Reefora Hub itself, started once
with UAC as `AppHub.exe --helper PLAN`. The plan is a JSON list of steps (`install`, `uninstall`,
`winget`, `clean`, `recycle`, …). The helper checks every step: installers must come from Reefora Hub's
own download folder, uninstall commands are read from the registry by the helper itself, winget ids
must match a strict pattern, and the Cleaner may only recycle folders under AppData, ProgramData or
Program Files that are not part of Windows.

**GitHub releases.** Reefora Hub picks the Windows file that fits this PC: an installer before a
portable `.zip`, this machine's architecture before another one (x64 builds run on ARM64). It
verifies the SHA-256 against GitHub's digest or a `SHA256SUMS` file. If the newest release has no
Windows build, it offers the newest one that does. Answers are cached with ETags, so unchanged
checks don't count against the rate limit.

**Installers.** Reefora Hub recognises Inno Setup, NSIS, WiX, Squirrel and Windows Installer (`.msi`)
files and runs them silently. Apps installed only for you are updated without a prompt; apps
installed for all users go into the elevated plan. Installers it does not recognise open their own
window.

**Installed apps.** All Apps reads the Uninstall registry keys (what Settings ▸ Apps shows), the
Start menu and the Microsoft Store packages. `winget list` adds package ids and available updates.
Windows keeps no log of removed programs, so Reefora Hub remembers what was installed and notices
what disappeared since, whatever removed it.

**Your files.**

| Path | Contents |
|---|---|
| `%APPDATA%\App Hub\settings.json` | Gemini key and model, GitHub token, theme |
| `%APPDATA%\App Hub\whats-new.json` | The version whose What's New was shown last |
| `%APPDATA%\App Hub\update-offer.json` | When the update pop-up was shown last, and a version you skipped |
| `%APPDATA%\App Hub\library.json` | Apps you added, and default Library apps you removed |
| `%LOCALAPPDATA%\App Hub\` | Favorites, uninstall history, icon cache |
| `%LOCALAPPDATA%\App Hub\cache\` | GitHub answers and downloaded installers |
| `%LOCALAPPDATA%\App Hub\registry-backups\` | `.reg` copies of registry keys the uninstaller deleted (double-click to restore) |
| `%LOCALAPPDATA%\Programs\App Hub Apps\` | Portable apps Reefora Hub unpacked |

## Build from source

Needs [MSYS2](https://www.msys2.org) and [Inno Setup 6](https://jrsoftware.org)
(`winget install MSYS2.MSYS2 JRSoftware.InnoSetup`). Then, in PowerShell:

```powershell
git clone https://github.com/Hafij-DEU/App-Hub-Windows.git
cd App-Hub-Windows
powershell -ExecutionPolicy Bypass -File packaging\windows\build.ps1   # dist\AppHubSetup-<version>.exe
```

Releases are tagged `v<version>` and carry `AppHubSetup-<version>.exe`; Reefora Hub finds its own updates by that file name.

To run it from source: `C:\msys64\ucrt64\bin\pythonw.exe bin\app-hub.pyw` (with `C:\msys64\ucrt64\bin`
on `PATH`). The app is plain Python in `src/app_hub/`: `gui.py` is the window, `cli.py` the terminal
front end, `core.py` the GitHub logic, `inventory.py` lists installed apps, `installer.py` runs
installers, `helper.py` the elevated plan runner and `winsys.py` the Windows calls. `src/catalog.json`
lists the My Apps apps and `src/library-default.json` the default Library.

`APP_HUB_SNAPSHOT=folder` saves every tab as a PNG and quits (for screenshots).

## Credits

The Library's default app icons come from the [storytold](https://github.com/storytold)
repositories and are used under the Apache License 2.0.

## Privacy

Once a day the app tells the developer that one more device uses it: the app's version, the system and a
code that changes every month. No name, file or address is stored, and nothing is sent on the first day.
**Preferences › Privacy › Count this device** turns it off.

## License

Reefora Hub for Windows is free software under the GNU General Public License v3.0 (see [LICENSE](LICENSE)).
Copyright © 2026 Md. Hafijur Rahman. The installer bundles Python (PSF License), PyGObject, GTK 4,
libadwaita and the MSYS2 UCRT64 runtime libraries (LGPL-2.1+), frozen with PyInstaller.

This app was generated with AI. Developer support may not be available.
