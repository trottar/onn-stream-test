#!/usr/bin/env python3
"""B243 (hub and table): PRIVYHUB_SHOWN_PACE=1 -- the relay's 1-s frame-size rows gain `small_frames` (frames under
400 bytes: what an unchanged picture encodes to); the heartbeat keeps the client's `shown_hist` / `shown_missed`;
the session table reads both (and the report's `shown_pace`), empty when absent. Flag absent = HEAD byte for byte:
the relay's rows are compared with the relay before B243 (a594ce6f, from git archive), the heartbeat rows with its route.
Temp folders removed by the harness.

    python3 -m unittest discover -s tests/b243_shown_pace -v
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROBE = ROOT / "tests" / "b238_one_build" / "hb_probe.py"
HB = "sequence={}&interval_ms=2000&last_output_age_ms=16&rendered_frames=600&queued_frames=0&rx_packets=900&elapsed_ms=10000"
PRE_B243 = "a594ce6f"      # the hub before B243 (pinned, not HEAD: HEAD moves once this is committed)
FRAMES = [(1, 120), (1, 399), (2, 650), (14, 14000), (1, 400), (40, 52000), (1, 60)]   # (packets, payload bytes)


def head_companion(dest):
    tar = Path(dest) / "head.tar"
    with open(tar, "wb") as fh:
        subprocess.run(["git", "-C", str(ROOT), "archive", PRE_B243, "companion"], stdout=fh, check=True)
    with tarfile.open(tar) as t:
        t.extractall(dest, filter="data")
    return Path(dest) / "companion"


RELAY_PROBE = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import native_fec_relay as r
rel = r.NativeVideoFecRelay()
frames = json.loads(sys.argv[2])
t = 1795941950.2
for i, (p, b) in enumerate(frames):
    rel._frame_packets, rel._frame_payload_bytes = p, b
    rel._close_frame_locked(t + i * 0.016, marked=True)
rel._roll_frame_bucket_locked()
print(json.dumps(list(rel._frame_buckets), sort_keys=True))
'''


def relay_rows(comp, flag):
    env = {k: v for k, v in os.environ.items() if not k.startswith("PRIVYHUB_")}
    if flag:
        env["PRIVYHUB_SHOWN_PACE"] = "1"
    out = subprocess.run([sys.executable, "-B", "-c", RELAY_PROBE, str(comp), json.dumps(FRAMES)], capture_output=True,
                         text=True, env=env, timeout=60)
    if out.returncode != 0:
        raise AssertionError(out.stderr[-2000:])
    return json.loads(out.stdout)


def hb_rows(comp, queries, flag):
    with tempfile.TemporaryDirectory() as root:
        env = {k: v for k, v in os.environ.items() if not k.startswith("PRIVYHUB_")}
        if flag:
            env["PRIVYHUB_SHOWN_PACE"] = "1"
        out = subprocess.run([sys.executable, "-B", str(PROBE), str(comp), root] + queries, capture_output=True,
                             text=True, env=env, timeout=60)
        if out.returncode != 0:
            raise AssertionError(out.stderr[-2000:])
        lines = [json.loads(l) for l in out.stdout.splitlines() if l.strip()]
        return lines[:len(queries)], lines[len(queries):]


def strip_time(r):
    return {k: v for k, v in r.items() if k != "received_at_utc"}


class Hub(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._td = tempfile.TemporaryDirectory()
        cls.old = head_companion(cls._td.name)
        cls.new = ROOT / "companion"

    @classmethod
    def tearDownClass(cls):
        cls._td.cleanup()

    def test_relay_rows_absent_are_heads_and_on_add_small_frames(self):
        head = relay_rows(self.old, False)
        self.assertEqual(relay_rows(self.new, False), head)                  # absent: HEAD's rows exactly
        self.assertEqual(relay_rows(self.old, True), head)                   # HEAD ignores the flag
        on = relay_rows(self.new, True)
        self.assertEqual(len(on), 1)
        self.assertEqual(on[0]["small_frames"], 3)                           # 120, 399, 60 bytes (400 is not under)
        self.assertEqual({k: v for k, v in on[0].items() if k != "small_frames"}, head[0])

    def test_heartbeat_absent_is_heads_and_on_keeps_the_window(self):
        q = [HB.format(1) + "&shown_hist=50,52,3,1,0&shown_missed=7", HB.format(2) + "&shown_hist=1,2&shown_missed=x"]
        res_old, rows_old = hb_rows(self.old, q, True)
        res_off, rows_off = hb_rows(self.new, q, False)
        res_on, rows_on = hb_rows(self.new, q, True)
        self.assertEqual([r["ok"] for r in res_old + res_off + res_on], [True] * 6)
        self.assertEqual([strip_time(r) for r in rows_off], [strip_time(r) for r in rows_old])
        self.assertEqual((rows_on[0]["shown_hist"], rows_on[0]["shown_missed"]), ([50, 52, 3, 1, 0], 7))
        self.assertNotIn("shown_hist", rows_on[1])                           # malformed: dropped
        self.assertNotIn("shown_missed", rows_on[1])
        self.assertEqual({k: v for k, v in strip_time(rows_on[0]).items() if not k.startswith("shown_")}, strip_time(rows_old[0]))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


sr = load("session_review_b243", ROOT / "tools" / "session_review.py")
base = load("b226_for_b243", ROOT / "tests" / "b226_session_review" / "test_session_review.py")
base.sr = sr


class Table(base.Base):
    def frames(self, start, length, small):
        with open(self.hub.games / "native_frame_sizes.jsonl", "a") as fh:
            for i in range(int(length)):
                t = start + i
                row = {"schema": "privyhub_native_frame_sizes_v1", "at_utc": dt.datetime.fromtimestamp(t, dt.timezone.utc)
                       .strftime("%Y-%m-%dT%H:%M:%S.000Z"), "frames": 60, "mean_packets": 10.0}
                if small is not None:
                    row["small_frames"] = small
                fh.write(json.dumps(row) + "\n")

    def test_read_when_present_empty_when_not(self):
        h = self.hub
        h.stream(base.DAY - 30000, 600, pads=1, presses=50)
        self.frames(base.DAY - 30000, 600, None)
        h.stream(base.DAY - 20000, 600, pads=1, presses=50)
        self.frames(base.DAY - 20000, 600, 2)
        p = sorted((h.games / "decoder_sessions").glob("*.json"))[-1]
        j = json.loads(p.read_text())
        j["report"]["shown_pace"] = {"schema": "privyhub_shown_pace_v1", "refresh_hz": 60.0, "hist": [30000, 5000, 900, 90, 10],
                                     "refreshes_missed": 1200, "max_gap_ms": 412.5}
        p.write_text(json.dumps(j))
        rows = sorted(sr.ingest(h.paths, now=base.DAY, out=self.out), key=lambda r: r["start_utc"])
        keys = ("shown_hist", "shown_over_50_share", "shown_missed_per_min", "shown_max_gap_ms", "hub_small_frames_per_min",
                "hub_small_frames_max_per_s")
        self.assertEqual([rows[0][k] for k in keys], [None] * 6)
        self.assertEqual(rows[1]["shown_hist"], [30000, 5000, 900, 90, 10])
        self.assertEqual(rows[1]["shown_over_50_share"], round(100 / 36000, 4))
        self.assertEqual(rows[1]["shown_missed_per_min"], 120.0)
        self.assertEqual(rows[1]["shown_max_gap_ms"], 412.5)
        self.assertEqual(rows[1]["hub_small_frames_per_min"], 120.0)
        self.assertEqual(rows[1]["hub_small_frames_max_per_s"], 2)
        # the review scores them when present, skips them when not
        rec = sr.review(h.paths, out=self.out)
        sc = {s["measure"]: s for s in rec["scores"]}
        self.assertEqual(sc["shown_missed_per_min"]["value"], 120.0)
        rec0 = sr.review(h.paths, session=rows[0]["id"], out=self.out)
        self.assertIsNone({s["measure"]: s for s in rec0["scores"]}["shown_missed_per_min"]["value"])


if __name__ == "__main__":
    unittest.main()
