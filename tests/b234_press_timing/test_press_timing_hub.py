#!/usr/bin/env python3
"""B234 (hub): PRIVYHUB_PRESS_TIMING=1 -- the stamp read inside today's PHI1 packet, the PHF1 frame tag sent back.

- flag absent: neither native_session_io nor native_fec_relay imports press_timing;
- the four pairings, on the real receive loop over loopback (HEAD's bridge from git and this one):
  old app + old hub, old app + new hub (flag on), new app + old hub, new app + new hub (flag on). In each, every
  packet is accepted and applied exactly as HEAD applies an unstamped one (the same reports, no bad packets); a hub
  sends a tag only when the flag is on AND the packets are stamped; nothing ever reaches an app that does not stamp;
- the tag: 56 bytes, round trip; the newest sequence applied before the frame's capture; capture anchored on
  ffmpeg's printed x11grab start, re-anchored on a new run, "not known" (bounded by the forward time) without it;
  one tag per newly covered sequence.

    python3 -m unittest discover -s tests/b234_press_timing -p 'test_press_timing_hub.py' -v
"""
from __future__ import annotations

import importlib.util
import os
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COMP = ROOT / "companion"
GIT_ROOT = os.environ.get("B234_GIT_ROOT", str(ROOT))
sys.path.insert(0, str(COMP))
PHI1 = struct.Struct("<4sBBHIQIhhhhHH")
LOOP = socket.inet_ntoa(bytes([127, 0, 0, 1]))   # loopback, built here so no address literal sits in a record
W = 1795941950.0          # a made-up wall clock at mono 50.0 (a 10-digit epoch, as ffmpeg prints it)


def load(path, name, flag):
    keep = dict(os.environ)
    try:
        for k in list(os.environ):
            if k.startswith("PRIVYHUB_"):
                del os.environ[k]
        if flag:
            os.environ["PRIVYHUB_PRESS_TIMING"] = "1"
        spec = importlib.util.spec_from_file_location(name, str(path))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    finally:
        os.environ.clear()
        os.environ.update(keep)


_TD = tempfile.TemporaryDirectory()
HEAD_SRC = Path(_TD.name) / "nsio_head.py"
HEAD_SRC.write_text(subprocess.run(["git", "-C", GIT_ROOT, "show", "HEAD:companion/native_session_io.py"],
                                   capture_output=True, text=True, check=True).stdout)
HEAD = load(HEAD_SRC, "nsio_head", False)
NEW_OFF = load(COMP / "native_session_io.py", "nsio_off", False)
NEW_ON = load(COMP / "native_session_io.py", "nsio_on", True)
import press_timing as pt   # noqa: E402  (the module itself, for the unit tests)


def packet(seq, player=0, buttons=0, stamp=None, t_us=None):
    flags = 0 if stamp is None else (0x8000 | (stamp & 0x7FFF))
    return PHI1.pack(b"PHI1", 1, player, flags, seq, t_us if t_us is not None else 123456789, buttons, 1, -2, 3, -4, 5, 6)


def drive(mod, packets, frames=()):
    """The real _receive_loop over loopback; returns (applied reports, bad packets, datagrams back to the client)."""
    with tempfile.TemporaryDirectory() as d:
        b = mod.NativeControllerBridge(Path(d))
        hub = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        hub.bind((LOOP, 0))
        hub.settimeout(0.05)
        b._socket, b._client_ip = hub, LOOP
        applied = []
        b._apply_report = lambda **kw: applied.append(tuple(sorted(kw.items())))
        b._neutralize = lambda *a, **k: None
        b._running.set()
        th = threading.Thread(target=b._receive_loop, daemon=True)
        th.start()
        cli = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        cli.connect(hub.getsockname())
        cli.settimeout(0.2)
        for p in packets:
            cli.send(p)
            time.sleep(0.002)
        time.sleep(0.15)
        timing = getattr(mod, "_press_timing", None)
        if timing is not None:
            timing._log_path = Path(d) / "press_timing.jsonl"
            timing._video_log = Path(d) / "none.log"
            for i, ts in enumerate(frames):
                timing.on_frame_packet(ts, 0x1234, time.monotonic())
        back = []
        try:
            while True:
                back.append(cli.recv(256))
        except socket.timeout:
            pass
        b._running.clear()
        th.join(2)
        hub.close()
        cli.close()
        return applied, b._bad_packets, back


class Absent(unittest.TestCase):
    def test_not_imported(self):
        code = ("import sys; sys.path.insert(0, %r); import native_session_io, native_fec_relay; "
                "print(native_session_io._press_timing, native_fec_relay._press_timing, 'press_timing' in sys.modules)"
                % str(COMP))
        env = {k: v for k, v in os.environ.items() if not k.startswith("PRIVYHUB_")}
        out = subprocess.run([sys.executable, "-B", "-c", code], env=env, capture_output=True, text=True, cwd=str(COMP)).stdout
        self.assertEqual(out.strip(), "None None False")

    def test_new_off_is_heads_loop(self):
        pk = [packet(i, buttons=i % 3) for i in range(30)]
        self.assertEqual(drive(NEW_OFF, pk), drive(HEAD, pk))


class Pairings(unittest.TestCase):
    OLD_APP = [packet(i, buttons=(i // 5) % 2) for i in range(40)]
    NEW_APP = [packet(i, buttons=(i // 5) % 2, stamp=1 + i // 5, t_us=1_000_000 + 5000 * (i // 5)) for i in range(40)]

    def setUp(self):
        self.reference = drive(HEAD, self.OLD_APP)[0]
        self.assertEqual(len(self.reference), 40)

    def test_old_app_old_hub(self):
        applied, bad, back = drive(HEAD, self.OLD_APP)
        self.assertEqual((applied, bad, back), (self.reference, 0, []))

    def test_old_app_new_hub_flag_on(self):
        applied, bad, back = drive(NEW_ON, self.OLD_APP, frames=[1000, 2500, 4000])
        self.assertEqual((applied, bad, back), (self.reference, 0, []))   # no stamp seen: no tag, ever

    def test_new_app_old_hub(self):
        applied, bad, back = drive(HEAD, self.NEW_APP)
        self.assertEqual((applied, bad, back), (self.reference, 0, []))   # the stamp rides in fields it never read

    def test_new_app_new_hub_flag_off(self):
        applied, bad, back = drive(NEW_OFF, self.NEW_APP)
        self.assertEqual((applied, bad, back), (self.reference, 0, []))

    def test_new_app_new_hub_flag_on(self):
        applied, bad, back = drive(NEW_ON, self.NEW_APP, frames=[1000, 2500, 4000])
        self.assertEqual((applied, bad), (self.reference, 0))
        self.assertEqual(len(back), 1)                     # one newly covered sequence, one tag
        tag = pt.decode_tag(back[0])
        self.assertEqual(tag["seq"], 8)                    # the newest stamped sequence applied
        self.assertEqual(tag["flags"], pt.BOUND_BY_FORWARD)   # no start line in the made-up encoder log
        self.assertGreater(tag["apply_us"], 0)
        self.assertGreaterEqual(tag["apply_us"], tag["recv_us"])


class Unit(unittest.TestCase):
    def test_stamp_and_tag(self):
        self.assertIsNone(pt.stamp_of(0))
        self.assertEqual(pt.stamp_of(0x8000 | 77), 77)
        b = pt.encode_tag(0xFFFFFFFF, 0x7FFF, 1, 2, 3, 4, 5, 6)
        self.assertEqual(len(b), 56)
        self.assertEqual(pt.decode_tag(b), {"rtp_timestamp": 0xFFFFFFFF, "seq": 0x7FFF, "flags": 1, "recv_us": 2,
                                            "apply_us": 3, "cap_us": 4, "fwd_us": 5, "sent_us": 6})
        self.assertIsNone(pt.decode_tag(b[:-1]))
        self.assertIsNone(pt.decode_tag(b"PHX1" + b[4:]))

    def _timing(self, d, start=None):
        log = Path(d) / "video.log"
        log.write_bytes(b"Input #0, x11grab, from ':0':\n  Duration: N/A, start: 1795940000.000000, bitrate: 1 kb/s\n"
                        b"Output #0, rtp, to 'x':\n  Duration: N/A, start: 0.000000\n")   # an output's start is not the capture's
        clock = {"mono": 50.0, "wall": W}
        t = pt.PressTiming(video_log=log, log_path=Path(d) / "pt.jsonl", mono=lambda: clock["mono"], wall=lambda: clock["wall"])
        if start is not None:
            with open(log, "ab") as fh:
                fh.write(b"Input #0, x11grab, from ':0':\n  Duration: N/A, start: %.6f, bitrate: 1 kb/s\n" % start)
        return t, clock

    def test_covered_by_capture(self):
        with tempfile.TemporaryDirectory() as d:
            # the run's first frame captured at wall W - 0.100 = mono 49.900 (wall - mono = W - 50)
            t, clock = self._timing(d, start=W - 0.100)
            sent = []

            class Sock:
                def sendto(self, b, a):
                    sent.append(b)
            t.on_controller(0x8000 | 1, 0, 49.940, Sock(), ("c", 1))
            t.on_applied(1, 49.945)                      # applied 45 ms after the first capture
            t.on_controller(0x8000 | 2, 0, 49.960, Sock(), ("c", 1))
            t.on_applied(2, 49.965)
            # frames every 1500 ticks (16.7 ms); forwarded 20 ms after capture
            for n in range(8):
                cap = 49.900 + n / 60
                t.on_frame_packet(9000 + 1500 * n, 7, cap + 0.020)
            tags = [pt.decode_tag(b) for b in sent]
            self.assertEqual([x["seq"] for x in tags], [1, 2])
            for x in tags:
                self.assertEqual(x["flags"], pt.CAPTURE_KNOWN)
                self.assertGreaterEqual(x["cap_us"], x["apply_us"])     # captured after the apply
                self.assertAlmostEqual((x["fwd_us"] - x["cap_us"]) / 1000, 20, delta=1)
            # seq 1 applied at 49.945: the first frame captured after it is n=3 (49.950)
            self.assertAlmostEqual(tags[0]["cap_us"] / 1e6, 49.950, delta=0.001)

    def test_new_run_reanchors_and_without_start_bounds_by_forward(self):
        with tempfile.TemporaryDirectory() as d:
            t, clock = self._timing(d)                  # only the old run's start line: not known
            sent = []

            class Sock:
                def sendto(self, b, a):
                    sent.append(b)
            t.on_controller(0x8000 | 5, 0, 49.0, Sock(), ("c", 1))
            t.on_applied(5, 49.001)
            t.on_frame_packet(100, 1, 49.010)
            self.assertEqual(pt.decode_tag(sent[-1])["flags"], pt.BOUND_BY_FORWARD)
            self.assertEqual(t.counters["runs_anchored"], 0)
            with open(Path(d) / "video.log", "ab") as fh:     # a new run (a new SSRC) and its start line
                fh.write(b"  Duration: N/A, start: %.6f, bitrate: 1 kb/s\n" % (W - 1.0))
            t.on_controller(0x8000 | 6, 0, 49.02, Sock(), ("c", 1))
            t.on_applied(6, 49.021)
            t.on_frame_packet(5000, 2, 49.060)               # captured at wall W - 1 = mono 49.000: before the apply
            t.on_frame_packet(6500, 2, 49.077)               # captured 49.0167: still before apply 49.021
            t.on_frame_packet(8000, 2, 49.094)               # captured 49.0333: after it
            self.assertEqual(t.counters["runs_anchored"], 1)
            last = pt.decode_tag(sent[-1])
            self.assertEqual((last["seq"], last["flags"]), (6, pt.CAPTURE_KNOWN))
            self.assertEqual(last["rtp_timestamp"], 8000)

    def test_no_stamp_no_reply(self):
        with tempfile.TemporaryDirectory() as d:
            t, _ = self._timing(d)
            self.assertIsNone(t.on_controller(0, 0, 1.0, None, None))
            self.assertIsNone(t.on_frame_packet(1, 1, 1.0))
            self.assertEqual(t.counters["tags_sent"], 0)

    def test_hooks_guarded(self):
        for f in ("native_session_io.py", "native_fec_relay.py"):
            lines = (COMP / f).read_text().splitlines()
            uses = [i for i, l in enumerate(lines) if "_press_timing." in l and "import" not in l and "_press_timing_mod" not in l]
            self.assertTrue(uses, f)
            for i in uses:
                near = lines[i - 1] + lines[i] + lines[i + 1]
                self.assertTrue("_press_timing is not None" in near or "_pt_seq is not None" in near, (f, lines[i]))


if __name__ == "__main__":
    unittest.main()
