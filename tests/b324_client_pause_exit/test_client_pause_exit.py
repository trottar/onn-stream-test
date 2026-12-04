#!/usr/bin/env python3
"""B324 (queue CR): the pause that stuck (`PRIVYHUB_CLIENT_PAUSE_EXIT=1`).

    python3 -m unittest discover -s tests/b324_client_pause_exit -v

The real recovery (its log in a scratch folder), fake pause / resume callbacks; the night's rows (2026-12-03
22:35:33Z, the tablet) on a made-up clock: seconds after 22:35:00Z.
"""

from __future__ import annotations

import json
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import client_pause_exit as cpe_mod  # noqa: E402
from games import link_drop_recovery as ldr  # noqa: E402


class Rig:
    def __init__(self, on=True):
        self.tmp = tempfile.TemporaryDirectory()
        self.calls: list[str] = []
        self.rec = ldr.LinkDropRecovery(
            Path(self.tmp.name),
            pause_game=lambda: self.calls.append("pause"),
            resume_game=lambda: self.calls.append("resume"),
            save_recovery_state=lambda: {},
            restart_encoder=lambda: {},
            full_start_encoder=lambda: {},
            stream_active=lambda: True,
            end_session=lambda: None,
            client_packet_age_ms=lambda: 20.0,
            recovery_save_detail=lambda: {},
        )
        self.cpe = cpe_mod.wire(self.rec, {"PRIVYHUB_CLIENT_PAUSE_EXIT": "1"} if on else {})
        with self.rec._lock:
            self.rec._state = ldr.STATE_PLAYING

    def rows(self, event=None):
        p = self.rec.log_path()
        if not p.exists():
            return []
        out = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
        return [r for r in out if event is None or r["event"] == event]

    def hb(self, now, seq_elapsed, frames, age):
        self.cpe.note_heartbeat({"elapsed_ms": seq_elapsed, "rendered_frames": frames, "last_output_age_ms": age}, now)


# 12-03, the tablet: (received s after 22:35:00, elapsed_ms, rendered_frames, last_output_age_ms) in arrival order
BEFORE = [(33.023, 178983, 8503, 36881)]
HELD = [(33.132, 144134, 8503, 2033), (33.165, 172809, 8503, 30707), (33.191, 154380, 8503, 12279),
        (33.203, 146185, 8503, 4084), (33.206, 166679, 8503, 24578)]
AFTER = [(34.739, 181036, 8600, 43), (36.696, 183061, 8705, 2), (38.722, 185082, 8825, 22),
         (40.733, 187104, 8947, 2), (42.757, 189126, 9068, 4)]
RESUMED_AT = 33.138
REPORT_AT, REPORT_AGE = 33.278, 1000.0


class Config(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(cpe_mod.parse(None), (False, None))
        self.assertEqual(cpe_mod.parse(" "), (False, None))
        self.assertEqual(cpe_mod.parse("1"), (True, None))
        self.assertFalse(cpe_mod.parse("yes")[0])

    def test_absent_is_today(self):
        r = Rig(on=False)
        self.assertIsNone(r.cpe)
        self.assertIsNone(r.rec._client_pause_exit)
        self.assertEqual(r.rows("client_pause_exit_config"), [])
        r.rec._log("resumed", from_state="PAUSED_RECOVERING")
        r.rec.note_client_desync("output_silence", 1000.0)          # 140 ms later on 12-03: paused, as today
        self.assertEqual(r.rec.current_state(), ldr.STATE_PAUSED_RECOVERING)
        self.assertEqual(r.calls, ["pause"])

    def test_wrong_value_one_row_and_off(self):
        r = Rig(on=False)
        self.assertIsNone(cpe_mod.wire(r.rec, {"PRIVYHUB_CLIENT_PAUSE_EXIT": "on"}))
        self.assertTrue(r.rows("client_pause_exit_config")[0]["ignored"])

    def test_plugin_imports_only_with_the_flag(self):
        src = (ROOT / "companion" / "plugins" / "games.py").read_text()
        self.assertIn('if (os.environ.get("PRIVYHUB_CLIENT_PAUSE_EXIT") or "").strip():\n    import client_pause_exit',
                      src)
        self.assertIn("_client_pause_exit.wire(self._recovery, os.environ)", src)


class TheNight(unittest.TestCase):
    def test_the_stale_report_is_held_then_dropped(self):
        r = Rig()
        for t, e, f, a in BEFORE:
            r.hb(t, e, f, a)
        r.cpe.note_resumed(RESUMED_AT)
        self.assertFalse(r.cpe.take_report(r.rec, "output_silence", REPORT_AGE, REPORT_AT))
        self.assertEqual(r.rows("client_report_held")[0]["since_resume_ms"], 140)
        for t, e, f, a in HELD:      # the held heartbeats: late and out of order, ignored
            r.hb(t, e, f, a)
            self.assertFalse(r.cpe.tick(r.rec, t))
        t, e, f, a = AFTER[0]
        r.hb(t, e, f, a)
        self.assertFalse(r.cpe.tick(r.rec, t + 0.1))
        self.assertEqual(r.rows("client_report_dropped")[0]["why"], "client_showing")
        self.assertEqual(r.rec.current_state(), ldr.STATE_PLAYING)
        self.assertEqual(r.calls, [])           # never paused: the game ran on (12-03: paused 11.6 s, then backed out)

    def test_the_report_through_the_recovery_is_held(self):
        r = Rig()
        r.rec._log("resumed", from_state="PAUSED_RECOVERING")   # the resume at the pad's return
        r.rec.note_client_desync("output_silence", REPORT_AGE)   # 140 ms later on 12-03
        self.assertEqual(r.rec.current_state(), ldr.STATE_PLAYING)
        self.assertEqual(r.calls, [])
        self.assertEqual(len(r.rows("client_report_held")), 1)

    def test_the_pause_taken_leaves_once_the_client_shows_pictures(self):
        # the same rows, the report taken (as today): two showing heartbeats after the pause, then the exit
        r = Rig()
        for t, e, f, a in BEFORE:
            r.hb(t, e, f, a)
        self.assertTrue(r.cpe.take_report(r.rec, "output_silence", REPORT_AGE, REPORT_AT))
        r.rec._enter_recovery(trigger="client_output_silence", age_ms=REPORT_AGE)
        for t, e, f, a in HELD:
            r.hb(t, e, f, a)
        r.hb(*AFTER[0])
        self.assertFalse(r.cpe.tick(r.rec, AFTER[0][0] + 0.1))      # one is not yet plain
        r.hb(*AFTER[1])
        self.assertTrue(r.cpe.tick(r.rec, AFTER[1][0] + 0.1))       # 22:35:36.8Z: 3.5 s after the pause
        self.assertEqual(r.rec.current_state(), ldr.STATE_PLAYING)
        self.assertEqual(r.calls, ["pause", "resume"])
        row = r.rows("resumed")[-1]
        self.assertEqual(row["via"], "client_showing")
        self.assertEqual(row["showing_heartbeats"], 2)


class TheBounds(unittest.TestCase):
    def test_a_held_report_with_no_picture_is_taken_late(self):
        r = Rig()
        r.hb(30.0, 100_000, 500, 10)
        r.cpe.note_resumed(31.0)
        self.assertFalse(r.cpe.take_report(r.rec, "output_silence", 1000.0, 31.2))
        r.hb(32.0, 102_000, 500, 2000)                              # still nothing shown
        self.assertFalse(r.cpe.tick(r.rec, 34.1))
        self.assertTrue(r.cpe.tick(r.rec, 34.2))                    # 3 s held: the pause, as today
        self.assertEqual(r.rec.current_state(), ldr.STATE_PAUSED_RECOVERING)
        self.assertEqual(r.calls, ["pause"])
        self.assertEqual(r.rows("desync_pause")[-1]["trigger"], "client_output_silence")
        self.assertEqual(len(r.rows("client_report_taken_late")), 1)

    def test_a_silence_after_the_resume_is_taken_at_once(self):
        r = Rig()
        r.cpe.note_resumed(31.0)
        self.assertTrue(r.cpe.take_report(r.rec, "output_silence", 1000.0, 32.5))   # 1.5 s after > 1.0 s age
        self.assertTrue(r.cpe.take_report(r.rec, "output_silence", 1000.0, 33.0))   # no resume at all before: taken
        self.assertEqual(r.rows("client_report_held"), [])

    def test_no_exit_from_other_pauses(self):
        r = Rig()
        r.rec._enter_recovery(trigger="controller_silence", age_ms=1200.0)
        r.hb(1.0, 1000, 10, 5); r.hb(3.0, 3000, 130, 5); r.hb(5.0, 5000, 250, 5)
        self.assertFalse(r.cpe.tick(r.rec, 5.1))
        self.assertEqual(r.rec.current_state(), ldr.STATE_PAUSED_RECOVERING)

    def test_a_frozen_picture_is_not_showing(self):
        r = Rig()
        r.cpe.take_report(r.rec, "output_silence", 1000.0, 0.5)
        r.rec._enter_recovery(trigger="client_output_silence", age_ms=1000.0)
        r.hb(1.0, 1000, 10, 5); r.hb(3.0, 3000, 10, 5); r.hb(5.0, 5000, 10, 5)     # frames not rising
        self.assertFalse(r.cpe.tick(r.rec, 5.1))
        r.hb(7.0, 7000, 100, 900); r.hb(9.0, 9000, 200, 900)                         # a picture too old
        self.assertFalse(r.cpe.tick(r.rec, 9.1))
        self.assertEqual(r.rec.current_state(), ldr.STATE_PAUSED_RECOVERING)

    def test_old_showing_heartbeats_say_nothing_about_now(self):
        r = Rig()
        r.cpe.take_report(r.rec, "output_silence", 1000.0, 0.5)
        r.rec._enter_recovery(trigger="client_output_silence", age_ms=1000.0)
        r.hb(1.0, 1000, 10, 5); r.hb(3.0, 3000, 130, 5); r.hb(5.0, 5000, 250, 5)
        self.assertFalse(r.cpe.tick(r.rec, 8.1))                    # the newest showing one 3.1 s old
        self.assertTrue(r.cpe.tick(r.rec, 7.9))


if __name__ == "__main__":
    unittest.main()
