"""B431 (queue DO, under PRIVYHUB_MOVIE_MOVE, the line queue DM's row menu runs under): a game ended from another
device's row closes cleanly on the device that was playing it.

Before (12-08 20:25:02Z): a row's End from a handheld ended the session one millisecond after the call; the TV box,
told nothing, saw its stream die and drew "Reconnecting" for about 54 s, as for a lost link.

Now, for a row's End (`stop` with `row=1` from a device that does not play the game):

- **asked**: the row's End reached the hub (`remote_end` row `asked`: who asked, by class and shown name; the save's
  slot when the END box's Save came first, `saved=N` on the call);
- **told**: the playing device is told on the channel it already listens to while it plays — the stream screen's own
  `cast-status` read (every 1 s on a hub with the switch, B346; on its stream's quiet spell at once, B365). The notice
  is the existing kind `ended` (the stream screen closes on it at once and enters no link recovery, B375 / B378),
  words "Game ended from <name>" (and "Saved to slot N"). Why this channel: it is the only one the app reads while
  playing that already closes the screen; the heartbeat's answer is not read by the app, and the stream has no end
  word of its own;
- **acknowledged**: the device's next read says `ack=<request>` as it starts its close. The hub holds the stop until
  then, or [HOLD_S], whichever is first (`timed_out`);
- **ended**: the plugin's ordinary stop (the owner cleared, the recovery's session ended before the stop, the
  emulator's stop, the stream's end) — never a hold or a recovery save;
- **shown**: the device that asked is answered "Ended on <name>" (and the save's word) in `ended_text`.

A device that has never said `re=1` on its read (an older build: it cannot be told) is ended as today: no notice, no
wait (`remote_end` row `told: older_build`). Absent line: this module is never built (the Switch holds None).
"""
from __future__ import annotations

import secrets
import threading
import time
from dataclasses import dataclass
from typing import Any, Callable, Mapping

HOLD_S = 1.5            # the stop waits at most this long for the playing device's acknowledgement
CAPABLE_FRESH_S = 10.0  # a device's `re=1` read counts this long (the stream screen reads every 1-2 s)
WORDS_KEEP_S = 30.0     # the asker's words wait this long for the plugin's stop to take them

TOLD_WORDS = "Game ended from {name}"
ASKER_WORDS = "Ended on {name}"
SAVED_WORDS = "Saved to slot {slot}"


def saved_slot(raw: str) -> int | None:
    """The END box's Save came first: `saved=N` (1-99); anything else: no save said."""
    try:
        n = int((raw or "").strip())
    except ValueError:
        return None
    return n if 1 <= n <= 99 else None


def with_save(words: str, slot: int | None) -> str:
    return words if slot is None else f"{words}. {SAVED_WORDS.format(slot=slot)}"


@dataclass
class _End:
    request: str
    holder: str
    holder_name: str
    holder_cls: str
    asker: str
    asker_name: str
    saved: int | None
    at: float
    state: str = "asked"            # asked -> told -> acknowledged | timed_out -> ended
    told_at: float | None = None
    ack_at: float | None = None


class RemoteEnd:
    def __init__(self, broker: Any, row: Callable[..., None], clock: Callable[[], float] = time.monotonic,
                 hold_s: float = HOLD_S) -> None:
        self.b = broker
        self._row = row
        self._clock = clock
        self.hold_s = hold_s
        self._cond = threading.Condition()
        self.capable: dict[str, float] = {}       # client id -> the clock of its last `re=1` read
        self.pending: dict[str, _End] = {}        # holder's client id -> its end being told
        self.words: dict[str, tuple[str, float]] = {}   # asker's client id -> its answer's words
        # the wait; a test hands in its own (the playing device's read and ack inside it)
        self.wait: Callable[[threading.Condition, float], None] = lambda cond, s: cond.wait(s)

    # ---- the playing device's read ---------------------------------------------------------------------------------

    def note_status(self, caller: Any, query: Mapping[str, list[str]]) -> None:
        """A `cast-status` read. `re=1`: this build is told and closes (capable). `ack=<request>`: it has the notice
        and is closing. The first read after the notice is set is the one that carries it (told)."""
        cid = getattr(caller, "client_id", "") or ""
        if not cid:
            return
        q = lambda k: ((query.get(k) or [""])[0] or "").strip()   # noqa: E731
        if q("re") != "1":
            return
        with self._cond:
            self.capable[cid] = self._clock()
            end = self.pending.get(cid)
            if end is None:
                return
            ack = q("ack")
            if ack and ack == end.request and end.state in ("asked", "told"):
                if end.state == "asked":
                    self._told(end)
                end.state = "acknowledged"
                end.ack_at = self._clock()
                self._row_end("acknowledged", end, after_ms=self._ms(end.ack_at - end.at))
                self._cond.notify_all()
            elif not ack and end.state == "asked":
                self._told(end)

    def _told(self, end: _End) -> None:
        end.state = "told"
        end.told_at = self._clock()
        self._row_end("told", end, via="stream_watch", after_ms=self._ms(end.told_at - end.at))

    # ---- the row's End ---------------------------------------------------------------------------------------------

    def end(self, caller: Any, saved_raw: str = "") -> _End | None:
        """Before the plugin's stop: tell the playing device and hold up to [hold_s] for its acknowledgement.
        None = nobody to tell (no owner, the caller owns it); an older build is answered as today (no wait)."""
        with self.b._lock:
            owner = self.b.owner
            if owner is None or owner.client_id == getattr(caller, "client_id", ""):
                return None
            holder, holder_name, holder_cls = owner.client_id, owner.name or "the other device", owner.cls
        slot = saved_slot(saved_raw)
        asker_name = getattr(caller, "name", "") or "another device"
        e = _End(secrets.token_hex(6), holder, holder_name, holder_cls, caller.client_id, asker_name, slot,
                 self._clock())
        self.words[caller.client_id] = (with_save(ASKER_WORDS.format(name=holder_name), slot), self._clock())
        self._row_end("asked", e, from_class=self._cls(caller.client_id), from_name=asker_name, saved=slot)
        with self._cond:
            seen = self.capable.get(holder)
            fresh = seen is not None and self._clock() - seen <= CAPABLE_FRESH_S
        if not fresh:
            self._row_end("timed_out", e, told="older_build", after_ms=0)
            e.state = "timed_out"
            return e
        with self._cond:
            self.pending[holder] = e
        with self.b._lock:
            self.b._notice(holder, "ended", with_save(TOLD_WORDS.format(name=asker_name), slot), request=e.request)
        with self._cond:
            deadline = self._clock() + self.hold_s
            while e.state != "acknowledged":
                left = deadline - self._clock()
                if left <= 0:
                    break
                self.wait(self._cond, left)
            if e.state != "acknowledged":
                e.state = "timed_out"
                self._row_end("timed_out", e, told="told" if e.told_at is not None else "not_read",
                              after_ms=self._ms(self._clock() - e.at))
            self.pending.pop(holder, None)
        return e

    def take_words(self, caller: Any) -> str | None:
        """The plugin's stop, after it ended the game: the asker's words (once), and the `ended` row."""
        cid = getattr(caller, "client_id", "") or ""
        got = self.words.pop(cid, None)
        if got is None or self._clock() - got[1] > WORDS_KEEP_S:
            return None
        self._row("remote_end", step="ended", after_ms=self._ms(self._clock() - got[1]))
        return got[0]

    # ---- rows ------------------------------------------------------------------------------------------------------

    def _cls(self, cid: str) -> str:
        try:
            return self.b._cls(cid)
        except Exception:
            return "unknown"

    @staticmethod
    def _ms(s: float) -> int:
        return int(round(max(0.0, s) * 1000))

    def _row_end(self, step: str, e: _End, **fields: Any) -> None:
        try:
            self._row("remote_end", step=step, request=e.request, to_class=e.holder_cls, to_name=e.holder_name,
                      **fields)
        except Exception:
            pass
