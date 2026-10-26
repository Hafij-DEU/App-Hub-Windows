"""winget (Windows Package Manager): list, upgrades, show, and the commands App Hub runs.

winget has no machine-readable output, so its tables are read by the header's column
positions (counted in screen cells, so wide characters line up).
"""

import os
import re
import shutil
import threading
import unicodedata

from . import winsys

COMMON = ["--accept-source-agreements", "--disable-interactivity"]
AGREE = ["--accept-package-agreements", "--accept-source-agreements", "--disable-interactivity"]
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._+-]{0,127}$")


def available():
    return bool(exe())


def exe():
    return shutil.which("winget") or shutil.which("winget.exe") or ""


def _cells(ch):
    return 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1


def _cut(line, start, end):
    """Characters of `line` between screen columns start and end (end None = rest)."""
    out, col = [], 0
    for ch in line:
        w = _cells(ch)
        if col >= start and (end is None or col < end):
            out.append(ch)
        col += w
    return "".join(out).strip()


def _clean_lines(text):
    lines = []
    for raw in text.replace("\r\n", "\n").split("\n"):
        line = raw.rsplit("\r", 1)[-1]               # progress spinners redraw with \r
        line = re.sub(r"[\b]", "", line)
        lines.append(line.rstrip())
    return lines


def parse_tables(text):
    """Every table in winget output as a list of dicts keyed by the header names.
    Rows of a second table (packages that need explicit targeting) get '_explicit': True."""
    lines = _clean_lines(text)
    rows, explicit = [], False
    i = 0
    while i < len(lines):
        line = lines[i]
        if "explicit targeting" in line.lower():
            explicit = True
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if nxt and set(nxt.strip()) == {"-"} and len(nxt.strip()) > 10 and line.strip():
            header = line.lstrip()
            names = re.findall(r"\S+(?: \S+)*", header)
            starts, col = [], 0
            pos = 0
            for name in names:
                idx = header.index(name, pos)
                starts.append(sum(_cells(c) for c in header[:idx]))
                pos = idx + len(name)
            i += 2
            while i < len(lines) and lines[i].strip() and not set(lines[i].strip()) == {"-"}:
                row = lines[i].lstrip()
                if re.match(r"^\d+ (upgrades?|packages?) ", row) or row.startswith("The following"):
                    break
                cells = {}
                for n, name in enumerate(names):
                    end = starts[n + 1] if n + 1 < len(names) else None
                    cells[name] = _cut(row, starts[n], end)
                cells["_explicit"] = explicit
                rows.append(cells)
                i += 1
            continue
        i += 1
    return rows


def _normal(row):
    return {"name": row.get("Name", ""), "id": row.get("Id", ""), "version": row.get("Version", ""),
            "available": row.get("Available", ""), "source": row.get("Source", ""),
            "explicit": row.get("_explicit", False)}


def list_installed(timeout=120):
    """Every installed package winget can see: [{name, id, version, available, source}].
    `id` is a winget id when the app is known to a source, else ARP\\... or MSIX\\..."""
    if not available():
        return []
    r = winsys.run([exe(), "list", *COMMON], timeout=timeout)
    return [_normal(x) for x in parse_tables(r.stdout)]


def list_upgrades(timeout=180):
    if not available():
        return []
    r = winsys.run([exe(), "upgrade", "--include-unknown", *COMMON], timeout=timeout)
    return [_normal(x) for x in parse_tables(r.stdout)]


def show(package_id, source="winget", timeout=60):
    """Details of a package (Version, Publisher, Homepage, ...) or None when not found."""
    if not available() or not ID_RE.match(package_id or ""):
        return None
    cmd = [exe(), "show", "--id", package_id, "--exact", *COMMON]
    if source:
        cmd += ["--source", source]
    r = winsys.run(cmd, timeout=timeout)
    if r.returncode != 0:
        return None
    info = {}
    m = re.search(r"^Found (.+?) \[(.+?)\]", r.stdout, re.MULTILINE)
    if m:
        info["Name"], info["Id"] = m.group(1).strip(), m.group(2).strip()
    for line in _clean_lines(r.stdout):
        key, sep, value = line.partition(":")
        if sep and key and not key.startswith(" ") and value.strip():
            info.setdefault(key.strip(), value.strip())
    return info if info.get("Id") or info.get("Version") else None


def search(query, timeout=60, exact_name=False, source="winget"):
    if not available():
        return []
    cmd = [exe(), "search", "--name", query, "--exact", "--source", source] if exact_name else [exe(), "search", query]
    r = winsys.run([*cmd, *COMMON], timeout=timeout)
    return [_normal(x) for x in parse_tables(r.stdout)]


# --- commands (run by the helper or directly) ------------------------------

def _source_args(source):
    return ["--source", source] if source in ("winget", "msstore") else []


# winget's default mode runs installers unattended with their own progress window;
# --silent (Preferences ▸ Silent installs) hides the window too.
def _mode(quiet):
    return ["--silent"] if quiet else []


def install_cmd(package_id, source="winget", quiet=False):
    return ["winget", "install", "--id", package_id, "--exact", *_mode(quiet), *_source_args(source), *AGREE]


def upgrade_cmd(package_id, source="", quiet=False):
    return ["winget", "upgrade", "--id", package_id, "--exact", *_mode(quiet), "--include-unknown",
            *_source_args(source), *AGREE]


def uninstall_cmd(package_id, source="", quiet=False):
    return ["winget", "uninstall", "--id", package_id, "--exact", *_mode(quiet), *_source_args(source),
            "--accept-source-agreements", "--disable-interactivity"]


def upgrade_all_cmd(quiet=False):
    return ["winget", "upgrade", "--all", *_mode(quiet), *AGREE]


# winget exit codes worth explaining (as unsigned 32-bit values)
MESSAGES = {
    0x8A15002B: "no newer version found",
    0x8A150011: "the installer hash did not match",
    0x8A15010C: "no applicable installer for this system",
    0x8A150014: "no package found with that id",
    0x8A150101: "the app is running; close it and try again",
    0x8A150102: "another installation is in progress",
    0x8A150109: "a restart is needed to finish",
    0x8A150077: "the package is pinned",
}


def explain(rc):
    return MESSAGES.get(rc & 0xFFFFFFFF, "")


# --- installs running now ---------------------------------------------------------

DIAG_DIR = os.path.join(winsys.LOCALAPPDATA, "Packages", "Microsoft.DesktopAppInstaller_8wekyb3d8bbwe",
                        "LocalState", "DiagOutputDir")
# winget creates "<id>.<version>-<yy-mm-dd-hh-mm-ss>.log" for the installer when it starts it.
INSTALL_LOG = re.compile(r"^(?P<id>[A-Za-z0-9][A-Za-z0-9._+-]*?)\.(?P<version>\d+(?:\.\d+)*(?:-[A-Za-z0-9.]+)?)"
                         r"-\d\d-\d\d-\d\d-\d\d-\d\d-\d\d\.log$")


def parse_install_log(name):
    """(package id, version) from the name of winget's installer log, or None."""
    m = INSTALL_LOG.match(name)
    return (m.group("id"), m.group("version")) if m else None


def installs_running():
    """Packages winget is installing right now, whoever started it (another program, or an
    App Hub window that was closed): [(package id, version, started epoch)], newest first."""
    progs = winsys.programs_named("winget.exe")
    if not progs:
        return []
    since = min(t for _pid, t in progs) - 5
    found = {}
    try:
        names = os.listdir(DIAG_DIR)
    except OSError:
        return []
    for name in names:
        got = parse_install_log(name)
        if not got:
            continue
        try:
            created = os.path.getctime(os.path.join(DIAG_DIR, name))
        except OSError:
            continue
        if created >= since and created > found.get(got[0], (None, 0))[1]:
            found[got[0]] = (got[1], created)
    return sorted(((pid, ver, t) for pid, (ver, t) in found.items()), key=lambda x: -x[2])


# --- download progress ---------------------------------------------------------

DOWNLOADING = re.compile(r"^Downloading (https?://\S+)")
# One reading per DO job for the URL ("done total status"), then "-" ends the round.
DO_POLL = """$u = $env:APPHUB_DO_URL
while ($true) {
  Get-DeliveryOptimizationStatus -ErrorAction SilentlyContinue | Where-Object SourceURL -eq $u |
    ForEach-Object { '{0} {1} {2}' -f $_.TotalBytesDownloaded, $_.FileSize, $_.Status }
  '-'
  [Console]::Out.Flush()
  Start-Sleep -Seconds 1
}"""


def do_reading(round_lines, seen_download):
    """(done, total) worth reporting from one round of DO_POLL output, or None.
    Only a job that is downloading now counts, so finished jobs for the same URL from
    earlier runs are ignored; once one was seen, a finished job means 100 %."""
    jobs = []
    for line in round_lines:
        parts = line.split()
        if len(parts) == 3 and parts[0].isdigit() and parts[1].isdigit():
            jobs.append((int(parts[0]), int(parts[1]), parts[2].lower()))
    active = [j for j in jobs if j[2] in ("downloading", "caching", "paused") and j[1] > 0]
    if active:
        done, total, _ = max(active, key=lambda j: j[0])
        return min(done, total), total
    done_jobs = [j for j in jobs if j[2] == "complete" and j[1] > 0]
    if seen_download and done_jobs:
        total = max(j[1] for j in done_jobs)
        return total, total
    return None


class DownloadProgress:
    """winget prints no progress bar when its output is piped, but it downloads through
    Delivery Optimization, which does keep count. Feed it winget's output lines: after
    "Downloading <url>" it polls DO for that URL once a second and calls
    on_bytes(done, total) from a background thread until the download ends or stop()."""

    def __init__(self, on_bytes):
        self.on_bytes = on_bytes
        self.proc = None

    def line(self, text):
        m = DOWNLOADING.match(text.strip())
        if m:
            self.stop()
            self._watch(m.group(1))
        elif self.proc and text.startswith(("Successfully verified", "Installer downloaded",
                                            "Starting package install", "Installer hash does not match")):
            self.stop()

    def _watch(self, url):
        proc = winsys.powershell_stream(DO_POLL, env={**os.environ, "APPHUB_DO_URL": url})
        if not proc:
            return
        self.proc = proc
        threading.Thread(target=self._read, args=(proc,), daemon=True).start()

    def _read(self, proc):
        seen, round_lines = False, []
        for raw in proc.stdout:
            line = raw.strip()
            if line != "-":
                round_lines.append(line)
                continue
            got = do_reading(round_lines, seen)
            round_lines = []
            if got:
                seen = True
                self.on_bytes(*got)
                if got[0] >= got[1]:
                    break

    def stop(self):
        proc, self.proc = self.proc, None
        if proc and proc.poll() is None:
            try:
                proc.kill()
            except OSError:
                pass
