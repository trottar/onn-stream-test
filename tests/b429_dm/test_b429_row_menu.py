#!/usr/bin/env python3
"""B429 (queue DM), the hub's half: a row's menu on a device that is not playing the thing.

- A game's row: its Save, Load and End reach the game where it plays (`row=1` on the call), only under
  PRIVYHUB_MOVIE_MOVE; without the line, or without `row=1`, the owner rule of B346 answers as before.
- A movie's row: Stop or Restart that movie where it plays (`movie-remote`), told on the holder's next beat; nothing
  moves; only to a holder whose poll said `rm=1`.

    python3 -m unittest discover -s tests/b429_dm -v

B346's rig and B394's (the real games plugin, the real broker, switch and movie moves over fakes). Devices, names and
movies made up. What the devices' screens and players do is not shown here.
"""
from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import movie_move  # noqa: E402
import switch  # noqa: E402

_spec = importlib.util.spec_from_file_location("b394_rig_b429", ROOT / "tests/b388_df/test_b391_b394.py")
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)
S = M.S
TV, TAB, PHONE = S.TV, S.TAB, S.PHONE
G1 = S.G1
LINE = {"PRIVYHUB_MOVIE_MOVE": "1"}


def tearDownModule():
    M.tearDownModule()


def game_rig(line: bool):
    r = S.Rig(on=True)
    r.p._switch = switch.Switch(r.p._cast_broker, r.p._recovery._log, environ=LINE if line else {})
    r.p._emulator.record_save_state_probe_event = lambda *a, **k: None   # the fake's probe row (not B429's)
    r.p._emulator.disc_after_load = lambda payload: payload                # the fake's disc step (not B429's)
    for d in S.DEVICES:
        r.poll(d)
    r.launch(PHONE, G1)
    r.ready(PHONE)
    return r


def calls(r):
    return [e[0] for e in r.emu.log if e[0] != "launch"]


class GameRowMenu(unittest.TestCase):
    def test_save_load_end_reach_the_game_where_it_plays(self):
        r = game_rig(True)
        self.assertNotIn("refused", r.post(TAB, "save-state", slot="1", row="1"))
        self.assertNotIn("refused", r.post(TAB, "load-state", slot="1", row="1"))
        self.assertNotIn("refused", r.post(TAB, "stop", row="1"))
        self.assertEqual(calls(r), ["save_state", "load_state", "stop"])
        rows = [x for x in r.rows("switch") if x["step"] == "row_menu_call"]
        self.assertEqual([x["call"] for x in rows], ["save-state", "load-state", "stop"])
        self.assertEqual({(x["from_class"], x["to_class"]) for x in rows}, {("handheld", "handheld")})

    def test_without_row_the_owner_rule_as_before(self):
        r = game_rig(True)
        for action in ("save-state", "load-state", "stop"):
            with self.subTest(action=action):
                self.assertEqual(r.post(TAB, action, slot="1")["refused"], "not_owner")
        self.assertEqual(calls(r), [])

    def test_without_the_line_row_changes_nothing(self):
        r = game_rig(False)
        for action in ("save-state", "load-state", "stop"):
            with self.subTest(action=action):
                self.assertEqual(r.post(TAB, action, slot="1", row="1")["refused"], "not_owner")
        self.assertEqual(calls(r), [])
        self.assertEqual([x for x in r.rows("switch") if x["step"] == "row_menu_call"], [])

    def test_only_save_load_and_end_never_the_other_owner_calls(self):
        r = game_rig(True)
        for action in sorted(switch.OWNER_ONLY - switch.ROW_MENU_CALLS):
            with self.subTest(action=action):
                self.assertEqual(r.post(TAB, action, slot="1", row="1")["refused"], "not_owner")
        self.assertEqual(calls(r), [])

    def test_the_owner_and_no_game_as_before(self):
        r = game_rig(True)
        r.post(PHONE, "stop", row="1")
        self.assertEqual(calls(r), ["stop"])
        self.assertEqual([x for x in r.rows("switch") if x["step"] == "row_menu_call"], [])


def remote_rig(rm=True):
    r = M.mrig()
    for d in S.DEVICES:
        M.mpoll(r, d, rm="1" if rm else "0")
    M.beat(r, TAB, 81_000)
    return r


class MovieRowMenu(unittest.TestCase):
    def test_stop_told_at_the_holders_beat_and_its_play_dropped(self):
        r = remote_rig()
        out = r.post(PHONE, "movie-remote", holder="dev-tab", do="stop")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["remote"], "stop")
        note = M.beat(r, TAB, 82_000)["notice"]
        self.assertEqual((note["kind"], note["do"]), ("remote", "stop"))
        self.assertTrue(note["text"].startswith("Stopped from "))
        self.assertNotIn("dev-tab", r.p._movie_moves.plays)
        self.assertNotIn("notice", M.beat(r, TAB, 82_500, state="ended"))   # said once
        self.assertEqual([x for x in r.rows("movie_move") if x["step"] == "movie_started"], [])   # nothing moved

    def test_restart_told_and_the_movie_plays_on_there(self):
        r = remote_rig()
        self.assertTrue(r.post(PHONE, "movie-remote", holder="dev-tab", do="restart")["ok"])
        note = M.beat(r, TAB, 90_000)["notice"]
        self.assertEqual(note["do"], "restart")
        self.assertIn("dev-tab", r.p._movie_moves.plays)               # still playing there; not moved
        self.assertEqual([x for x in r.rows("movie_move") if x["step"] == "movie_started"], [])
        told = [x for x in r.rows("movie_move") if x["step"] == "movie_remote_told"]
        self.assertEqual((len(told), told[0]["do"], told[0]["via"]), (1, "restart", "beat"))

    def test_the_holders_poll_carries_it_too(self):
        r = remote_rig()
        r.post(PHONE, "movie-remote", holder="dev-tab", do="stop")
        self.assertEqual(M.mpoll(r, TAB, rm="1")["movie_notice"]["kind"], "remote")

    def test_refusals_in_words(self):
        r = remote_rig()
        self.assertEqual(r.post(PHONE, "movie-remote", holder="dev-tab", do="seek")["refused"], "bad_call")
        self.assertEqual(r.post(PHONE, "movie-remote", holder="dev-tv", do="stop")["refused"], "gone")
        self.assertEqual(r.post(PHONE, "movie-remote", holder="", do="stop")["refused"], "gone")
        self.assertEqual(r.post(TAB, "movie-remote", holder="dev-tab", do="stop")["refused"], "gone")   # its own
        r2 = remote_rig(rm=False)
        out = r2.post(PHONE, "movie-remote", holder="dev-tab", do="stop")
        self.assertEqual(out["refused"], "holder_needs_update")
        self.assertNotIn("notice", M.beat(r2, TAB, 82_000))

    def test_a_movie_moving_away_is_not_stopped_from_a_row(self):
        r = remote_rig()
        self.assertTrue(r.post(TV, "movie-switch", holder="dev-tab")["ok"])
        self.assertEqual(r.post(PHONE, "movie-remote", holder="dev-tab", do="stop")["refused"], "moving")

    def test_the_poll_marker_needs_mm(self):
        r = M.mrig()
        M.mpoll(r, TAB, mm=False, rm="1")
        self.assertNotIn("dev-tab", r.p._movie_moves.remote_capable)
        M.mpoll(r, TAB, rm="1")
        self.assertIn("dev-tab", r.p._movie_moves.remote_capable)
        self.assertIn("movie-remote", movie_move.ACTIONS)


if __name__ == "__main__":
    unittest.main()
