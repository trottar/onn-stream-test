"""B432 (queue DO, under PRIVYHUB_MOVIE_MOVE, the line queue DM's row menu runs under): a row's Load works on a game
that is playing.

Before (12-08 20:24:19Z and 20:24:27Z): a row's Load from a handheld on the game playing on the TV box was refused
twice, "Load State requires the game to be paused"; the person had to go to the TV.

Why the card's own LOAD needs a paused game: every backend's load refuses a running core (`EmulatorError`, the
manager's `_paused`). It protects the load's check by picture (the manager compares the picture before and after the
load on a still core: a moving game would read as "changed" whether the load took or not) and the pads (a paused core
reads no input, so nothing pressed during the load lands in the game half-way). On the card the person's own menu
paused the game first; a row on another device has no such step.

Now, for a Load with `row=1` (a row's menu; the hub's own Save already works on a playing game):
- the game playing: the hub pauses it for the load (the same pause the card's menu makes), loads the slot with the
  same call and the same check by picture, then resumes play — one press, one answer, "Loaded slot N on <name>";
- the load failing: the game is resumed as it was, and the answer is `ok` false with words that say so (no raise: the
  app shows a refusal's words, never "Loaded");
- the game already paused (its own menu up): today's load, unchanged, nothing resumed.
The playing device is shown the same word: a `said` notice on its stream screen's own read (B431's channel).
"""
from __future__ import annotations

from typing import Any, Callable

LOADED_WORDS = "Loaded slot {slot} on {name}"
LOADED_HERE_WORDS = "Loaded slot {slot} from {name}"
FAILED_WORDS = "Couldn't load slot {slot} on {name}. The game goes on as it was."


def playing(status: dict[str, Any]) -> bool:
    return bool(status.get("active", True)) and not bool(status.get("paused"))


def load_playing(emulator: Any, slot: int, load: Callable[[], dict[str, Any]], holder_name: str,
                 row: Callable[..., None]) -> dict[str, Any]:
    """Pause, load (the caller's own call: the backend's load and its check), resume. A failed resume is said in the
    row and the answer; it is never hidden. Returns the answer (`ok` false on a failed load, the game resumed)."""
    name = holder_name or "the other device"
    paused = emulator.pause()
    row("row_load", step="paused", slot=slot, paused=bool((paused or {}).get("paused", True)))
    try:
        payload = load()
    except Exception as exc:
        resumed = _resume(emulator, row, slot, "load_failed")
        return {"ok": False, "plugin": "games", "action": "load-state", "slot": slot, "resumed": resumed,
                "error": str(exc)[:200], "text": FAILED_WORDS.format(slot=slot, name=name)}
    resumed = _resume(emulator, row, slot, "loaded")
    out = dict(payload or {})
    out["resumed"] = resumed
    out["paused"] = not resumed
    out["text"] = LOADED_WORDS.format(slot=slot, name=name)
    return out


def _resume(emulator: Any, row: Callable[..., None], slot: int, after: str) -> bool:
    try:
        emulator.resume()
        row("row_load", step="resumed", slot=slot, after=after, ok=True)
        return True
    except Exception as exc:
        row("row_load", step="resumed", slot=slot, after=after, ok=False, error=type(exc).__name__)
        return False
