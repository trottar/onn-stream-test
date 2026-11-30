#!/usr/bin/env python3
"""B258: two hub flags for the direct path at home, each absent = today.

    python3 -m unittest discover -s tests/b258_home_flags -v

- PRIVYHUB_LAN_START_RUNG (inside PRIVYHUB_REMOTE=1's umbrella): a lan session starts at a lower LAN rung.
- PRIVYHUB_FEC_SCHEME_LAN=xor8_2: the 8+2 FEC on a non-overlay client only, not counted as an encoder override.
No stream, no companion; addresses built from integers; module globals put back after each test.
"""
from __future__ import annotations

import ipaddress
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import adaptive_bitrate_live as live  # noqa: E402
import native_fec_relay as nfr  # noqa: E402
import native_stream as ns  # noqa: E402
import remote_ladder as rl  # noqa: E402
import remote_umbrella as ru  # noqa: E402
from diagnostics import c3_linux_actuator_probe as probe  # noqa: E402

OVERLAY = str(rl.OVERLAY_NETWORKS[0][77])
LAN = str(ipaddress.ip_address(0xC0A80117))
GLOBALS = ((ns, "START_RUNG"), (live, "START_RUNG"), (live, "REMOTE_LADDER"), (live, "REMOTE_CAP"),
           (probe, "REMOTE_LADDER"))


class Rec:
    def __init__(self):
        self.rows = []

    def _log(self, event, **kw):
        self.rows.append(dict(kw, event=event))


def umbrella(environ, rec=None):
    env = {"PRIVYHUB_REMOTE": "1", **environ}
    return ru.RemoteUmbrella(rec or Rec(), env, live=live, native=ns, service=lambda: None, probe=lambda: probe,
                             is_overlay=lambda ip: ip == OVERLAY, overlay_path=lambda: "direct", threaded=False)


class LanStartRung(unittest.TestCase):
    def setUp(self):
        self.saved = [(m, a, getattr(m, a)) for m, a in GLOBALS]

    def tearDown(self):
        for m, a, v in self.saved:
            setattr(m, a, v)

    def test_absent_lan_is_today(self):
        u = umbrella({})
        self.assertIsNone(u.lan_start)
        self.assertEqual(u.note_stream_start(LAN), ru.CLASS_LAN)
        self.assertIsNone(ns.START_RUNG)
        self.assertIsNone(live.START_RUNG)
        self.assertNotIn("lan_start_rung", u.config())
        self.assertEqual(u.config()["lan"], "today's, byte for byte")

    def test_lan_starts_at_the_rung_and_remote_is_untouched(self):
        rec = Rec()
        u = umbrella({"PRIVYHUB_LAN_START_RUNG": "5000"}, rec)
        u.note_stream_start(LAN)
        self.assertIs(ns.START_RUNG, u.lan_start)
        self.assertIs(live.START_RUNG, u.lan_start)
        self.assertEqual(ns.START_RUNG.encoder_kwargs(LAN), {"bitrate_kbps": 5000, "max_bitrate_kbps": 5000})
        self.assertEqual(u.lan_start.last["path_class"], "lan")
        self.assertEqual(rec.rows[-1]["lan_start_rung"], "5000")
        # a remote session next: the umbrella's own floor, as before
        u.note_stream_start(OVERLAY)
        self.assertIs(ns.START_RUNG, u.start)
        # and lan again: the lan rung, not the remote floor
        u.note_stream_start(LAN)
        self.assertIs(ns.START_RUNG, u.lan_start)
        self.assertNotIn("lan_start_rung", [r for r in rec.rows if r.get("class") != ru.CLASS_LAN][0])
        self.assertEqual(u.config()["lan_start_rung"], {"requested": "5000", "in_force": True})

    def test_floor_is_5000_and_bad_values_are_today(self):
        u = umbrella({"PRIVYHUB_LAN_START_RUNG": "floor"})
        u.note_stream_start(LAN)
        self.assertEqual(ns.START_RUNG.encoder_kwargs(LAN)["bitrate_kbps"], 5000)
        for bad in ("7000", "4000", "abc", "5100", "cap"):
            ns.START_RUNG = live.START_RUNG = None          # one umbrella per hub: a fresh start for each value
            u = umbrella({"PRIVYHUB_LAN_START_RUNG": bad})
            self.assertIsNone(u.lan_start, bad)
            u.note_stream_start(LAN)
            self.assertIsNone(ns.START_RUNG, bad)
            self.assertFalse(u.config()["lan_start_rung"]["in_force"])
        for empty in ("", "  "):
            self.assertIsNone(umbrella({"PRIVYHUB_LAN_START_RUNG": empty}).lan_start)

    def test_an_explicit_start_rung_line_governs(self):
        u = umbrella({"PRIVYHUB_LAN_START_RUNG": "5000", "PRIVYHUB_START_RUNG": "floor"})
        self.assertIsNone(u.lan_start)
        self.assertIn("explicit", u.config()["lan_start_rung"]["note"])


class LanFecScheme(unittest.TestCase):
    def setUp(self):
        self.env = {k: os.environ.get(k) for k in (nfr.FEC_SCHEME_ENV, nfr.FEC_SCHEME_LAN_ENV)}
        for k in self.env:
            os.environ.pop(k, None)
        self.relay = object.__new__(nfr.NativeVideoFecRelay)

    def tearDown(self):
        for k, v in self.env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def scheme(self, ip):
        self.relay._configure_scheme(ip)
        return self.relay.fec_scheme, self.relay.fec_scheme_source

    def test_absent_is_today_on_both_paths(self):
        self.assertEqual(self.scheme(LAN), ("xor8_1", "profile"))
        self.assertEqual(self.scheme(OVERLAY), ("xor8_1", "profile"))
        self.relay._configure_scheme()                       # today's call shape
        self.assertEqual(self.relay.fec_scheme, "xor8_1")

    def test_lan_only(self):
        os.environ[nfr.FEC_SCHEME_LAN_ENV] = "xor8_2"
        self.assertEqual(self.scheme(LAN), ("xor8_2", "lan_env"))
        self.assertEqual(self.scheme(OVERLAY), ("xor8_1", "profile"))
        self.assertEqual(self.scheme(None), ("xor8_1", "profile"))
        for bad in ("xor8_1", "yes", "1", ""):
            os.environ[nfr.FEC_SCHEME_LAN_ENV] = bad
            self.assertEqual(self.scheme(LAN), ("xor8_1", "profile"), bad)

    def test_the_global_line_governs_every_path(self):
        os.environ[nfr.FEC_SCHEME_LAN_ENV] = "xor8_2"
        os.environ[nfr.FEC_SCHEME_ENV] = "xor8_1"
        self.assertEqual(self.scheme(LAN), ("xor8_1", "env"))

    def test_not_an_encoder_override(self):
        # the ladder refuses every step while any_override is true; only the global line is read for it
        src = (ROOT / "companion" / "native_stream.py").read_text()
        self.assertNotIn("FEC_SCHEME_LAN", src)
        os.environ[nfr.FEC_SCHEME_LAN_ENV] = "xor8_2"
        self.assertFalse((os.environ.get(ns.FEC_SCHEME_ENV) or "").strip())


if __name__ == "__main__":
    unittest.main()
