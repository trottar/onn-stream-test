#!/usr/bin/env python3
"""Queue DG, B397: a proof stops itself (tools/proof_guard.py). A tool, no hub behaviour.

    python3 -m unittest discover -s tests/b397_dg -p 'test_proof_guard.py' -v

Every outside effect (the clock, systemctl, adb, signals, the games status, the movie log) is a fake; nothing here
touches the live hub, a device or a real process. Temp folders removed at exit. Names made up.
"""

from __future__ import annotations

import json
import shutil
import signal
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import proof_guard as pg  # noqa: E402

BEFORE = ["PRIVYHUB_A", "PRIVYHUB_B"]
PROOF = BEFORE + ["PRIVYHUB_PROOF_X"]


class FakeFx:
    def __init__(self) -> None:
        self.t = 1_000_000.0
        self.calls: list[list[str]] = []
        self.procs: dict[int, str] = {}
        self.kills: list[tuple[int, int]] = []
        self.lines = list(PROOF)
        self.status = {"active": False, "paused": False, "cast": {"owner_name": None}}
        self.status_seq: list[dict] = []     # popped one per read, then self.status
        self.movie_seq: list[int] = []
        self.stops = 0
        self.restarts = 0
        self.die_on_restart = False

    def now(self) -> float:
        return self.t

    def sleep(self, s: float) -> None:
        self.t += s

    def run(self, argv, timeout=30.0) -> int:
        self.calls.append(list(argv))
        if argv[:3] == ["systemctl", "--user", "restart"]:
            self.restarts += 1
            self.lines = list(BEFORE) if not self.dropin_in else list(PROOF)
            if self.die_on_restart:
                raise KeyboardInterrupt("the guard killed mid-restart")
        if argv[-2:] == ["emu", "kill"]:
            self.procs.pop(4242, None)
        return 0

    dropin_in = False

    def games_status(self):
        if self.status_seq:
            return self.status_seq.pop(0)
        return self.status

    def games_stop(self) -> bool:
        self.stops += 1
        self.status = {"active": False, "paused": False, "cast": {"owner_name": None}}
        return True

    def proc_start(self, pid):
        return self.procs.get(pid)

    def kill(self, pid, sig) -> None:
        self.kills.append((pid, sig))
        self.procs.pop(pid, None)

    def companion_lines(self):
        return list(self.lines)

    def real_movie_reads(self) -> int:
        return self.movie_seq.pop(0) if self.movie_seq else 0


class GuardTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="b397_"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.dropin = self.tmp / "unit.d" / "proof.conf"
        self.dropin.parent.mkdir()
        self.dropin.write_text("[Service]\nEnvironment=PRIVYHUB_PROOF_X=1\n")
        self.pair = self.tmp / "paired_devices.json"
        self.copy = self.tmp / "paired_copy.json"
        self.copy.write_bytes(b'{"devices": [{"name": "Home TV"}]}\n')
        self.pair.write_bytes(b'{"devices": [{"name": "Home TV"}, {"name": "Proof switch"}]}\n')
        self.fx = FakeFx()
        self.fx.lines = list(BEFORE)
        self.d = self.tmp / "guard"
        self.g = self.new_guard()
        self.assertEqual(self.g.start(120, str(self.dropin), str(self.pair), str(self.copy)), 0)
        self.fx.lines = list(PROOF)          # the proof's restart took the drop-in
        self.fx.dropin_in = True
        self.fx.procs = {4242: "111", 5001: "222", 5002: "333"}
        self.g.register("emulator", None, 4242, "emu-test", 5039)
        self.g.register("pid", "scripted device", 5001, None, None)
        self.g.register("pid", "sink", 5002, None, None)
        self.g.register("device", "Proof switch", None, None, None)

    def new_guard(self) -> pg.Guard:
        g = pg.Guard(self.d, self.fx, home=self.home)
        orig = g._step_dropin

        def dropin_and_mark() -> None:
            orig()
            self.fx.dropin_in = self.dropin.exists()
        g._step_dropin = dropin_and_mark
        return g

    def steps(self) -> list[str]:
        return [r["step"] for r in self.g.rows()]

    def assert_torn_down(self) -> None:
        self.assertFalse(self.dropin.exists())
        off = list((self.home / "privyhub_dropins_off").iterdir())
        self.assertEqual(len(off), 1)
        self.assertTrue(off[0].name.startswith("proof.conf."))
        self.assertEqual(self.pair.read_bytes(), self.copy.read_bytes())
        self.assertEqual(self.fx.procs, {})
        self.assertIn(["systemctl", "--user", "daemon-reload"], self.fx.calls)
        self.assertEqual(self.fx.restarts, 1)
        lines = [r for r in self.g.rows() if r["step"] == "lines"][-1]
        self.assertEqual((lines["count"], lines["same"]), (2, True))
        order = [s for s in self.steps() if s in pg.STEPS]
        self.assertEqual(order, list(pg.STEPS))
        # the restart came after the daemon-reload, and the adb calls before both
        i_reload = self.fx.calls.index(["systemctl", "--user", "daemon-reload"])
        i_restart = [i for i, c in enumerate(self.fx.calls) if c[:3] == ["systemctl", "--user", "restart"]][0]
        i_emu = [i for i, c in enumerate(self.fx.calls) if c[-2:] == ["emu", "kill"]][0]
        self.assertLess(i_emu, i_reload)
        self.assertLess(i_reload, i_restart)

    def test_silent_runner_fires_after_ten_minutes(self) -> None:
        self.g.beat()
        self.fx.t += 9 * 60
        self.assertEqual(self.g.watch(max_ticks=1), "watching")     # 9 min: not yet
        self.assertNotIn("fired", self.steps())
        self.fx.t += 61 + 30
        self.fx.status = {"active": True, "paused": False, "cast": {"owner_name": "Proof switch"}}
        self.assertEqual(self.g.watch(), "torn_down")
        fired = [r for r in self.g.rows() if r["step"] == "fired"][0]
        self.assertTrue(fired["said"].endswith("the runner silent for 10 min"), fired["said"])   # at once, not later
        self.assertEqual(self.fx.stops, 1)                          # the proof's own game ended the ordinary way
        self.assertTrue(any(c[-1] == "KEYCODE_MEDIA_STOP" for c in self.fx.calls))
        self.assert_torn_down()

    def test_beats_keep_it_quiet(self) -> None:
        for _ in range(30):                                          # an hour of a runner that beats
            self.g.beat()
            self.assertEqual(self.g.watch(max_ticks=4), "watching")
        self.assertNotIn("fired", self.steps())
        self.assertEqual(self.fx.calls, [])

    def test_wait_helper_beats(self) -> None:
        self.g.wait(25 * 60)                                         # a long wait in the runner
        self.assertIsNone(self.g.why_fire())

    def test_passed_limit_fires(self) -> None:
        for _ in range(125):                                         # the runner beats every minute past 120 min
            self.fx.t += 60
            self.g.beat()
        self.assertEqual(self.g.watch(), "torn_down")
        fired = [r for r in self.g.rows() if r["step"] == "fired"][0]
        self.assertIn("limit", fired["said"])
        self.assert_torn_down()

    def test_stop_now_fires_at_the_next_tick_and_a_new_start_clears_it(self) -> None:   # B406
        self.g.beat()
        self.g.stop_now("the outside lost")
        self.assertEqual(self.g.watch(), "torn_down")
        fired = [r for r in self.g.rows() if r["step"] == "fired"][0]
        self.assertIn("stop now", fired["said"])
        self.assert_torn_down()
        self.assertTrue(self.g.stop_now_p.exists())
        g2 = self.new_guard()
        g2.start(120, str(self.dropin), str(self.pair), str(self.copy))
        self.assertFalse(g2.stop_now_p.exists())

    def test_real_device_playing_waits_and_never_cuts(self) -> None:
        self.fx.t += 11 * 60
        real = {"active": True, "paused": False, "cast": {"owner_name": "Living room"}}
        # a real game up for the first looks; then it ends
        self.fx.status_seq = [real] * 6
        self.assertEqual(self.g.watch(), "torn_down")
        self.assertEqual(self.fx.stops, 0)                           # never ended the real game
        waits = [r for r in self.g.rows() if r["step"] == "restart_wait"]
        self.assertGreaterEqual(len(waits), 2)
        self.assertTrue(all("playing" in r["said"] for r in waits))
        game = [r for r in self.g.rows() if r["step"] == "stop_game"][0]
        self.assertIn("not the proof's", game["said"])
        self.assertEqual(self.fx.restarts, 1)

    def test_real_device_watching_waits(self) -> None:
        self.fx.t += 11 * 60
        self.fx.movie_seq = [0, 3, 2, 0, 0, 0, 0]                   # movie reads from a real device, then quiet
        self.assertEqual(self.g.watch(), "torn_down")
        waits = [r for r in self.g.rows() if r["step"] == "restart_wait"]
        self.assertGreaterEqual(len(waits), 3)                       # 3 minutes quiet after the last read
        self.assertTrue(all("watching" in r["said"] for r in waits))
        self.assertEqual(self.fx.restarts, 1)

    def test_normal_end_changes_nothing(self) -> None:
        pair_before = self.pair.read_bytes()
        self.g.end()
        self.fx.t += 3 * 3600                                         # even long past the limit
        self.assertEqual(self.g.watch(), "ended")
        self.assertEqual(self.fx.calls, [])
        self.assertEqual(self.fx.kills, [])
        self.assertTrue(self.dropin.exists())
        self.assertEqual(self.pair.read_bytes(), pair_before)
        self.assertEqual(self.steps()[-1], "ended_normally")

    def test_killed_and_started_again_picks_up(self) -> None:
        self.fx.t += 11 * 60
        self.fx.die_on_restart = True
        with self.assertRaises(KeyboardInterrupt):
            self.g.watch()                                            # killed inside the restart
        before = len(self.fx.calls)
        self.fx.die_on_restart = False
        self.g = self.new_guard()                                     # a new process reads the rows first
        self.assertEqual(self.g.watch(), "torn_down")
        self.assertEqual(self.fx.restarts, 1)                         # never a second restart
        again = [r for r in self.g.rows() if r["step"] == "restart"][-1]
        self.assertIn("already begun", again["said"])                 # it knew the restart was its own
        new = self.fx.calls[before:]
        self.assertFalse(any(c[:1] == ["adb"] for c in new))          # no done step repeated
        self.assertNotIn(["systemctl", "--user", "daemon-reload"], new)
        self.assertIn("resume", self.steps())
        self.assertEqual([s for s in self.steps() if s == "pairings"], ["pairings"])
        self.assertEqual(self.pair.read_bytes(), self.copy.read_bytes())

    def test_killed_before_steps_resumes_all(self) -> None:
        self.fx.t += 11 * 60
        self.g.row("fired", "done", "ending the proof: test")       # fired, then killed at once
        self.g = self.new_guard()
        self.assertEqual(self.g.watch(), "torn_down")
        self.assert_torn_down()

    def test_reused_pid_never_hit(self) -> None:
        self.fx.procs[5001] = "999"                                   # the scripted device gone, its pid reused
        self.fx.t += 11 * 60
        self.g.watch()
        self.assertNotIn(5001, [p for p, _ in self.fx.kills])
        self.assertEqual(self.fx.procs, {5001: "999"})

    def test_no_restart_when_lines_already_before(self) -> None:
        self.fx.lines = list(BEFORE)
        self.fx.t += 11 * 60
        self.g.watch()
        self.assertEqual(self.fx.restarts, 0)

    def test_next_run_reads_first_and_refuses_unfinished(self) -> None:
        self.fx.t += 11 * 60
        self.fx.die_on_restart = True
        with self.assertRaises(KeyboardInterrupt):
            self.g.watch()
        g2 = self.new_guard()
        self.assertEqual(g2.start(120, None, None, None), 2)          # an unfinished teardown: refused
        self.fx.die_on_restart = False
        self.g = self.new_guard()
        self.g.watch()
        self.assertEqual(self.new_guard().start(120, None, None, None), 0)
        kept = list(self.d.glob("guard_actions.*.jsonl"))
        self.assertEqual(len(kept), 1)                                # the last run's rows kept beside

    def test_rows_name_nothing(self) -> None:
        self.fx.t += 11 * 60
        self.g.watch()
        text = (self.d / "guard_actions.jsonl").read_text()
        for bad in ("emu-test", "5039", "4242", "Home TV", "Proof switch", str(self.tmp)):
            self.assertNotIn(bad, text)
        for r in self.g.rows():
            self.assertRegex(r["t"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$")


if __name__ == "__main__":
    unittest.main()
