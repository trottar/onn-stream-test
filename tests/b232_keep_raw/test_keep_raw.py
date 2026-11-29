#!/usr/bin/env python3
"""B232: catchup keeps each play session's raw rows in logs/session_review/raw/<id>.jsonl.gz (made-up hubs only;
the temp folders are removed by the harness).

- a play session's heartbeat (pad ids dropped), frame sizes, host samples, recovery events (game paths dropped) and
  ladder rows are kept, from the live file, a rotation and the keeper's chunk copies, each row once;
- not play: nothing kept; a play session whose rows are gone: "summary only", not an error;
- run again: nothing copied twice (the file's bytes and mtime unchanged), nothing ever removed;
- the nightly window and a live session: nothing written; catchup's last line says the counts and the disk used.

    python3 -m unittest discover -s tests/b232_keep_raw -v
"""
from __future__ import annotations

import gzip
import importlib.util
import json
import os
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
Hub, DAY, z = base.Hub, base.DAY, base.z


def extras(h, start, end, keeper_day="2026-11-20"):
    """Frame sizes in a rotation, host samples live, recovery and ladder rows in the keeper's chunks."""
    g = h.games
    with open(g / "stream_log_archive" / "native_frame_sizes.jsonl.1", "a") as fh:
        for t in range(int(start), int(end)):
            fh.write(json.dumps({"schema": "privyhub_native_frame_sizes_v1", "at_utc": z(t), "frames": 60}) + "\n")
    with open(g / "host_resource_samples.jsonl", "a") as fh:
        for t in range(int(start), int(end), 30):
            fh.write(json.dumps({"at_utc": z(t), "loadavg": [2.0, 1, 1], "host_thermal_c": 55.0}) + "\n")
    kd = h.root / "diag" / keeper_day / "raw"
    for name, rows in (("native_stream_recovery.log",
                        [{"at_utc": z(start + 30), "event": "gave_up_saved", "state_file": "data/games/x/Secret Game (USA).state"},
                         {"at_utc": z(start + 31), "event": "pad_slots", "slots": [{"slot": 0, "pad": "PADID9", "label": "P1"}]}]),
                       ("adaptive_bitrate_shadow.jsonl",
                        [{"at_utc": z(start + 40), "mode": "live", "event": "transition", "from_kbps": 4000, "to_kbps": 5000}])):
        d = kd / ("games__" + name)
        d.mkdir(parents=True, exist_ok=True)
        with open(d / "000000_x.log", "a") as fh:
            for r in rows:
                fh.write(json.dumps(r) + "\n")
    # the same recovery row again in a second keeper chunk: kept once
    with open(kd / "games__native_stream_recovery.log" / "000001_y.log", "a") as fh:
        fh.write(json.dumps({"at_utc": z(start + 30), "event": "gave_up_saved"}) + "\n")


def raw_rows(h, sid):
    p = Path(sr.raw_dir(h.paths)) / (sid + ".jsonl.gz")
    with gzip.open(p, "rt") as fh:
        return [json.loads(l) for l in fh]


class KeepRaw(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.h = Hub(self._td.name)
        self.lines = []

    def tearDown(self):
        self._td.cleanup()

    def out(self, s):
        self.lines.append(s)

    def test_kept_scrubbed_once(self):
        h = self.h
        start = DAY - 20000
        h.stream(start, 600, pads=1, presses=50)
        extras(h, start, start + 600)
        h.stream(DAY - 15000, 600, pads=0, presses=0)          # not play: nothing kept
        self.assertEqual(sr.catchup(h.paths, now=DAY, out=self.out), (1, 1))
        self.assertIn("raw: 1 play sessions with raw rows (1 new), 0 summary only", self.lines[-1])
        sid = next(r["id"] for r in h.table() if r["played"] == "yes")
        rows = raw_rows(h, sid)
        by = {}
        for r in rows:
            by[r["src"]] = by.get(r["src"], 0) + 1
        self.assertEqual(by["frames"], 600)
        self.assertEqual(by["host"], 20)
        self.assertEqual(by["recovery"], 2)                    # the duplicate chunk row kept once
        self.assertEqual(by["ladder"], 1)
        self.assertGreater(by["heartbeat"], 250)
        text = json.dumps(rows)
        for bad in ("PADID9", "Secret", "state_file", '"pad"'):
            self.assertNotIn(bad, text)
        self.assertIn('"label": "P1"', text)                   # the slot's label stays; only the id goes
        files = sorted(os.listdir(sr.raw_dir(h.paths)))
        self.assertEqual(files, sorted(["index.jsonl", sid + ".jsonl.gz"]))

    def test_run_again_copies_nothing_twice_and_removes_nothing(self):
        h = self.h
        h.stream(DAY - 20000, 600, pads=1, presses=50)
        sr.catchup(h.paths, now=DAY, out=self.out)
        d = Path(sr.raw_dir(h.paths))
        before = {p.name: (p.stat().st_mtime_ns, p.read_bytes()) for p in d.iterdir()}
        sr.catchup(h.paths, now=DAY, out=self.out)
        sr.keep_raw(h.paths, now=DAY, out=self.out)
        after = {p.name: (p.stat().st_mtime_ns, p.read_bytes()) for p in d.iterdir()}
        self.assertEqual(before, after)
        self.assertIn("(0 new)", self.lines[-1])

    def test_rows_gone_is_summary_only(self):
        h = self.h
        h.stream(DAY - 20000, 600, pads=1, presses=50)
        sr.ingest(h.paths, now=DAY, out=self.out)
        os.rename(h.games / "native_stream_heartbeat.log", h.root / "elsewhere.log")   # its rows "rolled off"
        r = sr.keep_raw(h.paths, now=DAY, out=self.out)
        self.assertEqual(r[:3], (0, 0, 1))
        self.assertIn("0 play sessions with raw rows (0 new), 1 summary only", self.lines[-1])
        idx = sr.raw_index(h.paths)
        self.assertEqual(list(idx.values())[0]["status"], "summary only")
        sr.keep_raw(h.paths, now=DAY, out=self.out)         # not retried, not an error
        self.assertEqual(len((Path(sr.raw_dir(h.paths)) / "index.jsonl").read_text().splitlines()), 1)

    def test_quiet_window_and_live_write_nothing(self):
        h = self.h
        h.stream(DAY - 20000, 600, pads=1, presses=50)
        import datetime as dt
        night = dt.datetime(2026, 11, 21, 4, 40, tzinfo=dt.timezone.utc).timestamp()
        sr.catchup(h.paths, now=night, out=self.out)
        os.utime(h.games / "native_stream_heartbeat.log", (DAY - 5, DAY - 5))
        sr.catchup(h.paths, now=DAY, out=self.out)
        self.assertFalse(Path(sr.raw_dir(h.paths)).exists())
        self.assertFalse(Path(h.paths.table).exists())

    def test_scrub(self):
        o = {"pad": "x", "path_class": "remote", "state_file": "a/b", "note": "c:/d", "keep": 1,
             "slots": [{"pad": "y", "label": "P2"}], "list": ["ok", "a/b"]}
        self.assertEqual(sr.scrub(o), {"path_class": "remote", "keep": 1, "slots": [{"label": "P2"}], "list": ["ok"]})


if __name__ == "__main__":
    unittest.main()
