#!/usr/bin/env python3
"""B332: who owns the running game, Play on TV and Move a running game (`PRIVYHUB_CAST=1`; absent = today).

    python3 -m unittest discover -s tests/b332_cast -v

The real games plugin (`object.__new__`, its real launch / stop / ready paths) over a fake emulator, a fake stream
and a fake recovery log; the real broker on a hand-driven clock. Devices: a TV and a tablet, paired; an unpaired
LAN client. No address, title or game id appears in a row.
"""

from __future__ import annotations

import importlib.util
import json
import sys
import types
import unittest
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import cast  # noqa: E402

TV = cast.Caller("session", "dev-tv", "Living room")
TAB = cast.Caller("session", "dev-tab", "Tablet")
PHONE = cast.Caller("session", "dev-phone", "Phone")
LEGACY = cast.Caller("legacy", "legacy-lan", "")
G1 = {"id": "g-one", "title": "Game One", "system": "psx", "relative_path": "x"}
G2 = {"id": "g-two", "title": "Game Two", "system": "psx", "relative_path": "y"}
GAMES = {g["id"]: g for g in (G1, G2)}


def _load():
    spec = importlib.util.spec_from_file_location("g_b332", ROOT / "companion/plugins/games.py")
    G = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(G)
    return G


GAMES_MOD = _load()


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


class Emu:
    def __init__(self):
        self.game = None
        self.paused = False
        self.recovery = False
        self.log: list[tuple] = []

    def status(self):
        return {"active": self.game is not None, "paused": self.paused,
                "game": {"id": self.game, "title": GAMES[self.game]["title"]} if self.game else {}}

    def launch(self, game, **kw):
        if self.game == game["id"]:
            self.log.append(("same", game["id"]))
        else:
            self.game = game["id"]
            self.log.append(("launch", game["id"]))
        return {"active": True}

    def pause(self):
        self.paused = True
        return self.status()

    def resume(self):
        self.paused = False
        return self.status()

    def stop(self):
        self.log.append(("stop", self.game))
        self.game = None
        self.paused = False
        return {"active": False}

    def save_recovery_state(self):
        self.recovery = True
        self.log.append(("recovery_save",))
        return {"ok": True}

    def discard_recovery_state(self):
        self.log.append(("recovery_discard",))
        removed, self.recovery = self.recovery, False
        return {"removed": removed}

    # B389 (queue DF): a switch's kept save in its own place (under PRIVYHUB_SWITCH_SAVE_ASIDE), never the recovery's
    def save_switch_state(self):
        self.switch_kept = True
        self.log.append(("switch_save",))
        return {"ok": True}

    def discard_switch_state(self):
        self.log.append(("switch_discard",))
        removed, self.switch_kept = getattr(self, "switch_kept", False), False
        return {"removed": removed}

    def save_state(self, *a, **k):          # a user slot: never called by anything here
        raise AssertionError("a user slot was written")


class Stream:
    def __init__(self):
        self.active = False
        self.log: list[tuple] = []

    def ensure_game_controller(self, ip):
        self.log.append(("controller", ip))

    def end_game_session(self):
        self.active = False
        self.log.append(("end",))
        return {}

    def status(self):
        return {"active": self.active}

    def stop(self):
        self.active = False
        self.log.append(("stop",))
        return {"active": False}


class Recovery:
    _input_hold_b8 = None
    _stall_owner = None

    def __init__(self):
        self.rows: list[dict] = []

    def _log(self, event, **fields):
        self.rows.append({"event": event, **fields})

    def session_ended(self):
        pass

    def note_gameplay_released(self):
        return {}

    def status(self):
        return {}


class Rig:
    def __init__(self, on: bool):
        self.G = GAMES_MOD
        self.G._cast = cast if on else None
        p = object.__new__(self.G.GamesPlugin)
        p._emulator = Emu()
        p._native_stream = Stream()
        p._recovery = Recovery()
        p._find_game_by_id = lambda gid: dict(GAMES[gid])
        p._game_discs = lambda g: 0
        p._log_launch_ports = lambda *a: None
        p._record_game_launch = lambda g: {}
        p._adaptive_bitrate_session_ended = lambda: None
        self.clock = Clock()
        p._cast_broker = cast.CastBroker(p._recovery._log, clock=self.clock) if on else None
        self.p = p

    @property
    def emu(self):
        return self.p._emulator

    def post(self, who, action, **q):
        cast.set_caller(who)
        try:
            return self.p.handle_post_request(action, urlencode(q), "client")
        finally:
            cast.set_caller(None)

    def get(self, who, action):
        cast.set_caller(who)
        try:
            return self.p.handle(action, "")
        finally:
            cast.set_caller(None)

    def launch(self, who, game, **q):
        return self.post(who, "launch", id=game["id"], **q)

    def ready(self, who):
        self.p._native_stream.active = True     # the device's own native-stream-start
        return self.post(who, "native-stream-ready")

    def poll(self, who, cls, menu=True, takes=True):
        return self.post(who, "cast-poll", **{"class": cls, "menu": "1" if menu else "0",
                                              "takes": "1" if takes else "0"})

    def cast_rows(self):
        return [r for r in self.p._recovery.rows if r["event"] == "cast"]


def tearDownModule():
    GAMES_MOD._cast = None
    cast.set_caller(None)


class Absent(unittest.TestCase):
    """No flag: a second device's launch is today's -- a different title ends the first, the same title stays."""

    def test_second_device_different_title_ends_first_silently(self):
        r = Rig(on=False)
        r.launch(TAB, G1)
        out = r.launch(TV, G2)
        self.assertTrue(out.get("active"))
        self.assertNotIn("ownership", out)
        self.assertEqual([e for e in r.emu.log if e[0] in ("launch", "stop")],
                         [("launch", "g-one"), ("stop", "g-one"), ("launch", "g-two")])

    def test_same_title_stays(self):
        r = Rig(on=False)
        r.launch(TAB, G1)
        r.launch(TV, G1)
        self.assertEqual(r.emu.log, [("launch", "g-one"), ("same", "g-one")])

    def test_no_cast_routes_and_no_status_field(self):
        r = Rig(on=False)
        with self.assertRaises(ValueError):
            r.poll(TV, "tv")
        status = r.get(TV, "status")
        self.assertNotIn("cast", status)
        self.assertEqual(r.p._recovery.rows, [])


class Ownership(unittest.TestCase):
    def setUp(self):
        self.r = Rig(on=True)
        self.r.launch(TAB, G1)

    def test_status_says_cast_and_who_owns(self):
        st = self.r.get(TV, "status")
        self.assertEqual(st["cast"]["v"], 1)
        self.assertEqual(st["cast"]["owner_name"], "Tablet")
        self.assertFalse(st["cast"]["owned_here"])
        self.assertTrue(self.r.get(TAB, "status")["cast"]["owned_here"])

    def test_different_title_is_asked_and_nothing_ends(self):
        out = self.r.launch(TV, G2)
        self.assertFalse(out["ok"])
        self.assertEqual(out["ownership"]["text"], "The hub is running a game on Tablet.")
        self.assertFalse(out["ownership"]["same_title"])
        self.assertEqual(self.r.emu.game, "g-one")
        self.assertNotIn(("stop", "g-one"), self.r.emu.log)

    def test_leave_it(self):
        self.r.launch(TV, G2)            # asked; "Leave it" sends nothing
        self.assertEqual(self.r.emu.game, "g-one")
        self.assertTrue(self.r.get(TAB, "status")["cast"]["owned_here"])

    def test_take_it_over_ends_first_and_tells_it(self):
        out = self.r.launch(TV, G2, take_over="1")
        self.assertTrue(out["active"])
        self.assertEqual([e for e in self.r.emu.log if e[0] in ("launch", "stop")],
                         [("launch", "g-one"), ("stop", "g-one"), ("launch", "g-two")])
        note = self.r.post(TAB, "cast-status")["notice"]
        self.assertEqual(note["kind"], "ended")
        self.assertIn("Living room started another game", note["text"])
        self.assertTrue(self.r.get(TV, "status")["cast"]["owned_here"])

    def test_same_title_is_asked_as_a_move(self):
        out = self.r.launch(TV, G1)
        self.assertTrue(out["ownership"]["same_title"])
        self.assertEqual(out["ownership"]["take_over"], "Move it here")
        out = self.r.launch(TV, G1, take_over="1")
        self.assertTrue(out["active"])
        self.assertNotIn(("stop", "g-one"), self.r.emu.log)
        self.assertIn(("stop",), self.r.p._native_stream.log)     # the tablet's stream ended
        self.assertEqual(self.r.post(TAB, "cast-status")["notice"]["text"], "Moved to Living room")

    def test_owner_relaunch_is_not_asked(self):
        self.assertTrue(self.r.launch(TAB, G1)["active"])
        self.assertTrue(self.r.launch(TAB, G2)["active"])


class PlayOnTv(unittest.TestCase):
    def setUp(self):
        self.r = Rig(on=True)
        self.r.poll(TV, "tv")
        self.r.poll(TAB, "handheld", takes=False)

    def request(self, who=TAB, target="dev-tv", **q):
        return self.r.post(who, "cast-request", id=G1["id"], target=target, **q)

    def test_targets(self):
        out = self.r.post(TAB, "cast-targets", **{"class": "tv"})
        self.assertEqual(out["targets"], [{"id": "dev-tv", "name": "Living room", "class": "tv"}])
        # the tablet takes no casts: never offered to the TV
        self.assertEqual(self.r.post(TV, "cast-targets", **{"class": "handheld"})["targets"], [])

    def test_picked_up_and_started(self):
        sent = self.request()
        self.assertTrue(sent["ok"])
        pick = self.r.poll(TV, "tv")["pickup"]
        self.assertEqual(pick["text"], "Starting Game One — sent from Tablet")
        self.assertEqual(pick["cancel_s"], cast.CANCEL_S)
        self.assertEqual(self.r.post(TAB, "cast-result", request=sent["request"])["state"], "picked")
        out = self.r.launch(TV, G1, cast=pick["request"])     # exactly as if chosen there
        self.assertTrue(out["active"])
        self.assertEqual(self.r.p._native_stream.log[0], ("controller", "client"))
        self.r.post(TV, "cast-answer", request=pick["request"], answer="started")
        res = self.r.post(TAB, "cast-result", request=sent["request"])
        self.assertEqual((res["state"], res["text"]), ("started", "Started on Living room."))
        self.assertTrue(self.r.get(TV, "status")["cast"]["owned_here"])

    def test_cancelled_on_the_tv(self):
        sent = self.request()
        pick = self.r.poll(TV, "tv")["pickup"]
        self.r.post(TV, "cast-answer", request=pick["request"], answer="cancelled")
        res = self.r.post(TAB, "cast-result", request=sent["request"])
        self.assertEqual((res["state"], res["text"]), ("cancelled", "Cancelled on Living room."))
        self.assertIsNone(self.r.emu.game)

    def test_timed_out_not_picked(self):
        sent = self.request()
        self.r.clock.t += cast.HOLD_S + 1
        res = self.r.post(TAB, "cast-result", request=sent["request"])
        self.assertEqual(res["state"], "timed_out")
        self.assertIn("didn't pick it up", res["text"])

    def test_timed_out_after_pickup(self):
        sent = self.request()
        self.r.poll(TV, "tv")
        self.r.clock.t += cast.PICKED_S + 1
        self.assertEqual(self.r.post(TAB, "cast-result", request=sent["request"])["state"], "timed_out")

    def test_refused_by_the_setting(self):
        self.r.poll(TV, "tv", takes=False)
        out = self.request()
        self.assertEqual(out["refused"], "setting")
        self.assertEqual(out["text"], "Living room is set not to take games from other devices.")

    def test_tv_not_on_its_menu(self):
        self.r.poll(TV, "tv", menu=False)
        self.assertEqual(self.request()["text"], "Open PrivyHub on the TV first.")
        self.r.poll(TV, "tv")
        self.r.clock.t += cast.MENU_FRESH_S + 0.5          # its last menu poll too old
        self.assertEqual(self.request()["refused"], "not_on_menu")

    def test_tv_already_playing_is_the_question(self):
        self.r.launch(TV, G2)
        self.r.poll(TV, "tv", menu=False)               # in its stream, not on its menu
        out = self.request()
        self.assertEqual(out["ownership"]["text"], "The hub is running a game on Living room.")
        self.assertEqual(self.r.emu.game, "g-two")
        out = self.request(take_over="1")
        self.assertTrue(out["ok"])
        self.assertIn(("stop", "g-two"), self.r.emu.log)
        self.assertEqual(self.r.post(TV, "cast-status")["notice"]["kind"], "ended")
        pick = self.r.poll(TV, "tv")["pickup"]          # back on its menu, it picks the request up
        self.assertTrue(self.r.launch(TV, G1, cast=pick["request"])["active"])

    def test_sender_playing_its_own_game_consents(self):
        self.r.launch(TAB, G2)
        sent = self.request()
        self.assertTrue(sent["ok"])
        pick = self.r.poll(TV, "tv")["pickup"]
        self.assertTrue(self.r.launch(TV, G1, cast=pick["request"])["active"])
        self.assertIn(("stop", "g-two"), self.r.emu.log)

    def test_unpaired_or_unknown_asker(self):
        for action, q in (("cast-request", {"id": G1["id"], "target": "dev-tv"}), ("cast-poll", {}),
                          ("cast-targets", {}), ("cast-move", {"target": "dev-tv"})):
            out = self.r.post(LEGACY, action, **q)
            self.assertEqual(out["refused"], "unpaired", action)
            self.assertEqual(out["text"], "Pair this device with the hub first.")
        self.assertEqual(self.request(target="dev-nobody")["refused"], "unknown_target")
        res = self.r.post(PHONE, "cast-result", request=self.request()["request"])
        self.assertEqual(res["refused"], "unknown_request")       # not its request


class Move(unittest.TestCase):
    def setUp(self):
        self.r = Rig(on=True)
        self.r.poll(TV, "tv")
        self.r.poll(TAB, "handheld", takes=True)

    def move(self, src, dst_id):
        return self.r.post(src, "cast-move", target=dst_id)

    def test_handheld_to_tv(self):
        self.r.launch(TAB, G1)
        self.r.ready(TAB)
        out = self.move(TAB, "dev-tv")
        self.assertEqual(out["text"], "Moved to Living room")
        self.assertTrue(self.r.emu.paused)
        self.assertTrue(self.r.emu.recovery)
        self.assertFalse(self.r.p._native_stream.active)
        self.assertEqual(self.r.post(TAB, "cast-status")["notice"]["text"], "Moved to Living room")
        pick = self.r.poll(TV, "tv")["pickup"]
        self.assertEqual((pick["kind"], pick["cancel_s"]), ("move", 0))
        self.assertTrue(self.r.launch(TV, G1)["active"])       # not asked: it is the move's device
        self.assertEqual([e for e in self.r.emu.log if e[0] == "stop"], [])
        self.assertFalse(self.r.get(TV, "status")["cast"]["owned_here"])   # not before its picture is up
        rd = self.r.ready(TV)
        self.assertEqual(rd["cast_move"]["state"], "done")
        self.assertFalse(self.r.emu.paused)
        self.assertFalse(self.r.emu.recovery)
        self.assertTrue(self.r.get(TV, "status")["cast"]["owned_here"])

    def test_tv_to_handheld_and_back(self):
        self.r.launch(TV, G1)
        self.r.ready(TV)
        self.assertTrue(self.move(TV, "dev-tab")["ok"])
        self.r.poll(TAB, "handheld", takes=True)
        self.r.launch(TAB, G1)
        self.r.ready(TAB)
        self.assertTrue(self.r.get(TAB, "status")["cast"]["owned_here"])
        self.r.poll(TV, "tv")
        self.assertTrue(self.move(TAB, "dev-tv")["ok"])
        self.r.poll(TV, "tv")
        self.r.launch(TV, G1)
        self.assertEqual(self.r.ready(TV)["cast_move"]["state"], "done")
        self.assertEqual(self.r.emu.game, "g-one")
        self.assertEqual([e for e in self.r.emu.log if e[0] in ("stop", "launch")], [("launch", "g-one")])

    def test_second_never_starts(self):
        self.r.launch(TAB, G1)
        self.r.ready(TAB)
        self.move(TAB, "dev-tv")
        self.r.clock.t += cast.MOVE_S + 1
        note = self.r.post(TAB, "cast-status")["notice"]
        self.assertEqual(note["kind"], "move_failed")
        self.assertTrue(note["resume"])
        self.assertIn("didn't start it. The game is paused here.", note["text"])
        self.assertTrue(self.r.emu.paused)
        self.assertEqual(self.r.emu.game, "g-one")
        self.assertIn("ownership", self.r.launch(TV, G1))        # the TV is now only a second device
        self.assertTrue(self.r.launch(TAB, G1)["active"])        # RESUME on the tablet
        self.r.ready(TAB)
        self.assertFalse(self.r.emu.paused)
        self.assertFalse(self.r.emu.recovery)

    def test_only_the_owner_moves_and_only_to_a_device_on_its_menu(self):
        self.r.launch(TAB, G1)
        self.assertEqual(self.move(TV, "dev-tab")["refused"], "not_owner")
        self.r.poll(TV, "tv", menu=False)
        self.assertEqual(self.move(TAB, "dev-tv")["refused"], "not_on_menu")
        self.r.poll(TV, "tv", takes=False)
        self.assertEqual(self.move(TAB, "dev-tv")["refused"], "setting")
        self.assertFalse(self.r.emu.recovery)          # nothing kept, nothing stopped
        self.assertNotIn(("stop",), self.r.p._native_stream.log)

    def test_no_user_slot_and_rows_carry_no_title_or_id(self):
        self.r.launch(TAB, G1)
        self.r.ready(TAB)
        self.move(TAB, "dev-tv")
        self.r.poll(TV, "tv")
        self.r.launch(TV, G1)
        self.r.ready(TV)
        rows = self.r.cast_rows()
        self.assertTrue(rows)
        events = [r["step"] for r in rows]
        self.assertIn("move_started", events)
        self.assertIn("cast_done", events)
        text = json.dumps(rows)
        for secret in ("g-one", "Game One", "client"):
            self.assertNotIn(secret, text)
        for r in rows:
            if "from_class" in r:
                self.assertIn(r["from_class"], ("tv", "handheld", "unknown", "unpaired"))




class StreamGuard(unittest.TestCase):
    """Only the owner starts or stops the stream: the first device's screen closing after a move never ends the
    second device's stream; a move's device may start."""

    def setUp(self):
        self.r = Rig(on=True)
        self.r.poll(TV, "tv")
        self.r.launch(TAB, G1)
        self.r.ready(TAB)

    def test_a_non_owner_stop_is_ignored(self):
        self.r.launch(TV, G1, take_over="1")             # the TV took it
        self.r.ready(TV)
        out = self.r.post(TAB, "native-stream-stop")      # the tablet's screen closing
        self.assertEqual(out["ignored"], "not_owner")
        self.assertTrue(self.r.p._native_stream.active)
        self.assertFalse(self.r.emu.paused)

    def test_a_non_owner_start_is_refused_in_words(self):
        with self.assertRaises(RuntimeError) as cm:
            self.r.post(TV, "native-stream-start")
        self.assertIn("This game is playing on Tablet.", str(cm.exception))

    def test_a_moves_device_may_start(self):
        self.r.post(TAB, "cast-move", target="dev-tv")
        self.r.poll(TV, "tv")
        self.assertIsNone(self.r.p._cast_broker.stream_guard(TV, "native-stream-start"))
        self.assertIsNone(self.r.p._cast_broker.stream_guard(TAB, "native-stream-stop"))   # still the owner

    def test_details_say_whose_game(self):
        self.r.p.details = lambda q: {"ok": True, "id": "g-one", "system": "psx"}
        self.r.p._tile_session_fields = lambda gid: {}
        GAMES_MOD._disc_swap = types.SimpleNamespace(enabled=lambda: False)
        cast.set_caller(TV)
        try:
            d = self.r.p.handle("details", "id=g-one")
        finally:
            cast.set_caller(None)
        self.assertFalse(d["cast"]["owned_here"])
        self.assertEqual(d["cast"]["owner_name"], "Tablet")

    def test_notice_age(self):
        self.r.launch(TV, G1, take_over="1")
        self.r.clock.t += 3
        self.assertEqual(self.r.post(TAB, "cast-status")["notice"]["age_s"], 3.0)

class ServiceGuard(unittest.TestCase):
    """The service: the caller is set only under the flag; absent, `cast` is never imported."""

    def test_service_lines_only_under_the_flag(self):
        src = (ROOT / "companion/privyhub_service.py").read_text()
        self.assertEqual(src.count("_cast_set_caller(self)"), 2)
        self.assertEqual(src.count("        if globals().get(\"_CAST\") is not None:   # B332\n            _cast_set_caller(self)"), 1)
        self.assertEqual(src.count("            if globals().get(\"_CAST\") is not None:   # B332\n                _cast_set_caller(self)"), 1)
        self.assertIn('if (os.environ.get("PRIVYHUB_CAST") or "").strip() == "1":\n    import cast as _CAST', src)
        games = (ROOT / "companion/plugins/games.py").read_text()
        self.assertIn('if (os.environ.get("PRIVYHUB_CAST") or "").strip() == "1":\n    import cast as _cast', games)

    def test_flag_word(self):
        self.assertTrue(cast.enabled({"PRIVYHUB_CAST": "1"}))
        for v in ("", "0", "yes", "true"):
            self.assertFalse(cast.enabled({"PRIVYHUB_CAST": v}))
        self.assertFalse(cast.enabled({}))

if __name__ == "__main__":
    unittest.main()
