"""B346 (queue CX): switch a running game between any paired devices; only the owner ends, stops, saves or loads it.

Behind `PRIVYHUB_SWITCH=1`, read only with `PRIVYHUB_CAST=1` (the games plugin imports this module only when both are
set). **Absent = tonight's hub byte for byte**: nothing imported, no call changed, no status key added.

- **Switch here.** A paired device that does not own the running game pulls it to itself (`cast-switch`): one press,
  no question. The hub pauses and keeps the game exactly as a move does (`_cast_pause_keep_and_stop`: the hub's own
  recovery save, never a user slot), the owner's stream ends and its notice says "Moved to <name>", and a move to the
  caller is opened already picked up. The caller then launches the same title (B336's join), starts its stream, and
  `native-stream-ready` resumes the game and makes it the owner. No picture inside `cast.MOVE_S`: the move fails as a
  move fails — the game stays paused, still the first device's, which is told, with RESUME.
- **Owner-only calls.** While a game has an owner, these calls from any other device are refused in words (nothing
  sent to the emulator): `OWNER_ONLY`. The stream's own reports from another device (`SILENT_FROM_OTHERS`: heartbeat,
  desync, ready) are ignored with a row — a non-owner's report must never pause or resume the owner's game. The
  device a move or switch is going to is the owner's stand-in for these (its stream starts before it owns the game).
  The stream's start / stop stay with B332's guard; a launch stays with B332's question.
- **Targets with reasons.** `cast-targets?all=1`: every paired device the hub has seen, any class — those that can
  take a game, and the others with the reason in words: not open, its setting off, playing a game.
- **B372 (queue DC): a cast-only device is a target.** A device whose app knows casts but not the switch (its polls
  do not say `sw=1`) takes Play on and Move to as on 12-04: it is listed among the targets (`switch: 0`; a
  switch-aware one `switch: 1`). Before, it was listed only as "its PrivyHub needs updating", and the switch-aware
  phone, which asks only this list, could not cast to the TV box. "Needs updating" is now said only where the switch
  itself is needed: Switch here pressed on a device whose last poll did not say `sw=1` is refused in words, nothing
  paused. A fix of this kept line's own fault, in its own code: it takes effect at the companion's next restart.
- **Rows.** `switch` rows in the recovery log: classes and the names their users gave the devices; never an address,
  title or game id.
"""

from __future__ import annotations

import os
import secrets
import threading
import time
from typing import Any, Callable, Mapping

import cast as _cast

FLAG_ENV = "PRIVYHUB_SWITCH"
SWITCH_V = 1

# Calls that end, stop, save, load or change another device's game (B345.1: `stop` from the tablet ended the phone's)
OWNER_ONLY = frozenset({
    "stop",                         # END (Don't Save) and every end
    "save-state", "load-state",     # SAVE / LOAD (and END's Save, which is a save then a stop)
    "disc-swap",                    # the disc
    "player-mode", "ps1-multitap",  # the session's ports
    "native-stream-relaunch-ports",
    "party-minigame-start", "party-minigame-go", "party-minigame-end", "party-minigame-only",
    "h7-start", "h7-stop",          # the party tools
    "c3-recovery-restart",          # a stream restart by hand
    "recovery-resume", "recovery-copy", "recovery-discard",   # each ends whatever game runs first (_end_live_session)
})
# The stream's own reports: from a device that neither owns the game nor is receiving it, ignored (a row)
SILENT_FROM_OTHERS = frozenset({"native-stream-heartbeat", "native-stream-desync", "native-stream-ready"})

# B372: said only where the switch itself is needed (Switch here into a device whose app knows casts, not the switch)
NEEDS_UPDATE_WORDS = ("This device's PrivyHub needs updating to use Switch here. "
                      "Play on and Move to still work with it.")

# B390 (queue DF): Switch here that would pull a game from a device whose polls do not say `sw=1` (its app knows casts,
# not the switch): refused at once, before anything is paused (12-06: three pulls from the TV box failed, each held
# "busy" to its 45-s bound). A fault of this kept line, fixed in its own code: effective at the companion's next restart.
HOLDER_NEEDS_UPDATE_WORDS = ("{name}'s PrivyHub needs updating before its game can be switched here. "
                             "End the game there, or use Move to on {name}.")

REASON_WORDS = {
    "not_open": "{name} — open PrivyHub on it",
    "setting_off": "{name} — Let other devices start games here is off",
    "needs_update": "{name} — its PrivyHub needs updating",
    "playing": "{name} — playing a game",
}


def parse(environ: Mapping[str, str] | None = None) -> tuple[bool, str | None]:
    env = os.environ if environ is None else environ
    v = (env.get(FLAG_ENV) or "").strip()
    if not v:
        return False, None
    if v == "1":
        return True, None
    return False, f"unknown value (only 1): {v[:20]!r}"


def enabled(environ: Mapping[str, str] | None = None) -> bool:
    env = os.environ if environ is None else environ
    return _cast.enabled(env) and parse(env)[0]


# B352 (queue CY): a join that cannot start (its stream screen's socket taken, say) answers its move "failed"; with
# `PRIVYHUB_SWITCH_FAIL_FAST=1` the first device is told at once as at the 45-s bound ("… didn't start it. The game is
# paused here." with RESUME), not 45 s later. Absent = tonight's hub byte for byte: `cast-answer` goes on to the cast
# plugin's own answer, which closes the move "failed" and tells nobody. Read only with PRIVYHUB_SWITCH on.
FAIL_FAST_ENV = "PRIVYHUB_SWITCH_FAIL_FAST"


def fail_fast_enabled(environ: Mapping[str, str] | None = None) -> bool:
    env = os.environ if environ is None else environ
    return (env.get(FAIL_FAST_ENV) or "").strip() == "1"


# B356 (queue CZ): a switch in flight. With `PRIVYHUB_SWITCH_INFLIGHT=1`, from a move's or a switch's start until the
# second device's picture (or the give-back) the hub says so: the status carries `cast.switch.moving` (to / from /
# here: away | coming | busy) and, for the first device, owned_here false and the other's name at once; the first
# device's stream start is refused (`stream_not_owner`), its stop and reports ignored; one join per switch (a second
# launch of the same request refused in words); Don't Save on a game whose kept save is still there drops it in the
# same step. Absent = tonight's hub byte for byte. Read only with PRIVYHUB_SWITCH on.
INFLIGHT_ENV = "PRIVYHUB_SWITCH_INFLIGHT"
# B357 (queue CZ), each alone: the kept save beside the switch, outside the broker's lock (the first device told and the
# join begun while it runs; the game never resumed before it ends; a failed save gives the game back with words) ...
SAVE_ASIDE_ENV = "PRIVYHUB_SWITCH_SAVE_ASIDE"
# ... and the switch's own answer carries the join (no second call from the app; the app only when the status says so)
ONE_CALL_ENV = "PRIVYHUB_SWITCH_ONE_CALL"
SAVE_WAIT_S = 20.0          # a ready waits at most this long for the kept save beside it (then the game goes back)
JOINED_WORDS = ("This device has already joined this switch. If the game doesn't show here, "
                "it goes back to {from_name} with RESUME.")
KEEP_FAILED_WORDS = "The hub couldn't keep the game to switch it. The game is paused here."
MOVING_WORDS = "It's moving to {to_name}."   # B359: the first device's Switch here during its own switch away


# B429 (queue DM, PRIVYHUB_MOVIE_MOVE=1): the calls a row's menu sends from a device that is not playing the game
# (its Save, Load and End reach the game where it plays). The call says `row=1`; absent line or no `row=1`: the owner
# rule as before.
ROW_MENU_ENV = "PRIVYHUB_MOVIE_MOVE"
ROW_MENU_CALLS = frozenset({"save-state", "load-state", "stop"})


def _line(environ: Mapping[str, str] | None, name: str) -> bool:
    env = os.environ if environ is None else environ
    return (env.get(name) or "").strip() == "1"


def _remote_end_for(broker: Any, log: Callable[..., None]) -> Any:
    import remote_end as _remote_end     # noqa: PLC0415  (B431: imported only under the line)
    return _remote_end.RemoteEnd(broker, log)


def inflight_enabled(environ: Mapping[str, str] | None = None) -> bool:
    return _line(environ, INFLIGHT_ENV)


def save_aside_enabled(environ: Mapping[str, str] | None = None) -> bool:
    return _line(environ, SAVE_ASIDE_ENV)


def one_call_enabled(environ: Mapping[str, str] | None = None) -> bool:
    return _line(environ, ONE_CALL_ENV)


WARM_ENV = "PRIVYHUB_SWITCH_WARM"    # B362 (switch_warm.py; imported only with this line and SAVE_ASIDE)


def _warm_line(environ: Mapping[str, str] | None = None) -> bool:
    return _line(environ, WARM_ENV)


class _Aside:
    """B357: one switch's kept save running beside it."""

    def __init__(self, status: dict[str, Any] | None) -> None:
        self.done = threading.Event()
        self.ok = False
        self.status = status or {}
        self.ms: int | None = None


class Switch:
    def __init__(self, broker: Any, log: Callable[..., None], environ: Mapping[str, str] | None = None) -> None:
        self.b = broker
        self._log = log
        self.capable: set[str] = set()      # devices whose polls said sw=1 (their app knows the switch)
        self.fail_fast = fail_fast_enabled(environ)   # B352 (absent: False, tonight's hub)
        self.inflight = inflight_enabled(environ)     # B356 (absent: False, tonight's hub)
        self.save_aside = save_aside_enabled(environ)   # B357 (absent: False)
        self.one_call = one_call_enabled(environ)       # B357 (absent: False)
        self.row_menu = _line(environ, ROW_MENU_ENV)    # B429 (absent: False, the owner rule as before)
        # B431 (queue DO, the same line): a row's End tells the playing device first (absent line: None, never built)
        self.remote_end = _remote_end_for(broker, log) if self.row_menu else None
        self.joined: set[str] = set()                 # B356: the requests already joined (one join per switch)
        self.kept: dict[str, Any] = {}                # B356: moves whose kept save may still be on disk
        self.switches: set[str] = set()               # B356: the requests a Switch here opened (not a move's)
        self.aside: dict[str, _Aside] = {}            # B357: a kept save running beside its switch
        # B389 (under SAVE_ASIDE): the switches whose kept save is in its own place (never the recovery index), and
        # that place's own discard (the games plugin hands it in with each call; unread without SAVE_ASIDE)
        self.aside_ids: set[str] = set()
        self._discard_aside: Callable[[], Any] | None = None
        self.pause_parts: dict[str, Any] = {}          # B360: the pause's parts (the games plugin fills them)
        self.join_parts: dict[str, Any] = {}           # B361: the join's parts (the games plugin fills them)
        # B362: the stream kept warm across a switch — PRIVYHUB_SWITCH_WARM=1, used only with SAVE_ASIDE (its pause)
        self.warm = None
        if self.save_aside and _warm_line(environ):
            import switch_warm as _switch_warm
            self.warm = _switch_warm.Warm(log)

    # ---- helpers -------------------------------------------------------------------------------------------------

    def _row(self, step: str, **fields: Any) -> None:
        try:
            self._log("switch", step=step, **fields)
        except Exception:
            pass

    def _receiving(self, client_id: str) -> bool:
        """The device a move / switch is going to (its stream starts before it owns the game)."""
        return bool(client_id) and self.b._pending_for(client_id, "move") is not None

    def status_field(self, cast_field: dict[str, Any] | None = None) -> dict[str, Any]:
        # B352: `fail_fast` only with its line: the app answers a failed join "failed" only then (on tonight's hub
        # that answer would close the move early and the 45-s bound would never tell the first device)
        out: dict[str, Any] = {"v": SWITCH_V, "fail_fast": 1} if self.fail_fast else {"v": SWITCH_V}
        # B356 / B357: each key only with its own line (absent: tonight's field, and `cast_field` untouched)
        if self.inflight:
            out["inflight"] = 1
            self._moving_into(out, cast_field)
        if self.save_aside:
            out["save_aside"] = 1
        if self.one_call:
            out["one_call"] = 1
        if self.warm is not None:                               # B362: only with its line (and SAVE_ASIDE)
            out["warm"] = 1
        return out

    # ---- B356: a switch in flight ----------------------------------------------------------------------------------

    def _open_move(self) -> Any:
        for req in self.b._requests.values():
            if req.kind == "move" and req.closed_at is None:
                return req
        return None

    def _moving_into(self, out: dict[str, Any], cast_field: dict[str, Any] | None) -> None:
        """`moving` for the device reading: the first device is told "not here" at once (owned_here false, the
        other's name), the second "coming", any third "busy"; nothing while no move is open."""
        caller = _cast.current_caller()
        with self.b._lock:
            self.b._expire()
            req = self._open_move()
            if req is None:
                return
            cid = caller.client_id
            here = "away" if cid and cid == req.from_id else ("coming" if cid and cid == req.to_id else "busy")
            out["moving"] = {"here": here, "to_name": req.to_name or "another device",
                             "from_name": req.from_name or "another device", "request": req.id}
            if here == "away" and cast_field is not None:
                cast_field["owned_here"] = False
                cast_field["owner_name"] = req.to_name or "another device"

    def _moving_away(self, caller: Any) -> Any:
        req = self._open_move()
        return req if req is not None and caller.client_id and req.from_id == caller.client_id else None

    def inflight_gate(self, caller: Any, action: str, query_id: str,
                      discard_kept: Callable[[], Any] | None) -> dict[str, Any] | None:
        """B356: None = go on as without the line; else the answer (a refused stream start raises its words)."""
        b = self.b
        with b._lock:
            b._expire()
            for rid in [k for k, r in self.kept.items() if r.resumed or r.state == "done"]:
                self.kept.pop(rid, None)
            if action in ("native-stream-start", "native-stream-stop") or action in SILENT_FROM_OTHERS:
                req = self._moving_away(caller)
                if req is None:
                    return None
                self._row("not_owner", call=action, moving=1, from_class=req.from_cls, from_name=req.from_name,
                          to_class=req.to_cls, to_name=req.to_name)
                if action == "native-stream-start":
                    raise RuntimeError(f"This game is playing on {req.to_name or 'another device'}. "
                                       "Choose Switch here to play it on this device.")
                name = req.to_name or "another device"
                if action == "native-stream-stop":
                    return {"ok": True, "plugin": "games", "ignored": "not_owner", "paused": False, "owner_name": name}
                return {"ok": True, "plugin": "games", "ignored": "not_owner", "owner_name": name}
            if action == "launch":
                req = b._pending_for(caller.client_id, "move") if caller.paired else None
                if req is None or req.game_id != query_id:
                    return None
                if req.id in self.joined:
                    self._row("join_refused", request=req.id, reason="joined", from_class=req.from_cls,
                              from_name=req.from_name, to_class=req.to_cls, to_name=req.to_name)
                    return {"ok": False, "plugin": "games", "refused": "joined",
                            "text": JOINED_WORDS.format(from_name=req.from_name or "the other device")}
                self.joined.add(req.id)
                return None
            if action == "stop":
                pend = [r for r in self.kept.values() if not r.resumed and r.state != "done"]
                if not pend or discard_kept is None:
                    return None
                for r in pend:
                    r.resumed = True          # its kept save is gone with the game: never offered at a next start
                self.kept.clear()
                # B389 (SAVE_ASIDE): a switch's kept save is dropped from its own place; the recovery index only for a
                # move's (as before). Without SAVE_ASIDE `aside_ids` is empty: today's one discard.
                own = [r for r in pend if r.id in self.aside_ids]
                try:
                    if own and self._discard_aside is not None:
                        self._discard_aside()
                    if len(own) < len(pend):
                        discard_kept()
                    dropped = True
                except Exception:
                    dropped = False
                self._row("kept_dropped", requests=len(pend), dropped=dropped)
                return None
        return None

    def _pickup_marked(self, out: dict[str, Any]) -> dict[str, Any]:
        """B356: a poll's pickup of a switch's own move says so (`switch: 1`): an app that did not press for it in this
        run does not join it."""
        pick = out.get("pickup") if isinstance(out, dict) else None
        if isinstance(pick, dict) and pick.get("request") in self.switches:
            pick["switch"] = 1
        return out

    # ---- the gate before the plugin's own handling ----------------------------------------------------------------

    def before_post(self, caller: Any, action: str, query: Mapping[str, list[str]],
                    live: Callable[[], dict[str, Any] | None],
                    pause_keep_and_stop: Callable[[], Any],
                    discard_kept: Callable[[], Any] | None = None,
                    pause_and_stop: Callable[[], Any] | None = None,
                    keep: Callable[[], Any] | None = None,
                    join: Callable[[Any, str], dict[str, Any]] | None = None,
                    discard_aside: Callable[[], Any] | None = None,
                    pause_keep_aside_and_stop: Callable[[], Any] | None = None) -> dict[str, Any] | None:
        """None = the plugin goes on as with PRIVYHUB_CAST alone; else the answer. `live` is read only for a switch.
        The callables after `pause_keep_and_stop` are used only under their own lines (B356 / B357; B389's
        `discard_aside` only under SAVE_ASIDE)."""
        q = lambda k: ((query.get(k) or [""])[0] or "").strip()
        if self.save_aside and discard_aside is not None:       # B389
            self._discard_aside = discard_aside
        if action == "cast-status" and self.remote_end is not None:   # B431: `re=1` / `ack=` noted; the broker answers
            self.remote_end.note_status(caller, query)
        if action == "cast-poll":
            if caller.paired:
                if q("sw") == "1":
                    self.capable.add(caller.client_id)
                else:
                    self.capable.discard(caller.client_id)
            if self.inflight:                                   # B356: the switch's own pickup marked
                return self._pickup_marked(self.b.poll(caller, q("class"), q("menu") == "1", q("takes") == "1"))
            return None
        if action == "cast-switch":
            return self.switch(caller, live(), pause_keep_and_stop, pause_and_stop=pause_and_stop, keep=keep,
                               join=join)
        # B401 (SAVE_ASIDE): a move's kept save in the switch's own place too (`<state>.switch` and its own index), so
        # neither a move nor a switch writes or removes the recovery index; its discards follow `aside_ids` as a
        # switch's do. Without SAVE_ASIDE (or the plugin's keep): today's recovery save.
        aside_move = self.save_aside and pause_keep_aside_and_stop is not None
        # B424 (SAVE_ASIDE, ONE_CALL and WARM together): a move the switch's way — the pause and the hold inside the
        # broker's lock, the kept save beside it in the switch's own place (`move_fast.py`). Else as before.
        if (action == "cast-move" and self.save_aside and self.one_call and self.warm is not None
                and pause_and_stop is not None and keep is not None):
            import move_fast as _move_fast      # noqa: PLC0415
            return _move_fast.move(self, caller, q("target"), live(), pause_and_stop, keep)
        if action == "cast-move" and (self.inflight or aside_move):   # B356: a move's kept save, kept for Don't Save
            out = self.b.move(caller, q("target"), live(),
                              pause_keep_aside_and_stop if aside_move else pause_keep_and_stop)
            if out.get("ok") and out.get("move") in self.b._requests:
                if aside_move:
                    self.aside_ids.add(out["move"])
                if self.inflight:
                    self.kept[out["move"]] = self.b._requests[out["move"]]
            return out
        # B366 (PRIVYHUB_SWITCH_INFLIGHT only): "Move it here" — a launch of the running game with take_over=1 from a
        # paired device that does not own it — is a switch: the moving word and the notice first, the warm hold, the
        # join in the same answer, the switch's rows. Before, it was the old launch path (the stream's slow stop, new
        # pads; the owner word the bar follows changed only after its 2-2.5 s). Another game: the question, as before.
        if (self.inflight and action == "launch" and q("take_over") == "1" and join is not None
                and self._takes_over(caller, q("id"), live)):
            return self.take_over(caller, live(), pause_keep_and_stop, pause_and_stop=pause_and_stop, keep=keep,
                                  join=join)
        row_ok = self.row_menu_call(caller, action, q("row"))   # B429 (absent line: False)
        if self.inflight and action in ("native-stream-start", "native-stream-stop", "launch", "stop",
                                        *SILENT_FROM_OTHERS):
            if action == "stop" and not row_ok:
                gated = self.owner_gate(caller, action)
                if gated is not None:
                    return gated
            out = self.inflight_gate(caller, action, q("id"), discard_kept)
            if out is None and action == "stop" and row_ok:
                self._remote_end_hold(caller, q("saved"))       # B431 (absent line: never, row_ok is False)
            if out is not None or action in ("native-stream-start", "native-stream-stop", "launch", "stop"):
                return out
        if action == "cast-answer" and self.fail_fast:
            return self.answer_fail_fast(caller, q("request"), q("answer"), q("text"))
        if action == "cast-targets" and q("all") == "1":
            return self.targets(caller)
        if row_ok:
            if action == "stop":
                self._remote_end_hold(caller, q("saved"))       # B431
            return None
        if action in OWNER_ONLY or action in SILENT_FROM_OTHERS:
            return self.owner_gate(caller, action)
        return None

    def row_menu_call(self, caller: Any, action: str, row: str) -> bool:
        """B429: a paired device's row menu (Save, Load, End) reaching the game where it plays; the row names it."""
        if not (self.row_menu and row == "1" and action in ROW_MENU_CALLS and getattr(caller, "paired", False)):
            return False
        with self.b._lock:
            owner = self.b.owner
            if owner is None or owner.client_id == caller.client_id:
                return False
            self._row("row_menu_call", call=action, from_class=self.b._cls(caller.client_id),
                      from_name=caller.name, to_class=owner.cls, to_name=owner.name)
        return True

    def _remote_end_hold(self, caller: Any, saved: str) -> None:
        """B431: a row's End: the playing device told and its acknowledgement waited for (at most 1.5 s), then the
        plugin's ordinary stop. A failure here never blocks the End."""
        if self.remote_end is None:
            return
        try:
            self.remote_end.end(caller, saved)
        except Exception as exc:
            self._row("remote_end_error", error=type(exc).__name__)

    def remote_end_words(self, caller: Any) -> str | None:
        """B431: after the plugin's stop, the asker's words ("Ended on <name>"), once; None without the line."""
        return self.remote_end.take_words(caller) if self.remote_end is not None else None

    def owner_gate(self, caller: Any, action: str) -> dict[str, Any] | None:
        with self.b._lock:
            self.b._expire()
            owner = self.b.owner
            if owner is None or owner.client_id == caller.client_id:
                return None
            if action in SILENT_FROM_OTHERS and self._receiving(caller.client_id):
                return None
            name = owner.name or "another device"
            self._row("not_owner", call=action, from_class=self.b._cls(caller.client_id), from_name=caller.name,
                      to_class=owner.cls, to_name=owner.name)
            if action in SILENT_FROM_OTHERS:
                return {"ok": True, "plugin": "games", "ignored": "not_owner"}
            return {"ok": False, "plugin": "games", "refused": "not_owner", "owner_name": name,
                    "text": f"This game is playing on {name}. Choose Switch here to play it on this device."}

    # ---- Switch here ------------------------------------------------------------------------------------------------

    def switch(self, caller: Any, live: dict[str, Any] | None,
               pause_keep_and_stop: Callable[[], Any],
               pause_and_stop: Callable[[], Any] | None = None,
               keep: Callable[[], Any] | None = None,
               join: Callable[[Any, str], dict[str, Any]] | None = None) -> dict[str, Any]:
        t_in = time.monotonic()
        out = self._switch(caller, live, pause_keep_and_stop, pause_and_stop, keep, t_in)
        # B357: the switch's answer carries the join (PRIVYHUB_SWITCH_ONE_CALL=1), outside the broker's lock
        if self.one_call and join is not None and out.get("ok") and out.get("move"):
            rid = str(out["move"])
            t0 = time.monotonic()
            try:
                joined = join(caller, str(out.get("game_id") or ""))
                with self.b._lock:
                    self.joined.add(rid)
                out = dict(out)
                out["join"] = joined
                parts, self.join_parts = self.join_parts, {}     # B361: each part of the join
                self._row("switch_one_call", request=rid, ok=True, ms=int((time.monotonic() - t0) * 1000), **parts)
            except Exception as exc:
                out = dict(out)
                out["join_error"] = str(exc)[:200]
                self._row("switch_one_call", request=rid, ok=False, ms=int((time.monotonic() - t0) * 1000))
        return out

    # ---- B366: the take-over of the same game is a switch --------------------------------------------------------

    def _takes_over(self, caller: Any, game_id: str, live: Callable[[], dict[str, Any] | None]) -> bool:
        """The same game, running, owned by another device, and no move already going to the caller (a move's own
        launch is its join, B336)."""
        if not caller.paired or not game_id:
            return False
        with self.b._lock:
            self.b._expire()
            owner = self.b.owner
            if owner is None or owner.client_id == caller.client_id:
                return False
            if self.b._pending_for(caller.client_id, "move") is not None:
                return False
        cur = live() or {}
        return str(cur.get("game_id") or "") == game_id

    def take_over(self, caller: Any, live: dict[str, Any] | None,
                  pause_keep_and_stop: Callable[[], Any],
                  pause_and_stop: Callable[[], Any] | None = None,
                  keep: Callable[[], Any] | None = None,
                  join: Callable[[Any, str], dict[str, Any]] | None = None) -> dict[str, Any]:
        """The launch's answer: the switch, then the join (always in this call: it is the launch's answer). A join
        that fails gives the game back to the first device at once, with words and RESUME."""
        t_in = time.monotonic()
        out = self._switch(caller, live, pause_keep_and_stop, pause_and_stop, keep, t_in, by="take_over")
        if not out.get("ok") or not out.get("move") or join is None:
            return out
        rid = str(out["move"])
        t0 = time.monotonic()
        try:
            joined = join(caller, str(out.get("game_id") or ""))
        except Exception as exc:
            self._row("switch_one_call", request=rid, ok=False, by="take_over",
                      ms=int((time.monotonic() - t0) * 1000))
            with self.b._lock:
                req = self.b._requests.get(rid)
                if req is not None and req.closed_at is None:
                    words = f"{req.to_name or 'The other device'} didn't start it. The game is paused here."
                    self.b._close(req, "failed", words)
                    self.b._notice(req.from_id, "move_failed", words, req.id, resume=True)
            raise RuntimeError(str(exc)) from exc
        with self.b._lock:
            self.joined.add(rid)
        parts, self.join_parts = self.join_parts, {}
        self._row("switch_one_call", request=rid, ok=True, by="take_over",
                  ms=int((time.monotonic() - t0) * 1000), **parts)
        answer = dict(joined)
        answer.update({"switch": rid, "move": rid, "take_over": "switch"})
        return answer

    def _switch(self, caller: Any, live: dict[str, Any] | None,
                pause_keep_and_stop: Callable[[], Any],
                pause_and_stop: Callable[[], Any] | None,
                keep: Callable[[], Any] | None, t_in: float | None = None,
                by: str | None = None) -> dict[str, Any]:
        b = self.b
        with b._lock:
            if not caller.paired:
                self._row("switch_refused", reason="unpaired", from_class="unpaired")
                return b._unpaired()
            b._expire()
            owner = b.owner
            base = dict(from_class=owner.cls if owner else "unknown", from_name=owner.name if owner else "",
                        to_class=b._cls(caller.client_id), to_name=caller.name)
            if by:                                               # B366: a take-over's rows say so
                base["by"] = by

            def refuse(reason: str, text: str) -> dict[str, Any]:
                self._row("switch_refused", reason=reason, **base)
                return {"ok": False, "plugin": "games", "refused": reason, "text": text}

            if not live or not live.get("game_id") or owner is None:
                return refuse("no_game", "There's no game running to switch to this device.")
            # B372: the switch itself needs the app's half: a device whose last poll did not say sw=1 is refused in
            # words, nothing paused (a device the hub has not seen poll since its start is let through, as before)
            if caller.client_id in b._seen and caller.client_id not in self.capable:
                return refuse("needs_update", NEEDS_UPDATE_WORDS)
            # B359 (PRIVYHUB_SWITCH_INFLIGHT only): the first device's own game is going away; the hub still holds it
            # as the owner until the other's picture, so before this it answered "owned_here" and the app opened a
            # stream (the fast proof's 5). It answers with the moving words instead (absent: today's order)
            away = self._moving_away(caller) if self.inflight else None
            if away is not None:
                return refuse("moving", MOVING_WORDS.format(to_name=away.to_name or "another device"))
            if owner.client_id == caller.client_id:
                return refuse("owned_here", "This game is already playing here.")
            # B390: the device holding the game must know the switch too (its own close on the "moved" notice and its
            # stop); one whose last poll did not say sw=1 is refused here, nothing paused (a device the hub has not
            # seen poll since its start is let through, as the caller's own check above)
            if owner.client_id in b._seen and owner.client_id not in self.capable:
                name = (owner.name or "").strip() or "The other device"
                return refuse("holder_needs_update", HOLDER_NEEDS_UPDATE_WORDS.format(name=name))
            busy = next((r for r in b._requests.values() if r.kind == "move" and r.closed_at is None), None)
            if busy is not None:
                return refuse("busy", f"The game is moving to {busy.to_name or 'another device'}. "
                                      "Try again in a moment.")
            aside = self.save_aside and pause_and_stop is not None and keep is not None   # B357
            if aside:
                # B360: the notice first — the first device's screen closes on it — then the pause and the stream's
                # stop, outside the broker's lock (below). Before, they ran here under the lock and the notice waited
                # for them: 0.9-1.4 s, and 2.6-2.8 s when the old sound's capture ran out its 2-s stop wait (B153's
                # cause: `native_session_io.py` `_stop_linux_locked`, `_kill_process` → SIGTERM, wait 2 s, SIGKILL)
                req = self._open_request(caller, owner, live)
                self.aside_ids.add(req.id)                           # B389: its kept save in its own place
                b._notice(owner.client_id, "moved", f"Moved to {caller.label()}", req.id)
                self._row("switch_started", request=req.id, kept="aside", told="first",
                          told_ms=int((time.monotonic() - t_in) * 1000) if t_in is not None else None, **base)
                if self.inflight:                                    # B356
                    self.switches.add(req.id)
                    self.kept[req.id] = req
            else:
                try:
                    kept = pause_keep_and_stop()
                except Exception as exc:
                    self._row("switch_refused", reason="pause_failed", **base)
                    return {"ok": False, "plugin": "games", "refused": "pause_failed",
                            "text": f"The hub couldn't pause the game to switch it. It's still on {owner.name}.",
                            "detail": str(exc)[:200]}
                req = self._open_request(caller, owner, live)
                b._notice(owner.client_id, "moved", f"Moved to {caller.label()}", req.id)
                self._row("switch_started", request=req.id, kept=bool(kept), **base)
                if self.inflight:                                    # B356
                    self.switches.add(req.id)
                    if kept:
                        self.kept[req.id] = req
                return self._answer(req)
        # B360: the pause and the first device's stream down, the broker's lock not held (polls and the notice answered
        # meanwhile); a failed pause gives the game back to the first device with words, as before it refused
        t0 = time.monotonic()
        try:
            kept = pause_and_stop()
        except Exception as exc:
            words = f"The hub couldn't pause the game to switch it. It's still on {owner.name}."
            with b._lock:
                if req.closed_at is None:
                    b._close(req, "failed", words)
                    b._notice(req.from_id, "move_failed", words, req.id, resume=True)
                self.kept.pop(req.id, None)
            self._row("switch_refused", reason="pause_failed", request=req.id, **base)
            return {"ok": False, "plugin": "games", "refused": "pause_failed", "text": words,
                    "detail": str(exc)[:200]}
        parts, self.pause_parts = self.pause_parts, {}
        self._row("switch_paused", request=req.id, ms=int((time.monotonic() - t0) * 1000), **parts)
        self._keep_aside(req, keep, kept if isinstance(kept, dict) else None)
        return self._answer(req)

    def _open_request(self, caller: Any, owner: Any, live: dict[str, Any]) -> Any:
        """The switch's move, opened already picked up (the caller is the one asking). Under the broker's lock."""
        b = self.b
        req = _cast._Request(secrets.token_hex(6), "move", owner.client_id, owner.name, owner.cls,
                             caller.client_id, caller.name, b._cls(caller.client_id), str(live.get("game_id")),
                             str(live.get("title") or "the game"), b._clock())
        req.state = "picked"
        req.picked_at = b._clock()
        b._requests[req.id] = req
        return req

    @staticmethod
    def _answer(req: Any) -> dict[str, Any]:
        return {"ok": True, "plugin": "games", "switch": req.id, "move": req.id, "state": "picked",
                "game_id": req.game_id, "title": req.title, "bound_s": _cast.MOVE_S,
                "text": f"Switching {req.title} here…"}

    # ---- B357: the kept save beside the switch ----------------------------------------------------------------------

    def _keep_aside(self, req: Any, keep: Callable[[], Any], status: dict[str, Any] | None) -> None:
        """Runs the kept save on its own thread (the broker's lock not held: polls answered meanwhile). A save that
        fails gives the game back to the first device with words (RESUME), as the 45-s bound would."""
        aside = _Aside(status)
        self.aside[req.id] = aside

        def run() -> None:
            t0 = time.monotonic()
            ok = False
            try:
                ok = bool(keep())
            except Exception:
                ok = False
            aside.ms = int((time.monotonic() - t0) * 1000)
            if not ok:
                with self.b._lock:
                    if req.closed_at is None:
                        self.b._close(req, "failed", KEEP_FAILED_WORDS)
                        self.b._notice(req.from_id, "move_failed", KEEP_FAILED_WORDS, req.id, resume=True)
                self.kept.pop(req.id, None)
            aside.ok = ok
            self._row("switch_kept", request=req.id, ok=ok, ms=aside.ms)
            aside.done.set()

        threading.Thread(target=run, name="privyhub-switch-keep", daemon=True).start()

    def join_status(self, caller: Any) -> dict[str, Any] | None:
        """B357: the join of a switch whose save is still running answers from the status the pause left (the
        emulator's own status waits on its lock, which the save holds). None = read the emulator as today."""
        with self.b._lock:
            req = self.b._pending_for(caller.client_id, "move") if caller.client_id else None
            aside = self.aside.get(req.id) if req is not None else None
        if aside is None or aside.done.is_set() or not aside.status.get("active"):
            return None
        return dict(aside.status)

    def before_resume(self, caller: Any, wait_s: float | None = None) -> None:
        """B357: `native-stream-ready` of the device a switch is going to: never resumed before its kept save ends.
        Raises with words when the save failed (or did not end inside `wait_s`): the game goes back to the first."""
        with self.b._lock:
            req = self.b._pending_for(caller.client_id, "move") if caller.client_id else None
            aside = self.aside.get(req.id) if req is not None else None
            if aside is None:
                return
        t0 = time.monotonic()
        finished = aside.done.wait(SAVE_WAIT_S if wait_s is None else wait_s)
        self._row("switch_resume_waited", request=req.id, ms=int((time.monotonic() - t0) * 1000), ok=aside.ok,
                  ended=finished)
        if finished:
            self.aside.pop(req.id, None)
        if not finished:
            with self.b._lock:
                if req.closed_at is None:
                    self.b._close(req, "failed", KEEP_FAILED_WORDS)
                    self.b._notice(req.from_id, "move_failed", KEEP_FAILED_WORDS, req.id, resume=True)
        if not (finished and aside.ok):
            raise RuntimeError(KEEP_FAILED_WORDS.replace("here", f"on {req.from_name or 'the other device'}"))

    def ready_discard(self, caller: Any, discard_recovery: Callable[[], Any]) -> Callable[[], Any]:
        """B389 (SAVE_ASIDE): the discard `cast.on_ready` runs at a move's done (or the first device's RESUME): the
        switch's own place for a switch whose kept save is there, else the recovery index as before. The request is
        found as `on_ready` finds it."""
        with self.b._lock:
            for req in self.b._requests.values():
                if req.kind != "move" or req.id not in self.aside_ids:
                    continue
                to_here = req.to_id == caller.client_id and (
                    req.closed_at is None or (req.state == "failed" and not req.resumed))
                back_here = req.from_id == caller.client_id and req.state == "failed" and not req.resumed
                if to_here or back_here:
                    discard = self._discard_aside
                    if discard is None:
                        return lambda: None          # never the recovery index for a switch's own save
                    return discard
        return discard_recovery

    # ---- B352: a join that could not start gives the game back at once --------------------------------------------

    def answer_fail_fast(self, caller: Any, request_id: str, answer: str, text: str) -> dict[str, Any] | None:
        """None = the cast plugin's own answer (anything but an open move to the caller answered "failed")."""
        b = self.b
        with b._lock:
            if not caller.paired or answer in ("started", "cancelled"):
                return None
            b._expire()
            req = b._requests.get(request_id)
            if req is None or req.kind != "move" or req.to_id != caller.client_id or req.closed_at is not None:
                return None
            out = b.answer(caller, request_id, "failed", "")
            words = f"{req.to_name or 'The other device'} didn't start it. The game is paused here."
            req.text = words
            b._notice(req.from_id, "move_failed", words, req.id, resume=True)
            self._row("switch_join_failed", request=req.id, from_class=req.from_cls, from_name=req.from_name,
                      to_class=req.to_cls, to_name=req.to_name)
            out = dict(out)
            out["text"] = words
            return out

    # ---- the target list with reasons ---------------------------------------------------------------------------

    def targets(self, caller: Any) -> dict[str, Any]:
        b = self.b
        with b._lock:
            if not caller.paired:
                return b._unpaired()
            b._expire()
            now = b._clock()
            can: list[dict[str, Any]] = []
            cannot: list[dict[str, Any]] = []
            for cid, seen in b._seen.items():
                if cid == caller.client_id:
                    continue
                name = seen.name or "a paired device"
                if b.owner is not None and b.owner.client_id == cid:
                    reason = "playing"
                elif not (seen.menu and now - seen.at <= _cast.MENU_FRESH_S):
                    reason = "not_open"
                elif not seen.takes:
                    reason = "setting_off"
                else:
                    # B372: a device whose app knows casts is a target whatever it knows of the switch (before, one
                    # whose polls did not say sw=1 was "needs_update" here, and Play on TV to it was refused)
                    can.append({"id": cid, "name": name, "class": seen.cls, "switch": int(cid in self.capable)})
                    continue
                cannot.append({"id": cid, "name": name, "class": seen.cls, "reason": reason,
                               "text": REASON_WORDS[reason].format(name=name)})
            can.sort(key=lambda d: d["name"].lower())
            cannot.sort(key=lambda d: d["name"].lower())
            return {"ok": True, "plugin": "games", "targets": can, "unable": cannot, "switch": SWITCH_V}
