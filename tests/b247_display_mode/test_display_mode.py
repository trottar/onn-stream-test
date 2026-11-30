#!/usr/bin/env python3
"""B247 (hub and table): the heartbeat keeps the app's `display_mode` ("<w>x<h>@<hz>", checked; an older app sends
none: the row as before); the session table reads the report's `display_mode` (else the heartbeat rows'), empty when
neither. The route is compared with the hub before B247 (eee3064a, from git archive). Temp folders removed.

    python3 -m unittest discover -s tests/b247_display_mode -v
"""
from __future__ import annotations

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
PRE_B247 = "eee3064a"
HB = "sequence={}&interval_ms=2000&last_output_age_ms=16&rendered_frames=600&queued_frames=0&rx_packets=900&elapsed_ms=10000"
sys.path.insert(0, str(ROOT / "companion"))
from games import native_stream_heartbeat as nsh  # noqa: E402


def old_companion(dest):
    tar = Path(dest) / "old.tar"
    with open(tar, "wb") as fh:
        subprocess.run(["git", "-C", str(ROOT), "archive", PRE_B247, "companion"], stdout=fh, check=True)
    with tarfile.open(tar) as t:
        t.extractall(dest, filter="data")
    return Path(dest) / "companion"


def hb_rows(comp, queries):
    with tempfile.TemporaryDirectory() as root:
        env = {k: v for k, v in os.environ.items() if not k.startswith("PRIVYHUB_")}
        p = subprocess.run([sys.executable, "-B", str(PROBE), str(comp), root] + queries, capture_output=True, text=True,
                           env=env, timeout=60)
        if p.returncode != 0:
            raise AssertionError(p.stderr[-2000:])
        lines = [json.loads(l) for l in p.stdout.splitlines() if l.strip()]
        return lines[:len(queries)], lines[len(queries):]


def strip(r):
    return {k: v for k, v in r.items() if k != "received_at_utc"}


class Hub(unittest.TestCase):
    def test_checked(self):
        self.assertEqual(nsh.display_values({"display_mode": "1920x1080@59.940"}.get), {"display_mode": "1920x1080@59.940"})
        for bad in ("", "1920x1080", "1920x1080@", "big@60", "1920x1080@59.94 ; x", "19200000x1@60"):
            self.assertEqual(nsh.display_values({"display_mode": bad}.get), {}, bad)

    def test_route_new_and_old(self):
        with tempfile.TemporaryDirectory() as td:
            old = old_companion(td)
            q = [HB.format(1), HB.format(2) + "&display_mode=1920x1080%4059.940", HB.format(3) + "&display_mode=junk"]
            r_old, rows_old = hb_rows(old, q)
            r_new, rows_new = hb_rows(ROOT / "companion", q)
        self.assertEqual([r["ok"] for r in r_old + r_new], [True] * 6)
        self.assertEqual([strip(r) for r in rows_new[:1]], [strip(r) for r in rows_old[:1]])     # an old app: as before
        self.assertEqual(rows_new[1]["display_mode"], "1920x1080@59.940")
        self.assertNotIn("display_mode", rows_new[2])
        self.assertEqual({k: v for k, v in strip(rows_new[1]).items() if k != "display_mode"}, strip(rows_old[1]))
        self.assertNotIn("display_mode", rows_old[1])                                           # an old hub drops it


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


sr = load("session_review_b247", ROOT / "tools" / "session_review.py")
base = load("b226_for_b247", ROOT / "tests" / "b226_session_review" / "test_session_review.py")
base.sr = sr


class Table(base.Base):
    def test_report_then_heartbeat_then_empty(self):
        f = sr.display_fields
        self.assertEqual(f({}, [])["display_from"], None)
        rep = {"display_mode": {"width": 1920, "height": 1080, "refresh_hz": 59.94, "changed": True,
                                "modes_seen": ["1920x1080@60.000", "1920x1080@59.940"]}}
        r = f(rep, [])
        self.assertEqual((r["display_width"], r["display_refresh_hz"], r["display_changed"], r["display_from"]),
                         (1920, 59.94, True, "report"))
        hb = [(0, {"display_mode": "1280x720@60.000"}), (2, {"display_mode": "1280x720@60.000"}), (4, {})]
        r = f({}, hb)
        self.assertEqual((r["display_width"], r["display_height"], r["display_refresh_hz"], r["display_changed"], r["display_from"]),
                         (1280, 720, 60.0, False, "heartbeat"))
        r = f({}, hb + [(6, {"display_mode": "1920x1080@60.000"})])
        self.assertEqual((r["display_changed"], r["display_modes_seen"]), (True, ["1280x720@60.000", "1920x1080@60.000"]))

    def test_ingest_reads_it(self):
        h = self.hub
        h.stream(base.DAY - 30000, 600, pads=1, presses=50)
        h.stream(base.DAY - 20000, 600, pads=1, presses=50)
        p = sorted((h.games / "decoder_sessions").glob("*.json"))[-1]
        j = json.loads(p.read_text())
        j["report"]["display_mode"] = {"width": 1920, "height": 1080, "refresh_hz": 59.94, "changed": False,
                                       "modes_seen": ["1920x1080@59.940"]}
        p.write_text(json.dumps(j))
        rows = sorted(sr.ingest(h.paths, now=base.DAY, out=self.out), key=lambda r: r["start_utc"])
        self.assertIsNone(rows[0]["display_refresh_hz"])
        self.assertEqual((rows[1]["display_refresh_hz"], rows[1]["display_from"]), (59.94, "report"))


if __name__ == "__main__":
    unittest.main()
