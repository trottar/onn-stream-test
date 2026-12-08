#!/usr/bin/env python3
"""B425 (queue DK): a device still called by the app's default name is shown by its class word, behind
`PRIVYHUB_CLASS_NAMES=1` (built off). Absent: every answer as today. The rows keep the stored names.

    python3 -m unittest discover -s tests/b424_dk -v

B346's rig (the real games plugin, broker and switch). Devices made up; the default is the app's own literal.
"""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import cast  # noqa: E402
import class_names  # noqa: E402

_spec = importlib.util.spec_from_file_location("b346_rig_b425", ROOT / "tests/b346_switch/test_switch.py")
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)

DEFAULT = "PrivyHub client"
TVBOX = cast.Caller("session", "dev-box1", DEFAULT)
TVBOX2 = cast.Caller("session", "dev-box2", DEFAULT)
TAB0 = cast.Caller("session", "dev-tab0", DEFAULT)
PHONE0 = cast.Caller("session", "dev-phone0", "")
GIVEN = S.PHONE                         # a name the user gave
G1 = S.G1


def tearDownModule():
    S.tearDownModule()


def poll(r, who, cls, form=None, menu=True):
    q = {"class": cls, "menu": "1" if menu else "0", "takes": "1", "sw": "1"}
    if form:
        q["form"] = form
    return r.post(who, "cast-poll", **q)


def rig(on=True, order=()):
    r = S.Rig(on=True)
    r.G._class_names = class_names if on else None
    r.p._class_names = class_names.Names(lambda: list(order)) if on else None
    return r


def names(answer):
    return sorted(t["name"] for t in answer["targets"])


class Flag(unittest.TestCase):
    def test_only_exactly_one(self):
        self.assertFalse(class_names.enabled({}))
        self.assertFalse(class_names.enabled({"PRIVYHUB_CLASS_NAMES": "yes"}))
        self.assertTrue(class_names.enabled({"PRIVYHUB_CLASS_NAMES": "1"}))

    def test_default_or_given(self):
        for n in (DEFAULT, "privyhub  CLIENT", "", "  "):
            self.assertTrue(class_names.is_default(n))
        for n in ("Living room", "Den phone", "client"):
            self.assertFalse(class_names.is_default(n))


class Absent(unittest.TestCase):
    def test_the_answers_are_todays(self):
        r = rig(on=False)
        poll(r, TVBOX, "tv", "tv")
        poll(r, GIVEN, "handheld", "phone")
        self.assertIn(DEFAULT, names(r.post(GIVEN, "cast-targets")))


class ByClass(unittest.TestCase):
    def test_each_class_word_and_a_given_name_as_given(self):
        r = rig()
        poll(r, TVBOX, "tv", "tv")
        poll(r, TAB0, "handheld", "tablet")
        poll(r, PHONE0, "handheld", "phone")
        poll(r, GIVEN, "handheld", "phone")
        self.assertEqual(names(r.post(GIVEN, "cast-targets")), ["Phone", "TV", "Tablet"])
        self.assertIn("Phone", names(r.post(TVBOX, "cast-targets")))     # the given name, as given
        self.assertIn(GIVEN.name, names(r.post(TVBOX, "cast-targets")))

    def test_an_older_build_without_its_form(self):
        r = rig()
        poll(r, TVBOX, "tv")
        poll(r, TAB0, "handheld")
        self.assertEqual(names(r.post(GIVEN, "cast-targets")), ["Phone or tablet", "TV"])

    def test_two_of_a_class_by_pairing_order(self):
        r = rig(order=("dev-box2", "dev-box1"))
        poll(r, TVBOX, "tv", "tv")
        poll(r, TVBOX2, "tv", "tv")
        got = {t["id"]: t["name"] for t in r.post(GIVEN, "cast-targets")["targets"]}
        self.assertEqual(got["dev-box2"], "TV")
        self.assertEqual(got["dev-box1"], "TV 2")


class EachPlace(unittest.TestCase):
    def setUp(self):
        self.r = rig()
        for d in (TVBOX, TAB0):
            poll(self.r, d, "tv" if d is TVBOX else "handheld", "tv" if d is TVBOX else "tablet")
        poll(self.r, GIVEN, "handheld", "phone")

    def test_moved_to_and_its_notice(self):
        r = self.r
        r.launch(GIVEN, G1)
        r.ready(GIVEN)
        out = r.post(GIVEN, "cast-move", target="dev-box1")
        self.assertEqual(out["text"], "Moved to TV")
        note = r.post(GIVEN, "cast-status")["notice"]
        self.assertEqual(note["text"], "Moved to TV")

    def test_playing_on_and_the_refusal(self):
        r = self.r
        r.launch(TVBOX, G1)
        r.ready(TVBOX)
        st = r.get(GIVEN, "status")["cast"]
        self.assertEqual(st["owner_name"], "TV")
        refused = r.post(GIVEN, "stop")
        self.assertIn("playing on TV", refused["text"])

    def test_the_switch_and_moving_words(self):
        r = self.r
        r.launch(TVBOX, G1)
        r.ready(TVBOX)
        r.post(GIVEN, "cast-switch")
        note = r.post(TVBOX, "cast-status")["notice"]
        self.assertEqual(note["text"], f"Moved to {GIVEN.name}")       # a given name stays
        r2 = rig()
        poll(r2, TVBOX, "tv", "tv")
        poll(r2, GIVEN, "handheld", "phone")
        r2.launch(GIVEN, G1)
        r2.ready(GIVEN)
        r2.post(TVBOX, "cast-switch")
        self.assertEqual(r2.post(GIVEN, "cast-status")["notice"]["text"], "Moved to TV")

    def test_a_raised_refusal_is_reworded(self):
        r = self.r
        r.launch(TVBOX, G1)
        r.ready(TVBOX)
        with self.assertRaises(RuntimeError) as cm:
            r.post(GIVEN, "native-stream-start")
        self.assertNotIn(DEFAULT, str(cm.exception))

    def test_rows_keep_the_stored_names(self):
        r = self.r
        r.launch(GIVEN, G1)
        r.ready(GIVEN)
        r.post(GIVEN, "cast-move", target="dev-box1")
        started = [x for x in r.rows("cast") if x.get("step") == "move_started"][0]
        self.assertEqual(started["to_name"], DEFAULT)


if __name__ == "__main__":
    unittest.main()
