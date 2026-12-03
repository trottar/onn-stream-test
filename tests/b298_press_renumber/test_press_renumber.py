#!/usr/bin/env python3
"""B298: a new stream's presses are timed although the app numbers them from 1 again (companion/press_timing.py).
    python3 -m unittest discover -s tests/b298_press_renumber -v
Before: the hub kept the numbers of every earlier stream for as long as it ran, so a new stream's presses 1..n read
as already applied and no row was logged (the emulator, 12-03: four of five streams logged none). Made-up clocks and
a made-up encoder log; nothing sent on a network."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))
import press_timing as pt  # noqa: E402


class Sock:
    def __init__(self):
        self.sent = []

    def sendto(self, b, a):
        self.sent.append(b)


def stream(t, sock, seqs, t0, ts0):
    """One stream: each number pressed (sent a few times, as the app repeats its state), applied, then frames."""
    now, ts = t0, ts0
    for s in seqs:
        for _ in range(3):
            t.on_controller(0x8000 | s, 0, now, sock, ("c", 1))
            now += 0.005
        t.on_applied(s, now)
        for _ in range(3):
            now += 1 / 60
            ts += 1500
            t.on_frame_packet(ts, 7, now)
    return now, ts


class Renumber(unittest.TestCase):
    def _t(self, d):
        log = Path(d) / "video.log"
        log.write_bytes(b"")
        return pt.PressTiming(video_log=log, log_path=Path(d) / "pt.jsonl", mono=lambda: 0.0, wall=lambda: 0.0)

    def test_a_second_stream_from_1_is_logged(self):
        with tempfile.TemporaryDirectory() as d:
            t, sock = self._t(d), Sock()
            now, ts = stream(t, sock, [1, 2, 3, 4], 100.0, 0)
            self.assertEqual(t.counters["tags_sent"], 4)
            stream(t, sock, [1, 2, 3], now + 60.0, ts + 90_000 * 60)       # the next stream, a minute later
            self.assertEqual(t.counters["tags_sent"], 7)
            self.assertEqual(t.counters["renumbered"], 1)
            rows = (Path(d) / "pt.jsonl").read_text().splitlines()
            self.assertEqual(len(rows), 7)
            self.assertTrue(all('"apply_to_forward_us": ' in r and '"apply_to_forward_us": null' not in r for r in rows))

    def test_held_and_late_packets_are_not_a_new_numbering(self):
        with tempfile.TemporaryDirectory() as d:
            t, sock = self._t(d), Sock()
            now, _ = stream(t, sock, [1, 2, 3, 4], 100.0, 0)
            for k in range(600):                                     # 4 held: its number repeats for 12 s
                t.on_controller(0x8000 | 4, 0, now + k * 0.02, sock, ("c", 1))
            t.on_controller(0x8000 | 3, 0, now + 0.05, sock, ("c", 1))       # a late copy of 3, within 10 s
            self.assertEqual(t.counters["renumbered"], 0)
            self.assertEqual(t.counters["sequences"], 4)
            self.assertEqual(t.counters["tags_sent"], 4)

    def test_the_15_bit_wrap(self):
        with tempfile.TemporaryDirectory() as d:
            t, sock = self._t(d), Sock()
            now, ts = stream(t, sock, [5], 100.0, 0)
            now, ts = stream(t, sock, list(range(0x7FFE, 0x8000)), now, ts)   # 32766, 32767, then 0, 1 ...
            stream(t, sock, [0, 1, 5], now, ts)                               # ... 5 again, 260 numbers on
            self.assertEqual(t.counters["tags_sent"], 6)


if __name__ == "__main__":
    unittest.main()
