"""B266: the home trial -- normal play runs the test, one arm a session (the user, 2026-11-30: "Sure").

`PRIVYHUB_HOME_TRIAL=fec`. **Absent (or any other value) = today**: nothing imports this module, the relay's
`trial_scheme` stays None (its scheme chosen exactly as before), no row, no heartbeat or report key.

**Who is drawn:** a stream on the direct path (the client's address is not an overlay address, by the hub's own
test) from a "tv" device (the device class the app last said in its heartbeat from that address; kept in memory
only, never written; not known -> not drawn, so the first stream after a companion restart is never drawn).
Away (the overlay path) and the handheld are never drawn. Nor is any session while `PRIVYHUB_FEC_SCHEME` or
`PRIVYHUB_FEC_SCHEME_LAN` is set (those lines already choose the scheme).

**The arms:** `today` (the relay's scheme as today: xor8_1) and `fec` (the direct path's xor8_2, as
`PRIVYHUB_FEC_SCHEME_LAN` gives it). The relay re-reads its scheme at every stream start, so a session carries its
arm with no restart; an in-stream restart of the relay (a step or a guarded restart) keeps it.

**The draw:** at the stream's start, in balanced pairs in a random order (each pair one `today` and one `fec`,
shuffled), so the arms never differ by more than one. A stream that starts within 10 minutes of the last drawn
stream's last heartbeat keeps that stream's arm and draw number (a back-out and back-in is one sitting). The state
(draws so far, the pair's remaining arm, the last arm, draw and time) is a small JSON file outside git
(`data/home_trial_state.json`, git-ignored); no address in it.

**Recorded:** a `home_trial` row in the recovery log at each start under the flag (drawn or not, and why); the arm
and draw number in every heartbeat row and in the report's hub side (`host.home_trial`) of a drawn session.
Nothing goes to the screen.
"""

from __future__ import annotations

import json
import sys
import os
import random
import threading
import time
from pathlib import Path
from typing import Any, Callable, Mapping

FLAG_ENV = "PRIVYHUB_HOME_TRIAL"
TRIAL = "fec"
ARMS = ("today", "fec")
SCHEME_OF = {"today": None, "fec": "xor8_2"}
KEEP_S = 600.0
PERSIST_EVERY_S = 30.0
SCHEME_ENVS = ("PRIVYHUB_FEC_SCHEME", "PRIVYHUB_FEC_SCHEME_LAN")
STATE_PATH = Path(__file__).resolve().parent.parent / "data" / "home_trial_state.json"


def flag_value(environ: Mapping[str, str]) -> str | None:
    return TRIAL if (environ.get(FLAG_ENV) or "").strip().lower() == TRIAL else None


def _is_overlay(client_ip: Any) -> bool:
    """The hub's own test (remote_ladder, as the relay's B258 line); a failed test counts as overlay (not drawn)."""
    try:
        import remote_ladder
        return remote_ladder.routing_evidence_of(client_ip) == remote_ladder.EVIDENCE_OVERLAY
    except Exception:
        return True


class HomeTrial:
    def __init__(self, state_path: Path = STATE_PATH, *, now: Callable[[], float] = time.time,
                 rng: random.Random | None = None, environ: Mapping[str, str] | None = None,
                 is_overlay: Callable[[Any], bool] = _is_overlay) -> None:
        self._lock = threading.Lock()
        self._path = Path(state_path)
        self._now = now
        self._rng = rng or random.SystemRandom()
        self._environ = os.environ if environ is None else environ
        self._is_overlay = is_overlay
        self._classes: dict[str, str] = {}          # address -> the class it last said (memory only)
        self._current: dict[str, Any] | None = None  # the latest stream's draw (None: not drawn)
        self._current_addr: str | None = None
        self._persisted_at = 0.0
        self._state = self._load()

    # -- state ------------------------------------------------------------------------------------
    def _load(self) -> dict[str, Any]:
        try:
            s = json.loads(self._path.read_text())
            if isinstance(s, dict) and isinstance(s.get("draws"), int):
                return s
        except (OSError, ValueError):
            pass
        return {"schema": "privyhub_home_trial_state_v1", "trial": TRIAL, "draws": 0, "pending": [],
                "counts": {a: 0 for a in ARMS}, "last_arm": None, "last_draw": None, "last_seen_unix": None}

    def _save(self) -> None:
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self._path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self._state, sort_keys=True))
            os.replace(tmp, self._path)
            self._persisted_at = self._now()
        except OSError:
            pass

    # -- inputs -----------------------------------------------------------------------------------
    def note_device(self, client_ip: Any, device_class: Any) -> None:
        """The app's own class from a heartbeat (B238); kept in memory by address, never written."""
        if client_ip and device_class in ("tv", "handheld"):
            with self._lock:
                self._classes[str(client_ip)] = device_class

    def note_alive(self, client_ip: Any) -> None:
        """A heartbeat: the drawn stream is still on (its last heartbeat is its end for the 10-minute rule)."""
        with self._lock:
            if self._current is None or str(client_ip) != self._current_addr:
                return
            now = self._now()
            self._state["last_seen_unix"] = now
            if now - self._persisted_at >= PERSIST_EVERY_S:
                self._save()

    def _why_not(self, client_ip: Any) -> str | None:
        if any((self._environ.get(k) or "").strip() for k in SCHEME_ENVS):
            return "a scheme line is set"
        if client_ip is None or self._is_overlay(client_ip):
            # B289: an overlay session at home (overlay-home) starts like home but is never drawn; said so
            home = sys.modules.get("overlay_home")
            shared = getattr(home, "SHARED", None) if home is not None else None
            if client_ip is not None and shared is not None:
                reading = shared.last_for(client_ip)
                if reading is not None and reading.get("at_home"):
                    return "not the direct path: an overlay session at home (overlay-home, B289), never drawn"
            return "not the direct path"
        cls = self._classes.get(str(client_ip))
        if cls is None:
            return "device class not known yet"
        if cls != "tv":
            return "not a tv"
        return None

    def on_stream_start(self, client_ip: Any) -> dict[str, Any]:
        """The draw for a stream starting now. Returns the row's fields; `arm` None when not drawn."""
        with self._lock:
            why = self._why_not(client_ip)
            if why is not None:
                self._current, self._current_addr = None, None
                return {"trial": TRIAL, "arm": None, "draw": None, "why": why}
            now = self._now()
            s = self._state
            last = s.get("last_seen_unix")
            if s.get("last_arm") in ARMS and isinstance(last, (int, float)) and 0 <= now - last <= KEEP_S:
                arm, draw, kept = s["last_arm"], s["last_draw"], True
                why = "kept: within 10 minutes of the last drawn stream"
            else:
                pending = [a for a in s.get("pending") or [] if a in ARMS]
                if not pending:
                    pending = list(ARMS)
                    self._rng.shuffle(pending)
                arm = pending.pop(0)
                s["pending"] = pending
                s["draws"] = int(s.get("draws") or 0) + 1
                counts = s.setdefault("counts", {a: 0 for a in ARMS})
                counts[arm] = int(counts.get(arm) or 0) + 1
                draw, kept, why = s["draws"], False, "drawn"
            s["last_arm"], s["last_draw"], s["last_seen_unix"] = arm, draw, now
            self._current = {"trial": TRIAL, "arm": arm, "draw": draw, "kept": kept}
            self._current_addr = str(client_ip)
            self._save()
            return {**self._current, "why": why}

    # -- outputs ----------------------------------------------------------------------------------
    def scheme(self) -> str | None:
        """The relay's scheme for the stream just drawn (None = today's choice)."""
        with self._lock:
            return SCHEME_OF.get(self._current["arm"]) if self._current else None

    def current(self) -> dict[str, Any] | None:
        with self._lock:
            return dict(self._current) if self._current else None

    def heartbeat_values(self, client_ip: Any) -> dict[str, Any]:
        with self._lock:
            if self._current is None or str(client_ip) != self._current_addr:
                return {}
            return {"trial": TRIAL, "trial_arm": self._current["arm"], "trial_draw": self._current["draw"]}

    def counts(self) -> dict[str, int]:
        with self._lock:
            return dict(self._state.get("counts") or {})
