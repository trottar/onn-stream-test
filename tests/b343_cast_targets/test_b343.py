#!/usr/bin/env python3
"""B343 (queue CW): the hub's row when a device becomes a target and when it stops being one (`PRIVYHUB_CAST=1`).

    python3 -m unittest discover -s tests/b343_cast_targets -v

The real broker on a hand-driven clock; its rows caught. At most one row per change, never one per poll; nothing a
device is offered or answered changes.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import cast  # noqa: E402

TV = cast.Caller("session", "dev-tv", "Living room")
TAB = cast.Caller("session", "dev-tab", "Tablet")
LEGACY = cast.Caller("legacy", "legacy-lan", "")


class Clock:
    def __init__(self) -> None:
        self.t = 1000.0

    def __call__(self) -> float:
        return self.t


class B343TargetRows(unittest.TestCase):
    def setUp(self) -> None:
        self.rows: list[dict] = []
        self.clock = Clock()
        self.b = cast.CastBroker(lambda event, **f: self.rows.append({"event": event, **f}), clock=self.clock)

    def steps(self, step: str | None = None) -> list[dict]:
        return [r for r in self.rows if r["event"] == "cast" and (step is None or r["step"] == step)]

    def poll_every_second(self, caller, n, cls="tv", menu=True, takes=True):
        out = []
        for _ in range(n):
            out.append(self.b.poll(caller, cls, menu, takes))
            self.clock.t += 1.0
        return out

    def test_one_row_on_and_none_per_poll(self):
        self.poll_every_second(TV, 30)
        on = self.steps("target_on")
        self.assertEqual(len(on), 1)
        self.assertEqual(on[0]["class"], "tv")
        self.assertEqual(on[0]["name"], "Living room")
        self.assertTrue(on[0]["takes"])
        self.assertEqual(len(self.steps()), 1)   # thirty polls, one row

    def test_menu_left_and_back(self):
        self.poll_every_second(TV, 3)
        self.poll_every_second(TV, 3, menu=False)
        self.poll_every_second(TV, 3)
        self.assertEqual([(r["step"], r.get("why")) for r in self.steps()],
                         [("target_on", None), ("target_off", "menu_left"), ("target_on", None)])

    def test_takes_off(self):
        self.poll_every_second(TV, 2)
        self.poll_every_second(TV, 2, takes=False)
        self.assertEqual([(r["step"], r.get("why")) for r in self.steps()],
                         [("target_on", None), ("target_off", "takes_off")])

    def test_never_a_target_never_a_row(self):
        self.poll_every_second(TV, 5, takes=False)
        self.poll_every_second(TAB, 5, cls="handheld", menu=False)
        self.assertEqual(self.steps(), [])

    def test_no_poll_three_seconds_said_with_its_age(self):
        self.poll_every_second(TV, 2)
        self.clock.t += cast.MENU_FRESH_S + 4.0            # the TV went quiet; the tablet's poll sweeps
        self.b.poll(TAB, "handheld", True, True)
        off = self.steps("target_off")
        self.assertEqual(len(off), 1)
        self.assertEqual(off[0]["why"], "no_poll")
        self.assertGreater(off[0]["last_poll_age_s"], cast.MENU_FRESH_S)
        self.b.poll(TAB, "handheld", True, True)
        self.assertEqual(len(self.steps("target_off")), 1)  # said once

    def test_unpaired_never_seen(self):
        self.b.poll(LEGACY, "tv", True, True)
        self.assertEqual(self.steps(), [])

    def test_a_row_only(self):
        # what a device is offered is today's: the list and the poll's answer carry nothing new
        self.poll_every_second(TV, 2)
        listed = self.b.targets(TAB, None)
        self.assertEqual([d["id"] for d in listed["targets"]], ["dev-tv"])
        self.assertEqual(set(self.b.poll(TV, "tv", True, True)), {"ok", "plugin", "cast"})

    def test_no_address_title_or_game_id_in_a_row(self):
        self.poll_every_second(TV, 2)
        self.poll_every_second(TV, 1, menu=False)
        for r in self.steps():
            self.assertLessEqual(set(r), {"event", "step", "class", "name", "takes", "why", "last_poll_age_s"})


if __name__ == "__main__":
    unittest.main()
