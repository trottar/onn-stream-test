#!/usr/bin/env python3
"""B428 (queue DL), the hub's half of part one: a movie moved to a second device is given back by what that device
says while it starts, not by a flat six seconds; a give-back and a start never both win. Only under
`PRIVYHUB_MOVIE_MOVE` (the module is imported only with that line).

    python3 -m unittest discover -s tests/b428_dl -v

B394's rig (the real games plugin over a fake emulator, the real broker and movie moves on a hand-driven clock).
Devices, names and movies made up (a TV box, a tablet, a phone). What the devices' screens do is not shown here.
"""
from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import movie_move  # noqa: E402

_spec = importlib.util.spec_from_file_location("b394_rig_b428", ROOT / "tests/b388_df/test_b391_b394.py")
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)
S = M.S
TV, TAB, PHONE = S.TV, S.TAB, S.PHONE
MOVIE = M.MOVIE


def tearDownModule():
    M.tearDownModule()


def start_beat(r, who, req, word, read=0, pos=81_000):
    return r.post(who, "movie-beat", src="src-1", movie=MOVIE, pos=str(pos), state="playing", req=req, start=word,
                  read=str(read))


def switch_to_tv(r):
    """The tablet plays; the TV box presses its line's Switch here (the 18:15Z move)."""
    M.beat(r, TAB, 81_000)
    out = r.post(TV, "movie-switch", holder="dev-tab")
    assert out["ok"], out
    M.beat(r, TAB, 81_300)                     # the holder told "Moved to …" at its beat, and stops
    return out["movie_move"]


def steps(r):
    return [x["step"] for x in r.rows("movie_move")]


def tick(r, to_s, created_at):
    r.clock.t = created_at + to_s
    M.mpoll(r, TAB)                            # any call runs the hub's clock rule


class SlowStartStillReading(unittest.TestCase):
    """The 18:15Z start, replayed: the TV box says it is reading past six seconds; its picture at 7.85 s wins."""

    def test_no_give_back_and_one_picture(self):
        r = M.mrig()
        t0 = r.clock.t
        req = switch_to_tv(r)
        for at, word, read in ((0.5, "opened", 0), (2.5, "reading", 1_310_720), (4.5, "reading", 9_594_692),
                               (6.5, "buffering", 10_118_980)):
            r.clock.t = t0 + at
            self.assertNotIn("notice", start_beat(r, TV, req, word, read))
        tick(r, 7.0, t0)
        self.assertNotIn("movie_given_back", steps(r))
        self.assertNotIn("movie_notice", M.mpoll(r, TAB))          # the tablet is never offered RESUME
        r.clock.t = t0 + 7.85
        self.assertEqual(r.post(TV, "movie-started", request=req, gb="1")["state"], "done")
        done = [x for x in r.rows("movie_move") if x["step"] == "movie_done"]
        self.assertEqual(len(done), 1)
        self.assertEqual((done[0]["picture_ms"], done[0]["via"], done[0]["start_beats"]), (7850, "started", 4))
        r.clock.t = t0 + movie_move.CEILING_S + 5
        M.mpoll(r, TAB)
        self.assertNotIn("movie_given_back", steps(r))             # done: never given back

    def test_a_picture_said_on_the_beat_closes_it_too(self):
        r = M.mrig()
        t0 = r.clock.t
        req = switch_to_tv(r)
        r.clock.t = t0 + 2.0
        start_beat(r, TV, req, "reading", 1_000_000)
        r.clock.t = t0 + 4.0
        start_beat(r, TV, req, "picture", 11_000_000)               # its started call lost on the way
        self.assertEqual(r.p._movie_moves.reqs[req].state, "done")
        self.assertEqual([x["via"] for x in r.rows("movie_move") if x["step"] == "movie_done"], ["beat"])


class SilentDevice(unittest.TestCase):
    def test_given_back_at_the_old_time_with_todays_row(self):
        r = M.mrig()
        t0 = r.clock.t
        req = switch_to_tv(r)
        tick(r, movie_move.START_S - 0.1, t0)
        self.assertNotIn("movie_given_back", steps(r))
        tick(r, movie_move.START_S + 0.1, t0)
        back = [x for x in r.rows("movie_move") if x["step"] == "movie_given_back"]
        self.assertEqual([x["why"] for x in back], ["no_picture"])
        self.assertEqual(sorted(k for k in back[0] if k.startswith("start_") or k == "quiet_ms"), [])
        # an older build's late picture (no gb=1, no start word): answered as before, nothing more
        self.assertEqual(r.post(TV, "movie-started", request=req),
                         {"ok": True, "plugin": "games", "state": "failed"})
        self.assertNotIn("movie_late_stopped", steps(r))

    def test_a_device_that_went_quiet_is_given_back_after_quiet_s_never_before_start_s(self):
        r = M.mrig()
        t0 = r.clock.t
        req = switch_to_tv(r)
        r.clock.t = t0 + 0.4
        start_beat(r, TV, req, "opened")
        tick(r, 5.9, t0)                                          # quiet 5.5 s, but inside the old time
        self.assertNotIn("movie_given_back", steps(r))
        tick(r, 6.1, t0)
        back = [x for x in r.rows("movie_move") if x["step"] == "movie_given_back"]
        self.assertEqual((back[0]["why"], back[0]["start_word"], back[0]["start_beats"]), ("quiet", "opened", 1))

    def test_the_ceiling(self):
        r = M.mrig()
        t0 = r.clock.t
        req = switch_to_tv(r)
        at = 0.5
        while at < movie_move.CEILING_S + 1:
            r.clock.t = t0 + at
            start_beat(r, TV, req, "buffering", 11_000_000)
            at += 2.0
        self.assertEqual([x["why"] for x in r.rows("movie_move") if x["step"] == "movie_given_back"], ["ceiling"])
        self.assertGreater(movie_move.CEILING_S, 2 * 7.851)          # twice the slowest first picture on record


class FailedDevice(unittest.TestCase):
    def test_a_failed_word_gives_back_at_once(self):
        r = M.mrig()
        t0 = r.clock.t
        out = r.post(PHONE, "movie-move", target="dev-tv", kind="move", src="src-1", movie=MOVIE, pos="5000")
        req = out["movie_move"]
        M.mpoll(r, TV)
        r.clock.t = t0 + 1.0
        start_beat(r, TV, req, "reading", 500_000)
        r.clock.t = t0 + 1.5
        start_beat(r, TV, req, "failed", 500_000)
        back = [x for x in r.rows("movie_move") if x["step"] == "movie_given_back"]
        self.assertEqual((back[0]["why"], back[0]["ms"]), ("failed", 1500))
        note = M.mpoll(r, PHONE)["movie_notice"]
        self.assertEqual((note["kind"], note["resume"]), ("move_failed", True))

    def test_the_started_calls_failed_answer_too(self):
        r = M.mrig()
        req = switch_to_tv(r)
        start_beat(r, TV, req, "opened")
        r.post(TV, "movie-started", request=req, answer="failed", gb="1")
        self.assertEqual([x["why"] for x in r.rows("movie_move") if x["step"] == "movie_given_back"], ["failed"])


class LatePictureStopsItself(unittest.TestCase):
    def test_after_a_give_back_the_late_picture_is_told_to_stop(self):
        r = M.mrig()
        t0 = r.clock.t
        req = switch_to_tv(r)
        tick(r, movie_move.START_S + 0.2, t0)                      # given back: no word from it
        out = r.post(TV, "movie-started", request=req, gb="1")
        self.assertEqual((out["state"], out["given_back"], out["text"]), ("failed", True, "Given back to Tablet"))
        self.assertEqual(out["notice"]["kind"], "given_back")
        late = [x for x in r.rows("movie_move") if x["step"] == "movie_late_stopped"]
        self.assertEqual((late[0]["via"], late[0]["after_ms"]), ("started", 0))

    def test_a_beat_after_the_give_back_is_told_to_stop_and_its_play_is_dropped(self):
        r = M.mrig()
        t0 = r.clock.t
        req = switch_to_tv(r)
        r.clock.t = t0 + 0.5
        start_beat(r, TV, req, "opened")
        r.clock.t = t0 + 6.4                                      # quiet 5.9 s past the old time: given back first
        out = start_beat(r, TV, req, "picture", 11_000_000)
        self.assertEqual(out["notice"], {"kind": "given_back", "text": "Given back to Tablet", "request": req})
        self.assertNotIn("dev-tv", r.p._movie_moves.plays)
        self.assertNotIn("movie_done", steps(r))


class ResumeNeverBesideThePicture(unittest.TestCase):
    """The first device's RESUME (offered by a give-back) and the second device's picture never run together."""

    def test_given_back_then_the_second_device_stops_whatever_it_says(self):
        r = M.mrig()
        t0 = r.clock.t
        out = r.post(TAB, "movie-move", target="dev-tv", kind="move", src="src-1", movie=MOVIE, pos="81485")
        req = out["movie_move"]
        M.mpoll(r, TV)                                            # picked
        r.clock.t = t0 + 0.5
        start_beat(r, TV, req, "opened")
        tick(r, 6.2, t0)                                          # quiet past the old time: given back
        self.assertEqual(M.mpoll(r, TAB)["movie_notice"]["kind"], "move_failed")   # the tablet's RESUME offered
        M.beat(r, TAB, 80_485)                                    # the tablet resumed and beats
        for word in ("reading", "buffering", "picture"):           # whatever the TV box says next: it stops
            self.assertEqual(start_beat(r, TV, req, word)["notice"]["kind"], "given_back")
        self.assertEqual(r.post(TV, "movie-started", request=req, gb="1")["given_back"], True)
        self.assertEqual([m["id"] for m in M.mpoll(r, PHONE).get("movies", [])], ["dev-tab"])   # one place only

    def test_done_first_then_no_resume_is_ever_offered(self):
        r = M.mrig()
        t0 = r.clock.t
        out = r.post(TAB, "movie-move", target="dev-tv", kind="move", src="src-1", movie=MOVIE, pos="81485")
        req = out["movie_move"]
        M.mpoll(r, TV)
        r.clock.t = t0 + 5.9
        r.post(TV, "movie-started", request=req, gb="1")
        tick(r, movie_move.CEILING_S + 1, t0)
        self.assertNotIn("movie_notice", M.mpoll(r, TAB))
        self.assertNotIn("movie_given_back", steps(r))


class OlderBuildsBeatAsToday(unittest.TestCase):
    def test_a_beat_with_no_start_word_is_todays_beat(self):
        r = M.mrig()
        t0 = r.clock.t
        req = switch_to_tv(r)
        r.clock.t = t0 + 2.0
        M.beat(r, TV, 81_000)                                     # an older build beats while starting: no word
        tick(r, movie_move.START_S + 0.1, t0)
        self.assertEqual([x["why"] for x in r.rows("movie_move") if x["step"] == "movie_given_back"], ["no_picture"])
        self.assertIsNone(r.p._movie_moves.reqs[req].start_at)

    def test_a_word_for_another_devices_request_is_ignored(self):
        r = M.mrig()
        t0 = r.clock.t
        req = switch_to_tv(r)
        start_beat(r, PHONE, req, "reading")
        self.assertIsNone(r.p._movie_moves.reqs[req].start_at)
        start_beat(r, TV, req, "sideways")
        self.assertIsNone(r.p._movie_moves.reqs[req].start_at)


if __name__ == "__main__":
    unittest.main()
