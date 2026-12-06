#!/usr/bin/env python3
"""B357 (queue CZ): a faster switch, each cut behind its own line (read only with PRIVYHUB_SWITCH and PRIVYHUB_CAST):
`PRIVYHUB_SWITCH_SAVE_ASIDE=1` (the kept save beside the switch, outside the broker's lock; never a resume before it
ends; a failed save gives the game back with words) and `PRIVYHUB_SWITCH_ONE_CALL=1` (the switch's answer carries the
join). Each alone, both together, and with B356's line; absent = today.

    python3 -m unittest discover -s tests/b357_switch_fast -v

B346's rig (the real games plugin, the real broker on a hand-driven clock, the real switch). Devices made up.
"""

from __future__ import annotations

import importlib.util
import sys
import threading
import time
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
ASIDE = {"PRIVYHUB_SWITCH_SAVE_ASIDE": "1"}
ONE = {"PRIVYHUB_SWITCH_ONE_CALL": "1"}
BOTH = {**ASIDE, **ONE}
ALL = {**BOTH, "PRIVYHUB_SWITCH_INFLIGHT": "1"}


class SlowSave:
    """The emulator's kept save, held until the test lets it end (or fails it)."""

    def __init__(self, emu, ok=True):
        self.emu, self.ok = emu, ok
        self.started = threading.Event()
        self.release = threading.Event()
        self.order: list[str] = []

    def __call__(self):
        self.started.set()
        self.order.append("save_started")
        self.release.wait(5)
        self.order.append("save_ended")
        if not self.ok:
            raise RuntimeError("the save failed")
        self.emu.switch_kept = True                 # B389 (queue DF): a switch's kept save is in its own place
        self.emu.log.append(("switch_save",))
        return {"ok": True}


def rig(environ, slow=None):
    r = S.Rig(on=True)
    r.p._switch = switch.Switch(r.p._cast_broker, r.p._recovery._log, environ=environ)
    for d in S.DEVICES:
        r.poll(d)
    r.launch(PHONE, G1)
    r.ready(PHONE)
    if slow is not None:
        r.p._emulator.save_switch_state = slow     # B389: the switch's own save (used only under SAVE_ASIDE)
    real_resume = r.p._emulator.resume

    def resume():
        if slow is not None:
            slow.order.append("resumed")
        return real_resume()

    r.p._emulator.resume = resume
    return r


def kept(r):
    """A kept save present: the recovery's (without SAVE_ASIDE) or, under it, the switch's own (B389)."""
    return bool(r.emu.recovery or getattr(r.emu, "switch_kept", False))


def steps(r):
    return [x["step"] for x in r.rows("switch")]


def tearDownModule():
    S.tearDownModule()


class Flags(unittest.TestCase):
    def test_only_exactly_one(self):
        for fn, name in ((switch.save_aside_enabled, "PRIVYHUB_SWITCH_SAVE_ASIDE"),
                         (switch.one_call_enabled, "PRIVYHUB_SWITCH_ONE_CALL")):
            self.assertFalse(fn({}))
            self.assertFalse(fn({name: "true"}))
            self.assertTrue(fn({name: "1"}))

    def test_the_status_says_each_only_with_its_line(self):
        self.assertEqual(rig({}).get(TAB, "status")["cast"]["switch"], {"v": 1})
        self.assertEqual(rig(ASIDE).get(TAB, "status")["cast"]["switch"], {"v": 1, "save_aside": 1})
        self.assertEqual(rig(ONE).get(TAB, "status")["cast"]["switch"], {"v": 1, "one_call": 1})


class Absent(unittest.TestCase):
    def test_the_save_runs_under_the_switch_and_no_join_in_the_answer(self):
        r = rig({})
        out = r.post(TAB, "cast-switch")
        self.assertTrue(r.emu.recovery)                       # saved before the answer, as tonight
        self.assertNotIn("join", out)
        self.assertEqual(r.rows("switch")[-1]["kept"], True)
        self.assertEqual(steps(r), ["switch_started"])


class SaveAside(unittest.TestCase):
    def test_answer_first_the_save_beside_polls_not_held(self):
        slow = SlowSave(None)
        r = rig(ASIDE, slow)
        slow.emu = r.emu
        out = r.post(TAB, "cast-switch")
        self.assertTrue(out["ok"])                             # answered while the save still runs
        self.assertTrue(slow.started.wait(2))
        self.assertFalse(kept(r))
        self.assertEqual(r.post(PHONE, "cast-status")["notice"]["text"], "Moved to Tablet")   # the first told
        self.assertIn("pickup", r.poll(TAB))                   # a poll answered: the broker's lock is not held
        self.assertTrue(r.launch(TAB, G1)["cast_joined"])      # the join begins while it runs
        self.assertTrue(r.emu.paused)
        slow.release.set()
        rd = r.ready(TAB)
        self.assertEqual(rd["cast_move"]["state"], "done")
        self.assertEqual(slow.order, ["save_started", "save_ended", "resumed"])
        # B360 (queue DA): the pause's own row after the notice
        self.assertEqual(steps(r), ["switch_started", "switch_paused", "switch_kept", "switch_resume_waited"])
        self.assertFalse(kept(r))                        # discarded at the picture, as tonight

    def test_never_resumed_before_the_save_ends(self):
        slow = SlowSave(None)
        r = rig(ASIDE, slow)
        slow.emu = r.emu
        r.post(TAB, "cast-switch")
        r.launch(TAB, G1)
        box = {}
        t = threading.Thread(target=lambda: box.update(rd=r.ready(TAB)))
        t.start()
        time.sleep(0.2)
        self.assertTrue(t.is_alive())                           # the ready waits on the save
        self.assertTrue(r.emu.paused)
        self.assertNotIn("resumed", slow.order)
        slow.release.set()
        t.join(3)
        self.assertEqual(box["rd"]["cast_move"]["state"], "done")
        self.assertEqual(slow.order[-1], "resumed")

    def test_a_failed_save_gives_the_game_back_with_words(self):
        slow = SlowSave(None, ok=False)
        r = rig(ASIDE, slow)
        slow.emu = r.emu
        r.post(TAB, "cast-switch")
        r.launch(TAB, G1)
        slow.release.set()
        for _ in range(50):
            if "switch_kept" in steps(r):
                break
            time.sleep(0.02)
        note = r.post(PHONE, "cast-status")["notice"]
        self.assertEqual(note["kind"], "move_failed")
        self.assertTrue(note["resume"])
        self.assertIn("couldn't keep the game", note["text"])
        self.assertTrue(r.get(PHONE, "status")["cast"]["owned_here"])
        out = r.ready(TAB)                                      # the second's ready: ignored, the game not resumed
        self.assertEqual(out.get("ignored"), "not_owner")
        self.assertTrue(r.emu.paused)
        r.launch(PHONE, G1)                                     # RESUME on the first
        r.ready(PHONE)
        self.assertFalse(r.emu.paused)

    def test_a_save_that_does_not_end_gives_the_game_back(self):
        slow = SlowSave(None)
        r = rig(ASIDE, slow)
        slow.emu = r.emu
        r.post(TAB, "cast-switch")
        r.launch(TAB, G1)
        old = switch.SAVE_WAIT_S
        switch.SAVE_WAIT_S = 0.1
        try:
            with self.assertRaises(RuntimeError) as cm:
                r.ready(TAB)
        finally:
            switch.SAVE_WAIT_S = old
            slow.release.set()
        self.assertIn("paused on Phone", str(cm.exception))
        self.assertTrue(r.emu.paused)
        self.assertEqual(r.post(PHONE, "cast-status")["notice"]["kind"], "move_failed")


class OneCall(unittest.TestCase):
    def test_the_answer_carries_the_join(self):
        r = rig(ONE)
        out = r.post(TAB, "cast-switch")
        self.assertTrue(out["join"]["cast_joined"])
        self.assertTrue(out["join"]["active"] and out["join"]["paused"])
        self.assertEqual(len([x for x in r.rows("cast") if x.get("step") == "move_joined"]), 1)
        self.assertEqual(steps(r), ["switch_started", "switch_one_call"])
        self.assertEqual(r.ready(TAB)["cast_move"]["state"], "done")

    def test_a_join_that_fails_says_so_and_the_bound_gives_it_back(self):
        r = rig(ONE)
        r.p._native_stream.ensure_game_controller = lambda ip: (_ for _ in ()).throw(RuntimeError("pads"))
        out = r.post(TAB, "cast-switch")
        self.assertTrue(out["ok"])
        self.assertNotIn("join", out)
        self.assertIn("controllers", out["join_error"])
        r.clock.t += cast.MOVE_S + 1
        self.assertEqual(r.post(PHONE, "cast-status")["notice"]["kind"], "move_failed")

    def test_with_the_inflight_line_a_launch_after_it_is_a_second_join(self):
        r = rig({**ONE, "PRIVYHUB_SWITCH_INFLIGHT": "1"})
        r.post(TAB, "cast-switch")
        self.assertEqual(r.launch(TAB, G1)["refused"], "joined")


class AllThree(unittest.TestCase):
    def test_the_order_of_events(self):
        slow = SlowSave(None)
        r = rig(ALL, slow)
        slow.emu = r.emu
        out = r.post(TAB, "cast-switch")
        self.assertTrue(out["join"]["cast_joined"])            # answered with the join while the save runs
        self.assertTrue(out["join"]["paused"])
        self.assertFalse(kept(r))
        self.assertFalse(r.get(PHONE, "status")["cast"]["owned_here"])   # B356: "not here" at once
        slow.release.set()
        self.assertEqual(r.ready(TAB)["cast_move"]["state"], "done")
        self.assertEqual(slow.order, ["save_started", "save_ended", "resumed"])
        self.assertEqual(steps(r)[0], "switch_started")
        self.assertEqual(set(steps(r)), {"switch_started", "switch_paused", "switch_one_call", "switch_kept",
                                         "switch_resume_waited"})   # B360: switch_paused
        self.assertFalse(kept(r))

    def test_dont_save_after_a_failed_switch_drops_the_save_made_beside(self):
        slow = SlowSave(None)
        r = rig(ALL, slow)
        slow.emu = r.emu
        r.post(TAB, "cast-switch")
        slow.release.set()
        for _ in range(50):
            if "switch_kept" in steps(r):
                break
            time.sleep(0.02)
        r.clock.t += cast.MOVE_S + 1
        r.post(PHONE, "stop")
        self.assertFalse(kept(r))


if __name__ == "__main__":
    unittest.main()
