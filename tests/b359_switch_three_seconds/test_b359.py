#!/usr/bin/env python3
"""B359 (queue DA): the hub's half of a tap on a game moving away. With `PRIVYHUB_SWITCH_INFLIGHT=1` the first device's
Switch here during its own switch away is answered with the moving words ("moving", "It's moving to <name>."), never
`owned_here` (which the app had turned into a 1.3-s stream screen: the fast proof's 5). Absent = today's answer.

    python3 -m unittest discover -s tests/b359_switch_three_seconds -v

B346's rig through B357's (the real games plugin, the real broker on a hand-driven clock). Devices made up.
"""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import switch  # noqa: E402

_spec = importlib.util.spec_from_file_location("b357_rig", ROOT / "tests/b357_switch_fast/test_fast.py")
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

TV, TAB, PHONE, G1 = F.TV, F.TAB, F.PHONE, F.G1
INFLIGHT = {"PRIVYHUB_SWITCH_INFLIGHT": "1"}


def tearDownModule():
    F.tearDownModule()


class TapOnAGameMovingAway(unittest.TestCase):
    def test_proof_row_5_the_first_devices_switch_here_gets_the_moving_words(self):
        r = F.rig(INFLIGHT)
        self.assertTrue(r.post(TAB, "cast-switch")["ok"])          # the other device pulls it (17:04:44Z)
        self.assertEqual(r.get(PHONE, "status")["cast"]["switch"]["moving"]["here"], "away")
        for _ in range(3):                                          # the preview, the title, the game's Resume
            out = r.post(PHONE, "cast-switch")
            self.assertFalse(out["ok"])
            self.assertEqual(out["refused"], "moving")
            self.assertEqual(out["text"], "It's moving to Tablet.")
        self.assertEqual([x["reason"] for x in r.rows("switch") if x["step"] == "switch_refused"], ["moving"] * 3)
        # no stream opened on it, and its start would still be refused in words
        with self.assertRaises(RuntimeError):
            r.post(PHONE, "native-stream-start")
        # the switch goes on: the other device joins and its picture makes it the owner
        r.launch(TAB, G1)
        self.assertEqual(r.ready(TAB)["cast_move"]["state"], "done")
        out = r.post(PHONE, "cast-switch")                           # after the switch: an ordinary Switch here
        self.assertTrue(out["ok"])

    def test_a_third_device_still_hears_busy(self):
        r = F.rig(INFLIGHT)
        r.poll(TV)
        r.post(TAB, "cast-switch")
        self.assertEqual(r.post(TV, "cast-switch")["refused"], "busy")

    def test_absent_todays_answer(self):
        r = F.rig({})
        r.post(TAB, "cast-switch")
        self.assertEqual(r.post(PHONE, "cast-switch")["refused"], "owned_here")


if __name__ == "__main__":
    unittest.main()
