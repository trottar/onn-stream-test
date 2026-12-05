#!/usr/bin/env python3
"""B347: a stall describing a silence that began before the last resume is not a new pause inside `STALE_BOUND_S`
(`PRIVYHUB_STALL_STALE=1`; absent = today).

    python3 -m unittest discover -s tests/b347_stall_stale -v

The replay: 2026-12-05 01:50:36.352-37.692Z (recovery log), times from the first stall. Seq 59 paused (frame 1601, age
428 ms); the worker resumed via `stall_quiet` at +0.965 s; seq 60-63 (frame 1601, ages 483/538/593/648 ms), received
while that resume ran (+0.75-0.78 s: more than `QUIET_S` before they were handled), were handled at +1.104 / 1.172 /
1.240 / 1.306 s: today each paused and the quiet check resumed it at once. The real recovery state machine
(LinkDropRecovery) with B7's own test rig; an unthreaded StallSignal on a hand clock.
"""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import stall_signal as ss  # noqa: E402

_spec = importlib.util.spec_from_file_location("b7_rig", ROOT / "tests/stall_signal/test_stall_signal.py")
B7 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B7)

FRAME = 1601
FIRST = (59, 428)                                          # seq, age ms: the pause at +0
RESUME_AT = 0.965                                          # resumed via stall_quiet
BURST = [  # seq, age ms, received (s), handled (s)
    (60, 483, 0.75, 1.104),
    (61, 538, 0.76, 1.172),
    (62, 593, 0.77, 1.240),
    (63, 648, 0.78, 1.306),
]


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def replay(stale_on: bool):
    rig = B7.Rig(threshold=400)
    clock = Clock()
    sig = ss.StallSignal(rig.rec, 400, clock=clock, threaded=False)
    sig._stale_on = stale_on
    rig.rec._client_stall = sig
    rig.sig = sig
    seq, age = FIRST
    sig.last_stall_rx = 0.0
    sig.handle((ss.KIND_STALL, False, seq, FRAME, age), 0.0)
    clock.t = RESUME_AT
    sig.check_quiet(clock.t)
    for seq, age, rx, at in BURST:
        sig.last_stall_rx = rx
        clock.t = at
        sig.handle((ss.KIND_STALL, False, seq, FRAME, age), rx)
        sig.check_quiet(clock.t)
    return rig, sig, clock


class Replay(unittest.TestCase):
    def test_today_four_more_pause_resume_pairs(self):
        rig, sig, _ = replay(stale_on=False)
        self.assertEqual(rig.calls.count("pause"), 5)
        self.assertEqual(rig.calls.count("resume"), 5)
        self.assertEqual([e for e, _ in rig.events() if e == "stall_stale_skipped"], [])

    def test_with_the_bound_one_pause_one_resume(self):
        rig, sig, _ = replay(stale_on=True)
        self.assertEqual(rig.calls.count("pause"), 1)
        self.assertEqual(rig.calls.count("resume"), 1)
        self.assertEqual(sig.stale_skips, 4)
        rows = [r for r in rig.rows() if r["event"] == "stall_stale_skipped"]
        self.assertEqual([r["seq"] for r in rows], [60, 61, 62, 63])
        self.assertEqual([r["since_resume_ms"] for r in rows], [139, 206, 275, 341])   # int() of the seconds since the resume

    def test_a_silence_still_going_after_the_bound_pauses(self):
        rig, sig, clock = replay(stale_on=True)
        clock.t = RESUME_AT + ss.STALE_BOUND_S + 0.05
        sig.last_stall_rx = clock.t
        sig.handle((ss.KIND_STALL, False, 70, FRAME, 1200), clock.t)
        self.assertEqual(rig.calls.count("pause"), 2)

    def test_a_new_silence_inside_the_bound_pauses(self):
        rig, sig, clock = replay(stale_on=True)
        clock.t = 1.40                                     # onset 1.40 - 0.40 = 1.00 s: after the resume
        sig.last_stall_rx = clock.t
        sig.handle((ss.KIND_STALL, False, 80, FRAME + 20, 400), clock.t)
        self.assertEqual(rig.calls.count("pause"), 2)

    def test_the_flag_word(self):
        import os
        old = os.environ.pop(ss.STALE_FLAG_ENV, None)
        try:
            self.assertFalse(ss.StallSignal(B7.Rig().rec, 400, threaded=False)._stale_on)
            os.environ[ss.STALE_FLAG_ENV] = "yes"
            self.assertFalse(ss.StallSignal(B7.Rig().rec, 400, threaded=False)._stale_on)
            os.environ[ss.STALE_FLAG_ENV] = "1"
            self.assertTrue(ss.StallSignal(B7.Rig().rec, 400, threaded=False)._stale_on)
        finally:
            os.environ.pop(ss.STALE_FLAG_ENV, None)
            if old is not None:
                os.environ[ss.STALE_FLAG_ENV] = old


if __name__ == "__main__":
    unittest.main()
