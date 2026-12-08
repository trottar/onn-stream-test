#!/usr/bin/env python3
"""Queue DH, the hub's halves: B409 a moved movie's place one second before (PRIVYHUB_MOVIE_MOVE); B410 a movie's start
never waits on the outside (PRIVYHUB_START_LOCAL); B414 the ordinary movie start's access row by hash only
(PRIVYHUB_MOVIE_MOVE).

    python3 -B -m unittest discover -s tests/b407_dh -p 'test_b409_b410_b414.py' -v

B394's movie rig (the real broker and movie moves, made-up devices) for B409; for B410 and B414 the service's real
request handler and its real controller class, compiled from companion/privyhub_service.py into a namespace of fakes
(no companion, no port bound, no media server started): the overlay's command line hung, name lookups and connections
hung. Movies, sources and devices made up; the temp folder removed at exit. Only devices show real times.
"""

from __future__ import annotations

import ast
import io
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import typing
import unittest
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import movie_move  # noqa: E402
import start_local  # noqa: E402
import vod_log  # noqa: E402
from overlay import OverlayStatusReporter, TailscaleProvider  # noqa: E402

import importlib.util  # noqa: E402


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


M = _load("b394_rig_dh", "tests/b388_df/test_b391_b394.py")     # B394's movie rig (mrig, mpoll, beat)
S = M.S
TV, PHONE = S.TV, S.PHONE
MOVIE = M.MOVIE

SVC = ROOT / "companion" / "privyhub_service.py"
SRC = "vod_file_movie_a_made_up_1999_mkv_0a1b2c"          # made up: the id carries the file's name, as the live ids do
PATH = "/vod/Movie%20A%20Made%20Up%20(1999).mkv"
HASH = vod_log.opaque_id(PATH)
NAMES = ("movie_a", "made_up", "1999", "mkv", "Made%20Up", SRC, PATH)
LIVE = "live_channel_a"
TMP = Path(tempfile.mkdtemp(prefix="b409_", dir=os.environ.get("TMPDIR") or None))


def tearDownModule():
    shutil.rmtree(TMP, ignore_errors=True)


# ---- B409: one second before ----------------------------------------------------------------------------------------

class B409Place(unittest.TestCase):
    def test_the_lead_is_one_second_and_the_first_second_is_the_start(self):
        self.assertEqual(movie_move.LEAD_MS, 1000)
        self.assertEqual(movie_move.start_position(60_000, 0.0, False), 59_000)
        self.assertEqual(movie_move.start_position(60_000, 2.0, True), 61_000)     # a switch: moved on by its age
        self.assertEqual(movie_move.start_position(60_000, 2.0, False), 59_000)    # paused: not moved on
        for first_second in (0, 1, 500, 999, 1000):
            self.assertEqual(movie_move.start_position(first_second, 0.0, False), 0)

    def test_from_the_proofs_move(self):
        """The proof's Move to: the hub's place 185,246 ms with the old 500-ms lead (so the press said 185,746); the
        first device's last row said 184,795 (its once-a-second sample, from before the press): 451 ms after."""
        press, last_row, old_hub = 185_746, 184_795, 185_246
        self.assertEqual(movie_move.start_position(press, 0.0, False, lead_ms=500), old_hub)
        self.assertEqual(old_hub - last_row, 451)                                   # the proof's "451 ms after"
        r = M.mrig()
        M.beat(r, PHONE, press - 1_000)
        out = r.post(PHONE, "movie-move", target="dev-tv", kind="move", src="src-1", movie=MOVIE, pos=str(press))
        self.assertTrue(out["ok"])
        pick = M.mpoll(r, TV)["movie_pickup"]["pos_ms"]
        self.assertEqual(pick, press - 1_000)                                       # 184,746
        self.assertLessEqual(pick, last_row)                                        # never after the last place shown
        self.assertEqual(last_row - pick, 49)
        started = [x for x in r.rows("movie_move") if x["step"] == "movie_started"][0]
        self.assertEqual(started["pos_ms"], pick)

    def test_from_the_proofs_switch(self):
        """The proof's Switch here: 202,904 ms from a beat 30 ms old with the old lead (the beat said 203,374)."""
        beat_pos = 202_904 - 30 + 500
        r = M.mrig()
        M.beat(r, PHONE, beat_pos)
        M.mpoll(r, TV)
        r.clock.t += 0.0305                                   # 30 ms (and a half: the float clock)
        out = r.post(TV, "movie-switch")
        self.assertTrue(out["ok"])
        self.assertEqual(out["pos_ms"], beat_pos + 30 - 1_000)                      # 202,404
        self.assertLessEqual(out["pos_ms"] + 1_000, beat_pos + 30)                  # a second before the place at the press

    def test_play_on_alike(self):
        r = M.mrig()
        out = r.post(PHONE, "movie-move", target="dev-tv", kind="play", src="src-2", movie=MOVIE, pos="0")
        self.assertEqual((out["kind"], out["stop_here"]), ("play", False))
        self.assertEqual(M.mpoll(r, TV)["movie_pickup"]["pos_ms"], 0)              # from the start
        r = M.mrig()
        r.post(PHONE, "movie-move", target="dev-tv", kind="play", src="src-2", movie=MOVIE, pos="5000")
        self.assertEqual(M.mpoll(r, TV)["movie_pickup"]["pos_ms"], 4_000)

    def test_the_lead_is_taken_once(self):
        """The pickup, the move's row and a give-back's RESUME carry the same place: the lead taken once, at the press."""
        r = M.mrig()
        out = r.post(PHONE, "movie-move", target="dev-tv", kind="move", src="src-1", movie=MOVIE, pos="50000")
        self.assertEqual(out["pos_ms"], 50_000)                                     # the first device's own place, as sent
        r.clock.t += movie_move.PICKUP_S + 0.1
        note = M.mpoll(r, PHONE)["movie_notice"]
        self.assertEqual((note["kind"], note["pos_ms"]), ("move_failed", 49_000))   # not 48,000
        r = M.mrig()
        r.post(PHONE, "movie-move", target="dev-tv", kind="move", src="src-1", movie=MOVIE, pos="50000")
        self.assertEqual(M.mpoll(r, TV)["movie_pickup"]["pos_ms"], 49_000)

    def test_never_after_the_place_at_the_press(self):
        for pos in range(0, 400_000, 7_919):
            for age in (0.0, 0.03, 0.5, 1.0, 1.9):
                start = movie_move.start_position(pos, age, True)
                now = pos + int(age * 1000)
                self.assertLessEqual(start, now)
                self.assertTrue(start == 0 or now - start == movie_move.LEAD_MS)


# ---- the service's handler and controller, compiled into fakes ------------------------------------------------------

SOURCE = SVC.read_text()


def _segment(src: str, name: str) -> str:
    tree = ast.parse(src)
    node = next(n for n in tree.body if isinstance(n, (ast.ClassDef, ast.FunctionDef)) and n.name == name)
    return ast.get_source_segment(src, node)


class Catalog:
    def __init__(self, media: Path) -> None:
        self.media = media
        self.sources = {
            SRC: {"id": SRC, "name": "Movie A", "playback": {"type": "vod", "port": 8090, "path": PATH}},
            LIVE: {"id": LIVE, "name": "Channel A", "playback": {"type": "hls", "port": 8090, "path": "/live/a.m3u8"}},
        }

    def get_source(self, sid: str):
        if sid not in self.sources:
            raise CatalogErr(f"Unknown source: {sid}")
        return self.sources[sid]

    def vod_backing_device_present(self):
        return None

    def vod_storage_status(self):
        return {"configured": False, "mode": "project_default", "available": True}

    def resolve_playback_path(self, path: str) -> Path:
        return self.media


CatalogErr = type("CatalogError", (Exception,), {})
StartErr = type("SourceStartError", (Exception,), {})


class Hung:
    """The overlay's command line, hung (its network check asks the outside): each call waits `hang_s` or until let go."""

    STATUS = '{"BackendState": "Running", "Self": {"TailscaleIPs": []}, "Peer": {}}'

    def __init__(self, hang_s: float) -> None:
        self.hang_s = hang_s
        self.go = threading.Event()
        self.calls = 0

    def __call__(self, argv):
        self.calls += 1
        self.go.wait(self.hang_s)
        return 0, (self.STATUS if "status" in argv else "{}")


def controller(overlay_status, src: str = SOURCE):
    """The real PrivyHubController (start_source, stop_source, status, the file's health) over a made-up catalog; its
    media server's start a no-op (nothing launched)."""
    media = TMP / "movie_a.mkv"
    media.write_bytes(b"x" * 64)
    ns = {n: getattr(typing, n) for n in ("Any", "Optional")}
    ns.update(__name__="svc_fixture", os=os, time=time, threading=threading, Path=Path, subprocess=subprocess,
              PROJECT_ROOT=TMP, MEDIA_ROOT=TMP, CONTROL_PORT=8765, DEFAULT_MEDIA_PORT=8090,
              OVERLAY_STATUS=overlay_status, CatalogError=CatalogErr, SourceStartError=StartErr,
              dataclass=__import__("dataclasses").dataclass)
    exec(compile("from __future__ import annotations\n" + _segment(src, "PrivyHubController"), "<ctl>", "exec"), ns)
    c = ns["PrivyHubController"].__new__(ns["PrivyHubController"])
    c.lock = threading.RLock()
    c.catalog = Catalog(media)
    c.server = None
    c.source_process = None
    c.active_source_id = None
    c.start_server = lambda: None
    return c


class GamesStub:
    def __init__(self, movie_moves=None) -> None:
        self._movie_moves = movie_moves


def handler(ctrl, *, start_local_obj=None, games=None, log=None, src: str = SOURCE, hash_of=True):
    log = [] if log is None else log
    ns = {
        "__name__": "svc_fixture", "Any": typing.Any, "json": __import__("json"), "urlsplit": urlsplit,
        "parse_qs": parse_qs, "BaseHTTPRequestHandler": BaseHTTPRequestHandler, "sys": sys,
        "PLUGINS": {"games": games or GamesStub()}, "WAN_TELEMETRY": None, "SESSION_IDENTITY": None,
        "CONTROLLER": ctrl, "PROJECT_ROOT": TMP, "CatalogError": CatalogErr, "SourceStartError": StartErr,
        "access_log_path": lambda h: urlsplit(getattr(h, "path", "") or "").path,
        "print": lambda *a, **k: log.append(" ".join(str(x) for x in a)),
    }
    if start_local_obj is not None:
        ns["START_LOCAL"] = start_local_obj
    if hash_of:
        hns = {"CONTROLLER": ctrl, "Any": typing.Any, "DEFAULT_MEDIA_PORT": 8090}
        exec(compile("from __future__ import annotations\n" + _segment(src, "movie_hash_of_source"), "<h>", "exec"),
             hns)
        if "movie_hash_of_source" in hns:
            ns["movie_hash_of_source"] = hns["movie_hash_of_source"]
    exec(compile(_segment(src, "PrivyHubRequestHandler"), "<handler>", "exec"), ns)
    base = ns["PrivyHubRequestHandler"]

    class Fixed(base):
        def version_string(self):
            return "PrivyHubControl/0.6 Python/fixture"

        def date_time_string(self, timestamp=None):
            return "Thu, 01 Jan 2026 00:00:00 GMT"

        def log_date_time_string(self):
            return "01/Jan/2026 00:00:00"

    return Fixed, log


def post(cls, target: str) -> bytes:
    raw = (f"POST {target} HTTP/1.1\r\nHost: hub\r\nContent-Length: 0\r\n\r\n").encode()
    h = cls.__new__(cls)
    h.rfile = io.BytesIO(raw)
    h.wfile = io.BytesIO()
    h.client_address = ("peer-a", 50123)            # made up (no address)
    h.server = SimpleNamespace()
    h.request = None
    h.close_connection = True
    h.handle_one_request()
    return h.wfile.getvalue()


def timed(fn, cap_s: float):
    """Runs `fn` on its own thread; (seconds, result) or (None, None) if it did not finish inside `cap_s`."""
    out = {}

    def run():
        t0 = time.monotonic()
        out["r"] = fn()
        out["s"] = time.monotonic() - t0

    t = threading.Thread(target=run, daemon=True)
    t.start()
    t.join(cap_s)
    return (out.get("s"), out.get("r")) if "s" in out else (None, None)


class _OutsideHung:
    """Every outside call hung: name lookups and connections wait (and are counted) while the block runs."""

    def __enter__(self):
        self.calls = []
        self._saved = (socket.getaddrinfo, socket.create_connection, socket.gethostbyname)

        def hang(name):
            def f(*a, **k):
                self.calls.append(name)
                time.sleep(30)
                raise OSError("hung")
            return f

        socket.getaddrinfo, socket.create_connection, socket.gethostbyname = (
            hang("getaddrinfo"), hang("create_connection"), hang("gethostbyname"))
        return self

    def __exit__(self, *exc):
        socket.getaddrinfo, socket.create_connection, socket.gethostbyname = self._saved
        return False


def reporter(runner):
    return OverlayStatusReporter(TailscaleProvider(which=lambda n: "/fake/overlay-cli", runner=runner,
                                                   mtu_reader=lambda: None), log=lambda line: None)


# ---- B410: the start never waits on the outside --------------------------------------------------------------------

class B410StartLocal(unittest.TestCase):
    def test_today_the_start_waits_on_the_overlays_read(self):
        hung = Hung(0.6)                 # each call 0.6 s (the live outage: about 5 s, a name lookup's timeout)
        ctrl = controller(reporter(hung))
        cls, _ = handler(ctrl)
        with _OutsideHung() as outside:
            secs, raw = timed(lambda: post(cls, f"/sources/{SRC}/start"), 10.0)
        self.assertIsNotNone(secs)
        self.assertIn(b"200 OK", raw)
        self.assertGreaterEqual(secs, 1.2)                  # the overlay's status and its network check, in the start
        self.assertEqual(hung.calls, 2)
        self.assertEqual(outside.calls, [])

    def test_under_the_line_the_start_never_waits(self):
        hung = Hung(30.0)                # hung: never answers inside the test unless let go
        rep = reporter(hung)
        sl = start_local.StartLocal()
        sl.wrap(rep)
        ctrl = controller(rep)
        cls, _ = handler(ctrl, start_local_obj=sl)
        try:
            with _OutsideHung() as outside:
                secs, raw = timed(lambda: post(cls, f"/sources/{SRC}/start"), 5.0)
            self.assertIsNotNone(secs, "the start waited on the outside")
            self.assertLess(secs, 0.3)
            self.assertIn(b"200 OK", raw)
            body = raw.split(b"\r\n\r\n", 1)[1].decode()
            self.assertIn('"ready": true', body)
            self.assertIn('"not_read_yet"', body)               # the overlay object: none read yet
            self.assertEqual(outside.calls, [])                 # nothing in the start asked the outside
            self.assertEqual(sl.read_after, 1)                  # one read, after (both status builds share it)
            print(f"\n    B410: start with every outside call hung: {secs * 1000:.0f} ms", file=sys.stderr)
        finally:
            hung.go.set()

    def test_the_read_after_fills_the_next_start(self):
        hung = Hung(0.0)
        rep = reporter(hung)
        sl = start_local.StartLocal(spawn=lambda fn: fn())       # the read after, at once (in the test)
        sl.wrap(rep)
        ctrl = controller(rep)
        cls, _ = handler(ctrl, start_local_obj=sl)
        post(cls, f"/sources/{SRC}/start")
        raw = post(cls, f"/sources/{SRC}/start")
        body = raw.split(b"\r\n\r\n", 1)[1].decode()
        self.assertNotIn("not_read_yet", body)
        self.assertIn('"provider": "tailscale"', body)

    def test_other_callers_read_as_today(self):
        hung = Hung(0.0)
        rep = reporter(hung)
        sl = start_local.StartLocal(spawn=lambda fn: self.fail("no read after outside a start"))
        sl.wrap(rep)
        self.assertEqual(rep.status_field()["provider"], "tailscale")
        self.assertEqual(hung.calls, 2)

    def test_a_failed_start_does_not_wait_either(self):
        hung = Hung(30.0)
        rep = reporter(hung)
        sl = start_local.StartLocal()
        sl.wrap(rep)
        ctrl = controller(rep)
        ctrl.catalog.media = TMP / "missing.mkv"
        cls, _ = handler(ctrl, start_local_obj=sl)
        try:
            secs, raw = timed(lambda: post(cls, f"/sources/{SRC}/start"), 5.0)
            self.assertIsNotNone(secs)
            self.assertLess(secs, 0.3)
            self.assertIn(b"503", raw.split(b"\r\n", 1)[0])
        finally:
            hung.go.set()

    def test_absent_is_todays_start_byte_for_byte(self):
        """The handler and controller as committed (HEAD) against today's, the line absent: the same bytes, the same
        access row, the same overlay reads."""
        try:
            head = subprocess.run(["git", "-C", str(ROOT), "show", "HEAD:companion/privyhub_service.py"],
                                  capture_output=True, text=True, timeout=20, check=True).stdout
        except Exception as exc:  # pragma: no cover
            self.skipTest(f"no committed copy: {type(exc).__name__}")
        outs = []
        for src in (head, SOURCE):
            hung = Hung(0.0)
            ctrl = controller(reporter(hung), src=src)
            cls, log = handler(ctrl, src=src)
            raws = [post(cls, f"/sources/{SRC}/start"), post(cls, "/sources/nosuch/start")]
            outs.append((raws, log, hung.calls))
        self.assertEqual(outs[0], outs[1])
        self.assertIn(SRC, outs[1][1][0])                       # today's row, as it was

    def test_the_service_reads_the_line_only_where_the_start_acts(self):
        tree = ast.parse(SOURCE)
        self.assertFalse(any("start_local" in ast.unparse(n) for n in tree.body
                             if isinstance(n, (ast.Import, ast.ImportFrom))))
        guarded = [n for n in tree.body if isinstance(n, ast.If) and "start_local" in ast.unparse(n)]
        self.assertEqual(len(guarded), 1)
        self.assertIn("PRIVYHUB_START_LOCAL", ast.unparse(guarded[0].test))
        self.assertEqual(SOURCE.count('"PRIVYHUB_START_LOCAL"'), 1)
        # wrapped before the telemetry takes the overlay's reader (so it sees the wrapped one)
        self.assertLess(SOURCE.index("START_LOCAL.wrap(OVERLAY_STATUS)"), SOURCE.index("WAN_TELEMETRY = None"))
        self.assertTrue(start_local.enabled({"PRIVYHUB_START_LOCAL": "1"}))
        for off in ({}, {"PRIVYHUB_START_LOCAL": ""}, {"PRIVYHUB_START_LOCAL": "0"}):
            self.assertFalse(start_local.enabled(off))


# ---- B414: the start's row by hash ---------------------------------------------------------------------------------

class B414StartRow(unittest.TestCase):
    def _row(self, games, target=f"/sources/{SRC}/start", timing=False):
        ctrl = controller(reporter(Hung(0.0)))
        cls, log = handler(ctrl, games=games)
        if timing:
            import rows_more
            rows_more.install_access_timing(cls)
        post(cls, target)
        return log

    def test_under_the_line_the_row_is_the_action_and_the_hash(self):
        log = self._row(GamesStub(movie_moves=object()))
        self.assertEqual(len(log), 1)
        row = log[0]
        self.assertIn(f'"POST /sources/{HASH}/start HTTP/1.1" 200', row)
        for name in NAMES:
            self.assertNotIn(name, row)
        self.assertEqual(HASH, movie_move.movie_hash(HASH))                    # 12-hex, B400's range rows' hash

    def test_with_the_answer_time_too(self):
        row = self._row(GamesStub(movie_moves=object()), timing=True)[0]
        self.assertRegex(row, rf'"POST /sources/{HASH}/start HTTP/1\.1" 200 - ms=\d+$')
        for name in NAMES:
            self.assertNotIn(name, row)

    def test_absent_the_row_as_today(self):
        row = self._row(GamesStub())[0]
        self.assertIn(f'"POST /sources/{SRC}/start HTTP/1.1" 200', row)

    def test_not_a_movie_file_the_row_as_today(self):
        row = self._row(GamesStub(movie_moves=object()), target=f"/sources/{LIVE}/start")[0]
        self.assertIn(f"/sources/{LIVE}/start", row)
        row = self._row(GamesStub(movie_moves=object()), target="/sources/nosuch/start")[0]
        self.assertIn("/sources/nosuch/start", row)

    def test_the_rule(self):
        h = lambda s: PATH if s == SRC else "unknown"  # noqa: E731
        hv = lambda s: vod_log.opaque_id(h(s)) if s == SRC else "unknown"  # noqa: E731
        self.assertEqual(movie_move.start_row_line(f"POST /sources/{SRC}/start HTTP/1.1", hv),
                         f"POST /sources/{HASH}/start HTTP/1.1")
        self.assertEqual(movie_move.start_row_line(f"POST /sources/{SRC}/start?x=1 HTTP/1.1", hv),
                         f"POST /sources/{HASH}/start HTTP/1.1")
        self.assertEqual(movie_move.start_row_line("GET /sources HTTP/1.1", hv), "GET /sources HTTP/1.1")
        self.assertEqual(movie_move.start_row_line(f"POST /sources/{SRC}/start HTTP/1.1", None),
                         f"POST /sources/{SRC}/start HTTP/1.1")
        self.assertEqual(movie_move.start_row_line(404, hv), 404)


if __name__ == "__main__":
    unittest.main()
