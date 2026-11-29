#!/usr/bin/env python3
"""B226 / B228: tools/session_review.py on made-up hubs only (a temp folder per test, removed by the harness).

- ingest: one row per stream; the play rule's five outcomes; a launch with no stream; a stream the client never
  closed (heartbeat rows only); an absent field is empty; no pad id or title reaches the table; run again adds nothing.
- review: scores against the history so far, one plain line, the baselines move with each session.
- catchup: twice adds nothing the second time; a missed day is caught by the next run; nothing in the nightly window
  or the 45 minutes before; nothing while a session is live; its last line.
- the hook: PRIVYHUB_SESSION_REVIEW absent -> nothing runs, nothing printed, nothing written; the companion never
  imports the tool.

    python3 -m unittest discover -s tests/b226_session_review -v
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("session_review", ROOT / "tools" / "session_review.py")
sr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sr)

DAY = dt.datetime(2026, 11, 20, 18, 0, tzinfo=dt.timezone.utc).timestamp()   # 18:00Z: outside the quiet window


def z(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


class Hub:
    """A made-up hub: client reports, heartbeat rows, game logs, a keeper folder."""

    def __init__(self, root):
        self.root = Path(root)
        self.games = self.root / "logs" / "games"
        (self.games / "decoder_sessions").mkdir(parents=True)
        (self.games / "stream_log_archive").mkdir()
        (self.root / "diag").mkdir()
        self.paths = sr.Paths(repo=str(self.root), diag=str(self.root / "diag"), extras=[])

    def stream(self, start, length, pads=1, presses=50, stale=0, motion=None, report=True, heartbeat=True,
               system="ps2", launch=True, audio=True):
        end = start + length
        if launch:
            local = dt.datetime.fromtimestamp(start - 5, ZoneInfo("America/New_York")).strftime("%Y%m%d-%H%M%S")
            (self.games / ("%s-%s.log" % (local, system))).write_text(
                "PrivyHub game session\n%s PS2 launch: pcsx2 players=4\n%s PS2 exit: sigterm 0.5s\n" % (z(start - 5), z(end + 2)))
        if heartbeat:
            with open(self.games / "native_stream_heartbeat.log", "a") as fh:
                n = int(length // 2)
                for i in range(n + 1):
                    t = start + 1 + 2 * i
                    if t > end:
                        break
                    fh.write(json.dumps({"schema": "privyhub_native_stream_heartbeat_v3", "received_at_utc": z(t),
                                         "sequence": i, "elapsed_ms": int((t - start) * 1000), "rendered_frames": int((t - start) * 60),
                                         "thermal_status": 0, "link_rssi_dbm": -60, "link_tx_mbps": 200,
                                         "updates_by_player": [int(presses * i / max(1, n)), 0, 0, 0],
                                         "players_joined": pads, "pad_slots": [{"slot": 0, "pad": "PADID9", "label": "P1"}] if pads else []}) + "\n")
            os.utime(self.games / "native_stream_heartbeat.log", (DAY - 3600, DAY - 3600))
        if report:
            rep = {"schema": "privyhub_native_decoder_session_v2", "duration_ms": length * 1000,
                   "capture_description": "Capture: RetroArch window\nSECRET TITLE", "encoder_gop_frames": 15,
                   "fec_enabled": True, "fec_group_size": 8, "host_alpha": "0.7", "capture_backend": "x11grab_window",
                   "decoder": {"stale_output_drops": stale, "max_queue_depth": 4},
                   "video": {"frames": length * 60, "lost_packets": 3, "fec_recovered_packets": 10, "dropped_frames": 0},
                   "controller": {"packets_sent": 1000, "motion_events": motion if motion is not None else 0},
                   "thermal": {"status_max": 0}, "players_joined": pads,
                   "pad_slots": [{"pad": "PADID9"}] if pads else []}
            if audio:
                rep["audio"] = {"underruns": 2}
            name = dt.datetime.fromtimestamp(end, dt.timezone.utc).strftime("native_decoder_%Y%m%d_%H%M%S_000.json")
            (self.games / "decoder_sessions" / name).write_text(json.dumps({"received_at_utc": z(end), "report": rep, "host": {}}))

    def table(self):
        p = Path(self.paths.table)
        return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []


class Base(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory()
        self.hub = Hub(self._td.name)
        self.lines = []

    def tearDown(self):
        self._td.cleanup()

    def out(self, s):
        self.lines.append(s)


class Ingest(Base):
    def test_play_rule_and_fields(self):
        h = self.hub
        h.stream(DAY - 20000, 600, pads=4, presses=500, stale=60)            # play
        h.stream(DAY - 18000, 40, pads=1, presses=10)                        # under 60 s
        h.stream(DAY - 16000, 300, pads=0, presses=0)                        # no pad joined
        h.stream(DAY - 14000, 300, pads=1, presses=0)                        # no pad input
        h.stream(DAY - 12000, 300, pads=1, presses=0, report=False, launch=True, heartbeat=False)   # launch only
        h.stream(DAY - 10000, 300, pads=1, presses=30, report=False)          # heartbeat only, play
        h.stream(DAY - 8000, 300, pads=None, presses=0, heartbeat=False, audio=False)   # pads not recorded
        rows = sr.ingest(h.paths, now=DAY, out=self.out)
        why = sorted((r["played"], r["played_why"].split(" (")[0]) for r in rows)
        self.assertEqual(why, sorted([
            ("yes", "pads joined and pad input seen"), ("no", "under 60 s"), ("no", "no pad joined"),
            ("no", "no pad input"), ("no", "launch only"), ("yes", "pads joined and pad input seen"),
            ("not known", "pads and pad input not recorded")]))
        play = next(r for r in rows if r["pads_joined"] == 4)
        self.assertEqual(play["stale_per_min"], 6.0)
        self.assertEqual(play["system"], "ps2")
        self.assertTrue(play["id"].endswith("-ps2"))
        nk = next(r for r in rows if r["played"] == "not known")
        self.assertIsNone(nk["audio_underruns"])           # absent in the report -> empty, never guessed
        self.assertIsNone(nk["starved_share"])             # no wan row
        hbonly = next(r for r in rows if "heartbeat rows only" in r["played_why"])
        self.assertFalse(hbonly["sources"]["client_report"])
        text = Path(h.paths.table).read_text()
        self.assertNotIn("PADID9", text)
        self.assertNotIn("SECRET", text)

    def test_run_again_adds_only_new(self):
        h = self.hub
        h.stream(DAY - 20000, 600, pads=1, presses=50)
        first = sr.ingest(h.paths, now=DAY, out=self.out)
        again = sr.ingest(h.paths, now=DAY, out=self.out)
        self.assertEqual(len(again), 0)
        h.stream(DAY - 5000, 600, pads=2, presses=50)
        third = sr.ingest(h.paths, now=DAY, out=self.out)
        self.assertEqual(len(third), 1)
        self.assertEqual(len(h.table()), len(first) + 1)
        self.assertEqual(len({r["id"] for r in h.table()}), len(h.table()))

    def test_settling_session_waits(self):
        h = self.hub
        h.stream(DAY - 300, 200, pads=1, presses=50)                          # ended 100 s ago
        self.assertEqual(len(sr.ingest(h.paths, now=DAY, settle_min=10, out=self.out)), 0)
        self.assertEqual(len(sr.ingest(h.paths, now=DAY + 900, settle_min=10, out=self.out)), 1)


class Review(Base):
    def test_scores_against_history_and_baselines_move(self):
        h = self.hub
        for i in range(10):
            h.stream(DAY - 40000 + i * 2000, 600, pads=1, presses=50, stale=i * 10)
        sr.ingest(h.paths, now=DAY, out=self.out)
        rows = sorted(h.table(), key=lambda r: r["start_utc"])
        rec = sr.review(h.paths, rows[-1]["id"], out=self.out)
        stale = next(s for s in rec["scores"] if s["measure"] == "stale_per_min")
        self.assertEqual((stale["rank"], stale["of"]), (1, 10))   # the worst of 10 (nine before it + itself)
        self.assertIn("late frames a minute", self.lines[-1])
        self.assertIn("the worst", self.lines[-1])
        self.assertEqual(rec["history_n"], 9)
        earlier = sr.review(h.paths, rows[4]["id"], out=self.out)
        self.assertEqual(earlier["history_n"], 4)                 # only the sessions before it: the baseline moves
        self.assertEqual(len(Path(h.paths.reviews).read_text().splitlines()), 2)

    def test_proposals_never_adopt(self):
        rows = []
        for i in range(6):
            rows.append({"id": "c%d" % i, "rung_steps_up": 2, "stale_per_min": 15.0})
            rows.append({"id": "h%d" % i, "rung_steps_up": 0, "stale_per_min": 1.0})
        props = sr.proposals(rows)
        self.assertTrue(props)
        self.assertTrue(all(p["status"] == "proposed, not adopted" for p in props))
        self.assertTrue(all(p["sessions"] for p in props))


class Catchup(Base):
    def test_twice_adds_nothing_the_second_time(self):
        h = self.hub
        h.stream(DAY - 20000, 600, pads=1, presses=50)
        h.stream(DAY - 15000, 600, pads=0, presses=0)
        self.assertEqual(sr.catchup(h.paths, now=DAY, out=self.out), (1, 1))
        self.assertTrue(self.lines[-1].startswith("catchup: 1 added, 1 skipped as not play; raw: "))   # B232 added the raw tail
        self.assertEqual(sr.catchup(h.paths, now=DAY, out=self.out), (0, 0))
        self.assertTrue(self.lines[-1].startswith("catchup: 0 added, 0 skipped as not play; raw: "))
        self.assertEqual(len(Path(h.paths.reviews).read_text().splitlines()), 1)

    def test_missed_day_caught_by_next_run(self):
        h = self.hub
        h.stream(DAY - 2 * 86400, 600, pads=1, presses=50)     # day 1 (its run was missed)
        h.stream(DAY - 86400, 600, pads=2, presses=50)         # day 2
        self.assertEqual(sr.catchup(h.paths, now=DAY, out=self.out), (2, 0))

    def test_quiet_window_and_45_minutes_before(self):
        h = self.hub
        h.stream(DAY - 20000, 600, pads=1, presses=50)
        base = dt.datetime(2026, 11, 21, tzinfo=dt.timezone.utc).timestamp()
        for hhmm, quiet in (("03:44", False), ("03:45", True), ("04:30", True), ("05:29", True), ("05:30", False)):
            t = base + int(hhmm[:2]) * 3600 + int(hhmm[3:]) * 60
            self.assertEqual(sr.in_quiet_window(t), quiet, hhmm)
        r = sr.catchup(h.paths, now=base + 4 * 3600, out=self.out)
        self.assertEqual(r, (0, 0))
        self.assertFalse(Path(h.paths.table).exists())

    def test_nothing_while_live(self):
        h = self.hub
        h.stream(DAY - 20000, 600, pads=1, presses=50)
        os.utime(h.games / "native_stream_heartbeat.log", (DAY - 10, DAY - 10))
        self.assertEqual(sr.catchup(h.paths, now=DAY, out=self.out), (0, 0))
        self.assertIn("a session is live", self.lines[-1])
        self.assertFalse(Path(h.paths.table).exists())


class Hook(Base):
    def test_flag_absent_nothing_runs(self):
        h = self.hub
        h.stream(DAY - 20000, 600, pads=1, presses=50)
        before = sorted(str(p) for p in h.root.rglob("*"))
        for env in ({}, {"PRIVYHUB_SESSION_REVIEW": "0"}, {"PRIVYHUB_SESSION_REVIEW": ""}):
            self.assertIsNone(sr.after_session(h.paths, environ=env, out=self.out, now=DAY))
        self.assertEqual(self.lines, [])
        self.assertEqual(sorted(str(p) for p in h.root.rglob("*")), before)
        # the CLI with the flag absent: no output at all
        env = {k: v for k, v in os.environ.items() if k != "PRIVYHUB_SESSION_REVIEW"}
        res = subprocess.run(["python3", "-B", str(ROOT / "tools" / "session_review.py"), "after-session",
                              "--repo", str(h.root), "--diag", str(h.root / "diag")], env=env, capture_output=True, text=True)
        self.assertEqual((res.returncode, res.stdout, res.stderr), (0, "", ""))
        self.assertEqual(sorted(str(p) for p in h.root.rglob("*")), before)

    def test_flag_on_runs_catchup(self):
        h = self.hub
        h.stream(DAY - 20000, 600, pads=1, presses=50)
        self.assertEqual(sr.after_session(h.paths, environ={"PRIVYHUB_SESSION_REVIEW": "1"}, out=self.out, now=DAY), (1, 0))

    def test_companion_never_imports_it(self):
        hits = subprocess.run(["grep", "-rl", "session_review", str(ROOT / "companion")], capture_output=True, text=True).stdout
        self.assertEqual(hits, "")


if __name__ == "__main__":
    unittest.main()
