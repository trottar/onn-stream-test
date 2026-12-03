#!/usr/bin/env python3
"""B289: an overlay session that is at home starts like home (`PRIVYHUB_OVERLAY_HOME_START=1`, absent = today).
    python3 -m unittest discover -s tests/b289_overlay_home -v
No stream, no companion, no overlay command run: the hub's overlay client and `ip` are fakes, on addresses built
from integers (documentation and private ranges). The umbrella is B28's own test base (a real LiveController on a
temp root, G8-S2's stubbed start).
"""
from __future__ import annotations

import ipaddress
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "companion"))
sys.path.insert(0, str(ROOT / "tests" / "start_rung"))
sys.path.insert(0, str(ROOT / "tests" / "remote_umbrella"))

import test_remote_umbrella as b28  # noqa: E402
import adaptive_bitrate_live as live  # noqa: E402
import native_stream as ns  # noqa: E402
import overlay_home as oh  # noqa: E402
import remote_ladder as rl  # noqa: E402

CLIENT = str(rl.OVERLAY_NETWORKS[0][77])                       # the session's overlay address
HOME_FAR = str(ipaddress.ip_address(0xC0A80117))              # a private far end, on the upstream network
HUB_LAN = str(ipaddress.ip_address(0xC0A80102))
OTHER_PRIVATE = str(ipaddress.ip_address(0x0A000005))         # private, not the upstream network
PUBLIC = str(ipaddress.ip_address(0xC6336404))                 # a documentation address


class FakeClient:
    """The hub's overlay client and `ip`: what `tailscale status --json`, `tailscale ping` and `ip -j` would print."""

    def __init__(self, cur=f"{HOME_FAR}:41641", online=True, pong=None, rtt=3.0, peer=True, status_ok=True):
        self.cur, self.online, self.peer, self.status_ok = cur, online, peer, status_ok
        self.pong = pong if pong is not None else (f"pong from tv ({CLIENT}) via {cur} in {rtt}ms" if cur else
                                                    f"pong from tv ({CLIENT}) via DERP(ord) in 40ms")
        self.calls = []

    def which(self, name):
        return "/usr/bin/" + name

    def __call__(self, argv):
        self.calls.append(argv[1:])
        tool, args = argv[0].rsplit("/", 1)[-1], argv[1:]
        if tool == "tailscale" and args[:1] == ["status"]:
            if not self.status_ok:
                return 1, "failed to connect to local tailscaled"
            peers = {}
            if self.peer:
                peers["nodekey:a"] = {"TailscaleIPs": [CLIENT], "Online": self.online, "CurAddr": self.cur,
                                      "Relay": "ord", "PeerRelay": ""}
            peers["nodekey:b"] = {"TailscaleIPs": [str(rl.OVERLAY_NETWORKS[0][99])], "Online": True,
                                  "CurAddr": f"{HOME_FAR}:1", "Relay": ""}
            return 0, json.dumps({"BackendState": "Running", "Peer": peers})
        if tool == "tailscale" and args[:1] == ["ping"]:
            return (0 if self.pong else 1), self.pong
        if tool == "ip" and args[:3] == ["-j", "route", "show"]:
            return 0, json.dumps([{"dst": "default", "gateway": HUB_LAN, "dev": "eth9"}])
        if tool == "ip" and args[:3] == ["-j", "addr", "show"]:
            return 0, json.dumps([{"ifname": "eth9", "addr_info": [{"local": HUB_LAN, "prefixlen": 24}]}])
        return 1, ""


def reader(fake):
    return oh.OverlayHome(runner=fake, which=fake.which)


class Reading(unittest.TestCase):
    def assertNoAddress(self, reading):
        text = json.dumps(reading)
        for a in (CLIENT, HOME_FAR, HUB_LAN, OTHER_PRIVATE, PUBLIC):
            self.assertNotIn(a, text)

    def test_at_home(self):
        r = reader(FakeClient()).read(CLIENT)
        self.assertEqual((r["at_home"], r["why"], r["rtt_ms"], r["direct"], r["private"], r["upstream"]),
                         (True, "at_home", 3.0, True, True, True))
        self.assertNoAddress(r)

    def test_relayed_peer(self):
        r = reader(FakeClient(cur="")).read(CLIENT)
        self.assertEqual((r["at_home"], r["why"], r["direct"]), (False, "relayed", False))
        r = reader(FakeClient(pong=f"pong from tv ({CLIENT}) via DERP(ord) in 9ms")).read(CLIENT)
        self.assertEqual((r["at_home"], r["why"]), (False, "relayed"))

    def test_roaming_or_far_peer(self):
        # B305: a private far end outside the upstream network, reached direct, is now near (beyond_upstream):
        # see tests/b305_overlay_home_beyond; here only the far ends that are still not near
        for cur in (f"{PUBLIC}:41641", f"[{ipaddress.ip_address(0x20010DB8 << 96 | 1)}]:41641"):
            r = reader(FakeClient(cur=cur)).read(CLIENT)
            self.assertEqual((r["at_home"], r["why"]), (False, "not_upstream"), cur)
            self.assertNoAddress(r)
        r = reader(FakeClient(pong=f"pong from tv ({CLIENT}) via {HOME_FAR}:5555 in 2ms")).read(CLIENT)
        self.assertEqual(r["why"], "at_home")      # the same far address, another port: still that endpoint
        r = reader(FakeClient(pong=f"pong from tv ({CLIENT}) via {OTHER_PRIVATE}:41641 in 2ms")).read(CLIENT)
        self.assertEqual((r["at_home"], r["why"]), (False, "endpoint_moved"))

    def test_slow_pong(self):
        r = reader(FakeClient(rtt=oh.RTT_BOUND_MS + 1)).read(CLIENT)
        self.assertEqual((r["at_home"], r["why"], r["rtt_ms"]), (False, "slow", oh.RTT_BOUND_MS + 1))
        self.assertTrue(reader(FakeClient(rtt=oh.RTT_BOUND_MS)).at_home(CLIENT))

    def test_failed_reads(self):
        self.assertEqual(reader(FakeClient(status_ok=False)).read(CLIENT)["why"], "unread")
        self.assertEqual(reader(FakeClient(peer=False)).read(CLIENT)["why"], "no_peer")
        self.assertEqual(reader(FakeClient(online=False)).read(CLIENT)["why"], "offline")
        self.assertEqual(reader(FakeClient(pong="")).read(CLIENT)["why"], "unread")
        none = oh.OverlayHome(runner=FakeClient(), which=lambda n: None)
        self.assertEqual(none.read(CLIENT)["why"], "unread")
        boom = oh.OverlayHome(runner=lambda a: (_ for _ in ()).throw(RuntimeError("x")), which=FakeClient().which)
        self.assertEqual(boom.read(CLIENT), {"at_home": False, "why": "unread", "rtt_ms": None, "direct": None,
                                             "private": None, "upstream": None, "same_public": None, "how": None})
        self.assertFalse(reader(FakeClient()).at_home("not an address"))

    def test_cached_per_client(self):
        fake = FakeClient()
        r = reader(fake)
        r.read(CLIENT)
        n = len(fake.calls)
        r.read(CLIENT)
        self.assertEqual(len(fake.calls), n)
        self.assertEqual(r.reads, 1)
        self.assertEqual(r.last_for(CLIENT)["why"], "at_home")
        self.assertIsNone(r.last_for(str(rl.OVERLAY_NETWORKS[0][5])))

    def test_only_reads(self):
        fake = FakeClient()
        reader(fake).read(CLIENT)
        for args in fake.calls:
            self.assertIn(args[:1], (["status"], ["ping"], ["-j"]), args)
            self.assertNotIn("up", args)
            self.assertNotIn("set", args)


class Absent(unittest.TestCase):
    def test_flag(self):
        for v in (None, "", "0", "yes", " 2"):
            self.assertFalse(oh.enabled({} if v is None else {oh.FLAG_ENV: v}))
        self.assertTrue(oh.enabled({oh.FLAG_ENV: " 1 "}))
        self.assertIsNone(oh.shared_from_environ({}))

    def test_absent_never_imports(self):
        code = ("import sys; sys.path.insert(0, %r); import remote_umbrella as ru; "
                "u = ru.RemoteUmbrella(type('R', (), {'_log': lambda *a, **k: None})(), {'PRIVYHUB_REMOTE': '1'}, "
                "live=type('L', (), {'START_RUNG': None, 'REMOTE_LADDER': None, 'REMOTE_CAP': None})(), "
                "native=type('N', (), {'START_RUNG': None})(), service=lambda: None, threaded=False); "
                "print(u.home is None, 'overlay_home' in sys.modules, 'overlay_home_start' in u.config())"
                % str(ROOT / "companion"))
        out = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, timeout=60)
        self.assertEqual(out.stdout.strip(), "True False False", out.stderr[-800:])


class Umbrella(b28.Base):
    def setUp(self):
        super().setUp()
        self.addCleanup(shutil.rmtree, self.tmp, True)     # B28's base leaves its temp root; this suite cleans its own

    def home_umbrella(self, fake, extra=None):
        env = {oh.FLAG_ENV: "1", **(extra or {})}
        u = self.umbrella(env)
        self.assertIsNotNone(u.home)
        u.home = reader(fake)
        return u

    def config_rows(self):
        return [r for r in self.rec.rows if r["event"] == "remote_config"]

    def test_absent_overlay_session_as_today(self):
        u = self.umbrella({})
        self.assertIsNone(u.home)
        out, _ = self.session(u, b28.OVERLAY, 1)
        self.assertEqual(u.cls, "remote-direct")
        self.assertEqual(out["active_bitrate_kbps"], 4000)              # the floor, as today
        row = self.config_rows()[-1]
        self.assertEqual(row["class"], "remote-direct")
        self.assertNotIn("overlay_home", row)

    def test_home_peer_starts_like_home(self):
        u = self.home_umbrella(FakeClient())
        self.assertEqual(u.config()["overlay_home_start"], {"requested": "1", "in_force": True})
        out, _ = self.session(u, CLIENT, 1)
        self.assertEqual(u.cls, "overlay-home")
        self.assertEqual(out["active_bitrate_kbps"], 7000)            # the direct path's start (today's lan: 7000)
        self.assertIsNone(live.REMOTE_LADDER)                           # the direct path's ladder (no 4000 rung)
        self.assertIsNone(ns.START_RUNG)
        row = self.config_rows()[-1]
        self.assertEqual(row["class"], "overlay-home")
        self.assertFalse(any(v["in_force"] for v in row["lines"].values()))
        self.assertIn("B289", row["why"])
        self.assertEqual(row["overlay_home"]["why"], "at_home")
        self.assertNotIn(CLIENT, json.dumps(self.rec.rows))
        self.assertNotIn(HOME_FAR, json.dumps(self.rec.rows))

    def test_home_peer_with_lan_start_rung(self):
        u = self.home_umbrella(FakeClient(), {"PRIVYHUB_LAN_START_RUNG": "5000"})
        out, _ = self.session(u, CLIENT, 1)
        self.assertEqual(out["active_bitrate_kbps"], 5000)
        self.assertEqual(self.config_rows()[-1]["lan_start_rung"], "5000")

    def test_relayed_far_or_unread_as_today(self):
        for fake, why in ((FakeClient(cur=""), "relayed"), (FakeClient(cur=f"{PUBLIC}:41641"), "not_upstream"),
                          (FakeClient(rtt=80), "slow"), (FakeClient(status_ok=False), "unread")):
            u = self.home_umbrella(fake)
            out, _ = self.session(u, CLIENT, 1)
            self.assertEqual(out["active_bitrate_kbps"], 4000, why)    # the floor, as every overlay session today
            self.assertIsNotNone(live.REMOTE_LADDER)
            row = self.config_rows()[-1]
            self.assertIn(row["class"], ("remote-direct", "remote-relayed", "remote-unknown"))
            self.assertEqual(row["overlay_home"]["why"], why)
            self.assertTrue(row["lines"]["PRIVYHUB_REMOTE_LADDER"]["in_force"])

    def test_lan_session_unchanged_and_not_read(self):
        fake = FakeClient()
        u = self.home_umbrella(fake)
        out, _ = self.session(u, b28.LAN, 1)
        self.assertEqual(u.cls, "lan")
        self.assertEqual(fake.calls, [])
        self.assertEqual(out["active_bitrate_kbps"], 7000)
        self.assertNotIn("overlay_home", self.config_rows()[-1])

    def test_home_then_away_then_home(self):
        fake = FakeClient()
        u = self.home_umbrella(fake)
        self.session(u, CLIENT, 1)
        self.assertEqual(u.cls, "overlay-home")
        u.home = reader(FakeClient(cur=""))
        out, _ = self.session(u, CLIENT, 1)
        self.assertEqual(out["active_bitrate_kbps"], 4000)
        u.home = reader(FakeClient())
        out, _ = self.session(u, CLIENT, 1)
        self.assertEqual((u.cls, out["active_bitrate_kbps"]), ("overlay-home", 7000))
        self.assertIsNone(live.REMOTE_LADDER)


class HomeTrialWhy(unittest.TestCase):
    def test_not_drawn_and_said(self):
        import home_trial as ht
        saved = oh.SHARED
        try:
            oh.SHARED = reader(FakeClient())
            oh.SHARED.read(CLIENT)
            t = ht.HomeTrial.__new__(ht.HomeTrial)
            t._environ, t._classes, t._is_overlay = {}, {CLIENT: "tv"}, lambda ip: True
            self.assertIn("overlay-home", t._why_not(CLIENT))
            oh.SHARED = reader(FakeClient(cur=""))
            oh.SHARED.read(CLIENT)
            self.assertEqual(t._why_not(CLIENT), "not the direct path")
            oh.SHARED = None
            self.assertEqual(t._why_not(CLIENT), "not the direct path")
        finally:
            oh.SHARED = saved


class TableSays(unittest.TestCase):
    def test_session_review_reads_overlay_home(self):
        src = (ROOT / "tools" / "session_review.py").read_text()
        i = src.index("# B289:")
        block = src[i:src.index("\n    prof = None", i)]
        rec = [(0, {"event": "remote_config", "class": "overlay-home"})]
        path = "lan"
        ns_ = {"rec": rec, "path": path}
        exec(compile("\n".join(l[4:] for l in block.splitlines()[1:]), "b289", "exec"), {}, ns_)
        self.assertEqual(ns_["path"], "overlay-home")
        ns_ = {"rec": [(0, {"event": "remote_config", "class": "remote-direct"})], "path": "remote-direct"}
        exec(compile("\n".join(l[4:] for l in block.splitlines()[1:]), "b289", "exec"), {}, ns_)
        self.assertEqual(ns_["path"], "remote-direct")


if __name__ == "__main__":
    unittest.main()
