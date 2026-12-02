#!/usr/bin/env python3
"""B283 / B284: tools/update_check.py -- the readers on made-up outputs, the Opal's faults placed on the hub's clock
and counted per session, the catch-up's line absent when nothing waits. Nothing on the network: every command and
every fetch is a made-up answer, and an unexpected one fails the test.

    python3 -m unittest discover -s tests/b283_update_check -v
"""
from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import session_review as sr  # noqa: E402
import update_check as uc  # noqa: E402

T0 = uc.ts("2026-12-02T08:00:00Z")

APT_SIM = """NOTE: This is only a simulation!
Reading package lists...
Inst libssl3t64 [3.5.7-1~deb13u2] (3.5.7-1~deb13u3 Debian-Security:13/stable-security [amd64]) []
Inst linux-image-6.12.111+deb13-amd64 (6.12.111-1 Debian-Security:13/stable-security [amd64])
Inst linux-image-amd64 [6.12.107-1] (6.12.111-1 Debian-Security:13/stable-security [amd64])
Inst tzdata [2026a-0+deb13u1] (2026b-0+deb13u1 Debian:13.8/stable [all])
Conf libssl3t64 (3.5.7-1~deb13u3 Debian-Security:13/stable-security [amd64])
"""
APT_NONE = "NOTE: This is only a simulation!\n0 upgraded, 0 newly installed, 0 to remove and 0 not upgraded.\n"
APT_CONFIG_ON = 'APT::Periodic::Update-Package-Lists "1";\nAPT::Periodic::Unattended-Upgrade "1";\n'
OPAL_OUT = ("/etc/glversion=4.8.3\n/etc/version.date=2026-05-10 10:00:00\n/tmp/sysinfo/board_name=gl-sft1200\n"
            "DISTRIB_RELEASE='LEDE'\nDISTRIB_TARGET='siflower/sf19a28-fullmask'\nkernel=4.14.90\n"
            "now=%d\nuptime=1000.00\n" % T0)
MAKER = json.dumps({"code": 0, "info": [
    {"model": "sft1200", "version": "4.8.5", "stage": "RELEASE", "release_time": "2026-11-25 00:51:28",
     "release_note": "<h1>V4.8.5</h1><li>Fixed vulnerability vdb-1 and hardened rtty security.</li>"},
    {"model": "sft1200", "version": "4.9.0", "stage": "BETA", "release_time": "2026-11-28", "release_note": "beta"},
    {"model": "sft1200", "version": "4.8.3", "stage": "RELEASE", "release_time": "2026-05-11", "release_note": "fixes"}]})


def logread(now, up, lines):
    """A made-up `logread` with the read's clock lines; lines are (kernel stamp, message)."""
    out = ["now=%d" % now, "uptime=%.2f" % up, "Tue Dec  1 22:15:25 2026 daemon.info procd: - boot -"]
    for s, msg in lines:
        out.append("Tue Dec  1 22:16:00 2026 kern.warn kernel: [%12.6f] %s" % (s, msg))
    return "\n".join(out) + "\n"


class Fake:
    """Answers the commands the tool may run; anything else fails the test (so nothing real runs)."""

    def __init__(self, apt=APT_SIM, opal=OPAL_OUT, log=None, config=APT_CONFIG_ON, uname="6.12.107+deb13-amd64"):
        self.apt, self.opal, self.log, self.config, self.uname = apt, opal, log, config, uname
        self.calls = []

    def __call__(self, cmd, timeout=60):
        self.calls.append(cmd)
        if cmd[0] == "ssh":
            assert cmd[:len(uc.OPAL_SSH)] == uc.OPAL_SSH
            script = cmd[-1]
            if script == uc.OPAL_READ:
                return self.opal
            if script == uc.FAULT_READ:
                return self.log
            raise AssertionError("an Opal command not expected: %r" % script)
        if cmd[0] == "apt-get":
            assert cmd[1] == "-s", "only the simulation"
            return self.apt
        if cmd[:2] == ["apt-config", "dump"]:
            return self.config
        if cmd[0] == "dpkg-query":
            return "install ok installed" if cmd[-1] == "unattended-upgrades" else ""
        if cmd[0] == "uname":
            return self.uname + "\n"
        if cmd[:2] == ["sh", "-c"]:
            return ""                       # no fwupdmgr
        if cmd[0] == "java":
            return None
        raise AssertionError("a command not expected: %r" % (cmd,))


def no_net(url, timeout=15):
    if "firmware-api.gl-inet.com" in url:
        return MAKER
    return None                             # every other feed: not read


class Folder:
    def __init__(self):
        self.td = tempfile.TemporaryDirectory()
        self.repo = self.td.name
        self.root = os.path.join(self.repo, "_root")
        for d in ("var/lib/apt/lists", "boot", "run"):
            os.makedirs(os.path.join(self.root, d), exist_ok=True)
        self.lists("Thu, 15 Oct 2026 22:24:31 UTC")
        open(os.path.join(self.root, "boot", "vmlinuz-6.12.107+deb13-amd64"), "w").close()

    def lists(self, date):
        with open(os.path.join(self.root, "var/lib/apt/lists", "security.debian.org_debian-security_dists_trixie-security_InRelease"), "w") as fh:
            fh.write("Origin: Debian\nDate: %s\n" % date)

    def ctx(self, runner, now=T0, opal=True):
        return uc.Ctx(repo=self.repo, runner=runner, fetcher=no_net, now=now, opal=opal, root=self.root)

    def table(self, rows):
        p = os.path.join(self.repo, "logs", "session_review")
        os.makedirs(p, exist_ok=True)
        with open(os.path.join(p, "sessions.jsonl"), "w") as fh:
            for r in rows:
                fh.write(json.dumps(r) + "\n")

    def close(self):
        self.td.cleanup()


class Readers(unittest.TestCase):
    def test_apt_sim(self):
        rows = uc.parse_apt_sim(APT_SIM)
        self.assertEqual([r["pkg"] for r in rows], ["libssl3t64", "linux-image-6.12.111+deb13-amd64", "linux-image-amd64", "tzdata"])
        self.assertEqual(sum(r["security"] for r in rows), 3)
        self.assertEqual(rows[0]["from"], "3.5.7-1~deb13u2")
        self.assertIsNone(rows[1]["from"])                        # newly installed
        self.assertEqual(uc.parse_apt_sim(APT_NONE), [])

    def test_versions(self):
        self.assertTrue(uc.newer("4.8.3", "4.8.5"))
        self.assertFalse(uc.newer("4.8.5", "4.8.5"))
        self.assertTrue(uc.newer("6.12.107+deb13-amd64", "6.12.111+deb13-amd64"))
        self.assertFalse(uc.newer(None, "1.0"))

    def test_maker_list(self):
        p = uc.parse_maker_list(MAKER)
        self.assertEqual((p["version"], p["security"]), ("4.8.5", True))      # the beta is not the newest release
        self.assertIsNone(uc.parse_maker_list("<html>"))

    def test_hub_and_kernel(self):
        f = Folder()
        try:
            open(os.path.join(f.root, "boot", "vmlinuz-6.12.111+deb13-amd64"), "w").close()
            h = uc.hub_linux(f.ctx(Fake()))
            self.assertEqual((h["waiting"], h["security"]), (4, 3))
            self.assertEqual(h["lists_days_old"], 47)
            self.assertTrue(h["restart_waiting"])                 # the newer kernel is installed, not running
            self.assertEqual(h["restart_why"], ["the kernel"])
            self.assertTrue(h["auto"]["on"])
            self.assertFalse(h["fwupd"]["installed"])
            h2 = uc.hub_linux(f.ctx(Fake(config="")))
            self.assertFalse(h2["auto"]["on"])
            self.assertIn("not set", h2["auto"]["how"])
        finally:
            f.close()

    def test_opal(self):
        f = Folder()
        try:
            o = uc.opal(f.ctx(Fake()))
            self.assertEqual((o["version"], o["model"], o["waiting"]), ("4.8.3", "sft1200", True))
            self.assertIn("4.14", o["base_age"])
            off = uc.opal(f.ctx(Fake(), opal=False))
            self.assertFalse(off["read"])
            gone = uc.opal(f.ctx(Fake(opal="ssh: connect to host opal port 22: Connection timed out\n")))
            self.assertFalse(gone["read"])
        finally:
            f.close()


class Told(unittest.TestCase):
    def test_line_absent_when_nothing_waits(self):
        f = Folder()
        try:
            f.lists("Wed, 02 Dec 2026 06:00:00 UTC")              # fresh lists
            fake = Fake(apt=APT_NONE, opal=OPAL_OUT.replace("4.8.3", "4.8.5"), log=logread(T0, 1000, []))
            self.assertIsNone(uc.waiting_line(uc.opal(f.ctx(fake)), uc.hub_linux(f.ctx(fake))))
            os.makedirs(os.path.join(f.repo, "logs", "update_check"))
            open(os.path.join(f.repo, "logs", "update_check", "full_2026-12-01.md"), "w").close()  # the week's table is there
            self.assertEqual(uc.daily(f.ctx(fake)), [])
        finally:
            f.close()

    def test_line_when_things_wait(self):
        f = Folder()
        try:
            fake = Fake(log=logread(T0, 1000, []))
            line = uc.waiting_line(uc.opal(f.ctx(fake)), uc.hub_linux(f.ctx(fake)))
            self.assertEqual(line, "updates: the Opal's firmware (4.8.3 -> 4.8.5, a security fix); 3 security packages; "
                                   "1 other package; the package lists are 47 days old (only root refreshes them: `sudo apt update`)")
        finally:
            f.close()

    def test_proposal_once_and_weekly_table(self):
        f = Folder()
        try:
            fake = Fake(log=logread(T0, 1000, []))
            lines = uc.daily(f.ctx(fake))
            self.assertTrue(lines[0].startswith("updates: the Opal's firmware"))
            d = os.path.join(f.repo, "logs", "update_check")
            self.assertEqual(sorted(x for x in os.listdir(d) if x.startswith("full_")), ["full_2026-12-02.md"])
            props = list(uc.jsonl(os.path.join(f.repo, "logs", "session_review", "proposals.jsonl")))
            self.assertEqual(sorted(p["item"] for p in props), ["hub-security", "opal-firmware"])
            self.assertTrue(all(p["status"] == "proposed, not adopted" for p in props))
            uc.daily(f.ctx(fake, now=T0 + 86400))                # the next day: no second row, no second table
            self.assertEqual(len(list(uc.jsonl(os.path.join(f.repo, "logs", "session_review", "proposals.jsonl")))), 2)
            self.assertEqual(len([x for x in os.listdir(d) if x.startswith("full_")]), 1)
            uc.daily(f.ctx(fake, now=T0 + 7 * 86400))            # a week on: the full table again
            self.assertEqual(len([x for x in os.listdir(d) if x.startswith("full_")]), 2)
            # never an install: only the simulation and reads ran
            self.assertFalse([c for c in fake.calls if c[0] == "apt-get" and "-s" not in c])
            self.assertFalse([c for c in fake.calls if c[0] in ("sudo", "apt", "pip", "pip3", "fwupdmgr", "adb")])
        finally:
            f.close()


class Faults(unittest.TestCase):
    def setUp(self):
        self.f = Folder()
        # two play sessions: 07:00-07:20 and 07:40-07:50 (the hub's clock)
        self.f.table([{"id": "2026-12-02T07:00:00Z-ps1", "start_utc": "2026-12-02T07:00:00Z", "end_utc": "2026-12-02T07:20:00Z", "played": "yes"},
                      {"id": "2026-12-02T07:40:00Z-ps2", "start_utc": "2026-12-02T07:40:00Z", "end_utc": "2026-12-02T07:50:00Z", "played": "yes"}])

    def tearDown(self):
        self.f.close()

    def test_placed_on_the_hubs_clock_and_masked(self):
        # the Opal's clock is 30 s behind the hub's; it booted 3600 s before the read
        opal_now = T0 - 30
        mac, addr = ":".join(["aa"] * 6), ".".join(["10", "0", "0", "9"])   # made up, built here so none sits in the tree
        log = logread(opal_now, 3600.0, [(5.0, "lmac[0] rc_init: nss_max=1"),
                                         (900.0, "lmac[1] ASSERT (NXMAC_AC_1_TX_DMA_DEAD_BIT) sta %s %s" % (mac, addr)),
                                         (2700.0, "lmac[1] ASSERT (NXMAC_AC_1_TX_DMA_DEAD_BIT)")])
        faults, read = uc.parse_faults(uc.mask(log), T0)
        self.assertEqual([f["at_utc"] for f in faults], ["2026-12-02T07:15:00Z", "2026-12-02T07:45:00Z"])
        self.assertEqual(read["boot_utc"], "2026-12-02T07:00:00Z")
        self.assertEqual(read["clock_skew_s"], 30.0)
        self.assertNotIn(mac, json.dumps(faults))
        self.assertNotIn(addr, json.dumps(faults))
        self.assertIn("<mac> <ip>", faults[0]["line"])

    def test_kept_once_and_counted_per_session(self):
        log = logread(T0, 3600.0, [(900.0, "lmac[1] ASSERT (A)"), (950.0, "lmac[1] ASSERT (A)"), (2700.0, "lmac[1] ASSERT (A)"),
                                   (3500.0, "lmac[1] ASSERT (A)")])
        ctx = self.f.ctx(Fake(log=log))
        new, read = uc.read_faults(ctx)
        self.assertEqual(len(new), 4)
        self.assertEqual(uc.faults_line(new), "the Opal's radio faulted 2 times in 2026-12-02T07:00:00Z-ps1; "
                                              "the Opal's radio faulted 1 time in 2026-12-02T07:40:00Z-ps2; "
                                              "the Opal's radio faulted 1 time outside any session")
        again, _ = uc.read_faults(self.f.ctx(Fake(log=log), now=T0 + 60))    # the same log, the clocks 60 s apart now
        self.assertEqual(again, [])
        later = logread(T0 + 61, 3660.0, [(900.0, "lmac[1] ASSERT (A)")])      # the same boot a minute on, 1 s of jitter
        self.assertEqual(uc.read_faults(self.f.ctx(Fake(log=later), now=T0 + 61))[0], [])
        reboot = logread(T0 + 7200, 1000.0, [(900.0, "lmac[1] ASSERT (A)")])  # a new boot, the same stamp: a new fault
        self.assertEqual(len(uc.read_faults(self.f.ctx(Fake(log=reboot), now=T0 + 7200))[0]), 1)
        os.remove(os.path.join(ctx.dir, "opal_faults.jsonl"))
        uc.read_faults(ctx)
        self.assertEqual(len(list(uc.jsonl(os.path.join(ctx.dir, "opal_faults.jsonl")))), 4)
        # the session table's count: by the kept faults; None where no read covered the span
        s = uc.ts
        self.assertEqual(uc.faults_in(self.f.repo, s("2026-12-02T07:00:00Z"), s("2026-12-02T07:20:00Z")), 2)
        self.assertEqual(uc.faults_in(self.f.repo, s("2026-12-02T07:21:00Z"), s("2026-12-02T07:30:00Z")), 0)
        self.assertIsNone(uc.faults_in(self.f.repo, s("2026-12-01T07:00:00Z"), s("2026-12-01T07:20:00Z")))
        paths = sr.Paths(repo=self.f.repo, diag=os.path.join(self.f.repo, "diag"), extras=[])
        self.assertEqual(sr.opal_faults(paths, s("2026-12-02T07:40:00Z"), s("2026-12-02T07:50:00Z")), 1)

    def test_record_backfill_once(self):
        ctx = self.f.ctx(Fake(log=logread(T0, 3600.0, [])))
        new, _ = uc.read_faults(ctx, extra=uc.record_faults())
        self.assertEqual(len(new), 7)
        again, _ = uc.read_faults(ctx, extra=uc.record_faults())
        self.assertEqual(again, [])

    def test_opal_not_answering(self):
        new, read = uc.read_faults(self.f.ctx(Fake(log="ssh: connect to host opal port 22: No route to host\n")))
        self.assertEqual((new, read), (None, None))
        self.assertFalse(os.path.exists(os.path.join(self.f.repo, "logs", "update_check", "opal_reads.jsonl")))


class AirSplit(unittest.TestCase):
    """B285: the Opal's change landed at 03:20Z on 12-02, after three of that day's sessions."""

    def s(self, start, ch, w):
        return {"start_utc": start, "air_channels": [ch], "air_widths": [w]}

    def test_change_inside_a_day_splits_at_the_session(self):
        sel = [self.s("2026-12-01T00:43:11Z", 36, 80), self.s("2026-12-02T01:46:35Z", 36, 80),
               self.s("2026-12-02T03:08:19Z", 36, 80), self.s("2026-12-02T03:24:56Z", 36, 40)]
        self.assertEqual(sr.air_change_day(sel), "2026-12-02T03:24:56Z")
        sel = [{**r, "arr_last_hist": [900, 60, 10, 20, 10], "link_rx_rows": 100, "link_slow_rows": 0, "length_s": 400} for r in sel]
        res = sr.air_split(sel, sr.air_change_day(sel))
        self.assertEqual((res["before"]["sessions"], res["after"]["sessions"]), (3, 1))

    def test_change_on_a_day_boundary_keeps_the_day(self):
        sel = [self.s("2026-12-01T00:43:11Z", 36, 80), self.s("2026-12-02T03:24:56Z", 36, 40), self.s("2026-12-02T04:00:00Z", 36, 40)]
        self.assertEqual(sr.air_change_day(sel), "2026-12-02")


class Catchup(unittest.TestCase):
    def paths(self, repo):
        return sr.Paths(repo=repo, diag=os.path.join(repo, "diag"), extras=[])

    def run_catchup(self, updates):
        with tempfile.TemporaryDirectory() as td:
            out = []
            sr.catchup(self.paths(td), now=T0, out=out.append, updates=updates)
            return out

    def test_line_absent_when_nothing_waits(self):
        out = self.run_catchup(lambda p, n: [])
        self.assertEqual(len(out), 1)
        self.assertFalse([x for x in out if "updates" in x or "Opal" in x])

    def test_lines_when_something_waits(self):
        out = self.run_catchup(lambda p, n: ["updates: 3 security packages", "the Opal's radio faulted 2 times in X"])
        self.assertEqual(out[-2:], ["catchup: updates: 3 security packages", "catchup: the Opal's radio faulted 2 times in X"])

    def test_live_updates_never_runs_on_a_made_up_folder(self):
        with tempfile.TemporaryDirectory() as td:
            self.assertEqual(sr.live_updates(self.paths(td), T0), [])

    def test_cli_dry(self):
        f = Folder()
        try:
            buf = io.StringIO()
            with redirect_stdout(buf):
                uc.main(["faults", "--repo", f.repo, "--no-opal", "--dry"])
            self.assertEqual(buf.getvalue().strip(), "faults: the Opal did not answer")
            self.assertFalse(os.path.exists(os.path.join(f.repo, "logs", "update_check")))
        finally:
            f.close()


if __name__ == "__main__":
    unittest.main()
