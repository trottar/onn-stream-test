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
  take a game, and the others with the reason in words: not open, its setting off, its PrivyHub needs updating (its
  polls do not say `sw=1`), playing a game.
- **Rows.** `switch` rows in the recovery log: classes and the names their users gave the devices; never an address,
  title or game id.
"""

from __future__ import annotations

import os
import secrets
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


class Switch:
    def __init__(self, broker: Any, log: Callable[..., None], environ: Mapping[str, str] | None = None) -> None:
        self.b = broker
        self._log = log
        self.capable: set[str] = set()      # devices whose polls said sw=1 (their app knows the switch)
        self.fail_fast = fail_fast_enabled(environ)   # B352 (absent: False, tonight's hub)

    # ---- helpers -------------------------------------------------------------------------------------------------

    def _row(self, step: str, **fields: Any) -> None:
        try:
            self._log("switch", step=step, **fields)
        except Exception:
            pass

    def _receiving(self, client_id: str) -> bool:
        """The device a move / switch is going to (its stream starts before it owns the game)."""
        return bool(client_id) and self.b._pending_for(client_id, "move") is not None

    def status_field(self) -> dict[str, Any]:
        # B352: `fail_fast` only with its line: the app answers a failed join "failed" only then (on tonight's hub
        # that answer would close the move early and the 45-s bound would never tell the first device)
        return {"v": SWITCH_V, "fail_fast": 1} if self.fail_fast else {"v": SWITCH_V}

    # ---- the gate before the plugin's own handling ----------------------------------------------------------------

    def before_post(self, caller: Any, action: str, query: Mapping[str, list[str]],
                    live: Callable[[], dict[str, Any] | None],
                    pause_keep_and_stop: Callable[[], Any]) -> dict[str, Any] | None:
        """None = the plugin goes on as with PRIVYHUB_CAST alone; else the answer. `live` is read only for a switch."""
        q = lambda k: ((query.get(k) or [""])[0] or "").strip()
        if action == "cast-poll":
            if caller.paired:
                if q("sw") == "1":
                    self.capable.add(caller.client_id)
                else:
                    self.capable.discard(caller.client_id)
            return None
        if action == "cast-switch":
            return self.switch(caller, live(), pause_keep_and_stop)
        if action == "cast-answer" and self.fail_fast:
            return self.answer_fail_fast(caller, q("request"), q("answer"), q("text"))
        if action == "cast-targets" and q("all") == "1":
            return self.targets(caller)
        if action in OWNER_ONLY or action in SILENT_FROM_OTHERS:
            return self.owner_gate(caller, action)
        return None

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
               pause_keep_and_stop: Callable[[], Any]) -> dict[str, Any]:
        b = self.b
        with b._lock:
            if not caller.paired:
                self._row("switch_refused", reason="unpaired", from_class="unpaired")
                return b._unpaired()
            b._expire()
            owner = b.owner
            base = dict(from_class=owner.cls if owner else "unknown", from_name=owner.name if owner else "",
                        to_class=b._cls(caller.client_id), to_name=caller.name)

            def refuse(reason: str, text: str) -> dict[str, Any]:
                self._row("switch_refused", reason=reason, **base)
                return {"ok": False, "plugin": "games", "refused": reason, "text": text}

            if not live or not live.get("game_id") or owner is None:
                return refuse("no_game", "There's no game running to switch to this device.")
            if owner.client_id == caller.client_id:
                return refuse("owned_here", "This game is already playing here.")
            busy = next((r for r in b._requests.values() if r.kind == "move" and r.closed_at is None), None)
            if busy is not None:
                return refuse("busy", f"The game is moving to {busy.to_name or 'another device'}. "
                                      "Try again in a moment.")
            try:
                kept = pause_keep_and_stop()
            except Exception as exc:
                self._row("switch_refused", reason="pause_failed", **base)
                return {"ok": False, "plugin": "games", "refused": "pause_failed",
                        "text": f"The hub couldn't pause the game to switch it. It's still on {owner.name}.",
                        "detail": str(exc)[:200]}
            req = _cast._Request(secrets.token_hex(6), "move", owner.client_id, owner.name, owner.cls,
                                 caller.client_id, caller.name, b._cls(caller.client_id), str(live.get("game_id")),
                                 str(live.get("title") or "the game"), b._clock())
            req.state = "picked"            # the caller is the one asking: no pickup to wait for
            req.picked_at = b._clock()
            b._requests[req.id] = req
            b._notice(owner.client_id, "moved", f"Moved to {caller.label()}", req.id)
            self._row("switch_started", request=req.id, kept=bool(kept), **base)
            return {"ok": True, "plugin": "games", "switch": req.id, "move": req.id, "state": "picked",
                    "game_id": req.game_id, "title": req.title, "bound_s": _cast.MOVE_S,
                    "text": f"Switching {req.title} here…"}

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
                elif cid not in self.capable:
                    reason = "needs_update"
                else:
                    can.append({"id": cid, "name": name, "class": seen.cls})
                    continue
                cannot.append({"id": cid, "name": name, "class": seen.cls, "reason": reason,
                               "text": REASON_WORDS[reason].format(name=name)})
            can.sort(key=lambda d: d["name"].lower())
            cannot.sort(key=lambda d: d["name"].lower())
            return {"ok": True, "plugin": "games", "targets": can, "unable": cannot, "switch": SWITCH_V}
