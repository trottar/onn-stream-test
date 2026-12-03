#!/usr/bin/env python3
"""B321 (queue CQ): the check reads the report of the onn's newest build; the overlay-home row's words fit B305.

    python3 -m unittest discover -s tests/b321_small_things -v
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "companion"))

import e1_suite  # noqa: E402
import remote_umbrella  # noqa: E402


def write(tmp: Path, heartbeats: list[dict], reports: list[tuple[str, dict]]):
    hb = tmp / "hb.log"
    hb.write_text("".join(json.dumps(h) + "\n" for h in heartbeats))
    sd = tmp / "sess"
    sd.mkdir()
    for name, rep in reports:
        (sd / name).write_text(json.dumps({"report": rep}))
    return hb, sd


class Check(unittest.TestCase):
    def test_newest_report_of_the_heartbeats_build(self):
        # 12-03: the removed test build's report is newest; the onn's heartbeats come from the kept build
        with tempfile.TemporaryDirectory() as t:
            hb, sd = write(Path(t),
                           [{"device_class": "tv", "app_version": "kept", "received_at_utc": "2026-12-03T16:50:00Z"}],
                           [("native_decoder_20261203_164000_000.json",
                             {"device_class": "tv", "app_version": "kept", "path": "overlay_in_app",
                              "overlay_decided_by": "setting"}),
                            ("native_decoder_20261203_164500_000.json",
                             {"device_class": "tv", "app_version": "removed", "path": "direct",
                              "overlay_decided_by": "off"})])
            r = e1_suite.onn_app_report(hb, sd)
            self.assertEqual(r["app_version"], "kept")
            self.assertEqual((r["path"], r["decided_by"]), ("overlay_in_app", "setting"))

    def test_a_report_with_no_build_is_taken_as_before(self):
        with tempfile.TemporaryDirectory() as t:
            hb, sd = write(Path(t), [{"device_class": "tv", "app_version": "kept"}],
                           [("native_decoder_20261203_164500_000.json", {"device_class": "tv", "path": "direct"})])
            self.assertEqual(e1_suite.onn_app_report(hb, sd)["path"], "direct")

    def test_no_heartbeat_newest_tv_report(self):
        with tempfile.TemporaryDirectory() as t:
            hb, sd = write(Path(t), [], [("native_decoder_20261203_164500_000.json",
                                          {"device_class": "tv", "app_version": "x", "path": "direct"})])
            r = e1_suite.onn_app_report(hb, sd)
            self.assertIsNone(r["app_version"])
            self.assertEqual(r["path"], "direct")

    def test_other_devices_reports_skipped(self):
        with tempfile.TemporaryDirectory() as t:
            hb, sd = write(Path(t), [{"device_class": "tv", "app_version": "kept"}],
                           [("native_decoder_20261203_164000_000.json",
                             {"device_class": "tv", "app_version": "kept", "path": "overlay_in_app"}),
                            ("native_decoder_20261203_164500_000.json",
                             {"device_class": "handheld", "app_version": "kept", "path": "direct"})])
            self.assertEqual(e1_suite.onn_app_report(hb, sd)["path"], "overlay_in_app")


class RowWords(unittest.TestCase):
    def test_overlay_home_words_name_b305s_cases(self):
        w = remote_umbrella.WHY["overlay-home"]
        for words in ("upstream network", "the hub's own public address", "beyond the upstream network",
                      "short ping", "B305"):
            self.assertIn(words, w)
        self.assertNotIn("a private far end on the hub's upstream network", w)   # B289's words for every case


if __name__ == "__main__":
    unittest.main()
