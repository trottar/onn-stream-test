#!/usr/bin/env python3
"""B348: the PS2 load after a quick restart (`PRIVYHUB_PS2_READY_CHECK=1`; absent = today).

    python3 -m unittest discover -s tests/b348_ps2_ready_check -v

From 2026-12-05 02:13:35-43Z (the hub's PS2 log and PCSX2's own): the start's wait read PINE "paused" at its first
poll, 0.0 s, before PCSX2 logged "ELF Loading" (1.760 s), so it sent no pause press; PCSX2 never paused ("Pausing"
first at 3.458 s, after the load); the load landed on a running game and the check's resume press (a toggle) paused it:
picture static 5.0 s -> "The game did not resume from the save". The real `ps2_session.Session` on a hand clock and
the real `EmulatorManager._pcsx2_load_state` (B334's rig).
"""

from __future__ import annotations

import importlib.util
import os
import signal
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))
sys.path.insert(0, str(ROOT / "tests" / "b332_cast"))

import ps2_session as ps2  # noqa: E402
from games import emulator_manager as em  # noqa: E402

_spec = importlib.util.spec_from_file_location("b334", ROOT / "tests/b334_ps2_continue/test_b334.py")
B334 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B334)

ELF_AT_S = 0.2     # PINE answered ~0.27 s before "ELF Loading" in PCSX2's log of the failed start


class QuickRestart(B334.Fake):
    """PCSX2 on a quick restart: PINE answers at once and reads "paused" until the game has booted; then it runs."""

    def __init__(self):
        super().__init__(up_after=0.0)
        self.pending = 0                    # a pause press lands a moment later (PINE's next read still shows before)

    def press(self):
        self.pending += 1
        return True

    def land(self):
        while self.pending:
            self.pending -= 1
            self.paused = not self.paused

    def sleep(self, d):
        self.land()
        super().sleep(d)

    def status(self):
        if not self.running:
            return None
        if self.ran < ELF_AT_S:
            return ps2.PINE_PAUSED          # the read the start's wait took for a pause
        return ps2.PINE_PAUSED if self.paused else ps2.PINE_RUNNING


class Sess(B334.Sess):
    def elf_started(self):
        return self.fake.ran >= ELF_AT_S


def session(fake):
    s = Sess(4242, fake.lines.append, status=fake.status, kill=fake.kill, sleep=fake.sleep, clock=fake.clock)
    s.fake = fake
    s.paused_by = "sigstop"
    s.log_path = Path("/nonexistent/pcsx2.log")
    return s


class Env:
    def __init__(self, on):
        self.on = on

    def __enter__(self):
        self.old = os.environ.get(ps2.READY_CHECK_ENV)
        if self.on:
            os.environ[ps2.READY_CHECK_ENV] = "1"
        else:
            os.environ.pop(ps2.READY_CHECK_ENV, None)

    def __exit__(self, *a):
        os.environ.pop(ps2.READY_CHECK_ENV, None)
        if self.old is not None:
            os.environ[ps2.READY_CHECK_ENV] = self.old


class StartWait(unittest.TestCase):
    def test_today_paused_read_at_once_no_press_game_runs_on(self):
        with Env(False):
            f = QuickRestart()
            s = session(f)
            self.assertTrue(s.await_pine_pause())
            self.assertEqual(f.t, 0.0)                     # "after the start's wait 0.0s"
            self.assertFalse(f.paused)                      # no press: PCSX2 runs on once it boots
            f.sleep(1.0)
            self.assertEqual(f.status(), ps2.PINE_RUNNING)  # what the load then met

    def test_on_waits_for_the_boot_then_pauses(self):
        with Env(True):
            f = QuickRestart()
            s = session(f)
            self.assertTrue(s.await_pine_pause())
            self.assertTrue(f.paused)
            self.assertGreaterEqual(f.ran, ELF_AT_S)
            self.assertIn("paused reads before the game booted: 1", f.lines[-1])
            self.assertEqual(f.kills, [signal.SIGCONT])

    def test_on_no_log_path_is_todays(self):
        with Env(True):
            f = QuickRestart()
            s = session(f)
            s.log_path = None
            self.assertTrue(s.await_pine_pause())
            self.assertFalse(f.paused)


class LoadMeetsARunningGame(unittest.TestCase):
    def setUp(self):
        self.mod = em._ps2
        em._ps2 = ps2
        self.cast = os.environ.get("PRIVYHUB_CAST")
        os.environ["PRIVYHUB_CAST"] = "1"

    def tearDown(self):
        em._ps2 = self.mod
        if self.cast is None:
            os.environ.pop("PRIVYHUB_CAST", None)
        else:
            os.environ["PRIVYHUB_CAST"] = self.cast

    def manager(self, fake, sess):
        import threading
        m = object.__new__(em.EmulatorManager)
        m.lock = threading.RLock()
        m._refresh_process = lambda: None
        m.process = object()
        m.active_game = {"id": "x"}
        m._paused = True
        m._launch_kind = "pcsx2"
        m._normalize_save_state_slot = lambda slot: int(slot)
        m._save_state_slot_detail = lambda slot: {"exists": True}
        m._ps2 = sess
        return m

    def _running(self):
        """The failed start's state at the load: the hub believes paused by its hotkey; PCSX2 is running."""
        f = QuickRestart()
        f.running = True
        f.ran = 3.0
        s = session(f)
        s.paused_by = "hotkey"
        sent = []
        s.picture = lambda: ("pic", 0.0)
        s.log_size = lambda: 0
        s._hotkey = f.press
        s.state_message = lambda op, slot: sent.append((op, slot, f.paused)) or ps2.PINE_OK
        s.wait_log_line = lambda *a, **k: True
        s.check_picture = lambda pre, off: (f.land(), ("ok", 0.9) if not f.paused else ("static", 5.0))[1]
        return f, s, sent

    def test_today_the_check_pauses_it_and_the_load_is_called_failed(self):
        with Env(False):
            f, s, sent = self._running()
            m = self.manager(f, s)
            m.status = lambda: {}
            with self.assertRaises(em.EmulatorError) as cm:
                m._pcsx2_load_state(1)
            self.assertEqual(str(cm.exception), "The game did not resume from the save")
            self.assertEqual(sent[0][2], False)            # the load landed on a running game

    def test_on_paused_first_then_loaded_and_confirmed(self):
        with Env(True):
            f, s, sent = self._running()
            m = self.manager(f, s)
            m.status = lambda: {}
            out = m._pcsx2_load_state(1)
            self.assertTrue(out["confirmed"])
            self.assertEqual(sent[0][2], True)             # paused when the state message went
            self.assertIn("PCSX2 was running: paused first", " ".join(f.lines))

    def test_on_a_pause_that_will_not_hold_is_refused_in_words(self):
        with Env(True):
            f, s, sent = self._running()
            s._hotkey = lambda: False
            with self.assertRaises(em.EmulatorError) as cm:
                self.manager(f, s)._pcsx2_load_state(1)
            self.assertEqual(str(cm.exception), ps2.NOT_READY)
            self.assertEqual(sent, [])                     # nothing loaded: the game does not start from elsewhere


if __name__ == "__main__":
    unittest.main()
