#!/usr/bin/env python3
"""B306 (queue CO): the onn on its own connection (the Tailscale app off, no adb from the hub) is said, not failed;
the pin read from what the app itself reports. Made-up logs in a temp folder; nothing dials the onn.
    python3 -m unittest discover -s tests/b306_onn_own_connection -v
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("e1_suite_b306", ROOT / "tools" / "e1_suite.py")
e1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(e1)
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "companion"))
import diag_check as dc  # noqa: E402
import trip_check as tc  # noqa: E402
from games import native_stream_heartbeat as hb  # noqa: E402

OTHER = "0" * 64


class Logs:
    def __init__(self, hb_rows, reports):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.hb = self.dir / "hb.log"
        self.hb.write_text("".join(json.dumps(r) + "\n" for r in hb_rows) + "not json\n")
        self.sess = self.dir / "sess"
        self.sess.mkdir()
        for i, rep in enumerate(reports):
            (self.sess / f"native_decoder_2026120{i}_000000_000.json").write_text(json.dumps({"report": rep}))

    def read(self):
        return e1.onn_app_report(self.hb, self.sess)


def tv(**kw):
    return {"device_class": "tv", "received_at_utc": "2026-12-03T06:00:00Z", **kw}


class TheAppsReport(unittest.TestCase):
    def test_tonight_the_pin_build_no_hash_on_its_own_connection(self):
        L = Logs([tv(app_version="248b88a4"), {"device_class": "handheld", "app_version": "aaaaaaa"},
                  tv(app_version=e1.EXPECT_APK_VERSION)],
                 [{"device_class": "tv", "path": "overlay_in_app", "overlay_decided_by": "setting"},
                  {"device_class": "handheld", "path": "direct"}])
        r = L.read()
        self.assertEqual((r["app_version"], r["apk_sha256"], r["path"], r["decided_by"]),
                         (e1.EXPECT_APK_VERSION, None, "overlay_in_app", "setting"))
        self.assertTrue(e1.own_connection(r))
        st, how = e1.apk_state(None, r)
        self.assertEqual(st, "UNREAD")
        self.assertTrue(e1.apk_ok(st, how, adb_up=False))
        self.assertFalse(e1.apk_ok(st, how, adb_up=True))     # adb up and unread: today's fail

    def test_the_apps_own_hash_decides(self):
        r = {"app_version": "1234567", "apk_sha256": e1.EXPECT_APK}
        self.assertEqual(e1.apk_state(None, r)[0], "CONFIRMED")
        r = {"app_version": e1.EXPECT_APK_VERSION, "apk_sha256": OTHER}
        st, how = e1.apk_state(None, r)
        self.assertEqual(st, "MISMATCH")
        self.assertFalse(e1.apk_ok(st, how, adb_up=False))

    def test_adb_first(self):
        self.assertEqual(e1.apk_state(e1.EXPECT_APK, {"apk_sha256": OTHER}), ("CONFIRMED", "adb"))
        self.assertEqual(e1.apk_state(OTHER, {"apk_sha256": e1.EXPECT_APK})[0], "MISMATCH")

    def test_another_build_or_no_report(self):
        st, how = e1.apk_state(None, {"app_version": "248b88a4"})
        self.assertEqual(st, "MISMATCH")
        self.assertFalse(e1.apk_ok(st, how, False))
        st, how = e1.apk_state(None, {})
        self.assertEqual(st, "UNREAD")
        self.assertFalse(e1.apk_ok(st, how, False))           # nothing at all from the app: not ok

    def test_not_own_connection_when_its_last_stream_was_direct_or_none(self):
        self.assertFalse(e1.own_connection(Logs([tv(app_version="1234567")], [{"device_class": "tv", "path": "direct"}]).read()))
        self.assertFalse(e1.own_connection(Logs([], []).read()))
        r = Logs([], []).read()
        self.assertEqual(r, {"app_version": None, "apk_sha256": None, "at": None, "path": None, "decided_by": None})

    def test_the_rotated_log_when_other_devices_fill_the_live_one(self):
        # 12-03: the emulator's heartbeats rotated the live log; the onn's last row was in the archive's .1
        with tempfile.TemporaryDirectory() as t:
            d = Path(t)
            live, arch = d / "native_stream_heartbeat.log", d / "arch" / "native_stream_heartbeat.log"
            arch.parent.mkdir()
            live.write_text("".join(json.dumps({"device_class": "handheld", "app_version": "x"}) + "\n" for _ in range(50)))
            Path(str(arch) + ".1").write_text(json.dumps(tv(app_version=e1.EXPECT_APK_VERSION)) + "\n")
            old_live, old_arch = e1.HEARTBEAT_LOG, e1.HEARTBEAT_ARCHIVE
            try:
                e1.HEARTBEAT_LOG, e1.HEARTBEAT_ARCHIVE = live, arch
                r = e1.onn_app_report(None, d / "no_sessions")
            finally:
                e1.HEARTBEAT_LOG, e1.HEARTBEAT_ARCHIVE = old_live, old_arch
            self.assertEqual(r["app_version"], e1.EXPECT_APK_VERSION)

    def test_missing_files_read_as_nothing(self):
        r = e1.onn_app_report(Path("/nonexistent/hb.log"), Path("/nonexistent/sess"))
        self.assertIsNone(r["app_version"])


class TheChecksSayIt(unittest.TestCase):
    def test_the_preflight_and_e3_state(self):
        src = (ROOT / "tools" / "e1_suite.py").read_text()
        self.assertIn('d["onn_own_connection"] = (not d["adb"]) and own_connection(onn_app_report())', src)
        self.assertIn('(d["adb"] or d["onn_own_connection"])', src)
        self.assertIn('a run needs the onn over adb', src)                 # a run still needs adb
        e3 = (ROOT / "tools" / "e3_state.py").read_text()
        self.assertIn('m.apk_ok(apk,apk_how,pf["adb"])', e3)
        self.assertIn('m.apk_state(m.apk_hash() if pf["adb"] else None, m.onn_app_report())', e3)
        self.assertEqual(e1.OWN_CONNECTION_WORDS, "the onn is on its own connection: not read over adb")

    def test_diag_and_trip_lines(self):
        for mod in (dc, tc):
            own = ("UNREAD", "not read over adb; the app reports the pin's build (an older app: no hash)")
            line = mod.line_apk(e1.EXPECT_APK, None, False, own)
            self.assertIn("the onn on its own connection: unread", line)
            self.assertNotIn("off-LAN", line)
            self.assertEqual(mod.line_apk(e1.EXPECT_APK, None, False), f"apk: pin {e1.EXPECT_APK[:8]}…, not read (adb off-LAN)")
            self.assertEqual(mod.line_band(None, True), "band: not read over adb (the onn on its own connection)")
            self.assertEqual(mod.line_band(None), "band: adb off-LAN")


class TheHeartbeatsHash(unittest.TestCase):
    def test_kept_only_when_well_formed(self):
        get = lambda q: (lambda k: q.get(k, ""))
        self.assertEqual(hb.identity_values(get({"apk_sha256": e1.EXPECT_APK}))["apk_sha256"], e1.EXPECT_APK)
        for bad in ("XYZ", e1.EXPECT_APK.upper(), e1.EXPECT_APK[:63], e1.EXPECT_APK + "0", "../etc"):
            self.assertNotIn("apk_sha256", hb.identity_values(get({"apk_sha256": bad})), bad)
        self.assertEqual(hb.identity_values(get({"app_version": e1.EXPECT_APK_VERSION})),
                         {"app_version": e1.EXPECT_APK_VERSION})      # an older app: no key

    def test_the_app_sends_it(self):
        bi = (ROOT / "PrivyHub/app/src/main/java/streaming/BuildIdentity.kt").read_text()
        self.assertIn('add("apk_sha256", apkSha256)   // B306', bi)
        self.assertIn("context.applicationInfo?.sourceDir", bi)
        nsa = (ROOT / "PrivyHub/app/src/main/java/streaming/NativeStreamActivity.kt").read_text()
        self.assertIn("BuildIdentity.apkSha256) +", nsa)
        self.assertIn("BuildIdentity.hashApkInBackground(this)", nsa)

    def test_the_pin_version_names_the_pins_build(self):
        # B415 (queue DH): this had pinned the folder name `one_build_<version>`, true while the pin was ONN_OVERLAY_IN_APP's
        # build (kept at one_build_6b7a1d66/). CAST_SITTING_2 (80ce2ad9) moved the pin to its own build, kept at
        # cast_sitting_<version>/, so the old text read the wrong thing. What is meant: the newest entry above the pin
        # names the pin's own build and the folder it is kept in, whatever that folder's prefix.
        src = (ROOT / "tools" / "e1_suite.py").read_text()
        i = src.index("EXPECT_APK = ")
        entries = list(re.finditer(r"^# [A-Z][A-Z0-9_+-]* \(", src[:i], re.M))
        newest = src[entries[-1].start():i]                                # the last entry above the pin
        v = e1.EXPECT_APK_VERSION
        self.assertIn("build " + v + " /", newest)
        kept = re.search(r"kept at PrivyHub/app/build/([a-z0-9_]+)/", newest.replace("\n# ", " "))
        self.assertIsNotNone(kept)
        self.assertTrue(kept.group(1).endswith("_" + v), kept.group(1))   # the first folder named is the pin's own


if __name__ == "__main__":
    unittest.main()
