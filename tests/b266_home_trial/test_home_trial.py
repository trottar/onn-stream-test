#!/usr/bin/env python3
"""B266 / B267: the home trial (PRIVYHUB_HOME_TRIAL=fec) and its reading in the session table. Flag absent = HEAD
byte for byte (the routes' rows and the relay's scheme compared with the companion at ff5a20cc, from git archive);
the pairs balance; the 10-minute rule; an overlay, handheld or unknown device never drawn; the fec arm is today's
stream plus version-2 parity, which an older app drops; the rule's verdicts. Temp folders removed by the harness.

    python3 -m unittest discover -s tests/b266_home_trial -v
"""
from __future__ import annotations

import importlib.util
import json
import os
import random
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))
import home_trial as ht  # noqa: E402

PROBE = Path(__file__).resolve().parent / "trial_probe.py"
PRE_B266 = "ff5a20cc"       # the hub before B266 (pinned, not HEAD)
HB_TV = "hb:sequence={}&interval_ms=2000&elapsed_ms={}&device_class=tv&app_version=unknown"
HB_HH = "hb:sequence={}&interval_ms=2000&elapsed_ms={}&device_class=handheld&app_version=unknown"


def head_companion(dest):
    tar = Path(dest) / "head.tar"
    with open(tar, "wb") as fh:
        subprocess.run(["git", "-C", str(ROOT), "archive", PRE_B266, "companion"], stdout=fh, check=True)
    with tarfile.open(tar) as t:
        t.extractall(dest, filter="data")
    return Path(dest) / "companion"


class Clock:
    def __init__(self):
        self.t = 1795941950.0

    def __call__(self):
        return self.t


def trial(tmp, clock, seed=7, overlay=lambda ip: False, environ=None):
    return ht.HomeTrial(Path(tmp) / "state.json", now=clock, rng=random.Random(seed), environ=environ or {},
                        is_overlay=overlay)


class TheDraw(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.clock = Clock()

    def test_flag_value(self):
        self.assertEqual(ht.flag_value({"PRIVYHUB_HOME_TRIAL": "fec"}), "fec")
        self.assertEqual(ht.flag_value({"PRIVYHUB_HOME_TRIAL": " FEC "}), "fec")
        for v in ("", "1", "lan", "today"):
            self.assertIsNone(ht.flag_value({"PRIVYHUB_HOME_TRIAL": v}))
        self.assertIsNone(ht.flag_value({}))

    def test_pairs_balance_in_a_random_order(self):
        t = trial(self.tmp.name, self.clock)
        t.note_device("a", "tv")
        arms, orders = [], set()
        for _ in range(100):
            self.clock.t += 3600
            d = t.on_stream_start("a")
            self.assertFalse(d["kept"])
            arms.append(d["arm"])
            c = [arms.count(a) for a in ht.ARMS]
            self.assertLessEqual(abs(c[0] - c[1]), 1)                 # never more than one apart
        for i in range(0, 100, 2):
            self.assertEqual(sorted(arms[i:i + 2]), ["fec", "today"])  # each pair one of each
            orders.add(tuple(arms[i:i + 2]))
        self.assertEqual(len(orders), 2)                                # both orders drawn
        self.assertEqual(t.counts(), {"today": 50, "fec": 50})

    def test_ten_minutes_after_the_last_heartbeat_keeps_the_arm(self):
        t = trial(self.tmp.name, self.clock)
        t.note_device("a", "tv")
        d1 = t.on_stream_start("a")
        self.clock.t += 300
        t.note_alive("a")                                              # the stream's last heartbeat
        self.clock.t += 599
        d2 = t.on_stream_start("a")
        self.assertEqual((d2["arm"], d2["draw"], d2["kept"]), (d1["arm"], d1["draw"], True))
        self.clock.t += 601                                            # no heartbeat since: a new draw
        d3 = t.on_stream_start("a")
        self.assertEqual((d3["draw"], d3["kept"]), (2, False))
        self.assertNotEqual(d3["arm"], d1["arm"])                      # the pair's other arm

    def test_the_state_survives_a_restart_and_holds_no_address(self):
        t = trial(self.tmp.name, self.clock)
        t.note_device("a", "tv")
        d1 = t.on_stream_start("a")
        self.clock.t += 3600
        t2 = trial(self.tmp.name, self.clock, seed=99)
        t2.note_device("a", "tv")                                     # the class is memory only: said again
        d2 = t2.on_stream_start("a")
        self.assertEqual(d2["draw"], 2)
        self.assertNotEqual(d2["arm"], d1["arm"])
        text = (Path(self.tmp.name) / "state.json").read_text()
        self.assertNotIn('"a"', text)

    def test_never_drawn_overlay_handheld_unknown_or_a_scheme_line(self):
        t = trial(self.tmp.name, self.clock, overlay=lambda ip: ip == "ov")
        self.assertEqual(t.on_stream_start("a")["why"], "device class not known yet")
        t.note_device("ov", "tv")
        self.assertEqual(t.on_stream_start("ov")["why"], "not the direct path")
        t.note_device("h", "handheld")
        self.assertEqual(t.on_stream_start("h")["why"], "not a tv")
        self.assertIsNone(t.scheme())
        self.assertEqual(t.heartbeat_values("h"), {})
        for env in ({"PRIVYHUB_FEC_SCHEME": "xor8_1"}, {"PRIVYHUB_FEC_SCHEME_LAN": "xor8_2"}):
            t2 = trial(self.tmp.name, self.clock, environ=env)
            t2.note_device("a", "tv")
            self.assertEqual(t2.on_stream_start("a")["why"], "a scheme line is set")
        self.assertFalse((Path(self.tmp.name) / "state.json").exists())  # nothing drawn: nothing written

    def test_a_non_drawn_start_clears_the_arm_and_heartbeats_are_per_address(self):
        t = trial(self.tmp.name, self.clock)
        t.note_device("a", "tv")
        t.note_device("h", "handheld")
        d = t.on_stream_start("a")
        self.assertEqual(t.heartbeat_values("a")["trial_arm"], d["arm"])
        self.assertEqual(t.heartbeat_values("h"), {})
        self.assertEqual(t.scheme(), ht.SCHEME_OF[d["arm"]])
        t.on_stream_start("h")
        self.assertIsNone(t.current())
        self.assertEqual(t.heartbeat_values("a"), {})


def run_probe(comp, steps, flag):
    with tempfile.TemporaryDirectory() as root:
        env = {k: v for k, v in os.environ.items() if not k.startswith("PRIVYHUB_")}
        if flag:
            env["PRIVYHUB_HOME_TRIAL"] = flag
        out = subprocess.run([sys.executable, "-B", str(PROBE), str(comp), root] + steps, capture_output=True,
                             text=True, env=env, timeout=60)
        if out.returncode != 0:
            raise AssertionError(out.stderr[-2000:])
        lines = [json.loads(l) for l in out.stdout.splitlines() if l.strip()]
        n = len(steps) + 2
        rows = [{k: v for k, v in r.items() if k not in ("received_at_utc", "at_utc")} for r in lines[n:]]
        return lines[0], lines[1:n - 1], lines[n - 1], rows


RELAY_PROBE = r'''
import json, socket, sys, time
sys.path.insert(0, sys.argv[1])
import native_fec_relay as r
LOOP = socket.inet_ntoa(bytes([127, 0, 0, 1]))
rx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); rx.bind((LOOP, 0)); rx.settimeout(1)
probe = socket.socket(); probe.bind((LOOP, 0)); free = probe.getsockname()[1]; probe.close()
rel = r.NativeVideoFecRelay(local_port=free)
rel.frame_size_log = None
if sys.argv[2] != "-":
    rel.trial_scheme = sys.argv[2]
rel.start(LOOP, rx.getsockname()[1])
ts = 1000
for f in range(6):
    n = 11 if f == 0 else 3
    for k in range(n):
        hdr = bytes([0x80, (0x80 if k == n - 1 else 0) | 96]) + (f * 16 + k).to_bytes(2, "big") + ts.to_bytes(4, "big") + (77).to_bytes(4, "big")
        rel._handle_rtp(hdr + bytes([0x41]) + bytes([f, k]) * 100)
    ts += 1500
got = []
try:
    while True:
        got.append(rx.recvfrom(65535)[0].hex())
except OSError:
    pass
st = rel.status()
rel.stop()
print(json.dumps({"sent": got, "scheme": [rel.fec_scheme, rel.fec_scheme_source]}))
'''


def relay_run(comp, scheme):
    env = {k: v for k, v in os.environ.items() if not k.startswith("PRIVYHUB_")}
    out = subprocess.run([sys.executable, "-B", "-c", RELAY_PROBE, str(comp), scheme or "-"], capture_output=True,
                         text=True, env=env, timeout=60)
    if out.returncode != 0:
        raise AssertionError(out.stderr[-2000:])
    return json.loads(out.stdout)


class Routes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.old = head_companion(cls.tmp.name)
        cls.new = ROOT / "companion"

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_absent_is_heads_byte_for_byte(self):
        steps = [HB_TV.format(1, 1000), "start", HB_TV.format(2, 3000)]
        imp_old, res_old, _h, rows_old = run_probe(self.old, steps, None)
        imp_new, res_new, host, rows_new = run_probe(self.new, steps, None)
        self.assertFalse(imp_new["imported"])
        self.assertEqual(res_new, res_old)                              # the scheme: xor8_1 / profile in both
        self.assertEqual(res_new[1]["scheme"], ["xor8_1", "profile"])
        self.assertEqual(rows_new, rows_old)                            # heartbeat and recovery rows
        self.assertEqual(host, {"host": {}})
        # any other value of the flag is absent too
        self.assertEqual(run_probe(self.new, steps, "1")[3], rows_old)

    def test_on_draws_only_a_known_tv_and_records_the_arm(self):
        imp, res, host, rows = run_probe(self.new, ["start", HB_TV.format(1, 1000), "start", HB_TV.format(2, 3000)], "fec")
        self.assertTrue(imp["imported"])
        self.assertEqual(res[0]["scheme"], ["xor8_1", "profile"])      # the first start: class not known yet
        tr = [r for r in rows if r.get("event") == "home_trial"]
        self.assertEqual([r["why"] for r in tr], ["device class not known yet", "drawn"])
        arm = tr[1]["arm"]
        self.assertEqual(res[2]["scheme"], ["xor8_2", "home_trial"] if arm == "fec" else ["xor8_1", "profile"])
        hb = [r for r in rows if r.get("schema", "").startswith("privyhub_native_stream_heartbeat")]
        self.assertNotIn("trial_arm", hb[0])
        self.assertEqual((hb[1]["trial"], hb[1]["trial_arm"], hb[1]["trial_draw"]), ("fec", arm, 1))
        self.assertEqual(host["host"]["home_trial"]["arm"], arm)
        _i, res_h, host_h, rows_h = run_probe(self.new, [HB_HH.format(1, 1000), "start", HB_HH.format(2, 3000)], "fec")
        self.assertEqual(res_h[1]["scheme"], ["xor8_1", "profile"])
        self.assertEqual([r["why"] for r in rows_h if r.get("event") == "home_trial"], ["not a tv"])
        self.assertFalse(any("trial_arm" in r for r in rows_h))
        self.assertEqual(host_h, {"host": {}})

    def test_the_relay_today_is_heads_and_fec_is_today_plus_q_parity(self):
        head = relay_run(self.old, None)
        today = relay_run(self.new, None)
        self.assertEqual(today, head)                                   # trial_scheme None: today
        fec = relay_run(self.new, "xor8_2")
        self.assertEqual(fec["scheme"], ["xor8_2", "home_trial"])
        extra = [h for h in fec["sent"] if h not in today["sent"]]
        self.assertTrue(extra)
        self.assertTrue(all(bytes.fromhex(h)[:5] == b"PHF1\x02" for h in extra))   # all version-2 parity
        # an older app drops version 2: what it keeps is today's stream byte for byte, in order
        self.assertEqual([h for h in fec["sent"] if bytes.fromhex(h)[:5] != b"PHF1\x02"], today["sent"])


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


sr = load("session_review_b266", ROOT / "tools" / "session_review.py")


def row(arm, slow, unrec, stale=5.0, press=90.0, length=600):
    return {"trial": "fec", "trial_arm": arm, "played": "yes", "length_s": length, "slow_link": slow,
            "unrec_per_min": unrec, "stale_per_min": stale, "press_to_shown_p50_ms": press,
            "loss_post_fec_per_min": 3.0, "panel_never_shown_per_min": 6.0, "starved_share": 0.0}


def rows_for(t_slow, f_slow, f_press=90.0, n=20, s=5):
    out = []
    for arm, u in (("today", t_slow), ("fec", f_slow)):
        p = f_press if arm == "fec" else None
        out += [row(arm, True, u, press=p or 88.0 + i % 5) for i in range(s)]
        out += [row(arm, False, 0.2, press=p or 88.0 + i % 5) for i in range(n - s)]
    return out


class TheRule(unittest.TestCase):
    def test_trial_fields_from_the_heartbeat_else_the_hub_side_older_rows_empty(self):
        hb = [(0, {"trial": "fec", "trial_arm": "fec", "trial_draw": 3, "rx": 117}), (2, {"rx": 29})]
        rep = {"video": {"fec_unrecoverable_groups": 4}, "shown_pace": {"panel": {"never_shown": 30}}}
        f = sr.trial_fields(rep, {"home_trial": {"trial": "fec", "arm": "today", "draw": 9}}, hb, 4.0)
        self.assertEqual((f["trial_arm"], f["trial_draw"], f["unrec_per_min"], f["panel_never_shown_per_min"]),
                         ("fec", 3, 1.0, 7.5))
        self.assertEqual((f["link_rx_rows"], f["link_slow_rows"], f["slow_link"]), (2, 1, True))
        f2 = sr.trial_fields(rep, {"home_trial": {"trial": "fec", "arm": "today", "draw": 9}}, [], 4.0)
        self.assertEqual((f2["trial_arm"], f2["trial_draw"], f2["slow_link"]), ("today", 9, None))
        old = sr.trial_fields({}, {}, [(0, {"seq": 1})], 4.0)
        self.assertEqual(set(old.values()), {None})

    def test_not_yet_says_only_the_counts(self):
        res = sr.trial_read(rows_for(2.0, 0.1, n=19))
        self.assertEqual(res["verdict"], "not yet")
        self.assertEqual(sr.trial_line(res), "trial fec: today 19 play (5 slow-link), fec 19 (5); not yet")
        res = sr.trial_read(rows_for(2.0, 0.1, s=4))
        self.assertEqual(res["verdict"], "not yet")
        # short sessions and non-play sessions do not count
        short = [dict(r, length_s=299) for r in rows_for(2.0, 0.1)]
        self.assertEqual(sr.trial_read(short)["counts"]["today"]["play"], 0)

    def test_better_worse_neither(self):
        self.assertEqual(sr.trial_read(rows_for(2.0, 0.9))["verdict"], "better")
        self.assertEqual(sr.trial_read(rows_for(2.0, 1.1))["verdict"], "neither")
        self.assertEqual(sr.trial_read(rows_for(0.4, 1.0))["verdict"], "worse")
        worse = sr.trial_read(rows_for(2.0, 0.5, f_press=120.0))      # press to shown beyond today's spread
        self.assertEqual(worse["verdict"], "worse")
        self.assertIn("press_to_shown_p50_ms", worse["why"])

    def test_the_command_writes_one_proposal_and_changes_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            paths = sr.Paths(repo=d, diag=d, extras=[], table=os.path.join(d, "t", "sessions.jsonl"))
            os.makedirs(os.path.dirname(paths.table))
            with open(paths.table, "w") as fh:
                for r in rows_for(2.0, 0.5):
                    fh.write(json.dumps(r) + "\n")
            before = Path(paths.table).read_text()
            lines = []
            sr.trial(paths, out=lines.append)
            sr.trial(paths, out=lines.append)
            self.assertTrue(lines[0].startswith("trial fec: today 20 play (5 slow-link), fec 20 (5); BETTER"))
            props = [json.loads(l) for l in Path(paths.proposals).read_text().splitlines()]
            self.assertEqual(len(props), 1)                             # once a verdict
            self.assertEqual(props[0]["changed"], "nothing; adoption is the user's")
            self.assertEqual(Path(paths.table).read_text(), before)
            self.assertIn("before any trial session", sr.TRIAL_RULE)


if __name__ == "__main__":
    unittest.main()
