#!/usr/bin/env python3
"""B352 (queue CY): a join that cannot start gives the game back at once — `PRIVYHUB_SWITCH_FAIL_FAST=1`, read only
with PRIVYHUB_SWITCH (and PRIVYHUB_CAST). Absent = tonight's hub: `cast-answer` is the cast plugin's own.

    python3 -m unittest discover -s tests/b352_switch_fail_fast -v

B346's rig (the real games plugin, the real broker on a hand-driven clock, the real switch). Devices made up.
"""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import cast  # noqa: E402
import switch  # noqa: E402

_spec = importlib.util.spec_from_file_location("b346_rig", ROOT / "tests/b346_switch/test_switch.py")
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)

TV, TAB, PHONE, LEGACY = S.TV, S.TAB, S.PHONE, S.LEGACY
G1 = S.G1
ON = {"PRIVYHUB_SWITCH_FAIL_FAST": "1"}


def rig(environ):
    r = S.Rig(on=True)
    r.p._switch = switch.Switch(r.p._cast_broker, r.p._recovery._log, environ=environ)
    for d in S.DEVICES:
        r.poll(d)
    r.launch(PHONE, G1)
    r.ready(PHONE)
    out = r.post(TAB, "cast-switch")
    assert out["ok"], out
    return r, out["move"]


def tearDownModule():
    S.tearDownModule()


class Flag(unittest.TestCase):
    def test_only_exactly_one(self):
        self.assertFalse(switch.fail_fast_enabled({}))
        self.assertFalse(switch.fail_fast_enabled({"PRIVYHUB_SWITCH_FAIL_FAST": "true"}))
        self.assertFalse(switch.fail_fast_enabled({"PRIVYHUB_SWITCH_FAIL_FAST": "0"}))
        self.assertTrue(switch.fail_fast_enabled({"PRIVYHUB_SWITCH_FAIL_FAST": " 1 "}))


class Absent(unittest.TestCase):
    """Tonight's hub: the status says no `fail_fast`, so the app never answers a failed join (the 45-s bound tells the
    first device); were it answered, the move would close and nobody would be told — why the app asks the status."""

    def test_the_status_says_no_fail_fast(self):
        r, _ = rig({})
        self.assertEqual(r.get(TAB, "status")["cast"]["switch"], {"v": 1})

    def test_the_answer_is_the_cast_plugins_own(self):
        r, move = rig({})
        before = len(r.p._recovery.rows)
        out = r.post(TAB, "cast-answer", request=move, answer="failed")
        self.assertEqual(out["state"], "failed")
        self.assertEqual(r.post(PHONE, "cast-status")["notice"]["kind"], "moved")    # no RESUME offered
        self.assertEqual(r.rows("switch")[-1]["step"], "switch_started")
        self.assertFalse([x for x in r.p._recovery.rows[before:] if x.get("step") == "switch_join_failed"])


class On(unittest.TestCase):
    def test_the_status_says_fail_fast(self):
        r, _ = rig(ON)
        self.assertEqual(r.get(TAB, "status")["cast"]["switch"], {"v": 1, "fail_fast": 1})

    def test_a_failed_join_gives_the_game_back_at_once(self):
        r, move = rig(ON)
        out = r.post(TAB, "cast-answer", request=move, answer="failed")
        self.assertEqual(out["state"], "failed")
        self.assertEqual(out["text"], "Tablet didn't start it. The game is paused here.")
        note = r.post(PHONE, "cast-status")["notice"]
        self.assertEqual(note["kind"], "move_failed")
        self.assertTrue(note["resume"])
        self.assertEqual(note["text"], "Tablet didn't start it. The game is paused here.")
        self.assertEqual(note["request"], move)
        # still the phone's, paused and kept; the tablet does not own it
        self.assertTrue(r.get(PHONE, "status")["cast"]["owned_here"])
        self.assertFalse(r.get(TAB, "status")["cast"]["owned_here"])
        self.assertTrue(r.emu.paused)
        rows = [x for x in r.rows("switch") if x["step"] == "switch_join_failed"]
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]["from_name"], rows[0]["to_name"]), ("Phone", "Tablet"))
        # the clock's own 45-s bound adds nothing after it (the move is closed): one notice
        r.clock.t += cast.MOVE_S + 1
        self.assertEqual(r.post(PHONE, "cast-status")["notice"]["kind"], "move_failed")
        # the switch is free again at once (no "busy")
        r.poll(TAB)
        self.assertTrue(r.post(TAB, "cast-switch")["ok"])

    def test_the_owners_resume_after_it(self):
        r, move = rig(ON)
        r.post(TAB, "cast-answer", request=move, answer="failed")
        r.launch(PHONE, G1)
        r.ready(PHONE)
        self.assertFalse(r.emu.paused)
        self.assertTrue(r.get(PHONE, "status")["cast"]["owned_here"])

    def test_anything_else_is_the_cast_plugins_own(self):
        r, move = rig(ON)
        # the wrong device, an unknown id, a second answer: the plugin's own (refused / the closed state)
        self.assertEqual(r.post(TV, "cast-answer", request=move, answer="failed")["refused"], "unknown_request")
        self.assertEqual(r.post(TAB, "cast-answer", request="nope", answer="failed")["refused"], "unknown_request")
        self.assertEqual(r.post(PHONE, "cast-status")["notice"]["kind"], "moved")
        r.post(TAB, "cast-answer", request=move, answer="failed")
        again = r.post(TAB, "cast-answer", request=move, answer="failed")
        self.assertEqual(again["state"], "failed")
        self.assertEqual(len([x for x in r.rows("switch") if x["step"] == "switch_join_failed"]), 1)

    def test_a_started_join_is_untouched(self):
        r, move = rig(ON)
        r.launch(TAB, G1)
        rd = r.ready(TAB)
        self.assertEqual(rd["cast_move"]["state"], "done")
        out = r.post(TAB, "cast-answer", request=move, answer="failed")   # late, after the picture: closed already
        self.assertNotEqual(out.get("text"), "Tablet didn't start it. The game is paused here.")
        self.assertTrue(r.get(TAB, "status")["cast"]["owned_here"])
        self.assertFalse([x for x in r.rows("switch") if x["step"] == "switch_join_failed"])


if __name__ == "__main__":
    unittest.main()
