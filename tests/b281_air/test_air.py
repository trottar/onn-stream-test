#!/usr/bin/env python3
"""B281: tools/session_review.py air -- the onn's direct-path play sessions of 5 minutes or more with the arrivals
(build F), per day and per evening (20-04Z), the channel from the heartbeat's frequency and the width seen from the
rates; `air --since` splits by AIR_RULE and writes a proposal row (once a verdict, never on NOT YET); the catch-up's
one line, absent while no session qualifies. Made-up folders only; the table is never rewritten.

    python3 -m unittest discover -s tests/b281_air -v
"""
from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import session_review as sr  # noqa: E402

DAY = 86400


def utc(t):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def T(s):
    return sr.ts(s)


def row(start, arr_hist, rx_rows, slow_rows, length=600, rssi=-66.0, loss=3.0, unrec=0.5, stale=3.0, **kw):
    r = {"id": "%s-ps1" % start, "start_utc": start, "end_utc": utc(T(start) + length), "length_s": length,
         "device_class": "tv", "path": "lan", "played": "yes", "arr_last_hist": arr_hist,
         "link_rx_rows": rx_rows, "link_slow_rows": slow_rows, "link_rssi_p50": rssi,
         "loss_post_fec_per_min": loss, "unrec_per_min": unrec, "stale_per_min": stale}
    r.update(kw)
    return r


class Lookups(unittest.TestCase):
    def test_width_from_rates(self):
        # the onn's own rates on channel 36 (80 MHz, one stream): every one fits 80; the low ones fit 20 too
        self.assertEqual(sr.widths_seen([29, 58, 87, 117, 175, 195, 234, 390]), [80])
        self.assertEqual(sr.widths_seen([58, 65, 117]), [])               # rates 20 and 80 both hold: nothing seen
        self.assertEqual(sr.widths_seen([6, 24, 54, None, 0]), [])        # the basic rates say nothing
        self.assertEqual(sr.widths_seen([200, 180]), [40])
        self.assertEqual(sr.widths_seen([86, 72]), [20])
        self.assertEqual(sr.widths_seen([200, 195]), [40, 80])            # a narrower PPDU on a wider channel: both

    def test_channel(self):
        self.assertEqual([sr.channel_of(f) for f in (5180, 5240, 5500, 5745, 5765, 5825, 2412, 2484, None)],
                         [36, 48, 100, 149, 153, 165, 1, 14, None])

    def test_evening(self):
        self.assertEqual(sr.evening_of(T("2026-12-01T20:00:00Z")), "2026-12-01")
        self.assertEqual(sr.evening_of(T("2026-12-02T03:59:00Z")), "2026-12-01")
        self.assertIsNone(sr.evening_of(T("2026-12-02T04:00:00Z")))
        self.assertIsNone(sr.evening_of(T("2026-12-02T19:59:00Z")))


class Rule(unittest.TestCase):
    def sel(self, n_before, n_after, after_hist, after_slow):
        out = [row(utc(T("2026-12-01T21:00:00Z") + i * 900), [900, 60, 10, 20, 10], 300, 30) for i in range(n_before)]
        out += [row(utc(T("2026-12-10T21:00:00Z") + i * 900), after_hist, 300, after_slow) for i in range(n_after)]
        return out

    def test_verdicts(self):
        base = [900, 60, 10, 20, 10]                                     # 3.0 % over 50 ms; slow 10 %
        self.assertEqual(sr.air_split(self.sel(5, 5, [970, 15, 5, 5, 5], 10), "2026-12-10")["verdict"], "better")
        self.assertEqual(sr.air_split(self.sel(5, 5, [970, 15, 5, 5, 5], 25), "2026-12-10")["verdict"], "not shown")
        self.assertEqual(sr.air_split(self.sel(5, 5, base, 46), "2026-12-10")["verdict"], "worse")   # slow 15.3 %
        self.assertEqual(sr.air_split(self.sel(5, 5, [850, 60, 10, 40, 40], 30), "2026-12-10")["verdict"], "worse")
        self.assertEqual(sr.air_split(self.sel(5, 5, base, 30), "2026-12-10")["verdict"], "not shown")
        ny = sr.air_split(self.sel(4, 9, [970, 15, 5, 5, 5], 10), "2026-12-10")
        self.assertEqual((ny["verdict"], ny["why"]), ("not yet", "before 4, after 9 play sessions (5 a side)"))
        self.assertIn("before any change on the Opal", sr.AIR_RULE)

    def test_pooled(self):
        st = sr.air_stats([row("2026-12-01T21:00:00Z", [90, 0, 0, 10, 0], 100, 10, length=600, loss=10.0),
                           row("2026-12-01T22:00:00Z", [900, 0, 0, 0, 0], 300, 0, length=1800, loss=2.0)])
        self.assertEqual(st["arr_over_50_share"], 0.01)                  # 10 of 1000
        self.assertEqual(st["slow_row_share"], 0.025)                    # 10 of 400
        self.assertEqual(st["loss_post_fec_per_min"], 4.0)               # (100 + 60) / 40 minutes
        self.assertEqual((st["sessions"], st["minutes"]), (2, 40.0))


class Command(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = self.tmp.name
        self.paths = sr.Paths(repo=d, diag=os.path.join(d, "diag"), extras=[], table=os.path.join(d, "t", "sessions.jsonl"))
        os.makedirs(os.path.dirname(self.paths.table))
        os.makedirs(self.paths.games)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rows, hb):
        with open(self.paths.table, "w") as fh:
            for r in rows:
                fh.write(json.dumps(r) + "\n")
        with open(os.path.join(self.paths.games, "native_stream_heartbeat.log"), "w") as fh:
            for i, (t, f, tx, rx) in enumerate(hb):
                fh.write(json.dumps({"received_at_utc": utc(t), "sequence": i, "link_frequency_mhz": f,
                                     "link_tx_mbps": tx, "link_rx_mbps": rx}) + "\n")

    def history(self, change_on_day=None, n=6, good_after=True):
        rows, hb = [], []
        for k in range(2 * n):
            t0 = T("2026-12-02T21:00:00Z") + k * DAY
            after = change_on_day is not None and k >= n
            rows.append(row(utc(t0), [970, 15, 5, 5, 5] if (after and good_after) else [900, 60, 10, 20, 10], 300,
                            10 if (after and good_after) else 30))
            for s in range(0, 600, 30):
                hb.append((t0 + s, 5745 if after else 5180, 200 if after else 195, 180 if after else 117))
        rows.append(row("2026-12-03T23:00:00Z", [900, 0, 0, 0, 0], 1, 0, device_class="handheld"))   # not the onn
        rows.append(row("2026-12-03T23:30:00Z", [900, 0, 0, 0, 0], 1, 0, length=200))               # under 5 min
        rows.append(row("2026-12-03T23:45:00Z", None, 1, 0))                                         # before build F
        return rows, hb

    def test_days_evenings_channel_width(self):
        rows, hb = self.history(change_on_day=6)
        self.write(rows, hb)
        before = Path(self.paths.table).read_text()
        lines = []
        res = sr.air(self.paths, out=lines.append)
        self.assertIsNone(res)
        self.assertEqual(lines[0], "air: by day (UTC)")
        days = [l for l in lines if l.startswith("  2026-12-0") or l.startswith("  2026-12-1")]
        self.assertEqual(len(days), 24)                                  # 12 days and 12 evenings, one session each
        self.assertIn("channel 36 80 MHz", lines[1])
        self.assertIn("channel 149 40 MHz", lines[12])
        self.assertIn("arrivals over 50 ms 3.00 %; signal -66 dBm; slow rows 10.0 %", lines[1])
        self.assertEqual(Path(self.paths.table).read_text(), before)
        self.assertFalse(os.path.exists(self.paths.proposals))

    def test_since_writes_one_proposal(self):
        rows, hb = self.history(change_on_day=6)
        self.write(rows, hb)
        before = Path(self.paths.table).read_text()
        lines = []
        res = sr.air(self.paths, since="2026-12-08", out=lines.append)
        sr.air(self.paths, since="2026-12-08", out=lines.append)
        self.assertEqual(res["verdict"], "better")
        self.assertIn("air: since 2026-12-08: BETTER (arr_over_50_share 0.01 against 0.03; slow_row_share 0.0333 "
                      "against 0.1)", lines)
        props = [json.loads(l) for l in Path(self.paths.proposals).read_text().splitlines()]
        self.assertEqual(len(props), 1)                                  # once a verdict
        self.assertEqual((props[0]["kind"], props[0]["since"], props[0]["changed"]),
                         ("air", "2026-12-08", "nothing; the Opal is the user's"))
        self.assertEqual(Path(self.paths.table).read_text(), before)

    def test_not_yet_writes_nothing(self):
        rows, hb = self.history(change_on_day=6, n=3)
        self.write(rows, hb)
        res = sr.air(self.paths, since="2026-12-05", out=lambda s: None)
        self.assertEqual(res["verdict"], "not yet")
        self.assertFalse(os.path.exists(self.paths.proposals))

    def test_the_cli(self):
        rows, hb = self.history(change_on_day=6)
        self.write(rows, hb)
        buf = io.StringIO()
        with redirect_stdout(buf):
            sr.main(["air", "--repo", self.paths.repo, "--diag", self.paths.diag, "--table", self.paths.table,
                     "--since", "2026-12-08"])
        self.assertIn("air: since 2026-12-08: BETTER", buf.getvalue())

    def test_catchup_line(self):
        # none qualifying: no line (the catch-up's output as before)
        self.write([row("2026-12-03T23:00:00Z", None, 1, 0)], [])
        self.assertIsNone(sr.air_catchup_line(self.paths))
        # no change seen: the last day only
        rows, hb = self.history(change_on_day=None)
        self.write(rows, hb)
        line = sr.air_catchup_line(self.paths)
        self.assertTrue(line.startswith("air 2026-12-13: 1 sessions 10.0 min; arrivals over 50 ms 3.00 %"), line)
        self.assertNotIn("changed", line)
        self.assertFalse(os.path.exists(self.paths.proposals))
        # the channel and width change on the seventh day: the split from that day, and its proposal row
        rows, hb = self.history(change_on_day=6, good_after=False)
        self.write(rows, hb)
        line = sr.air_catchup_line(self.paths)
        self.assertIn("channel 149 40 MHz; the channel or width changed on 2026-12-08: NOT SHOWN", line)
        props = [json.loads(l) for l in Path(self.paths.proposals).read_text().splitlines()]
        self.assertEqual([(p["since"], p["verdict"]) for p in props], [("2026-12-08", "not shown")])

    def test_catchup_prints_the_line(self):
        rows, hb = self.history(change_on_day=None)
        self.write(rows, hb)
        out = []
        sr.catchup(self.paths, now=T("2026-12-20T16:37:00Z"), out=out.append)
        self.assertTrue(out[-1].startswith("catchup: air 2026-12-13: "), out)


if __name__ == "__main__":
    unittest.main()
