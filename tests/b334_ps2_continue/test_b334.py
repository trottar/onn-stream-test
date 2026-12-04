#!/usr/bin/env python3
"""B334: Continue on a PS2 game -- the load waits for PCSX2 inside the start (`PRIVYHUB_CAST=1`; absent = today).

    python3 -m unittest discover -s tests/b334_ps2_continue -v

From the 12-04 sitting's rows: the launch's pause found PINE not up and stopped PCSX2 with SIGSTOP (2.2 s after the
launch); Continue's slot load 3 s later gave it PINE_LATE_S and was refused ("PCSX2 did not answer PINE"); PINE
answered ~13 s into the game's run. The real `ps2_session.Session` on a hand-driven clock; the real
`EmulatorManager._pcsx2_load_state` up to the load's first step; the real games-plugin launch (B332's rig).
"""

from __future__ import annotations

import os
import signal
import sys
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))
sys.path.insert(0, str(ROOT / "tests" / "b332_cast"))

import ps2_session as ps2  # noqa: E402
from games import emulator_manager as em  # noqa: E402

UP_AFTER_S = 13.0      # the sitting: PINE answered ~13 s into the game's run


class Fake:
    """PCSX2 as the sitting saw it: no PINE answer until it has run UP_AFTER_S (never, with None)."""

    def __init__(self, up_after: float | None = UP_AFTER_S):
        self.t = 0.0
        self.up_after = up_after
        self.ran = 0.0
        self.running = False
        self.paused = False
        self.kills: list[int] = []
        self.lines: list[str] = []

    def clock(self):
        return self.t

    def sleep(self, d):
        self.t += d
        if self.running:
            self.ran += d

    def kill(self, pid, sig):
        self.kills.append(sig)
        self.running = sig == signal.SIGCONT

    def status(self):
        if not self.running or self.up_after is None or self.ran < self.up_after:
            return None
        return ps2.PINE_PAUSED if self.paused else ps2.PINE_RUNNING


class Sess(ps2.Session):
    def _hotkey(self):
        self.fake.paused = not self.fake.paused
        return True


def session(fake: Fake) -> Sess:
    s = Sess(4242, fake.lines.append, status=fake.status, kill=fake.kill, sleep=fake.sleep, clock=fake.clock)
    s.fake = fake
    s.paused_by = "sigstop"          # the launch's pause, as start 1's log: "PS2 pause: sigstop"
    return s


class AwaitPinePause(unittest.TestCase):
    def test_ready_inside_the_bound(self):
        f = Fake()
        s = session(f)
        self.assertTrue(s.await_pine_pause())
        self.assertEqual(s.paused_by, "hotkey")
        self.assertEqual(f.kills, [signal.SIGCONT])
        self.assertTrue(f.paused)
        self.assertGreaterEqual(f.t, UP_AFTER_S)
        self.assertLess(f.t, ps2.PINE_READY_S)
        self.assertTrue(f.lines[-1].startswith("PS2 pause: hotkey after the start's wait"))

    def test_never_ready_stops_again_at_the_bound(self):
        f = Fake(up_after=None)
        s = session(f)
        self.assertFalse(s.await_pine_pause())
        self.assertEqual(s.paused_by, "sigstop")
        self.assertEqual(f.kills, [signal.SIGCONT, signal.SIGSTOP])
        self.assertGreaterEqual(f.t, ps2.PINE_READY_S)
        self.assertLess(f.t, ps2.PINE_READY_S + 1)
        self.assertEqual(f.lines[-1], "PS2 pause: sigstop; PINE not ready in 20s")

    def test_a_hotkey_pause_is_left_alone(self):
        f = Fake()
        s = session(f)
        s.paused_by = "hotkey"
        self.assertTrue(s.await_pine_pause())
        self.assertEqual(f.kills, [])

    def test_todays_one_second_refuses_as_the_sitting_saw(self):
        f = Fake()
        s = session(f)
        with self.assertRaises(ps2.PS2Error) as cm:
            s.ensure_pine_pause()
        self.assertEqual(str(cm.exception), "PCSX2 did not answer PINE, so the state message cannot be sent")
        self.assertEqual(f.kills, [signal.SIGCONT, signal.SIGSTOP])


class LoadState(unittest.TestCase):
    """`_pcsx2_load_state`'s first step: on, a stopped PCSX2 is waited for; absent, today's refusal."""

    def setUp(self):
        self.env = os.environ.get("PRIVYHUB_CAST")
        self.mod = em._ps2
        em._ps2 = ps2                    # PRIVYHUB_PS2's module, as the live hub has it

    def tearDown(self):
        em._ps2 = self.mod
        if self.env is None:
            os.environ.pop("PRIVYHUB_CAST", None)
        else:
            os.environ["PRIVYHUB_CAST"] = self.env

    def manager(self, fake):
        m = object.__new__(em.EmulatorManager)
        import threading
        m.lock = threading.RLock()
        m._refresh_process = lambda: None
        m.process = object()
        m.active_game = {"id": "x"}
        m._paused = True
        m._launch_kind = "pcsx2"
        m._normalize_save_state_slot = lambda slot: int(slot)
        m._save_state_slot_detail = lambda slot: {"exists": True}
        m._ps2 = session(fake)
        m._ps2.log_path = Path("/nonexistent/pcsx2.log")     # the ELF check reads nothing: the load holds there
        return m

    def test_on_never_ready_is_the_plain_message(self):
        os.environ["PRIVYHUB_CAST"] = "1"
        f = Fake(up_after=None)
        with self.assertRaises(em.EmulatorError) as cm:
            self.manager(f)._pcsx2_load_state(1)
        self.assertEqual(str(cm.exception), "The game is still starting. Try again in a moment.")

    def test_on_ready_goes_on_to_the_boot_check(self):
        os.environ["PRIVYHUB_CAST"] = "1"
        f = Fake()
        m = self.manager(f)
        _wait = ps2.Session.wait_elf
        ps2.Session.wait_elf = lambda self, bound=0: False    # the next step (B52's boot check), not B334's
        try:
            with self.assertRaises(em.EmulatorError) as cm:
                m._pcsx2_load_state(1)
        finally:
            ps2.Session.wait_elf = _wait
        self.assertIn("still starting", str(cm.exception))
        self.assertIn("PS2 pause: hotkey after the start's wait", " ".join(f.lines))

    def test_absent_is_todays_refusal(self):
        os.environ.pop("PRIVYHUB_CAST", None)
        f = Fake()
        with self.assertRaises(em.EmulatorError) as cm:
            self.manager(f)._pcsx2_load_state(1)
        self.assertEqual(str(cm.exception), "PCSX2 did not answer PINE, so the state message cannot be sent")

    def test_ps2_await_ready(self):
        f = Fake()
        m = self.manager(f)
        self.assertTrue(m.ps2_await_ready())
        self.assertIsNone(m.ps2_await_ready())          # paused by its hotkey now: nothing done
        m._launch_kind = "retroarch"
        self.assertIsNone(m.ps2_await_ready())


class InsideTheStart(unittest.TestCase):
    """The games plugin's launch waits for it (on); absent, never asked."""

    def rig(self, on):
        import test_cast as b332
        r = b332.Rig(on=on)
        calls = []
        r.p._emulator.ps2_await_ready = lambda: calls.append(1) or True
        return r, calls, b332

    def test_on(self):
        r, calls, b332 = self.rig(True)
        out = r.launch(b332.TAB, b332.G1)
        self.assertEqual(calls, [1])
        self.assertTrue(out["ps2_ready"])
        rows = [x for x in r.p._recovery.rows if x["event"] == "ps2_start_wait"]
        self.assertEqual(rows[0]["ready"], True)

    def test_absent(self):
        r, calls, b332 = self.rig(False)
        out = r.launch(b332.TAB, b332.G1)
        self.assertEqual(calls, [])
        self.assertNotIn("ps2_ready", out)


if __name__ == "__main__":
    unittest.main()
