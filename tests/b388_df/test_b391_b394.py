#!/usr/bin/env python3
"""Queue DF, the hub's rows and moves: B391 the device's health rows (PRIVYHUB_DEVICE_HEALTH), B392 a movie's own
report (PRIVYHUB_MOVIE_REPORT), B393 the hub's missing rows (PRIVYHUB_ROWS_MORE), B394 a movie moves between devices
like a game (PRIVYHUB_MOVIE_MOVE). Each absent = today.

    python3 -m unittest discover -s tests/b388_df -p 'test_b391_b394.py' -v

B394 on B346's rig (the real games plugin and cast broker on a hand-driven clock over fakes) with scripted devices.
Devices, names and movies made up; temp folders removed at exit. What the devices' players do (the 3.0 s, the place
within 1 s) is not shown here: only a device run shows it.
"""

from __future__ import annotations

import ast
import importlib.util
import json
import shutil
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import cast  # noqa: E402
import device_diag  # noqa: E402
import movie_move  # noqa: E402
import rows_more  # noqa: E402

_spec = importlib.util.spec_from_file_location("b346_rig", ROOT / "tests/b346_switch/test_switch.py")
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)
TV, TAB, PHONE = S.TV, S.TAB, S.PHONE
_TEMP: list[Path] = []
MOVIE = "0123456789ab"
OTHER = "ba9876543210"


def tmp() -> Path:
    p = Path(tempfile.mkdtemp(prefix="b391_")).resolve()
    _TEMP.append(p)
    return p


def tearDownModule():
    S.R.GAMES_MOD._movie_move = None
    S.tearDownModule()
    for p in _TEMP:
        shutil.rmtree(p, ignore_errors=True)


def rows(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []


FORBIDDEN = ("192.0.2.", "198.51.100.", "fe80", "00:00:5e", "Living Room TV", "/media/", "MyWifi", "dev-")


# ---- B391 / B392: the rows ------------------------------------------------------------------------------------------

class Lines(unittest.TestCase):
    def test_absent_nothing(self):
        self.assertIsNone(device_diag.from_environ({}, tmp()))
        self.assertFalse(device_diag.health_enabled({"PRIVYHUB_DEVICE_HEALTH": "true"}))
        self.assertFalse(rows_more.enabled({}))
        self.assertFalse(movie_move.enabled({"PRIVYHUB_MOVIE_MOVE": "yes"}))

    def test_each_key_only_with_its_line(self):
        self.assertEqual(device_diag.from_environ({"PRIVYHUB_DEVICE_HEALTH": "1"}, tmp()).status_field(),
                         {"device_health": 1})
        self.assertEqual(device_diag.from_environ({"PRIVYHUB_MOVIE_REPORT": "1"}, tmp()).status_field(),
                         {"movie_report": 1})

    def test_the_service_imports_each_module_only_under_its_line(self):
        src = (ROOT / "companion/privyhub_service.py").read_text()
        tree = ast.parse(src)
        top_imports = {a.name for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))
                       for a in n.names}
        for mod in ("device_diag", "rows_more", "movie_move"):
            self.assertNotIn(mod, top_imports)
        self.assertIn('if (os.environ.get("PRIVYHUB_DEVICE_HEALTH", "").strip() == "1"', src)
        self.assertIn('if (os.environ.get("PRIVYHUB_ROWS_MORE") or "").strip() == "1":', src)
        games = (ROOT / "companion/plugins/games.py").read_text()
        self.assertIn('(os.environ.get("PRIVYHUB_MOVIE_MOVE") or "").strip() == "1"', games)


class HealthRows(unittest.TestCase):
    def setUp(self):
        self.root = tmp()
        self.log = device_diag.HealthLog(self.root)
        self.caller = cast.Caller("session", "dev-tv", "Living room")

    def block(self):
        return {"memory": {"total_mb": 1880, "avail_mb": 765, "low": False, "threshold_mb": 216, "app_rss_mb": 132},
                "cpu": {"app_pct_one_core": 0.4, "load_refused": True},
                "main_thread": {"over_100_ms": 3, "over_700_ms": 1, "over_3000_ms": 0, "worst_ms": 1881},
                "frames": {"skipped": 81, "worst_skipped": 81},
                "heat": {"status": 0, "temps_c": [32.0, 53.0]},
                "connection": {"in_use": "in_app", "decided_by": "setting",
                               "changes": [{"at_ms": 1765012680000, "state": "relayed"},
                                           {"at_ms": 1765014840000, "state": "no_peer"}]},
                # what must never be written, whatever an app sends:
                "name": "Living Room TV", "ssid": "MyWifi", "host": "192.0.2.20", "peer": "198.51.100.7",
                "extra": {"title": "A Movie", "path": "/media/a.mkv", "mac": "00:00:5e:00:53:01",
                          "note": "192.0.2.20", "word": "Living Room TV", "dev": "0123456789abcdef0123"}}

    def test_a_row_with_class_name_and_block_never_an_address_id_or_title(self):
        out = self.log.accept({"device_class": "tv", "why": "beat", "screen": "menu", "health": self.block()},
                              self.caller, now=1765012680.0, clock=1.0)
        self.assertTrue(out["ok"])
        (row,) = rows(self.root / "logs/device_health.jsonl")
        self.assertEqual((row["event"], row["class"], row["user_name"], row["why"], row["screen"]),
                         ("device_health", "tv", "Living room", "beat", "menu"))
        self.assertEqual(row["health"]["main_thread"]["worst_ms"], 1881)
        self.assertEqual(row["health"]["connection"]["changes"][1]["state"], "no_peer")
        text = json.dumps(row)
        for bad in FORBIDDEN:
            self.assertNotIn(bad, text)
        self.assertNotIn("0123456789abcdef0123", text)
        self.assertEqual(row["health"]["extra"], {})

    def test_too_often_refused_and_an_unpaired_caller_unnamed(self):
        self.log.accept({"device_class": "tv", "health": {}}, self.caller, clock=10.0)
        self.assertEqual(self.log.accept({"device_class": "tv", "health": {}}, self.caller, clock=12.0)["refused"],
                         "too_often")
        self.assertTrue(self.log.accept({"device_class": "tv", "health": {}}, self.caller, clock=16.0)["ok"])
        self.log.accept({"device_class": "phone?", "health": {}}, cast.Caller("none", ""), clock=30.0)
        last = rows(self.root / "logs/device_health.jsonl")[-1]
        self.assertEqual((last["class"], last["user_name"]), ("unknown", "unnamed"))

    def test_a_naming_key_never_written_even_with_a_plain_value(self):
        # a value that passes the word rule (lower case, no space) under a naming key: the key itself is refused
        blk = {"name": "kitchen_tv", "user": "sam", "ssid": "homenet", "host": "hubbox", "serial": "abc123",
               "memory": {"avail_mb": 700, "node_name": "phone_one"}}
        self.log.accept({"device_class": "tv", "health": blk}, self.caller, clock=100.0)
        row = rows(self.root / "logs/device_health.jsonl")[-1]
        self.assertEqual(row["health"], {"memory": {"avail_mb": 700}})
        for word in ("kitchen_tv", "sam", "homenet", "hubbox", "abc123", "phone_one"):
            self.assertNotIn(word, json.dumps(row))

    def test_bad_bodies_raise(self):
        for bad in (None, [], {"health": "x"}, {}):
            with self.assertRaises(ValueError):
                self.log.accept(bad, self.caller)


class MovieRows(unittest.TestCase):
    def test_a_movies_record_by_its_hash_and_the_final_always_written(self):
        root = tmp()
        log = device_diag.MovieReportLog(root)
        caller = cast.Caller("session", "dev-tv", "Living room")
        rec = {"first_picture_ms": 1450, "conn_at_start": "in_app_direct", "position_ms": 5_400_000,
               "bytes_read": 352_560_000,
               "errors": [{"at_ms": 1765012007300, "cause": "read_timeout", "code": 2001, "retry_by": "app",
                           "conn": "in_app_relayed", "pos_ms": 5_380_000}],
               "reads": [{"kind": "reopen_behind", "behind_bytes": 3_800_000}, {"kind": "slow_read", "ms": 17000}],
               "url": "http://198.51.100.1:8000/media/a.mkv"}
        self.assertTrue(log.accept({"movie": MOVIE, "seq": 0, "record": rec, "device_class": "tv"}, caller,
                                   clock=1.0)["ok"])
        self.assertEqual(log.accept({"movie": MOVIE, "seq": 1, "record": rec, "device_class": "tv"}, caller,
                                    clock=2.0)["refused"],
                         "too_often")
        self.assertTrue(log.accept({"movie": MOVIE, "seq": 2, "final": True, "record": rec, "device_class": "tv"},
                                   caller, clock=3.0)["ok"])
        got = rows(root / "logs/movie_sessions.jsonl")
        self.assertEqual([(r["movie"], r["seq"], r["final"]) for r in got], [(MOVIE, 0, False), (MOVIE, 2, True)])
        self.assertEqual(got[0]["record"]["errors"][0]["cause"], "read_timeout")
        self.assertNotIn("url", got[0]["record"])
        for bad in FORBIDDEN:
            self.assertNotIn(bad, json.dumps(got))
        with self.assertRaises(ValueError):
            log.accept({"movie": "A Movie.mkv", "record": {}}, caller)


# ---- B393 ------------------------------------------------------------------------------------------------------------

class AccessTiming(unittest.TestCase):
    def test_ms_appended_to_each_access_row(self):
        printed = []

        class H:
            def parse_request(self):
                return True

            def log_message(self, format, *args):
                printed.append(format % args)

        rows_more.install_access_timing(H)
        rows_more.install_access_timing(H)        # once only
        h = H()
        h.parse_request()
        h.log_message('"%s" %s %s', "POST /plugins/games/cast-poll HTTP/1.1", "200", "-")
        self.assertRegex(printed[-1], r'^"POST /plugins/games/cast-poll HTTP/1.1" 200 - ms=\d+$')
        H().log_message("%s", "no parse: as today")
        self.assertEqual(printed[-1], "no parse: as today")


class Peers(unittest.TestCase):
    def test_each_peer_by_class_and_name_with_its_path_never_an_address(self):
        root = tmp()
        st = {"Peer": {
            "k1": {"Online": True, "CurAddr": "192.0.2.20:41641", "TailscaleIPs": ["198.51.100.7"], "HostName": "host-a"},
            "k2": {"Online": True, "Relay": "relay1", "CurAddr": "", "TailscaleIPs": ["198.51.100.8"], "HostName": "host-b"},
            "k3": {"Online": True, "Relay": "relay1", "CurAddr": "", "TailscaleIPs": ["198.51.100.9"], "HostName": "host-c"},
            "k4": {"Online": False, "TailscaleIPs": ["198.51.100.10"]}}}
        box = {"st": st}
        pr = rows_more.PeerRows(root, status=lambda: box["st"], clock=lambda: 1765012680.0)
        pr.note_request("198.51.100.7", "dev-tv", "Living room", "/plugins/games/cast-poll?class=tv&menu=1")
        pr.note_request("198.51.100.8", "dev-phone", "Phone", "/plugins/games/status")
        row = pr.sample()
        self.assertEqual(row["peers"], [{"class": "tv", "user_name": "Living room", "path": "direct"},
                                        {"class": "unknown", "user_name": "Phone", "path": "relayed"}])
        self.assertEqual((row["unnamed_direct"], row["unnamed_relayed"]), (0, 1))
        st["Peer"]["k1"]["Online"] = False                 # the TV box's peer went (12-06 09:54Z's "no peer")
        row = pr.sample()
        self.assertIn({"class": "tv", "user_name": "Living room", "path": "gone"}, row["peers"])
        self.assertNotIn("gone", [p["path"] for p in pr.sample()["peers"]])   # said once, at its going
        text = (root / "logs/overlay_peers.jsonl").read_text()
        for bad in ("198.51.100", "192.0.2", "host-a", "host-b", "dev-", "relay1"):
            self.assertNotIn(bad, text)

    def test_no_status_no_row(self):
        root = tmp()
        self.assertIsNone(rows_more.PeerRows(root, status=lambda: None).sample())
        self.assertFalse((root / "logs/overlay_peers.jsonl").exists())


class StartStepsAndLeft(unittest.TestCase):
    def test_start_steps_row(self):
        got = []
        rows_more.start_steps_row(lambda e, **f: got.append((e, f)), 2, 41, 912,
                                  {"old_stream": True, "stop_ms": 380, "spawn_ms": 6, "check_ms": 752,
                                   "session_io_ms": 30, "prepare_ms": 12, "client_ip": "192.0.2.20"}, True, "fresh")
        ev, f = got[0]
        self.assertEqual(ev, "start_steps")
        self.assertEqual(f, {"ok": True, "kind": "fresh", "status_ms": 2, "pause_ms": 41, "start_ms": 912,
                             "old_stream": True, "stop_ms": 380, "prepare_ms": 12, "spawn_ms": 6, "check_ms": 752,
                             "session_io_ms": 30})

    def test_a_given_back_move_says_who_holds_the_game_and_the_old_stream(self):
        r = S.Rig(on=True)
        for d in S.DEVICES:
            r.poll(d)
        r.launch(PHONE, S.G1)
        r.ready(PHONE)
        rows_more.install_broker_rows(r.p._cast_broker, r.p._recovery._log, lambda: True)
        self.assertTrue(r.post(PHONE, "cast-move", target="dev-tv")["ok"])
        r.clock.t += cast.MOVE_S + 1
        r.post(PHONE, "cast-status")                         # the broker's sweep closes it "failed"
        for _ in range(100):
            if r.rows("move_left"):
                break
            time.sleep(0.01)
        (left,) = r.rows("move_left")
        self.assertEqual((left["why"], left["holder_class"], left["holder_name"], left["old_stream_running"]),
                         ("given_back", "handheld", "Phone", True))

    def test_the_stream_records_its_parts_only_when_handed_a_dict(self):
        src = (ROOT / "companion/native_stream.py").read_text()
        self.assertIn('_parts = getattr(self, "start_parts", None)', src)
        self.assertEqual(src.count("if _parts is not None:"), 5)


# ---- B394: a movie moves like a game -------------------------------------------------------------------------------

def mrig():
    S.R.GAMES_MOD._movie_move = movie_move
    r = S.Rig(on=True)
    r.p._movie_moves = movie_move.MovieMoves(r.p._cast_broker, r.p._recovery._log)
    for d in S.DEVICES:
        mpoll(r, d)
    return r


def mpoll(r, who, mm=True, **kw):
    q = {"class": S.CLS[who.client_id], "menu": "1", "takes": "1", "sw": "1", **kw}
    if mm:
        q["mm"] = "1"
    return r.post(who, "cast-poll", **q)


def beat(r, who, pos, src="src-1", movie=MOVIE, state="playing"):
    return r.post(who, "movie-beat", src=src, movie=movie, pos=str(pos), state=state)


class MovieMove(unittest.TestCase):
    def test_absent_unknown_and_no_key(self):
        S.R.GAMES_MOD._movie_move = None
        r = S.Rig(on=True)
        for d in S.DEVICES:
            r.poll(d)
        self.assertNotIn("movies", r.poll(TV))
        self.assertNotIn("movie", r.get(TV, "status").get("cast", {}))

    def test_the_status_says_so(self):
        self.assertEqual(mrig().get(TV, "status")["cast"]["movie"], {"v": 1, "beat_s": 2.0})

    def test_move_to_the_first_stops_the_second_starts_a_little_before(self):
        r = mrig()
        beat(r, PHONE, 600_000)
        out = r.post(PHONE, "movie-move", target="dev-tv", kind="move", src="src-1", movie=MOVIE, pos="612400")
        self.assertTrue(out["ok"])
        self.assertEqual((out["text"], out["stop_here"]), ("Moved to Living room", True))
        pick = mpoll(r, TV)["movie_pickup"]
        self.assertEqual((pick["src"], pick["kind"], pick["from_name"]), ("src-1", "move", "Phone"))
        self.assertTrue(612_400 - 1_000 <= pick["pos_ms"] <= 612_400)      # within 1 s, before rather than after
        r.clock.t += 1.4
        self.assertEqual(r.post(TV, "movie-started", request=out["movie_move"])["state"], "done")
        done = [x for x in r.rows("movie_move") if x["step"] == "movie_done"][0]
        self.assertEqual(done["picture_ms"], 1400)
        self.assertIn("picked_ms", done)
        self.assertNotIn("src-1", json.dumps(r.rows("movie_move")))

    def test_play_on_from_a_movies_page(self):
        r = mrig()
        out = r.post(TAB, "movie-move", target="dev-tv", kind="play", src="src-2", movie=OTHER, pos="0")
        self.assertEqual((out["text"], out["stop_here"]), ("Starting on Living room…", False))
        self.assertEqual(mpoll(r, TV)["movie_pickup"]["pos_ms"], 0)

    def test_switch_here_from_the_menu_and_the_holder_told_at_its_beat(self):
        r = mrig()
        beat(r, PHONE, 1_000_000)
        menu = mpoll(r, TV)
        self.assertEqual(menu["movies"], [{"id": "dev-phone", "name": "Phone", "class": "handheld", "movie": MOVIE, "playing": True,
                                           "switch_here": True, "text": "Playing on Phone"}])
        r.clock.t += 1.5                                      # 1.5 s since the holder's last beat
        out = r.post(TV, "movie-switch")
        self.assertTrue(out["ok"])
        self.assertEqual(out["pos_ms"], 1_000_000 + 1_500 - 1_000)  # its place now, a second before (B409)
        note = beat(r, PHONE, 1_001_900)["notice"]
        self.assertEqual((note["kind"], note["text"]), ("moved", "Moved to Living room"))
        r.post(TV, "movie-started", request=out["movie_move"])
        self.assertNotIn("movies", mpoll(r, TV))              # the phone's play is gone with its notice

    def test_give_backs_at_once_with_resume_at_the_place(self):
        # not picked up
        r = mrig()
        out = r.post(PHONE, "movie-move", target="dev-tv", kind="move", src="src-1", movie=MOVIE, pos="5000")
        r.clock.t += movie_move.PICKUP_S + 0.1
        note = mpoll(r, PHONE)["movie_notice"]
        self.assertEqual((note["kind"], note["resume"], note["pos_ms"], note["src"]),
                         ("move_failed", True, 4000, "src-1"))   # B409: a second before
        self.assertEqual(note["text"], "Living room didn't start it. The movie is paused here.")   # B417 (queue DI)
        # picked, no picture in its bound
        r = mrig()
        out = r.post(PHONE, "movie-move", target="dev-tv", kind="move", src="src-1", movie=MOVIE, pos="5000")
        mpoll(r, TV)
        r.clock.t += movie_move.START_S + 0.1
        self.assertEqual(mpoll(r, PHONE)["movie_notice"]["kind"], "move_failed")
        # the second device says it failed: at once
        r = mrig()
        out = r.post(PHONE, "movie-move", target="dev-tv", kind="move", src="src-1", movie=MOVIE, pos="5000")
        mpoll(r, TV)
        r.post(TV, "movie-started", request=out["movie_move"], answer="failed")
        self.assertEqual(mpoll(r, PHONE)["movie_notice"]["kind"], "move_failed")
        # a switch never told to the holder: it plays on, nothing offered
        r = mrig()
        beat(r, PHONE, 1000)
        out = r.post(TV, "movie-switch")
        r.clock.t += movie_move.START_S + 0.1
        mpoll(r, TV)
        self.assertNotIn("notice", beat(r, PHONE, 7000))
        self.assertNotIn("movie_notice", mpoll(r, PHONE))

    def test_refused_at_once_in_words_before_anything_stops(self):
        r = mrig()
        r.launch(TV, S.G1)
        r.ready(TV)                                           # the TV box plays a game
        beat(r, PHONE, 1000)
        out = r.post(PHONE, "movie-move", target="dev-tv", kind="move", src="src-1", movie=MOVIE, pos="1000")
        self.assertEqual((out["refused"], out["text"]),
                         ("playing_game", "Living room is playing a game. A movie can't start there until the game ends."))
        self.assertIn("dev-phone", r.p._movie_moves.plays)    # nothing stopped
        tgt = r.post(PHONE, "movie-targets")
        self.assertIn({"id": "dev-tv", "name": "Living room", "class": "tv", "reason": "playing_game",
                       "text": "Living room — playing a game"}, tgt["unable"])
        # an older build (its polls without mm=1)
        r = mrig()
        mpoll(r, TV, mm=False)
        out = r.post(PHONE, "movie-move", target="dev-tv", kind="move", src="src-1", movie=MOVIE, pos="1000")
        self.assertEqual((out["refused"], out["text"]),
                         ("needs_update", "Living room's PrivyHub needs updating before a movie can be moved there."))
        # not open, setting off
        r = mrig()
        mpoll(r, TV, menu="0")
        self.assertEqual(r.post(PHONE, "movie-move", target="dev-tv", src="s", movie=MOVIE)["refused"], "not_open")
        mpoll(r, TV, takes="0")
        self.assertEqual(r.post(PHONE, "movie-move", target="dev-tv", src="s", movie=MOVIE)["refused"], "setting_off")

    def test_switch_here_from_an_older_builds_movie_refused_at_once(self):
        r = mrig()
        mpoll(r, PHONE, mm=False)                              # the phone's build does not know a movie's move
        beat(r, PHONE, 50_000)
        menu = mpoll(r, TV)
        self.assertFalse(menu["movies"][0]["switch_here"])     # named, without SWITCH HERE
        out = r.post(TV, "movie-switch")
        self.assertEqual((out["ok"], out["refused"]), (False, "holder_needs_update"))
        self.assertIn("Phone", out["text"])
        self.assertIn("dev-phone", r.p._movie_moves.plays)     # nothing stopped there
        self.assertNotIn("dev-phone", r.p._movie_moves.notices)

    def test_never_the_games_ownership_and_two_movies_named(self):
        r = mrig()
        r.launch(PHONE, S.G1)
        r.ready(PHONE)                                        # the phone owns a game
        owner = r.p._cast_broker.owner
        beat(r, TAB, 10_000)
        beat(r, TV, 20_000, src="src-2", movie=OTHER)
        out = r.post(TAB, "movie-move", target="dev-phone", kind="move", src="src-1", movie=MOVIE, pos="10000")
        self.assertEqual(out["refused"], "playing_game")      # a device playing a game is not a movie's target
        self.assertIs(r.p._cast_broker.owner, owner)
        self.assertEqual([m["text"] for m in mpoll(r, PHONE)["movies"]], ["Playing on Living room", "Playing on Tablet"])
        self.assertEqual(r.post(PHONE, "movie-switch")["refused"], "playing_game")
        self.assertIs(r.p._cast_broker.owner, owner)

    def test_a_play_with_no_beat_is_gone(self):
        r = mrig()
        beat(r, PHONE, 1000)
        r.clock.t += movie_move.PLAY_FRESH_S + 0.1
        self.assertNotIn("movies", mpoll(r, TV))

    def test_the_place_rule(self):
        self.assertEqual(movie_move.start_position(60_000, 0.0, False), 59_000)   # B409: a second before
        self.assertEqual(movie_move.start_position(60_000, 2.0, True), 61_000)
        self.assertEqual(movie_move.start_position(60_000, 2.0, False), 59_000)   # paused: not moved on
        self.assertEqual(movie_move.start_position(200, 0.0, True), 0)


if __name__ == "__main__":
    unittest.main()
