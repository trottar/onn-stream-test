#!/usr/bin/env python3
"""B286: the weekly update check knows the overlay's build tools and the pinned overlay source.
    python3 -m unittest discover -s tests/b286_build_tools -v
Made-up folders, runners and pages; nothing on the network.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import update_check as uc  # noqa: E402

MOB = "v0.0.0-20261202152028-1141fba19917"
XML = ('<remotePackage path="ndk;29.0.14206865"><channelRef ref="channel-0"/></remotePackage>'
       '<remotePackage path="ndk;30.0.16248370"><channelRef ref="channel-0"/></remotePackage>'
       '<remotePackage path="ndk;31.0.1"><channelRef ref="channel-3"/></remotePackage>')


def pages(vulns=()):
    return {
        "https://go.dev/dl/?mode=json": json.dumps([{"version": "go1.27.5"}, {"version": "go1.26.12"}]),
        "https://dl.google.com/android/repository/repository2-3.xml": XML,
        "https://proxy.golang.org/golang.org/x/mobile/@latest": json.dumps({"Version": MOB}),
        "https://proxy.golang.org/tailscale.com/@latest": json.dumps({"Version": "v1.106.4"}),
        "https://vuln.go.dev/index/modules.json": json.dumps(
            [{"path": "tailscale.com", "vulns": [{"id": i, "fixed": f} for i, f in vulns]}, {"path": "x.org/y", "vulns": []}]),
    }


def runner(argv):
    if argv[-1] == "version":
        return "go version go1.27.4 linux/amd64\n"
    if "-m" in argv:
        return "gomobile: go1.27.4\n\tpath\tgolang.org/x/mobile/cmd/gomobile\n\tmod\tgolang.org/x/mobile\t%s\th1:x=\n" % MOB
    return ""


class BuildTools(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="b286_")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        t = os.path.join(self.tmp, "privyhub_toolchains")
        os.makedirs(os.path.join(t, "go", "bin"))
        os.makedirs(os.path.join(t, "gopath", "bin"))
        os.makedirs(os.path.join(t, "android-sdk", "ndk", "29.0.14206865"))
        Path(t, "android-sdk", "ndk", "29.0.14206865", "source.properties").write_text("Pkg.Revision = 29.0.14206865\n")
        Path(t, "gopath", "bin", "gomobile").write_text("")
        self.repo = os.path.join(self.tmp, "repo")
        os.makedirs(os.path.join(self.repo, "PrivyHub", "overlay"))
        Path(self.repo, "PrivyHub", "overlay", "go.mod").write_text("module m\n\nrequire (\n\ttailscale.com v1.106.3\n)\n")

    def ctx(self, vulns=()):
        p = pages(vulns)
        return uc.Ctx(repo=self.repo, runner=lambda a, timeout=60: runner(a), fetcher=lambda u, timeout=15: p.get(u),
                      opal=False, root=self.tmp)

    def test_rows(self):
        rows = {r["name"]: r for r in uc.build_tools(self.ctx())}
        self.assertEqual(len(rows), 4)
        go = rows["Go toolchain (overlay build)"]
        self.assertEqual((go["installed"], go["newest"]), ("1.27.4", "1.27.5"))
        ndk = rows["Android NDK (overlay build)"]
        self.assertEqual((ndk["installed"], ndk["newest"]), ("29.0.14206865", "30.0.16248370"))   # not the preview
        mob = rows["gomobile / gobind (overlay build)"]
        self.assertEqual((mob["installed"], mob["newest"]), (MOB, MOB))
        src = rows["the overlay's source (pinned, overlay build)"]
        self.assertEqual((src["installed"], src["newest"], src["security"]), ("1.106.3", "1.106.4", False))

    def test_security_release_flagged(self):
        rows = {r["name"]: r for r in uc.build_tools(self.ctx(vulns=[("GO-2026-0001", "1.106.4"), ("GO-2025-0002", "1.90.0")]))}
        src = rows["the overlay's source (pinned, overlay build)"]
        self.assertTrue(src["security"])
        self.assertIn("GO-2026-0001", src["how"])
        self.assertNotIn("GO-2025-0002", src["how"])

    def test_in_the_weekly_table(self):
        c = self.ctx()
        st = [dict(r, waiting=bool(r.get("newest") and uc.newer(r["installed"], r["newest"])),
                   breaks=uc.BREAKS[r["kind"]]) for r in uc.build_tools(c)]
        text = uc.full_table({"read": False, "why": "test"}, None, st, [], c.now)
        self.assertIn("| Go toolchain (overlay build) | 1.27.4 | 1.27.5 (waits) |", text)
        self.assertIn("| gomobile / gobind (overlay build) | %s | %s |" % (MOB, MOB), text)
        self.assertIn("rebuild the .aar outside the tree", text)

    def test_none_installed_no_rows(self):
        c = uc.Ctx(repo=self.repo, runner=lambda a, timeout=60: "", fetcher=lambda u, timeout=15: None, opal=False,
                   root=os.path.join(self.tmp, "empty"))
        self.assertEqual(uc.build_tools(c), [])

    def test_pages_not_read(self):
        c = uc.Ctx(repo=self.repo, runner=lambda a, timeout=60: runner(a), fetcher=lambda u, timeout=15: None,
                   opal=False, root=self.tmp)
        rows = uc.build_tools(c)
        self.assertEqual([r["newest"] for r in rows], [None, None, None, None])
        self.assertFalse(any(r["security"] for r in rows))


if __name__ == "__main__":
    unittest.main()
