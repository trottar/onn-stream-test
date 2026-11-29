"""B233: no step up while the onn is falling behind.

`PRIVYHUB_STEP_HOLD_STARVED=1`. **Absent (or anything but `1`) = today**: `adaptive_bitrate_live` does not import
this module, and every hook there is skipped, so every sample, decision and row is as before.

- **The signal:** the client's stale output drops since its previous report
  (`telemetry.decoder.stale_output_drops_delta`, the field `wan_telemetry.parse_report` reads), on every fresh,
  distinct report the live policy receives.
- **A starved window, as `companion/wan_telemetry.py` defines it today:** consecutive, non-overlapping windows of
  `WINDOW_REPORTS` (5) reports counted from the session's first report; a window is starved when the sum of its
  stale drops x 60 / (its reports x `REPORT_INTERVAL_S`) >= `STALE_PER_MIN_AT_LEAST` (20 a minute).
  (One difference in the report set: a report the controller drops while a rung change is in flight never reaches
  the policy, so it is not counted here; `wan_telemetry` counts it.)
- **The rule:** a step up (class INCREASE, the normal climb or the 1080p rung entry) is refused, reason
  `starved_recent`, while the end of any starved window lies within the last `HOLD_MS` (180 s) by the decision's own
  clock (`ctx.clock_ms`, else the report's elapsed). Nothing else in the ladder changes: the increase window
  (85 clean of 90), step sizes, hold-downs, the step-down rules, R2.1 (still off). When the hold lapses the next
  report that meets the increase rule steps up exactly as today.
- **Recorded:** the refusal row (logged once per run of refusals, as every refusal is) carries
  `starved_window_ms_ago`, `starved_windows_session` and `hold_ms`.
"""

from __future__ import annotations

from typing import Any, Mapping

import wan_telemetry as _wt

FLAG_ENV = "PRIVYHUB_STEP_HOLD_STARVED"
REASON = "starved_recent"
HOLD_MS = 180_000
WINDOW_REPORTS = _wt.WINDOW_REPORTS
REPORT_INTERVAL_S = _wt.REPORT_INTERVAL_S
STALE_PER_MIN_AT_LEAST = _wt.STALE_PER_MIN_AT_LEAST
SAMPLE_KEY = "stale_output_drops_delta"


def flag_on(environ: Mapping[str, str]) -> bool:
    return (environ.get(FLAG_ENV) or "").strip() == "1"


def _num(v: Any) -> float | None:
    return None if v is None or isinstance(v, bool) or not isinstance(v, (int, float)) else float(v)


def window_starved(stale: list[float | None]) -> bool:
    """wan_telemetry.classify_window's starved test, on one window's stale values."""
    vals = [v for v in stale if v is not None]
    span_s = len(stale) * REPORT_INTERVAL_S
    return bool(vals) and bool(span_s) and sum(vals) * 60.0 / span_s >= STALE_PER_MIN_AT_LEAST


class StepHold:
    """Stateless; its state lives on the policy (`policy._step_hold`), cleared by the policy's reset()."""

    def sample(self, s: dict[str, Any], telemetry: Mapping[str, Any]) -> dict[str, Any]:
        """The sample with the report's stale drops beside it (a copy; no row writes this key)."""
        dec = (telemetry or {}).get("decoder") or {}
        out = dict(s)
        out[SAMPLE_KEY] = _num(dec.get("stale_output_drops_delta"))
        return out

    def reset(self, policy: Any) -> None:
        policy._step_hold = {"buf": [], "last_end_ms": None, "windows": 0, "starved": 0}

    def _state(self, policy: Any) -> dict[str, Any]:
        st = getattr(policy, "_step_hold", None)
        if st is None:
            self.reset(policy)
            st = policy._step_hold
        return st

    def note(self, policy: Any, s: Mapping[str, Any], clock_ms: int) -> None:
        """One fresh, distinct report."""
        st = self._state(policy)
        st["buf"].append(_num(s.get(SAMPLE_KEY)))
        if len(st["buf"]) >= WINDOW_REPORTS:
            st["windows"] += 1
            if window_starved(st["buf"]):
                st["starved"] += 1
                st["last_end_ms"] = int(clock_ms)
            st["buf"] = []

    def blocks(self, policy: Any, clock_ms: int) -> dict[str, Any] | None:
        """The refusal's extra fields while a starved window ended within HOLD_MS, else None."""
        st = self._state(policy)
        last = st.get("last_end_ms")
        if last is None:
            return None
        ago = int(clock_ms) - int(last)
        if 0 <= ago < HOLD_MS:
            return {"starved_window_ms_ago": ago, "starved_windows_session": st["starved"], "hold_ms": HOLD_MS}
        return None


def from_environ(environ: Mapping[str, str]) -> StepHold | None:
    return StepHold() if flag_on(environ) else None
