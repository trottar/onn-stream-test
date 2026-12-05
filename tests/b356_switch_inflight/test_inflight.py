#!/usr/bin/env python3
"""B356 (queue CZ): a switch in flight — `PRIVYHUB_SWITCH_INFLIGHT=1`, read only with PRIVYHUB_SWITCH (and
PRIVYHUB_CAST). Absent = tonight's hub: the same answers, the same status.

    python3 -m unittest discover -s tests/b356_switch_inflight -v

Each of the 12-05 app proof's four rows not met is replayed (evidence/SWITCH_APP_PROOF_2026-12-05.md, checks 1/3, 5,
10 and 17): the status the late bar read, the first device's stream start answered 200, the restarted app's second
join, and the kept save left after Don't Save. B346's rig (the real games plugin, the real broker on a hand-driven
clock, the real switch). Devices made up.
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

TV, TAB, PHONE = S.TV, S.TAB, S.PHONE
G1 = S.G1
ON = {"PRIVYHUB_SWITCH_INFLIGHT": "1"}


def rig(environ, switched=True):
    r = S.Rig(on=True)
    r.p._switch = switch.Switch(r.p._cast_broker, r.p._recovery._log, environ=environ)
    for d in S.DEVICES:
        r.poll(d)
    r.launch(PHONE, G1)
    r.ready(PHONE)
    move = None
    if switched:
        out = r.post(TAB, "cast-switch")
        assert out["ok"], out
        move = out["move"]
    return r, move


def start_words(r, who):
    """The stream start's answer as the app reads it: None = not refused by the hub's words (tonight's 200)."""
    try:
        r.post(who, "native-stream-start")
    except RuntimeError as exc:
        if "This game is playing on" in str(exc):
            return str(exc)
    except Exception:
        pass        # the rig's fake stream has no start: past every guard = tonight's answer
    return None


def tearDownModule():
    S.tearDownModule()


class Flag(unittest.TestCase):
    def test_only_exactly_one(self):
        for v in ("", "0", "true", "yes", "2"):
            self.assertFalse(switch.inflight_enabled({"PRIVYHUB_SWITCH_INFLIGHT": v}))
        self.assertTrue(switch.inflight_enabled({"PRIVYHUB_SWITCH_INFLIGHT": " 1 "}))
        self.assertFalse(switch.inflight_enabled({}))


class Absent(unittest.TestCase):
    """Tonight's hub, the four rows as the proof saw them."""

    def test_row1_the_status_still_says_owned_here(self):
        r, _ = rig({})
        st = r.get(PHONE, "status")["cast"]
        self.assertTrue(st["owned_here"])
        self.assertEqual(st["switch"], {"v": 1})

    def test_row5_the_first_devices_start_is_let_through(self):
        r, _ = rig({})
        self.assertIsNone(start_words(r, PHONE))
        r.ready(PHONE)                                 # and its ready resumes the game being switched away
        self.assertFalse(r.emu.paused)

    def test_row10_a_second_join_joins_again(self):
        r, _ = rig({})
        self.assertTrue(r.launch(TAB, G1)["cast_joined"])
        self.assertTrue(r.launch(TAB, G1)["cast_joined"])
        self.assertEqual(len([x for x in r.rows("cast") if x.get("step") == "move_joined"]), 2)

    def test_row17_dont_save_leaves_the_kept_save(self):
        r, _ = rig({})
        r.clock.t += cast.MOVE_S + 1
        r.post(PHONE, "cast-status")
        r.post(PHONE, "stop")
        self.assertTrue(r.emu.recovery)                # offered at the next start as "The stream was lost …"

    def test_no_pickup_mark(self):
        r, move = rig({})
        self.assertNotIn("switch", r.poll(TAB)["pickup"])


class Row1TheStatusSaysMoving(unittest.TestCase):
    def test_first_away_second_coming_third_busy(self):
        r, move = rig(ON)
        first = r.get(PHONE, "status")["cast"]
        self.assertFalse(first["owned_here"])                       # "not here" at once
        self.assertEqual(first["owner_name"], "Tablet")
        self.assertEqual(first["switch"]["moving"], {"here": "away", "to_name": "Tablet", "from_name": "Phone",
                                                     "request": move})
        self.assertEqual(first["switch"]["inflight"], 1)
        self.assertEqual(r.get(TAB, "status")["cast"]["switch"]["moving"]["here"], "coming")
        self.assertEqual(r.get(TV, "status")["cast"]["switch"]["moving"]["here"], "busy")

    def test_ends_at_the_picture(self):
        r, _ = rig(ON)
        r.launch(TAB, G1)
        r.ready(TAB)
        for who in (PHONE, TAB, TV):
            self.assertNotIn("moving", r.get(who, "status")["cast"]["switch"])
        self.assertTrue(r.get(TAB, "status")["cast"]["owned_here"])
        self.assertFalse(r.get(PHONE, "status")["cast"]["owned_here"])

    def test_the_give_back_makes_it_the_owner_again_in_one_step(self):
        r, _ = rig(ON)
        r.clock.t += cast.MOVE_S + 1
        st = r.get(PHONE, "status")["cast"]
        self.assertTrue(st["owned_here"])
        self.assertNotIn("moving", st["switch"])
        self.assertIsNone(start_words(r, PHONE))                    # its RESUME's start goes
        r.ready(PHONE)
        self.assertFalse(r.emu.paused)
        self.assertFalse(r.emu.recovery)

    def test_a_move_says_moving_too(self):
        r, _ = rig(ON, switched=False)
        out = r.post(PHONE, "cast-move", target="dev-tv")
        self.assertTrue(out["ok"], out)
        self.assertEqual(r.get(PHONE, "status")["cast"]["switch"]["moving"]["here"], "away")
        self.assertEqual(r.get(TV, "status")["cast"]["switch"]["moving"]["here"], "coming")


class Row5TheFirstDevicesStartIsRefused(unittest.TestCase):
    def test_refused_in_words_from_switch_started(self):
        r, _ = rig(ON)
        words = start_words(r, PHONE)
        self.assertTrue(words.startswith("This game is playing on Tablet."), words)
        self.assertEqual(r.rows("switch")[-1]["step"], "not_owner")
        self.assertEqual(r.rows("switch")[-1]["moving"], 1)

    def test_its_heartbeat_ready_and_stop_are_answered_not_owner(self):
        r, _ = rig(ON)
        r.p._native_stream.active = True
        for call in ("native-stream-heartbeat", "native-stream-ready", "native-stream-desync"):
            out = r.post(PHONE, call)
            self.assertEqual((out["ignored"], out["owner_name"]), ("not_owner", "Tablet"), call)
        self.assertEqual(r.post(PHONE, "native-stream-stop")["ignored"], "not_owner")
        self.assertTrue(r.emu.paused)                               # never resumed by the device it left
        self.assertTrue(r.p._native_stream.active)                  # the second's stream not stopped by the first

    def test_the_second_device_may_start(self):
        r, _ = rig(ON)
        self.assertIsNone(start_words(r, TAB))


class Row10OneJoinPerSwitch(unittest.TestCase):
    def test_a_second_join_is_refused_in_words(self):
        r, move = rig(ON)
        self.assertTrue(r.launch(TAB, G1)["cast_joined"])
        out = r.launch(TAB, G1)                                     # the restarted app's first poll's join
        self.assertEqual(out["refused"], "joined")
        self.assertIn("goes back to Phone", out["text"])
        self.assertEqual(len([x for x in r.rows("cast") if x.get("step") == "move_joined"]), 1)
        self.assertEqual(r.rows("switch")[-1]["step"], "join_refused")
        self.assertEqual(r.ready(TAB)["cast_move"]["state"], "done")    # the first join still finishes it

    def test_the_pickup_of_a_switch_says_so(self):
        r, move = rig(ON)
        pick = r.poll(TAB)["pickup"]
        self.assertEqual((pick["request"], pick["switch"]), (move, 1))

    def test_a_moves_pickup_is_not_marked(self):
        r, _ = rig(ON, switched=False)
        r.post(PHONE, "cast-move", target="dev-tv")
        self.assertNotIn("switch", r.poll(TV)["pickup"])

    def test_the_next_switch_joins_again(self):
        r, _ = rig(ON)
        r.launch(TAB, G1)
        r.ready(TAB)
        r.poll(PHONE)
        self.assertTrue(r.post(PHONE, "cast-switch")["ok"])
        self.assertTrue(r.launch(PHONE, G1)["cast_joined"])


class Row17DontSaveDropsTheKeptSave(unittest.TestCase):
    def test_after_a_failed_switch(self):
        r, _ = rig(ON)
        r.clock.t += cast.MOVE_S + 1
        self.assertEqual(r.post(PHONE, "cast-status")["notice"]["kind"], "move_failed")
        r.post(PHONE, "stop")                                       # END → Don't Save
        self.assertFalse(r.emu.recovery)
        self.assertEqual([e for e in r.emu.log if e[0] in ("recovery_discard", "stop")][:2],
                         [("recovery_discard",), ("stop", "g-one")])
        self.assertEqual(r.rows("switch")[-1]["step"], "kept_dropped")

    def test_after_a_failed_move(self):
        r, _ = rig(ON, switched=False)
        r.post(PHONE, "cast-move", target="dev-tv")
        r.clock.t += cast.MOVE_S + 1
        r.post(PHONE, "stop")
        self.assertFalse(r.emu.recovery)

    def test_a_done_switch_or_a_resume_leaves_a_later_save_alone(self):
        r, _ = rig(ON)
        r.clock.t += cast.MOVE_S + 1
        r.launch(PHONE, G1)
        r.ready(PHONE)                                              # RESUME: the kept save goes as tonight
        r.emu.recovery = True                                       # a later stall's own save
        r.post(PHONE, "stop")
        self.assertTrue(r.emu.recovery)                             # never dropped by a switch long done
        self.assertFalse([x for x in r.rows("switch") if x["step"] == "kept_dropped"])

    def test_another_device_still_may_not_end_it(self):
        r, _ = rig(ON)
        r.clock.t += cast.MOVE_S + 1
        self.assertEqual(r.post(TV, "stop")["refused"], "not_owner")
        self.assertTrue(r.emu.recovery)


if __name__ == "__main__":
    unittest.main()
