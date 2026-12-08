#!/usr/bin/env python3
"""B438 (queue DP), the hub's small rows, under the lines that write them.

- PRIVYHUB_MOVIE_MOVE: every row Stop and Restart writes its `movie_remote_told` row once, on whichever channel said
  it first (the holder's poll or its beat). On 12-08 the first of two Restarts was said on the TV box's poll and had
  no row.
- PRIVYHUB_ROWS_MORE: one access row a journal line (a row's text and its newline are two writes; two request
  threads ran two rows together).

    python3 -m unittest discover -s tests/b433_dp -v

B429's movie rig (the real games plugin and movie_move over fakes). Devices and names made up.
"""
from __future__ import annotations

import importlib.util
import io
import sys
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import movie_move  # noqa: E402
import rows_more  # noqa: E402

_spec = importlib.util.spec_from_file_location("b429_rig_b438", ROOT / "tests/b429_dm/test_b429_row_menu.py")
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)
M = B.M
TAB, PHONE = B.TAB, B.PHONE


def tearDownModule():
    B.tearDownModule()


def told(r):
    return [x for x in r.rows("movie_move") if x["step"] == "movie_remote_told"]


class ToldRows(unittest.TestCase):
    def test_two_restarts_the_first_said_on_the_poll_both_have_a_row(self):
        r = B.remote_rig()
        first = r.post(PHONE, "movie-remote", holder="dev-tab", do="restart")["request"]
        self.assertEqual(M.mpoll(r, TAB, rm="1")["movie_notice"]["request"], first)   # said on the poll
        second = r.post(PHONE, "movie-remote", holder="dev-tab", do="restart")["request"]
        self.assertEqual(M.beat(r, TAB, 90_000)["notice"]["request"], second)          # the second on the beat
        rows = told(r)
        self.assertEqual([(x["do"], x["via"]) for x in rows], [("restart", "poll"), ("restart", "beat")])
        self.assertEqual(len(rows), 2)

    def test_said_on_the_poll_and_again_on_the_beat_one_row(self):
        r = B.remote_rig()
        r.post(PHONE, "movie-remote", holder="dev-tab", do="stop")
        M.mpoll(r, TAB, rm="1")
        M.mpoll(r, TAB, rm="1")
        self.assertEqual(M.beat(r, TAB, 82_000)["notice"]["do"], "stop")
        self.assertEqual([(x["do"], x["via"]) for x in told(r)], [("stop", "poll")])
        self.assertNotIn("dev-tab", r.p._movie_moves.plays)   # the beat still drops the stopped play

    def test_the_beat_alone_as_before(self):
        r = B.remote_rig()
        r.post(PHONE, "movie-remote", holder="dev-tab", do="restart")
        M.beat(r, TAB, 90_000)
        self.assertEqual([(x["do"], x["via"]) for x in told(r)], [("restart", "beat")])

    def test_a_told_row_names_no_device_and_no_movie(self):
        r = B.remote_rig()
        r.post(PHONE, "movie-remote", holder="dev-tab", do="restart")
        M.mpoll(r, TAB, rm="1")
        row = told(r)[0]
        self.assertEqual(set(row) - {"event", "at_utc", "t", "ts"}, {"step", "do", "via", "to_class", "after_ms"})
        self.assertNotIn("dev-tab", repr(row))


class _Handler:
    """A request handler whose row is a print(): its text, a pause, then its newline (two writes)."""
    out: io.StringIO

    def parse_request(self):
        return True

    def log_message(self, format, *args):
        type(self).out.write(format % args)
        time.sleep(0.002)
        type(self).out.write("\n")


def run_rows(cls, n=40):
    cls.out = io.StringIO()

    def one(i):
        h = cls()
        h.parse_request()
        h.log_message('"GET /row/%d HTTP/1.1" %s', i, "200")
    ts = [threading.Thread(target=one, args=(i,)) for i in range(n)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    return cls.out.getvalue().splitlines()


class AccessRows(unittest.TestCase):
    def test_one_row_a_line_with_the_line(self):
        cls = type("H1", (_Handler,), {})
        rows_more.install_access_timing(cls)
        lines = run_rows(cls)
        self.assertEqual(len(lines), 40)
        for ln in lines:
            self.assertRegex(ln, r'^"GET /row/\d+ HTTP/1\.1" 200 ms=\d+$')

    def test_without_the_line_the_rows_run_together_as_on_12_08(self):
        lines = run_rows(type("H0", (_Handler,), {}))   # rows_more never installed: today's writer
        self.assertTrue(any(ln.count("GET") > 1 for ln in lines) or len(lines) != 40, lines[:3])

    def test_both_lines_absent_means_neither_module_runs(self):
        self.assertFalse(movie_move.enabled({}))
        self.assertFalse(rows_more.enabled({}))


if __name__ == "__main__":
    unittest.main()
