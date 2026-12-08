#!/usr/bin/env python3
"""Queue DH, B413: the guard (tools/proof_guard.py). A tool, no hub behaviour.

    python3 -B -m unittest discover -s tests/b413_dh -p 'test_proof_guard_b413.py' -v

1. The proof's own addresses, passed in (`start --own-addr`, `register --kind addr --own-addr`), are left out of "a real
   device is watching": their movie reads never hold the guard's restart; any other reader still does.
2. The addresses are held only in the guard's state file (0600); no row, no printed line names one (a count only).
3. `beat` and `wait` exit 4 once the guard has fired, so a late runner stops by itself; before that, 0.

Every outside effect but the movie log's reading is a fake (the clock, systemctl, adb, signals, the games status);
the movie log is a made-up file in a temp folder. The "addresses" are made-up tokens, not addresses: the log's first
field is read as a word. Nothing here touches the live hub, a device or a real process. Temp folders removed at exit.
"""

from __future__ import annotations

import contextlib
import io
import os
import shutil
import stat
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import proof_guard as pg  # noqa: E402

BEFORE = ["PRIVYHUB_A", "PRIVYHUB_B"]
PROOF = BEFORE + ["PRIVYHUB_PROOF_X"]
OWN = "own-node-one"            # made-up tokens standing in for the proof's own addresses
OWN2 = "own-node-two"
OTHER = "other-node-three"      # stands in for a real device


def read_line(who: str, path: str = "/vod/file/stream") -> str:
    return f'{who} - - [08/Dec/2026 01:00:00] "GET {path} HTTP/1.1" 206 -\n'


class FakeFx(pg.Effects):
    """The real movie-log reading (the rule under test); everything else a fake. `readers` are appended to the log on
    every sleep, one list per sleep, so the log grows while the guard waits."""

    def __init__(self, movie_log: Path) -> None:
        super().__init__(movie_log)
        self.t = 2_000_000.0
        self.calls: list[list[str]] = []
        self.lines = list(BEFORE)
        self.restarts = 0
        self.readers: list[list[str]] = []
        self.status = {"active": False, "paused": False, "cast": {"owner_name": None}}

    def now(self) -> float:
        return self.t

    def sleep(self, s: float) -> None:
        self.t += s
        if self.readers:
            with open(self.movie_log, "a") as f:
                for who in self.readers.pop(0):
                    f.write(read_line(who))

    def run(self, argv, timeout=30.0) -> int:
        self.calls.append(list(argv))
        if argv[:3] == ["systemctl", "--user", "restart"]:
            self.restarts += 1
            self.lines = list(BEFORE)
        return 0

    def games_status(self):
        return self.status

    def games_stop(self) -> bool:
        return True

    def proc_start(self, pid):
        return None

    def kill(self, pid, sig) -> None:
        pass

    def companion_lines(self):
        return list(self.lines)


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="b413_"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.log = self.tmp / "server.log"
        self.log.write_text(read_line(OTHER) + read_line(OWN))      # old reads: before the guard's first look
        self.fx = FakeFx(self.log)
        self.d = self.tmp / "guard"
        self.g = pg.Guard(self.d, self.fx, home=self.home)

    def append(self, *who: str, path: str = "/vod/file/stream") -> None:
        with open(self.log, "a") as f:
            for w in who:
                f.write(read_line(w, path))

    def all_text(self) -> str:
        return (self.d / "guard_actions.jsonl").read_text()


class OwnAddressesLeftOut(Base):
    def test_own_reads_do_not_count_other_reads_do(self) -> None:
        self.assertEqual(self.g.start(120, None, None, None, [OWN]), 0)
        self.assertIsNone(self.g.real_device_busy())                 # sets the log's place
        self.append(OWN, OWN, OWN)
        self.assertIsNone(self.g.real_device_busy())                 # the proof's own emulator: not a real device
        self.assertEqual(self.fx.real_movie_reads(), 0)
        self.append(OWN, OTHER, "127.0.0.1")
        self.assertEqual(self.g.real_device_busy(), "watching")      # anything else still is
        self.append(OTHER, path="/box_art/x.png")
        self.assertEqual(self.fx.real_movie_reads(), 0)              # pictures were never a read

    def test_register_adds_and_the_spellings_meet(self) -> None:
        self.g.start(120, None, None, None, [OWN])
        self.g.register("addr", None, None, None, None, own_addr="  OWN-NODE-TWO ")
        self.g.register("addr", None, None, None, None, own_addr=OWN)          # a second time: one entry
        self.assertEqual(self.g.state()["own_addrs"], sorted([OWN, OWN2]))
        self.g.real_device_busy()
        self.append(OWN2, "::ffff:" + OWN, "[" + OWN2 + "]")       # the same devices, other spellings
        self.assertIsNone(self.g.real_device_busy())

    def test_without_own_addresses_today_unchanged(self) -> None:
        self.g.start(120, None, None, None)
        self.assertEqual(self.g.state()["own_addrs"], [])
        self.g.real_device_busy()
        self.append(OWN)
        self.assertEqual(self.g.real_device_busy(), "watching")      # nothing passed in: every outside read counts

    def test_the_restart_is_not_held_by_the_proofs_own_reads(self) -> None:
        self.g.start(120, None, None, None, [OWN])
        self.fx.lines = list(PROOF)
        self.fx.t += 11 * 60
        self.g.real_device_busy()                                    # the guard's first look
        self.append(OWN, OWN)                                        # the emulator keeps reading its movie
        self.fx.readers = [[OWN, OWN]] * 8
        self.assertEqual(self.g.teardown("test"), "torn_down")
        self.assertEqual([r for r in self.g.rows() if r["step"] == "restart_wait"], [])
        self.assertEqual(self.fx.restarts, 1)

    def test_a_real_reader_still_holds_the_restart(self) -> None:
        self.g.start(120, None, None, None, [OWN])
        self.fx.lines = list(PROOF)
        self.fx.t += 11 * 60
        self.g.real_device_busy()                                    # the guard's first look
        self.append(OTHER)
        self.fx.readers = [[OTHER, OWN], [OWN]] + [[]] * 10
        self.assertEqual(self.g.teardown("test"), "torn_down")
        waits = [r for r in self.g.rows() if r["step"] == "restart_wait"]
        self.assertGreaterEqual(len(waits), 3)
        self.assertTrue(all("watching" in r["said"] for r in waits))
        self.assertEqual(self.fx.restarts, 1)


class NothingNamed(Base):
    def test_rows_and_printed_lines_name_no_address(self) -> None:
        out, err = io.StringIO(), io.StringIO()
        d = str(self.d)
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            # the real main(): its Effects reads the companion's lines from systemctl, which a test must not touch
            orig = pg.Effects.companion_lines
            pg.Effects.companion_lines = lambda self: list(BEFORE)
            try:
                self.assertEqual(pg.main(["start", "--dir", d, "--own-addr", OWN, "--movie-log", str(self.log)]), 0)
                self.assertEqual(pg.main(["register", "--dir", d, "--kind", "addr", "--own-addr", OWN2,
                                          "--movie-log", str(self.log)]), 0)
                self.assertEqual(pg.main(["register", "--dir", d, "--kind", "addr", "--movie-log",
                                          str(self.log)]), 2)              # no address given: refused
                self.assertEqual(pg.main(["beat", "--dir", d, "--movie-log", str(self.log)]), 0)
                self.assertEqual(pg.main(["rows", "--dir", d, "--movie-log", str(self.log)]), 0)
            finally:
                pg.Effects.companion_lines = orig
        said = out.getvalue() + err.getvalue() + self.all_text()
        for bad in (OWN, OWN2, OWN.upper()):
            self.assertNotIn(bad, said)
        self.assertIn("the proof's own addresses: 1", said)
        self.assertIn("a proof address registered (2 in all)", said)
        st = self.d / "guard_state.json"
        self.assertIn(OWN, st.read_text())                           # held in the runtime state only
        self.assertEqual(stat.S_IMODE(os.stat(st).st_mode), 0o600)
        self.assertEqual(list(self.d.glob("*.tmp")), [])


class LateRunnerStops(Base):
    def run_cmd(self, *args: str) -> tuple[int, str]:
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            rc = pg.main([args[0], "--dir", str(self.d), "--movie-log", str(self.log), *args[1:]])
        return rc, err.getvalue()

    def setUp(self) -> None:
        super().setUp()
        self.g.start(120, None, None, None, [OWN])

    def test_beat_and_wait_are_zero_before_the_guard_fires(self) -> None:
        self.assertEqual(self.run_cmd("beat"), (0, ""))
        self.assertEqual(self.run_cmd("wait", "--seconds", "0")[0], 0)
        self.assertTrue(self.g.wait(90))

    def test_beat_exits_four_once_fired(self) -> None:
        self.g.row("fired", "done", "ending the proof: test")       # the guard fired; its teardown still running
        beat_before = (self.d / "heartbeat").read_text()
        rc, err = self.run_cmd("beat")
        self.assertEqual(rc, pg.FIRED_EXIT)
        self.assertNotEqual(rc, 0)
        self.assertIn("the guard has fired", err)
        self.assertEqual((self.d / "heartbeat").read_text(), beat_before)   # a late beat changes nothing

    def test_beat_exits_four_after_the_teardown_too(self) -> None:
        self.fx.lines = list(PROOF)
        self.fx.t += 11 * 60
        self.assertEqual(self.g.watch(), "torn_down")
        self.assertEqual(self.run_cmd("beat")[0], pg.FIRED_EXIT)

    def test_wait_stops_at_once_when_fired(self) -> None:
        self.g.row("fired", "done", "ending the proof: test")
        t0 = self.fx.t
        self.assertFalse(self.g.wait(600))
        self.assertEqual(self.fx.t, t0)                              # it did not sit out the wait
        rc, err = self.run_cmd("wait", "--seconds", "1")
        self.assertEqual(rc, pg.FIRED_EXIT)
        self.assertIn("the guard has fired", err)

    def test_wait_stops_when_the_guard_fires_mid_wait(self) -> None:
        orig = self.fx.sleep
        n = {"i": 0}

        def sleep(s: float) -> None:
            orig(s)
            n["i"] += 1
            if n["i"] == 3:
                self.g.row("fired", "done", "ending the proof: test")
        self.fx.sleep = sleep
        self.assertFalse(self.g.wait(3600))
        self.assertEqual(n["i"], 3)

    def test_a_new_start_clears_it(self) -> None:
        self.fx.lines = list(PROOF)
        self.fx.t += 11 * 60
        self.g.watch()
        g2 = pg.Guard(self.d, self.fx, home=self.home)
        self.assertEqual(g2.start(120, None, None, None), 0)          # the last run finished: a new one may start
        self.assertFalse(g2.fired())
        self.assertEqual(self.run_cmd("beat")[0], 0)
        self.assertEqual(g2.state()["own_addrs"], [])               # the last run's addresses not carried over


if __name__ == "__main__":
    unittest.main()
