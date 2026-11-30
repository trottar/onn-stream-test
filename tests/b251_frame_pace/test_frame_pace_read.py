"""B251 / B252: tools/frame_pace_read.py reads a made-up report; absent parts are null; nothing identifying printed."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import frame_pace_read as fpr  # noqa: E402

REP = {"report": {
    "duration_ms": 300000, "app_version": "0123abcd", "debug_properties": {"debug.privyhub.frame_pace": "2"},
    "decoder": {"stale_output_drops": 25},
    "shown_pace": {"hist": [900, 80, 10, 8, 2], "refreshes_missed": 150,
                   "panel": {"trust": "panel: on the grid", "never_shown": 50, "refreshes_shown_twice": 60,
                             "hist": [950, 40, 5, 4, 1], "release_to_panel_p50_ms": 20.1, "release_to_panel_p95_ms": 30.2,
                             "on_vsync_grid_share": 0.99, "echo_share": 0.0, "callbacks": 990, "releases": 1000}},
    "frame_pace": {"target_refreshes": 2, "dropped_to_catch_up": 20, "rate_drops_expected_per_min": 3.6,
                   "empty_beats": 10, "added_delay_p50_ms": 33.4, "added_delay_p95_ms": 33.4},
    "press_timing": {"presses": 40, "press_to_shown_p50_ms": 80.0, "press_to_shown_p95_ms": 120.0,
                     "stage_p50_ms": {"rx_to_shown": 45.0}},
    "game_session": {"game": {"id": "SECRET-ID", "path": "/secret/path"}}}}


class T(unittest.TestCase):
    def test_reads_every_part_per_minute(self):
        o = fpr.read(REP)
        self.assertEqual(o["minutes"], 5.0)
        self.assertEqual(o["stale_cut_per_min"], 5.0)
        self.assertEqual(o["shown_missed_per_min"], 30.0)
        self.assertEqual(o["shown_over_50_share"], 0.01)
        self.assertEqual(o["panel"]["never_shown_per_min"], 10.0)
        self.assertEqual(o["panel"]["shown_twice_per_min"], 12.0)
        self.assertEqual(o["panel"]["trust"], "panel: on the grid")
        self.assertEqual(o["frame_pace"]["dropped_per_min"], 4.0)
        self.assertEqual(o["frame_pace"]["target_refreshes"], 2)
        self.assertEqual(o["frame_pace_property"], "2")
        self.assertEqual(o["rx_to_shown_p50_ms"], 45.0)

    def test_absent_parts_are_null(self):
        o = fpr.read({"report": {"duration_ms": 60000, "decoder": {"stale_output_drops": 3}}})
        self.assertIsNone(o["panel"])
        self.assertIsNone(o["frame_pace"])
        self.assertIsNone(o["shown_missed_per_min"])
        self.assertIsNone(o["press_to_shown_p50_ms"])
        self.assertEqual(o["stale_cut_per_min"], 3.0)

    def test_the_command_prints_nothing_identifying(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as d:
            p = os.path.join(d, "native_decoder_20261130_000000_000.json")
            with open(p, "w") as f:
                json.dump(REP, f)
            out = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "tools", "frame_pace_read.py"), p],
                                 capture_output=True, text=True, check=True).stdout
            self.assertNotIn("SECRET", out)
            self.assertNotIn("/secret", out)
            self.assertEqual(json.loads(out)["panel"]["callbacks"], 990)
            self.assertEqual(fpr.newest(d), p)

    def test_no_report_says_so(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as d:
            self.assertIsNone(fpr.newest(d))


if __name__ == "__main__":
    unittest.main()
