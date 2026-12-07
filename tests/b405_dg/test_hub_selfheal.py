#!/usr/bin/env python3
"""B405 (queue DG): the hub self-heal, every step and every guard on a fake hub and a hand-driven clock.

    python3 -B -m unittest discover -s tests/b405_dg -p 'test_hub_selfheal.py' -v

Nothing real is touched: no ping, lookup, overlay, link, service or reboot; the fake records what would have run.
Temp folders removed at exit. What it cannot show: that a link bounce or a network restart cures this hub's card.
"""

from __future__ import annotations

import datetime as dt
import importlib.util
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("hub_selfheal", ROOT / "tools" / "hub_selfheal.py")
hs = importlib.util.module_from_spec(_spec)
sys.modules["hub_selfheal"] = hs
_spec.loader.exec_module(hs)


def at(h: int, m: int, day: int = 6) -> float:
    return dt.datetime(2026, 12, day, h, m, tzinfo=dt.timezone.utc).timestamp()


class FakeHub:
    def __init__(self, t: float) -> None:
        self.t = t
        self.lookup = True
        self.relay = True
        self.router = True
        self.busy_now = (False, "nobody is playing or watching")
        self.boot = "boot-1"
        self.calls: list[tuple[str, float]] = []
        self.state_at_reboot = None
        self.state_path = None

    def now(self): return self.t
    def boot_id(self): return self.boot
    def lookup_answers(self): return self.lookup
    def relay_up(self): return self.relay
    def router_answers(self): return self.router
    def busy(self): return self.busy_now
    def network_service(self): return "NetworkManager"
    def link_bounce(self): self.calls.append(("link", self.t)); return True
    def service_restart(self, unit): self.calls.append(("service:" + unit, self.t)); return True

    def reboot(self):
        self.calls.append(("reboot", self.t))
        if self.state_path is not None:
            self.state_at_reboot = json.loads(Path(self.state_path).read_text())
        return True


class Rig:
    def __init__(self, t0: float, act: bool = True) -> None:
        self.dir = Path(tempfile.mkdtemp(prefix="b405_"))
        self.state = self.dir / "state.json"
        self.log = self.dir / "hub_selfheal.jsonl"
        self.hub = FakeHub(t0)
        self.hub.state_path = self.state
        self.act = act

    def minute(self, n: int = 1) -> list[dict]:
        out = []
        for _ in range(n):
            out += hs.one_minute(self.hub, self.state, self.log, self.act)
            self.hub.t += 60
        return out

    def rows(self) -> list[dict]:
        return [json.loads(l) for l in self.log.read_text().splitlines()] if self.log.exists() else []

    def events(self) -> list[str]:
        return [r["event"] for r in self.rows()]

    def lose(self) -> None:
        self.hub.lookup = False
        self.hub.relay = False

    def back(self) -> None:
        self.hub.lookup = True
        self.hub.relay = True

    def close(self) -> None:
        shutil.rmtree(self.dir, ignore_errors=True)


class Ladder(unittest.TestCase):
    def rig(self, t0=None, act=True):
        r = Rig(t0 if t0 is not None else at(20, 0), act)
        self.addCleanup(r.close)
        return r

    def test_up_writes_nothing(self):
        r = self.rig()
        r.minute(30)
        self.assertEqual(r.rows(), [])
        self.assertEqual(r.hub.calls, [])

    def test_full_ladder_times(self):
        r = self.rig()
        r.minute(2)
        r.lose()
        t_lost = r.hub.t
        r.minute(15)
        self.assertEqual([c[0] for c in r.hub.calls], ["link", "service:NetworkManager", "reboot"])
        self.assertEqual(r.hub.calls[0][1] - t_lost, 3 * 60)          # step one at 3 minutes, not before
        self.assertEqual(r.hub.calls[1][1] - r.hub.calls[0][1], 2 * 60)  # step two two minutes after
        self.assertEqual(r.hub.calls[2][1] - t_lost, 10 * 60)         # the restart at 10 minutes in all
        self.assertEqual(r.events(), ["outside_lost", "link_bounced", "service_restarted", "restarting"])

    def test_not_before_three_minutes(self):
        r = self.rig()
        r.lose()
        r.minute(3)                                                  # minutes 0, 1, 2
        self.assertEqual(r.hub.calls, [])
        r.minute(1)
        self.assertEqual([c[0] for c in r.hub.calls], ["link"])

    def test_back_clears_and_rows(self):
        r = self.rig()
        r.lose()
        r.minute(4)
        r.back()
        r.minute(3)
        self.assertEqual(r.events(), ["outside_lost", "link_bounced", "outside_back"])
        self.assertAlmostEqual(r.rows()[-1]["minutes_lost"], 4.0)
        r.lose()
        r.minute(3)
        self.assertEqual([c[0] for c in r.hub.calls], ["link"])      # a new episode starts its own clock

    def test_doubtful_neither_starts_nor_stops(self):
        r = self.rig()
        r.hub.lookup, r.hub.relay = False, True                      # lookups fail, relay up: doubtful
        r.minute(10)
        self.assertEqual(r.hub.calls, [])
        self.assertEqual(r.events(), ["doubtful"])                    # once, on the change
        r.lose()
        t_lost = r.hub.t
        for i in range(12):                                          # the relay flaps every other minute (12-06)
            r.hub.relay = (i % 2 == 1)
            r.minute(1)
        self.assertEqual([c[0] for c in r.hub.calls], ["link", "service:NetworkManager", "reboot"])
        self.assertEqual(r.hub.calls[2][1] - t_lost, 10 * 60)

    def test_reboot_after_state_saved(self):
        r = self.rig()
        r.lose()
        r.minute(11)
        self.assertIsNotNone(r.hub.state_at_reboot)
        self.assertEqual(r.hub.state_at_reboot["step"], "reboot")
        self.assertIn("last_reboot_at", r.hub.state_at_reboot)
        self.assertEqual(r.events()[-1], "restarting")

    def test_no_address_in_rows(self):
        r = self.rig()
        r.lose()
        r.minute(11)
        text = r.log.read_text()
        self.assertIsNone(re.search(r"\b\d{1,3}(\.\d{1,3}){3}\b", text))
        self.assertIsNone(re.search(r"([0-9a-f]{2}:){5}[0-9a-f]{2}", text, re.I))
        for row in r.rows():
            self.assertTrue(row["words"][0].isupper())
            self.assertRegex(row["at_utc"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")


class Guards(unittest.TestCase):
    def rig(self, t0=None, act=True):
        r = Rig(t0 if t0 is not None else at(20, 0), act)
        self.addCleanup(r.close)
        return r

    def test_busy_waits_then_restarts(self):
        r = self.rig()
        r.hub.busy_now = (True, "a game is playing (or paused) on the hub")
        r.lose()
        r.minute(20)
        self.assertEqual([c[0] for c in r.hub.calls], ["link", "service:NetworkManager"])
        held = [x for x in r.rows() if x["event"] == "held"]
        self.assertEqual(len(held), 1)                               # one row, not one a minute
        self.assertEqual(held[0]["why"], "busy")
        r.hub.busy_now = (False, "nobody is playing or watching")
        t = r.hub.t
        r.minute(1)
        self.assertEqual(r.hub.calls[-1], ("reboot", t))             # looked again the next minute

    def test_six_hour_gap(self):
        r = self.rig()
        r.lose()
        r.minute(11)
        self.assertEqual([c[0] for c in r.hub.calls].count("reboot"), 1)
        r.hub.boot = "boot-2"                                        # the hub came back, the outside still lost
        r.minute(60)
        kinds = [c[0] for c in r.hub.calls]
        self.assertEqual(kinds.count("reboot"), 1)
        self.assertEqual(kinds.count("link"), 2)                     # the ladder began again from the new boot
        self.assertIn("restart_gap", [x.get("why") for x in r.rows()])
        self.assertEqual(r.events().count("new_boot"), 1)
        r.minute(5 * 60)                                             # past six hours from the restart
        self.assertEqual([c[0] for c in r.hub.calls].count("reboot"), 2)

    def test_nightly_window_nothing_at_all(self):
        r = self.rig(at(3, 44))                                      # lost at 03:44Z; step one due 03:47Z, inside
        r.lose()
        r.minute(96)                                                 # 03:44 -> 05:20Z
        self.assertEqual(r.hub.calls, [])
        self.assertEqual([x.get("why") for x in r.rows() if x["event"] == "held"], ["nightly_window"])
        r.minute(10)                                                 # 05:20 -> 05:30
        self.assertEqual(r.hub.calls, [])
        r.minute(1)                                                  # 05:30Z: the ladder goes on
        self.assertEqual([c[0] for c in r.hub.calls], ["link"])
        self.assertEqual(r.hub.calls[0][1], at(5, 30))

    def test_nightly_window_edges(self):
        self.assertFalse(hs.in_nightly_window(at(3, 44)))
        self.assertTrue(hs.in_nightly_window(at(3, 45)))
        self.assertTrue(hs.in_nightly_window(at(5, 29)))
        self.assertFalse(hs.in_nightly_window(at(5, 30)))

    def test_catchup_window(self):
        self.assertFalse(hs.near_catchup(at(16, 7)))
        self.assertTrue(hs.near_catchup(at(16, 8)))
        self.assertTrue(hs.near_catchup(at(17, 6)))
        self.assertFalse(hs.near_catchup(at(17, 7)))
        r = self.rig(at(16, 0))
        r.lose()
        r.minute(20)                                                 # 16:00 -> 16:20Z: steps one and two, no restart
        self.assertEqual([c[0] for c in r.hub.calls], ["link", "service:NetworkManager"])
        self.assertIn("catchup_window", [x.get("why") for x in r.rows()])
        r.minute(48)                                                 # 16:20 -> 17:07Z inclusive
        self.assertEqual([c[0] for c in r.hub.calls][-1], "reboot")
        self.assertEqual(r.hub.calls[-1][1], at(17, 7))

    def test_dry_run_touches_nothing(self):
        r = self.rig(act=False)
        r.lose()
        r.minute(15)
        self.assertEqual(r.hub.calls, [])
        self.assertEqual(r.events(), ["outside_lost", "link_bounced", "service_restarted", "restarting"])
        self.assertTrue(all(x["mode"] == "dry_run" for x in r.rows()))
        self.assertTrue(all("would have" in x["words"] for x in r.rows()[1:]))

    def test_main_defaults_to_dry_run(self):
        r = self.rig()
        r.lose()
        import os
        old = os.environ.pop("HUB_SELFHEAL_ACT", None)
        try:
            for _ in range(11):
                hs.main(["--state", str(r.state), "--log", str(r.log)], hub=r.hub)
                r.hub.t += 60
        finally:
            if old is not None:
                os.environ["HUB_SELFHEAL_ACT"] = old
        self.assertEqual(r.hub.calls, [])
        self.assertEqual(r.events()[-1], "restarting")

    def test_busy_from(self):
        self.assertTrue(hs.busy_from({"active": True}, True, 0)[0])
        self.assertTrue(hs.busy_from({"active": False, "paused": True}, True, 0)[0])
        self.assertTrue(hs.busy_from({"active": False}, True, 1)[0])  # a movie from the hub
        self.assertFalse(hs.busy_from({"active": False, "paused": False}, True, 0)[0])
        self.assertTrue(hs.busy_from(None, True, 0)[0])               # unreadable while the companion is up: busy
        self.assertFalse(hs.busy_from(None, False, 0)[0])             # no companion, no game

    def test_loopback_movie_not_a_device(self):
        self.assertTrue(hs.is_loopback_hex("0100007F"))
        self.assertTrue(hs.is_loopback_hex("00000000000000000000000001000000"))
        self.assertTrue(hs.is_loopback_hex("0000000000000000FFFF00000100007F"))
        self.assertFalse(hs.is_loopback_hex("00000000"))                # any address but loopback (none written here)

    def test_relay_and_verdict(self):
        ok = {"BackendState": "Running", "Self": {"Online": True}, "Health": []}
        self.assertTrue(hs.relay_from_status(ok))
        self.assertFalse(hs.relay_from_status(dict(ok, Health=["Tailscale could not connect to the relay server"])))
        self.assertFalse(hs.relay_from_status(dict(ok, Self={"Online": False})))
        self.assertFalse(hs.relay_from_status(dict(ok, BackendState="Stopped")))
        self.assertIsNone(hs.relay_from_status(None))
        self.assertEqual(hs.verdict(True, True), "up")
        self.assertEqual(hs.verdict(True, None), "up")
        self.assertEqual(hs.verdict(False, False), "down")
        self.assertEqual(hs.verdict(False, None), "down")
        self.assertEqual(hs.verdict(None, False), "down")
        self.assertEqual(hs.verdict(False, True), "doubtful")
        self.assertEqual(hs.verdict(True, False), "doubtful")
        self.assertEqual(hs.verdict(None, None), "doubtful")

    def test_units(self):
        svc = (ROOT / "tools/systemd/hub-selfheal.service").read_text()
        tim = (ROOT / "tools/systemd/hub-selfheal.timer").read_text()
        self.assertNotIn("--act", svc)
        self.assertNotIn("HUB_SELFHEAL_ACT=1\n", svc.split("[Service]")[1])
        self.assertIn("OnUnitActiveSec=1min", tim)
        self.assertIn("StateDirectory=hub-selfheal", svc)


if __name__ == "__main__":
    unittest.main()
