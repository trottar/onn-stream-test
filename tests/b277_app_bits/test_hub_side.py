#!/usr/bin/env python3
"""B277 (the hub's side of the next app build): the heartbeat's `rx_sock_drops` (the app's video socket's drops in
the window, or `unreadable`) is kept by the hub only inside PRIVYHUB_SHOWN_PACE=1; an older hub (HEAD, from git
archive) answers the same heartbeat as before and writes the same row as without the field; junk is dropped.

    python3 -m unittest discover -s tests/b277_app_bits -v
"""
from __future__ import annotations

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
HEAD = "0a90f614"
HB = "sequence={}&interval_ms=2000&last_output_age_ms=16&rendered_frames=600&queued_frames=0&rx_packets=900&elapsed_ms=10000"


def head_companion(dest):
    tar = Path(dest) / "head.tar"
    with open(tar, "wb") as fh:
        subprocess.run(["git", "-C", str(ROOT), "archive", HEAD, "companion"], stdout=fh, check=True)
    with tarfile.open(tar) as t:
        t.extractall(dest, filter="data")
    return Path(dest) / "companion"


def rows(comp, queries, shown_pace):
    with tempfile.TemporaryDirectory() as root:
        env = {k: v for k, v in os.environ.items() if not k.startswith("PRIVYHUB_")}
        if shown_pace:
            env["PRIVYHUB_SHOWN_PACE"] = "1"
        out = subprocess.run([sys.executable, "-B", str(PROBE), str(comp), root] + queries, capture_output=True,
                             text=True, env=env, timeout=60)
        if out.returncode != 0:
            raise AssertionError(out.stderr[-2000:])
        lines = [json.loads(l) for l in out.stdout.splitlines() if l.strip()]
        return lines[:len(queries)], [{k: v for k, v in r.items() if k != "received_at_utc"}
                                      for r in lines[len(queries):]]


class HubSide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.old = head_companion(cls.tmp.name)
        cls.new = ROOT / "companion"

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_older_hub_ignores_it(self):
        plain = [HB.format(1)]
        withf = [HB.format(1) + "&rx_sock_drops=12"]
        for sp in (False, True):
            r0, rows0 = rows(self.old, plain, sp)
            r1, rows1 = rows(self.old, withf, sp)
            self.assertEqual(r1, r0)                                    # the same answer
            self.assertEqual(rows1, rows0)                              # the same row

    def test_new_hub_keeps_it_inside_shown_pace_only(self):
        q = [HB.format(1) + "&rx_sock_drops=12", HB.format(2) + "&rx_sock_drops=unreadable",
             HB.format(3) + "&rx_sock_drops=-4", HB.format(4) + "&rx_sock_drops=9999999999", HB.format(5)]
        _r, off = rows(self.new, q, False)
        self.assertFalse(any("rx_sock_drops" in r for r in off))
        _r, off_old = rows(self.old, q, False)
        self.assertEqual(off, off_old)                                  # shown pace off: HEAD's rows
        _r, on = rows(self.new, q, True)
        self.assertEqual([r.get("rx_sock_drops") for r in on], [12, "unreadable", None, None, None])


if __name__ == "__main__":
    unittest.main()
