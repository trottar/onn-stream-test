#!/usr/bin/env python3
"""B346: Switch here between any devices, the target list with reasons, owner-only calls
(`PRIVYHUB_SWITCH=1` under `PRIVYHUB_CAST=1`; absent = tonight's hub).

    python3 -m unittest discover -s tests/b346_switch -v

B332's rig (the real games plugin over a fake emulator, stream and recovery log; the real broker on a hand-driven clock)
with the real switch beside it. The fake emulator refuses a second start as the real manager does (`cast.MANAGER_BUSY`).
Devices: a TV box, a tablet and a phone, paired; an unpaired LAN client. No address, title or game id in a row.
"""

from __future__ import annotations

import importlib.util
import itertools
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import cast  # noqa: E402
import switch  # noqa: E402

_spec = importlib.util.spec_from_file_location("b332_rig", ROOT / "tests/b332_cast/test_cast.py")
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)

TV, TAB, PHONE, LEGACY = R.TV, R.TAB, R.PHONE, R.LEGACY
G1, G2 = R.G1, R.G2
CLS = {"dev-tv": "tv", "dev-tab": "handheld", "dev-phone": "handheld"}
DEVICES = (TV, TAB, PHONE)


class StrictEmu(R.Emu):
    """A second start of another title while a game runs is refused as the real manager refuses it."""

    def launch(self, game, **kw):
        if self.game is not None and self.game != game["id"]:
            raise RuntimeError(cast.MANAGER_BUSY)
        return super().launch(game, **kw)

    def save_state(self, *a, **k):
        self.log.append(("save_state",))
        return {"ok": True}

    def load_state(self, *a, **k):
        self.log.append(("load_state",))
        return {"ok": True}


class Rig(R.Rig):
    def __init__(self, on: bool, switch_on: bool = True):
        super().__init__(on)
        self.p._emulator = StrictEmu()
        self.G._switch = switch if (on and switch_on) else None
        self.p._switch = (switch.Switch(self.p._cast_broker, self.p._recovery._log)
                          if self.G._switch is not None else None)

    def poll(self, who, cls=None, menu=True, takes=True, sw=True):
        q = {"class": cls or CLS[who.client_id], "menu": "1" if menu else "0", "takes": "1" if takes else "0"}
        if sw:
            q["sw"] = "1"
        return self.post(who, "cast-poll", **q)

    def rows(self, event):
        return [r for r in self.p._recovery.rows if r["event"] == event]


def tearDownModule():
    R.GAMES_MOD._cast = None
    R.GAMES_MOD._switch = None
    cast.set_caller(None)


class Absent(unittest.TestCase):
    """PRIVYHUB_CAST alone (no PRIVYHUB_SWITCH): tonight's rows and answers."""

    def test_non_owner_stop_still_ends_the_game_as_tonight(self):
        r = Rig(on=True, switch_on=False)
        r.launch(PHONE, G1)
        r.ready(PHONE)
        out = r.post(TAB, "stop")                     # B345.1, as it happened at 02:19:46.9Z
        self.assertNotIn("refused", out)
        self.assertEqual([e for e in r.emu.log if e[0] == "stop"], [("stop", "g-one")])
        self.assertEqual(r.rows("switch"), [])

    def test_no_switch_route_and_no_status_key(self):
        r = Rig(on=True, switch_on=False)
        r.poll(TAB)
        with self.assertRaises(ValueError):
            r.post(TAB, "cast-switch")
        self.assertNotIn("switch", r.get(TAB, "status")["cast"])
        out = r.post(TAB, "cast-targets", all="1")
        self.assertNotIn("unable", out)

    def test_flag_reads(self):
        self.assertTrue(switch.enabled({"PRIVYHUB_CAST": "1", "PRIVYHUB_SWITCH": "1"}))
        self.assertFalse(switch.enabled({"PRIVYHUB_SWITCH": "1"}))           # read only with PRIVYHUB_CAST=1
        self.assertFalse(switch.enabled({"PRIVYHUB_CAST": "1"}))
        self.assertFalse(switch.enabled({"PRIVYHUB_CAST": "1", "PRIVYHUB_SWITCH": "yes"}))
        self.assertEqual(switch.parse({"PRIVYHUB_SWITCH": "on"})[0], False)
        self.assertIn("unknown value", switch.parse({"PRIVYHUB_SWITCH": "on"})[1])


class SwitchHere(unittest.TestCase):
    def _switch(self, a, b):
        r = Rig(on=True)
        for d in DEVICES:
            r.poll(d)
        r.launch(a, G1)
        r.ready(a)
        r.poll(b, menu=True)
        out = r.post(b, "cast-switch")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["game_id"], "g-one")
        # the first device: paused, the hub's own save, its stream down, told "Moved to <name>"
        self.assertTrue(r.emu.paused)
        self.assertTrue(r.emu.recovery)
        self.assertFalse(r.p._native_stream.active)
        note = r.post(a, "cast-status")["notice"]
        self.assertEqual(note["text"], f"Moved to {b.name}")
        # the device asking joins the kept game: nothing stopped or launched again, no user slot written
        self.assertTrue(r.launch(b, G1)["active"])
        self.assertEqual([e for e in r.emu.log if e[0] in ("stop", "launch", "save_state")], [("launch", "g-one")])
        self.assertFalse(r.get(b, "status")["cast"]["owned_here"])      # not before its picture is up
        rd = r.ready(b)
        self.assertEqual(rd["cast_move"]["state"], "done")
        self.assertFalse(r.emu.paused)
        self.assertFalse(r.emu.recovery)
        self.assertTrue(r.get(b, "status")["cast"]["owned_here"])
        self.assertEqual(r.get(a, "status")["cast"]["owner_name"], b.name)   # a's menu: "Playing on <b>"
        return r

    def test_every_pair_of_devices_both_ways(self):
        for a, b in itertools.permutations(DEVICES, 2):
            with self.subTest(frm=a.name, to=b.name):
                self._switch(a, b)

    def test_and_back_again(self):
        r = self._switch(PHONE, TAB)
        r.poll(PHONE)
        self.assertTrue(r.post(PHONE, "cast-switch")["ok"])
        self.assertEqual(r.post(TAB, "cast-status")["notice"]["text"], "Moved to Phone")
        r.launch(PHONE, G1)
        self.assertEqual(r.ready(PHONE)["cast_move"]["state"], "done")
        self.assertTrue(r.get(PHONE, "status")["cast"]["owned_here"])

    def test_switch_during_a_stall(self):
        r = Rig(on=True)
        r.launch(PHONE, G1)
        r.ready(PHONE)
        r.emu.paused = True                            # the recovery's own pause stands (a stall)
        self.assertTrue(r.post(TAB, "cast-switch")["ok"])
        self.assertTrue(r.emu.paused and r.emu.recovery)
        r.launch(TAB, G1)
        self.assertEqual(r.ready(TAB)["cast_move"]["state"], "done")
        self.assertFalse(r.emu.paused)

    def test_a_switch_that_never_starts_goes_back_with_resume(self):
        r = Rig(on=True)
        r.launch(PHONE, G1)
        r.ready(PHONE)
        r.post(TAB, "cast-switch")
        r.clock.t += cast.MOVE_S + 1
        note = r.post(PHONE, "cast-status")["notice"]
        self.assertEqual(note["kind"], "move_failed")
        self.assertTrue(note["resume"])
        self.assertTrue(r.emu.paused)
        self.assertTrue(r.get(PHONE, "status")["cast"]["owned_here"])      # still the phone's
        self.assertTrue(r.launch(PHONE, G1)["active"])                     # RESUME on the phone
        r.ready(PHONE)
        self.assertFalse(r.emu.paused)
        self.assertFalse(r.emu.recovery)

    def test_a_third_device_asking_during_a_switch(self):
        r = Rig(on=True)
        for d in DEVICES:
            r.poll(d)
        r.launch(PHONE, G1)
        r.ready(PHONE)
        self.assertTrue(r.post(TAB, "cast-switch")["ok"])
        out = r.post(TV, "cast-switch")
        self.assertEqual(out["refused"], "busy")
        self.assertIn("moving to Tablet", out["text"])
        self.assertIn("ownership", r.launch(TV, G2))                       # a different title: still the question
        self.assertEqual([e for e in r.emu.log if e[0] == "stop"], [])
        self.assertEqual(r.post(TV, "stop")["refused"], "not_owner")       # and it may not end it
        r.launch(TAB, G1)
        self.assertEqual(r.ready(TAB)["cast_move"]["state"], "done")

    def test_refusals(self):
        r = Rig(on=True)
        self.assertEqual(r.post(TAB, "cast-switch")["refused"], "no_game")
        r.launch(PHONE, G1)
        r.ready(PHONE)
        self.assertEqual(r.post(PHONE, "cast-switch")["refused"], "owned_here")
        self.assertEqual(r.post(LEGACY, "cast-switch")["refused"], "unpaired")
        self.assertFalse(r.emu.paused)
        self.assertFalse(r.emu.recovery)


class OwnerOnly(unittest.TestCase):
    def setUp(self):
        self.r = Rig(on=True)
        self.r.launch(PHONE, G1)
        self.r.ready(PHONE)

    def test_each_owner_only_call_from_another_device_is_refused_in_words(self):
        for action in sorted(switch.OWNER_ONLY):
            with self.subTest(action=action):
                out = self.r.post(TAB, action, slot="1")
                self.assertEqual(out["refused"], "not_owner")
                self.assertEqual(out["text"],
                                 "This game is playing on Phone. Choose Switch here to play it on this device.")
        self.assertEqual([e for e in self.r.emu.log if e[0] != "launch"], [])
        self.assertEqual(self.r.emu.game, "g-one")
        self.assertEqual(len([x for x in self.r.rows("switch") if x["step"] == "not_owner"]), len(switch.OWNER_ONLY))

    def test_the_streams_reports_from_another_device_are_ignored(self):
        for action in sorted(switch.SILENT_FROM_OTHERS):
            with self.subTest(action=action):
                self.assertEqual(self.r.post(TAB, action)["ignored"], "not_owner")
        self.assertFalse(self.r.emu.paused)

    def test_the_owner_still_ends_its_own_game(self):
        self.r.post(PHONE, "stop")
        self.assertEqual([e for e in self.r.emu.log if e[0] == "stop"], [("stop", "g-one")])

    def test_the_stream_start_stays_b332s_guard(self):
        with self.assertRaises(RuntimeError):
            self.r.post(TAB, "native-stream-start")
        self.assertEqual(self.r.post(TAB, "native-stream-stop")["ignored"], "not_owner")

    def test_no_owner_no_gate(self):
        r = Rig(on=True)
        out = r.post(TAB, "stop")
        self.assertNotIn("refused", out)


class Targets(unittest.TestCase):
    def test_every_device_with_a_reason(self):
        r = Rig(on=True)
        r.poll(TV)                                     # on its menu, takes games, new app
        r.poll(TAB, takes=False)                       # its setting off
        r.poll(PHONE, sw=False)                        # an older PrivyHub
        other = cast.Caller("session", "dev-other", "Den")
        r.post(other, "cast-poll", **{"class": "handheld", "menu": "1", "takes": "1", "sw": "1"})
        r.clock.t += cast.MENU_FRESH_S + 1              # ...gone quiet
        r.poll(TV)
        r.poll(TAB, takes=False)
        r.poll(PHONE, sw=False)
        me = cast.Caller("session", "dev-me", "Me")
        out = r.post(me, "cast-targets", all="1")
        # B372 (queue DC): an older PrivyHub that knows casts is a target (`switch: 0`), not "needs updating"
        self.assertEqual([(t["name"], t["switch"]) for t in out["targets"]], [("Living room", 1), ("Phone", 0)])
        why = {u["name"]: u["text"] for u in out["unable"]}
        self.assertEqual(why, {
            "Den": "Den — open PrivyHub on it",
            "Tablet": "Tablet — Let other devices start games here is off",
        })

    def test_the_owner_is_playing(self):
        r = Rig(on=True)
        r.poll(PHONE)
        r.launch(PHONE, G1)
        r.ready(PHONE)
        r.poll(PHONE, menu=False)
        out = r.post(TAB, "cast-targets", all="1")
        self.assertEqual(out["unable"][0]["text"], "Phone — playing a game")

    def test_any_class(self):
        r = Rig(on=True)
        for d in DEVICES:
            r.poll(d)
        out = r.post(PHONE, "cast-targets", all="1")
        self.assertEqual(sorted(t["class"] for t in out["targets"]), ["handheld", "tv"])

    def test_status_says_switch(self):
        r = Rig(on=True)
        self.assertEqual(r.get(TAB, "status")["cast"]["switch"], {"v": 1})


class Rows(unittest.TestCase):
    def test_no_title_or_game_id_in_a_row(self):
        r = Rig(on=True)
        for d in DEVICES:
            r.poll(d)
        r.launch(PHONE, G1)
        r.ready(PHONE)
        r.post(TAB, "stop")
        r.post(TAB, "cast-switch")
        r.post(TV, "cast-switch")
        text = json.dumps(r.rows("switch") + r.rows("cast"))
        for bad in ("g-one", "Game One", "client"):
            self.assertNotIn(bad, text)
        steps = [x["step"] for x in r.rows("switch")]
        self.assertEqual(steps, ["not_owner", "switch_started", "switch_refused"])


if __name__ == "__main__":
    unittest.main()
