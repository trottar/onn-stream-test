#!/usr/bin/env python3
"""B370 (queue DB): the hub's half of a warm join's fall-back. The app's warm join with no picture by its bound starts
again through its restart guard (`guard_end=1`): the hub's start, its warm hold spent, is today's fresh start inside
the same switch (the move still open, the device still the one joining). If that start has no picture either, the
app answers "failed" and the game goes back to the first device at once (the kept fail-fast line's path, B352).

    python3 -m unittest discover -s tests/b365_switch_last_seconds -v

B357's rig (the real games plugin and switch); the real `switch_warm.Warm` on DA's stand-in stream. Devices made up.
"""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import switch_warm  # noqa: E402

_spec = importlib.util.spec_from_file_location("b362_standins_b370", ROOT / "tests/b359_switch_three_seconds/test_b362_warm.py")
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)
F = B.F

TAB, PHONE, G1 = F.TAB, F.PHONE, F.G1
WARM_FF = {**B.WARM, "PRIVYHUB_SWITCH_FAIL_FAST": "1"}


def tearDownModule():
    B.tearDownModule()


class WarmProbe:
    """The real Warm's start (its hold spent after one start), around the rig's own stream."""

    def __init__(self):
        self.w, self.rows = B.warm()
        self.s = B.Stream(rate=7000)
        self.starts = []

    def hold(self, stream, status):
        return self.w.hold(self.s, status)

    def start(self, stream, ip, port, pid, fresh):
        def counted_fresh():
            self.starts.append("fresh")
            return fresh()
        out = self.w.start(self.s, B.SECOND, 50000, 7, counted_fresh)
        if out.get("warm"):
            self.starts.append("warm")
            stream.active = True
        return out

    def stepping_status(self):
        return self.w.stepping_status()

    def resumed(self):
        self.w.resumed()


class FallBack(unittest.TestCase):
    def _switched(self):
        r = F.rig(WARM_FF)
        probe = WarmProbe()
        r.p._switch.warm = probe
        r.p._recovery.note_stream_start = lambda: None
        ns = r.p._native_stream                         # the rig's stream: today's start, as a stand-in
        ns.start = lambda **k: (setattr(ns, "active", True), {"active": True, "fresh": True})[1]
        out = r.post(TAB, "cast-switch")
        self.assertTrue(out["ok"])
        self.assertTrue(r.post(TAB, "native-stream-start").get("warm"))
        return r, probe, out["move"]

    def test_the_second_start_is_fresh_inside_the_same_switch(self):
        r, probe, move = self._switched()
        # the app's fall-back: the same device starts again (its restart guard's start)
        r.post(TAB, "native-stream-start", guard_end="1")
        self.assertEqual(probe.starts, ["warm", "fresh"])
        st = r.get(PHONE, "status")["cast"]["switch"]
        self.assertEqual(st.get("moving", {}).get("here"), "away")   # still the same switch, moving away
        self.assertEqual(r.ready(TAB)["cast_move"]["state"], "done")  # its picture ends it as any switch

    def test_the_ready_reads_the_starts_answer_while_a_step_down_runs(self):
        r, probe, move = self._switched()
        probe.w._stepping = {"active": True, "warm": True}      # a step down holding the stream's lock

        def waits():
            raise AssertionError("the ready waited for the stream's lock")

        real = r.p._native_stream.status
        r.p._native_stream.status = waits
        self.assertEqual(r.ready(TAB)["native_stream"], {"active": True, "warm": True})
        r.p._native_stream.status = real

    def test_a_fresh_start_with_no_picture_gives_the_game_back_at_once(self):
        r, probe, move = self._switched()
        r.post(TAB, "native-stream-start", guard_end="1")
        out = r.post(TAB, "cast-answer", request=move, answer="failed")
        self.assertIn("didn't start it", out["text"])
        notice = r.post(PHONE, "cast-status")["notice"]
        self.assertTrue(notice["resume"])
        self.assertIn("switch_join_failed", [x["step"] for x in r.rows("switch")])
        self.assertTrue(r.get(PHONE, "status")["cast"]["owned_here"])


if __name__ == "__main__":
    unittest.main()
