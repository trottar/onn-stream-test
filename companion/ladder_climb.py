"""B325 (queue CR): one ladder -- start low, climb while clean. Only with PRIVYHUB_LADDER_CLIMB=1; absent = today:
nothing imports this module, every start rung, window, hold and row as before.

The user's rule, 2026-12-03: "shouldn't we always just want start low and climb so things get steadied. Gameplay
should always improve the more a session goes on." Today the overlay paths start at the floor and take a 90-report
window (about three clean minutes) a step, after 60 s of session age, at most four transitions in ten minutes; the
hub's own Wi-Fi path starts at the top and only steps down.

With the flag:
- **Every path starts at the floor**: the remote classes at the remote list's 4000 (the umbrella's start, as today),
  the hub's own Wi-Fi and the overlay-at-home classes at the LAN list's 5000 (the umbrella's B258 lan start rung,
  set to `floor` by this flag when no PRIVYHUB_LAN_START_RUNG is given). Without the umbrella the start is today's,
  said once in the config row.
- **The climb**, while the stream is clean -- a report is clean when today's increase rule calls it clean (fps >= 57,
  queue <= 1, output gap <= 150 ms) AND it lost nothing after FEC AND had no unrecoverable FEC group AND at most
  [STALE_AT_MOST] late frames (decoder stale drops); the starvation hold already adopted (B233) still blocks a step.
  The step from rung i (0 = the session's floor) needs [STEP_WINDOWS][i] reports since the last transition with at
  most [STEP_NOT_CLEAN][i] not clean: early steps quickly, later ones slower. The first step not before
  [MIN_AGE_MS] of session age (today's 60 s guard is replaced by this for climb steps only).
- **The take-back**: a climb step followed, within [TAKE_BACK_REPORTS] evaluated reports, by trouble (an
  unrecoverable FEC group, or loss after FEC in [TROUBLE_LOSS_REPORTS] reports, or [TROUBLE_NOT_CLEAN] reports not
  clean) goes back one rung at once
  (no hold-down), and that rung is not tried again for [RETRY_HOLD_MS] (doubled at each take-back of the same
  rung this session, at most [RETRY_HOLD_MAX_MS]).
- **A step down on loss** is today's (its triggers, holds and the rate limit unchanged); climb steps and take-backs
  are kept out of the rate limit's and the oscillation guard's counts (they have their own bound: the retry hold).
- **Rows**: every climb step and take-back is a `transition` row with a `climb` object (the rung index, the window,
  its clean reports, the trouble that took it back); a refused step a `refused` row (`climb_retry_hold`); one
  `ladder_climb_config` row at the controller's start.
"""
from __future__ import annotations

from collections import deque
from typing import Any, Mapping

FLAG_ENV = "PRIVYHUB_LADDER_CLIMB"
TRIGGER_UP = "climb"
TRIGGER_BACK = "climb_take_back"
REASON_RETRY = "climb_retry_hold"
SAMPLE_UNREC = "_climb_unrec_delta"
SAMPLE_STALE = "_climb_stale_delta"

# The numbers (reports are 2 s apart); why each, in the B323 record and handoffs/LADDER_CLIMB_ON_TASK.md.
STEP_WINDOWS = (10, 15, 30, 60)   # from rung 0 (the floor), 1, 2, 3: 20 s, 30 s, 1 min, 2 min of reports
STEP_NOT_CLEAN = (0, 0, 1, 2)     # not-clean reports a window may hold
MIN_AGE_MS = 20_000               # the first step not before 20 s
TAKE_BACK_REPORTS = 15            # trouble within 30 s of evaluated reports after a step takes it back
TROUBLE_NOT_CLEAN = 2             # ... or this many not-clean reports in that bound
TROUBLE_LOSS_REPORTS = 2          # ... or loss after FEC in this many reports (one is the remote path's baseline:
                                  # 14 of 66 clean-path minutes had some, 12-01 to 12-03)
RETRY_HOLD_MS = 5 * 60_000        # a rung taken back is not tried again for 5 min ...
RETRY_HOLD_MAX_MS = 20 * 60_000   # ... doubled at each take-back of that rung, at most 20 min
STALE_AT_MOST = 2                 # late frames a clean report may hold (of about 120 in 2 s)


def parse(raw: Any) -> tuple[bool, str | None]:
    v = ("" if raw is None else str(raw)).strip()
    if not v:
        return False, None
    if v == "1":
        return True, None
    return False, f"unknown value (only 1): {v[:20]!r}"


def _num(v: Any) -> float | None:
    try:
        return None if v is None or isinstance(v, bool) else float(v)
    except (TypeError, ValueError):
        return None


class LadderClimb:
    """Stateless; its state lives on the policy (`policy._climb`), cleared by the policy's reset() and end_session()."""

    # -- the sample (the report's FEC and stale counters beside it; no row writes these keys) ---------------------
    def sample(self, s: dict[str, Any], telemetry: Mapping[str, Any]) -> dict[str, Any]:
        out = dict(s)
        out[SAMPLE_UNREC] = _num(((telemetry or {}).get("fec") or {}).get("unrecoverable_groups_delta"))
        out[SAMPLE_STALE] = _num(((telemetry or {}).get("decoder") or {}).get("stale_output_drops_delta"))
        return out

    # -- state -----------------------------------------------------------------------------------------------------
    def reset(self, policy: Any) -> None:
        policy._climb = {"seq": None, "win": deque(maxlen=STEP_WINDOWS[-1]), "after": None,
                         "holds": {}, "takebacks": {}, "steps": 0, "backs": 0}

    def end_session(self, policy: Any) -> None:
        self.reset(policy)

    def _st(self, policy: Any) -> dict[str, Any]:
        st = getattr(policy, "_climb", None)
        if st is None:
            self.reset(policy)
            st = policy._climb
        if st["seq"] != policy.decision_seq:      # a transition since: the window starts again
            st["seq"] = policy.decision_seq
            st["win"].clear()
        return st

    def clean(self, policy: Any, s: Mapping[str, Any]) -> bool:
        if not policy.increase_clean(s):
            return False
        lost, unrec, stale = _num(s.get("lost_packets_delta")), _num(s.get(SAMPLE_UNREC)), _num(s.get(SAMPLE_STALE))
        if lost is None or lost > 0:
            return False
        if unrec is not None and unrec > 0:
            return False
        return stale is None or stale <= STALE_AT_MOST

    def _trouble(self, a: dict[str, Any], s: Mapping[str, Any]) -> str | None:
        lost, unrec = _num(s.get("lost_packets_delta")), _num(s.get(SAMPLE_UNREC))
        if unrec is not None and unrec > 0:
            return "unrecoverable_group"
        if lost is not None and lost > 0:
            a["loss_reports"] += 1
            if a["loss_reports"] >= TROUBLE_LOSS_REPORTS:
                return "loss_after_fec"
        return None

    # -- one evaluated report (called by the policy's feed after the report entered its windows) -------------------
    def note(self, policy: Any, s: Mapping[str, Any]) -> dict[str, Any] | None:
        """The report's climb reading. A dict = a take-back is due (its measurements); None = nothing to take back."""
        st = self._st(policy)
        ok = self.clean(policy, s)
        st["win"].append(ok)
        a = st["after"]
        if a is None or a["seq"] != policy.decision_seq:
            return None
        a["reports"] += 1
        why = self._trouble(a, s)
        if not ok:
            a["not_clean"] += 1
        if why is None and a["not_clean"] >= TROUBLE_NOT_CLEAN:
            why = "not_clean_reports"
        if why is not None:
            st["after"] = None
            return {"trigger": TRIGGER_BACK, "why": why, "reports_after_step": a["reports"],
                    "not_clean_after_step": a["not_clean"], "from_kbps": a["to"], "back_to_kbps": a["from"],
                    "lost_packets_delta": s.get("lost_packets_delta"), "unrecoverable_groups_delta": s.get(SAMPLE_UNREC)}
        if a["reports"] >= TAKE_BACK_REPORTS:
            st["after"] = None      # the step stood its bound
        return None

    def want_up(self, policy: Any, elapsed_ms: int) -> dict[str, Any] | None:
        """The climb's step up, when its window is met: the measurements for the decision; else None."""
        st = self._st(policy)
        try:
            i = policy.ladder.index(policy.level_kbps)
        except ValueError:
            return None
        if i + 1 >= len(policy.ladder) or i >= len(STEP_WINDOWS):
            return None
        need, slack = STEP_WINDOWS[i], STEP_NOT_CLEAN[i]
        win = list(st["win"])[-need:]
        if len(win) < need or win.count(False) > slack:
            return None
        if elapsed_ms < MIN_AGE_MS:
            return None
        return {"trigger": TRIGGER_UP, "climb": {"rung_index": i, "window_reports": need,
                                                 "clean_reports": win.count(True), "not_clean_allowed": slack}}

    def retry_hold_left(self, policy: Any, target: int, clock_ms: int) -> int:
        until = self._st(policy)["holds"].get(int(target))
        return max(0, int(until - clock_ms)) if until is not None else 0

    def after_transition(self, policy: Any, row: Mapping[str, Any], clock_ms: int) -> None:
        """A climb transition was made: a step arms its take-back bound; a take-back holds its rung."""
        st = self._st(policy)
        trig = row.get("trigger")
        if trig == TRIGGER_UP:
            st["steps"] += 1
            st["after"] = {"seq": policy.decision_seq, "from": row.get("from_kbps"), "to": row.get("to_kbps"),
                           "reports": 0, "not_clean": 0, "loss_reports": 0}
        elif trig == TRIGGER_BACK:
            st["backs"] += 1
            rung = int(row.get("from_kbps"))
            n = st["takebacks"].get(rung, 0) + 1
            st["takebacks"][rung] = n
            hold = min(RETRY_HOLD_MAX_MS, RETRY_HOLD_MS * (2 ** (n - 1)))
            st["holds"][rung] = clock_ms + hold
            st["after"] = None

    def config_row(self, lan_start: str) -> dict[str, Any]:
        return {"event": "ladder_climb_config", "ignored": False, "step_windows_reports": list(STEP_WINDOWS),
                "step_not_clean": list(STEP_NOT_CLEAN), "min_age_ms": MIN_AGE_MS,
                "take_back_reports": TAKE_BACK_REPORTS, "trouble_not_clean": TROUBLE_NOT_CLEAN,
                "trouble_loss_reports": TROUBLE_LOSS_REPORTS,
                "retry_hold_ms": RETRY_HOLD_MS, "retry_hold_max_ms": RETRY_HOLD_MAX_MS,
                "stale_at_most": STALE_AT_MOST, "lan_start": lan_start}


def from_environ(environ: Mapping[str, str]) -> LadderClimb | None:
    on, _why = parse(environ.get(FLAG_ENV))
    return LadderClimb() if on else None
