#!/usr/bin/env python3
"""B305 (queue CO): the onn at home on the house's Wi-Fi, one network beyond the Opal, reads at home; a phone far away
does not; a failed read is today's (not at home).
    python3 -m unittest discover -s tests/b305_overlay_home_beyond -v
No overlay command run: B289's fake client, given the hub's own endpoints. Addresses built from integers.
"""
from __future__ import annotations

import ipaddress
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tests" / "b289_overlay_home"))
sys.path.insert(0, str(ROOT / "companion"))

import overlay_home as oh  # noqa: E402
import test_overlay_home as b289  # noqa: E402

HOUSE_PUBLIC = str(ipaddress.ip_address(0xCB007105))       # the house router's public address (documentation range)
FAR_PUBLIC = str(ipaddress.ip_address(0xC6336409))         # a phone far away: its own network's public address
HOUSE_LAN = str(ipaddress.ip_address(0xC0A81F2A))          # the onn on the house's LAN (the Opal's upstream side)


class Client(b289.FakeClient):
    """B289's fake, with the hub's own endpoints in `Self` (a private one on its upstream, a public one)."""

    def __init__(self, own=(f"{b289.HUB_LAN}:41641", f"{HOUSE_PUBLIC}:41641"), status_self=True, **kw):
        super().__init__(**kw)
        self.own, self.status_self = list(own), status_self

    def __call__(self, argv):
        rc, out = super().__call__(argv)
        if argv[0].endswith("tailscale") and argv[1:2] == ["status"] and rc == 0 and self.status_self:
            d = json.loads(out)
            d["Self"] = {"Addrs": self.own, "TailscaleIPs": [str(b289.rl.OVERLAY_NETWORKS[0][1])]}
            out = json.dumps(d)
        return rc, out


def read(**kw):
    return oh.OverlayHome(runner=Client(**kw), which=b289.FakeClient().which).read(b289.CLIENT)


class TheOnnAtHome(unittest.TestCase):
    def assertNoAddress(self, r):
        t = json.dumps(r)
        for a in (HOUSE_PUBLIC, FAR_PUBLIC, HOUSE_LAN, b289.CLIENT, b289.HUB_LAN):
            self.assertNotIn(a, t)

    def test_12_03_the_house_public_address_reads_at_home(self):
        # 12-03's rows: direct, private false, upstream false -> not_upstream; now the far end is the hub's own public
        r = read(cur=f"{HOUSE_PUBLIC}:51820", rtt=6.0)
        self.assertEqual((r["at_home"], r["why"], r["how"], r["same_public"], r["private"], r["upstream"]),
                         (True, "at_home", "same_public", True, False, False))
        self.assertNoAddress(r)

    def test_the_house_lan_beyond_the_opal_reads_at_home(self):
        r = read(cur=f"{HOUSE_LAN}:41641", rtt=4.0)
        self.assertEqual((r["at_home"], r["how"], r["private"], r["upstream"], r["same_public"]),
                         (True, "beyond_upstream", True, False, False))
        self.assertNoAddress(r)

    def test_b289s_own_case_unchanged(self):
        r = read()
        self.assertEqual((r["at_home"], r["how"]), (True, "upstream"))


class AFarPhone(unittest.TestCase):
    def test_its_own_public_address_is_not_home(self):
        r = read(cur=f"{FAR_PUBLIC}:41641", rtt=3.0)
        self.assertEqual((r["at_home"], r["why"], r["same_public"]), (False, "not_upstream", False))

    def test_relayed_is_not_home(self):
        self.assertEqual(read(cur="")["why"], "relayed")
        r = read(cur=f"{HOUSE_PUBLIC}:51820", pong=f"pong from tv ({b289.CLIENT}) via DERP(ord) in 9ms")
        self.assertEqual((r["at_home"], r["why"]), (False, "relayed"))

    def test_a_shared_public_address_far_away_is_caught_by_the_round_trip(self):
        # a carrier's shared NAT: the same public address, but the far end is across the carrier
        r = read(cur=f"{HOUSE_PUBLIC}:40000", rtt=oh.RTT_BOUND_MS + 9)
        self.assertEqual((r["at_home"], r["why"], r["how"]), (False, "slow", "same_public"))

    def test_a_private_address_over_a_tunnel_is_caught_by_the_round_trip(self):
        r = read(cur=f"{b289.OTHER_PRIVATE}:41641", rtt=48.0)
        self.assertEqual((r["at_home"], r["why"]), (False, "slow"))

    def test_the_pong_from_another_endpoint_is_not_home(self):
        r = read(cur=f"{HOUSE_PUBLIC}:51820", pong=f"pong from tv ({b289.CLIENT}) via {FAR_PUBLIC}:51820 in 3ms")
        self.assertEqual((r["at_home"], r["why"]), (False, "endpoint_moved"))


class AFailedReadIsToday(unittest.TestCase):
    def test_no_own_endpoints_the_public_test_cannot_hold(self):
        for own in ([], [f"{b289.HUB_LAN}:41641"], ["garbage"]):
            r = read(cur=f"{HOUSE_PUBLIC}:51820", own=own)
            self.assertEqual((r["at_home"], r["why"], r["same_public"]), (False, "not_upstream", False), own)
        r = read(cur=f"{HOUSE_PUBLIC}:51820", status_self=False)
        self.assertEqual((r["at_home"], r["why"]), (False, "not_upstream"))

    def test_failed_reads(self):
        self.assertEqual(read(status_ok=False)["why"], "unread")
        self.assertFalse(read(status_ok=False)["at_home"])
        self.assertEqual(read(cur=f"{HOUSE_PUBLIC}:51820", pong="")["why"], "unread")
        boom = oh.OverlayHome(runner=lambda a: (_ for _ in ()).throw(RuntimeError("x")), which=b289.FakeClient().which)
        self.assertEqual((boom.read(b289.CLIENT)["at_home"], boom.read(b289.CLIENT)["why"]), (False, "unread"))

    def test_the_ipv6_public_never_counts_as_the_same_router(self):
        v6 = str(ipaddress.ip_address(0x20010DB8 << 96 | 7))
        r = read(cur=f"[{v6}]:41641", own=[f"[{v6}]:41641"])
        self.assertEqual((r["at_home"], r["why"]), (False, "not_upstream"))


class TheRow(unittest.TestCase):
    def test_the_umbrella_row_carries_the_two_new_keys(self):
        src = (ROOT / "companion" / "remote_umbrella.py").read_text()
        self.assertIn('"same_public", "how")}   # B305', src)


if __name__ == "__main__":
    unittest.main()
