#!/usr/bin/env python3
"""B246: the onn's background load -- companion/onn_background.py with a stand-in adb (no device, no adb run).

- the sampler: one adb call a sample; CPU by process from two reads (the app apart), memory available, low-memory
  kills, network (the device's total; by app only where the kernel gives it), thermal; an adb failure is an error row
  and the next sample starts afresh; it samples only while a "tv" heartbeat is under 20 s old; a heartbeat costs no
  adb call;
- the quiet stop: the never-touch rule for each class; the foreground and the launcher refused; a package name only;
  an empty list does nothing; a foreground it cannot read stops nothing; force-stop only (no uninstall, no disable);
- the flags: absent, the plugin imports nothing; the table: the onn's columns when rows exist, empty when not, other
  apps by kind only.

    python3 -m unittest discover -s tests/b246_onn_background -v
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))
import onn_background as ob  # noqa: E402

PS1 = """  PID UID TIME+ RSS NAME
    1 root 0:12.00 4000 init
  700 system 1:00.00 200000 system_server
 4100 u0_a91 0:30.00 300000 com.safeiot.privyhub
 4200 u0_a40 0:10.00 150000 com.example.tube.media
 4300 u0_a12 0:05.00 90000 com.android.vending
 4400 u0_a13 0:01.00 80000 com.example.launcher.home
"""
PS2 = PS1.replace("0:30.00 300000 com.safeiot", "0:36.00 310000 com.safeiot") \
         .replace("0:10.00 150000 com.example.tube", "0:13.00 150000 com.example.tube") \
         .replace("1:00.00 200000 system_server", "1:01.50 200000 system_server") \
         .replace("0:05.00 90000 com.android.vending", "0:05.30 90000 com.android.vending")
MEM = "MemTotal: 2000000 kB\nMemAvailable:     812345 kB\n"
DEV1 = "Inter-|   Receive\n face |bytes\n    lo: 999 0 0 0 0 0 0 0 999 0 0 0 0 0 0 0\n wlan0: 1000000 0 0 0 0 0 0 0 200000 0 0 0 0 0 0 0\n"
DEV2 = DEV1.replace("1000000", "16000000").replace("200000 0 0", "500000 0 0")
QT1 = "idx iface acct_tag_hex uid_tag_int cnt_set rx_bytes rx_packets tx_bytes tx_packets\n2 wlan0 0x0 10091 0 1000 1 100 1\n3 wlan0 0x0 10040 0 5000 1 500 1\n"
QT2 = QT1.replace("10040 0 5000 1 500", "10040 0 35000 1 2000")


UDP_HEAD = "  sl  local_address rem_address   st tx_queue rx_queue tr tm->when retrnsmt   uid  timeout inode ref pointer drops\n"


def udp(drops, rxq=0):
    return (UDP_HEAD + "  1: 00000000:BB80 00000000:0000 07 00000000:%08X 00:00000000 00000000 10091 0 1234 2 0000000000000000 %d\n" % (rxq, drops)
            + "  2: 00000000:1F90 00000000:0000 07 00000000:00000000 00:00000000 00000000  1000 0 4321 2 0000000000000000 99\n")


def out(ps, kills, dev, qt="", ud=""):
    return ("@@PS\n%s@@MEM\n%s@@KILL\n%d\n@@THERM\nCurrent Thermal Status: 1\n@@NET\n%s@@DEV\n%s@@UDP\n%s@@END\n"
            % (ps, MEM, kills, qt, dev, ud))


class FakeAdb:
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = []

    def __call__(self, args):
        self.calls.append(args)
        return self.replies.pop(0) if self.replies else (0, "")


class Clock:
    def __init__(self, t=1795941950.0):
        self.t = t

    def __call__(self):
        return self.t


class Sampler(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.log = Path(self.td.name) / "logs" / "games" / "onn_samples.jsonl"

    def tearDown(self):
        self.td.cleanup()

    def test_two_reads_give_cpu_by_process_and_the_rest(self):
        clock = Clock()
        adb = FakeAdb([(0, out(PS1, 40, DEV1)), (0, out(PS2, 42, DEV2))])
        s = ob.Sampler(self.log, adb=adb, clock=clock)
        first = s.sample()
        self.assertNotIn("app_cpu_pct", first)                     # one read: no difference yet
        self.assertEqual((first["mem_available_kb"], first["thermal_status"]), (812345, 1))
        clock.t += 15.0
        row = s.sample()
        self.assertEqual(len(adb.calls), 2)                        # one adb call a sample
        self.assertEqual(adb.calls[0][0], "shell")
        self.assertEqual(row["app_cpu_pct"], 40.0)                 # 6 s of CPU in 15 s
        self.assertEqual(row["other_cpu_pct"], 32.0)               # 3 + 1.5 + 0.3 s
        self.assertEqual([(t["kind"], t["cpu_pct"]) for t in row["other_top"]],
                         [("a media app", 20.0), ("the system", 10.0), ("an app store", 2.0)])
        self.assertEqual(row["lmk_kills"], 2)
        self.assertEqual(row["net_bytes_per_s"], (15000000 + 300000) // 15)   # lo left out
        self.assertIsNone(row["other_net_bytes_per_s"])            # no xt_qtaguid: not readable, not guessed
        self.assertEqual(row["app_rss_kb"], 310000)
        rows = [json.loads(l) for l in self.log.read_text().splitlines()]
        self.assertEqual(len(rows), 2)

    def test_the_apps_own_socket_drops(self):
        clock = Clock()
        adb = FakeAdb([(0, out(PS1, 0, DEV1, ud=udp(5))), (0, out(PS2, 0, DEV2, ud=udp(12, 0x40000)))])
        s = ob.Sampler(self.log, adb=adb, clock=clock)
        self.assertIsNone(s.sample().get("app_udp_drops"))        # one read: no difference yet
        clock.t += 15
        row = s.sample()
        self.assertEqual(row["app_udp_drops"], 7)                  # the app's uid only (another socket's 99 left out)
        self.assertEqual(row["app_udp_rx_queue_max"], 0x40000)
        self.assertEqual(ob.numeric_uid("u0_a91"), "10091")
        self.assertEqual(ob.numeric_uid("u10_a5"), "1010005")

    def test_bytes_by_app_where_the_kernel_gives_them(self):
        clock = Clock()
        adb = FakeAdb([(0, out(PS1, 0, DEV1, QT1)), (0, out(PS2, 0, DEV2, QT2))])
        s = ob.Sampler(self.log, adb=adb, clock=clock)
        s.sample()
        clock.t += 10.0
        row = s.sample()
        # uid 10091 is the app's (u0_a91); the other uid rose 30,000 + 1,500 bytes
        self.assertEqual(row["other_net_bytes_per_s"], 3150)

    def test_an_adb_failure_costs_a_row_and_the_next_starts_afresh(self):
        clock = Clock()
        adb = FakeAdb([(0, out(PS1, 0, DEV1)), (1, ""), (0, "@@PS\n"), (0, out(PS2, 0, DEV2))])
        s = ob.Sampler(self.log, adb=adb, clock=clock)
        s.sample()
        clock.t += 15
        self.assertIn("error", s.sample())
        clock.t += 15
        self.assertIn("error", s.sample())                         # a cut-short reply (no @@END) is a failure too
        clock.t += 15
        self.assertNotIn("app_cpu_pct", s.sample())                # no difference across a failure
        self.assertEqual(s.errors, 2)
        self.assertEqual(ob.run_adb.__defaults__, (ob.ADB_TIMEOUT_S,))

    def test_a_missing_adb_is_a_failure_not_an_exception(self):
        keep = os.environ.get("PATH", "")
        os.environ["PATH"] = self.td.name                         # no adb anywhere on it
        try:
            self.assertEqual(ob.run_adb(["devices"]), (-1, ""))
        finally:
            os.environ["PATH"] = keep

    def test_samples_only_while_a_tv_session_is_live_and_a_heartbeat_costs_no_adb(self):
        clock = Clock()
        adb = FakeAdb([])
        s = ob.Sampler(self.log, adb=adb, clock=clock, interval_s=3600)
        self.assertFalse(s.live())
        s.note_heartbeat({"device_class": "handheld"})
        self.assertFalse(s.live())
        s.note_heartbeat({"device_class": "tv"})
        self.assertTrue(s.live())
        clock.t += 25
        self.assertFalse(s.live())                                 # no heartbeat for over 20 s: the session is over
        s.note_heartbeat({})                                      # an older app with no class: not sampled
        self.assertFalse(s.live())
        self.assertTrue(s._thread.daemon)
        self.assertLessEqual(len(adb.calls), 1)                    # at most the thread's own first read


class Quiet(unittest.TestCase):
    def test_the_never_touch_rule(self):
        refused = {
            "com.safeiot.privyhub": "the PrivyHub app",
            "android": "the system", "com.android.systemui": "the system", "com.google.android.gms": "the system",
            "com.android.tv.settings": "the system",
            "com.example.tvlauncher": "the launcher",
            "com.android.bluetooth": "Bluetooth and input", "com.vendor.bluetooth.stack": "Bluetooth and input",
            "com.google.android.leanbackime": "Bluetooth and input", "com.vendor.gamepad.service": "Bluetooth and input",
            "com.vendor.wifi.helper": "Wi-Fi and networking", "com.android.networkstack": "Wi-Fi and networking",
            "com.vendor.connectivity.agent": "Wi-Fi and networking",
            "com.google.android.tv.remote.service": "the remote's services", "com.vendor.voice.search": "the remote's services",
            "not a package": "not a package name", "rm -rf /": "not a package name", "com.x;reboot": "not a package name",
        }
        for pkg, why in refused.items():
            self.assertEqual(ob.never_touch(pkg), why, pkg)
        self.assertEqual(ob.never_touch("com.example.tube.media", foreground="com.example.tube.media"), "holding the foreground")
        self.assertEqual(ob.never_touch("com.example.home2", launcher="com.example.home2"), "the launcher")
        for pkg in ("com.example.tube.media", "com.android.vending", "com.example.news"):
            self.assertIsNone(ob.never_touch(pkg, foreground="com.safeiot.privyhub"), pkg)

    def test_force_stop_only_what_the_rule_allows_and_record_it(self):
        with tempfile.TemporaryDirectory() as td:
            lst, log = Path(td) / "onn_quiet_packages.txt", Path(td) / "onn_quiet.jsonl"
            lst.write_text("# a comment\ncom.example.tube.media\ncom.android.vending  # the store\ncom.safeiot.privyhub\n"
                           "com.google.android.tv.remote.service\ncom.example.tube.media\n")
            adb = FakeAdb([(0, "  mResumedActivity: ActivityRecord{1 u0 com.safeiot.privyhub/.MainActivity t1}\n@@\n"
                               "com.example.launcher.home/.Home\n"), (0, ""), (0, "")])
            row = ob.quiet(lst, log, adb=adb)
            self.assertEqual([c for c in adb.calls[1:]], [["shell", "am", "force-stop", "com.example.tube.media"],
                                                          ["shell", "am", "force-stop", "com.android.vending"]])
            self.assertEqual([s["kind"] for s in row["stopped"]], ["a media app", "an app store"])
            self.assertEqual(sorted(r["why"] for r in row["refused"]), ["the PrivyHub app", "the remote's services"])
            for c in adb.calls:
                joined = " ".join(c)
                self.assertNotIn("uninstall", joined)
                self.assertNotIn("disable", joined)
                self.assertNotIn("pm ", joined)
            self.assertEqual(json.loads(log.read_text())["foreground_kind"], "the PrivyHub app")

    def test_an_empty_list_does_nothing(self):
        with tempfile.TemporaryDirectory() as td:
            adb = FakeAdb([])
            Path(td, "l.txt").write_text("# nothing\n\n")
            self.assertIsNone(ob.quiet(Path(td) / "l.txt", Path(td) / "q.jsonl", adb=adb))
            self.assertIsNone(ob.quiet(Path(td) / "missing.txt", Path(td) / "q.jsonl", adb=adb))
            self.assertEqual(adb.calls, [])
            self.assertFalse((Path(td) / "q.jsonl").exists())

    def test_a_foreground_it_cannot_read_stops_nothing(self):
        with tempfile.TemporaryDirectory() as td:
            Path(td, "l.txt").write_text("com.example.tube.media\n")
            adb = FakeAdb([(1, "")])
            row = ob.quiet(Path(td) / "l.txt", Path(td) / "q.jsonl", adb=adb)
            self.assertEqual(row["stopped"], [])
            self.assertEqual(len(adb.calls), 1)


class Flags(unittest.TestCase):
    def probe(self, env_extra):
        code = ("import importlib.util,sys; sys.path.insert(0, %r); "
                "spec=importlib.util.spec_from_file_location('g', %r); g=importlib.util.module_from_spec(spec); "
                "spec.loader.exec_module(g); print(g._onn_background is not None, g._onn_quiet, 'onn_background' in sys.modules)"
                % (str(ROOT / "companion"), str(ROOT / "companion" / "plugins" / "games.py")))
        env = {k: v for k, v in os.environ.items() if not k.startswith("PRIVYHUB_")}
        env.update(env_extra)
        p = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, env=env, timeout=120)
        self.assertEqual(p.returncode, 0, p.stderr[-1500:])
        return p.stdout.strip().splitlines()[-1]

    def test_absent_imports_nothing(self):
        self.assertEqual(self.probe({}), "False False False")
        self.assertEqual(self.probe({"PRIVYHUB_ONN_SAMPLER": "1"}), "True False True")
        self.assertEqual(self.probe({"PRIVYHUB_ONN_QUIET": "1"}), "True True True")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


sr = load("session_review_b246", ROOT / "tools" / "session_review.py")
base = load("b226_for_b246", ROOT / "tests" / "b226_session_review" / "test_session_review.py")
base.sr = sr


class Table(base.Base):
    def test_onn_columns_when_rows_exist_kinds_only(self):
        h = self.hub
        h.stream(base.DAY - 30000, 600, pads=1, presses=50)
        h.stream(base.DAY - 20000, 600, pads=1, presses=50)
        with open(h.games / "onn_samples.jsonl", "w") as fh:
            for i in range(40):
                t = base.DAY - 20000 + 10 + 15 * i
                row = {"schema": "privyhub_onn_sample_v1", "at_utc": dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"),
                       "app_cpu_pct": 120.0, "other_cpu_pct": 10.0 + i, "mem_available_kb": 900000 - 1000 * i, "lmk_kills": 1 if i == 5 else 0,
                       "net_bytes_per_s": 1000000, "other_net_bytes_per_s": 2000 if i else 50000, "interval_s": 15.0, "thermal_status": 0,
                       "other_top": [{"name": "com.example.tube.media", "kind": "a media app", "cpu_pct": 8.0},
                                     {"name": "com.android.vending", "kind": "an app store", "cpu_pct": 2.0}]}
                if i == 7:
                    row = {"schema": "privyhub_onn_sample_v1", "at_utc": row["at_utc"], "error": "adb rc 1"}
                fh.write(json.dumps(row) + "\n")
        rows = sorted(sr.ingest(h.paths, now=base.DAY, out=self.out), key=lambda r: r["start_utc"])
        self.assertIsNone(rows[0]["onn_other_cpu_p50"])
        self.assertIsNone(rows[0]["onn_sample_rows"])
        r = rows[1]
        self.assertEqual((r["onn_sample_rows"], r["onn_sample_errors"]), (40, 1))
        self.assertEqual(r["onn_app_cpu_p50"], 120.0)
        self.assertEqual(r["onn_mem_available_min_mb"], (900000 - 39000) // 1024)
        self.assertEqual(r["onn_lmk_kills"], 1)
        self.assertEqual(r["onn_other_net_max_kbps"], 400.0)
        self.assertEqual([k for k, _ in r["onn_top_other_kinds"]], ["a media app", "an app store"])
        text = Path(h.paths.table).read_text()
        self.assertNotIn("com.example.tube", text)                 # names stay in the git-ignored log
        self.assertNotIn("vending", text)


if __name__ == "__main__":
    unittest.main()
