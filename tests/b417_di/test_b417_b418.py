#!/usr/bin/env python3
"""Queue DI, the hub's half of B417 (a movie moves exactly like a game) and B418 (a game and a movie at once), only
under `PRIVYHUB_MOVIE_MOVE` (absent = the hub before queue DI: no `playing` key, a game's refusal in the game's words).

    python3 -m unittest discover -s tests/b417_di -p 'test_b417_b418.py' -v

B394's rig (the real games plugin over a fake emulator, the real broker, switch and movie moves on a hand-driven clock).
Devices, names and movies made up (a TV box, a tablet, a phone). What the devices' screens do is not shown here.
"""
from __future__ import annotations

import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import movie_move  # noqa: E402

_spec = importlib.util.spec_from_file_location("b394_rig", ROOT / "tests/b388_df/test_b391_b394.py")
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)
S = M.S
TV, TAB, PHONE = S.TV, S.TAB, S.PHONE
G1 = S.G1
MOVIE, OTHER = M.MOVIE, M.OTHER
GAME_NO_GAME = "There's no game running to switch to this device."


def tearDownModule():
    M.tearDownModule()


def game_on(r, who):
    r.launch(who, G1)
    r.ready(who)


class Absent(unittest.TestCase):
    def test_no_playing_key_and_the_games_words(self):
        S.R.GAMES_MOD._movie_move = None
        r = S.Rig(on=True)
        for d in S.DEVICES:
            r.poll(d)
        self.assertNotIn("playing", r.get(TV, "status")["cast"])
        out = r.post(TAB, "cast-switch")
        self.assertEqual((out["refused"], out["text"]), ("no_game", GAME_NO_GAME))


class LinePressedIsTheThingNamed(unittest.TestCase):
    """B417: a press on a line that names a movie asks for that movie, never a game's switch, never another movie."""

    def test_each_movie_line_carries_its_holder_and_the_press_pulls_that_one(self):
        r = M.mrig()
        M.beat(r, TAB, 50_000, src="src-1", movie=MOVIE)
        r.clock.t += 0.5
        M.beat(r, PHONE, 90_000, src="src-2", movie=OTHER)     # the newest
        lines = M.mpoll(r, TV)["movies"]
        self.assertEqual([(m["id"], m["name"]) for m in lines], [("dev-phone", "Phone"), ("dev-tab", "Tablet")])
        out = r.post(TV, "movie-switch", holder="dev-tab")      # the older one's line
        self.assertTrue(out["ok"], out)
        self.assertEqual((out["src"], out["from_name"]), ("src-1", "Tablet"))
        self.assertEqual(M.beat(r, TAB, 50_500, src="src-1")["notice"]["text"], "Moved to Living room")
        self.assertNotIn("notice", M.beat(r, PHONE, 92_000, src="src-2", movie=OTHER))   # the other movie untouched
        self.assertIn("dev-phone", [m["id"] for m in M.mpoll(r, TAB)["movies"]])

    def test_a_device_never_sees_its_own_movies_line(self):
        r = M.mrig()
        M.beat(r, TAB, 50_000)
        M.beat(r, TV, 10_000, src="src-2", movie=OTHER)
        self.assertEqual([m["id"] for m in M.mpoll(r, TAB)["movies"]], ["dev-tv"])

    def test_the_details_answer_carries_playing_too(self):
        r = M.mrig()
        M.beat(r, TV, 10_000)
        r.p.details = lambda q: {"id": "g-one"}
        r.p._tile_session_fields = lambda gid: {}
        M.cast.set_caller(TAB)
        try:
            got = r.p.handle("details", "id=g-one")
        finally:
            M.cast.set_caller(None)
        self.assertEqual([x["kind"] for x in got["cast"]["playing"]], ["movie"])

    def test_no_holder_is_the_newest_as_before(self):
        r = M.mrig()
        M.beat(r, TAB, 50_000, src="src-1")
        r.clock.t += 0.5
        M.beat(r, PHONE, 90_000, src="src-2", movie=OTHER)
        self.assertEqual(r.post(TV, "movie-switch")["from_name"], "Phone")

    def test_a_line_whose_movie_ended_is_refused_in_words_and_gone_at_the_next_poll(self):
        r = M.mrig()
        M.beat(r, TAB, 50_000)
        self.assertEqual(len(M.mpoll(r, TV)["movies"]), 1)
        M.beat(r, TAB, 51_000, state="ended")
        self.assertNotIn("movies", M.mpoll(r, TV))             # the next poll: no line
        out = r.post(TV, "movie-switch", holder="dev-tab")
        self.assertEqual((out["ok"], out["refused"]), (False, "gone"))
        self.assertEqual(out["text"], "That movie isn't playing on Tablet any more.")
        self.assertNotIn("src", json.dumps(r.rows("movie_move")))

    def test_a_silent_holder_is_gone_after_its_fresh_time(self):
        r = M.mrig()
        M.beat(r, TAB, 50_000)
        r.clock.t += movie_move.PLAY_FRESH_S + 0.1
        self.assertNotIn("movies", M.mpoll(r, TV))


class WrongPressWords(unittest.TestCase):
    """B417: a game's Switch here with no game running while a movie plays: what is playing and where."""

    def test_the_sittings_press_a_movie_on_the_tv_no_game(self):
        r = M.mrig()
        M.beat(r, TV, 200_000)
        out = r.post(TAB, "cast-switch")
        self.assertEqual(out["refused"], "no_game")              # the app's handling of the code unchanged
        self.assertEqual(out["text"], "There's no game running. A movie is playing on Living room. To bring the "
                                      "movie here, press its line, Playing on Living room.")

    def test_a_movie_here_and_elsewhere(self):
        r = M.mrig()
        M.beat(r, TV, 200_000)
        M.beat(r, TAB, 10_000, src="src-2", movie=OTHER)
        self.assertIn("A movie is playing on Living room and here.", r.post(TAB, "cast-switch")["text"])

    def test_only_here(self):
        r = M.mrig()
        M.beat(r, TV, 200_000)
        self.assertEqual(r.post(TV, "cast-switch")["text"],
                         "There's no game running. The movie is playing here; STOP stops it.")

    def test_no_movie_anywhere_the_games_words(self):
        r = M.mrig()
        self.assertEqual(r.post(TAB, "cast-switch")["text"], GAME_NO_GAME)


class GameAndMovieAtOnce(unittest.TestCase):
    """B418: one game and movies at once, each its own entry and line; pulling one never touches the other."""

    def test_status_carries_every_thing_with_kind_class_and_name(self):
        r = M.mrig()
        game_on(r, PHONE)
        M.beat(r, TV, 300_000)
        got = r.get(TAB, "status")["cast"]["playing"]
        self.assertEqual([(x["kind"], x["class"], x["name"], x["here"]) for x in got],
                         [("game", "handheld", "Phone", False), ("movie", "tv", "Living room", False)])
        self.assertTrue([x for x in r.get(PHONE, "status")["cast"]["playing"] if x["kind"] == "game"][0]["here"])

    def test_two_movies_and_a_game(self):
        r = M.mrig()
        game_on(r, PHONE)
        M.beat(r, TV, 300_000)
        M.beat(r, TAB, 5_000, src="src-2", movie=OTHER)
        got = r.get(PHONE, "status")["cast"]["playing"]
        self.assertEqual(sorted((x["kind"], x["name"]) for x in got),
                         [("game", "Phone"), ("movie", "Living room"), ("movie", "Tablet")])
        self.assertEqual(len({x["id"] for x in got}), 3)

    def test_the_game_owner_still_sees_the_movie_line(self):
        r = M.mrig()
        game_on(r, PHONE)
        M.beat(r, TV, 300_000)
        self.assertEqual([m["name"] for m in M.mpoll(r, PHONE)["movies"]], ["Living room"])

    def test_pulling_the_movie_never_touches_the_game_and_its_owner(self):
        r = M.mrig()
        game_on(r, PHONE)
        M.beat(r, TV, 300_000)
        r.emu.log.clear()
        out = r.post(TAB, "movie-switch", holder="dev-tv")
        self.assertTrue(out["ok"], out)
        self.assertEqual(r.p._cast_broker.owner.client_id, "dev-phone")
        self.assertTrue(r.get(PHONE, "status")["cast"]["owned_here"])
        self.assertEqual([e for e in r.emu.log if e[0] in ("stop", "pause", "save_state", "launch")], [])

    def test_pulling_the_game_never_touches_the_movie(self):
        r = M.mrig()
        game_on(r, PHONE)
        M.beat(r, TV, 300_000)
        out = r.post(TAB, "cast-switch")
        self.assertTrue(out["ok"], out)
        self.assertNotIn("notice", M.beat(r, TV, 302_000))       # the TV's movie is not told anything
        self.assertEqual([m["name"] for m in M.mpoll(r, TAB)["movies"]], ["Living room"])
        self.assertEqual([x["kind"] for x in r.get(TAB, "status")["cast"]["playing"]], ["game", "movie"])

    def test_a_movie_never_goes_to_the_game_holder_and_the_game_is_kept(self):
        r = M.mrig()
        game_on(r, PHONE)
        M.beat(r, TV, 300_000)
        out = r.post(PHONE, "movie-switch", holder="dev-tv")
        self.assertEqual(out["refused"], "playing_game")
        self.assertEqual(r.p._cast_broker.owner.client_id, "dev-phone")


class TheGamesWordsInFlight(unittest.TestCase):
    """B417: a refusal or a give-back in the game's words with "movie" for "game"; the first device told at once."""

    def test_a_move_given_back_says_the_games_words_with_resume(self):
        r = M.mrig()
        r.post(PHONE, "movie-move", target="dev-tv", kind="move", src="src-1", movie=MOVIE, pos="5000")
        r.clock.t += movie_move.PICKUP_S + 0.1
        note = M.mpoll(r, PHONE)["movie_notice"]
        self.assertEqual((note["text"], note["resume"]), ("Living room didn't start it. The movie is paused here.", True))

    def test_a_play_on_given_back_says_it_did_not_start(self):
        r = M.mrig()
        r.post(TAB, "movie-move", target="dev-tv", kind="play", src="src-2", movie=OTHER, pos="0")
        r.clock.t += movie_move.PICKUP_S + 0.1
        self.assertEqual(M.mpoll(r, TAB)["movie_notice"]["text"], "Living room didn't start it.")

    def test_the_holder_of_a_switch_is_told_at_its_next_menu_poll(self):
        # B418's app keeps the poll running while a movie plays: the "moved" notice reaches it in the poll's second
        r = M.mrig()
        M.beat(r, TAB, 50_000)
        r.post(TV, "movie-switch", holder="dev-tab")
        note = M.mpoll(r, TAB)["movie_notice"]
        self.assertEqual((note["kind"], note["text"]), ("moved", "Moved to Living room"))

    def test_a_game_on_the_target_refused_in_words(self):
        r = M.mrig()
        game_on(r, PHONE)
        out = r.post(TAB, "movie-move", target="dev-phone", kind="move", src="src-1", movie=MOVIE, pos="1")
        self.assertEqual(out["text"], "Phone is playing a game. A movie can't start there until the game ends.")


if __name__ == "__main__":
    unittest.main()
