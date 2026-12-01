#!/usr/bin/env python3
"""B276: under PRIVYHUB_CAPTURE_SOURCE_RATE=1 a 59.94 emulator's stream (PCSX2, Dolphin) is captured and encoded at
60000/1001; every other system as today. Flag absent = HEAD's encoder argv byte for byte (the real builder, HEAD's
from git archive, with the adopted E4-S5D line on and off); on, only the two rate values change and only for a 59.94
launch kind. The games plugin's start row says the rate and why. Temp folders removed by the harness.

    python3 -m unittest discover -s tests/b276_source_rate -v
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
sys.path.insert(0, str(ROOT / "companion"))
import capture_source_rate as csr  # noqa: E402

HEAD = "0a90f614"


def head_companion(dest):
    tar = Path(dest) / "head.tar"
    with open(tar, "wb") as fh:
        subprocess.run(["git", "-C", str(ROOT), "archive", HEAD, "companion"], stdout=fh, check=True)
    with tarfile.open(tar) as t:
        t.extractall(dest, filter="data")
    return Path(dest) / "companion"


BUILD = r'''
import io, json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import native_stream as ns
m = object.__new__(ns.NativeStreamManager)
m._linux_display = lambda: ":0"
m._linux_vaapi_device = lambda: "/dev/dri/renderD128"
m._effective_max_frame_size = lambda: (90000, "profile")
m._env_int = lambda name: 0
m._log_handle = io.StringIO()
rate = sys.argv[2]
if rate != "-":
    m._source_rate = None if rate == "none" else rate
out = []
for kw in ({}, {"bitrate_kbps": 5000, "max_bitrate_kbps": 5000}):
    out.append(m._build_linux_ffmpeg_command(ffmpeg=Path("/usr/bin/ffmpeg"), capture_target={"_window_id": 7}, **kw))
print(json.dumps(out))
'''


def build(comp, flag, rate="-", snes_fix=True):
    env = {k: v for k, v in os.environ.items() if not k.startswith("PRIVYHUB_")}
    if flag:
        env["PRIVYHUB_CAPTURE_SOURCE_RATE"] = "1"
    if snes_fix:
        env["PRIVYHUB_SNES_CAPTURE_FIX"] = "output_rate"
    out = subprocess.run([sys.executable, "-B", "-c", BUILD, str(comp), rate], capture_output=True, text=True,
                         env=env, timeout=60)
    if out.returncode != 0:
        raise AssertionError(out.stderr[-2000:])
    return json.loads(out.stdout)


class Unit(unittest.TestCase):
    def test_rate_by_launch_kind(self):
        self.assertEqual(csr.rate_for("pcsx2"), "60000/1001")
        self.assertEqual(csr.rate_for("dolphin"), "60000/1001")
        for k in (None, "", "retroarch", "party", "PCSX2"):
            self.assertIsNone(csr.rate_for(k))

    def test_apply_sets_both_rates_only(self):
        argv = ["ffmpeg", "-f", "x11grab", "-framerate", "60", "-i", ":0", "-r", "60", "-an", "-b:v", "7000k"]
        self.assertEqual(csr.apply(argv, None), argv)
        got = csr.apply(argv, csr.NTSC)
        self.assertEqual([a for a, b in zip(argv, got) if a != b], ["60", "60"])
        self.assertEqual((got[4], got[8]), ("60000/1001", "60000/1001"))
        self.assertEqual(argv[4], "60")                                  # the input list is not changed

    def test_row(self):
        self.assertEqual(csr.row(csr.NTSC, "pcsx2"),
                         {"capture_rate": "60000/1001", "launch_kind": "pcsx2", "why": "59.94 source"})
        self.assertEqual(csr.row(None, "retroarch")["capture_rate"], "profile")
        self.assertTrue(csr.enabled({"PRIVYHUB_CAPTURE_SOURCE_RATE": "1"}))
        self.assertFalse(csr.enabled({"PRIVYHUB_CAPTURE_SOURCE_RATE": "0"}))


class Builder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.old = head_companion(cls.tmp.name)
        cls.new = ROOT / "companion"

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_absent_is_heads_argv(self):
        for fix in (True, False):
            head = build(self.old, False, snes_fix=fix)
            self.assertEqual(build(self.new, False, snes_fix=fix), head)
            self.assertEqual(build(self.new, False, csr.NTSC, snes_fix=fix), head)   # set, but the flag absent
            self.assertEqual(build(self.new, True, "none", snes_fix=fix), head)     # on, not a 59.94 source

    def test_on_a_5994_source_changes_only_the_two_rates(self):
        head = build(self.old, False)
        on = build(self.new, True, csr.NTSC)
        for h, o in zip(head, on):
            diff = [(i, a, b) for i, (a, b) in enumerate(zip(h, o)) if a != b]
            self.assertEqual(len(h), len(o))
            self.assertEqual([(a, b) for _i, a, b in diff], [("60", "60000/1001"), ("60", "60000/1001")])
            self.assertEqual([h[i - 1] for i, _a, _b in diff], ["-framerate", "-r"])
            self.assertEqual(h[h.index("-g") + 1], "15")                  # the GOP stays 15 frames
            self.assertIn("90000", o)                                     # the frame cap unchanged
        no_fix = build(self.new, True, csr.NTSC, snes_fix=False)[0]
        self.assertEqual(no_fix[no_fix.index("-framerate") + 1], "60000/1001")
        self.assertNotIn("-r", no_fix)                                   # nothing added where E4-S5D is off


GAMES = r'''
import json, socket, sys, types
import importlib.util
from pathlib import Path
comp, root, kind = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
sys.path.insert(0, str(comp))
from games import link_drop_recovery as ldr
spec = importlib.util.spec_from_file_location("b276_games_plugin", comp / "plugins" / "games.py")
G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
rec = ldr.LinkDropRecovery(root, pause_game=lambda: None, resume_game=lambda: None, save_recovery_state=lambda: {},
    restart_encoder=lambda: {}, full_start_encoder=lambda: {}, stream_active=lambda: True, end_session=lambda: None,
    client_packet_age_ms=lambda: 10.0, recovery_save_detail=lambda: {})
class Emu:
    active_game = {"id": "g1", "system": "x", "title": "t"}
    _players_session = None
    _launch_kind = None if kind == "-" else kind
    def status(self): return {"active": True, "paused": True, "pid": 1}
    def pause(self): return self.status()
ns = types.SimpleNamespace(_session_io=types.SimpleNamespace(controller=None), _fec_relay=None,
                           start=lambda client_ip, port, managed_process_id: {"ok": True})
p = object.__new__(G.GamesPlugin)
p.PROJECT_ROOT = root; p._emulator = Emu(); p._recovery = rec; p._native_stream = ns
p._diagnostic_heartbeat_interval_ms = lambda: 2000
p.handle_post_request("native-stream-start", "port=5000", socket.inet_ntoa(bytes([127, 0, 0, 1])))
print(json.dumps({"rate": getattr(ns, "_source_rate", "unset")}))
log = root / "logs" / "games" / "native_stream_recovery.log"
for line in (log.read_text().splitlines() if log.exists() else []):
    print(line)
'''


def games(comp, flag, kind):
    with tempfile.TemporaryDirectory() as root:
        env = {k: v for k, v in os.environ.items() if not k.startswith("PRIVYHUB_")}
        if flag:
            env["PRIVYHUB_CAPTURE_SOURCE_RATE"] = "1"
        out = subprocess.run([sys.executable, "-B", "-c", GAMES, str(comp), root, kind], capture_output=True,
                             text=True, env=env, timeout=60)
        if out.returncode != 0:
            raise AssertionError(out.stderr[-2000:])
        lines = [json.loads(l) for l in out.stdout.splitlines() if l.startswith("{")]
        return lines[0]["rate"], [{k: v for k, v in r.items() if k != "at_utc"} for r in lines[1:]]


class Plugin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.old = head_companion(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_absent_sets_nothing_and_writes_heads_rows(self):
        new_rate, new_rows = games(ROOT / "companion", False, "pcsx2")
        old_rate, old_rows = games(self.old, False, "pcsx2")
        self.assertEqual((new_rate, old_rate), ("unset", "unset"))
        self.assertEqual(new_rows, old_rows)

    def test_on_by_launch_kind(self):
        for kind, rate in (("pcsx2", "60000/1001"), ("dolphin", "60000/1001"), ("retroarch", None), ("-", None)):
            got, rows = games(ROOT / "companion", True, kind)
            self.assertEqual(got, rate)
            row = [r for r in rows if r.get("event") == "capture_source_rate"]
            self.assertEqual(len(row), 1)
            self.assertEqual(row[0]["capture_rate"], rate or "profile")


if __name__ == "__main__":
    unittest.main()
