#!/usr/bin/env python3
"""Queue DG, the hub's movie and move items: B398 a movie's id never in a URL; B400 a movie's rows name it (its 12-hex
hash); B401 a move's kept save in the switch's own place (under PRIVYHUB_SWITCH_SAVE_ASIDE).

    python3 -m unittest discover -s tests/b397_dg -p 'test_b398_b401.py' -v

B346's rig (the real games plugin and broker, a fake emulator) and B394's movie rig; for B398 a real HTTP server on
loopback that answers each movie call through the real plugin with `movie_move.query_with_body` (as the service's
hook does), its access rows captured; for B401 the real EmulatorManager on a temp project folder. Devices, games,
movies and files made up; temp folders removed at exit.
"""

from __future__ import annotations

import hashlib
import http.client
import importlib.util
import io
import json
import shutil
import sys
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import urlencode, urlsplit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import cast  # noqa: E402
import movie_move  # noqa: E402
import switch  # noqa: E402
import vod_log  # noqa: E402


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


M = _load("b394_rig", "tests/b388_df/test_b391_b394.py")     # B394's movie rig (mrig, mpoll, beat)
F = _load("b389_rig", "tests/b388_df/test_b389_b390.py")     # B389's switch rig and its files
S = M.S
TV, TAB, PHONE = S.TV, S.TAB, S.PHONE
G1 = S.G1
# a made-up catalog: the source id carries the file's name, as the live catalog's ids do
SRC = "movies_file_a_made_up_movie_mkv_1a2b3c"
PATH = "/Movies/A%20Made%20Up%20Movie%20(1999).mkv"
HASH = vod_log.opaque_id(PATH)
NAMES = ("Made", "made_up", "movie_mkv", "1999", ".mkv", "Up%20Movie", SRC, PATH, HASH)   # not "movie": the actions


def tearDownModule():
    F.tearDownModule()


def hash_of(src):
    return vod_log.opaque_id(PATH) if src == SRC else "unknown"


# ---- B398: the id travels in the body ------------------------------------------------------------------------------

class _H(dict):
    def get(self, k, d=None):
        return super().get(k, d)


class B398Body(unittest.TestCase):
    def test_no_body_is_the_query_as_it_came(self):
        self.assertEqual(movie_move.query_with_body("a=1", _H(), io.BytesIO(b"")), "a=1")
        self.assertEqual(movie_move.query_with_body("a=1", _H({"Content-Length": "0"}), io.BytesIO(b"x")), "a=1")

    def test_the_body_first_so_it_wins(self):
        q = movie_move.query_with_body("src=old", _H({"Content-Length": "7"}), io.BytesIO(b"src=new"))
        from urllib.parse import parse_qs
        self.assertEqual(parse_qs(q)["src"][0], "new")

    def test_too_large_or_bad_length_refused(self):
        with self.assertRaises(ValueError):
            movie_move.query_with_body("", _H({"Content-Length": str(movie_move.BODY_MAX + 1)}), io.BytesIO(b""))
        with self.assertRaises(ValueError):
            movie_move.query_with_body("", _H({"Content-Length": "x"}), io.BytesIO(b""))

    def test_the_service_reads_the_body_only_under_the_movie_line_and_before_the_handler(self):
        src = (ROOT / "companion/privyhub_service.py").read_text()
        hook = src.index("# B398: a movie call's fields")
        call = src.index("_launch_t0 = __import__(\"time\").monotonic()")
        self.assertLess(hook, call)
        block = src[hook:call]
        self.assertIn('getattr(plugin, "_movie_moves", None) is not None', block)
        self.assertIn("action in _mm_mod.ACTIONS", block)
        self.assertIn("query_with_body(", block)


class B398AccessRows(unittest.TestCase):
    """Every movie call, as the app sends it (B398: the path and a form body), through a real HTTP server: the access
    rows hold the action only — no source id, hash, name, path or year."""

    def test_every_movie_calls_access_row_names_no_movie(self):
        r = M.mrig()
        r.p._movie_moves.hash_of = hash_of
        rows: list[str] = []
        who = {"tv": TV, "tab": TAB, "phone": PHONE}

        class H(BaseHTTPRequestHandler):
            def do_POST(self):
                parsed = urlsplit(self.path)
                action = parsed.path.rsplit("/", 1)[-1]
                q = movie_move.query_with_body(parsed.query, self.headers, self.rfile)
                cast.set_caller(who[self.headers.get("X-Who")])
                try:
                    out = r.p.handle_post_request(action, q, "client")
                finally:
                    cast.set_caller(None)
                body = json.dumps(out).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, fmt, *args):
                rows.append(fmt % args)

        srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            def call(dev, path, form):
                c = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=5)
                body = urlencode(form).encode() if form else b""
                c.request("POST", path, body=body, headers={
                    "X-Who": dev, "Content-Type": "application/x-www-form-urlencoded",
                    "Content-Length": str(len(body))})
                out = json.loads(c.getresponse().read())
                c.close()
                return out

            call("phone", movie_move.__dict__.get("BEAT_PATH", "/plugins/games/movie-beat"),
                 {"src": SRC, "movie": HASH, "pos": "60000", "state": "playing"})
            self.assertEqual(r.p._movie_moves.plays["dev-phone"].src, SRC)        # the body was read
            call("phone", "/plugins/games/movie-targets", None)
            mv = call("phone", "/plugins/games/movie-move",
                      {"target": "dev-tv", "kind": "move", "src": SRC, "movie": HASH, "pos": "61000"})
            self.assertTrue(mv["ok"])
            call("tv", "/plugins/games/movie-started", {"request": mv["movie_move"], "answer": "started"})
            call("tv", "/plugins/games/movie-beat", {"src": SRC, "movie": HASH, "pos": "62000", "state": "playing"})
            M.mpoll(r, TAB)
            sw = call("tab", "/plugins/games/movie-switch", None)
            self.assertTrue(sw["ok"])
            call("tab", "/plugins/games/movie-started", {"request": sw["movie_move"], "answer": "started"})
            call("tab", "/plugins/games/movie-beat", {"src": SRC, "movie": HASH, "pos": "0", "state": "ended"})
        finally:
            srv.shutdown()
            srv.server_close()
        self.assertEqual(len(rows), 8)                           # the eight calls above
        for row in rows:
            self.assertRegex(row, r'^"POST /plugins/games/movie-[a-z]+ HTTP/1\.1" 200 -$')
            for n in NAMES:
                self.assertNotIn(n, row)
                self.assertNotIn(n.lower(), row.lower())


# ---- B400: every movie_move row carries the hash ---------------------------------------------------------------------

class B400Rows(unittest.TestCase):
    def _all_rows(self, r):
        return [x for x in r.rows("movie_move")]

    def test_play_on_with_no_hash_is_named_by_the_hub(self):
        r = M.mrig()
        r.p._movie_moves.hash_of = hash_of
        out = r.post(TAB, "movie-move", target="dev-tv", kind="play", src=SRC, movie="", pos="0")
        M.mpoll(r, TV)
        r.post(TV, "movie-started", request=out["movie_move"])
        rows = self._all_rows(r)
        self.assertGreaterEqual(len(rows), 2)
        self.assertEqual({x["movie"] for x in rows}, {HASH})

    def test_the_switched_movie_inherits_the_hash_not_unknown(self):
        r = M.mrig()
        r.p._movie_moves.hash_of = hash_of
        M.beat(r, PHONE, 27_000, src=SRC, movie="")                # a beat with no hash (an older build)
        sw = r.post(TV, "movie-switch")
        self.assertEqual(sw["movie"], HASH)
        r.post(TV, "movie-started", request=sw["movie_move"])
        self.assertEqual({x["movie"] for x in self._all_rows(r)}, {HASH})

    def test_rows_never_carry_the_source_or_a_name(self):
        r = M.mrig()
        r.p._movie_moves.hash_of = lambda s: "A Made Up Movie (1999).mkv"   # never a name, whatever the lookup says
        out = r.post(TAB, "movie-move", target="dev-tv", kind="play", src=SRC, movie="not-a-hash", pos="0")
        self.assertTrue(out["ok"])
        blob = json.dumps(self._all_rows(r))
        for n in NAMES:
            self.assertNotIn(n, blob)
        self.assertEqual({x["movie"] for x in self._all_rows(r)}, {"unknown"})

    def test_without_the_lookup_a_sent_hash_is_kept_and_none_is_unknown(self):
        r = M.mrig()
        r.post(TAB, "movie-move", target="dev-tv", kind="play", src=SRC, movie=HASH.upper(), pos="0")
        r.post(PHONE, "movie-move", target="dev-tab", kind="play", src=SRC, movie="", pos="0")
        self.assertEqual([x["movie"] for x in self._all_rows(r) if x["step"] == "movie_started"], [HASH, "unknown"])

    def test_the_services_lookup_is_the_range_rows_hash(self):
        src = (ROOT / "companion/privyhub_service.py").read_text()
        fn = src[src.index("def movie_hash_of_source("):]
        fn = fn[:fn.index("\n\n\n")]
        self.assertIn('playback.get("type") != "vod"', fn)
        self.assertIn("_vod_log.opaque_id(", fn)
        self.assertIn('return "unknown"', fn)


# ---- B402: the file's place handed to the device that starts it -----------------------------------------------------

def playback_of(src):
    return {"type": "vod", "port": 8000, "path": PATH} if src == SRC else None


class B402Place(unittest.TestCase):
    def test_switch_here_and_a_pickup_carry_the_files_place_and_no_row_does(self):
        r = M.mrig()
        r.p._movie_moves.playback_of = playback_of
        M.beat(r, PHONE, 27_000, src=SRC, movie=HASH)
        sw = r.post(TV, "movie-switch")
        self.assertEqual(sw["playback"], {"type": "vod", "port": 8000, "path": PATH})
        r2 = M.mrig()
        r2.p._movie_moves.playback_of = playback_of
        out = r2.post(TAB, "movie-move", target="dev-phone", kind="play", src=SRC, movie=HASH, pos="0")
        self.assertTrue(out["ok"], out)
        self.assertEqual(M.mpoll(r2, PHONE)["movie_pickup"]["playback"]["path"], PATH)
        self.assertNotIn(PATH, json.dumps(r2.rows("movie_move")))
        blob = json.dumps(r.rows("movie_move"))
        for n in NAMES:
            if n != HASH:
                self.assertNotIn(n, blob)

    def test_absent_or_not_a_file_no_key(self):
        r = M.mrig()                                             # no lookup: today's answers
        M.beat(r, PHONE, 27_000, src=SRC, movie=HASH)
        self.assertNotIn("playback", r.post(TV, "movie-switch"))
        r2 = M.mrig()
        r2.p._movie_moves.playback_of = lambda s: {"type": "hls", "port": 8000, "path": "/live.m3u8"}
        M.beat(r2, PHONE, 27_000, src=SRC, movie=HASH)
        self.assertNotIn("playback", r2.post(TV, "movie-switch"))

    def test_the_services_lookup_is_the_catalogs_own_playback(self):
        src = (ROOT / "companion/privyhub_service.py").read_text()
        fn = src[src.index("def movie_playback_of_source("):]
        fn = fn[:fn.index("\n\n\n")]
        self.assertIn("CONTROLLER.catalog.get_source(source_id)", fn)
        self.assertIn('playback.get("type") != "vod"', fn)


# ---- B401: a move's kept save in the switch's own place -------------------------------------------------------------

def recovery_calls(r):
    return [e for e in r.emu.log if e[0] in ("recovery_save", "recovery_discard")]


class B401Routing(unittest.TestCase):
    def test_done_a_move_uses_the_switchs_save_and_discard_only(self):
        r = F.rig(F.ASIDE)
        r.emu.recovery = True                                    # the user's own recovery save, there before
        out = r.post(PHONE, "cast-move", target="dev-tab")
        self.assertTrue(out["ok"])
        r.launch(TAB, G1)
        self.assertEqual(r.ready(TAB)["cast_move"]["state"], "done")
        self.assertEqual(recovery_calls(r), [])                  # never written, replaced or deleted
        self.assertTrue(r.emu.recovery)
        self.assertIn(("switch_save",), r.emu.log)
        self.assertIn(("switch_discard",), r.emu.log)

    def test_given_back_the_first_devices_resume_discards_only_the_moves_switch_save(self):
        r = F.rig(F.ASIDE)
        r.emu.recovery = True
        r.post(PHONE, "cast-move", target="dev-tab")
        r.clock.t += cast.MOVE_S + 1                              # no picture: the move fails, the game goes back
        r.post(PHONE, "cast-status")
        r.ready(PHONE)                                            # the first device's RESUME
        self.assertEqual(recovery_calls(r), [])
        self.assertTrue(r.emu.recovery)
        self.assertIn(("switch_discard",), r.emu.log)

    def test_dont_save_after_a_failed_move_drops_only_its_switch_save(self):
        r = F.rig(F.ASIDE_INFLIGHT)
        r.emu.recovery = True
        r.post(PHONE, "cast-move", target="dev-tab")
        r.clock.t += cast.MOVE_S + 1
        r.post(PHONE, "stop")
        self.assertEqual(recovery_calls(r), [])
        self.assertIn(("switch_discard",), r.emu.log)

    def test_absent_save_aside_a_move_is_todays_recovery_save(self):
        r = F.rig({})
        r.post(PHONE, "cast-move", target="dev-tab")
        self.assertIn(("recovery_save",), r.emu.log)
        self.assertNotIn(("switch_save",), r.emu.log)
        r2 = F.rig({"PRIVYHUB_SWITCH_INFLIGHT": "1"})             # INFLIGHT alone: today's recovery save too
        r2.post(PHONE, "cast-move", target="dev-tab")
        self.assertIn(("recovery_save",), r2.emu.log)
        self.assertNotIn(("switch_save",), r2.emu.log)


class B401Files(unittest.TestCase):
    """The real EmulatorManager: the plugin's own move keep (`_cast_pause_keep_aside_and_stop`) and the discard the
    move's done (or the first device's RESUME) runs, with the user's recovery save hashed before, between and after."""

    def _plugin(self, m):
        games_mod = S.R.GAMES_MOD
        stub = SimpleNamespace(
            _recovery=SimpleNamespace(session_ended=lambda: None),
            _adaptive_bitrate_session_ended=lambda: None,
            _emulator=m,
            _native_stream=SimpleNamespace(stop=lambda: None))
        m.status = lambda: {"active": True, "paused": True}
        m.pause = lambda: {"active": True, "paused": True}
        return lambda: games_mod.GamesPlugin._cast_pause_keep_aside_and_stop(stub)

    def _round(self, stem, given_back):
        m, proj, saves = F.manager()
        F.user_recovery(m, proj, saves, stem=stem)
        index = proj / em_recovery_index(m)
        idx_before = index.read_bytes()
        root = proj / "data/games/retroarch"
        before = F._hashes(root)
        kept = self._plugin(m)()
        self.assertTrue(kept["ok"])
        self.assertTrue(kept["state_file"].endswith(".switch"))
        mid = F._hashes(root)
        # the discard either end of the move runs: done (to here) or given back and RESUMEd (back here)
        sw = switch.Switch(SimpleNamespace(_lock=threading.RLock(), _requests={
            "m1": SimpleNamespace(kind="move", id="m1", to_id="tab", from_id="phone",
                                  closed_at=None if not given_back else 1.0,
                                  state="failed" if given_back else "picked", resumed=False)}),
            lambda *a, **k: None, environ=F.ASIDE)
        sw.aside_ids.add("m1")
        sw._discard_aside = m.discard_switch_state
        discard = sw.ready_discard(SimpleNamespace(client_id="phone" if given_back else "tab"),
                                   lambda: self.fail("the recovery discard was chosen"))
        discard()
        after = F._hashes(root)
        self.assertFalse((proj / kept["state_file"]).exists())
        rec = {k: v for k, v in before.items() if "recovery" in k}
        self.assertEqual(len(rec), 3)                            # the index, the file, its picture
        self.assertEqual({k: v for k, v in mid.items() if "recovery" in k}, rec)
        self.assertEqual({k: v for k, v in after.items() if "recovery" in k}, rec)
        self.assertEqual(index.read_bytes(), idx_before)

    def test_done_another_games_recovery_save_byte_for_byte(self):
        self._round("Game X", given_back=False)

    def test_given_back_this_games_own_recovery_save_byte_for_byte(self):
        self._round("Game A", given_back=True)

    def test_no_recovery_save_none_is_ever_written(self):
        m, proj, saves = F.manager()
        self._plugin(m)()
        self.assertFalse((proj / em_recovery_index(m)).exists())
        self.assertEqual(sorted(p.name for p in saves.iterdir() if "recovery" in p.name), [])


def em_recovery_index(m):
    return getattr(type(m), "RECOVERY_INDEX_PATH", None) or "data/games/retroarch/privyhub_recovery_save.json"


if __name__ == "__main__":
    unittest.main()
