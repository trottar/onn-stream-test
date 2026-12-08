"""B391 / B392 (queue DF): a device's health and a movie's own report, each written as rows only.

- `PRIVYHUB_DEVICE_HEALTH=1`: `POST /diagnostics/device-health` writes one row to `logs/device_health.jsonl` (time, the
  device's class, the name its user gave it, the health block). The app sends its beat (once a minute while it is in
  front) only to a hub whose status says `diag.device_health: 1`.
- `PRIVYHUB_MOVIE_REPORT=1`: `POST /diagnostics/movie-report` writes one row to `logs/movie_sessions.jsonl` (time,
  class, name, the movie's 12-hex hash as the range rows use it, the record). The app sends it every 30 s and at the end
  only to a hub whose status says `diag.movie_report: 1`.

Absent = today byte for byte: the service imports this module only when one of the two lines is `1`; no route, no
status key, no file. Nothing else changes: no answer is acted on, no game, stream or movie is touched.

**Never carried** (redacted by construction, whatever the app sends): an address, a device id, a title, a movie's name
or path, a network's name. A block is kept only as numbers, booleans and short lower-case tokens under short lower-case
keys; keys that could name a thing (`name`, `title`, `path`, `url`, `ssid`, `host`, `ip`, `mac`, `serial`, `id`, ...)
are dropped with their values; a long hex token (a device id's shape) is dropped. The device is its class and its
user's name (the caller's, from pairing; never from the body).
"""
from __future__ import annotations

import json
import re
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from games.log_rotation import append_line

HEALTH_ENV = "PRIVYHUB_DEVICE_HEALTH"
MOVIE_REPORT_ENV = "PRIVYHUB_MOVIE_REPORT"
HEALTH_LOG_NAME = "device_health.jsonl"
MOVIE_LOG_NAME = "movie_sessions.jsonl"
MAX_BYTES = 5 * 1024 * 1024
KEEP = 3
HEALTH_MAX_BODY = 8_192
MOVIE_MAX_BODY = 16_384
MIN_GAP_S = 5.0                     # one device's rows of one kind at most this often (a flood is refused, no row)

CLASSES = ("tv", "handheld")
_KEY = re.compile(r"^[a-z][a-z0-9_]{0,31}$")
_TOKEN = re.compile(r"^[a-z0-9_]{1,24}$")
_LONG_HEX = re.compile(r"^[0-9a-f]{13,}$")
_HEX12 = re.compile(r"^[0-9a-f]{12}$")
_BLOCKED_KEYS = frozenset({
    "name", "title", "path", "url", "uri", "ssid", "bssid", "host", "hostname", "ip", "addr", "address", "mac",
    "serial", "id", "device_id", "client_id", "node", "node_name", "token", "key", "endpoint", "peer", "media_url",
    "movie_name", "file", "filename", "email", "user",
})
_MAX_DEPTH = 4
_MAX_LIST = 32
_MAX_KEYS = 64
# B436 (queue DP): a movie's record holds the health block one level down (record → health → connection → changes →
# a change), so at the beat's depth every change was dropped: the phone's movie report went relayed → direct with an
# empty list on 12-08. One level more for the movie's record only; the beat's and every other row's are unchanged.
MOVIE_RECORD_DEPTH = _MAX_DEPTH + 1


def _line(environ: Mapping[str, str], name: str) -> bool:
    return (environ.get(name) or "").strip() == "1"


def health_enabled(environ: Mapping[str, str]) -> bool:
    return _line(environ, HEALTH_ENV)


def movie_report_enabled(environ: Mapping[str, str]) -> bool:
    return _line(environ, MOVIE_REPORT_ENV)


def utc_ms(t: float) -> str:
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def scrub(value: Any, depth: int = 0, max_depth: int = _MAX_DEPTH) -> Any:
    """Numbers, booleans, short lower-case tokens; dicts and lists of them. Anything else is dropped (None)."""
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return value if -10**15 <= value <= 10**15 else None
    if isinstance(value, float):
        return round(value, 3) if value == value and abs(value) < 1e15 else None
    if isinstance(value, str):
        return value if _TOKEN.match(value) and not _LONG_HEX.match(value) else None
    if depth >= max_depth:
        return None
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for k, v in list(value.items())[:_MAX_KEYS]:
            if not isinstance(k, str) or not _KEY.match(k) or k in _BLOCKED_KEYS:
                continue
            s = scrub(v, depth + 1, max_depth)
            if s is not None:
                out[k] = s
        return out
    if isinstance(value, list):
        return [s for s in (scrub(v, depth + 1, max_depth) for v in value[:_MAX_LIST]) if s is not None]
    return None


def _device(payload: Mapping[str, Any], caller: Any) -> dict[str, Any]:
    cls = payload.get("device_class")
    name = str(getattr(caller, "name", "") or "").strip()[:40] if caller is not None else ""
    paired = bool(getattr(caller, "paired", False)) if caller is not None else False
    return {"class": cls if cls in CLASSES else "unknown", "user_name": name if paired and name else "unnamed"}


class _Writer:
    def __init__(self, project_root: Path, log_name: str, event: str, max_body: int) -> None:
        self.path = Path(project_root) / "logs" / log_name
        self.event = event
        self.max_body = max_body
        self._lock = threading.Lock()
        self._last: dict[str, float] = {}

    def _write(self, row: dict[str, Any]) -> None:
        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            append_line(self.path, json.dumps(row, separators=(",", ":"), sort_keys=False) + "\n",
                        max_bytes=MAX_BYTES, keep=KEEP)

    def _flood(self, who: str, clock: float) -> bool:
        with self._lock:
            last = self._last.get(who)
            if last is not None and clock - last < MIN_GAP_S:
                return True
            self._last[who] = clock
            return False


class HealthLog(_Writer):
    """B391: one row per beat (or per report carrying the block)."""

    def __init__(self, project_root: Path) -> None:
        super().__init__(project_root, HEALTH_LOG_NAME, "device_health", HEALTH_MAX_BODY)

    def accept(self, payload: Any, caller: Any = None, now: float | None = None,
               clock: float | None = None) -> dict[str, Any]:
        if not isinstance(payload, dict):
            raise ValueError("a JSON object is required")
        block = payload.get("health")
        if not isinstance(block, dict):
            raise ValueError("health block required")
        dev = _device(payload, caller)
        who = f"{dev['class']}:{dev['user_name']}"
        if self._flood(who + ":" + str(payload.get("why") or "beat"),
                       time.monotonic() if clock is None else clock):
            return {"ok": False, "refused": "too_often"}
        why = payload.get("why")
        row = {"at_utc": utc_ms(time.time() if now is None else now), "event": self.event, **dev,
               "why": why if isinstance(why, str) and _TOKEN.match(why) else "beat",
               "screen": scrub(payload.get("screen")) if isinstance(payload.get("screen"), str) else None,
               "health": scrub(block)}
        if row["screen"] is None:
            row.pop("screen")
        self._write(row)
        return {"ok": True, "written": True}


class MovieReportLog(_Writer):
    """B392: a movie's record, every 30 s and at the end (the last 30 s of a movie that dies are on the hub)."""

    def __init__(self, project_root: Path) -> None:
        super().__init__(project_root, MOVIE_LOG_NAME, "movie_session", MOVIE_MAX_BODY)

    def accept(self, payload: Any, caller: Any = None, now: float | None = None,
               clock: float | None = None) -> dict[str, Any]:
        if not isinstance(payload, dict):
            raise ValueError("a JSON object is required")
        movie = payload.get("movie")
        if not isinstance(movie, str) or not _HEX12.match(movie):
            raise ValueError("movie must be the 12-hex hash")
        record = payload.get("record")
        if not isinstance(record, dict):
            raise ValueError("record required")
        dev = _device(payload, caller)
        final = bool(payload.get("final") is True)
        if not final and self._flood(f"{dev['class']}:{dev['user_name']}:{movie}",
                                     time.monotonic() if clock is None else clock):
            return {"ok": False, "refused": "too_often"}
        seq = payload.get("seq")
        row = {"at_utc": utc_ms(time.time() if now is None else now), "event": self.event, **dev, "movie": movie,
               "seq": seq if isinstance(seq, int) and 0 <= seq < 10**6 else None, "final": final,
               "record": scrub(record, 0, MOVIE_RECORD_DEPTH)}
        self._write(row)
        return {"ok": True, "written": True}


class DeviceDiag:
    def __init__(self, project_root: Path, environ: Mapping[str, str]) -> None:
        self.health = HealthLog(project_root) if health_enabled(environ) else None
        self.movie = MovieReportLog(project_root) if movie_report_enabled(environ) else None

    def status_field(self) -> dict[str, int]:
        """`diag` in the status: each key only with its own line (the app sends nothing to a hub without it)."""
        out: dict[str, int] = {}
        if self.health is not None:
            out["device_health"] = 1
        if self.movie is not None:
            out["movie_report"] = 1
        return out


def from_environ(environ: Mapping[str, str], project_root: Path) -> DeviceDiag | None:
    if health_enabled(environ) or movie_report_enabled(environ):
        return DeviceDiag(project_root, environ)
    return None
