#!/usr/bin/env python3
"""B233: PRIVYHUB_STEP_HOLD_STARVED=1 -- no step up while a starved window (wan_telemetry's) lies in the last 180 s.

- flag absent: `step_hold` is never imported; on three recorded sessions (`recorded_samples.json.gz`: every ladder
  sample of 20261126T071059Z-ps2, 20261114T185801Z-ps2, 20261120T073219Z-ps2, numbers only) every event, state,
  reason, level and window count of LivePolicy is HEAD's (`git show HEAD:companion/adaptive_bitrate_live.py`),
  report for report; and LiveController.observe writes HEAD's rows, field for field (times aside);
- flag on: a clean session climbs exactly as with the flag absent; a starved window blocks the next step up for
  180 s by the decision's clock and the step is then taken at the first report that meets the increase rule; the
  refusal says starved_recent; a step down is never blocked; the window test is wan_telemetry.classify_window's.

    python3 -m unittest discover -s tests/b233_step_hold -v
"""
from __future__ import annotations

import dataclasses
import gzip
import importlib.util
import json
import os
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COMP = ROOT / "companion"
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(COMP))
REMOTE = (4000, 5000, 5500, 6000, 7000)


def load(path, name, flag):
    keep = dict(os.environ)
    try:
        for k in list(os.environ):
            if k.startswith("PRIVYHUB_"):
                del os.environ[k]
        if flag:
            os.environ["PRIVYHUB_STEP_HOLD_STARVED"] = "1"
        spec = importlib.util.spec_from_file_location(name, str(path))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    finally:
        os.environ.clear()
        os.environ.update(keep)


_TD = tempfile.TemporaryDirectory()
HEAD_SRC = Path(_TD.name) / "abl_head.py"
GIT_ROOT = os.environ.get("B233_GIT_ROOT", str(ROOT))   # a scratch copy (the mutation runs) reads HEAD from the repo
HEAD_SRC.write_text(subprocess.run(["git", "-C", GIT_ROOT, "show", "HEAD:companion/adaptive_bitrate_live.py"],
                                   capture_output=True, text=True, check=True).stdout)
HEAD = load(HEAD_SRC, "abl_head", False)
NEW = load(COMP / "adaptive_bitrate_live.py", "abl_new", False)
ON = load(COMP / "adaptive_bitrate_live.py", "abl_on", True)
with gzip.open(HERE / "recorded_samples.json.gz", "rt") as fh:
    SESSIONS = json.load(fh)


def run(mod, sess, with_stale):
    p = mod.LivePolicy()
    if sess["remote"]:
        p.ladder = REMOTE
    p.level_kbps = int(sess["start_kbps"])
    trace = []
    for s in sess["samples"]:
        feed = {k: v for k, v in s.items() if k != "_t" and (with_stale or k != "stale_output_drops_delta")}
        ctx = {"stream_kbps": p.level_kbps, "guards": {"all": True}, "clock_ms": int(s["elapsed_ms"] or 0)}
        ev = p.feed(feed, ctx)
        for e in ev:
            if e.get("event") == "transition" and e.get("acted"):
                p.actuation_done(True, actual_kbps=e["to_kbps"])
        trace.append(json.dumps({"ev": ev, "state": p.state, "reason": p.reason, "level": p.level_kbps,
                                 "clean": p.clean_count, "disp": p.last_disposition, "win": len(p.inc_window)},
                                sort_keys=True, default=str))
    return trace


def ups(trace):
    out = []
    for i, t in enumerate(trace):
        for e in json.loads(t)["ev"]:
            if e.get("event") == "transition" and e.get("direction") == "up":
                out.append((i, e["to_kbps"]))
    return out


class Absent(unittest.TestCase):
    def test_not_imported(self):
        code = ("import sys; sys.path.insert(0, %r); import adaptive_bitrate_live as a; "
                "print(a.STEP_HOLD is None, 'step_hold' in sys.modules)" % str(COMP))
        env = {k: v for k, v in os.environ.items() if not k.startswith("PRIVYHUB_")}
        out = subprocess.run([sys.executable, "-B", "-c", code], env=env, capture_output=True, text=True).stdout
        self.assertEqual(out.strip(), "True False")

    def test_every_decision_heads_on_recorded_sessions(self):
        for sess in SESSIONS:
            for with_stale in (False, True):     # a stray stale key in the sample changes nothing either
                self.assertEqual(run(NEW, sess, with_stale), run(HEAD, sess, with_stale), sess["id"])
        self.assertTrue(any(ups(run(NEW, s, False)) for s in SESSIONS))   # the sessions do climb

    def test_controller_rows_heads(self):
        def rows(mod):
            with tempfile.TemporaryDirectory() as d:
                c = mod.LiveController(Path(d))
                c._policy.ladder = REMOTE
                c._policy.level_kbps = 4000
                for s in SESSIONS[0]["samples"][:400]:
                    tel = {"available": s["available"], "fresh": s["fresh"], "session_elapsed_ms": s["elapsed_ms"],
                           "receiver": {"recent_fps": s["fps"], "waiting_for_idr": s["waiting_for_idr"],
                                        "lost_packets_delta": s["lost_packets_delta"]},
                           "decoder": {"queue_depth": s["queue_depth"], "stale_output_drops_delta": s["stale_output_drops_delta"]},
                           "latency": {"output_gap_ms": s["output_gap_ms"]}}
                    c.observe(tel, stream_bitrate_kbps=c._policy.level_kbps, native_status={"active": True, "bitrate_kbps": c._policy.level_kbps})
                p = Path(d) / "logs" / "games" / "adaptive_bitrate_shadow.jsonl"
                out = []
                for l in p.read_text().splitlines():
                    r = json.loads(l)
                    r.pop("at_utc", None)
                    out.append(json.dumps(r, sort_keys=True))
                return out
        a, b = rows(NEW), rows(HEAD)
        self.assertGreater(len(a), 300)
        self.assertEqual(a, b)


class FlagOn(unittest.TestCase):
    def test_clean_session_climbs_as_today(self):
        clean = SESSIONS[2]
        self.assertTrue(all(s["stale_output_drops_delta"] is not None for s in clean["samples"]))
        self.assertEqual(ups(run(ON, clean, True)), ups(run(NEW, clean, True)))
        self.assertGreaterEqual(len(ups(run(ON, clean, True))), 3)

    def test_without_stale_data_nothing_changes(self):
        for sess in SESSIONS:
            self.assertEqual(run(ON, sess, False), run(NEW, sess, False), sess["id"])

    def _synthetic(self, starved_at=None, n=400):
        samples = []
        for i in range(n):
            st = 0
            if starved_at is not None and starved_at <= i < starved_at + 5:
                st = 1            # 5 in 10 s = 30 a minute: starved
            samples.append({"available": True, "fresh": True, "elapsed_ms": 2000 * (i + 1), "fps": 59.9,
                            "queue_depth": 0, "output_gap_ms": 20, "waiting_for_idr": False, "lost_packets_delta": 0,
                            "recovered_packets_delta": 0, "stale_output_drops_delta": st, "_t": ""})
        return {"id": "synthetic", "remote": True, "start_kbps": 4000, "samples": samples}

    def test_starved_window_blocks_next_step_180s(self):
        base = ups(run(NEW, self._synthetic(), True))
        first_i = base[0][0]                                  # the report the first step up is taken at, today
        # a starved window made of reports first_i-10 .. first_i-6 (the 5-report windows start at report 0)
        w0 = (first_i - 10) // 5 * 5
        sess = self._synthetic(starved_at=w0)
        trace = run(ON, sess, True)
        got = ups(trace)
        window_end_ms = sess["samples"][w0 + 4]["elapsed_ms"]
        step_i = got[0][0]
        self.assertGreater(step_i, first_i)
        self.assertGreaterEqual(sess["samples"][step_i]["elapsed_ms"] - window_end_ms, 180_000)
        self.assertLess(sess["samples"][step_i - 1]["elapsed_ms"] - window_end_ms, 180_000)
        refused = [e for t in trace for e in json.loads(t)["ev"] if e.get("event") == "refused"]
        self.assertEqual({e["reason"] for e in refused}, {"starved_recent"})
        self.assertEqual(refused[0]["hold_ms"], 180_000)
        # the flag absent takes that step at once
        self.assertEqual(ups(run(NEW, sess, True))[0][0], first_i)

    def test_step_down_never_blocked(self):
        p = ON.LivePolicy()
        p.ladder = REMOTE
        p.level_kbps = 7000
        ctx = {"stream_kbps": 7000, "guards": {"all": True}}
        downs = []
        for i in range(60):
            bad = i >= 35
            s = {"available": True, "fresh": True, "elapsed_ms": 2000 * (i + 1), "fps": 40.0 if bad else 59.9,
                 "queue_depth": 3 if bad else 0, "output_gap_ms": 300 if bad else 20, "waiting_for_idr": False,
                 "lost_packets_delta": 0, "recovered_packets_delta": 0, "stale_output_drops_delta": 10}
            ctx["clock_ms"] = s["elapsed_ms"]
            for e in p.feed(s, ctx):
                if e.get("event") == "transition":
                    downs.append(e["direction"])
                    p.actuation_done(True, actual_kbps=e["to_kbps"])
        self.assertIn("down", downs)

    def test_window_rule_is_wan_telemetrys(self):
        import step_hold
        import wan_telemetry as wt
        rnd = random.Random(7)
        names = [f.name for f in dataclasses.fields(wt.Report)]
        for _ in range(500):
            stale = [rnd.choice([None, 0, 0, 1, 2, 3]) for _ in range(5)]
            reps = [wt.Report(**{n: None for n in names}) for _ in range(5)]
            for r, v in zip(reps, stale):
                r.stale = v
            starved = "starved" in wt.classify_window(reps, [])["classes"]
            self.assertEqual(step_hold.window_starved(stale), starved, stale)


if __name__ == "__main__":
    unittest.main()
