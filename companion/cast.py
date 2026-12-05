"""B332: who owns the running game, Play on TV, and Move a running game (hub side).

Behind `PRIVYHUB_CAST=1`. **Absent = today**: the companion never imports this module; the games plugin's launch,
stop, stream calls and status are byte for byte today's.

- **Ownership.** The running game belongs to the device that launched it (the identity G3-S1 checks on every call:
  a paired device's id; an unpaired LAN client is the one `legacy-lan`, the hub itself `host-local`). A different
  device asking for a game while one runs is answered with the question (take it over / leave it) and nothing ends
  without `take_over=1`. A different title taken over ends the first game the normal way (`stop`: SAVE_FILES, the
  stream down) and leaves the first device a notice; the same title taken over is a move.
- **Play on TV.** A paired handheld asks for a title on a paired TV that is on PrivyHub's menu now. "On its menu
  now" = the TV's own `cast-poll` with `menu=1` inside `MENU_FRESH_S` (the app polls once a second while the menu is
  in front). The hub holds the request `HOLD_S`; the TV's poll picks it up; the TV says "Starting <game> — sent from
  <name>" with `CANCEL_S` to cancel, then launches exactly as if chosen there (`cast=<id>` on its own launch) and
  answers started / cancelled / failed. The handheld reads the answer in words; no answer inside the bound = timed out.
- **Move.** From the owner to a paired device on its menu: the hub pauses the game, keeps its own recovery save
  (never a user slot), ends the owner's stream ("Moved to <name>"), and holds the move `MOVE_S`. The second device's
  poll picks it up; its own launch of the same title keeps the live game, its stream starts on the paused game and
  `native-stream-ready` resumes it (the move done, the recovery save discarded). No picture inside the bound: the
  game stays paused, owned by the first, which is told, with RESUME.
- **Who may.** Casts and moves: paired devices only. A device that is set not to take casts (its own stored
  setting, sent on each poll as `takes`) is never offered and a request to it is refused.
- **Rows.** Every request, answer and move is one `cast` row in the recovery log: device classes and the names
  their users gave them, the result. No address, title or game id.
- **B343: when a device becomes a target.** One `cast` row when a paired device becomes one a game can go to
  (`target_on`: class, name, takes) and one when it stops being one (`target_off`: why — `menu_left`, `takes_off`,
  or `no_poll` after `MENU_FRESH_S` without a poll, with the last poll's age). At most one row per change, never one
  per poll. A row only: nothing a device is offered or answered changes. The `no_poll` row is written at the next
  call that sweeps (any device's poll, a status read, a target list), so its age says when it really went quiet.
"""

from __future__ import annotations

import os
import secrets
import threading
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Mapping

FLAG_ENV = "PRIVYHUB_CAST"
CAST_V = 1

MENU_FRESH_S = 3.0      # a TV / handheld counts as "on its menu" this long after its last menu poll (polls every 1 s)
HOLD_S = 15.0           # a cast waits this long to be picked up (a TV ended by a take-over needs to reach its menu)
PICKED_S = 90.0         # picked -> the TV's answer: its cancel moment and the launch itself
CANCEL_S = 5            # the TV's moment to cancel, said in the request it picks up
MOVE_S = 45.0           # a move's second device must have its picture up inside this
NOTICE_S = 120.0        # a device's last notice (why its game ended / moved) is kept this long

# B336: the emulator manager's refusal of a second start while a game runs, never shown; the words instead
MANAGER_BUSY = "A PrivyHub game session is already running"
BUSY_WORDS = "The hub is already running this game. Choose Resume to go back to it."
GONE_WORDS = "The game isn't running on the hub any more."

PAIRED_KIND = "session"
CLASSES = ("tv", "handheld")


def enabled(environ: Mapping[str, str] | None = None) -> bool:
    env = os.environ if environ is None else environ
    return (env.get(FLAG_ENV) or "").strip() == "1"


@dataclass(frozen=True)
class Caller:
    kind: str                 # session | legacy | host-local | none
    client_id: str
    name: str = ""

    @property
    def paired(self) -> bool:
        return self.kind == PAIRED_KIND and bool(self.client_id)

    def label(self) -> str:
        if self.name:
            return self.name
        return "another device" if not self.paired else "a paired device"


NOBODY = Caller("none", "")

_local = threading.local()


def set_caller(caller: Caller | None) -> None:
    """The service sets the request's caller before each plugin call (flag on only)."""
    _local.caller = caller


def current_caller() -> Caller:
    return getattr(_local, "caller", None) or NOBODY


@dataclass
class _Seen:
    name: str
    cls: str
    menu: bool
    takes: bool
    at: float


@dataclass
class _Request:
    id: str
    kind: str                 # cast | move
    from_id: str
    from_name: str
    from_cls: str
    to_id: str
    to_name: str
    to_cls: str
    game_id: str
    title: str
    created: float
    state: str = "pending"    # pending | picked | started | cancelled | failed | timed_out | refused | done
    picked_at: float | None = None
    take_over: bool = False
    text: str = ""
    closed_at: float | None = None
    resumed: bool = False


@dataclass
class _Owner:
    client_id: str
    name: str
    cls: str
    game_id: str


@dataclass
class _Notice:
    kind: str
    text: str
    at: float
    request: str | None = None
    resume: bool = False


class CastBroker:
    def __init__(
        self,
        log: Callable[..., None],
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._log = log
        self._clock = clock
        self._lock = threading.RLock()
        self._seen: dict[str, _Seen] = {}
        self._requests: dict[str, _Request] = {}
        self._notices: dict[str, _Notice] = {}
        self.owner: _Owner | None = None
        self._targets: set[str] = set()   # B343: the devices last said to be targets (a row at each change only)

    # ---- helpers -----------------------------------------------------------

    def _row(self, event: str, req: _Request | None = None, **fields: Any) -> None:
        row: dict[str, Any] = {"step": event}
        if req is not None:
            row.update(kind=req.kind, request=req.id, from_class=req.from_cls, from_name=req.from_name,
                       to_class=req.to_cls, to_name=req.to_name, state=req.state)
        row.update(fields)
        try:
            self._log("cast", **row)
        except Exception:
            pass

    def _cls(self, client_id: str) -> str:
        seen = self._seen.get(client_id)
        return seen.cls if seen else "unknown"

    def _on_menu(self, client_id: str) -> bool:
        seen = self._seen.get(client_id)
        return bool(seen and seen.menu and self._clock() - seen.at <= MENU_FRESH_S)

    def _notice(self, client_id: str, kind: str, text: str, request: str | None = None,
                resume: bool = False) -> None:
        if client_id:
            self._notices[client_id] = _Notice(kind, text, self._clock(), request, resume)

    def _close(self, req: _Request, state: str, text: str) -> None:
        req.state = state
        req.text = text
        req.closed_at = self._clock()
        self._row("cast_" + state, req)

    def _target_rows(self) -> None:
        """B343: a `target_on` / `target_off` row for each device whose being a target changed since the last sweep."""
        now = self._clock()
        for cid, seen in self._seen.items():
            fresh = now - seen.at <= MENU_FRESH_S
            now_target = bool(seen.menu and seen.takes and fresh)
            was = cid in self._targets
            if now_target and not was:
                self._targets.add(cid)
                self._row("target_on", None, **{"class": seen.cls, "name": seen.name, "takes": seen.takes})
            elif was and not now_target:
                self._targets.discard(cid)
                why = "no_poll" if not fresh else ("menu_left" if not seen.menu else "takes_off")
                fields: dict[str, Any] = {"class": seen.cls, "name": seen.name, "why": why}
                if why == "no_poll":
                    fields["last_poll_age_s"] = round(now - seen.at, 1)
                self._row("target_off", None, **fields)

    def _expire(self) -> None:
        self._target_rows()   # B343
        now = self._clock()
        for req in list(self._requests.values()):
            if req.closed_at is not None:
                if now - req.closed_at > NOTICE_S:
                    del self._requests[req.id]
                continue
            if req.kind == "cast":
                if req.state == "pending" and now - req.created > HOLD_S:
                    self._close(req, "timed_out", f"{req.to_name} didn't pick it up. Is PrivyHub open on it?")
                elif req.state == "picked" and req.picked_at is not None and now - req.picked_at > PICKED_S:
                    self._close(req, "timed_out", f"{req.to_name} didn't say whether it started.")
            elif req.kind == "move" and now - req.created > MOVE_S:
                self._close(req, "failed", f"{req.to_name} didn't start it. The game is paused here.")
                self._notice(req.from_id, "move_failed", req.text, req.id, resume=True)

    def _question(self, caller: Caller, same_title: bool) -> dict[str, Any]:
        assert self.owner is not None
        name = self.owner.name or "another device"
        self._row("ownership_question", None, from_class=self._cls(caller.client_id), from_name=caller.name,
                  to_class=self.owner.cls, to_name=self.owner.name, same_title=same_title)
        return {
            "ok": False,
            "plugin": "games",
            "ownership": {
                "question": True,
                "owner_name": name,
                "same_title": same_title,
                "text": f"The hub is running a game on {name}.",
                "take_over": "Move it here" if same_title else "End it and start this",
                "leave": "Leave it",
            },
        }

    def _pending_for(self, client_id: str, kind: str | None = None) -> _Request | None:
        for req in self._requests.values():
            if req.to_id == client_id and req.closed_at is None and (kind is None or req.kind == kind):
                return req
        return None

    @staticmethod
    def _unpaired() -> dict[str, Any]:
        return {"ok": False, "plugin": "games", "refused": "unpaired",
                "text": "Pair this device with the hub first."}

    # ---- status ------------------------------------------------------------

    def status_field(self, caller: Caller) -> dict[str, Any]:
        """`cast` in the games status (flag on only): the app shows its cast controls only when this is here."""
        with self._lock:
            self._expire()
            mine = None
            if self.owner is not None:
                mine = bool(caller.client_id) and self.owner.client_id == caller.client_id
            return {"v": CAST_V, "cancel_s": CANCEL_S, "paired": caller.paired,
                    "owner_name": self.owner.name if self.owner else None, "owned_here": mine}

    # ---- the device's own calls --------------------------------------------

    def poll(self, caller: Caller, cls: str, menu: bool, takes: bool) -> dict[str, Any]:
        """The app's one-second poll: what it is (class, on its menu, takes casts); answered with a pickup, if any."""
        with self._lock:
            if not caller.paired:
                return self._unpaired()
            cls = cls if cls in CLASSES else "unknown"
            self._seen[caller.client_id] = _Seen(caller.name, cls, bool(menu), bool(takes), self._clock())
            self._expire()
            reply: dict[str, Any] = {"ok": True, "plugin": "games", "cast": {"v": CAST_V}}
            req = self._pending_for(caller.client_id)
            if req is not None and req.state == "pending" and menu:
                req.state = "picked"
                req.picked_at = self._clock()
                self._row("cast_picked", req)
            if req is not None and req.state == "picked":
                reply["pickup"] = {
                    "request": req.id, "kind": req.kind, "game_id": req.game_id, "title": req.title,
                    "from_name": req.from_name, "cancel_s": CANCEL_S if req.kind == "cast" else 0,
                    "text": (f"Starting {req.title} — sent from {req.from_name}" if req.kind == "cast"
                             else f"{req.title} — moved from {req.from_name}"),
                }
            note = self._notices.get(caller.client_id)
            if note is not None and self._clock() - note.at <= NOTICE_S:
                reply["notice"] = self._notice_dict(note)
            return reply

    def targets(self, caller: Caller, cls: str | None) -> dict[str, Any]:
        """The devices a game can go to now: paired, on PrivyHub's menu, taking casts, not the caller."""
        with self._lock:
            if not caller.paired:
                return self._unpaired()
            now = self._clock()
            out = []
            for cid, seen in self._seen.items():
                if cid == caller.client_id or not seen.takes or not seen.menu or now - seen.at > MENU_FRESH_S:
                    continue
                if cls and seen.cls != cls:
                    continue
                out.append({"id": cid, "name": seen.name or "a paired device", "class": seen.cls})
            out.sort(key=lambda d: d["name"].lower())
            return {"ok": True, "plugin": "games", "targets": out}

    def notice(self, caller: Caller) -> dict[str, Any]:
        with self._lock:
            self._expire()
            note = self._notices.get(caller.client_id) if caller.client_id else None
            if note is None or self._clock() - note.at > NOTICE_S:
                return {"ok": True, "plugin": "games", "notice": None}
            return {"ok": True, "plugin": "games", "notice": self._notice_dict(note)}

    def _notice_dict(self, note: _Notice) -> dict[str, Any]:
        return {"kind": note.kind, "text": note.text, "request": note.request, "resume": note.resume,
                "age_s": round(max(0.0, self._clock() - note.at), 1)}

    # ---- ownership at a launch ---------------------------------------------

    def check_launch(self, caller: Caller, game_id: str, live_game_id: str | None, take_over: bool,
                     cast_id: str | None) -> tuple[str, dict[str, Any] | None]:
        """Before the launch ends anything: ("go", None) | ("end", None) | ("move", None) | ("join", None) |
        ("ask", question).

        "end": the caller took over a different title (the plugin ends the live game the normal way first);
        "move": the same title taken over (the live game stays; the stream goes to the caller).
        "join": the device a move is going to, launching that game: it joins the kept, paused game (B336).
        """
        with self._lock:
            self._expire()
            owner = self.owner
            if not live_game_id or owner is None or owner.client_id == caller.client_id:
                return "go", None
            same = live_game_id == game_id
            # A move to this device, or a cast this device picked up whose sender owns the game or said take over
            move = self._pending_for(caller.client_id, "move")
            if move is not None and same and move.game_id == game_id:
                return "join", None     # B336: join the kept, paused game (a second start is refused by the manager)
            consent = False
            if cast_id:
                req = self._requests.get(cast_id)
                consent = bool(req and req.kind == "cast" and req.to_id == caller.client_id
                               and req.state == "picked"
                               and (req.take_over or req.from_id == owner.client_id))
            if not (take_over or consent):
                return "ask", self._question(caller, same)
            prior = owner
            self._row("ownership_taken", None, from_class=prior.cls, from_name=prior.name,
                      to_class=self._cls(caller.client_id), to_name=caller.name, same_title=same,
                      by="cast" if consent and not take_over else "answer")
            if same:
                self._notice(prior.client_id, "moved", f"Moved to {caller.label()}")
                return "move", None
            self._notice(prior.client_id, "ended",
                         f"{caller.label()} started another game. This one was ended and saved the normal way.")
            return "end", None

    def on_launched(self, caller: Caller, game_id: str) -> None:
        with self._lock:
            if self._pending_for(caller.client_id, "move") is not None and self.owner is not None:
                return      # a move's second device owns the game only once its picture is up (on_ready)
            self.owner = _Owner(caller.client_id, caller.name if caller.paired else caller.label(),
                                self._cls(caller.client_id), game_id)

    def on_stopped(self) -> None:
        with self._lock:
            self.owner = None
            for req in self._requests.values():
                if req.kind == "move" and req.closed_at is None:
                    self._close(req, "failed", "The game was ended before it moved.")

    def stream_guard(self, caller: Caller, action: str) -> dict[str, Any] | None:
        """A stream start / stop from a device that does not own the game (a move to it excepted): the stop is
        ignored (it would end the owner's stream: the first device's screen closing after a move), the start is
        refused in words. None = go on as today."""
        with self._lock:
            self._expire()
            owner = self.owner
            if owner is None or owner.client_id == caller.client_id:
                return None
            if action == "native-stream-start" and self._pending_for(caller.client_id, "move") is not None:
                return None
            self._row("stream_not_owner", None, from_class=self._cls(caller.client_id), from_name=caller.name,
                      to_class=owner.cls, to_name=owner.name, call=action.rsplit("-", 1)[-1])
            if action == "native-stream-stop":
                return {"ok": True, "plugin": "games", "ignored": "not_owner", "paused": False}
            raise RuntimeError(f"This game is playing on {owner.name or 'another device'}. "
                               "Choose it from the menu to take it over.")

    # ---- Play on TV ---------------------------------------------------------

    def request_cast(self, caller: Caller, target_id: str, game_id: str, title: str, take_over: bool,
                     live_game_id: str | None, end_owner_game: Callable[[], Any]) -> dict[str, Any]:
        with self._lock:
            if not caller.paired:
                self._row("cast_refused", None, from_class="unpaired", reason="unpaired")
                return self._unpaired()
            self._expire()
            seen = self._seen.get(target_id)
            to_name = seen.name if seen else ""
            base = dict(from_class=self._cls(caller.client_id), from_name=caller.name,
                        to_class=seen.cls if seen else "unknown", to_name=to_name)

            def refuse(reason: str, text: str) -> dict[str, Any]:
                self._row("cast_refused", None, reason=reason, **base)
                return {"ok": False, "plugin": "games", "refused": reason, "text": text}

            if seen is None or target_id == caller.client_id:
                return refuse("unknown_target", "That TV isn't available. Open PrivyHub on the TV first.")
            if not seen.takes:
                return refuse("setting", f"{to_name} is set not to take games from other devices.")
            if self._pending_for(target_id) is not None:
                return refuse("busy", f"{to_name} is already starting a game.")
            owner = self.owner if live_game_id else None
            target_plays = owner is not None and owner.client_id == target_id
            if not target_plays and not self._on_menu(target_id):
                return refuse("not_on_menu", "Open PrivyHub on the TV first.")
            if owner is not None and owner.client_id != caller.client_id and not take_over:
                return self._question(caller, live_game_id == game_id)
            if target_plays and take_over:
                # The TV is playing: its game ends the normal way and its app returns to the menu to pick this up
                self._notice(target_id, "ended",
                             f"{caller.label()} sent another game. This one was ended and saved the normal way.")
                self._row("ownership_taken", None, by="cast", same_title=live_game_id == game_id, **base)
                end_owner_game()
                self.owner = None
            req = _Request(secrets.token_hex(6), "cast", caller.client_id, caller.name, self._cls(caller.client_id),
                           target_id, to_name, seen.cls, game_id, title, self._clock(), take_over=take_over)
            self._requests[req.id] = req
            self._row("cast_requested", req, take_over=take_over)
            return {"ok": True, "plugin": "games", "request": req.id, "state": req.state,
                    "text": f"Sent to {to_name}. Waiting for it to start…"}

    def answer(self, caller: Caller, request_id: str, answer: str, text: str = "") -> dict[str, Any]:
        """The TV's answer: started | cancelled | failed."""
        with self._lock:
            if not caller.paired:
                return self._unpaired()
            self._expire()
            req = self._requests.get(request_id)
            if req is None or req.to_id != caller.client_id:
                return {"ok": False, "plugin": "games", "refused": "unknown_request", "text": "That request is gone."}
            if req.closed_at is not None:
                return {"ok": True, "plugin": "games", "state": req.state, "text": req.text}
            if answer == "started":
                self._close(req, "started", f"Started on {req.to_name}.")
            elif answer == "cancelled":
                self._close(req, "cancelled", f"Cancelled on {req.to_name}.")
            else:
                why = (text or "").strip()[:120]
                self._close(req, "failed", f"{req.to_name} couldn't start it." + (f" {why}" if why else ""))
            return {"ok": True, "plugin": "games", "state": req.state, "text": req.text}

    def result(self, caller: Caller, request_id: str) -> dict[str, Any]:
        with self._lock:
            self._expire()
            req = self._requests.get(request_id)
            if req is None or caller.client_id not in (req.from_id, req.to_id):
                return {"ok": False, "plugin": "games", "refused": "unknown_request", "text": "That request is gone."}
            text = req.text or (f"Waiting for {req.to_name}…" if req.state == "pending"
                                else f"{req.to_name} is starting it…")
            return {"ok": True, "plugin": "games", "request": req.id, "kind": req.kind, "state": req.state,
                    "done": req.closed_at is not None, "text": text}

    # ---- Move ----------------------------------------------------------------

    def move(self, caller: Caller, target_id: str, live: dict[str, Any] | None,
             pause_keep_and_stop: Callable[[], Any]) -> dict[str, Any]:
        with self._lock:
            if not caller.paired:
                self._row("move_refused", None, from_class="unpaired", reason="unpaired")
                return self._unpaired()
            self._expire()
            seen = self._seen.get(target_id)
            base = dict(from_class=self._cls(caller.client_id), from_name=caller.name,
                        to_class=seen.cls if seen else "unknown", to_name=seen.name if seen else "")

            def refuse(reason: str, text: str) -> dict[str, Any]:
                self._row("move_refused", None, reason=reason, **base)
                return {"ok": False, "plugin": "games", "refused": reason, "text": text}

            if not live or not live.get("game_id"):
                return refuse("no_game", "There's no game running to move.")
            if self.owner is not None and self.owner.client_id != caller.client_id:
                return refuse("not_owner", f"This game is playing on {self.owner.name or 'another device'}.")
            if seen is None or target_id == caller.client_id:
                return refuse("unknown_target", "That device isn't available. Open PrivyHub on it first.")
            if not seen.takes:
                return refuse("setting", f"{seen.name} is set not to take games from other devices.")
            if not self._on_menu(target_id):
                return refuse("not_on_menu", f"Open PrivyHub on {seen.name} first.")
            if self._pending_for(target_id) is not None:
                return refuse("busy", f"{seen.name} is already starting a game.")
            try:
                kept = pause_keep_and_stop()
            except Exception as exc:
                self._row("move_refused", None, reason="pause_failed", **base)
                return {"ok": False, "plugin": "games", "refused": "pause_failed",
                        "text": "The hub couldn't pause the game to move it. It's still here.",
                        "detail": str(exc)[:200]}
            if self.owner is None:
                self.owner = _Owner(caller.client_id, caller.name, self._cls(caller.client_id),
                                    str(live.get("game_id")))
            req = _Request(secrets.token_hex(6), "move", caller.client_id, caller.name, self._cls(caller.client_id),
                           target_id, seen.name, seen.cls, str(live.get("game_id")),
                           str(live.get("title") or "the game"), self._clock())
            self._requests[req.id] = req
            self._row("move_started", req, kept=bool(kept))
            text = f"Moved to {seen.name}"
            self._notice(caller.client_id, "moved", text, req.id)
            return {"ok": True, "plugin": "games", "move": req.id, "state": req.state, "text": text,
                    "bound_s": MOVE_S}

    def on_ready(self, caller: Caller, discard_kept: Callable[[], Any]) -> dict[str, Any] | None:
        """`native-stream-ready`: a move to this device is done (it owns the game now); a failed move's first device
        resuming closes it. Either way the move's own recovery save is discarded."""
        with self._lock:
            self._expire()
            done = None
            for req in self._requests.values():
                if req.kind != "move":
                    continue
                late = req.to_id == caller.client_id and req.state == "failed" and not req.resumed
                if late:
                    # its picture came up after the bound, before the first device resumed: the move stands
                    self._notice(req.from_id, "moved", f"Moved to {req.to_name}", req.id)
                if (req.closed_at is None or late) and req.to_id == caller.client_id:
                    req.resumed = True
                    self.owner = _Owner(caller.client_id, caller.name, req.to_cls, req.game_id)
                    self._close(req, "done", f"Moved to {req.to_name}.")
                    done = req
                elif req.from_id == caller.client_id and req.state == "failed" and not req.resumed:
                    req.resumed = True          # the first device's RESUME: the kept save is no longer needed
                    self._row("move_resumed_here", req)
                    done = req
            if done is None:
                return None
            self._notices.pop(caller.client_id, None)
            try:
                discard_kept()
            except Exception:
                pass
            return {"request": done.id, "state": done.state}
