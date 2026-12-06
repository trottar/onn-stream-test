"""B393 (queue DF): the hub's rows that were missing on 12-06 — rows only, no behaviour changes.

Only with `PRIVYHUB_ROWS_MORE=1`; absent = today byte for byte (this module is never imported; the request handler,
the stream's start and the broker are untouched; no file).

(a) **Every access row carries the time the answer took**: ` ms=<n>` at the end of the access line, from the request's
    parse to its answer's status line (the handler's own work; the body's send after it is not in it).
(b) **Overlay peers by device**: once a minute `logs/overlay_peers.jsonl` names each online peer of the hub's overlay by
    the device class and the name its user gave it (from the paired device whose requests come from that peer), with
    its path (`direct`, `relayed`), and a device seen before and now offline as `gone`; a peer no paired device was
    seen from is counted, never named. The diagnostics keeper's own per-minute samples are unchanged.
(c) **`start_steps`** (the recovery log): every stream start's status read, pause, the old stream's stop, the new
    stream's spawn and its check, in ms (B386 inferred them).
(d) **`move_left`** (the recovery log): a move or switch given back or refused says which device is left holding the
    game and whether an old stream is still running.

Never an address, node name, device id or title in a row: the peer map is held in memory only.
"""
from __future__ import annotations

import json
import subprocess
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping
from urllib.parse import parse_qs, urlsplit

from games.log_rotation import append_line

FLAG_ENV = "PRIVYHUB_ROWS_MORE"
PEERS_LOG_NAME = "overlay_peers.jsonl"
SAMPLE_S = 60.0
MAX_BYTES = 5 * 1024 * 1024
KEEP = 3
CLASSES = ("tv", "handheld")


def enabled(environ: Mapping[str, str]) -> bool:
    return (environ.get(FLAG_ENV) or "").strip() == "1"


def utc_ms(t: float) -> str:
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


# ---- (a) the answer's time on every access row ---------------------------------------------------------------------

def install_access_timing(handler_cls: type) -> None:
    """Wraps the handler class's `parse_request` (the clock starts) and `log_message` (` ms=<n>` appended)."""
    if getattr(handler_cls, "_rows_more_timing", False):
        return
    parse = handler_cls.parse_request
    log = handler_cls.log_message

    def parse_request(self):  # type: ignore[no-untyped-def]
        self._rows_more_t0 = time.monotonic()
        return parse(self)

    def log_message(self, format, *args):  # type: ignore[no-untyped-def]
        t0 = getattr(self, "_rows_more_t0", None)
        if t0 is None:
            return log(self, format, *args)
        return log(self, format + " ms=%d", *args, int((time.monotonic() - t0) * 1000))

    handler_cls.parse_request = parse_request
    handler_cls.log_message = log_message
    handler_cls._rows_more_timing = True


# ---- (b) overlay peers by device -------------------------------------------------------------------------------------

def _tailscale_status() -> dict[str, Any] | None:
    try:
        r = subprocess.run(["tailscale", "status", "--json"], capture_output=True, text=True, timeout=15)
        out = json.loads(r.stdout) if r.stdout.strip() else None
        return out if isinstance(out, dict) else None
    except Exception:
        return None


class PeerRows:
    """Which paired device each overlay peer is, from the addresses its requests came from (memory only)."""

    def __init__(self, project_root: Path, status: Callable[[], dict[str, Any] | None] = _tailscale_status,
                 clock: Callable[[], float] = time.time) -> None:
        self.path = Path(project_root) / "logs" / PEERS_LOG_NAME
        self._status = status
        self._clock = clock
        self._lock = threading.Lock()
        self._by_ip: dict[str, str] = {}               # request address -> paired device id (never written)
        self._who: dict[str, tuple[str, str]] = {}      # device id -> (class, the name its user gave it)
        self._seen_online: set[str] = set()
        self._thread: threading.Thread | None = None

    def note_request(self, ip: str, client_id: str, name: str, raw_path: str = "") -> None:
        if not ip or not client_id:
            return
        cls = ((parse_qs(urlsplit(raw_path).query).get("class") or [""])[0] or "").strip()
        with self._lock:
            self._by_ip[ip] = client_id
            old_cls, old_name = self._who.get(client_id, ("unknown", ""))
            self._who[client_id] = (cls if cls in CLASSES else old_cls, (name or old_name or "")[:40])

    def sample(self) -> dict[str, Any] | None:
        st = self._status()
        if st is None:
            return None
        peers = [p for p in (st.get("Peer") or {}).values() if isinstance(p, dict)]
        named: list[dict[str, Any]] = []
        unknown = {"direct": 0, "relayed": 0}
        online_ids: set[str] = set()
        with self._lock:
            for p in peers:
                if not p.get("Online"):
                    continue
                path = "direct" if p.get("CurAddr") else ("relayed" if p.get("Relay") else None)
                if path is None:
                    continue
                cid = next((self._by_ip[ip] for ip in (p.get("TailscaleIPs") or []) if ip in self._by_ip), None)
                if cid is None:
                    unknown[path] += 1
                    continue
                online_ids.add(cid)
                cls, name = self._who.get(cid, ("unknown", ""))
                named.append({"class": cls, "user_name": name or "unnamed", "path": path})
            for cid in sorted(self._seen_online - online_ids):
                cls, name = self._who.get(cid, ("unknown", ""))
                named.append({"class": cls, "user_name": name or "unnamed", "path": "gone"})
            self._seen_online = set(online_ids)          # a gone device is said once, at its going
        named.sort(key=lambda d: (d["user_name"], d["path"]))
        row = {"at_utc": utc_ms(self._clock()), "event": "overlay_peers", "peers": named,
               "unnamed_direct": unknown["direct"], "unnamed_relayed": unknown["relayed"]}
        self.path.parent.mkdir(parents=True, exist_ok=True)
        append_line(self.path, json.dumps(row, separators=(",", ":")) + "\n", max_bytes=MAX_BYTES, keep=KEEP)
        return row

    def start(self) -> None:
        if self._thread is not None:
            return

        def run() -> None:
            while True:
                time.sleep(SAMPLE_S)
                try:
                    self.sample()
                except Exception:
                    pass

        self._thread = threading.Thread(target=run, name="privyhub-rows-more-peers", daemon=True)
        self._thread.start()


# ---- (c) and (d): rows in the recovery log ------------------------------------------------------------------------

def start_steps_row(log: Callable[..., None], status_ms: int, pause_ms: int, start_ms: int,
                    parts: Mapping[str, Any] | None, ok: bool, kind: str) -> None:
    fields: dict[str, Any] = {"ok": ok, "kind": kind, "status_ms": status_ms, "pause_ms": pause_ms,
                              "start_ms": start_ms}
    for k in ("old_stream", "stop_ms", "prepare_ms", "spawn_ms", "check_ms", "session_io_ms"):
        if parts and k in parts:
            fields[k] = parts[k]
    try:
        log("start_steps", **fields)
    except Exception:
        pass


def move_left_row(log: Callable[..., None], why: str, request: str | None, holder: Any,
                  stream_running: Callable[[], bool | None]) -> None:
    """Who is left holding the game after a give-back or a refusal, and whether an old stream still runs."""
    try:
        running = stream_running()
    except Exception:
        running = None
    try:
        log("move_left", why=why, request=request,
            holder_class=getattr(holder, "cls", None) if holder is not None else None,
            holder_name=getattr(holder, "name", None) if holder is not None else None,
            old_stream_running=running)
    except Exception:
        pass


def install_broker_rows(broker: Any, log: Callable[..., None], stream_running: Callable[[], bool | None]) -> None:
    """(d) for a move given back: the broker's `_close` with state `failed` writes `move_left` (on its own thread: the
    broker's lock is held at the close; the stream's status is not read under it)."""
    if getattr(broker, "_rows_more_close", False):
        return
    close = broker._close

    def _close(req, state, text, *a, **k):  # type: ignore[no-untyped-def]
        out = close(req, state, text, *a, **k)
        if state == "failed" and getattr(req, "kind", None) == "move":
            holder = getattr(broker, "owner", None)
            threading.Thread(target=move_left_row, args=(log, "given_back", getattr(req, "id", None), holder,
                                                         stream_running),
                             name="privyhub-rows-more-left", daemon=True).start()
        return out

    broker._close = _close
    broker._rows_more_close = True
