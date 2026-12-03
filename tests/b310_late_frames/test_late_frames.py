#!/usr/bin/env python3
"""B310 (queue CO): the decoder's late frames (and overflows) in every heartbeat, into the rows and the minutes
table, so a part's halves can be read; an older app = empty.
    python3 -m unittest discover -s tests/b310_late_frames -v
"""
from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))
from games import native_stream_heartbeat as hb  # noqa: E402

spec = importlib.util.spec_from_file_location("session_review_b310", ROOT / "tools" / "session_review.py")
sr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sr)


def rows(vals, t0=0.0, step=2.0):
    return [(t0 + i * step, {"late": v}) for i, v in enumerate(vals)]


class TheRows(unittest.TestCase):
    def test_the_hub_keeps_them(self):
        self.assertIn("stale_output_drops", hb.LOSS_FIELDS)
        self.assertIn("queue_overflow_drops", hb.LOSS_FIELDS)
        games = (ROOT / "companion" / "plugins" / "games.py").read_text()
        i = games.index("# B310 (queue CO): the decoder's late frames and its queue's overflows, same rule")
        self.assertIn('"stale_output_drops",', games[i:i + 300])

    def test_the_app_sends_them(self):
        nsa = (ROOT / "PrivyHub/app/src/main/java/streaming/NativeStreamActivity.kt").read_text()
        self.assertIn('"&stale_output_drops=${dec.staleOutputDrops}" +', nsa)
        self.assertIn('"&queue_overflow_drops=${dec.queueOverflowDrops}" +', nsa)

    def test_the_extractor(self):
        r = sr.ex_heartbeat({"stale_output_drops": 7, "queue_overflow_drops": 2})
        self.assertEqual((r["late"], r["overflow"]), (7, 2))
        r = sr.ex_heartbeat({})
        self.assertEqual((r["late"], r["overflow"]), (None, None))


class TheMinutes(unittest.TestCase):
    def test_a_minute(self):
        self.assertEqual(sr.minute_late(rows([10, 12, 12, 15])), 5)

    def test_a_reset_is_skipped(self):
        self.assertEqual(sr.minute_late(rows([10, 12, 0, 3])), 5)      # a decoder rebuild

    def test_an_older_app_is_empty(self):
        self.assertIsNone(sr.minute_late(rows([None, None])))
        self.assertIsNone(sr.minute_late([]))

    def test_the_table_has_the_column(self):
        out = []
        empty = type("P", (), {"stream_files": lambda self, *a, **k: []})()
        sr.minutes(empty, 0, 0, out=out.append)
        self.assertIn("| late frames |", out[0])
        self.assertEqual(out[0].count("|"), out[1].count("|"))


class TheHalves(unittest.TestCase):
    def test_a_part_split_in_two(self):
        rs = rows([0, 3, 5, 9, 20, 26], t0=100.0, step=60.0)          # minutes 100..400 s
        whole = sr.late_between(rs, 100.0, 400.0)
        first = sr.late_between(rs, 100.0, 250.0)
        second = sr.late_between(rs, 250.0, 400.0)
        self.assertEqual((whole, first, second), (26, 5, 21))
        self.assertEqual(first + second, whole)

    def test_an_older_app(self):
        self.assertIsNone(sr.late_between(rows([None, None]), 0, 10))

    def test_before_the_first_count(self):
        self.assertIsNone(sr.late_between(rows([4, 6], t0=50.0), 0, 10))
        self.assertEqual(sr.late_between(rows([4, 6], t0=50.0), 0, 60), 2)


if __name__ == "__main__":
    unittest.main()
