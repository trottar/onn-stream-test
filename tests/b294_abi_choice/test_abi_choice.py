#!/usr/bin/env python3
"""B294: one ABI per APK when the overlay library is given; nothing changed when it is not.
    python3 -m unittest discover -s tests/b294_abi_choice -v
Runs Gradle's configuration and the app's choice task only: no APK is built. The library given is the pinned one
(skipped where it is not built); a made-up file shows the pin still stops a wrong one.
"""
from __future__ import annotations

import hashlib
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "PrivyHub"
PIN = APP / "overlay" / "AAR_PIN"
REAL_AAR = Path.home() / "privyhub_toolchains" / "out" / "privyoverlay.aar"


def gradle(*props: str) -> tuple[int, str]:
    env = dict(os.environ)
    env.setdefault("TMPDIR", str(Path.home() / "privyhub_toolchains" / "tmp"))
    p = subprocess.run(["bash", "./gradlew", "-q", ":app:privyhubBuildChoice", *props], cwd=APP, env=env,
                       capture_output=True, text=True, timeout=600)
    return p.returncode, p.stdout + p.stderr


def choice(out: str) -> str:
    m = re.search(r"PRIVYHUB_BUILD_CHOICE (.+)", out)
    return m.group(1).strip() if m else ""


def pinned_aar() -> str:
    """The real library when it matches the pin (the hub with B286's tools); else the test is skipped."""
    want = next(l.split()[0] for l in PIN.read_text().splitlines() if l.strip() and not l.startswith("#"))
    if not REAL_AAR.exists() or hashlib.sha256(REAL_AAR.read_bytes()).hexdigest() != want:
        raise unittest.SkipTest("the pinned library is not built here")
    return str(REAL_AAR)


class AbiChoice(unittest.TestCase):
    def test_absent_is_f(self):
        rc, out = gradle()
        self.assertEqual(rc, 0, out)
        self.assertEqual(choice(out), "overlay=none abi=all jni_compressed=default")

    def test_each_abi_alone_and_packed(self):
        aar = pinned_aar()
        for abi in ("armeabi-v7a", "arm64-v8a", "x86_64"):
            rc, out = gradle(f"-Pprivyhub.overlayAar={aar}", f"-Pprivyhub.abi={abi}")
            self.assertEqual(rc, 0, out)
            self.assertEqual(choice(out), f"overlay=given abi={abi} jni_compressed=true")

    def test_library_without_an_abi_stops(self):
        rc, out = gradle(f"-Pprivyhub.overlayAar={pinned_aar()}")
        self.assertNotEqual(rc, 0)
        self.assertIn("name one ABI", out)
        rc, out = gradle(f"-Pprivyhub.overlayAar={pinned_aar()}", "-Pprivyhub.abi=mips")
        self.assertNotEqual(rc, 0)

    def test_abi_without_the_library_stops(self):
        rc, out = gradle("-Pprivyhub.abi=armeabi-v7a")
        self.assertNotEqual(rc, 0)
        self.assertIn("only for a build given the overlay library", out)

    def test_a_wrong_library_stops(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as d:
            f = Path(d) / "other.aar"
            f.write_bytes(b"not the pinned library")
            rc, out = gradle(f"-Pprivyhub.overlayAar={f}", "-Pprivyhub.abi=armeabi-v7a")
            self.assertNotEqual(rc, 0)
            self.assertIn("does not match the pin", out)


if __name__ == "__main__":
    unittest.main()
