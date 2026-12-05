#!/usr/bin/env python3
"""B360 / B361 (queue DA): the first device told at once (PRIVYHUB_SWITCH_SAVE_ASIDE) and the join's own second
(PRIVYHUB_SWITCH_ONE_CALL). Rows replayed from the 12-05 fast proof (evidence/SWITCH_FAST_PROOF_2026-12-05.md 7).

    python3 -m unittest discover -s tests/b359_switch_three_seconds -v

B357's rig (the real games plugin, broker and switch). The controller's re-aim on the real `NativeControllerBridge`
with its four pads stood in (no /dev/uinput here). Devices and addresses made up (documentation range).
"""

from __future__ import annotations

import importlib.util
import socket
import sys
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import native_session_io  # noqa: E402
import switch  # noqa: E402

_spec = importlib.util.spec_from_file_location("b357_rig_b360", ROOT / "tests/b357_switch_fast/test_fast.py")
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

TAB, PHONE, G1 = F.TAB, F.PHONE, F.G1
ASIDE, ONE, ALL = F.ASIDE, F.ONE, F.ALL


def tearDownModule():
    F.tearDownModule()


def steps(r):
    return [x["step"] for x in r.rows("switch")]


class SlowStop:
    """The first device's stream stop, held until the test lets it end (the proof's 2.6-2.8-s stop)."""

    def __init__(self, stream):
        self.stream = stream
        self.release = threading.Event()
        self.started = threading.Event()
        self.calls: list[dict] = []

    def __call__(self, fast=False):
        self.calls.append({"fast": fast})
        self.started.set()
        self.release.wait(5)
        self.stream.active = False
        return {"active": False}


class NoticeFirst(unittest.TestCase):
    def test_proof_row_7_the_notice_is_read_while_the_stop_still_runs(self):
        r = F.rig(ASIDE)
        stop = SlowStop(r.p._native_stream)
        r.p._native_stream.stop = stop
        box = {}
        t = threading.Thread(target=lambda: box.update(out=r.post(TAB, "cast-switch")))
        t.start()
        self.assertTrue(stop.started.wait(2))
        # the switch's call is still inside the stop: the first device reads its notice now (the lock not held)
        note = r.post(PHONE, "cast-status")["notice"]
        self.assertEqual((note["kind"], note["text"]), ("moved", "Moved to Tablet"))
        self.assertTrue(r.emu.paused)                         # the pause came before the stop
        self.assertTrue(t.is_alive())
        stop.release.set()
        t.join(3)
        self.assertTrue(box["out"]["ok"])
        self.assertEqual(stop.calls, [{"fast": True}])        # B153's kill at once, not SIGTERM and a 2-s wait
        rows = r.rows("switch")
        self.assertEqual([x["step"] for x in rows][:2], ["switch_started", "switch_paused"])
        self.assertEqual(rows[0]["told"], "first")
        self.assertLess(rows[0]["told_ms"], 300)              # the budget: the first device told inside 0.3 s
        paused = rows[1]
        for k in ("ended_ms", "pause_ms", "stop_ms"):
            self.assertIn(k, paused)
        self.assertEqual(paused["stream"], "stopped_fast")
        self.assertGreaterEqual(paused["ms"], paused["stop_ms"])

    def test_a_failed_pause_gives_the_game_back_with_words(self):
        r = F.rig(ASIDE)

        def bad_pause():
            raise RuntimeError("the emulator did not answer")

        r.p._emulator.pause = bad_pause
        out = r.post(TAB, "cast-switch")
        self.assertFalse(out["ok"])
        self.assertEqual(out["refused"], "pause_failed")
        self.assertIn("still on Phone", out["text"])
        note = r.post(PHONE, "cast-status")["notice"]
        self.assertEqual(note["kind"], "move_failed")
        self.assertTrue(note["resume"])
        self.assertTrue(r.get(PHONE, "status")["cast"]["owned_here"])
        self.assertFalse(r.emu.recovery)                      # no save began
        # nothing left open: the next switch is not "busy" (the pause still fails here, so it says so again)
        self.assertEqual(r.post(TV_OR(r), "cast-switch")["refused"], "pause_failed")

    def test_never_a_resume_before_the_save_still_holds(self):
        slow = F.SlowSave(None)
        r = F.rig(ASIDE, slow)
        slow.emu = r.emu
        r.post(TAB, "cast-switch")
        r.launch(TAB, G1)
        box = {}
        t = threading.Thread(target=lambda: box.update(rd=r.ready(TAB)))
        t.start()
        time.sleep(0.15)
        self.assertNotIn("resumed", slow.order)
        slow.release.set()
        t.join(3)
        self.assertEqual(slow.order, ["save_started", "save_ended", "resumed"])

    def test_absent_todays_order(self):
        r = F.rig({})
        stops = []
        r.p._native_stream.stop = lambda fast=False: (stops.append(fast), {"active": False})[1]
        r.post(TAB, "cast-switch")
        self.assertEqual(stops, [False])                      # today's stop (pause_keep_and_stop), not the fast one
        self.assertEqual(steps(r), ["switch_started"])
        self.assertNotIn("told", r.rows("switch")[0])


def TV_OR(r):
    r.poll(F.TV)
    return F.TV


class JoinParts(unittest.TestCase):
    def test_the_one_calls_join_reaims_the_pads_and_times_each_part(self):
        r = F.rig(ALL)
        seen = []

        def reaim(ip):
            seen.append(ip)
            return {"reaimed": True}

        r.p._native_stream.reaim_game_controller = reaim
        out = r.post(TAB, "cast-switch")
        self.assertTrue(out["join"]["cast_joined"])
        self.assertEqual(len(seen), 1)
        row = [x for x in r.rows("switch") if x["step"] == "switch_one_call"][0]
        self.assertEqual(row["pads"], "reaimed")
        for k in ("status_ms", "pads_ms", "pause_ms", "answer_ms", "status_from"):
            self.assertIn(k, row)

    def test_a_launch_join_is_todays(self):
        r = F.rig({})
        calls = []
        r.p._native_stream.reaim_game_controller = lambda ip: calls.append(("reaim", ip))
        real = r.p._native_stream.ensure_game_controller
        r.p._native_stream.ensure_game_controller = lambda ip: (calls.append(("ensure", ip)), real(ip))[1]
        r.post(TAB, "cast-switch")
        r.launch(TAB, G1)
        self.assertEqual([c[0] for c in calls], ["ensure"])


class _Pad:
    def __init__(self):
        self.closed = False
        self.writes = 0

    def close(self):
        self.closed = True


class ControllerReaim(unittest.TestCase):
    """The real bridge's `reaim`: the same four pads and socket, the new device's packets accepted, no wait."""

    def setUp(self):
        self.b = native_session_io.NativeControllerBridge(ROOT)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.bind(("127.0.0.1", 0))
        self.port = self.sock.getsockname()[1]
        self.neutral = []
        self.b._neutralize = lambda player=None: self.neutral.append(player)

    def tearDown(self):
        self.sock.close()

    def _running(self):
        self.b._socket = self.sock
        self.b._gamepads = [_Pad() for _ in range(self.b.MAX_PLAYERS)]
        self.b._client_ip = "192.0.2.10"
        self.b._port = self.port
        self.b._running.set()

    def test_reaimed_in_place(self):
        self._running()
        pads = list(self.b._gamepads)
        t0 = time.monotonic()
        out = self.b.reaim("192.0.2.20", self.port)
        ms = (time.monotonic() - t0) * 1000
        self.assertTrue(out["reaimed"])
        self.assertLess(ms, 50)                                  # no 0.35-s sleep, no udev wait
        self.assertIs(self.b._socket, self.sock)
        self.assertEqual(self.b._gamepads, pads)
        self.assertFalse(any(p.closed for p in pads))
        self.assertEqual(self.b._client_ip, "192.0.2.20")        # the first device's packets refused from now
        self.assertEqual(self.neutral, [None])                   # the four pads neutral

    def test_not_running_or_another_port_is_todays(self):
        self.assertIsNone(self.b.reaim("192.0.2.20", self.port))
        self._running()
        self.assertIsNone(self.b.reaim("192.0.2.20", self.port + 1))
        self.assertEqual(self.b._client_ip, "192.0.2.10")


if __name__ == "__main__":
    unittest.main()
