#!/usr/bin/env python3
"""B431 / B432 (queue DO), the hub's half, under PRIVYHUB_MOVIE_MOVE (the line queue DM's row menu runs under).

- B431: a row's End from a device that does not play the game tells the playing device first ("Game ended from
  <name>", the save's slot when the END box's Save came first) on its stream screen's own read, and holds the stop
  until that device acknowledges or 1.5 s pass; then the ordinary stop (no hold, no recovery save, nothing paused).
  A device that never said `re=1` (an older build) is ended as today. The asker is answered "Ended on <name>".
- B432: a row's Load on a game that is playing: paused for it, loaded, resumed, one answer; a failed load resumes
  the game and says so; a load on a game already paused is today's.

    python3 -m unittest discover -s tests/b431_do -v

B429's rig (the real games plugin, broker and switch over fakes); the playing device's reads run on a second thread,
so the hold and its acknowledgement are real. Devices and names made up. What the devices' screens do is not shown.
"""
from __future__ import annotations

import importlib.util
import sys
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import remote_end  # noqa: E402
import row_load  # noqa: E402

_spec = importlib.util.spec_from_file_location("b429_rig_b431", ROOT / "tests/b429_dm/test_b429_row_menu.py")
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)
TV, TAB, PHONE = B.TV, B.TAB, B.PHONE      # PHONE plays the game in B429's rig; TAB uses the row


def tearDownModule():
    B.tearDownModule()


def rig(line=True):
    r = B.game_rig(line)
    emu = r.emu
    log = emu.log
    orig_pause, orig_resume = emu.pause, emu.resume

    def pause():
        log.append(("pause",))
        return orig_pause()

    def resume():
        log.append(("resume",))
        return orig_resume()

    emu.pause, emu.resume = pause, resume
    return r


def ends(r):
    return [x for x in r.rows("remote_end")]


def steps(r):
    return [x["step"] for x in ends(r)]


class Holder(threading.Thread):
    """The playing device's stream screen: reads `cast-status` (with `re=1` when it is this build) every 20 ms; on an
    "ended" notice it acknowledges at once (unless told not to)."""

    def __init__(self, r, who, ack=True, re=True):
        super().__init__(daemon=True)
        self.r, self.who, self.ack, self.re = r, who, ack, re
        self.seen = None
        self.stop_at_ack = None
        self.done = threading.Event()

    def run(self):
        q = {"re": "1"} if self.re else {}
        end_at = time.monotonic() + 5
        while not self.done.is_set() and time.monotonic() < end_at:
            note = self.r.post(self.who, "cast-status", **q).get("notice")
            if note and note.get("kind") == "ended" and self.seen is None:
                self.seen = note
                if self.ack:
                    self.stop_at_ack = [e[0] for e in self.r.emu.log].count("stop")
                    self.r.post(self.who, "cast-status", re="1", ack=note["request"])
                    return
            time.sleep(0.02)


def end_from_row(r, holder, **q):
    holder.start()
    time.sleep(0.05)                     # the holder's first `re=1` read is in
    t0 = time.monotonic()
    out = r.post(TAB, "stop", row="1", **q)
    took = time.monotonic() - t0
    holder.done.set()
    holder.join(2)
    return out, took


class RemoteEndTold(unittest.TestCase):
    def test_told_then_acknowledged_then_ended(self):
        r = rig()
        h = Holder(r, PHONE)
        out, took = end_from_row(r, h)
        self.assertNotIn("refused", out)
        self.assertEqual(steps(r), ["asked", "told", "acknowledged", "ended"])
        self.assertEqual(h.seen["text"], "Game ended from Tablet")
        self.assertEqual(h.stop_at_ack, 0)                      # nothing stopped before it was told
        self.assertEqual([e[0] for e in r.emu.log if e[0] in ("stop",)], ["stop"])
        self.assertEqual(out["ended_text"], "Ended on Phone")
        self.assertLess(took, remote_end.HOLD_S)               # the ack ended the hold, not the time-out
        asked = ends(r)[0]
        self.assertEqual((asked["from_class"], asked["to_class"]), ("handheld", "handheld"))

    def test_times_out_at_the_hold_and_ends_anyway(self):
        r = rig()
        r.p._switch.remote_end.hold_s = 0.3
        h = Holder(r, PHONE, ack=False)
        out, took = end_from_row(r, h)
        self.assertNotIn("refused", out)
        self.assertEqual(steps(r), ["asked", "told", "timed_out", "ended"])
        self.assertEqual(ends(r)[2]["told"], "told")
        self.assertGreaterEqual(took, 0.3)
        self.assertLess(took, 1.0)
        self.assertEqual([e[0] for e in r.emu.log].count("stop"), 1)

    def test_save_then_end_says_the_slot_to_both(self):
        r = rig()
        h = Holder(r, PHONE)
        out, _ = end_from_row(r, h, saved="2")
        self.assertEqual(h.seen["text"], "Game ended from Tablet. Saved to slot 2")
        self.assertEqual(out["ended_text"], "Ended on Phone. Saved to slot 2")
        self.assertEqual(ends(r)[0]["saved"], 2)
        for bad in ("0", "x", "", "100"):
            self.assertIsNone(remote_end.saved_slot(bad))

    def test_older_build_is_ended_as_today_no_notice_no_wait(self):
        r = rig()
        h = Holder(r, PHONE, re=False)
        out, took = end_from_row(r, h)
        self.assertNotIn("refused", out)
        self.assertIsNone(h.seen)                               # never told
        self.assertLess(took, 0.2)
        self.assertEqual(steps(r), ["asked", "timed_out", "ended"])
        self.assertEqual(ends(r)[1]["told"], "older_build")
        self.assertEqual([e[0] for e in r.emu.log].count("stop"), 1)

    def test_not_a_lost_link_nothing_held_saved_or_paused_after(self):
        r = rig()
        h = Holder(r, PHONE)
        end_from_row(r, h)
        self.assertNotIn("recovery_save", [e[0] for e in r.emu.log])
        self.assertFalse(r.emu.recovery)
        self.assertFalse(r.emu.paused)
        self.assertIsNone(r.emu.game)
        self.assertIsNone(r.p._cast_broker.owner)              # the rows lose the game at the next poll
        self.assertFalse(r.p._native_stream.active)
        self.assertEqual([x for x in r.p._recovery.rows if x["event"] in ("hold", "input_hold", "link_hold")], [])

    def test_the_owner_ending_its_own_game_and_the_line_absent_as_before(self):
        r = rig()
        r.post(PHONE, "stop", row="1")
        self.assertEqual(steps(r), [])
        r2 = rig(line=False)
        self.assertIsNone(r2.p._switch.remote_end)
        self.assertEqual(r2.post(TAB, "stop", row="1")["refused"], "not_owner")
        self.assertIsNone(r2.post(PHONE, "cast-status", re="1")["notice"])
        self.assertEqual(r2.rows("remote_end"), [])

    def test_an_ack_for_another_request_does_nothing(self):
        r = rig()
        r.p._switch.remote_end.hold_s = 0.2
        r.post(PHONE, "cast-status", re="1")

        def wrong():
            time.sleep(0.05)
            r.post(PHONE, "cast-status", re="1", ack="not-this-one")
        t = threading.Thread(target=wrong, daemon=True)
        t.start()
        r.post(TAB, "stop", row="1")
        t.join(1)
        self.assertIn("timed_out", steps(r))
        self.assertNotIn("acknowledged", steps(r))


class RowLoad(unittest.TestCase):
    def test_a_load_on_a_playing_game_pauses_loads_resumes(self):
        r = rig()
        out = r.post(TAB, "load-state", slot="1", row="1")
        self.assertTrue(out.get("ok", True))
        self.assertEqual([e[0] for e in r.emu.log if e[0] in ("pause", "load_state", "resume")],
                         ["pause", "load_state", "resume"])
        self.assertFalse(r.emu.paused)
        self.assertTrue(out["resumed"])
        self.assertEqual(out["text"], "Loaded slot 1 on Phone")
        note = r.post(PHONE, "cast-status")["notice"]
        self.assertEqual((note["kind"], note["text"]), ("said", "Loaded slot 1 from Tablet"))
        rl = [x["step"] for x in r.rows("row_load")]
        self.assertEqual(rl, ["paused", "resumed"])

    def test_a_failed_load_resumes_and_says_so(self):
        r = rig()

        def fail(*a, **k):
            r.emu.log.append(("load_state",))
            raise RuntimeError("No save state exists in Slot 3")
        r.emu.load_state = fail
        out = r.post(TAB, "load-state", slot="3", row="1")
        self.assertIs(out["ok"], False)
        self.assertTrue(out["resumed"])
        self.assertFalse(r.emu.paused)
        self.assertEqual(out["text"], "Couldn't load slot 3 on Phone. The game goes on as it was.")
        self.assertEqual([e[0] for e in r.emu.log if e[0] in ("pause", "load_state", "resume")],
                         ["pause", "load_state", "resume"])
        self.assertIsNone(r.post(PHONE, "cast-status")["notice"])   # nothing said on the playing device
        self.assertEqual([x["ok"] for x in r.rows("state_reply")], [False])

    def test_a_load_on_a_paused_game_unchanged(self):
        r = rig()
        r.emu.paused = True
        out = r.post(TAB, "load-state", slot="1", row="1")
        self.assertEqual([e[0] for e in r.emu.log if e[0] in ("pause", "load_state", "resume")], ["load_state"])
        self.assertTrue(r.emu.paused)
        self.assertNotIn("resumed", out)
        self.assertNotIn("text", out)
        self.assertEqual(r.rows("row_load"), [])

    def test_without_row_or_line_or_from_the_owner_unchanged(self):
        r = rig()
        r.post(PHONE, "load-state", slot="1", row="1")      # the owner (its own game): today's load
        r.post(PHONE, "load-state", slot="1")
        self.assertEqual([e[0] for e in r.emu.log if e[0] in ("pause", "load_state", "resume")],
                         ["load_state", "load_state"])
        r2 = rig(line=False)
        self.assertEqual(r2.post(TAB, "load-state", slot="1", row="1")["refused"], "not_owner")
        self.assertEqual(r2.rows("row_load"), [])

    def test_the_words(self):
        self.assertTrue(row_load.playing({"active": True, "paused": False}))
        self.assertFalse(row_load.playing({"active": True, "paused": True}))
        self.assertFalse(row_load.playing({"active": False, "paused": False}))


if __name__ == "__main__":
    unittest.main()
