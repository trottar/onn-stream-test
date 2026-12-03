#!/usr/bin/env python3
"""B318 (queue CQ): a returning client gets a fresh picture inside a held pause (`PRIVYHUB_RETURN_KEYFRAME=1`).

    python3 -m unittest discover -s tests/b318_return_keyframe -v

The real recovery (its log in a scratch folder), fake pause / resume / encoder callbacks, made-up clocks.
"""

from __future__ import annotations

import ast
import json
import struct
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import return_keyframe as rk  # noqa: E402
from games import link_drop_recovery as ldr  # noqa: E402

PHK1 = struct.pack("<4sBBHIqI", b"PHK1", 1, 0, 0, 7, 100, 0)


class FakeController:
    def __init__(self, prev=None):
        self._keyframe_request = prev

    def set_keyframe_request(self, r):
        self._keyframe_request = r


class Rig:
    def __init__(self, stream_active=True):
        self.tmp = tempfile.TemporaryDirectory()
        self.calls: list[str] = []
        self.active = stream_active
        self.rec = ldr.LinkDropRecovery(
            Path(self.tmp.name),
            pause_game=lambda: self.calls.append("pause"),
            resume_game=lambda: self.calls.append("resume"),
            save_recovery_state=lambda: {},
            restart_encoder=lambda: self.calls.append("restart") or {},
            full_start_encoder=lambda: self.calls.append("full_start") or {},
            stream_active=lambda: self.active,
            end_session=lambda: None,
            client_packet_age_ms=lambda: 20.0,
            recovery_save_detail=lambda: {},
        )

    def pause(self, since=100.0):
        with self.rec._lock:
            self.rec._state = ldr.STATE_PAUSED_RECOVERING
            self.rec._state_since = since

    def rows(self, event=None):
        p = self.rec.log_path()
        if not p.exists():
            return []
        out = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
        return [r for r in out if event is None or r["event"] == event]

    def close(self):
        self.tmp.cleanup()


def hb(age, rendered=0):
    return {"last_output_age_ms": age, "rendered_frames": rendered}


class Absent(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(rk.parse(None), (False, None))
        self.assertEqual(rk.parse(""), (False, None))
        self.assertEqual(rk.parse("1"), (True, None))
        self.assertFalse(rk.parse("yes")[0])

    def test_absent_wires_nothing(self):
        r = Rig()
        c = FakeController()
        self.assertIsNone(rk.wire(r.rec, c, {}))
        self.assertIsNone(r.rec._return_keyframe)
        self.assertIsNone(c._keyframe_request)
        self.assertEqual(r.rows(), [])          # not even a config row
        r.close()

    def test_absent_a_returning_client_gets_no_restart(self):
        # today: the recovery's own restart needs ages >= 1000 and rising; -1 never fires it (12-03's case)
        r = Rig()
        r.pause(since=time.monotonic() - 10.0)
        with r.rec._lock:
            r.rec._client_present_since = time.monotonic() - 10.0
        r.rec.note_heartbeat(hb(-1))
        r.rec.note_heartbeat(hb(-1))
        r.rec._tick()
        self.assertNotIn("restart", r.calls)
        self.assertEqual(r.rows("return_keyframe"), [])
        r.close()

    def test_plugin_imports_only_with_the_flag(self):
        src = (ROOT / "companion" / "plugins" / "games.py").read_text()
        tree = ast.parse(src)
        found = False
        for node in tree.body:
            if isinstance(node, ast.If) and "PRIVYHUB_RETURN_KEYFRAME" in ast.unparse(node.test):
                found = any(isinstance(n, ast.Import) and n.names[0].name == "return_keyframe" for n in node.body)
        self.assertTrue(found)


class On(unittest.TestCase):
    def setUp(self):
        self.r = Rig()
        self.c = FakeController()
        self.k = rk.wire(self.r.rec, self.c, {"PRIVYHUB_RETURN_KEYFRAME": "1"})

    def tearDown(self):
        self.r.close()

    def test_wired(self):
        self.assertIs(self.r.rec._return_keyframe, self.k)
        self.assertIs(self.c._keyframe_request, self.k)
        self.assertEqual(self.r.rows("return_keyframe_config")[0]["ignored"], False)

    def test_heartbeat_wake(self):
        self.r.pause(since=100.0)
        self.k.note_heartbeat(hb(-1), 101.0)
        self.assertTrue(self.k.tick(self.r.rec, 101.2, 20.0))
        self.assertEqual(self.r.calls, ["restart"])
        row = self.r.rows("return_keyframe")[0]
        self.assertEqual((row["wake"], row["attempt"], row["method"]), ("heartbeat", 1, "restart"))
        self.assertEqual(row["wake_to_restart_ms"], 200)
        self.assertNotIn("resume", self.r.calls)      # the game stays paused

    def test_request_wake_and_passed_on(self):
        class Prev:
            got = 0

            def on_datagram(self, d, n):
                Prev.got += 1
                return True
        c = FakeController(Prev())
        k = rk.wire(self.r.rec, c, {"PRIVYHUB_RETURN_KEYFRAME": "1"})
        self.assertFalse(k.on_datagram(b"x" * 24, 1.0))
        self.r.pause(since=100.0)
        self.assertTrue(k.on_datagram(PHK1, 101.0))
        self.assertEqual(Prev.got, 1)
        self.assertTrue(k.tick(self.r.rec, 101.25, 20.0))
        self.assertEqual(self.r.rows("return_keyframe")[-1]["wake"], "request")

    def test_packets_back_wake(self):
        self.r.pause(since=100.0)
        self.assertFalse(self.k.tick(self.r.rec, 100.5, 1500.0))   # away
        self.assertFalse(self.k.tick(self.r.rec, 101.0, 3000.0))
        self.assertTrue(self.k.tick(self.r.rec, 101.25, 30.0))     # back
        self.assertEqual(self.r.rows("return_keyframe")[0]["wake"], "packets_back")

    def test_no_wake_no_restart(self):
        self.r.pause(since=100.0)
        for i in range(40):
            self.assertFalse(self.k.tick(self.r.rec, 100.0 + i * 0.25, 20.0))
        self.assertEqual(self.r.calls, [])

    def test_retry_spacing_and_bound(self):
        self.r.pause(since=100.0)
        self.k.note_heartbeat(hb(-1), 100.5)
        t, made = 100.5, []
        while t < 130.0:
            if self.k.tick(self.r.rec, t, 20.0):
                made.append(round(t, 2))
            self.k.note_heartbeat(hb(-1), t)            # still nothing shown
            t += 0.25
        self.assertEqual(len(made), rk.MAX_TRIES)
        gaps = [b - a for a, b in zip(made, made[1:])]
        self.assertTrue(all(g >= rk.RETRY_S for g in gaps), gaps)
        rows = self.r.rows("return_keyframe")
        self.assertEqual([r["attempt"] for r in rows], [1, 2, 3, 4])
        self.assertEqual([r["wake"] for r in rows], ["heartbeat", "retry", "retry", "retry"])

    def test_retry_stops_when_the_picture_is_back(self):
        self.r.pause(since=100.0)
        self.k.note_heartbeat(hb(-1), 100.5)
        self.assertTrue(self.k.tick(self.r.rec, 100.5, 20.0))
        self.k.note_heartbeat(hb(16, rendered=40), 101.5)            # the picture after the restart
        for i in range(30):
            self.assertFalse(self.k.tick(self.r.rec, 101.5 + i * 0.25, 20.0))
        self.assertEqual(self.r.calls, ["restart"])

    def test_nothing_for_a_client_showing_pictures(self):
        self.r.pause(since=100.0)
        self.k.note_heartbeat(hb(12, rendered=500), 100.6)
        self.k.on_datagram(PHK1, 100.7)                  # a request from a client that shows pictures
        for i in range(20):
            self.assertFalse(self.k.tick(self.r.rec, 100.75 + i * 0.25, 20.0))
        self.assertEqual(self.r.calls, [])

    def test_nothing_outside_a_held_pause(self):
        with self.r.rec._lock:
            self.r.rec._state = ldr.STATE_PLAYING
        self.k.note_heartbeat(hb(-1), 100.5)
        self.k.on_datagram(PHK1, 100.6)
        for i in range(20):
            self.assertFalse(self.k.tick(self.r.rec, 100.75 + i * 0.25, 20.0))
        with self.r.rec._lock:
            self.r.rec._state = ldr.STATE_PAUSED_SAVED
        self.assertFalse(self.k.tick(self.r.rec, 106.0, 20.0))
        self.assertEqual(self.r.calls, [])

    def test_a_wake_before_the_pause_does_not_count(self):
        self.k.note_heartbeat(hb(-1), 99.0)          # the stream's own start, before any pause
        self.r.pause(since=100.0)
        self.assertFalse(self.k.tick(self.r.rec, 100.25, 20.0))
        self.assertEqual(self.r.calls, [])

    def test_a_new_pause_resets_the_tries(self):
        self.r.pause(since=100.0)
        self.k.note_heartbeat(hb(-1), 100.5)
        self.assertTrue(self.k.tick(self.r.rec, 100.5, 20.0))
        self.r.pause(since=200.0)
        self.k.note_heartbeat(hb(-1), 200.5)
        self.assertTrue(self.k.tick(self.r.rec, 200.5, 20.0))
        self.assertEqual([r["attempt"] for r in self.r.rows("return_keyframe")], [1, 1])

    def test_full_start_without_an_encoder(self):
        self.r.active = False
        self.r.pause(since=100.0)
        self.k.note_heartbeat(hb(-1), 100.5)
        self.assertTrue(self.k.tick(self.r.rec, 100.5, 20.0))
        self.assertEqual(self.r.calls, ["full_start"])

    def test_through_the_recovery_hooks(self):
        # the real hooks: note_heartbeat feeds it, _tick runs it before v2 / the stall owner
        r = self.r
        r.pause(since=time.monotonic() - 1.0)
        r.rec.note_heartbeat(hb(-1))
        r.rec._tick()
        self.assertEqual(r.calls, ["restart"])
        self.assertEqual(r.rec._restarts, 1)

    def test_a_failed_restart_is_a_row(self):
        def boom():
            raise RuntimeError("no encoder")
        self.r.rec._restart_encoder = boom
        self.r.pause(since=100.0)
        self.k.note_heartbeat(hb(-1), 100.5)
        self.assertTrue(self.k.tick(self.r.rec, 100.5, 20.0))
        self.assertIn("no encoder", self.r.rows("return_keyframe")[0]["restart_error"])


if __name__ == "__main__":
    unittest.main()
