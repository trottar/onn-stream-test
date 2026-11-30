#!/usr/bin/env python3
"""B237: the device in the session table (tools/session_review.py), on made-up hubs only (temp folders removed by
the harness).

- THE DEVICE RULE: the report's own device_class / screen win; then the heartbeat's; then the `handheld` block; then
  the decoder's name; else empty -- each row says which line gave it (device_from);
- an old app (no field) and an old hub (heartbeat rows without the field): the row as today plus the rule's columns;
- the review scores a session against play sessions of the same device only (then system and pads when enough);
- proposals are made per device: a tablet session never dilutes the onn's contrast;
- add-device: once, the old file copied aside byte for byte, the new table in one rename; a second run does nothing;
  nothing while live or in the nightly window; a table that changes while it runs is not replaced;
- report --device: only that device's rows.

    python3 -m unittest discover -s tests/b237_device -v
"""
from __future__ import annotations

import datetime as dt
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
base = load("b226_tests_for_b237", ROOT / "tests" / "b226_session_review" / "test_session_review.py")
DAY = base.DAY


def report_file(hub, start, length):
    end = start + length
    return hub.games / "decoder_sessions" / dt.datetime.fromtimestamp(end, dt.timezone.utc).strftime(
        "native_decoder_%Y%m%d_%H%M%S_000.json")


def edit_report(hub, start, length, **fields):
    p = report_file(hub, start, length)
    j = json.loads(p.read_text())
    j["report"].update(fields)
    p.write_text(json.dumps(j))


ONN = {"decoder": {"stale_output_drops": 0, "max_queue_depth": 4, "codec_name": "c2.realtek.video.avc.decoder"}}
TABLET_TV_SCREEN = {"decoder": {"stale_output_drops": 0, "max_queue_depth": 4, "codec_name": "OMX.Exynos.avc.dec"}}
TABLET = dict(TABLET_TV_SCREEN, handheld={"layout_version": "ps2-swap1"})


class Rule(unittest.TestCase):
    def test_each_line_of_the_rule(self):
        f = sr.device_fields
        self.assertEqual(f({"device_class": "handheld", "screen": "tv", "app_version": "abc1234", **ONN}),
                         {"device_class": "handheld", "screen": "tv", "device_from": "report", "app_version": "abc1234"})
        self.assertEqual(f({}, [(0, {"device_class": "tv", "screen": "tv", "app_version": "abc1234+dirty"})]),
                         {"device_class": "tv", "screen": "tv", "device_from": "heartbeat", "app_version": "abc1234+dirty"})
        self.assertEqual(f(TABLET)["device_class"], "handheld")
        self.assertEqual(f(TABLET)["screen"], "handheld")
        self.assertEqual(f(TABLET)["device_from"], "rule: handheld block")
        self.assertEqual((f(TABLET_TV_SCREEN)["device_class"], f(TABLET_TV_SCREEN)["screen"]), ("handheld", "tv"))
        self.assertEqual((f(ONN)["device_class"], f(ONN)["screen"], f(ONN)["device_from"]), ("tv", "tv", "rule: decoder name"))
        self.assertEqual(f({"decoder": {"codec_name": "some.other.decoder"}}),
                         {"device_class": None, "screen": None, "device_from": "not known", "app_version": None})
        self.assertEqual(f({})["device_class"], None)

    def test_a_bad_value_is_not_taken(self):
        # a class outside tv / handheld is not taken from the report; the rule goes on
        r = sr.device_fields(dict(ONN, device_class="phone", screen="x"))
        self.assertEqual((r["device_class"], r["screen"], r["device_from"]), ("tv", "tv", "rule: decoder name"))
        r = sr.device_fields(dict(ONN, device_class="handheld", screen="sideways"))
        self.assertEqual((r["device_class"], r["screen"]), ("handheld", None))


class Ingest(base.Base):
    def test_rows_carry_the_device(self):
        h = self.hub
        h.stream(DAY - 30000, 600, pads=2, presses=50)                         # an old onn report
        edit_report(h, DAY - 30000, 600, **ONN)
        h.stream(DAY - 26000, 600, pads=1, presses=50)                         # an old tablet report
        edit_report(h, DAY - 26000, 600, **TABLET)
        h.stream(DAY - 22000, 600, pads=1, presses=50)                         # a new app's report (B238)
        edit_report(h, DAY - 22000, 600, device_class="handheld", screen="handheld", app_version="0123abc", **ONN)
        h.stream(DAY - 18000, 600, pads=1, presses=50)                         # an old report, no decoder name
        h.stream(DAY - 14000, 300, pads=1, presses=0, report=False, heartbeat=False)   # launch only
        rows = sr.ingest(h.paths, now=DAY, out=self.out)
        got = [(r["device_class"], r["screen"], r["device_from"], r["app_version"]) for r in sorted(rows, key=lambda r: r["start_utc"])]
        self.assertEqual(got, [("tv", "tv", "rule: decoder name", None),
                               ("handheld", "handheld", "rule: handheld block", None),
                               ("handheld", "handheld", "report", "0123abc"),
                               (None, None, "not known", None),
                               (None, None, "not known (launch only)", None)])
        # the rest of the row is as before (the play rule, the measures)
        self.assertTrue(all(r["played"] == "yes" for r in rows[:4]))

    def test_heartbeat_only_new_app(self):
        h = self.hub
        h.stream(DAY - 10000, 300, pads=1, presses=30, report=False)
        p = h.games / "native_stream_heartbeat.log"
        lines = [json.loads(l) for l in p.read_text().splitlines()]
        p.write_text("".join(json.dumps(dict(r, device_class="tv", screen="tv", app_version="0123abc")) + "\n" for r in lines))
        os.utime(p, (DAY - 3600, DAY - 3600))
        rows = sr.ingest(h.paths, now=DAY, out=self.out)
        self.assertEqual([(r["device_class"], r["device_from"], r["app_version"]) for r in rows],
                         [("tv", "heartbeat", "0123abc")])


def play_row(i, dev, stale, system="ps2", pads=1, up=0):
    return {"id": "r%03d" % i, "start_utc": "2026-11-%02dT10:%02d:00Z" % (10 + i // 60, i % 60), "played": "yes",
            "device_class": dev, "system": system, "pads_joined": pads, "stale_per_min": stale, "length_s": 600,
            "rung_steps_up": up, "start_rung": 4000}


class Review(base.Base):
    def write(self, rows):
        Path(self.hub.paths.table).parent.mkdir(parents=True, exist_ok=True)
        Path(self.hub.paths.table).write_text("".join(json.dumps(r) + "\n" for r in rows))

    def test_scored_against_the_same_device(self):
        rows = [play_row(i, "handheld", 0.0) for i in range(20)] + [play_row(20 + i, "tv", 10.0 + i) for i in range(10)]
        rows.append(play_row(40, "tv", 9.0))
        self.write(rows)
        rec = sr.review(self.hub.paths, out=self.out)
        self.assertEqual(rec["comparable_n"], 10)                     # the onn's ten, none of the tablet's twenty
        self.assertIn("the onn", rec["basis"])
        late = next(s for s in rec["scores"] if s["measure"] == "stale_per_min")
        self.assertEqual(late["rank"], 11)                            # the best of the onn's, not the worst of all
        self.assertTrue(self.lines[-1].startswith("the onn, PS2, one pad"))

    def test_then_system_and_pads_when_enough(self):
        rows = [play_row(i, "tv", 1.0, system="ps1", pads=2) for i in range(8)] + \
               [play_row(10 + i, "tv", 1.0) for i in range(4)] + [play_row(20 + i, "handheld", 1.0, system="ps1", pads=2) for i in range(8)]
        rows.append(play_row(40, "tv", 1.0, system="ps1", pads=2))
        self.write(rows)
        rec = sr.review(self.hub.paths, out=self.out)
        self.assertEqual(rec["comparable_n"], 8)
        self.assertEqual(rec["basis"], "the onn, same system and pad count")

    def test_proposals_per_device(self):
        # the onn: 3-4 pads late (12) against 1-2 pads (8); the tablet: many 1-pad sessions at 0
        onn = [play_row(i, "tv", 12.0, pads=4) for i in range(6)] + [play_row(10 + i, "tv", 8.0, pads=1) for i in range(6)]
        tab = [play_row(30 + i, "handheld", 0.0, pads=1) for i in range(40)]
        mixed = sr.proposals_one(onn + tab)                           # the old way: the tablet's zeros make the contrast
        self.assertTrue(any("three or four pads" in p["proposal"] for p in mixed))
        per = sr.proposals(onn + tab)
        self.assertEqual(per, [])                                     # per device: 12 against 8 is not twice
        onn2 = [play_row(i, "tv", 12.0, pads=4) for i in range(6)] + [play_row(10 + i, "tv", 2.0, pads=1) for i in range(6)]
        per = sr.proposals(onn2 + tab)
        self.assertEqual([p["device_class"] for p in per], ["tv"])
        self.assertTrue(per[0]["proposal"].startswith("the onn: "))
        self.assertTrue(all(s.startswith("r0") for s in per[0]["sessions"]))


class AddDevice(base.Base):
    def setUp(self):
        super().setUp()
        h = self.hub
        h.stream(DAY - 30000, 600, pads=2, presses=50)
        edit_report(h, DAY - 30000, 600, **ONN)
        h.stream(DAY - 26000, 600, pads=1, presses=50)
        edit_report(h, DAY - 26000, 600, **TABLET)
        h.stream(DAY - 14000, 300, pads=1, presses=0, report=False, heartbeat=False)
        sr.ingest(h.paths, now=DAY, out=self.out)
        # the table as it was before B237: the device columns taken off
        p = Path(h.paths.table)
        old = [json.loads(l) for l in p.read_text().splitlines()]
        for r in old:
            for k in ("device_class", "screen", "device_from", "app_version"):
                r.pop(k)
        p.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in old))
        self.before = p.read_bytes()

    def test_once_and_set_aside(self):
        h = self.hub
        counts = sr.add_device(h.paths, now=DAY, out=self.out)
        self.assertEqual(counts, {"rule: decoder name tv": 1, "rule: handheld block handheld": 1, "not known (launch only) None": 1})
        self.assertEqual(Path(h.paths.table + sr.SET_ASIDE).read_bytes(), self.before)
        rows = h.table()
        self.assertEqual(sorted(str(r["device_class"]) for r in rows), ["None", "handheld", "tv"])
        # every other field unchanged
        old = {json.loads(l)["id"]: json.loads(l) for l in self.before.decode().splitlines()}
        for r in rows:
            self.assertEqual({k: v for k, v in r.items() if k not in ("device_class", "screen", "device_from", "app_version")}, old[r["id"]])
        self.assertIsNone(sr.add_device(h.paths, now=DAY, out=self.out))
        self.assertIn("already exists", self.lines[-1])
        self.assertFalse(any(n.endswith(".b237_new") for n in os.listdir(os.path.dirname(h.paths.table))))

    def test_nothing_while_live_or_in_the_nightly_window(self):
        h = self.hub
        night = dt.datetime(2026, 11, 20, 4, 40, tzinfo=dt.timezone.utc).timestamp()
        self.assertIsNone(sr.add_device(h.paths, now=night, out=self.out))
        os.utime(h.games / "native_stream_heartbeat.log", (DAY - 10, DAY - 10))
        self.assertIsNone(sr.add_device(h.paths, now=DAY, out=self.out))
        self.assertEqual(Path(h.paths.table).read_bytes(), self.before)
        self.assertFalse(os.path.exists(h.paths.table + sr.SET_ASIDE))

    def test_a_table_that_changes_is_not_replaced(self):
        h = self.hub
        real = sr.decoder_reports

        def append_then_read(paths):
            with open(paths.table, "a") as fh:
                fh.write(json.dumps({"id": "added-meanwhile", "played": "no"}) + "\n")
            return real(paths)
        sr.decoder_reports = append_then_read
        try:
            self.assertIsNone(sr.add_device(h.paths, now=DAY, out=self.out))
        finally:
            sr.decoder_reports = real
        self.assertIn("changed while this ran", self.lines[-1])
        self.assertIn("added-meanwhile", Path(h.paths.table).read_text())
        self.assertNotIn("device_class", Path(h.paths.table).read_text())

    def test_report_by_device(self):
        h = self.hub
        sr.add_device(h.paths, now=DAY, out=self.out)
        self.lines.clear()
        sr.report(h.paths, out=self.out, device="handheld")
        text = "\n".join(self.lines)
        self.assertIn("rows 1; play 1", text)
        self.assertIn("the tablet / handheld screen", text)
        self.assertNotIn("the onn / tv screen", text)


if __name__ == "__main__":
    unittest.main()
