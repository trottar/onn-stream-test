#!/usr/bin/env python3
"""B412 (queue DH) — the hub watches its own link. Written and tested; NOT installed.

Run by tools/systemd/link-watch.service (a `systemd --user` unit, no root), it does two things and writes rows:

  every second    one ping (ICMP echo, 0.9 s to answer) to the router. The router is the default route's gateway,
                  read from /proc/net/route at each ping (never written in a file, row or test). An unprivileged ICMP
                  socket is used (this hub allows it: net.ipv4.ping_group_range); if that cannot be opened, the
                  system's `ping -c 1 -W 1`.
  every 10 s      the overlay's relay state, read as tools/hub_selfheal.py reads it (`tailscale status --json`:
                  running, Self.Online, no health warning about its relay or connectivity), on its own thread so a
                  slow read never delays a ping: up / down / unknown.

Rows (logs/link_watch.jsonl, one JSON object a line, UTC times; never an address, name, MAC or title):
  {"t", "event": "miss", "run", "why"}      one for every missed second; run = the misses in a row so far;
                                            why = no_answer | no_route
  {"t", "event": "minute", "pings", "misses", "longest_run", "relay", "relay_up", "relay_down", "relay_unknown"}
                                            one a minute (t = the minute's start; relay = its last read)
  {"t", "event": "start" | "stop"}          the watch's own start and stop
A new file each UTC day: at the first row of a new day the old file becomes logs/link_watch.<its date>.jsonl, and day
files older than 14 days are deleted.

  python3 tools/link_watch.py [--log-dir DIR] [--seconds N]      the watch (N: stop after N seconds; 0 = forever)
  python3 tools/link_watch.py --report YYYY-MM-DD                 the day's report (below), nothing watched

The report (logs/link_watch_report_<date>.txt, the UTC day) lays the day's misses beside the day's game and movie
sessions, from the hub's own rows: games from logs/games/decoder_sessions_index.jsonl (B411's index; if it has no line
for the day, the same lines are built in memory from that day's reports, read-only), movies from
logs/movie_sessions.jsonl. Per session: game or movie, the device's class, its connection, its times and length, the
misses inside it; then the misses with nothing playing.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import signal
import socket
import struct
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any, Callable, Iterable

ROOT = Path(__file__).resolve().parents[1]
LOG_NAME = "link_watch.jsonl"
DAY_FILE = re.compile(r"^link_watch\.(\d{4}-\d{2}-\d{2})\.jsonl$")
KEEP_DAYS = 14
PING_TIMEOUT_S = 0.9
RELAY_EVERY_S = 10.0
RTF_GATEWAY = 0x2
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
WORD = re.compile(r"^[a-z0-9][a-z0-9_\-]{0,39}$")


def iso(t: float) -> str:
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def day_of(t: float) -> str:
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%d")


def parse_utc(s: Any) -> float | None:
    if not isinstance(s, str):
        return None
    try:
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


# ---- the router: the default route's gateway, read each time (never stored) --------------------------------------

def default_gateway(route_text: str) -> str | None:
    """The gateway of the lowest-metric default route in /proc/net/route's text, or None."""
    best: tuple[int, str] | None = None
    for line in route_text.splitlines()[1:]:
        f = line.split()
        if len(f) < 8:
            continue
        try:
            dest, gw, flags, metric, mask = f[1], f[2], int(f[3], 16), int(f[6]), f[7]
        except ValueError:
            continue
        if dest != "00000000" or mask != "00000000" or not flags & RTF_GATEWAY or gw == "00000000":
            continue
        try:
            addr = socket.inet_ntoa(bytes.fromhex(gw)[::-1])
        except (ValueError, OSError):
            continue
        if best is None or metric < best[0]:
            best = (metric, addr)
    return best[1] if best else None


def _checksum(b: bytes) -> int:
    if len(b) % 2:
        b += b"\0"
    s = sum(struct.unpack("!%dH" % (len(b) // 2), b))
    s = (s >> 16) + (s & 0xFFFF)
    s += s >> 16
    return ~s & 0xFFFF


class Pinger:
    """One echo, one answer. An unprivileged ICMP socket (kept open); the system's ping if it cannot be opened."""

    def __init__(self) -> None:
        self.seq = 0
        self.sock: socket.socket | None = None
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_ICMP)
        except OSError:
            self.sock = None

    def ping(self, addr: str, timeout: float = PING_TIMEOUT_S) -> bool:
        if self.sock is None:
            try:
                return subprocess.run(["ping", "-n", "-q", "-c", "1", "-W", "1", addr], capture_output=True,
                                      timeout=3).returncode == 0
            except Exception:
                return False
        self.seq = (self.seq + 1) & 0xFFFF
        body = b"privyhub-link-watch"
        head = struct.pack("!BBHHH", 8, 0, 0, 0, self.seq)
        pkt = struct.pack("!BBHHH", 8, 0, _checksum(head + body), 0, self.seq) + body
        end = time.monotonic() + timeout
        try:
            self.sock.settimeout(0)
            while self.sock.recv(1024):          # drain answers that came late
                pass
        except OSError:
            pass
        try:
            self.sock.sendto(pkt, (addr, 0))
            while True:
                left = end - time.monotonic()
                if left <= 0:
                    return False
                self.sock.settimeout(left)
                data = self.sock.recv(1024)
                if len(data) >= 8 and data[0] == 0 and struct.unpack("!H", data[6:8])[0] == self.seq:
                    return True
        except (socket.timeout, OSError):
            return False


_RELAY_RULE: list[Callable[[Any], bool | None]] = []


def _relay_rule() -> Callable[[Any], bool | None]:
    """tools/hub_selfheal.py's relay_from_status, loaded once."""
    if not _RELAY_RULE:
        import importlib.util  # noqa: PLC0415
        spec = importlib.util.spec_from_file_location("_lw_hub_selfheal", ROOT / "tools" / "hub_selfheal.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _RELAY_RULE.append(mod.relay_from_status)
    return _RELAY_RULE[0]


def relay_state() -> str:
    """up / down / unknown, read as tools/hub_selfheal.py reads it."""
    try:
        r = subprocess.run(["tailscale", "status", "--json"], capture_output=True, text=True, timeout=8)
        d = json.loads(r.stdout) if r.stdout.strip() else None
        v = _relay_rule()(d)
    except Exception:
        v = None
    return "up" if v is True else "down" if v is False else "unknown"


class RealProbe:
    def __init__(self) -> None:
        self.pinger = Pinger()

    def gateway(self) -> str | None:
        try:
            return default_gateway(Path("/proc/net/route").read_text())
        except OSError:
            return None

    def ping(self, addr: str) -> bool:
        return self.pinger.ping(addr)

    def relay(self) -> str:
        return relay_state()


# ---- the rows: one file a day, fourteen days kept ------------------------------------------------------------------

class DayLog:
    def __init__(self, log_dir: Path, keep_days: int = KEEP_DAYS) -> None:
        self.dir = Path(log_dir)
        self.keep = keep_days
        self.day: str | None = None
        self.lock = threading.Lock()

    @property
    def path(self) -> Path:
        return self.dir / LOG_NAME

    def _file_day(self) -> str | None:
        try:
            with open(self.path, encoding="utf-8") as f:
                first = f.readline()
            t = parse_utc(json.loads(first).get("t"))
            return day_of(t) if t is not None else None
        except (OSError, ValueError, AttributeError):
            return None

    def _turn_over(self, new_day: str) -> None:
        if self.day is not None and self.day != new_day and self.path.exists() and self.path.stat().st_size > 0:
            target = self.dir / f"link_watch.{self.day}.jsonl"
            if target.exists():
                with open(self.path, encoding="utf-8") as src, open(target, "a", encoding="utf-8") as dst:
                    dst.write(src.read())
                self.path.unlink()
            else:
                os.replace(self.path, target)
        self.day = new_day
        self.prune(new_day)

    def prune(self, today: str) -> None:
        cut = dt.date.fromisoformat(today) - dt.timedelta(days=self.keep)
        for n in os.listdir(self.dir):
            m = DAY_FILE.match(n)
            if m and dt.date.fromisoformat(m.group(1)) < cut:
                try:
                    (self.dir / n).unlink()
                except OSError:
                    pass

    def write(self, row: dict[str, Any]) -> None:
        t = parse_utc(row.get("t"))
        d = day_of(t) if t is not None else None
        with self.lock:
            self.dir.mkdir(parents=True, exist_ok=True)
            if self.day is None:
                self.day = self._file_day() or d
            if d is not None and d != self.day:
                self._turn_over(d)
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, separators=(",", ":")) + "\n")


# ---- the watch -----------------------------------------------------------------------------------------------------

class Watcher:
    def __init__(self, probe: Any, log: DayLog) -> None:
        self.probe = probe
        self.log = log
        self.run = 0
        self.relay = "unknown"
        self.minute: int | None = None
        self.lock = threading.Lock()
        self._reset()

    def _reset(self) -> None:
        self.pings = self.misses = self.longest = self.cur = 0
        self.r_up = self.r_down = self.r_unknown = 0

    def note_relay(self, state: str) -> None:
        with self.lock:
            self._note_relay(state)

    def _note_relay(self, state: str) -> None:
        self.relay = state if state in ("up", "down", "unknown") else "unknown"
        if self.relay == "up":
            self.r_up += 1
        elif self.relay == "down":
            self.r_down += 1
        else:
            self.r_unknown += 1

    def flush(self, partial: bool = False) -> None:
        if self.minute is None or self.pings == 0:
            return
        with self.lock:
            row = {"t": iso(self.minute * 60), "event": "minute", "pings": self.pings, "misses": self.misses,
                   "longest_run": self.longest, "relay": self.relay, "relay_up": self.r_up,
                   "relay_down": self.r_down, "relay_unknown": self.r_unknown}
            if partial:
                row["partial"] = True
            self._reset()
        self.log.write(row)

    def second(self, t: float) -> bool:
        """One second's ping at time t (wall clock, s). Returns whether the router answered."""
        m = int(t // 60)
        if self.minute is not None and m != self.minute:
            self.flush()
        self.minute = m
        gw = self.probe.gateway()
        ok = bool(gw) and bool(self.probe.ping(gw))
        self.pings += 1
        if ok:
            self.run = 0
            self.cur = 0
            return True
        self.run += 1
        self.cur += 1
        self.misses += 1
        self.longest = max(self.longest, self.cur)
        self.log.write({"t": iso(t), "event": "miss", "run": self.run, "why": "no_answer" if gw else "no_route"})
        return False


def watch(probe: Any, log: DayLog, seconds: float = 0, clock: Callable[[], float] = time.time,
          mono: Callable[[], float] = time.monotonic, sleep: Callable[[float], Any] | None = None,
          stop: threading.Event | None = None) -> Watcher:
    w = Watcher(probe, log)
    stop = stop or threading.Event()
    sleep = sleep or stop.wait

    def read_relay() -> None:
        try:
            w.note_relay(probe.relay())
        except Exception:
            w.note_relay("unknown")

    def relay_loop() -> None:
        while not stop.wait(RELAY_EVERY_S):
            read_relay()

    log.write({"t": iso(clock()), "event": "start"})
    read_relay()                     # the first read before the first ping; then every 10 s on its own thread
    threading.Thread(target=relay_loop, name="link-watch-relay", daemon=True).start()
    t0 = mono()
    n = 0
    while not stop.is_set() and (seconds <= 0 or n < seconds):
        w.second(clock())
        n += 1
        left = t0 + n - mono()
        if left > 0:
            sleep(left)
    stop.set()
    w.flush(partial=True)
    log.write({"t": iso(clock()), "event": "stop"})
    return w


# ---- the report ----------------------------------------------------------------------------------------------------

def _rows(paths: Iterable[Path]) -> Iterable[dict[str, Any]]:
    for p in paths:
        try:
            with open(p, encoding="utf-8") as f:
                for line in f:
                    try:
                        d = json.loads(line)
                    except ValueError:
                        continue
                    if isinstance(d, dict):
                        yield d
        except OSError:
            continue


def _word(v: Any) -> str:
    return v if isinstance(v, str) and WORD.match(v) else "unknown" if v is None else "other"


def game_sessions(root: Path, date: str) -> tuple[list[dict[str, Any]], str]:
    lo = dt.datetime.fromisoformat(date).replace(tzinfo=dt.timezone.utc)
    hi = lo + dt.timedelta(days=1)
    idx = Path(root) / "logs" / "games" / "decoder_sessions_index.jsonl"
    lines = list(_rows([idx]))
    src = "B411's index"

    def overlaps(x: dict[str, Any]) -> bool:
        end = parse_utc(x.get("t"))
        if end is None:
            return False
        start = end - (x.get("length_s") or 0)
        return start < hi.timestamp() and end >= lo.timestamp()

    got = [x for x in lines if overlaps(x)]
    if not got:
        try:
            sys.path.insert(0, str(ROOT / "tools"))
            import sessions_index  # noqa: PLC0415
            built, _ = sessions_index.build_lines(Path(root), lo, hi + dt.timedelta(hours=12))
            got = [x for x in built if overlaps(x)]
            src = "the day's reports (the index had no line for this day)"
        except Exception:
            got = []
    out = []
    for x in got:
        end = parse_utc(x.get("t")) or 0.0
        length = float(x.get("length_s") or 0.0)
        out.append({"kind": "game", "class": _word(x.get("device_class")),
                    "conn": f"{_word(x.get('path'))} / {_word(x.get('overlay_conn'))}",
                    "start": end - length, "end": end})
    return out, src


def movie_sessions(root: Path, date: str) -> list[dict[str, Any]]:
    lo = dt.datetime.fromisoformat(date).replace(tzinfo=dt.timezone.utc).timestamp()
    hi = lo + 86400
    logs = Path(root) / "logs"
    paths = [logs / f"movie_sessions.jsonl.{i}" for i in (3, 2, 1)] + [logs / "movie_sessions.jsonl"]
    groups: dict[tuple[str, int], dict[str, Any]] = {}
    for d in _rows(paths):
        rec = d.get("record") if isinstance(d.get("record"), dict) else {}
        st = rec.get("started_at_ms")
        at = parse_utc(d.get("at_utc"))
        if not isinstance(st, (int, float)) or at is None:
            continue
        key = (_word(d.get("class")), int(st))
        g = groups.setdefault(key, {"kind": "movie", "class": key[0], "conn": _word(rec.get("conn_at_start")),
                                    "start": st / 1000.0, "end": at})
        g["end"] = max(g["end"], at)
    return sorted((g for g in groups.values() if g["start"] < hi and g["end"] >= lo), key=lambda g: g["start"])


def _hms(t: float) -> str:
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%H:%M:%S")


def _len(s: float) -> str:
    s = int(round(max(0.0, s)))
    return f"{s // 3600} h {s % 3600 // 60} min" if s >= 3600 else f"{s // 60} min {s % 60} s"


def _longest(ts: list[float]) -> int:
    best = cur = 0
    prev = None
    for t in sorted(ts):
        cur = cur + 1 if prev is not None and t - prev <= 1.5 else 1
        best = max(best, cur)
        prev = t
    return best


def report(root: Path, date: str, log_dir: Path | None = None) -> tuple[Path, str]:
    if not DATE.match(date or ""):
        raise SystemExit("refused: the date must read YYYY-MM-DD")
    root = Path(root)
    log_dir = Path(log_dir) if log_dir is not None else root / "logs"
    rows = [r for r in _rows([log_dir / f"link_watch.{date}.jsonl", log_dir / LOG_NAME])
            if isinstance(r.get("t"), str) and r["t"].startswith(date)]
    misses = sorted(t for r in rows if r.get("event") == "miss" for t in [parse_utc(r.get("t"))] if t is not None)
    minutes = [r for r in rows if r.get("event") == "minute"]
    relay_down = sum(1 for r in minutes if (r.get("relay_down") or 0) > 0)
    games, src = game_sessions(root, date)
    sessions = sorted(games + movie_sessions(root, date), key=lambda s: s["start"])
    inside: set[float] = set()
    out = [f"The hub's link on {date} (UTC): one ping a second to the router; the overlay's relay every 10 s.",
           f"Watched {len(minutes)} min; {len(misses)} missed seconds (longest run {_longest(misses)} s); "
           f"{relay_down} min with the relay read down.",
           f"Sessions: {len(sessions)} (games from {src}; movies from the movie rows).", ""]
    for s in sessions:
        mine = [t for t in misses if s["start"] <= t <= s["end"]]
        inside.update(mine)
        out.append(f"{s['kind']:5}  {s['class']:8}  {s['conn']:28}  {_hms(s['start'])}-{_hms(s['end'])}  "
                   f"{_len(s['end'] - s['start']):>12}  misses {len(mine)}"
                   + (f" (longest run {_longest(mine)} s)" if mine else ""))
    idle = [t for t in misses if t not in inside]
    out += ["", f"Nothing playing: {len(idle)} missed seconds"
            + (f" (longest run {_longest(idle)} s; first {_hms(idle[0])}, last {_hms(idle[-1])})" if idle else "")]
    text = "\n".join(out) + "\n"
    dest = log_dir / f"link_watch_report_{date}.txt"
    dest.write_text(text, encoding="utf-8")
    return dest, text


def main(argv: list[str] | None = None, probe: Any = None, root: Path | None = None) -> int:
    ap = argparse.ArgumentParser(description="B412: the hub watches its own link (rows only)")
    ap.add_argument("--log-dir", type=Path, default=None)
    ap.add_argument("--seconds", type=float, default=0.0)
    ap.add_argument("--report", metavar="YYYY-MM-DD")
    a = ap.parse_args(argv)
    root = Path(root) if root is not None else ROOT
    log_dir = a.log_dir if a.log_dir is not None else root / "logs"
    if a.report:
        dest, text = report(root, a.report, log_dir)
        print(text, end="")
        return 0
    stop = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    signal.signal(signal.SIGINT, lambda *_: stop.set())
    watch(probe or RealProbe(), DayLog(log_dir), seconds=a.seconds, stop=stop)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
