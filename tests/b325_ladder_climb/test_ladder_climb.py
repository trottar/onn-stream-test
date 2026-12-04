#!/usr/bin/env python3
"""B325 (queue CR): PRIVYHUB_LADDER_CLIMB=1 -- start low, climb while clean.

- flag absent: `ladder_climb` is never imported; on B233's three recorded sessions (its `recorded_samples.json.gz`),
  on the remote ladder from their own start and on the LAN ladder from 7000, every event, state, reason, level and
  window count of LivePolicy is HEAD's report for report; the umbrella's lan start is today's;
- flag on: a clean made-up stream climbs 4000 -> 7000 on the remote ladder and 5000 -> 7000 on the LAN ladder at
  the windows' reports; a step followed by trouble goes back at once and that rung waits its retry hold; one lost
  report is not trouble, two are; a step down on loss is today's; the umbrella starts a LAN session at the floor.

    python3 -m unittest discover -s tests/b325_ladder_climb -v
"""
from __future__ import annotations

import gzip
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COMP = ROOT / "companion"
sys.path.insert(0, str(COMP))
REMOTE = (4000, 5000, 5500, 6000, 7000)
LAN = (5000, 5500, 6000, 7000)


def load(path, name, flag):
    keep = dict(os.environ)
    try:
        for k in list(os.environ):
            if k.startswith("PRIVYHUB_"):
                del os.environ[k]
        if flag:
            os.environ["PRIVYHUB_LADDER_CLIMB"] = flag
        spec = importlib.util.spec_from_file_location(name, str(path))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    finally:
        os.environ.clear()
        os.environ.update(keep)


_TD = tempfile.TemporaryDirectory()
HEAD_SRC = Path(_TD.name) / "abl_head_b325.py"
HEAD_SRC.write_text(subprocess.run(["git", "-C", str(ROOT), "show", "HEAD:companion/adaptive_bitrate_live.py"],
                                   capture_output=True, text=True, check=True).stdout)
HEAD = load(HEAD_SRC, "abl_head_b325", None)
NEW = load(COMP / "adaptive_bitrate_live.py", "abl_new_b325", None)
ON = load(COMP / "adaptive_bitrate_live.py", "abl_on_b325", "1")
with gzip.open(ROOT / "tests" / "b233_step_hold" / "recorded_samples.json.gz", "rt") as fh:
    SESSIONS = json.load(fh)


def run(mod, samples, ladder, start):
    p = mod.LivePolicy()
    p.ladder = ladder
    p.level_kbps = start
    trace, rows = [], []
    for s in samples:
        feed = {k: v for k, v in s.items() if k != "_t"}
        ctx = {"stream_kbps": p.level_kbps, "guards": {"all": True}, "clock_ms": int(feed.get("elapsed_ms") or 0)}
        ev = p.feed(feed, ctx)
        for e in ev:
            if e.get("event") == "transition" and e.get("acted"):
                p.actuation_done(True, actual_kbps=e["to_kbps"])
                rows.append(e)
        trace.append(json.dumps({"ev": ev, "state": p.state, "reason": p.reason, "level": p.level_kbps,
                                 "clean": p.clean_count, "disp": p.last_disposition, "win": len(p.inc_window)},
                                sort_keys=True, default=str))
    return p, trace, rows


def clean(t_s, **kw):
    s = {"available": True, "fresh": True, "elapsed_ms": int(t_s * 1000), "fps": 60.0, "queue_depth": 0,
         "output_gap_ms": 20, "waiting_for_idr": False, "lost_packets_delta": 0, "recovered_packets_delta": 0}
    s.update(kw)
    return s


def stream(n, every_s=2.0, at=2.0, bad=None):
    """n reports, 2 s apart; bad = {index: overrides}."""
    return [clean(at + i * every_s, **((bad or {}).get(i, {}))) for i in range(n)]


def steps(rows):
    return [(r["from_kbps"], r["to_kbps"], r.get("trigger"), r["holds_in_force_before"]["reports_since_transition"])
            for r in rows]


class Absent(unittest.TestCase):
    def test_not_imported(self):
        code = ("import sys; sys.path.insert(0, %r); import adaptive_bitrate_live as a; "
                "print(a.LADDER_CLIMB is None, 'ladder_climb' in sys.modules)" % str(COMP))
        env = {k: v for k, v in os.environ.items() if not k.startswith("PRIVYHUB_")}
        out = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, env=env).stdout
        self.assertEqual(out.split(), ["True", "False"])

    def test_recorded_sessions_are_heads_on_both_ladders(self):
        for sess in SESSIONS:
            for ladder, start in ((REMOTE, int(sess["start_kbps"])), (LAN, 7000), (LAN, 5000)):
                if start not in ladder:
                    continue
                _, a, _ = run(HEAD, sess["samples"], ladder, start)
                _, b, _ = run(NEW, sess["samples"], ladder, start)
                self.assertEqual(a, b)

    def test_a_clean_made_up_stream_is_heads(self):
        for ladder, start in ((REMOTE, 4000), (LAN, 5000), (LAN, 7000)):
            _, a, ra = run(HEAD, stream(300), ladder, start)
            _, b, rb = run(NEW, stream(300), ladder, start)
            self.assertEqual(a, b)
            self.assertEqual(steps(ra), steps(rb))

    def test_wrong_value_is_off(self):
        bad = load(COMP / "adaptive_bitrate_live.py", "abl_bad_b325", "yes")
        self.assertIsNone(bad.LADDER_CLIMB)


class Climb(unittest.TestCase):
    def test_remote_from_the_floor(self):
        p, _, rows = run(ON, stream(200), REMOTE, 4000)
        st = steps(rows)
        self.assertEqual([(a, b) for a, b, _, _ in st], [(4000, 5000), (5000, 5500), (5500, 6000), (6000, 7000)])
        self.assertTrue(all(t == "climb" for _, _, t, _ in st))
        # the reports at which each step came: 10 (20 s), then 3 blackout + 15, 3 + 30, 3 + 60
        at = [int(r["measurements"]["climb"]["window_reports"]) for r in rows]
        self.assertEqual(at, [10, 15, 30, 60])
        self.assertEqual([r["climb"]["rung_index"] for r in rows], [0, 1, 2, 3])
        self.assertEqual(p.transition_times_ms, [])           # kept out of the rate limit
        self.assertFalse(p.oscillation_hold)

    def test_step_times(self):
        # the reports' times of the four steps (2 s apart, the first report at 2 s)
        p = ON.LivePolicy(); p.ladder = REMOTE; p.level_kbps = 4000
        when = []
        for s in stream(200):
            ev = p.feed(s, {"stream_kbps": p.level_kbps, "guards": {"all": True}, "clock_ms": s["elapsed_ms"]})
            for e in ev:
                if e.get("event") == "transition":
                    p.actuation_done(True, actual_kbps=e["to_kbps"]); when.append(s["elapsed_ms"] // 1000)
        self.assertEqual(when, [20, 56, 122, 248])            # 7000 at about four minutes; 5500 inside the first

    def test_lan_from_its_floor(self):
        _, _, rows = run(ON, stream(120), LAN, 5000)
        self.assertEqual([(r["from_kbps"], r["to_kbps"]) for r in rows], [(5000, 5500), (5500, 6000), (6000, 7000)])

    def test_the_first_seconds_not_clean_wait(self):
        # 12-01..03: the first 10 s are clean 60-79 % (fps under 57 at the start); the first step waits for 10 clean
        bad = {i: {"fps": 50.0} for i in range(5)}
        p = ON.LivePolicy(); p.ladder = REMOTE; p.level_kbps = 4000
        first = None
        for s in stream(30, bad=bad):
            for e in p.feed(s, {"stream_kbps": p.level_kbps, "guards": {"all": True}, "clock_ms": s["elapsed_ms"]}):
                if e.get("event") == "transition" and first is None:
                    first = s["elapsed_ms"] // 1000
        self.assertEqual(first, 30)

    def test_take_back_at_once_and_the_retry_hold(self):
        # the step to 5000 at report 9 (20 s); blackout 3; an unrecoverable group in the 2nd report after
        bad = {14: {"_climb_unrec_delta": 1}}
        p, _, rows = run(ON, stream(400, bad=bad), REMOTE, 4000)
        st = [(r["from_kbps"], r["to_kbps"], r.get("trigger")) for r in rows]
        self.assertEqual(st[:2], [(4000, 5000, "climb"), (5000, 4000, "climb_take_back")])
        self.assertEqual(rows[1]["climb"]["take_back"]["why"], "unrecoverable_group")
        back_at = 2 + 14 * 2                                   # the report that took it back (s)
        # the next step to 5000 only after the 5-minute hold
        p2 = ON.LivePolicy(); p2.ladder = REMOTE; p2.level_kbps = 4000
        t_up = []
        refused = 0
        for s in stream(400, bad=bad):
            for e in p2.feed(s, {"stream_kbps": p2.level_kbps, "guards": {"all": True}, "clock_ms": s["elapsed_ms"]}):
                if e.get("event") == "transition":
                    p2.actuation_done(True, actual_kbps=e["to_kbps"]); t_up.append((s["elapsed_ms"], e["to_kbps"]))
                if e.get("event") == "refused" and e.get("reason") == "climb_retry_hold":
                    refused += 1
        self.assertEqual(t_up[1], (back_at * 1000, 4000))
        self.assertGreaterEqual(t_up[2][0] - back_at * 1000, 5 * 60_000)
        self.assertEqual(t_up[2][1], 5000)
        self.assertGreaterEqual(refused, 1)

    def test_one_lost_report_is_not_trouble_two_are(self):
        _, _, rows = run(ON, stream(40, bad={14: {"lost_packets_delta": 3}}), REMOTE, 4000)
        self.assertNotIn("climb_take_back", [r.get("trigger") for r in rows])
        _, _, rows = run(ON, stream(40, bad={14: {"lost_packets_delta": 3}, 17: {"lost_packets_delta": 1}}), REMOTE, 4000)
        tb = [r for r in rows if r.get("trigger") == "climb_take_back"]
        self.assertEqual(len(tb), 1)
        self.assertEqual(tb[0]["climb"]["take_back"]["why"], "loss_after_fec")

    def test_a_step_that_stands_its_bound_stays(self):
        # trouble 16 evaluated reports after the step: past the take-back's 15, so it is not taken back
        p, _, rows = run(ON, stream(40, bad={9 + 3 + 16: {"_climb_unrec_delta": 1}}), REMOTE, 4000)
        self.assertNotIn("climb_take_back", [r.get("trigger") for r in rows])

    def test_a_step_down_on_loss_is_todays(self):
        # from 7000, five reports at fps 30 with loss: today's FALLBACK, at the same report, to the same rung
        bad = {i: {"fps": 30.0, "queue_depth": 4, "output_gap_ms": 400, "lost_packets_delta": 40} for i in range(40, 46)}
        samples = stream(60, bad=bad)
        _, _, a = run(NEW, samples, LAN, 7000)
        _, _, b = run(ON, samples, LAN, 7000)
        da = [(r["from_kbps"], r["to_kbps"], r["class"]) for r in a if r["direction"] == "down"]
        db = [(r["from_kbps"], r["to_kbps"], r["class"]) for r in b if r["direction"] == "down"]
        self.assertTrue(da)
        self.assertEqual(da, db)


class Umbrella(unittest.TestCase):
    def setUp(self):
        import remote_umbrella as ru
        import adaptive_bitrate_live as live
        import native_stream as ns
        self.ru, self.live, self.ns = ru, live, ns
        self.saved = [(m, a, getattr(m, a, None)) for m, a in ((ns, "START_RUNG"), (live, "START_RUNG"))]

    def tearDown(self):
        for m, a, v in self.saved:
            setattr(m, a, v)

    def make(self, env):
        class Rec:
            rows = []
            def _log(self, event, **kw): self.rows.append(dict(kw, event=event))
        return self.ru.RemoteUmbrella(Rec(), {"PRIVYHUB_REMOTE": "1", **env}, live=self.live, native=self.ns,
                                      service=lambda: None, probe=lambda: None, is_overlay=lambda ip: False,
                                      overlay_path=lambda: "direct", threaded=False)

    def test_absent_lan_start_is_todays(self):
        self.assertIsNone(self.make({}).lan_start)

    def test_on_lan_starts_at_the_floor(self):
        u = self.make({"PRIVYHUB_LADDER_CLIMB": "1"})
        self.assertIsNotNone(u.lan_start)
        self.assertEqual(u.lan_start.choose("lan")["kbps"], 5000)
        u.note_stream_start("lan-client")
        self.assertIs(self.ns.START_RUNG, u.lan_start)

    def test_an_explicit_lan_start_rung_wins(self):
        u = self.make({"PRIVYHUB_LADDER_CLIMB": "1", "PRIVYHUB_LAN_START_RUNG": "6000"})
        self.assertEqual(u.lan_start.choose("lan")["kbps"], 6000)


class Table(unittest.TestCase):
    def test_the_table_says_each_climb_step(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import session_review as sr
        self.assertIsNone(sr.ex_climb({"event": "transition", "from_kbps": 7000, "to_kbps": 6000}))   # today's row
        self.assertIsNone(sr.ex_climb({"event": "sample", "climb": {}}))
        _, _, rows = run(ON, stream(40, bad={14: {"_climb_unrec_delta": 1}}), REMOTE, 4000)
        got = [sr.ex_climb(dict(r, event="transition")) for r in rows]
        self.assertEqual([(g["from"], g["to"], g["kind"]) for g in got],
                         [(4000, 5000, "climb"), (5000, 4000, "climb_take_back")])
        self.assertEqual(got[0]["why"], "clean 10 of 10 reports")
        self.assertEqual(got[1]["why"], "unrecoverable_group")
        steps_ = sr.climb_steps([(100.0 + 20, got[0]), (100.0 + 30, got[1])], 100.0)
        self.assertEqual([x["at_s"] for x in steps_], [20, 30])


if __name__ == "__main__":
    unittest.main()
