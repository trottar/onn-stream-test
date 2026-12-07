#!/usr/bin/env python3
"""Queue DF, the hub's first two: B389 a switch never touches the recovery save (under PRIVYHUB_SWITCH_SAVE_ASIDE);
B390 Switch here that would pull a game from a device whose polls do not say `sw=1` is refused at once, in words.

    python3 -m unittest discover -s tests/b388_df -p 'test_b389_b390.py' -v

B346's rig (the real games plugin, the real broker on a hand-driven clock, the real switch over a fake emulator) for the
routing, and the real EmulatorManager on a temp project folder (the capture and the PS2 / GameCube saves stubbed) for
the files: the user's recovery save hashed before a switch and after it, the move done or given back. Devices, games
and files made up; temp folders removed at exit.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import cast  # noqa: E402
import switch  # noqa: E402
from games import emulator_manager as em  # noqa: E402
import ps2_session as ps2  # noqa: E402

_spec = importlib.util.spec_from_file_location("b346_rig", ROOT / "tests/b346_switch/test_switch.py")
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)

TV, TAB, PHONE = S.TV, S.TAB, S.PHONE
G1 = S.G1
ASIDE = {"PRIVYHUB_SWITCH_SAVE_ASIDE": "1"}
ASIDE_INFLIGHT = {**ASIDE, "PRIVYHUB_SWITCH_INFLIGHT": "1"}
_TEMP: list[Path] = []


def tearDownModule():
    S.tearDownModule()
    for p in _TEMP:
        shutil.rmtree(p, ignore_errors=True)


def rig(environ, owner=PHONE, owner_sw=True):
    r = S.Rig(on=True)
    r.p._switch = switch.Switch(r.p._cast_broker, r.p._recovery._log, environ=environ)
    for d in S.DEVICES:
        r.poll(d, sw=(owner_sw if d == owner else True))
    r.launch(owner, G1)
    r.ready(owner)
    r.emu.log.clear()
    return r


def wait_kept(r):
    for _ in range(100):
        if any(x["step"] == "switch_kept" for x in r.rows("switch")):
            return
        time.sleep(0.01)


def recovery_calls(r):
    return [e for e in r.emu.log if e[0] in ("recovery_save", "recovery_discard")]


# ---- B389: the routing --------------------------------------------------------------------------------------------

class B389Routing(unittest.TestCase):
    def test_done_the_switch_uses_its_own_save_and_discard_only(self):
        r = rig(ASIDE)
        r.emu.recovery = True                                    # the user's own recovery save, there before
        self.assertTrue(r.post(TAB, "cast-switch")["ok"])
        wait_kept(r)
        r.launch(TAB, G1)
        self.assertEqual(r.ready(TAB)["cast_move"]["state"], "done")
        self.assertEqual(recovery_calls(r), [])                  # never written, replaced or deleted
        self.assertTrue(r.emu.recovery)
        self.assertIn(("switch_save",), r.emu.log)
        self.assertIn(("switch_discard",), r.emu.log)            # its own discard at the move's done

    def test_given_back_the_first_devices_resume_discards_only_the_switchs_save(self):
        r = rig(ASIDE)
        r.emu.recovery = True
        r.post(TAB, "cast-switch")
        wait_kept(r)
        r.clock.t += cast.MOVE_S + 1                              # no picture: the move fails, the game goes back
        r.post(PHONE, "cast-status")
        r.ready(PHONE)                                            # the first device's RESUME
        self.assertEqual(recovery_calls(r), [])
        self.assertTrue(r.emu.recovery)
        self.assertIn(("switch_discard",), r.emu.log)

    def test_dont_save_after_a_failed_switch_drops_only_the_switchs_save(self):
        r = rig(ASIDE_INFLIGHT)
        r.emu.recovery = True
        r.post(TAB, "cast-switch")
        wait_kept(r)
        r.clock.t += cast.MOVE_S + 1
        r.post(PHONE, "stop")
        self.assertNotIn(("recovery_discard",), r.emu.log)
        self.assertIn(("switch_discard",), r.emu.log)

    def test_a_move_keeps_todays_recovery_save_and_absent_is_today(self):
        r = rig({})
        r.post(TAB, "cast-switch")                               # without SAVE_ASIDE: today's kept save
        self.assertIn(("recovery_save",), r.emu.log)
        self.assertNotIn(("switch_save",), r.emu.log)
        r2 = rig(ASIDE)
        r2.post(PHONE, "cast-move", target="dev-tab")             # a move under SAVE_ASIDE: since B401 (queue DG)
        self.assertNotIn(("recovery_save",), r2.emu.log)         # its kept save is in the switch's own place too
        self.assertIn(("switch_save",), r2.emu.log)


# ---- B389: the files, on the real EmulatorManager ------------------------------------------------------------------

class _Proc:
    def poll(self):
        return None


def _hashes(root: Path) -> dict[str, str]:
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file() and ".switch" not in p.name
            and p.name != "privyhub_switch_save.json"}


def manager(kind="retroarch"):
    proj = Path(tempfile.mkdtemp(prefix="b389_proj_")).resolve()
    _TEMP.append(proj)
    saves = proj / "data/games/retroarch/states"
    saves.mkdir(parents=True)
    m = em.EmulatorManager(proj)
    m.process = _Proc()
    m._refresh_process = lambda: None
    m._launch_kind = kind
    m._party_stash = None
    m.active_game = {"id": "game-a"}
    m._active_game_state_identity = lambda: {"game_key": "key-a", "game_title": "A game"}
    slot0 = saves / "Game A.state"

    def capture(**_):
        slot0.write_bytes(b"slot0-now-" + bytes(str(time.monotonic()), "ascii"))
        return {"source": slot0, "source_diag": m._state_file_diagnostic(slot0)}

    m._capture_slot0_state = capture
    return m, proj, saves


def user_recovery(m, proj, saves, stem="Game A"):
    """The user's own recovery save (its file, picture and the index), written as the hub writes one."""
    f = saves / f"{stem}.state.recovery"
    f.write_bytes(b"the user's own recovery save")
    Path(str(f) + ".png").write_bytes(b"picture")
    m._write_recovery_index({"schema": "privyhub_recovery_save_v1", "saved_at": "2026-12-06T06:54:21Z",
                             "state_file": str(f.relative_to(proj)), "game_id": "game-x", "game_key": "key-x"})


class B389Files(unittest.TestCase):
    def _round(self, m, proj, saves):
        before = _hashes(proj / "data/games/retroarch")
        kept = m.save_switch_state()
        self.assertTrue(kept["ok"])
        self.assertTrue(kept["state_file"].endswith(".switch"))
        self.assertTrue((proj / kept["state_file"]).is_file())
        mid = _hashes(proj / "data/games/retroarch")
        m.discard_switch_state()
        after = _hashes(proj / "data/games/retroarch")
        self.assertFalse((proj / kept["state_file"]).exists())
        self.assertFalse((proj / em.EmulatorManager.SWITCH_INDEX_PATH).exists())
        return before, mid, after

    def test_another_games_recovery_save_byte_for_byte_the_same(self):
        m, proj, saves = manager()
        user_recovery(m, proj, saves, stem="Game X")
        before, mid, after = self._round(m, proj, saves)
        rec = {k: v for k, v in before.items() if "recovery" in k}
        self.assertEqual(len(rec), 3)                             # the index, the file, its picture
        self.assertEqual({k: v for k, v in after.items() if "recovery" in k}, rec)
        self.assertEqual({k: v for k, v in mid.items() if "recovery" in k}, rec)

    def test_this_games_own_recovery_save_the_same_too(self):
        m, proj, saves = manager()
        user_recovery(m, proj, saves, stem="Game A")             # the same game's: its .recovery beside slot 0
        before, _, after = self._round(m, proj, saves)
        rec = {k: v for k, v in before.items() if "recovery" in k}
        self.assertEqual({k: v for k, v in after.items() if "recovery" in k}, rec)
        self.assertEqual(m.recovery_state_detail().get("state_file"), "data/games/retroarch/states/Game A.state.recovery")

    def setUp(self):
        self._mod = em._ps2
        em._ps2 = ps2                    # PRIVYHUB_PS2's module, as the live hub has it

    def tearDown(self):
        em._ps2 = self._mod

    def test_ps2_the_scratch_slot_never_the_recovery_slot(self):
        m, proj, saves = manager("pcsx2")
        user_recovery(m, proj, saves, stem="Game X")
        folder = m._project_path(em._ps2.DATA_DIR) / "sstates"
        folder.mkdir(parents=True, exist_ok=True)
        rec8 = folder / "GAME.08.p2s"
        rec8.write_bytes(b"the user's PS2 recovery (slot 8)")
        asked = []

        class PS2:
            def ensure_pine_pause(self):
                pass

            def state_message(self, msg, slot):
                asked.append(slot)
                (folder / f"GAME.{slot:02d}.p2s").write_bytes(b"scratch now")
                return em._ps2.PINE_OK

            def wait_state_file(self, folder_, slot, before, bound=0):
                return folder / f"GAME.{slot:02d}.p2s", 0.1

        m._ps2 = PS2()
        h8 = hashlib.sha256(rec8.read_bytes()).hexdigest()
        before, _, after = self._round(m, proj, saves)
        self.assertEqual(asked, [em._ps2.SCRATCH_SLOT])
        self.assertNotEqual(em._ps2.SCRATCH_SLOT, em._ps2.RECOVERY_SLOT)
        self.assertEqual(hashlib.sha256(rec8.read_bytes()).hexdigest(), h8)
        self.assertEqual({k: v for k, v in after.items() if "recovery" in k},
                         {k: v for k, v in before.items() if "recovery" in k})

    def test_discard_with_no_switch_save_touches_nothing(self):
        m, proj, saves = manager()
        user_recovery(m, proj, saves)
        before = _hashes(proj)
        self.assertFalse(m.discard_switch_state()["removed"])
        self.assertEqual(_hashes(proj), before)

    def test_a_tampered_switch_index_never_deletes_a_recovery_file(self):
        m, proj, saves = manager()
        user_recovery(m, proj, saves)
        idx = proj / em.EmulatorManager.SWITCH_INDEX_PATH
        idx.write_text(json.dumps({"state_file": "data/games/retroarch/states/Game A.state.recovery"}))
        before = {k: v for k, v in _hashes(proj).items() if "recovery" in k}
        m.discard_switch_state()
        self.assertEqual({k: v for k, v in _hashes(proj).items() if "recovery" in k}, before)


# ---- B390: a pull from a device on an older build ----------------------------------------------------------------

class B390HolderNeedsUpdate(unittest.TestCase):
    def test_refused_at_once_in_words_nothing_paused(self):
        for environ in ({}, ASIDE_INFLIGHT):
            r = rig(environ, owner=TV, owner_sw=False)           # the TV box's app knows casts, not the switch
            out = r.post(PHONE, "cast-switch")
            self.assertFalse(out["ok"])
            self.assertEqual(out["refused"], "holder_needs_update")
            self.assertEqual(out["text"], "Living room's PrivyHub needs updating before its game can be switched "
                                          "here. End the game there, or use Move to on Living room.")
            self.assertFalse(r.emu.paused)
            self.assertEqual(r.emu.log, [])                       # nothing paused, saved or stopped
            row = r.rows("switch")[-1]
            self.assertEqual((row["step"], row["reason"]), ("switch_refused", "holder_needs_update"))
            self.assertNotIn("busy", repr(r.post(PHONE, "cast-switch")))   # no move left open: never "busy"
            self.assertTrue(r.get(TV, "status")["cast"]["owned_here"])

    def test_play_on_and_move_to_that_device_as_today(self):
        r = rig({}, owner=PHONE)
        r.poll(TV, sw=False)
        self.assertTrue(r.post(PHONE, "cast-move", target="dev-tv")["ok"])   # Move to the old-build TV box (B372)

    def test_a_pull_between_two_switch_aware_devices_as_today(self):
        r = rig({}, owner=TAB)
        out = r.post(PHONE, "cast-switch")
        self.assertTrue(out["ok"])
        self.assertNotIn("holder_needs_update", [x.get("reason") for x in r.rows("switch")])

    def test_a_holder_not_seen_since_the_start_is_let_through_as_before(self):
        r = rig({}, owner=TAB)
        r.p._switch.capable.discard("dev-tab")
        r.p._cast_broker._seen.pop("dev-tab", None)
        self.assertTrue(r.post(PHONE, "cast-switch")["ok"])


if __name__ == "__main__":
    unittest.main()
