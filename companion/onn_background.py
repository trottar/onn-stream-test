"""B246: the onn's background load -- measured (PRIVYHUB_ONN_SAMPLER=1) and, on the user's word, stopped
(PRIVYHUB_ONN_QUIET=1). Both absent = today: this module is not imported (companion/plugins/games.py).

The sampler. While a session from the onn is live (a heartbeat from device class "tv" in the last 20 s), every 15 s
one `adb shell` call (timeout 8 s, on its own daemon thread, never on the stream's) reads:
  - every process's cumulative CPU time and resident memory (`ps -A -o PID,UID,TIME+,RSS,NAME`), so the CPU each
    used over the 15 s is the difference between two reads (the PrivyHub app apart from everything else);
  - memory available (`/proc/meminfo` MemAvailable);
  - low-memory kills: lmkd's `killinfo` and the activity manager's `am_kill` lines in the events log (the count's rise);
  - network: bytes by app where the kernel gives them (`/proc/net/xt_qtaguid/stats`; absent on newer Android: then
    None, not guessed) and the device's total (`/proc/net/dev`, every interface but lo);
  - the thermal status (`dumpsys thermalservice`);
  - the app's own UDP sockets (`/proc/net/udp`, `/proc/net/udp6`, by the app's uid): the kernel's count of packets
    it dropped because the app's socket was full, and the largest receive queue -- so a loss the app caused (it did
    not read in time) is told from a loss on the air (B248).
One row a sample to logs/games/onn_samples.jsonl (the keeper copies it; the raw copy takes it). Other apps are named
there (a git-ignored log) and in the table only by kind. An adb failure or timeout costs that row (an `error` row),
never the session; nothing here is called on the stream's path.

The quiet stop. At a session's start (native-stream-start), with PRIVYHUB_ONN_QUIET=1 and a non-empty list in the
git-ignored data/onn_quiet_packages.txt (one package a line, # comments), each listed package is force-stopped on the
onn (`am force-stop`) unless the never-touch rule says no; one row to logs/games/onn_quiet.jsonl says what was stopped
and what was refused and why. Nothing is uninstalled or disabled: a stopped app starts again when next opened or when
the onn restarts. An empty or missing list does nothing.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

APP = "com.safeiot.privyhub"
INTERVAL_S = 15.0
LIVE_S = 20.0
ADB_TIMEOUT_S = 8.0
SAMPLE_SCRIPT = (
    "echo @@PS; ps -A -o PID,UID,TIME+,RSS,NAME 2>/dev/null; "
    "echo @@MEM; cat /proc/meminfo 2>/dev/null; "
    "echo @@KILL; logcat -b events -d -s killinfo am_kill 2>/dev/null | grep -c -E 'killinfo|am_kill'; "
    "echo @@THERM; dumpsys thermalservice 2>/dev/null | grep -m1 'Thermal Status'; "
    "echo @@NET; cat /proc/net/xt_qtaguid/stats 2>/dev/null; "
    "echo @@DEV; cat /proc/net/dev 2>/dev/null; "
    "echo @@UDP; cat /proc/net/udp /proc/net/udp6 2>/dev/null; "
    "echo @@END"
)
PKG_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z0-9_]+)+$")


def utc(t: float | None = None) -> str:
    return datetime.fromtimestamp(t if t is not None else time.time(), timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def run_adb(args: list[str], timeout: float = ADB_TIMEOUT_S) -> tuple[int, str]:
    """The hub's adb link (the one device it already uses). A failure is (rc, "") -- never raised."""
    try:
        p = subprocess.run(["adb", *args], capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout
    except (OSError, subprocess.TimeoutExpired):
        return -1, ""


# ------------------------------------------------------------------------------------------------- kinds and rules
KINDS = (
    ("the PrivyHub app", re.compile(r"^com\.safeiot\.privyhub")),
    ("the launcher", re.compile(r"launcher|tvlauncher|launcherx|\.home\b", re.I)),
    ("an app store", re.compile(r"vending|appstore|\.store\b|market", re.I)),
    ("Google services", re.compile(r"^com\.google\.android\.(gms|gsf)|^com\.google\.process", re.I)),
    ("the system", re.compile(r"^(android|system|system_server|surfaceflinger|zygote|init|kworker|logd|lmkd|vold|"
                              r"servicemanager|hwservicemanager|audioserver|cameraserver|mediaserver|media\.|vendor\.|"
                              r"com\.android\.|android\.)", re.I)),
    ("a media app", re.compile(r"youtube|netflix|prime|disney|hulu|plex|spotify|music|\.video|media|player|tubi|"
                               r"peacock|paramount|hbo|max\b|twitch|kodi|pluto|roku", re.I)),
)


def kind_of(name: str) -> str:
    """A process or package by kind only ("the launcher", "an app store", "a media app", ...): what a record may say."""
    for k, rx in KINDS:
        if rx.search(name or ""):
            return k
    return "another app"


# Never stopped, whatever the list says (B246's rule): the PrivyHub app; the system; the launcher's own process;
# Bluetooth and input; Wi-Fi and networking; the remote's services; anything holding the foreground.
NEVER = (
    ("the PrivyHub app", re.compile(r"^com\.safeiot\.privyhub")),
    ("the system", re.compile(r"^(android|system|com\.android\.(systemui|phone|settings|tv\.settings|shell|se|server\..*|"
                              r"providers\..*|permissioncontroller|externalstorage|packageinstaller|keychain|"
                              r"location\..*|ext\.services|devicediagnostics)|com\.google\.android\.(gms|gsf|ext\..*|"
                              r"packageinstaller|permissioncontroller|tv\.frameworkpackagestubs))($|[.:])", re.I)),
    ("the launcher", re.compile(r"launcher", re.I)),
    ("Bluetooth and input", re.compile(r"bluetooth|input|keyboard|\bime\b|\.ime\.|leanbackime|gamepad|hid", re.I)),
    ("Wi-Fi and networking", re.compile(r"wifi|network|connectivity|tethering|dhcp|netd|captiveportal|dns|vpn", re.I)),
    ("the remote's services", re.compile(r"remote|\.tv\.remote|voice|assistant|katniss|cec", re.I)),
)


def never_touch(pkg: str, foreground: str | None = None, launcher: str | None = None) -> str | None:
    """Why this package may not be stopped, or None. Anything not a plain package name is refused too."""
    for why, rx in NEVER:                       # the fixed rule first: its reason is the most specific
        if rx.search(pkg or ""):
            return why
    if not PKG_RE.match(pkg or ""):
        return "not a package name"
    if foreground and pkg == foreground:
        return "holding the foreground"
    if launcher and pkg == launcher:
        return "the launcher"
    return None


def read_list(path: Path) -> list[str]:
    try:
        lines = Path(path).read_text().splitlines()
    except OSError:
        return []
    out = []
    for line in lines:
        s = line.split("#", 1)[0].strip()
        if s and s not in out:
            out.append(s)
    return out


# ---------------------------------------------------------------------------------------------------------- parsing
def sections(text: str) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    cur = None
    for line in text.splitlines():
        if line.startswith("@@"):
            cur = line[2:].strip()
            out[cur] = []
        elif cur:
            out[cur].append(line)
    return out


def cpu_seconds(s: str) -> float | None:
    """toybox TIME+: [[h:]m:]s.hh"""
    try:
        parts = [float(p) for p in s.split(":")]
    except ValueError:
        return None
    t = 0.0
    for p in parts:
        t = t * 60 + p
    return t


def parse_ps(lines: list[str]) -> dict[int, dict[str, Any]]:
    out = {}
    for line in lines:
        f = line.split(None, 4)
        if len(f) < 5 or not f[0].isdigit():
            continue
        t = cpu_seconds(f[2])
        if t is None:
            continue
        try:
            rss = int(f[3])
        except ValueError:
            rss = None
        out[int(f[0])] = {"uid": f[1], "cpu_s": t, "rss_kb": rss, "name": f[4].strip()}
    return out


def parse_meminfo(lines: list[str]) -> int | None:
    for line in lines:
        if line.startswith("MemAvailable:"):
            try:
                return int(line.split()[1])
            except (IndexError, ValueError):
                return None
    return None


def parse_int(lines: list[str]) -> int | None:
    for line in lines:
        if line.strip().isdigit():
            return int(line.strip())
    return None


def parse_thermal(lines: list[str]) -> int | None:
    for line in lines:
        m = re.search(r"Thermal Status:\s*(\d+)", line)
        if m:
            return int(m.group(1))
    return None


def parse_qtaguid(lines: list[str]) -> dict[str, int] | None:
    """Bytes (rx + tx) by uid from xt_qtaguid's stats; None when the file is absent (newer Android)."""
    if not lines or not lines[0].startswith("idx"):
        return None
    out: dict[str, int] = {}
    for line in lines[1:]:
        f = line.split()
        if len(f) < 8 or f[1] == "lo":
            continue
        try:
            out[f[3]] = out.get(f[3], 0) + int(f[5]) + int(f[7])
        except ValueError:
            continue
    return out


def parse_udp(lines: list[str], uid: str | None) -> tuple[int, int] | None:
    """(drops, the largest rx queue in bytes) over the UDP sockets of this numeric uid; None when unreadable."""
    if uid is None:
        return None
    drops, rxq, seen = 0, 0, False
    for line in lines:
        f = line.split()
        if len(f) < 13 or not f[0].rstrip(":").isdigit() or f[7] != uid:
            continue
        seen = True
        try:
            rxq = max(rxq, int(f[4].split(":")[1], 16))
            drops += int(f[-1])
        except (IndexError, ValueError):
            continue
    return (drops, rxq) if seen else None


def numeric_uid(name: str | None) -> str | None:
    """ps prints an app's uid as u0_aNN (= 10000 + NN); /proc/net/udp holds the number."""
    if not name:
        return None
    m = re.match(r"^u(\d+)_a(\d+)$", name)
    if m:
        return str(int(m.group(1)) * 100000 + 10000 + int(m.group(2)))
    return name if name.isdigit() else None


def parse_netdev(lines: list[str]) -> int | None:
    total = None
    for line in lines[2:]:
        if ":" not in line:
            continue
        iface, rest = line.split(":", 1)
        if iface.strip() == "lo":
            continue
        f = rest.split()
        try:
            total = (total or 0) + int(f[0]) + int(f[8])
        except (IndexError, ValueError):
            continue
    return total


# ---------------------------------------------------------------------------------------------------------- sampler
class Sampler:
    def __init__(self, log_path: Path, adb: Callable[[list[str]], tuple[int, str]] = run_adb,
                 clock: Callable[[], float] = time.time, interval_s: float = INTERVAL_S) -> None:
        self.log_path = Path(log_path)
        self.adb = adb
        self.clock = clock
        self.interval_s = interval_s
        self._lock = threading.Lock()
        self._last_hb = 0.0
        self._last_class: str | None = None
        self._prev: dict[str, Any] | None = None
        self._thread: threading.Thread | None = None
        self.rows = 0
        self.errors = 0

    def note_heartbeat(self, values: dict[str, Any]) -> None:
        """From the heartbeat route: cheap (two assignments), never blocks; starts the thread once."""
        with self._lock:
            self._last_hb = self.clock()
            self._last_class = values.get("device_class")
            if self._thread is None:
                self._thread = threading.Thread(target=self._run, name="PrivyHub-Onn-Sampler", daemon=True)
                self._thread.start()

    def live(self) -> bool:
        with self._lock:
            return self._last_class == "tv" and self.clock() - self._last_hb < LIVE_S

    def _run(self) -> None:
        while True:
            try:
                if self.live():
                    self.sample()
                else:
                    self._prev = None          # a new session starts its differences afresh
            except Exception:                   # never let the thread die; the next tick tries again
                self.errors += 1
            time.sleep(self.interval_s)

    def sample(self) -> dict[str, Any]:
        t = self.clock()
        rc, out = self.adb(["shell", SAMPLE_SCRIPT])
        sec = sections(out) if rc == 0 else {}
        if rc != 0 or "END" not in sec:
            row = {"schema": "privyhub_onn_sample_v1", "at_utc": utc(t), "error": "adb rc %s" % rc}
            self._prev = None
            self.errors += 1
            return self._write(row)
        ps = parse_ps(sec.get("PS", []))
        app_uid = numeric_uid(next((p["uid"] for p in ps.values() if p["name"] == APP), None))
        cur = {"t": t, "ps": ps, "kills": parse_int(sec.get("KILL", [])), "uid_bytes": parse_qtaguid(sec.get("NET", [])),
               "dev_bytes": parse_netdev(sec.get("DEV", [])), "udp": parse_udp(sec.get("UDP", []), app_uid)}
        row: dict[str, Any] = {"schema": "privyhub_onn_sample_v1", "at_utc": utc(t),
                               "mem_available_kb": parse_meminfo(sec.get("MEM", [])),
                               "thermal_status": parse_thermal(sec.get("THERM", [])), "processes": len(ps)}
        prev = self._prev
        if prev is not None and t > prev["t"]:
            dt = t - prev["t"]
            app_cpu, by_name = 0.0, {}
            for pid, p in ps.items():
                q = prev["ps"].get(pid)
                if q is None or q["name"] != p["name"] or p["cpu_s"] < q["cpu_s"]:
                    continue
                pct = 100.0 * (p["cpu_s"] - q["cpu_s"]) / dt          # % of one core
                if p["name"].startswith(APP):
                    app_cpu += pct
                elif pct > 0:
                    by_name[p["name"]] = by_name.get(p["name"], 0.0) + pct
            row["interval_s"] = round(dt, 2)
            row["app_cpu_pct"] = round(app_cpu, 1)
            row["other_cpu_pct"] = round(sum(by_name.values()), 1)
            row["other_top"] = [{"name": n, "kind": kind_of(n), "cpu_pct": round(v, 1)}
                                for n, v in sorted(by_name.items(), key=lambda kv: -kv[1])[:8]]
            if cur["kills"] is not None and prev["kills"] is not None:
                row["lmk_kills"] = max(0, cur["kills"] - prev["kills"])
            if cur["udp"] is not None and prev.get("udp") is not None:
                row["app_udp_drops"] = max(0, cur["udp"][0] - prev["udp"][0])     # B248: the app's socket was full
            if cur["dev_bytes"] is not None and prev["dev_bytes"] is not None:
                row["net_bytes_per_s"] = int(max(0, cur["dev_bytes"] - prev["dev_bytes"]) / dt)
            if cur["uid_bytes"] is not None and prev["uid_bytes"] is not None:
                app_uid = numeric_uid(next((p["uid"] for p in ps.values() if p["name"] == APP), None))
                other = 0
                for uid, b in cur["uid_bytes"].items():
                    if uid != app_uid:
                        other += max(0, b - prev["uid_bytes"].get(uid, b))
                row["other_net_bytes_per_s"] = int(other / dt)
            else:
                row["other_net_bytes_per_s"] = None          # bytes by app not readable on this onn
        app = [p for p in ps.values() if p["name"].startswith(APP)]
        row["app_rss_kb"] = sum(p["rss_kb"] or 0 for p in app) if app else None
        row["app_udp_rx_queue_max"] = cur["udp"][1] if cur["udp"] else None
        self._prev = cur
        return self._write(row)

    def _write(self, row: dict[str, Any]) -> dict[str, Any]:
        try:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.log_path, "a") as fh:
                fh.write(json.dumps(row, sort_keys=True) + "\n")
            self.rows += 1
        except OSError:
            self.errors += 1
        return row


# ------------------------------------------------------------------------------------------------------------ quiet
def foreground_and_launcher(adb: Callable[[list[str]], tuple[int, str]]) -> tuple[str | None, str | None]:
    rc, out = adb(["shell", "dumpsys activity activities 2>/dev/null | grep -m1 -E 'ResumedActivity|mResumedActivity'; "
                            "echo @@; cmd package resolve-activity --brief -c android.intent.category.HOME 2>/dev/null | tail -1"])
    if rc != 0:
        return None, None
    fg_part, _, home_part = out.partition("@@")
    m = re.search(r"\s([A-Za-z0-9_.]+)/", fg_part)
    h = home_part.strip().split("/")[0] if "/" in home_part else None
    return (m.group(1) if m else None), (h or None)


def quiet(list_path: Path, log_path: Path, adb: Callable[[list[str]], tuple[int, str]] = run_adb) -> dict[str, Any] | None:
    """At a session's start: force-stop each listed package the rule allows; one row says what and why. None = an
    empty list (nothing done, nothing written)."""
    pkgs = read_list(list_path)
    if not pkgs:
        return None
    fg, home = foreground_and_launcher(adb)
    if fg is None:
        # the foreground cannot be told: stop nothing (the rule cannot be checked)
        row = {"schema": "privyhub_onn_quiet_v1", "at_utc": utc(), "stopped": [], "refused": [{"name": p, "why": "foreground not readable"} for p in pkgs]}
    else:
        stopped, refused = [], []
        for p in pkgs:
            why = never_touch(p, fg, home)
            if why:
                refused.append({"name": p, "why": why})
                continue
            rc, _ = adb(["shell", "am", "force-stop", p])
            (stopped if rc == 0 else refused).append({"name": p, "kind": kind_of(p)} if rc == 0 else {"name": p, "why": "adb rc %s" % rc})
        row = {"schema": "privyhub_onn_quiet_v1", "at_utc": utc(), "stopped": stopped, "refused": refused,
               "foreground_kind": kind_of(fg)}
    try:
        Path(log_path).parent.mkdir(parents=True, exist_ok=True)
        with open(log_path, "a") as fh:
            fh.write(json.dumps(row, sort_keys=True) + "\n")
    except OSError:
        pass
    return row


def quiet_in_background(list_path: Path, log_path: Path, adb: Callable[[list[str]], tuple[int, str]] = run_adb) -> threading.Thread:
    th = threading.Thread(target=quiet, args=(list_path, log_path, adb), name="PrivyHub-Onn-Quiet", daemon=True)
    th.start()
    return th
