#!/usr/bin/env python3
"""B299: the sitting's one read of the in-app node (PrivyHub/overlay/node_read.py).
    python3 -m unittest discover -s tests/b299_node_read -v
Made-up status; nothing read from the hub's overlay client."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "PrivyHub" / "overlay"))
import node_read as nr  # noqa: E402


def peer(pid, created, online=True, cur="", relay="xx", tx=0, host="privyhub-app", os_="android"):
    return {"ID": pid, "HostName": host, "OS": os_, "Created": created, "Online": online, "CurAddr": cur,
            "Relay": relay, "TxBytes": tx}


def st(*peers):
    return {"Peer": {p["ID"]: p for p in peers}}


ADDR = "192.0.2.7:41641"   # documentation range, made up


class NodeRead(unittest.TestCase):
    def test_direct_newest_first_and_rate(self):
        old = peer("a", "2026-12-03T00:51:00Z", online=False)
        new1 = peer("b", "2026-12-03T01:05:00Z", cur=ADDR, tx=1_000_000)
        new2 = dict(new1, TxBytes=1_000_000 + 5 * 800 * 1024)
        lines, code = nr.read(st(old, new1), st(old, new2), 5)
        self.assertEqual(code, 0)
        self.assertEqual(lines[0], "app node (signed in 2026-12-03 01:05Z): online, direct, 800 KB/s from the hub")
        self.assertEqual(lines[1], "app node (signed in 2026-12-03 00:51Z): offline")

    def test_relayed_idle_and_none(self):
        self.assertEqual(nr.read(st(peer("a", "2026-12-03T00:51:00Z")), st(peer("a", "2026-12-03T00:51:00Z")), 5)[1], 3)
        self.assertEqual(nr.read({}, st(peer("a", "2026-12-03T00:51:00Z", relay="")), 5)[1], 4)
        self.assertEqual(nr.read({}, st(peer("a", "x", online=False)), 5)[1], 5)
        self.assertEqual(nr.read({}, {}, 5), (["no app node on the overlay"], 5))

    def test_only_app_nodes_on_android(self):
        hub = peer("h", "2026-12-01T00:00:00Z", host="privyhub", cur=ADDR)
        tab = peer("t", "2026-12-01T00:00:00Z", host="privyhub-app", os_="linux", cur=ADDR)
        self.assertEqual(nr.read({}, st(hub, tab), 5)[1], 5)

    def test_nothing_identifying_is_printed(self):
        p = peer("nodekey-made-up", "2026-12-03T01:05:00Z", cur=ADDR, host="privyhub-app-7", tx=10)
        lines, _ = nr.read(st(p), st(dict(p, TxBytes=20)), 5)
        text = "\n".join(lines)
        for secret in ("192.0.2.7", "41641", "privyhub-app-7", "nodekey"):
            self.assertNotIn(secret, text)

    def test_unread_status_is_code_2(self):
        orig = nr.status
        try:
            nr.status = lambda: (_ for _ in ()).throw(ValueError("no json"))
            self.assertEqual(nr.main(["--gap", "0"]), 2)
        finally:
            nr.status = orig


if __name__ == "__main__":
    unittest.main()
