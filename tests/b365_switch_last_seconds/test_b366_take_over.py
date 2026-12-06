#!/usr/bin/env python3
"""B366 (queue DB): "Move it here" — a launch of the running game with take_over=1 from a device that does not own it —
is a switch under PRIVYHUB_SWITCH_INFLIGHT: the moving word and the notice first, the pause (the warm hold under WARM),
the join in the launch's own answer, the switch's rows (`by=take_over`). A take-over of another game stays the
question's path and ends the first game as before. Absent: tonight's launch path.

    python3 -m unittest discover -s tests/b365_switch_last_seconds -v

B357's rig (the real games plugin, the real broker on a hand-driven clock). Devices and games made up.
"""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

_spec = importlib.util.spec_from_file_location("b357_rig_b366", ROOT / "tests/b357_switch_fast/test_fast.py")
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

TV, TAB, PHONE, G1 = F.TV, F.TAB, F.PHONE, F.G1
G2 = {"id": "g-two", "title": "Game Two", "system": "psx", "relative_path": "y"}
INFLIGHT = {"PRIVYHUB_SWITCH_INFLIGHT": "1"}


def tearDownModule():
    F.tearDownModule()


def sw_steps(r):
    return [x["step"] for x in r.rows("switch")]


class TakeOverIsASwitch(unittest.TestCase):
    def check(self, env):
        r = F.rig(env)
        seen = {}
        real_join = r.p._cast_join

        def join(*a, **k):                     # what the first device can already read when the join begins
            seen["notice"] = (r.post(PHONE, "cast-status").get("notice") or {}).get("text")
            seen["moving"] = r.get(PHONE, "status")["cast"]["switch"].get("moving", {}).get("here")
            seen["paused"] = r.emu.paused
            return real_join(*a, **k)

        r.p._cast_join = join
        out = r.launch(TAB, G1, take_over="1")
        self.assertTrue(out["cast_joined"])
        self.assertEqual(out["take_over"], "switch")
        self.assertEqual(out["switch"], out["move"])
        self.assertEqual(seen, {"notice": "Moved to Tablet", "moving": "away", "paused": True})
        self.assertEqual([x for x in r.emu.log if x[0] in ("launch", "same")], [("launch", "g-one")])  # no start
        started = [x for x in r.rows("switch") if x["step"] == "switch_started"]
        self.assertEqual(len(started), 1)
        self.assertEqual(started[0]["by"], "take_over")
        one = [x for x in r.rows("switch") if x["step"] == "switch_one_call"]
        self.assertEqual([(x["ok"], x["by"]) for x in one], [(True, "take_over")])
        self.assertIn("pads_ms", one[0])                         # the join's parts (B361's re-aim: its own tests)
        self.assertNotIn("ownership_taken", [x["step"] for x in r.rows("cast")])
        # the first device's own stream start is refused in words while the game moves; the second's picture ends it
        with self.assertRaises(RuntimeError):
            r.post(PHONE, "native-stream-start")
        self.assertEqual(r.ready(TAB)["cast_move"]["state"], "done")
        self.assertTrue(r.get(TAB, "status")["cast"]["owned_here"])
        return r

    def test_inflight_alone(self):
        self.check(INFLIGHT)

    def test_with_the_aside_and_one_call(self):
        r = self.check(F.ALL)
        self.assertIn("switch_paused", sw_steps(r))

    def test_a_second_take_over_of_the_same_switch_is_not_a_second_switch(self):
        r = F.rig(INFLIGHT)
        r.launch(TAB, G1, take_over="1")
        out = r.launch(TAB, G1, take_over="1")                  # its pending move: B356's joined answer
        self.assertEqual(out.get("refused"), "joined")
        self.assertEqual(sw_steps(r).count("switch_started"), 1)

    def test_a_failed_join_gives_the_game_back_at_once(self):
        r = F.rig(F.ALL)

        def broken(*a, **k):
            raise RuntimeError("The hub couldn't set up this device's controllers. Try again.")

        r.p._cast_join = broken
        with self.assertRaises(Exception):
            r.launch(TAB, G1, take_over="1")
        notice = r.post(PHONE, "cast-status")["notice"]
        self.assertTrue(notice["resume"])
        self.assertIn("didn't start it", notice["text"])
        one = [x for x in r.rows("switch") if x["step"] == "switch_one_call"]
        self.assertEqual([x["ok"] for x in one], [False])
        self.assertTrue(r.get(PHONE, "status")["cast"]["owned_here"])


class NotASwitch(unittest.TestCase):
    def test_another_game_stays_the_question_and_ends_the_first(self):
        r = F.rig(INFLIGHT)
        r.launch(TAB, G2, take_over="1")
        self.assertNotIn("switch_started", sw_steps(r))
        self.assertEqual(r.emu.game, "g-two")
        self.assertIn("ownership_taken", [x["step"] for x in r.rows("cast")])

    def test_the_owner_itself_is_not_a_take_over(self):
        r = F.rig(INFLIGHT)
        r.launch(PHONE, G1, take_over="1")
        self.assertNotIn("switch_started", sw_steps(r))

    def test_absent_is_tonights_launch_path(self):
        r = F.rig({})
        out = r.launch(TAB, G1, take_over="1")
        self.assertTrue(out["cast_joined"])
        self.assertNotIn("take_over", out)
        self.assertEqual(sw_steps(r), [])
        self.assertIn("ownership_taken", [x["step"] for x in r.rows("cast")])
        self.assertTrue(r.get(TAB, "status")["cast"]["owned_here"])   # owner at once, as tonight


if __name__ == "__main__":
    unittest.main()
