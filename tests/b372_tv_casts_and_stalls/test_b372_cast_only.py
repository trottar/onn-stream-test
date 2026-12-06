#!/usr/bin/env python3
"""B372 (queue DC): the TV box takes casts again under the kept PRIVYHUB_SWITCH.

    python3 -m unittest discover -s tests/b372_tv_casts_and_stalls -v

A device whose app knows casts but not the switch (its polls do not say `sw=1`) is a target for Play on and Move to,
as on 12-04; "needs updating" is said only for Switch here pressed on it. A switch-aware device as today. B346's rig
(the real games plugin and broker over fakes) with the real switch, its lines off (the live hub's) and, once, all four
of the switch's own lines on. Devices and games made up.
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
LINES_ON = {"PRIVYHUB_SWITCH_INFLIGHT": "1"}


def rig(environ=None):
    r = S.Rig(on=True)
    r.p._switch = switch.Switch(r.p._cast_broker, r.p._recovery._log, environ=environ or {})
    return r


def tearDownModule():
    S.tearDownModule()


class CastOnlyListed(unittest.TestCase):
    def test_cast_only_tv_is_a_target_with_switch_0(self):
        r = rig()
        r.poll(TV, sw=False)                     # the TV box: its app knows casts, not the switch
        r.poll(TAB)                              # switch-aware
        out = r.post(PHONE, "cast-targets", all="1")
        self.assertEqual(out["targets"], [
            {"id": "dev-tv", "name": "Living room", "class": "tv", "switch": 0},
            {"id": "dev-tab", "name": "Tablet", "class": "handheld", "switch": 1},
        ])
        self.assertEqual(out["unable"], [])
        self.assertNotIn("needs updating", repr(out))

    def test_other_reasons_unchanged(self):
        r = rig()
        r.poll(TV, sw=False, takes=False)        # its setting off: still not a target, still said so
        r.poll(TAB, sw=False, menu=False)        # not open
        out = r.post(PHONE, "cast-targets", all="1")
        self.assertEqual(out["targets"], [])
        self.assertEqual({u["name"]: u["reason"] for u in out["unable"]},
                         {"Living room": "setting_off", "Tablet": "not_open"})

    def test_playing_still_said(self):
        r = rig()
        r.poll(TV, sw=False)
        r.launch(TV, G1)
        r.ready(TV)
        out = r.post(PHONE, "cast-targets", all="1")
        self.assertEqual([u["reason"] for u in out["unable"]], ["playing"])


class CastsToCastOnly(unittest.TestCase):
    """Play on TV and Move to, to the cast-only TV, exactly as on 12-04 (B332's flow, its words)."""

    def _play_on_tv(self, environ):
        r = rig(environ)
        r.poll(TV, sw=False)
        r.poll(PHONE)
        listed = [t["id"] for t in r.post(PHONE, "cast-targets", all="1")["targets"]]
        self.assertIn("dev-tv", listed)
        sent = r.post(PHONE, "cast-request", id=G1["id"], target="dev-tv")
        self.assertTrue(sent["ok"], sent)
        pick = r.poll(TV, sw=False)["pickup"]
        self.assertEqual(pick["text"], "Starting Game One — sent from Phone")
        self.assertTrue(r.launch(TV, G1, cast=pick["request"])["active"])
        r.post(TV, "cast-answer", request=pick["request"], answer="started")
        res = r.post(PHONE, "cast-result", request=sent["request"])
        self.assertEqual((res["state"], res["text"]), ("started", "Started on Living room."))
        r.ready(TV)
        self.assertTrue(r.get(TV, "status")["cast"]["owned_here"])
        self.assertEqual([x for x in r.rows("switch") if x.get("step") == "switch_refused"], [])

    def test_play_on_tv_lines_off(self):
        self._play_on_tv(None)

    def test_play_on_tv_inflight_on(self):
        self._play_on_tv(LINES_ON)

    def _move_to_tv(self, environ):
        r = rig(environ)
        r.poll(TV, sw=False)
        r.poll(PHONE)
        r.launch(PHONE, G1)
        r.ready(PHONE)
        self.assertIn("dev-tv", [t["id"] for t in r.post(PHONE, "cast-targets", all="1")["targets"]])
        out = r.post(PHONE, "cast-move", target="dev-tv")
        self.assertEqual(out["text"], "Moved to Living room")
        pick = r.poll(TV, sw=False)["pickup"]
        self.assertEqual(pick["kind"], "move")
        self.assertNotIn("switch", pick)                        # a move, not a switch's own pickup
        self.assertTrue(r.launch(TV, G1)["active"])
        rd = r.ready(TV)                                        # the TV's ready is its own (it is receiving)
        self.assertEqual(rd["cast_move"]["state"], "done")
        self.assertFalse(r.emu.paused)
        self.assertTrue(r.get(TV, "status")["cast"]["owned_here"])
        self.assertEqual([e for e in r.emu.log if e[0] == "stop"], [])

    def test_move_to_tv_lines_off(self):
        self._move_to_tv(None)

    def test_move_to_tv_inflight_on(self):
        self._move_to_tv(LINES_ON)


class SwitchHereNeedsTheSwitch(unittest.TestCase):
    def test_cast_only_device_refused_switch_here_in_words(self):
        r = rig()
        r.poll(TV, sw=False)
        r.poll(PHONE)
        r.launch(PHONE, G1)
        r.ready(PHONE)
        before = list(r.emu.log)
        out = r.post(TV, "cast-switch")
        self.assertFalse(out["ok"])
        self.assertEqual(out["refused"], "needs_update")
        self.assertEqual(out["text"], switch.NEEDS_UPDATE_WORDS)
        self.assertIn("needs updating", out["text"])
        self.assertEqual(r.emu.log, before)                     # nothing paused, nothing kept
        self.assertFalse(r.emu.paused)
        self.assertTrue(r.p._native_stream.active)
        self.assertTrue(r.get(PHONE, "status")["cast"]["owned_here"])
        self.assertEqual([x["reason"] for x in r.rows("switch") if x.get("step") == "switch_refused"],
                         ["needs_update"])

    def test_switch_aware_device_as_today(self):
        r = rig()
        r.poll(TV, sw=False)
        r.poll(TAB)
        r.poll(PHONE)
        r.launch(PHONE, G1)
        r.ready(PHONE)
        out = r.post(TAB, "cast-switch")
        self.assertTrue(out["ok"], out)
        self.assertTrue(r.emu.paused)
        self.assertEqual(r.post(PHONE, "cast-status")["notice"]["text"], "Moved to Tablet")
        self.assertTrue(r.launch(TAB, G1)["active"])
        self.assertEqual(r.ready(TAB)["cast_move"]["state"], "done")

    def test_a_poll_with_sw_after_one_without_lets_it_switch(self):
        r = rig()
        r.poll(TAB, sw=False)
        r.poll(TAB)                                             # the same device, now switch-aware
        r.poll(PHONE)
        r.launch(PHONE, G1)
        r.ready(PHONE)
        self.assertTrue(r.post(TAB, "cast-switch")["ok"])

    def test_unseen_device_let_through_as_before(self):
        r = rig()
        r.poll(PHONE)
        r.launch(PHONE, G1)
        r.ready(PHONE)
        self.assertTrue(r.post(TAB, "cast-switch")["ok"])      # not seen polling since the hub's start


if __name__ == "__main__":
    unittest.main()
