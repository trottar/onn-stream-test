#!/usr/bin/env python3
"""B262 (hub and table): inside PRIVYHUB_SHOWN_PACE=1 the relay keeps, per second and per session, the time between
frames leaving the hub (each frame's first packet handed to the socket) and capture to that send, in the client's
edges, with the gaps over 25 ms counted; the heartbeat keeps the client's arrival histograms; the table reads the
three and says where one session's clumps come from. Flag absent = HEAD byte for byte (the relay's forwarded bytes
and rows compared with the relay at 5b0a2267, from git archive). Temp folders removed by the harness.

    python3 -m unittest discover -s tests/b262_send_pace -v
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
sys.path.insert(0, str(ROOT / "companion"))
import send_pace as sp  # noqa: E402

PROBE = ROOT / "tests" / "b238_one_build" / "hb_probe.py"
HB = "sequence={}&interval_ms=2000&last_output_age_ms=16&rendered_frames=600&queued_frames=0&rx_packets=900&elapsed_ms=10000"
PRE_B262 = "5b0a2267"      # the hub before B262 (pinned, not HEAD)


def head_companion(dest):
    tar = Path(dest) / "head.tar"
    with open(tar, "wb") as fh:
        subprocess.run(["git", "-C", str(ROOT), "archive", PRE_B262, "companion"], stdout=fh, check=True)
    with tarfile.open(tar) as t:
        t.extractall(dest, filter="data")
    return Path(dest) / "companion"


class Clock:
    def __init__(self):
        self.mono, self.wall = 1000.0, 1795941950.0

    def advance(self, s):
        self.mono += s
        self.wall += s


class SendPaceUnit(unittest.TestCase):
    def test_edges_match_the_clients(self):
        self.assertEqual(sp.EDGES_MS, (20, 33, 50, 100))
        self.assertEqual([sp.bucket(x / 1000) for x in (5, 20, 20.5, 33, 40, 50, 70, 100, 140)], [0, 0, 1, 1, 2, 2, 3, 3, 4])

    def test_gaps_over_25_pauses_seconds_and_session(self):
        c = Clock()
        p = sp.SendPace(mono=lambda: c.mono, wall=lambda: c.wall, start_reader=lambda: None)
        ts = 0
        gaps = [0.0167] * 10 + [0.070, 0.001, 0.001] + [0.0167] * 5 + [3.0, 0.0167]
        p.on_first_packet_sent(ts, 7, c.mono, c.wall)
        for g in gaps:
            c.advance(g)
            ts += 1500
            p.on_first_packet_sent(ts, 7, c.mono, c.wall)
        st = p.status()
        self.assertEqual(st["send_frames"], len(gaps) + 1)
        self.assertEqual(st["send_pauses"], 1)
        self.assertEqual(sum(st["send_gap_hist"]), len(gaps) - 1)
        self.assertEqual(st["send_gap_hist"][3], 1)              # the 70 ms hole
        self.assertEqual(st["send_gaps_over_25"], 1)
        self.assertAlmostEqual(st["send_gap_max_ms"], 70.0, places=3)
        self.assertEqual(st["cap_known"], 0)                     # no start line: capture not known
        # the seconds merged up to the last one equal the session
        merged = p.take_upto(int(c.wall))
        self.assertEqual(merged["send_gap_hist"], st["send_gap_hist"])
        self.assertEqual(merged["send_frames"], st["send_frames"])
        self.assertIsNone(p.take_upto(int(c.wall)))              # forgotten once taken

    def test_capture_to_send_from_the_start_line(self):
        c = Clock()
        start = {"v": None}
        p = sp.SendPace(mono=lambda: c.mono, wall=lambda: c.wall, start_reader=lambda: start["v"])
        # the encoder's run started 22 ms before the first frame leaves
        start["v"] = c.wall - 0.022
        ts = 90000
        for i in range(60):
            p.on_first_packet_sent(ts, 9, c.mono, c.wall)
            c.advance(1 / 60)
            ts += 1500
        st = p.status()
        self.assertEqual(st["cap_known"], 60)
        self.assertEqual(st["cap_to_send_hist"], [0, 60, 0, 0, 0])   # 22 ms: the 20-33 bucket


RELAY_PROBE = r'''
import json, socket, sys, time
sys.path.insert(0, sys.argv[1])
import native_fec_relay as r
LOOP = socket.inet_ntoa(bytes([127, 0, 0, 1]))
rx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); rx.bind((LOOP, 0)); rx.settimeout(2)
probe = socket.socket(); probe.bind((LOOP, 0)); free = probe.getsockname()[1]; probe.close()
rel = r.NativeVideoFecRelay(local_port=free)
rel.frame_size_log = None
rel.start(LOOP, rx.getsockname()[1])
got = []
ts = 1000
for f in range(12):
    for k in range(3):
        hdr = bytes([0x80, (0x80 if k == 2 else 0) | 96]) + (f * 3 + k).to_bytes(2, "big") + ts.to_bytes(4, "big") + (77).to_bytes(4, "big")
        rel._handle_rtp(hdr + bytes([0x41]) + bytes([f, k]) * 100)
    ts += 1500
    time.sleep(0.06 if f == 5 else 0.004)
rel._roll_frame_bucket_locked()
try:
    while True:
        got.append(rx.recvfrom(65535)[0].hex())
except OSError:
    pass
status = rel.frame_size_status()
rel.stop()
rows = [{k: v for k, v in b.items() if not k.endswith("_at_utc") and k != "t"} for b in status["buckets"]]
print(json.dumps({"sent": got, "rows": rows, "send_pace": status.get("send_pace")}, sort_keys=True))
'''


def relay_run(comp, flag):
    env = {k: v for k, v in os.environ.items() if not k.startswith("PRIVYHUB_")}
    if flag:
        env["PRIVYHUB_SHOWN_PACE"] = "1"
    out = subprocess.run([sys.executable, "-B", "-c", RELAY_PROBE, str(comp)], capture_output=True, text=True, env=env,
                         timeout=60)
    if out.returncode != 0:
        raise AssertionError(out.stderr[-2000:])
    return json.loads(out.stdout)


def merge_rows(rows):
    out = {}
    for r in rows:
        for k, v in r.items():
            if k.startswith(("max_", "mean_")) or k == "send_gap_max_ms":   # per-row maxima depend on the second split
                continue
            if isinstance(v, list):
                out[k] = [a + b for a, b in zip(out.get(k, [0] * len(v)), v)]
            elif isinstance(v, int) and not isinstance(v, bool):
                out[k] = out.get(k, 0) + v
    return out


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


class RelayAndHeartbeat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.old = head_companion(cls.tmp.name)
        cls.new = ROOT / "companion"

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_relay_absent_is_heads_and_on_adds_the_send_histograms(self):
        head = relay_run(self.old, False)
        off = relay_run(self.new, False)
        self.assertEqual(len(head["sent"]), 12 * 3 + 12)                  # 36 RTP + one parity a 3-packet frame
        self.assertEqual(off["sent"], head["sent"])                       # absent: the same bytes on the wire
        self.assertEqual(merge_rows(off["rows"]), merge_rows(head["rows"]))
        self.assertIsNone(off["send_pace"])
        self.assertFalse(any("send_gap_hist" in r for r in off["rows"]))
        on = relay_run(self.new, True)
        self.assertEqual(on["sent"], head["sent"])                        # on: the same bytes on the wire too
        s = on["send_pace"]
        self.assertEqual(s["send_frames"], 12)
        self.assertEqual(sum(s["send_gap_hist"]), 11)
        self.assertGreaterEqual(s["send_gaps_over_25"], 1)               # the 60 ms hole
        self.assertGreaterEqual(s["send_gap_hist"][3], 1)
        m = merge_rows(on["rows"])
        self.assertEqual(m["send_frames"], 12)
        self.assertEqual(m["send_gap_hist"], s["send_gap_hist"])
        self.assertEqual({k: v for k, v in m.items() if not k.startswith(("send_", "cap_"))
                          and k != "small_frames"}, merge_rows(head["rows"]))

    def test_heartbeat_absent_is_heads_and_on_keeps_the_arrivals(self):
        q = [HB.format(1) + "&shown_hist=50,52,3,1,0&shown_missed=7&shown_over25=4&arr_first_hist=90,10,2,1,0"
             "&arr_first_over25=3&arr_last_hist=88,12,2,1,0&arr_last_over25=5",
             HB.format(2) + "&shown_hist=1,2&arr_first_hist=1,2,x,4,5&arr_last_over25=-1"]
        res_old_off, rows_old_off = hb_rows(self.old, q, False)
        res_old, rows_old = hb_rows(self.old, q, True)
        res_off, rows_off = hb_rows(self.new, q, False)
        res_on, rows_on = hb_rows(self.new, q, True)
        self.assertEqual([r["ok"] for r in res_old_off + res_old + res_off + res_on], [True] * 8)
        self.assertEqual([strip_time(r) for r in rows_off], [strip_time(r) for r in rows_old_off])
        r0 = rows_on[0]
        self.assertEqual((r0["arr_first_hist"], r0["arr_last_hist"]), ([90, 10, 2, 1, 0], [88, 12, 2, 1, 0]))
        self.assertEqual((r0["shown_over25"], r0["arr_first_over25"], r0["arr_last_over25"]), (4, 3, 5))
        for k in ("arr_first_hist", "arr_last_over25", "shown_hist"):
            self.assertNotIn(k, rows_on[1])                               # malformed: dropped
        b262 = ("arr_", "shown_over25")
        self.assertEqual({k: v for k, v in strip_time(r0).items() if not k.startswith(b262)}, strip_time(rows_old[0]))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


sr = load("session_review_b262", ROOT / "tools" / "session_review.py")
base = load("b226_for_b262", ROOT / "tests" / "b226_session_review" / "test_session_review.py")
base.sr = sr


class Verdict(unittest.TestCase):
    def test_the_rule(self):
        self.assertIsNone(sr.clumps_at(None, 0.05, 0.06))
        self.assertEqual(sr.clumps_at(0.001, 0.004, 0.009), "not clumped")
        self.assertEqual(sr.clumps_at(0.03, 0.05, 0.06), "sent")
        self.assertEqual(sr.clumps_at(0.001, 0.05, 0.06), "air")
        self.assertEqual(sr.clumps_at(0.001, 0.004, 0.06), "app")


class Table(base.Base):
    def frames(self, start, length, send):
        with open(self.hub.games / "native_frame_sizes.jsonl", "a") as fh:
            for i in range(int(length)):
                t = start + i
                row = {"schema": "privyhub_native_frame_sizes_v1", "at_utc": dt.datetime.fromtimestamp(t, dt.timezone.utc)
                       .strftime("%Y-%m-%dT%H:%M:%S.000Z"), "frames": 60, "mean_packets": 10.0}
                if send is not None:
                    row.update(send)
                fh.write(json.dumps(row) + "\n")

    def test_three_places_read_when_present_empty_when_not(self):
        h = self.hub
        h.stream(base.DAY - 30000, 600, pads=1, presses=50)
        self.frames(base.DAY - 30000, 600, None)
        h.stream(base.DAY - 20000, 600, pads=1, presses=50)
        self.frames(base.DAY - 20000, 600, {"send_gap_hist": [2, 57, 0, 0, 0], "send_gaps_over_25": 0,
                                             "cap_to_send_hist": [0, 59, 1, 0, 0]})
        p = sorted((h.games / "decoder_sessions").glob("*.json"))[-1]
        j = json.loads(p.read_text())
        j["report"]["shown_pace"] = {"schema": "privyhub_shown_pace_v1", "refresh_hz": 60.0, "hist": [3000, 33000, 900, 2100, 10],
                                     "refreshes_missed": 1200, "max_gap_ms": 412.5, "over_25ms": 3000,
                                     "arrival": {"first_packet": {"frames": 36000, "hist": [3000, 30000, 900, 2000, 9], "over_25ms": 2900},
                                                 "last_packet": {"frames": 36000, "hist": [3100, 30000, 800, 2050, 9], "over_25ms": 2950}}}
        p.write_text(json.dumps(j))
        rows = sorted(sr.ingest(h.paths, now=base.DAY, out=self.out), key=lambda r: r["start_utc"])
        keys = ("hub_send_gap_hist", "hub_send_over_50_share", "hub_send_gaps_over_25", "hub_cap_to_send_hist",
                "arr_first_hist", "arr_last_hist", "arr_last_over_50_share", "arr_last_over_25", "shown_over_25", "clumps_at")
        self.assertEqual([rows[0][k] for k in keys], [None] * len(keys))
        r = rows[1]
        self.assertEqual(r["hub_send_gap_hist"], [1200, 34200, 0, 0, 0])
        self.assertEqual(r["hub_send_over_50_share"], 0.0)
        self.assertEqual(r["hub_send_gaps_over_25"], 0)
        self.assertEqual(r["hub_cap_to_send_hist"], [0, 35400, 600, 0, 0])
        self.assertEqual(r["arr_last_over_25"], 2950)
        self.assertEqual(r["shown_over_25"], 3000)
        self.assertEqual(r["clumps_at"], "air")                          # sent clean, the air already clumped


if __name__ == "__main__":
    unittest.main()
