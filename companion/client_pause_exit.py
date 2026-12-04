"""B324 (queue CR): the pause that stuck. Only with PRIVYHUB_CLIENT_PAUSE_EXIT=1; absent = today, nothing imported.

2026-12-03 22:35:33Z, the tablet: after a 37-second silence the hub resumed at the pad's return (22:35:33.138Z); 140 ms
later the app's own report of that silence (`native-stream-desync`, reason output_silence, age 1,000 ms; sent once an
episode, held while the link was down) paused the game again. A client-reported pause leaves only by the app's ready
gate; the app's picture had come back by itself (heartbeats from 22:35:34.7Z: frames rising, picture age 2-43 ms), so
no gate came, and the game stayed paused under the reconnecting message until the user backed out (22:35:44.8Z).

Two rules:
- **A report of a silence already ended is not taken.** A report saying "no picture for A ms" that reaches the hub
  less than A ms after the last resume describes a silence that began before that resume (a new one would need A ms
  after it). It is held for [HOLD_S]: dropped if the client shows pictures meanwhile, taken (the pause, as today) if
  it does not.
- **A client-reported pause whose client is plainly showing pictures again leaves by itself:** [SHOWING_HEARTBEATS]
  heartbeats in a row received after the pause began, each newer than the last (held heartbeats arrive late and out
  of order: ignored), each with the frames shown rising and the picture age under [SHOWING_AGE_MS]. The game resumes
  as the ready gate resumes it, one `resumed` row with `via: client_showing`.
Rows: `client_pause_exit_config`, `client_report_held` / `client_report_dropped` / `client_report_taken_late`, and
`resumed` with `via: client_showing`.
"""
from __future__ import annotations

import time
from typing import Any, Mapping

FLAG_ENV = "PRIVYHUB_CLIENT_PAUSE_EXIT"
SHOWING_AGE_MS = 250        # 12-03 after the return: 43, 2, 22, 2, 4 ms; during the silence 2,033-36,881 ms
SHOWING_HEARTBEATS = 2      # two in a row (heartbeats every 2 s): the client has been showing pictures for 2-4 s
HEARTBEAT_FRESH_S = 3.0     # the newest showing heartbeat must be this young at the exit
HOLD_S = 3.0                # a held report waits this long for a showing heartbeat (one heartbeat interval + 1 s)
PAUSED = "PAUSED_RECOVERING"
PLAYING = "PLAYING"


def parse(raw: Any) -> tuple[bool, str | None]:
    v = ("" if raw is None else str(raw)).strip()
    if not v:
        return False, None
    if v == "1":
        return True, None
    return False, f"unknown value (only 1): {v[:20]!r}"


class ClientPauseExit:
    def __init__(self) -> None:
        self.last_resume_at: float | None = None
        self.held: tuple[str, float, float] | None = None   # (reason, age_ms, received at)
        self.taken_trigger: str | None = None                # the trigger of the client pause this module let in
        self.max_elapsed = -1                                # the newest heartbeat's own clock (elapsed_ms)
        self.prev_frames: int | None = None
        self.streak = 0
        self.streak_since_pause = 0
        self.last_showing_at: float | None = None
        self.counts = {"held": 0, "dropped": 0, "taken_late": 0, "exits": 0}

    # --- hooks from the recovery ---------------------------------------------------------------------------------
    def note_resumed(self, now: float) -> None:
        self.last_resume_at = now

    def take_report(self, rec: Any, reason: str, age_ms: float, now: float) -> bool:
        """True = the report pauses the game as today; False = held (a silence already ended)."""
        if self.last_resume_at is not None and age_ms > 0 and (now - self.last_resume_at) * 1000.0 < age_ms:
            self.held = (reason, float(age_ms), now)
            self.counts["held"] += 1
            rec._log("client_report_held", reason=reason, age_ms=round(float(age_ms), 1),
                     since_resume_ms=int((now - self.last_resume_at) * 1000.0))
            return False
        self.taken_trigger = f"client_{reason or 'desync'}"
        self.streak_since_pause = 0
        return True

    def note_heartbeat(self, record: Mapping[str, Any], now: float) -> None:
        try:
            elapsed = int(record.get("elapsed_ms", -1))
            frames = int(record.get("rendered_frames", -1))
            age = int(record.get("last_output_age_ms", -1))
        except (TypeError, ValueError):
            return
        if elapsed < 0 or frames < 0:
            return
        if elapsed <= self.max_elapsed:
            if elapsed < self.max_elapsed - 60_000:   # a new stream's clock (a new session): start again
                self.max_elapsed = -1; self.prev_frames = None; self.streak = 0
            else:
                return   # held and late, or out of order: says nothing about now
        self.max_elapsed = elapsed
        showing = self.prev_frames is not None and frames > self.prev_frames and 0 <= age < SHOWING_AGE_MS
        self.prev_frames = frames
        if showing:
            self.streak += 1
            self.streak_since_pause += 1
            self.last_showing_at = now
        else:
            self.streak = 0
            self.streak_since_pause = 0

    def tick(self, rec: Any, now: float) -> bool:
        """At the recovery's tick (every 250 ms). True when this changed the state."""
        if self.held is not None:
            reason, age_ms, at = self.held
            if self.last_showing_at is not None and self.last_showing_at > at:
                self.held = None
                self.counts["dropped"] += 1
                rec._log("client_report_dropped", reason=reason, age_ms=round(age_ms, 1),
                         held_ms=int((now - at) * 1000.0), why="client_showing")
            elif now - at >= HOLD_S:
                self.held = None
                self.counts["taken_late"] += 1
                rec._log("client_report_taken_late", reason=reason, age_ms=round(age_ms, 1),
                         held_ms=int((now - at) * 1000.0))
                self.taken_trigger = f"client_{reason or 'desync'}"
                self.streak_since_pause = 0
                rec._enter_recovery(trigger=self.taken_trigger, age_ms=age_ms)
                return True
        with rec._lock:
            if rec._state != PAUSED or self.taken_trigger is None or rec._last_desync_reason != self.taken_trigger:
                return False
        if self.streak_since_pause < SHOWING_HEARTBEATS:
            return False
        if self.last_showing_at is None or now - self.last_showing_at > HEARTBEAT_FRESH_S:
            return False
        return self._exit(rec, now)

    def _exit(self, rec: Any, now: float) -> bool:
        try:
            rec._resume_game()
        except Exception as exc:  # the pause stays (the gate or v2 still own it)
            rec._log("client_showing_resume_failed", resume_error=f"{type(exc).__name__}: {exc}")
            self.streak_since_pause = 0
            return False
        with rec._lock:
            if rec._state != PAUSED:
                return False
            recovering_ms = int((time.monotonic() - rec._state_since) * 1000.0)
            rec._state = PLAYING
            rec._state_since = time.monotonic()
            try:
                from games.link_drop_recovery import RESTART_BACKOFF_MS
                rec._restart_backoff_ms = RESTART_BACKOFF_MS
            except Exception:
                pass
            rec._last_restart_at = None
            rec._client_present_since = time.monotonic()
            self.counts["exits"] += 1
            self.taken_trigger = None
            rec._log("resumed", from_state=PAUSED, recovering_ms=recovering_ms, restarts=rec._restarts,
                     via="client_showing", showing_heartbeats=self.streak_since_pause)
        return True


def wire(recovery: Any, environ: Mapping[str, str]) -> ClientPauseExit | None:
    """The plugin's one call: parse, one config row, the hook on the recovery."""
    on, why = parse(environ.get(FLAG_ENV))
    if not on:
        if why:
            recovery._log("client_pause_exit_config", ignored=True, reason=why)
        return None
    cpe = ClientPauseExit()
    recovery._client_pause_exit = cpe
    recovery._log("client_pause_exit_config", ignored=False, showing_age_ms=SHOWING_AGE_MS,
                  showing_heartbeats=SHOWING_HEARTBEATS, hold_ms=int(HOLD_S * 1000))
    return cpe
