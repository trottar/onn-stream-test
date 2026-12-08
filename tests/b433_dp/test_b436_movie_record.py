#!/usr/bin/env python3
"""B436 (queue DP), the hub's half, under PRIVYHUB_MOVIE_REPORT (the line that writes a movie's record).

A movie's record carries the health block one level down, so its connection changes sat one level past the scrub's
depth and were dropped: on 12-08 the phone's movie report went relayed → direct with an empty list. The movie's
record now keeps them; the health beat's row and every other row keep today's depth. B434's start stages are kept.

    python3 -m unittest discover -s tests/b433_dp -v

Real `device_diag` over a temporary folder; nothing of the hub's own logs is touched. Names made up.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import device_diag  # noqa: E402

CHANGES = [{"at_ms": 1, "state": "relayed"}, {"at_ms": 2, "state": "direct"}]


def record():
    return {"started_at_ms": 5, "first_picture_ms": 900, "conn_at_start": "in_app_relayed",
            "health": {"connection": {"changes": CHANGES, "dropped": 0, "to_relayed": 1, "to_direct": 1,
                                      "net": {"other_vpn": True, "other_vpn_is": "other", "wifi_and_mobile": False},
                                      "name": "Living Room"}},
            "start": {"opens": [{"ms": 10, "kind": "head", "mem": False}, {"ms": 4300, "kind": "far", "mem": True}],
                      "tracks_ms": 5100, "decoder_ms": 5600, "decoder_init_ms": 480, "picture_ms": 6600}}


class MovieRecordDepth(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="b436_", dir=os.environ.get("TMPDIR")))
        (self.root / "logs").mkdir()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)   # the test's own folder only

    def written(self):
        return [json.loads(x) for x in (self.root / "logs" / device_diag.MOVIE_LOG_NAME).read_text().splitlines()]

    def test_the_movie_record_keeps_its_connection_changes_and_its_start(self):
        log = device_diag.MovieReportLog(self.root)
        self.assertTrue(log.accept({"movie": "0123456789ab", "record": record(), "final": True,
                                    "device_class": "handheld"})["ok"])
        r = self.written()[0]["record"]
        conn = r["health"]["connection"]
        self.assertEqual(conn["changes"], CHANGES)
        self.assertEqual((conn["to_relayed"], conn["to_direct"]), (1, 1))
        self.assertEqual(conn["net"], {"other_vpn": True, "other_vpn_is": "other", "wifi_and_mobile": False})
        self.assertNotIn("name", conn)                               # a name is still never kept
        self.assertEqual(r["start"]["opens"][1], {"ms": 4300, "kind": "far", "mem": True})
        self.assertEqual(r["start"]["decoder_init_ms"], 480)

    def test_the_beat_and_every_other_row_keep_todays_depth(self):
        deep = {"a": {"b": {"c": {"d": {"e": 1}}}}}
        self.assertEqual(device_diag.scrub(deep), {"a": {"b": {"c": {}}}})
        self.assertEqual(device_diag.scrub(deep, 0, device_diag.MOVIE_RECORD_DEPTH), deep)   # one level more
        deeper = {"a": {"b": {"c": {"d": {"e": {"f": 1}}}}}}
        self.assertEqual(device_diag.scrub(deeper, 0, device_diag.MOVIE_RECORD_DEPTH), {"a": {"b": {"c": {"d": {}}}}})
        beat = {"connection": {"changes": CHANGES}}
        self.assertEqual(device_diag.scrub(beat)["connection"]["changes"], CHANGES)   # the beat kept them before too

    def test_without_the_line_no_movie_report(self):
        self.assertFalse(device_diag.movie_report_enabled({}))


if __name__ == "__main__":
    unittest.main()
