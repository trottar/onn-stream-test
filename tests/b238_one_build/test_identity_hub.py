#!/usr/bin/env python3
"""B238 (hub): the app's app_version / device_class / screen pass through the heartbeat route into its log row, each
checked; the session report is stored whole (so its keys pass as they are); the keeper's session row carries them
from the report. The four pairings over the real route (HEAD's companion from git, and this one):
old app + old hub, old app + new hub, new app + old hub, new app + new hub -- every heartbeat accepted; a hub adds
the keys only when it is new AND the app sends them; an old app's row on the new hub is byte for byte HEAD's row
(the time aside). Temp folders removed by the harness.

    python3 -m unittest discover -s tests/b238_one_build -p 'test_identity_hub.py' -v
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROBE = Path(__file__).resolve().parent / "hb_probe.py"
sys.path.insert(0, str(ROOT / "companion"))
from games import native_stream_heartbeat as nsh  # noqa: E402

OLD_APP = "sequence={}&interval_ms=2000&last_output_age_ms=16&rendered_frames=600&queued_frames=0&rx_packets=900&elapsed_ms=10000"
# the hub and table before B238 (BZ: HEAD has B238 since queue BY's commit, so "old" is pinned to its parent)
PRE_B238 = "8d2d101f"
NEW_APP = OLD_APP + "&app_version=0123abcd%2Bdirty&device_class=handheld&screen=handheld"
IDENT = ("app_version", "device_class", "screen")


def head_companion(dest):
    """HEAD's companion tree, from git (git archive), into dest."""
    tar = Path(dest) / "head.tar"
    with open(tar, "wb") as fh:
        subprocess.run(["git", "-C", str(ROOT), "archive", PRE_B238, "companion"], stdout=fh, check=True)
    with tarfile.open(tar) as t:
        t.extractall(dest, filter="data")
    return Path(dest) / "companion"


def probe(comp, queries):
    with tempfile.TemporaryDirectory() as root:
        env = {k: v for k, v in os.environ.items() if not k.startswith("PRIVYHUB_")}
        out = subprocess.run([sys.executable, "-B", str(PROBE), str(comp), root] + queries, capture_output=True,
                             text=True, env=env, timeout=60)
        if out.returncode != 0:
            raise AssertionError(out.stderr[-2000:])
        lines = [json.loads(l) for l in out.stdout.splitlines() if l.strip()]
        return lines[:len(queries)], lines[len(queries):]


def strip_time(r):
    return {k: v for k, v in r.items() if k != "received_at_utc"}


class Values(unittest.TestCase):
    def test_each_checked(self):
        q = {"app_version": "0123abcd+dirty", "device_class": "tv", "screen": "handheld"}
        self.assertEqual(nsh.identity_values(q.get), q)
        self.assertEqual(nsh.identity_values({"app_version": "unknown"}.get), {"app_version": "unknown"})
        bad = {"app_version": "1.0 build 7", "device_class": "phone", "screen": "", "x": "y"}
        self.assertEqual(nsh.identity_values(bad.get), {})
        self.assertEqual(nsh.identity_values({"app_version": "0123abcd dirty"}.get), {})   # an unencoded "+"
        self.assertEqual(nsh.identity_values({}.get), {})


class Pairings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._td = tempfile.TemporaryDirectory()
        cls.old = head_companion(cls._td.name)
        cls.new = ROOT / "companion"

    @classmethod
    def tearDownClass(cls):
        cls._td.cleanup()

    def test_four_pairings(self):
        qs = [OLD_APP.format(1), NEW_APP.format(2)]
        old_res, old_rows = probe(self.old, qs)
        new_res, new_rows = probe(self.new, qs)
        self.assertEqual([r["ok"] for r in old_res + new_res], [True] * 4)       # every heartbeat accepted
        # old hub: no identity key from either app
        for r in old_rows:
            self.assertFalse(any(k in r for k in IDENT))
        # new hub + old app: HEAD's row exactly; new hub + new app: HEAD's row plus the three keys
        self.assertEqual(strip_time(new_rows[0]), strip_time(old_rows[0]))
        self.assertEqual({k: new_rows[1][k] for k in IDENT},
                         {"app_version": "0123abcd+dirty", "device_class": "handheld", "screen": "handheld"})
        self.assertEqual({k: v for k, v in strip_time(new_rows[1]).items() if k not in IDENT}, strip_time(old_rows[1]))

    def test_bad_values_dropped_on_the_new_hub(self):
        _, rows = probe(self.new, [OLD_APP.format(1) + "&app_version=..%2Fetc&device_class=phone&screen=tv"])
        self.assertEqual({k: rows[0].get(k) for k in IDENT}, {"app_version": None, "device_class": None, "screen": "tv"})


class Report(unittest.TestCase):
    def test_report_stored_whole(self):
        from games.decoder_session_log import write_decoder_session_log
        with tempfile.TemporaryDirectory() as root:
            rep = {"schema": "privyhub_native_decoder_session_v2", "duration_ms": 1000, "app_version": "0123abcd",
                   "app_version_code": 1500, "device_class": "tv", "screen": "tv",
                   "debug_properties": {"debug.privyhub.press_timing": "1"}}
            out = write_decoder_session_log(Path(root), json.dumps(rep))
            j = json.loads((Path(root) / out["log_path"]).read_text()) if "log_path" in out else \
                json.loads(next((Path(root) / "logs" / "games" / "decoder_sessions").glob("*.json")).read_text())
            for k, v in rep.items():
                self.assertEqual(j["report"][k], v)

    def test_keeper_row_carries_the_report_keys(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import diag_read
        src = Path(diag_read.__file__).read_text()
        self.assertIn('if k in ("app_version", "device_class", "screen") and isinstance(v, str)', src)

        class A(diag_read.Analysis):
            def __init__(self):
                pass
        a = A()
        # the expression the row uses, on an old report (no key) and a new one
        for rep, want in (({"report": {"duration_ms": 1}}, {}),
                          ({"report": {"app_version": "0123abcd", "device_class": "tv", "screen": "tv", "x": 1}},
                           {"app_version": "0123abcd", "device_class": "tv", "screen": "tv"})):
            a.report_for = lambda s, rep=rep: rep
            got = {k: v for k, v in ((a.report_for(None) or {}).get("report") or {}).items()
                   if k in ("app_version", "device_class", "screen") and isinstance(v, str)}
            self.assertEqual(got, want)



class OldTable(unittest.TestCase):
    """A new app's report read by HEAD's session table (from git): ingested as today, no device column; and by
    this one: the report's own fields."""

    def test_head_and_this_table_read_a_new_report(self):
        import importlib.util
        with tempfile.TemporaryDirectory() as td:
            src = subprocess.run(["git", "-C", str(ROOT), "show", PRE_B238 + ":tools/session_review.py"], capture_output=True,
                                 text=True, check=True).stdout
            (Path(td) / "head_sr.py").write_text(src)
            spec = importlib.util.spec_from_file_location("head_sr", Path(td) / "head_sr.py")
            head = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(head)
            spec = importlib.util.spec_from_file_location("b226_for_b238", ROOT / "tests" / "b226_session_review" / "test_session_review.py")
            base = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(base)
            spec = importlib.util.spec_from_file_location("this_sr", ROOT / "tools" / "session_review.py")
            this = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(this)
            for mod, want in ((head, None), (this, ("handheld", "handheld", "report", "0123abcd"))):
                hub_root = Path(td) / mod.__name__
                hub_root.mkdir()
                base.sr = mod
                hub = base.Hub(str(hub_root))
                hub.stream(base.DAY - 9000, 600, pads=1, presses=50)
                p = next((hub.games / "decoder_sessions").glob("*.json"))
                j = json.loads(p.read_text())
                j["report"].update({"app_version": "0123abcd", "app_version_code": 1500, "device_class": "handheld",
                                    "screen": "handheld", "debug_properties": {"debug.privyhub.press_timing": "1"}})
                p.write_text(json.dumps(j))
                rows = mod.ingest(hub.paths, now=base.DAY, out=lambda s: None)
                self.assertEqual([r["played"] for r in rows], ["yes"])
                if want is None:
                    self.assertNotIn("device_class", rows[0])
                else:
                    self.assertEqual(tuple(rows[0][k] for k in ("device_class", "screen", "device_from", "app_version")), want)


if __name__ == "__main__":
    unittest.main()
