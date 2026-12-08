#!/usr/bin/env python3
"""B424 (queue DK): a game's Move to runs the Switch here way, only with PRIVYHUB_SWITCH_SAVE_ASIDE, _ONE_CALL and
_WARM all on (read under PRIVYHUB_SWITCH and PRIVYHUB_CAST). Absent any one of them: today's move, join and stop.

    python3 -m unittest discover -s tests/b424_dk -v

B357's rig (the real games plugin, the real broker, the real switch) with a stand-in for B362's warm stream (its
own tests are B362's). Devices made up. Only the devices show the milliseconds.
"""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import move_fast  # noqa: E402

_spec = importlib.util.spec_from_file_location("b357_rig_b424", ROOT / "tests/b357_switch_fast/test_fast.py")
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

TV, TAB, PHONE, G1 = F.S.TV, F.TAB, F.PHONE, F.G1
WARM = {**F.ALL, "PRIVYHUB_SWITCH_WARM": "1"}
LESS = (
    {},
    F.ALL,                                                                   # no WARM
    {**F.ASIDE, "PRIVYHUB_SWITCH_WARM": "1"},                                # no ONE_CALL
    {**F.ONE, "PRIVYHUB_SWITCH_WARM": "1", "PRIVYHUB_SWITCH_INFLIGHT": "1"},  # no SAVE_ASIDE (so no warm at all)
)


def tearDownModule():
    F.tearDownModule()


class Probe:
    """B362's warm stream, stood in: what was held and re-aimed."""

    def __init__(self, hold_ok=True):
        self.calls: list[tuple] = []
        self.hold_ok = hold_ok

    def hold(self, stream, status):
        self.calls.append(("hold", bool((status or {}).get("paused"))))
        return self.hold_ok

    def start(self, stream, ip, port, pid, fresh):
        self.calls.append(("start",))
        stream.active = True
        return {"active": True, "warm": True}

    def stepping_status(self):
        return None

    def resumed(self):
        self.calls.append(("resumed",))


def rig(env, slow=None, probe=None):
    r = F.rig(env, slow)
    r.G._move_fast = move_fast if r.G._switch is not None else None
    if probe is not None and r.p._switch.warm is not None:
        r.p._switch.warm = probe
    stops: list[str] = []
    real = r.p._native_stream.stop
    r.p._native_stream.stop = lambda *a, **k: (stops.append("stop"), real())[1]
    r.stops = stops
    r.p._recovery.note_stream_start = lambda: None
    return r


def steps(r):
    return [x["step"] for x in r.rows("switch")]


def casts(r):
    return [x["step"] for x in r.rows("cast")]


class Absent(unittest.TestCase):
    def test_without_all_three_lines_the_move_is_todays(self):
        for env in LESS:
            with self.subTest(env=sorted(env)):
                r = rig(env)
                self.assertFalse(move_fast.on(r.p._switch))
                out = r.post(PHONE, "cast-move", target="dev-tab")
                self.assertTrue(out["ok"])
                self.assertTrue(F.kept(r))                          # kept inside the move's call, as today
                self.assertNotIn("move_fast", steps(r))
                self.assertEqual(r.stops, ["stop"])                 # the stream stopped by the move
                r.poll(TAB)
                r.launch(TAB, G1)
                self.assertNotIn("move_join", steps(r))

    def test_without_all_three_lines_the_menu_stop_is_todays(self):
        for env in LESS:
            with self.subTest(env=sorted(env)):
                r = rig(env)
                out = r.post(PHONE, "native-stream-stop")
                self.assertNotIn("held", out)
                self.assertEqual(r.stops, ["stop"])
                self.assertNotIn("menu_hold", steps(r))

    def test_the_rows_of_an_absent_move_are_todays(self):
        a, b = rig({}), rig({})
        a.post(PHONE, "cast-move", target="dev-tab")
        b.post(PHONE, "cast-move", target="dev-tab")
        strip = lambda rows: [{k: v for k, v in x.items() if k not in ("request",)} for x in rows]
        self.assertEqual(strip(a.rows("cast")), strip(b.rows("cast")))
        self.assertEqual(a.rows("switch"), [])


class MoveTheSwitchWay(unittest.TestCase):
    def test_told_first_held_not_stopped_saved_beside(self):
        slow = F.SlowSave(None)
        probe = Probe()
        r = rig(WARM, slow, probe)
        slow.emu = r.emu
        self.assertTrue(move_fast.on(r.p._switch))
        out = r.post(PHONE, "cast-move", target="dev-tab")
        self.assertTrue(out["ok"])
        self.assertEqual(out["text"], "Moved to Tablet")
        self.assertTrue(slow.started.wait(2))
        self.assertNotIn("save_ended", slow.order)               # answered while the save runs beside it
        self.assertEqual(probe.calls, [("hold", True)])           # the game paused, the stream held
        self.assertEqual(r.stops, [])
        self.assertFalse(r.emu.recovery)                         # never the recovery save
        self.assertEqual(r.p._cast_broker._notices["dev-phone"].kind, "moved")   # the first device told at once
        self.assertEqual(steps(r)[:1], ["move_fast"])
        self.assertEqual(r.rows("switch")[0]["told"], "first")
        self.assertIn("move_started", casts(r))
        r.poll(TAB)                                               # its very next poll picks it up
        self.assertIn("cast_picked", casts(r))
        j = r.launch(TAB, G1)
        self.assertTrue(j.get("cast_joined"))
        mj = [x for x in r.rows("switch") if x["step"] == "move_join"][0]
        self.assertEqual(mj["request"], out["move"])
        self.assertEqual(r.stops, [])                             # the join leaves the held stream
        st = r.post(TAB, "native-stream-start")
        self.assertTrue(st.get("warm"))
        self.assertEqual(probe.calls[-1], ("start",))
        slow.release.set()
        done = r.ready(TAB)
        self.assertEqual(done["cast_move"]["state"], "done")
        self.assertLess(slow.order.index("save_ended"), slow.order.index("resumed"))   # never resumed before it
        kept = [x for x in r.rows("switch") if x["step"] == "move_kept"][0]
        self.assertTrue(kept["ok"])

    def test_one_join_per_move(self):
        r = rig(WARM, probe=Probe())
        r.post(PHONE, "cast-move", target="dev-tab")
        r.poll(TAB)
        r.launch(TAB, G1)
        self.assertEqual(r.launch(TAB, G1)["refused"], "joined")    # B356's gate, as a switch's second join

    def test_a_failed_save_does_not_stop_the_move(self):
        slow = F.SlowSave(None, ok=False)
        r = rig(WARM, slow, Probe())
        slow.emu = r.emu
        r.post(PHONE, "cast-move", target="dev-tab")
        r.poll(TAB)
        r.launch(TAB, G1)
        r.post(TAB, "native-stream-start")
        slow.release.set()
        self.assertEqual(r.ready(TAB)["cast_move"]["state"], "done")
        kept = [x for x in r.rows("switch") if x["step"] == "move_kept"][0]
        self.assertFalse(kept["ok"])
        self.assertEqual(kept["why"], "kept_failed")

    def test_refusals_are_todays(self):
        for env in ({}, WARM):
            with self.subTest(env=sorted(env)):
                r = rig(env, probe=Probe())
                r.poll(TAB, menu=False)
                out = r.post(PHONE, "cast-move", target="dev-tab")
                self.assertEqual(out["refused"], "not_on_menu")
                self.assertEqual(out["text"], "Open PrivyHub on Tablet first.")
                out = r.post(TAB, "cast-move", target="dev-phone")
                self.assertEqual(out["refused"], "not_owner")

    def test_a_failed_pause_is_refused_as_today(self):
        texts = []
        for env in ({}, WARM):
            r = rig(env, probe=Probe())

            def boom():
                raise RuntimeError("no pause")
            r.p._emulator.pause = boom
            r.p._emulator.status = lambda: {"active": True, "paused": False, "game_id": G1["id"]}
            out = r.post(PHONE, "cast-move", target="dev-tab")
            texts.append((out["refused"], out["text"]))
            self.assertNotIn("move_fast", steps(r))
        self.assertEqual(texts[0], texts[1])


class MenuHold(unittest.TestCase):
    def test_the_owner_to_its_menu_with_a_device_able_to_take_it_holds(self):
        probe = Probe()
        r = rig(WARM, probe=probe)
        out = r.post(PHONE, "native-stream-stop")
        self.assertTrue(out["held"])
        self.assertTrue(out["paused"])
        self.assertEqual(r.stops, [])
        self.assertEqual(probe.calls, [("hold", True)])
        self.assertEqual(r.rows("switch")[-1]["step"], "menu_hold")

    def test_no_device_able_to_take_it_stops_as_today(self):
        probe = Probe()
        r = rig(WARM, probe=probe)
        for d in (TV, TAB):
            r.poll(d, menu=False)
        out = r.post(PHONE, "native-stream-stop")
        self.assertNotIn("held", out)
        self.assertEqual(r.stops, ["stop"])
        self.assertEqual(probe.calls, [])

    def test_a_hold_that_fails_stops_as_today(self):
        r = rig(WARM, probe=Probe(hold_ok=False))
        out = r.post(PHONE, "native-stream-stop")
        self.assertNotIn("held", out)
        self.assertEqual(r.stops, ["stop"])

    def test_then_the_move_and_its_start_are_warm(self):
        probe = Probe()
        r = rig(WARM, probe=probe)
        r.post(PHONE, "native-stream-stop")                       # the END box is on the menu
        r.post(PHONE, "cast-move", target="dev-tv")
        r.poll(TV)
        r.launch(TV, G1)
        self.assertTrue(r.post(TV, "native-stream-start").get("warm"))
        self.assertEqual(r.stops, [])
        self.assertEqual([c[0] for c in probe.calls], ["hold", "hold", "start"])

    def test_not_the_owner_no_hold(self):
        probe = Probe()
        r = rig(WARM, probe=probe)
        self.assertIsNone(move_fast.menu_hold(r.p._switch, r.p._native_stream, TAB, {"paused": True}))
        self.assertEqual(probe.calls, [])


class Rows(unittest.TestCase):
    def test_no_title_or_game_id_in_a_new_row(self):
        r = rig(WARM, probe=Probe())
        r.post(PHONE, "native-stream-stop")
        r.post(PHONE, "cast-move", target="dev-tab")
        r.poll(TAB)
        r.launch(TAB, G1)
        for x in r.rows("switch"):
            if x["step"] in ("move_fast", "move_join", "menu_hold", "move_kept"):
                flat = repr(x)
                self.assertNotIn(G1["id"], flat)
                self.assertNotIn(G1["title"], flat)


if __name__ == "__main__":
    unittest.main()
