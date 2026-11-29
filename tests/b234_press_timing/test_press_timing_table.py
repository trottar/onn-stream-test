#!/usr/bin/env python3
"""B234 (table): session_review reads the client report's press_timing when present (press_to_shown p50 / p95, the
per-stage medians, the control echo) and leaves the fields empty when not (made-up hubs; temp folders removed).

    python3 -m unittest discover -s tests/b234_press_timing -p 'test_press_timing_table.py' -v
"""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


sr = load("session_review", ROOT / "tools" / "session_review.py")
base = load("b226_tests", ROOT / "tests" / "b226_session_review" / "test_session_review.py")


class Table(unittest.TestCase):
    def test_present_and_absent(self):
        with tempfile.TemporaryDirectory() as d:
            h = base.Hub(d)
            h.stream(base.DAY - 20000, 600, pads=1, presses=50)
            h.stream(base.DAY - 10000, 600, pads=1, presses=50)
            first = sorted((h.games / "decoder_sessions").iterdir())[0]
            j = json.loads(first.read_text())
            j["report"]["press_timing"] = {"schema": "privyhub_press_timing_v1", "presses": 40,
                                           "press_to_shown_p50_ms": 71.5, "press_to_shown_p95_ms": 120.0,
                                           "stage_p50_ms": {"send_wait": 4.0, "uplink": 20.0, "rx_to_shown": 18.0},
                                           "control_round_trip_ms": 55}
            first.write_text(json.dumps(j))
            rows = sorted(sr.ingest(h.paths, now=base.DAY, out=lambda s: None), key=lambda r: r["start_utc"])
            a, b = rows
            self.assertEqual((a["press_to_shown_p50_ms"], a["press_to_shown_p95_ms"], a["press_presses"]), (71.5, 120.0, 40))
            self.assertEqual((a["press_send_wait_p50_ms"], a["press_uplink_p50_ms"], a["press_rx_to_shown_p50_ms"]), (4.0, 20.0, 18.0))
            self.assertIsNone(a["press_hub_apply_p50_ms"])              # a stage the report does not hold: empty
            self.assertEqual(a["press_control_round_trip_ms"], 55)
            for k in [k for k in b if k.startswith("press_")]:
                self.assertIsNone(b[k], k)                              # no press_timing: every field empty


if __name__ == "__main__":
    unittest.main()
