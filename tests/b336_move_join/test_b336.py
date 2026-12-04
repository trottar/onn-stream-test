#!/usr/bin/env python3
"""B336-B337: a move's second device joins the kept game; what a move does to the files a user can load.

    python3 -m unittest discover -s tests/b336_move_join -v

B332's move tests passed because their stand-in emulator (`tests/b332_cast/test_cast.py` `Emu.launch`) took a
second launch of the running title as a no-op ("same") -- the real manager refuses it ("A PrivyHub game session is
already running"), which is what the proof's case 7 hit. Here the same rig (the real games plugin, its real launch /
ready paths, the real broker) runs over `ManagerLike`, which refuses a second start exactly as the manager does
(`emulator_manager.EmulatorManager.launch`: `self.process is not None` -> that EmulatorError), and keeps its save
files on disk the way the manager does: slots 1-3 and their index (what a user can load or see), slot 0 (`<stem>.state`
and its picture, RetroArch's own working file that every SAVE, LOAD and recovery save goes through) and the recovery
copy. No address, title or game id in a row.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import cast  # noqa: E402
from games.emulator_manager import EmulatorError, EmulatorManager  # noqa: E402

_spec = importlib.util.spec_from_file_location("b332_rig", ROOT / "tests/b332_cast/test_cast.py")
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)

TV, TAB, G1, G2 = R.TV, R.TAB, R.G1, R.G2


class ManagerLike(R.Emu):
    """The manager's refusal of a second start, and its save files on disk."""

    def __init__(self, root: Path):
        super().__init__()
        self.root = root
        self.starts = 0
        self.loads: list[int] = []
        stem = root / "game_one"
        self.user_files = [Path(f"{stem}.slot{n}.state") for n in (1, 2, 3)]
        self.user_files += [Path(f"{p}.png") for p in self.user_files] + [root / "privyhub_state_slots.json"]
        for i, p in enumerate(self.user_files):
            p.write_bytes(f"user file {i}".encode())
        self.slot0 = Path(f"{stem}.state")
        self.slot0_png = Path(f"{stem}.state.png")
        self.kept = Path(f"{stem}.state.privyhub_recovery")
        self.slot0.write_bytes(b"slot 0 before")
        self.slot0_png.write_bytes(b"slot 0 picture before")
        self._n = 0

    def launch(self, game, **kw):
        if self.game is not None:                      # EmulatorManager.launch: `if self.process is not None`
            raise EmulatorError(cast.MANAGER_BUSY)
        self.starts += 1
        return super().launch(game, **kw)

    def load_state(self, slot):
        self.loads.append(slot)
        raise AssertionError("a slot was loaded")

    def save_recovery_state(self):
        # the manager's way (SAVE_STATE slot 0, then a copy to the recovery file): slot 0 is rewritten
        self._n += 1
        self.slot0.write_bytes(f"slot 0 at move {self._n}".encode())
        self.slot0_png.write_bytes(f"slot 0 picture at move {self._n}".encode())
        self.kept.write_bytes(self.slot0.read_bytes())
        return super().save_recovery_state()

    def discard_recovery_state(self):
        self.kept.unlink(missing_ok=True)
        return super().discard_recovery_state()


def hashes(paths):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


class Rig(R.Rig):
    def __init__(self, root: Path):
        super().__init__(on=True)
        self.p._emulator = ManagerLike(root)

    def stream_start(self, who):
        return self.post(who, "native-stream-start")


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.r = Rig(Path(self._tmp.name))
        self.emu = self.r.emu
        self.r.poll(TV, "tv")
        self.r.poll(TAB, "handheld")

    def tearDown(self):
        self._tmp.cleanup()
        cast.set_caller(None)

    def play(self, who):
        out = self.r.launch(who, G1)
        self.assertTrue(out["active"])
        self.r.ready(who)

    def move(self, src, dst, dst_cls):
        out = self.r.post(src, "cast-move", target=dst.client_id)
        self.assertTrue(out["ok"], out)
        pick = self.r.poll(dst, dst_cls)["pickup"]
        self.assertEqual(pick["kind"], "move")
        return out

    def join(self, who):
        """The app's way on a picked-up move: its own launch of the same title (MainActivity castOnPickup)."""
        controllers = len([e for e in self.r.p._native_stream.log if e[0] == "controller"])
        out = self.r.launch(who, G1)
        self.assertTrue(out["ok"] and out["active"] and out["paused"] and out["cast_joined"], out)
        self.assertEqual(len([e for e in self.r.p._native_stream.log if e[0] == "controller"]), controllers + 1)
        return out


class StandIn(unittest.TestCase):
    def test_the_stand_in_refuses_as_the_manager_does(self):
        with tempfile.TemporaryDirectory() as d:
            emu = ManagerLike(Path(d))
            emu.launch(G1)
            with self.assertRaises(EmulatorError) as cm:
                emu.launch(G1)
            self.assertEqual(str(cm.exception), "A PrivyHub game session is already running")

    def test_the_manager_line_is_the_managers(self):
        src = (ROOT / "companion/games/emulator_manager.py").read_text()
        self.assertIn('"A PrivyHub game session is already running"', src)


class MoveJoins(Base):
    def _done(self, dst):
        self.assertEqual(self.emu.starts, 1)                          # no second emulator, no restart
        self.assertEqual([e for e in self.emu.log if e[0] == "stop"], [])
        self.assertEqual(self.emu.loads, [])                          # no slot load
        self.assertTrue(self.emu.paused)                              # resumes only when its picture is up
        self.assertFalse(self.r.get(dst, "status")["cast"]["owned_here"])
        rd = self.r.ready(dst)
        self.assertEqual(rd["cast_move"]["state"], "done")
        self.assertFalse(self.emu.paused)
        self.assertFalse(self.emu.kept.exists())
        self.assertTrue(self.r.get(dst, "status")["cast"]["owned_here"])

    def test_handheld_to_tv(self):
        self.play(TAB)
        self.move(TAB, TV, "tv")
        self.join(TV)
        self._done(TV)

    def test_tv_to_handheld(self):
        self.play(TV)
        self.move(TV, TAB, "handheld")
        self.join(TAB)
        self._done(TAB)

    def test_there_and_back(self):
        self.play(TAB)
        self.move(TAB, TV, "tv")
        self.join(TV)
        self.r.ready(TV)
        self.r.poll(TAB, "handheld")
        self.move(TV, TAB, "handheld")
        self.join(TAB)
        self.assertEqual(self.r.ready(TAB)["cast_move"]["state"], "done")
        self.assertEqual(self.emu.starts, 1)

    def test_same_title_taken_over_by_the_answer_joins_too(self):
        self.play(TAB)
        self.assertIn("ownership", self.r.launch(TV, G1))             # asked first
        out = self.r.launch(TV, G1, take_over="1")
        self.assertTrue(out["cast_joined"])
        self.assertEqual(self.emu.starts, 1)
        self.assertTrue(self.r.get(TV, "status")["cast"]["owned_here"])
        self.assertEqual(self.r.post(TAB, "cast-status")["notice"]["text"], "Moved to Living room")

    def test_a_different_title_during_the_move_is_the_question(self):
        self.play(TAB)
        self.move(TAB, TV, "tv")
        out = self.r.launch(TV, G2)
        self.assertTrue(out["ownership"]["question"])
        self.assertFalse(out["ownership"]["same_title"])
        self.assertEqual(self.emu.game, "g-one")
        self.assertEqual(self.emu.starts, 1)

    def test_a_failed_move_then_the_tv_is_asked_and_the_first_resumes(self):
        self.play(TAB)
        self.move(TAB, TV, "tv")
        self.r.clock.t += cast.MOVE_S + 1
        self.assertTrue(self.r.post(TAB, "cast-status")["notice"]["resume"])
        self.assertIn("ownership", self.r.launch(TV, G1))
        self.r.ready(TAB)                                             # RESUME: the first device's stream again
        self.assertFalse(self.emu.paused)
        self.assertFalse(self.emu.kept.exists())
        self.assertEqual(self.emu.starts, 1)


class Words(Base):
    def test_the_managers_line_never_reaches_a_screen(self):
        self.play(TAB)
        with self.assertRaises(RuntimeError) as cm:
            self.r.launch(TAB, G1)                                    # the owner's own second start of its game
        self.assertEqual(str(cm.exception), cast.BUSY_WORDS)
        self.assertNotIn("session is already running", str(cm.exception))

    def test_a_join_after_the_game_ended_says_so(self):
        self.play(TAB)
        self.move(TAB, TV, "tv")
        self.emu.game = None                                          # ended between the check and the join
        with self.assertRaises(RuntimeError) as cm:
            self.r.p._cast_join(TV, "g-one", "client", owns_now=False)
        self.assertEqual(str(cm.exception), cast.GONE_WORDS)

    def test_rows_carry_no_title_or_id(self):
        self.play(TAB)
        self.move(TAB, TV, "tv")
        self.join(TV)
        self.r.ready(TV)
        rows = self.r.cast_rows()
        self.assertIn("move_joined", [r["step"] for r in rows])
        text = json.dumps(rows)
        for secret in ("g-one", "Game One", "client"):
            self.assertNotIn(secret, text)


class Absent(unittest.TestCase):
    """No flag: a second start of the running title is today's -- the manager's refusal, raised as it was."""

    def test_today(self):
        with tempfile.TemporaryDirectory() as d:
            r = R.Rig(on=False)
            r.p._emulator = ManagerLike(Path(d))
            r.launch(TAB, G1)
            with self.assertRaises(Exception) as cm:                 # handle_post re-raises it as RuntimeError
                r.launch(TV, G1)
            self.assertEqual(str(cm.exception), cast.MANAGER_BUSY)
            self.assertNotIn("cast_joined", json.dumps(r.p._recovery.rows))


class SlotZero(Base):
    """B337: slot 0 is the hub's scratch; every file a user can load or see keeps its hash across a move."""

    def test_a_user_cannot_load_or_see_slot_0(self):
        self.assertEqual(EmulatorManager.SAVE_STATE_SLOTS, (1, 2, 3))
        m = object.__new__(EmulatorManager)
        with self.assertRaises(EmulatorError):
            m._normalize_save_state_slot(0)

    def test_user_files_same_across_a_move(self):
        before = hashes(self.emu.user_files)
        self.play(TAB)
        self.move(TAB, TV, "tv")
        self.join(TV)
        self.r.ready(TV)
        self.assertEqual(hashes(self.emu.user_files), before)
        # named as scratch: slot 0 and its picture are rewritten by the move's recovery save, as by any SAVE or LOAD
        self.assertNotEqual(self.emu.slot0.read_bytes(), b"slot 0 before")

    def test_user_files_same_across_a_failed_move_and_resume(self):
        before = hashes(self.emu.user_files)
        self.play(TAB)
        self.move(TAB, TV, "tv")
        self.r.clock.t += cast.MOVE_S + 1
        self.r.post(TAB, "cast-status")
        self.r.ready(TAB)
        self.assertEqual(hashes(self.emu.user_files), before)
        self.assertFalse(self.emu.kept.exists())


if __name__ == "__main__":
    unittest.main()
