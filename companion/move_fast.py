"""B424 (queue DK): a game's Move to runs the Switch here way.

Used only when all three of the switch's lines are on: `PRIVYHUB_SWITCH_SAVE_ASIDE=1` (B357: the kept save beside the
move, in the switch's own place, never the recovery save), `PRIVYHUB_SWITCH_ONE_CALL=1` (B361: the join re-aims the
running pads) and `PRIVYHUB_SWITCH_WARM=1` (B362: the stream held warm and re-aimed). They are read only with
PRIVYHUB_SWITCH and PRIVYHUB_CAST on. **Absent any of them = today's hub byte for byte**: `on()` is False, so the
games plugin and `switch.py` call nothing here, and every move, launch and stream stop runs as before.

What the second sitting's rows showed (12-08, 17:29-17:31Z), and what changes:

- The END box is on the menu, so the first device's stream has already stopped (its `native-stream-stop`, 1.0-2.7 s)
  before Move to is pressed. A Move to then always started cold, and so did the Switch here at 17:30:42
  (`warm_hold ok=false why=not_running`, `start_ms` 1,023).
  **Here (`menu_hold`)**: the owner's stream stop, while another device can take the game now (on its menu, taking
  games), holds the stream warm (B362's hold: its packets stopped, the capture and encoder left running on the paused
  game) instead of stopping it. A hold not claimed in B362's 50 s ends as B362's does (the stream stopped). With no
  device able to take it, the stop is today's.
- The move's call kept the recovery save inside it (`cast-move` answered in 542-546 ms).
  **Here (`move`)**: inside the broker's lock only the pause and the hold (B360's pause, milliseconds); the kept save
  runs beside it on its own thread (`save_switch_state`, never the recovery save), and the second device's ready
  waits for it as a switch's does (B357's `before_resume`). A failed pause is refused exactly as today (the broker's
  own `pause_failed`). A failed save does not stop the move (as today's `kept=false` move goes on); its row says so.
- The second device's join was a `launch` that stopped the stream again and made new pads (`launch` 1,125-1,185 ms).
  **Here (`fast_join`)**: the join re-aims the running pads (B361) and does not touch the held stream.
- The second device's stream start then takes B362's warm start (the held stream re-aimed), already in `games.py`
  under PRIVYHUB_SWITCH_WARM. The poll that tells the target is left at one a second: the rows show it picked up
  at +0, +100 and +426 ms, which is not where the time went.
"""

from __future__ import annotations

import threading
import time
from typing import Any, Callable

MOVE_KEEP_WORDS = "kept_failed"     # the row's word only; the move goes on as today's `kept=false` move


def on(switch: Any) -> bool:
    """The three lines together (each read by `switch.Switch` from its own line)."""
    return bool(switch is not None and getattr(switch, "save_aside", False) and getattr(switch, "one_call", False)
                and getattr(switch, "warm", None) is not None)


def _row(switch: Any, step: str, **fields: Any) -> None:
    try:
        switch._log("switch", step=step, **fields)
    except Exception:
        pass


def can_take_now(broker: Any, owner_id: str) -> bool:
    """Another paired device on its menu, taking games, seen inside the broker's menu window (the Move to chooser's
    own rule, `cast.CastBroker.targets`)."""
    with broker._lock:
        now = broker._clock()
        fresh = getattr(broker, "_menu_fresh_s", None)
        if fresh is None:
            import cast as _cast            # noqa: PLC0415
            fresh = _cast.MENU_FRESH_S
        for cid, seen in broker._seen.items():
            if cid != owner_id and seen.takes and seen.menu and now - seen.at <= fresh:
                return True
    return False


def menu_hold(switch: Any, stream: Any, caller: Any, status: dict[str, Any] | None) -> dict[str, Any] | None:
    """The owner's `native-stream-stop` (its game paused, the device going to its menu): the stream held warm when
    another device can take the game now. None = not held (the caller stops the stream as today)."""
    if not on(switch) or caller is None or not getattr(caller, "client_id", ""):
        return None
    b = switch.b
    with b._lock:
        owner = b.owner
        if owner is None or owner.client_id != caller.client_id:
            return None
    if not can_take_now(b, caller.client_id):
        return None
    held = switch.warm.hold(stream, status)
    _row(switch, "menu_hold", ok=bool(held), from_class=b._cls(caller.client_id))
    if not held:
        return None
    try:
        payload = dict(stream.status() or {})
    except Exception:
        payload = {}
    payload["held"] = True
    return payload


def move(switch: Any, caller: Any, target: str, live: dict[str, Any] | None,
         pause_and_stop: Callable[[], Any], keep: Callable[[], Any]) -> dict[str, Any]:
    """A Move to: the broker's own checks, request, row and the first device told, with only the pause and the
    hold inside its lock; the kept save beside it. Answers as the broker answers."""
    t_in = time.monotonic()
    paused: dict[str, Any] = {}

    def pause_only() -> Any:
        status = pause_and_stop()
        if isinstance(status, dict):
            paused.update(status)
        return status if status else {"paused": True}

    out = switch.b.move(caller, target, live, pause_only)
    rid = out.get("move") if isinstance(out, dict) else None
    if not out.get("ok") or rid not in switch.b._requests:
        return out
    req = switch.b._requests[rid]
    switch.aside_ids.add(rid)
    if switch.inflight:
        switch.kept[rid] = req
    parts, switch.pause_parts = switch.pause_parts, {}
    _row(switch, "move_fast", request=rid, told="first", ms=int((time.monotonic() - t_in) * 1000), **parts)
    _keep_beside(switch, req, keep, paused)
    return out


def _keep_beside(switch: Any, req: Any, keep: Callable[[], Any], status: dict[str, Any]) -> None:
    """B357's kept save on its own thread; the second device's ready waits for it (`before_resume`). A failed save
    does not give the game back (today's move goes on with `kept=false`): its aside is marked ok so the ready goes on."""
    import switch as _switch                # noqa: PLC0415
    aside = _switch._Aside(status)
    switch.aside[req.id] = aside

    def run() -> None:
        t0 = time.monotonic()
        ok = False
        try:
            ok = bool(keep())
        except Exception:
            ok = False
        aside.ms = int((time.monotonic() - t0) * 1000)
        aside.ok = True
        if not ok:
            switch.kept.pop(req.id, None)
        _row(switch, "move_kept", request=req.id, ok=ok, ms=aside.ms, **({} if ok else {"why": MOVE_KEEP_WORDS}))
        aside.done.set()

    threading.Thread(target=run, name="privyhub-move-keep", daemon=True).start()


def fast_join(switch: Any, caller: Any) -> str | None:
    """The target's `launch` for its move: the move's id when that move took this way (its join re-aims, the stream
    left as it is), else None."""
    if not on(switch) or caller is None or not getattr(caller, "client_id", ""):
        return None
    b = switch.b
    with b._lock:
        req = b._pending_for(caller.client_id, "move")
        if req is not None and req.id in switch.aside_ids and req.id not in switch.switches:
            return str(req.id)
    return None


def joined(switch: Any, rid: str) -> None:
    """One join per move, as a switch's (B356's gate refuses a second launch of the same request)."""
    with switch.b._lock:
        switch.joined.add(rid)
