#!/usr/bin/env python3
"""B353 (queue CY): the PS2 start's pause press after the boot (`PRIVYHUB_PS2_BOOT_WAIT=1`; absent = today).

    python3 -m unittest discover -s tests/b353_ps2_boot_wait -v

From the switch proof's case 11 (12-05, both tries): the hub's start logged "PS2 pause: hotkey" at 05:57:41.420Z and
06:00:42.654Z; PCSX2 logged "ELF Loading" 0.14-0.15 s later, the boot dropped the pause, and PCSX2 ran while the hub's
status said paused (99 s and 5 s) until the load's B348 check ("PS2 load: slot 1; PCSX2 was running: paused first" at
05:59:20.466Z and 06:00:47.541Z). The real `ps2_session.Session` on a hand clock over a fake PCSX2.
"""

from __future__ import annotations

import os
import signal
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import ps2_session as ps2  # noqa: E402

PRESS_TO_ELF_S = (0.14, 0.15)          # the two tries


class PCSX2:
    """Runs from t=0 (PINE up at once); "ELF Loading" at `elf_at`; the boot drops a pause pressed before it."""

    def __init__(self, elf_at: float, drops_after_boot: int = 0):
        self.t = 0.0
        self.elf_at = elf_at
        self.paused = False
        self.presses: list[float] = []
        self.booted = False
        self.drops_after_boot = drops_after_boot     # presses after the boot that are lost anyway (the read-back's case)
        self.stopped = False

    def clock(self):
        return self.t

    def sleep(self, d):
        self.advance(self.t + d)

    def advance(self, to):
        if not self.booted and to >= self.elf_at:
            self.booted = True
            self.paused = False                  # the boot: a pause pressed before it is lost
        self.t = to

    def status(self):
        return ps2.PINE_PAUSED if self.paused else ps2.PINE_RUNNING

    def press(self):
        self.presses.append(self.t)
        if self.booted and self.drops_after_boot:
            self.drops_after_boot -= 1
            return True                          # sent, never lands
        self.paused = not self.paused
        return True

    def kill(self, pid, sig):
        if sig == signal.SIGSTOP:
            self.stopped = True


class Sess(ps2.Session):
    def _hotkey(self):
        return self.fake.press()

    def elf_started(self):
        return self.fake.booted


def session(fake, lines):
    s = Sess(4242, lines.append, status=fake.status, kill=fake.kill, sleep=fake.sleep, clock=fake.clock)
    s.fake = fake
    s.log_path = Path("/nonexistent/pcsx2.log")
    return s


class Env:
    def __init__(self, on):
        self.on = on

    def __enter__(self):
        self.old = os.environ.get(ps2.BOOT_WAIT_ENV)
        if self.on:
            os.environ[ps2.BOOT_WAIT_ENV] = "1"
        else:
            os.environ.pop(ps2.BOOT_WAIT_ENV, None)

    def __exit__(self, *a):
        os.environ.pop(ps2.BOOT_WAIT_ENV, None)
        if self.old is not None:
            os.environ[ps2.BOOT_WAIT_ENV] = self.old


class Flag(unittest.TestCase):
    def test_only_exactly_one(self):
        self.assertFalse(ps2.boot_wait_on({}))
        self.assertFalse(ps2.boot_wait_on({"PRIVYHUB_PS2_BOOT_WAIT": "yes"}))
        self.assertTrue(ps2.boot_wait_on({"PRIVYHUB_PS2_BOOT_WAIT": "1"}))
        self.assertFalse(ps2.boot_wait_on({"PRIVYHUB_PS2_READY_CHECK": "1"}))   # the kept line is not this one


class Absent(unittest.TestCase):
    def test_the_two_tries_are_today(self):
        """The press 0.14-0.15 s before the boot: the hub says paused, PCSX2 runs (both tries reproduced)."""
        for gap in PRESS_TO_ELF_S:
            with self.subTest(gap=gap), Env(False):
                fake, lines = PCSX2(elf_at=gap), []
                s = session(fake, lines)
                self.assertEqual(s.pause(), "hotkey")
                self.assertEqual(lines, ["PS2 pause: hotkey"])
                self.assertEqual(fake.presses, [0.0])
                fake.sleep(1.0)
                self.assertEqual(fake.status(), ps2.PINE_RUNNING)    # the bug: running while the hub says paused


class On(unittest.TestCase):
    def test_the_press_waits_for_the_boot_and_holds(self):
        for gap in PRESS_TO_ELF_S:
            with self.subTest(gap=gap), Env(True):
                fake, lines = PCSX2(elf_at=gap), []
                s = session(fake, lines)
                self.assertEqual(s.pause(), "hotkey")
                self.assertEqual(len(fake.presses), 1)
                self.assertGreaterEqual(fake.presses[0], gap)        # after "ELF Loading"
                fake.sleep(5.0)
                self.assertEqual(fake.status(), ps2.PINE_PAUSED)
                self.assertFalse(fake.stopped)
                self.assertTrue(lines[-1].startswith("PS2 pause: hotkey after the boot"), lines)
                self.assertIn("pressed again 0", lines[-1])
                # the start's cost: the wait for the boot and one read back
                self.assertLess(fake.t - 5.0, gap + 0.1 + ps2.READBACK_S + 0.2)

    def test_a_press_that_never_lands_is_sigstop_never_a_false_paused(self):
        with Env(True):
            fake, lines = PCSX2(elf_at=0.15, drops_after_boot=1), []
            s = session(fake, lines)
            # the first press after the boot is lost: its confirm reads running for CONFIRM_S -> treated as not paused
            self.assertEqual(s.pause(), "sigstop")
            self.assertTrue(fake.stopped)          # never "paused" while running: SIGSTOP, as a failed press is today

    def test_a_pause_that_slips_after_it_held_is_pressed_again(self):
        with Env(True):
            fake, lines = PCSX2(elf_at=0.15), []
            s = session(fake, lines)
            real_sleep = fake.sleep
            slipped = {"done": False}

            def sleep(d):
                real_sleep(d)
                if fake.presses and not slipped["done"] and d == ps2.READBACK_S:
                    slipped["done"] = True
                    fake.paused = False            # something resumed it after the confirm (a late boot step)
            fake.sleep = sleep
            s.sleep = sleep
            self.assertEqual(s.pause(), "hotkey")
            self.assertEqual(len(fake.presses), 2)
            self.assertEqual(fake.status(), ps2.PINE_PAUSED)
            self.assertIn("pressed again 1", lines[-1])

    def test_no_boot_inside_the_bound_is_todays_press(self):
        with Env(True):
            fake, lines = PCSX2(elf_at=1e9), []
            s = session(fake, lines)
            self.assertEqual(s.pause(), "hotkey")
            self.assertAlmostEqual(fake.presses[0], ps2.BOOT_WAIT_S, delta=0.11)
            self.assertIn("booted False", lines[-1])

    def test_only_the_first_pause_waits(self):
        with Env(True):
            fake, lines = PCSX2(elf_at=0.15), []
            s = session(fake, lines)
            s.pause()
            s.resume()
            n = len(fake.presses)
            t = fake.t
            self.assertEqual(s.pause(), "hotkey")
            self.assertEqual(len(fake.presses), n + 1)
            self.assertEqual(lines[-1], "PS2 pause: hotkey")      # today's pause from then on
            self.assertLess(fake.t - t, 0.5)

    def test_without_a_log_it_is_today(self):
        with Env(True):
            fake, lines = PCSX2(elf_at=0.15), []
            s = session(fake, lines)
            s.log_path = None
            s.pause()
            self.assertEqual(lines, ["PS2 pause: hotkey"])


if __name__ == "__main__":
    unittest.main()
