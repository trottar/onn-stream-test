#!/usr/bin/env python3
"""B275: under PRIVYHUB_DSCP=1 the stream's packets are marked for the Wi-Fi's queues on the direct path: video DSCP 40
on the relay's send socket, audio 48 on the audio sender's, the pad channel's frame tags 40; the overlay is left as
today. Flag absent = HEAD byte for byte (nothing imported; the relay's forwarded bytes and rows equal HEAD's, from git
archive) and every datagram leaves with TOS 0. On: the same payload bytes, the mark read back from the socket and seen
on the received datagrams. Temp folders removed by the harness.

    python3 -m unittest discover -s tests/b275_dscp -v
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))
import dscp_mark as dm  # noqa: E402

HEAD = "0a90f614"       # the hub before B275 (pinned, not HEAD of a later tree)
LOOP = socket.inet_ntoa(bytes([127, 0, 0, 1]))
OVERLAY = socket.inet_ntoa(bytes([100, 64, 0, 9]))   # inside the overlay's address block (made up), built here


def head_companion(dest):
    tar = Path(dest) / "head.tar"
    with open(tar, "wb") as fh:
        subprocess.run(["git", "-C", str(ROOT), "archive", HEAD, "companion"], stdout=fh, check=True)
    with tarfile.open(tar) as t:
        t.extractall(dest, filter="data")
    return Path(dest) / "companion"


def env_with(flag):
    env = {k: v for k, v in os.environ.items() if not k.startswith("PRIVYHUB_")}
    if flag:
        env["PRIVYHUB_DSCP"] = "1"
    return env


class Unit(unittest.TestCase):
    def setUp(self):
        dm.clear()

    def test_ipv4_marked_and_read_back(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            rec = dm.mark(s, dm.VIDEO, "video", LOOP)
            self.assertEqual((rec["asked"], rec["read_back"], rec["applied"], rec["family"]), (40, 40, True, "ipv4"))
            self.assertEqual(s.getsockopt(socket.IPPROTO_IP, socket.IP_TOS), 160)
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            rec = dm.mark(s, dm.AUDIO, "audio", LOOP)
            self.assertEqual((rec["read_back"], s.getsockopt(socket.IPPROTO_IP, socket.IP_TOS)), (48, 192))
        st = dm.status()["dscp"]
        self.assertEqual(st["flag"], 1)
        self.assertEqual((st["video"]["read_back"], st["audio"]["read_back"]), (40, 48))
        dm.clear()
        self.assertEqual(dm.status(), {"dscp": {"flag": 1}})

    def test_ipv6_by_traffic_class(self):
        try:
            s = socket.socket(socket.AF_INET6, socket.SOCK_DGRAM)
        except OSError:
            self.skipTest("no IPv6 sockets here")
        with s:
            rec = dm.mark(s, dm.VIDEO, "video", socket.inet_ntop(socket.AF_INET6, bytes(15) + bytes([1])))
            self.assertEqual((rec["family"], rec["read_back"], rec["applied"]), ("ipv6", 40, True))
            self.assertEqual(s.getsockopt(socket.IPPROTO_IPV6, socket.IPV6_TCLASS), 160)

    def test_overlay_left_as_today(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            rec = dm.mark(s, dm.VIDEO, "video", OVERLAY)
            self.assertEqual((rec["applied"], rec["why"]), (False, "overlay path: not marked"))
            self.assertEqual(s.getsockopt(socket.IPPROTO_IP, socket.IP_TOS), 0)

    def test_never_raises(self):
        class Refuses:
            family = socket.AF_INET

            def setsockopt(self, *a):
                raise PermissionError("no")
        rec = dm.apply(Refuses(), 40)
        self.assertEqual((rec["applied"], rec["why"]), (False, "error: PermissionError"))
        self.assertEqual(dm.apply(object(), 40)["why"], "not an IP socket")

    def test_flag_parse(self):
        self.assertTrue(dm.enabled({"PRIVYHUB_DSCP": "1"}))
        for v in (None, "", "0", "yes", "40"):
            self.assertFalse(dm.enabled({} if v is None else {"PRIVYHUB_DSCP": v}))


IMPORTS = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import native_fec_relay, audio_codec, native_session_io
print(json.dumps({"loaded": "dscp_mark" in sys.modules,
                  "relay": native_fec_relay._dscp is not None, "audio": audio_codec._dscp is not None,
                  "io": native_session_io._dscp is not None}))
'''

RELAY_PROBE = r'''
import json, socket, sys, time
sys.path.insert(0, sys.argv[1])
import native_fec_relay as r
LOOP = socket.inet_ntoa(bytes([127, 0, 0, 1]))
rx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); rx.bind((LOOP, 0)); rx.settimeout(2)
rx.setsockopt(socket.IPPROTO_IP, socket.IP_RECVTOS, 1)
probe = socket.socket(); probe.bind((LOOP, 0)); free = probe.getsockname()[1]; probe.close()
rel = r.NativeVideoFecRelay(local_port=free)
rel.frame_size_log = None
rel.start(LOOP, rx.getsockname()[1])
got, tos = [], []
ts = 1000
for f in range(8):
    for k in range(3):
        hdr = bytes([0x80, (0x80 if k == 2 else 0) | 96]) + (f * 3 + k).to_bytes(2, "big") + ts.to_bytes(4, "big") + (77).to_bytes(4, "big")
        rel._handle_rtp(hdr + bytes([0x41]) + bytes([f, k]) * 100)
    ts += 1500
    time.sleep(0.004)
rel._roll_frame_bucket_locked()
try:
    while True:
        data, anc, _f, _a = rx.recvmsg(65535, socket.CMSG_SPACE(4))
        got.append(data.hex())
        tos.append([c[2][0] for c in anc if c[0] == socket.IPPROTO_IP and c[1] == socket.IP_TOS])
except OSError:
    pass
status = rel.frame_size_status()
mark = r._dscp.status() if getattr(r, "_dscp", None) is not None else None
rel.stop()
rows = [{k: v for k, v in b.items() if not k.endswith("_at_utc") and k != "t"} for b in status["buckets"]]
print(json.dumps({"sent": got, "tos": tos, "rows": rows, "mark": mark}, sort_keys=True))
'''

PAD_PROBE = r'''
import json, socket, sys, tempfile
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import native_session_io as io
LOOP = socket.inet_ntoa(bytes([127, 0, 0, 1]))
probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); probe.bind((LOOP, 0)); free = probe.getsockname()[1]; probe.close()
with tempfile.TemporaryDirectory() as d:
    b = io.NativeControllerBridge(Path(d))
    b._create_gamepads = lambda *a, **k: [object()] * b.MAX_PLAYERS
    b._dispose_gamepads = lambda *a, **k: None
    b._neutralize = lambda *a, **k: None
    b.start(sys.argv[2], free)
    tos = b._socket.getsockopt(socket.IPPROTO_IP, socket.IP_TOS)
    b.ensure_started(sys.argv[2], free)            # the kept socket: its mark recorded again
    mark = None
    if io._dscp is not None:
        mark = io._dscp.status()
    b._running.clear()
    try:
        b._socket.close()
    except OSError:
        pass
print(json.dumps({"tos": tos, "mark": mark}))
'''


def merge_rows(rows):
    """The 1-s rows summed (as B262's test): where a second splits differs between runs; the per-row maxima and means
    with it."""
    out = {}
    for r in rows:
        for k, v in r.items():
            if k.startswith(("max_", "mean_")):
                continue
            if isinstance(v, list):
                out[k] = [a + b for a, b in zip(out.get(k, [0] * len(v)), v)]
            elif isinstance(v, int) and not isinstance(v, bool):
                out[k] = out.get(k, 0) + v
    return out


def run(code, comp, flag, *args):
    out = subprocess.run([sys.executable, "-B", "-c", code, str(comp), *args], capture_output=True, text=True,
                         env=env_with(flag), timeout=60)
    if out.returncode != 0:
        raise AssertionError(out.stderr[-2000:])
    return json.loads(out.stdout.strip().splitlines()[-1])


class Hub(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.old = head_companion(cls.tmp.name)
        cls.new = ROOT / "companion"

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_absent_imports_nothing(self):
        self.assertEqual(run(IMPORTS, self.new, False),
                         {"loaded": False, "relay": False, "audio": False, "io": False})
        self.assertEqual(run(IMPORTS, self.new, True),
                         {"loaded": True, "relay": True, "audio": True, "io": True})

    def test_relay_absent_is_heads_on_marks_the_same_bytes(self):
        head = run(RELAY_PROBE, self.old, False)
        off = run(RELAY_PROBE, self.new, False)
        on = run(RELAY_PROBE, self.new, True)
        self.assertEqual(len(head["sent"]), 8 * 3 + 8)
        self.assertEqual(off["sent"], head["sent"])                     # absent: the same bytes
        self.assertEqual(merge_rows(off["rows"]), merge_rows(head["rows"]))   # and the same rows
        self.assertIsNone(off["mark"])
        self.assertEqual({t for x in off["tos"] for t in x}, {0})       # today: TOS 0 on the wire
        self.assertEqual(on["sent"], head["sent"])                      # on: the same payload bytes
        self.assertEqual(merge_rows(on["rows"]), merge_rows(head["rows"]))
        self.assertEqual({t for x in on["tos"] for t in x}, {160})      # DSCP 40 on every datagram
        v = on["mark"]["dscp"]["video"]
        self.assertEqual((v["asked"], v["read_back"], v["applied"], v["family"]), (40, 40, True, "ipv4"))

    def test_pad_channel_marked_direct_not_overlay(self):
        off = run(PAD_PROBE, self.new, False, LOOP)
        self.assertEqual((off["tos"], off["mark"]), (0, None))
        on = run(PAD_PROBE, self.new, True, LOOP)
        self.assertEqual(on["tos"], 160)
        self.assertEqual(on["mark"]["dscp"]["pad"]["read_back"], 40)
        ov = run(PAD_PROBE, self.new, True, OVERLAY)
        self.assertEqual(ov["tos"], 0)
        self.assertEqual(ov["mark"]["dscp"]["pad"]["why"], "overlay path: not marked")

    def test_start_row_and_report_hub_side(self):
        old_res, old_host, old_rows = games_run(self.old, False, LOOP)
        res, host, rows = games_run(self.new, False, LOOP)
        self.assertTrue(res["ok"] and old_res["ok"])
        self.assertEqual((res["tos"], old_res["tos"]), (0, 0))
        self.assertEqual(host, old_host)                                # absent: no key
        self.assertNotIn("dscp", host)
        self.assertEqual(rows, old_rows)                                # absent: the same recovery rows
        res, host, rows = games_run(self.new, True, LOOP)
        self.assertEqual(res["tos"], 160)
        row = [r for r in rows if r.get("event") == "dscp"]
        self.assertEqual(len(row), 1)
        self.assertEqual((row[0]["flag"], row[0]["video"]["asked"], row[0]["video"]["read_back"]), (1, 40, 40))
        self.assertNotIn(LOOP, json.dumps(row[0]))                       # never the address
        self.assertEqual(host["dscp"]["video"]["read_back"], 40)
        self.assertEqual([r.get("event") for r in rows if r.get("event") != "dscp"],
                         [r.get("event") for r in old_rows])             # on: the one row added
        _res, host_o, rows_o = games_run(self.new, True, OVERLAY)
        self.assertEqual(host_o["dscp"]["video"]["why"], "overlay path: not marked")


GAMES_PROBE = Path(__file__).resolve().parent / "games_probe.py"


def strip(r):
    return {k: v for k, v in r.items() if k not in ("at_utc",)}


def games_run(comp, flag, client):
    with tempfile.TemporaryDirectory() as root:
        out = subprocess.run([sys.executable, "-B", str(GAMES_PROBE), str(comp), root, client], capture_output=True,
                             text=True, env=env_with(flag), timeout=60)
        if out.returncode != 0:
            raise AssertionError(out.stderr[-2000:])
        lines = [json.loads(l) for l in out.stdout.splitlines() if l.startswith("{")]   # the writer prints a note
        return lines[0], lines[1]["host"], [strip(r) for r in lines[2:]]


if __name__ == "__main__":
    unittest.main()
