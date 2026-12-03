"""B318 (queue CQ): a client that returns to a held pause gets a fresh picture.

`PRIVYHUB_RETURN_KEYFRAME=1`. **Absent = today byte for byte**: nothing imports this module, the recovery's
`_return_keyframe` stays None and its two hooks do nothing.

Why (`docs/memory/evidence/B313_HOME_AND_BACK_WHOLE_2026-12-03.md`, lines 2-4): on 12-03 a Home press met the hub's
stall pause; the recovery's own encoder restart waits for two heartbeats whose picture age is >= 1,000 ms and rising,
and a returning app with a fresh decoder reads -1 ("no picture yet"), so it never fired; the paused game sent almost
no video, the app's keyframe request was dropped (the loss guard off; the encoder has no runtime keyframe), and the
hub and the app waited on each other until the app gave up.

Here, while the recovery holds a pause (`PAUSED_RECOVERING`, any reason), a **return** is one of:
- `heartbeat`: a heartbeat received after the pause began whose picture age reads -1 and that shows no frame;
- `request`: the client's request for a fresh picture (B10's 24-byte PHK1 datagram; passed on to B10 when it is wired);
- `packets_back`: the client's packets back (age < 1,000 ms) after a silence of >= 1,000 ms inside the pause.
A return gets one encoder restart (the recovery's own primitive: the level-preserving restart, or the full start when
no encoder runs) at the recovery's next tick (250 ms; within about a second), then, while the client still shows no
picture, one more every [RETRY_S] at most, [MAX_TRIES] a pause. A client showing pictures (a heartbeat within 3 s with
an age 0..999 ms, after the pause began or after the last restart) gets none. The game stays paused: the resume is the
recovery's (the client's ready, the stall's end), as today. One `return_keyframe` row a restart (what woke it, which
try, the restart's error) and one `return_keyframe_config` row at wiring.
"""

from __future__ import annotations

import threading
import time
from typing import Any, Callable, Mapping

FLAG_ENV = "PRIVYHUB_RETURN_KEYFRAME"
RETRY_S = 3.0               # at most one restart per 3 s while the client still shows nothing
MAX_TRIES = 4               # a bound on the restarts of one pause
SILENCE_MS = 1_000          # the recovery's DESYNC_MS: packets older than this = the client away
FRESH_MS = 1_000            # a picture younger than this = the client is showing pictures
HEARTBEAT_FRESH_S = 3.0     # a heartbeat older than this says nothing about now

PAUSED = "PAUSED_RECOVERING"


def parse(raw: Any) -> tuple[bool, str | None]:
    if raw is None or str(raw).strip() == "":
        return False, None
    v = str(raw).strip()
    if v == "1":
        return True, None
    return False, f"ignored: {v[:32]!r} is not 1"


class ReturnKeyframe:
    def __init__(self, clock: Callable[[], float] = time.monotonic):
        self._clock = clock
        self._lock = threading.Lock()
        self._pause_key: float | None = None      # the recovery's _state_since of the pause in hand
        self._wake: str | None = None             # a return not yet answered
        self._wake_at: float | None = None
        self._tries = 0
        self._last_try: float | None = None
        self._silent = False                      # the client's packets were away inside this pause
        self._answered = False                    # a picture came after the last restart
        self._hb: tuple[float, int, int] | None = None   # newest heartbeat: (received, age_ms, rendered)
        self._requests = 0
        self.prev_request: Any = None             # B10's parser when wired (the datagram is passed on)

    # --- the inputs -------------------------------------------------------------------------------------------------

    def note_heartbeat(self, record: Mapping[str, Any], now: float | None = None) -> None:
        now = self._clock() if now is None else now
        try:
            age = int(record.get("last_output_age_ms", -1))
        except (TypeError, ValueError):
            age = -1
        try:
            rendered = int(record.get("rendered_frames", 0) or 0)
        except (TypeError, ValueError):
            rendered = 0
        with self._lock:
            self._hb = (now, age, rendered)
            if age < 0 and rendered <= 0 and self._wake is None:
                self._wake, self._wake_at = "heartbeat", now

    def on_datagram(self, data: bytes, now: float) -> bool:
        """The controller socket's datagram (before its size check). True = consumed (a PHK1 request)."""
        import keyframe_request
        if keyframe_request.decode(data) is None:
            return False
        with self._lock:
            self._requests += 1
            if self._wake is None:
                self._wake, self._wake_at = "request", now
        prev = self.prev_request
        if prev is not None:
            try:
                prev.on_datagram(data, now)
            except Exception:
                pass
        return True

    # --- the recovery's monitor -------------------------------------------------------------------------------------

    def _showing(self, now: float, since: float) -> bool:
        hb = self._hb
        if hb is None:
            return False
        at, age, _rendered = hb
        return at >= since and now - at <= HEARTBEAT_FRESH_S and 0 <= age < FRESH_MS

    def tick(self, recovery: Any, now: float, packet_age_ms: float | None) -> bool:
        """At the top of the recovery's held-pause branch. True = an encoder restart was made this tick."""
        with recovery._lock:
            state, since = recovery._state, recovery._state_since
        if state != PAUSED:
            with self._lock:
                self._pause_key = None
                self._wake = None
            return False
        with self._lock:
            if self._pause_key != since:
                # a new pause: wake-ups from before it do not count
                self._pause_key = since
                self._tries = 0
                self._last_try = None
                self._silent = False
                self._answered = False
                if self._wake_at is None or self._wake_at < since:
                    self._wake, self._wake_at = None, None
            if packet_age_ms is not None:
                if packet_age_ms >= SILENCE_MS:
                    self._silent = True
                elif self._silent:
                    self._silent = False
                    if self._wake is None:
                        self._wake, self._wake_at = "packets_back", now
            if self._showing(now, since if self._last_try is None else self._last_try):
                # a picture (after the pause began, or after the last restart): the return is answered
                self._wake = None
                self._answered = True
                return False
            if self._tries >= MAX_TRIES:
                self._wake = None
                return False
            if self._last_try is not None and now - self._last_try < RETRY_S:
                return False
            if self._last_try is None or self._answered:
                if self._wake is None:
                    return False
                why = self._wake
            else:
                # the retry: the client still shows nothing since the last restart
                why = "retry"
            self._answered = False
            wake_at = self._wake_at if self._wake_at is not None else now
            self._tries += 1
            self._last_try = now
            self._wake = None
            n = self._tries
        try:
            has_encoder = bool(recovery._stream_active())
        except Exception:
            has_encoder = False
        error = ""
        try:
            if has_encoder:
                recovery._restart_encoder()
            else:
                recovery._full_start_encoder()
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"[:240]
        with recovery._lock:
            recovery._restarts += 1
            recovery._log("return_keyframe", wake=why, attempt=n, max_tries=MAX_TRIES,
                          method="restart" if has_encoder else "full_start",
                          wake_to_restart_ms=int(max(0.0, now - wake_at) * 1000.0),
                          pause_ms=int((now - since) * 1000.0), restart_error=error or None)
        return True

    def counts(self) -> dict[str, int]:
        with self._lock:
            return {"tries": self._tries, "requests": self._requests}


def wire(recovery: Any, controller: Any, environ: Mapping[str, str]) -> ReturnKeyframe | None:
    """The plugin's one call (after B10's wire): parse, one config row, the hooks on the recovery and the controller."""
    on, why = parse(environ.get(FLAG_ENV))
    if not on:
        if why:
            recovery._log("return_keyframe_config", ignored=True, reason=why)
        return None
    rk = ReturnKeyframe()
    rk.prev_request = getattr(controller, "_keyframe_request", None)
    controller.set_keyframe_request(rk)
    recovery._return_keyframe = rk
    recovery._log("return_keyframe_config", ignored=False, retry_ms=int(RETRY_S * 1000), max_tries=MAX_TRIES,
                  chained_loss_guard=rk.prev_request is not None)
    return rk
