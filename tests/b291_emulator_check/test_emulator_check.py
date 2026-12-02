#!/usr/bin/env python3
"""B291: the weekly update check knows the emulator and its one system image (the overlay's proof on Android).
    python3 -m unittest discover -s tests/b291_emulator_check -v
Made-up folders and pages; nothing on the network.
"""
from __future__ import annotations

import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import update_check as uc  # noqa: E402

REPO_XML = "https://dl.google.com/android/repository/repository2-3.xml"
IMG_XML = "https://dl.google.com/android/repository/sys-img/android/sys-img2-3.xml"
IMG = "system-images;android-34;default;x86_64"


def rev(*n):
    return "<revision>" + "".join("<%s>%d</%s>" % (k, v, k) for k, v in zip(("major", "minor", "micro"), n)) + "</revision>"


def remote(path, r, channel):
    return '<remotePackage path="%s">%s<channelRef ref="channel-%d"/></remotePackage>' % (path, r, channel)


PAGES = {
    REPO_XML: remote("emulator", rev(37, 3, 10), 0) + remote("emulator", rev(37, 4, 2), 2)
              + remote("emulator", rev(36, 9, 1), 0),
    IMG_XML: remote(IMG, rev(4), 0) + remote(IMG, rev(5), 1) + remote("system-images;android-35;default;x86_64", rev(9), 0),
}


class EmulatorRows(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="b291_")
        self.t = os.path.join(self.tmp, "privyhub_toolchains")
        self.repo = os.path.join(self.tmp, "repo")
        os.makedirs(self.repo)
        self.read = []

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def put(self, rel, body):
        p = Path(self.t, "android-sdk", rel, "package.xml")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text('<sdk:repository><localPackage path="x">%s</localPackage></sdk:repository>' % body)

    def rows(self, pages=PAGES):
        def fetch(u, timeout=15):
            self.read.append(u)
            return pages.get(u)
        c = uc.Ctx(repo=self.repo, runner=lambda a, timeout=60: "", fetcher=fetch, opal=False, root=self.tmp)
        return {r["name"]: r for r in uc.build_tools(c)}

    def test_both_read_against_the_stable_channel(self):
        self.put("emulator", rev(37, 3, 10))
        self.put("system-images/android-34/default/x86_64", rev(4))
        Path(self.t, "android-sdk", "system-images/android-34/default/x86_64", "source.properties").write_text("Pkg.Revision=2\n")
        rows = self.rows()
        emu = rows["Android emulator (overlay proof)"]
        self.assertEqual((emu["installed"], emu["newest"], emu["kind"], emu["security"]),
                         ("37.3.10", "37.3.10", "overlay-build", False))       # not the preview channel's 37.4.2
        img = rows["Android 14 system image (overlay proof)"]
        self.assertEqual((img["installed"], img["newest"]), ("4", "4"))     # package.xml, not source.properties' 2

    def test_a_newer_stable_is_shown(self):
        self.put("emulator", rev(36, 9, 1))
        pages = dict(PAGES)
        pages[IMG_XML] = remote(IMG, rev(6), 0)
        self.put("system-images/android-34/default/x86_64", rev(4))
        rows = self.rows(pages)
        self.assertEqual(rows["Android emulator (overlay proof)"]["newest"], "37.3.10")
        self.assertEqual(rows["Android 14 system image (overlay proof)"]["newest"], "6")

    def test_none_installed_no_rows_no_reads(self):
        os.makedirs(self.t)
        rows = self.rows()
        self.assertFalse([n for n in rows if "proof" in n])
        self.assertNotIn(IMG_XML, self.read)

    def test_pages_not_read(self):
        self.put("emulator", rev(37, 3, 10))
        rows = self.rows(pages={})
        self.assertEqual(rows["Android emulator (overlay proof)"]["newest"], None)

    def test_revision_parsing(self):
        self.assertEqual(uc._sdk_revision(rev(37, 3, 10)), "37.3.10")
        self.assertEqual(uc._sdk_revision(rev(4)), "4")
        self.assertIsNone(uc._sdk_revision("<nothing/>"))
        self.assertIsNone(uc.local_sdk_revision(os.path.join(self.tmp, "absent.xml")))


if __name__ == "__main__":
    unittest.main()
