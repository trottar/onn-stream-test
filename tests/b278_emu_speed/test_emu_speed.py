#!/usr/bin/env python3
"""B278: tools/session_review.py fills a row's emulator_speed -- GameCube from Dolphin's vblank times kept per launch
(anchored at the file's last write), PS2 and the timer systems only a sign from the hub's unchanged pictures less the
59.94 beat's share, never "full speed"; rows with neither stay None. `emu-speed --table` rewrites a copy and refuses
the hub's own table; `ingest` without `--emu-speed` leaves the column None as before. Made-up folders only.

    python3 -m unittest discover -s tests/b278_emu_speed -v
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import session_review as sr  # noqa: E402


def utc(t):
    return time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(t))


class EmuSpeed(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = self.tmp.name
        self.t_end = 1796000000.0
        os.makedirs(os.path.join(self.repo, sr.GC_LOGS))

    def tearDown(self):
        self.tmp.cleanup()

    def vblank_file(self, intervals):
        p = os.path.join(self.repo, sr.GC_LOGS, "20261201T000000Z-vblank_times.txt")
        with open(p, "w") as fh:
            fh.write("".join("%.6f\n" % x for x in intervals))
        os.utime(p, (self.t_end, self.t_end))
        return p

    def test_gamecube_full_speed_and_late(self):
        self.vblank_file([16.683] * 7200)                                # 2 min, steady
        files = sr.gc_vblank_files(self.repo)
        self.assertAlmostEqual(files[0][0], self.t_end - 7200 * 0.016683, places=3)
        got = sr.gc_speed(files, self.t_end - 60, self.t_end)
        self.assertEqual(got["source"], "dolphin_vblank")
        self.assertTrue(got["full_speed"])
        self.assertAlmostEqual(got["emu_fps_mean"], 59.94, places=1)
        self.assertEqual(got["emu_late_per_min"], 0.0)
        self.vblank_file([16.683] * 3000 + [120.0] * 5 + [16.683] * 3000)   # five late frames inside a minute
        got = sr.gc_speed(sr.gc_vblank_files(self.repo), self.t_end - 100, self.t_end)
        self.assertFalse(got["full_speed"])
        self.assertGreater(got["emu_late_per_min"], 1.0)
        self.assertIsNone(sr.gc_speed(sr.gc_vblank_files(self.repo), self.t_end + 10, self.t_end + 70))   # no cover

    def test_ps2_is_a_sign_never_full_speed(self):
        fr = [(self.t_end - 60 + i, {"small": 2 if i % 2 else 0}) for i in range(60)]
        got = sr.small_sign("ps2", fr)
        self.assertEqual((got["source"], got["sign"]), ("hub_small_frames", True))
        self.assertNotIn("full_speed", got)
        self.assertEqual((got["small_per_min"], got["beat_share_per_min"], got["off_beat_per_min"]), (60.0, 3.6, 56.4))
        self.assertEqual(sr.small_sign("n64", fr)["beat_share_per_min"], 0.0)            # RetroArch runs at 60
        self.assertEqual(sr.small_sign("ps2", [(self.t_end, {"small": 30})])["half_rate_seconds_share"], 1.0)
        self.assertIsNone(sr.small_sign("ps2", [(self.t_end, {"small": None})]))       # an older hub's rows

    def test_rows_and_the_table_copy(self):
        self.vblank_file([16.683] * 7200)
        fr = [(self.t_end - 50 + i, {"small": 1}) for i in range(40)]
        gc = {"start_utc": utc(self.t_end - 60), "end_utc": utc(self.t_end), "system": "gc"}
        ps2 = {"start_utc": utc(self.t_end - 50), "end_utc": utc(self.t_end - 10), "system": "ps2"}
        old = {"start_utc": utc(self.t_end - 9000), "end_utc": utc(self.t_end - 8900), "system": "ps1"}
        files = sr.gc_vblank_files(self.repo)
        self.assertEqual(sr.emu_speed(gc, fr, files)["source"], "dolphin_vblank")
        self.assertEqual(sr.emu_speed(ps2, fr, files)["source"], "hub_small_frames")
        self.assertIsNone(sr.emu_speed(old, fr, files))
        self.assertIsNone(sr.emu_speed({"system": "ps2"}, fr, files))
        # the command over a copy: the copy rewritten, the hub's own table refused
        games = os.path.join(self.repo, "logs", "games")
        os.makedirs(games)
        with open(os.path.join(games, "native_frame_sizes.jsonl"), "w") as fh:
            for t, r in fr:
                fh.write(json.dumps({"at_utc": utc(t), "frames": 60, "small_frames": r["small"]}) + "\n")
        copy = os.path.join(self.repo, "copy.jsonl")
        with open(copy, "w") as fh:
            for r in (gc, ps2, old):
                fh.write(json.dumps(dict(r, emulator_speed=None)) + "\n")
        paths = sr.Paths(repo=self.repo, diag=os.path.join(self.repo, "diag"), extras=[], table=copy)
        out = []
        rows = sr.emu_speed_table(paths, out=out.append)
        self.assertEqual([(r["emulator_speed"] or {}).get("source") for r in rows],
                         ["dolphin_vblank", "hub_small_frames", None])
        self.assertIn("2 of 3 rows filled", out[0])
        reread = [json.loads(l) for l in open(copy)]
        self.assertEqual(reread[0]["emulator_speed"]["source"], "dolphin_vblank")
        live = sr.Paths(repo=self.repo, diag=os.path.join(self.repo, "diag"), extras=[])
        os.makedirs(os.path.dirname(live.table))
        with open(live.table, "w") as fh:
            fh.write(json.dumps(dict(gc, emulator_speed=None)) + "\n")
        with self.assertRaises(SystemExit):
            sr.emu_speed_table(live, out=out.append)
        self.assertIsNone(json.loads(open(live.table).read())["emulator_speed"])        # untouched

    def test_ingest_without_the_flag_is_today(self):
        self.assertEqual(sr.ingest.__defaults__[-1], False)                              # emu off by default
        import inspect
        self.assertIn('"emulator_speed": None', inspect.getsource(sr.build_row))     # a new row: None, as before


if __name__ == "__main__":
    unittest.main()
