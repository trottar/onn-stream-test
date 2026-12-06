#!/usr/bin/env python3
"""B362 (queue DA): the stream kept warm across a switch (`PRIVYHUB_SWITCH_WARM=1`, with SAVE_ASIDE). Stand-ins for the
capture and encoder (one ffmpeg), the relay, the sound and the pads; the real `switch_warm.Warm`, the real games plugin
and switch (B357's rig), and the real sound senders (PCM and Opus) driven tick by tick (B143's way).

    python3 -m unittest discover -s tests/b359_switch_three_seconds -v

What only a real run can show: that the second device's decoder takes the re-aimed RTP (a sequence it never saw begin)
at the next IDR, that the sound's receiver takes a sequence mid-way, how long the B32 splice to the floor takes on the
hub, and the seconds. Addresses made up (documentation range); devices made up.
"""

from __future__ import annotations

import importlib.util
import os
import sys
import threading
import types
import unittest
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import switch  # noqa: E402
import switch_warm  # noqa: E402

_spec = importlib.util.spec_from_file_location("b357_rig_b362", ROOT / "tests/b357_switch_fast/test_fast.py")
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

TAB, PHONE, G1 = F.TAB, F.PHONE, F.G1
WARM = {**F.ALL, "PRIVYHUB_SWITCH_WARM": "1"}
FIRST, SECOND = "192.0.2.10", "192.0.2.20"


def tearDownModule():
    F.tearDownModule()


class Order:
    def __init__(self):
        self.log: list[tuple] = []


class Relay:
    def __init__(self, order, client):
        self.order = order
        self._lock = threading.RLock()
        self._client = client
        self._send_socket = None
        self._group, self._group_timestamp = ["g"], 1
        self._pending, self._pending_first_ns = ["p"], 5
        self._pace_queue = deque(["q"])
        self.trial_scheme = None
        self.running = True
        self.scheme_for = None

    def __setattr__(self, k, v):
        if k == "_client" and "order" in self.__dict__:
            self.order.log.append(("video_to", v))
        object.__setattr__(self, k, v)

    def _configure_scheme(self, ip):
        self.scheme_for = ip

    @staticmethod
    def _parse_simple_rtp(packet):                 # queue DB (B370): the gate rides on the relay's parser
        return ("parsed", len(packet))

    def feed(self, packet):                        # the relay's receive thread: its parser, before the send
        self._parse_simple_rtp(packet)


HDR = bytes([0x80, 0x60]) + bytes(10)
IDR, P_FRAME = HDR + bytes([0x65, 0x88]), HDR + bytes([0x41, 0x9A])   # queue DB: an IDR slice and a P slice


class Audio:
    def __init__(self, order):
        self.order = order
        self._warm_held = False
        self._warm_target = None
        self._client_ip = FIRST
        self._client_port = 50001
        self._audio_codec_opus = None

    def __setattr__(self, k, v):
        if k in ("_warm_held", "_warm_target") and "order" in self.__dict__:
            self.order.log.append(("sound_" + k[6:], v))
        object.__setattr__(self, k, v)


class Pads:
    def __init__(self, order, running=True):
        self.order, self.running = order, running

    def reaim(self, client_ip, port):
        self.order.log.append(("pads_to", client_ip))
        return {"reaimed": True} if self.running else None


class Encoder:
    """The one ffmpeg (x11grab → h264_vaapi → RTP to the relay)."""

    def __init__(self):
        self.alive = True

    def poll(self):
        return None if self.alive else 0


class Stream:
    BITRATE_KBPS = 7000
    AUDIO_PORT = 50001
    INPUT_PORT = 50002
    FEC_GROUP_SIZE = 8

    def __init__(self, order=None, rate=7000):
        self.order = order or Order()
        self._lock = threading.RLock()
        self._fec_relay = Relay(self.order, (FIRST, 50000))
        self._session_io = types.SimpleNamespace(audio=Audio(self.order), controller=Pads(self.order),
                                                 ensure_controller=lambda **k: self.order.log.append(("pads_new",)))
        self._process = Encoder()
        self._active_bitrate_kbps = rate
        self._client_port = 50000
        self.stops: list[bool] = []
        self.transitions: list[int] = []
        self.order.log.clear()                                  # the stand-ins' own set-up is not part of the order

    def _linux_host(self):
        return True

    def _running_locked(self):
        return self._process is not None and self._process.poll() is None and self._fec_relay.running

    def status(self):
        return {"active": self._running_locked(), "client_port": self._client_port}

    def stop(self, fast=False):
        self.stops.append(fast)
        self._process = None
        return {"active": False}

    def adaptive_level_transition(self, kbps):
        self.order.log.append(("floor_splice_idr", kbps))       # B32: a new encoder spliced, its first frame an IDR
        self.transitions.append(kbps)
        self._active_bitrate_kbps = kbps
        return {"video": {"in_place": True, "idr_frames": 1}}


class Rung:
    def __init__(self, kbps):
        self.kbps = kbps

    def encoder_kwargs(self, ip):
        return {} if self.kbps == 7000 else {"bitrate_kbps": self.kbps, "max_bitrate_kbps": self.kbps}


def modules(rung=None, step=True, codec=None):
    return types.SimpleNamespace(START_RUNG=rung, STEP_IN_PLACE=object() if step else None, AUDIO_CODEC=codec)


class Clock:
    def __init__(self):
        self.t = 100.0

    def __call__(self):
        return self.t


class NoTimer:
    def __init__(self, *a, **k):
        self.args = (a, k)
        self.cancelled = False
        NoTimer.last = self

    def start(self):
        pass

    def cancel(self):
        self.cancelled = True


def warm(clock=None, mods=None, rows=None):
    rows = rows if rows is not None else []
    w = switch_warm.Warm(lambda ev, **f: rows.append({"event": ev, **f}), clock=clock or Clock(), timer=NoTimer,
                         beside=lambda fn: fn(), modules=mods or modules())
    return w, rows


def fresh_for(stream, box):
    def fresh():
        box.append("fresh")
        stream.stop(fast=False)                              # today's start: its _stop_locked ends the held stream
        return {"active": True, "fresh": True}
    return fresh


class TheOrder(unittest.TestCase):
    def test_the_first_devices_packets_stop_then_reaimed_then_the_keyframe(self):
        s = Stream(rate=7000)
        w, rows = warm(mods=modules(rung=Rung(5000)))      # queue DB: a floor of the LAN path's own (was 2500)
        self.assertTrue(w.hold(s, {"pid": 41}))
        self.assertTrue(s._running_locked())                 # the capture and encoder still running
        self.assertEqual(s.stops, [])
        held_at = len(s.order.log)
        self.assertEqual(s.order.log, [("video_to", None), ("sound_held", True)])
        box = []
        out = w.start(s, SECOND, 50000, 41, fresh_for(s, box))
        self.assertEqual(box, [])
        self.assertTrue(out["warm"])
        # queue DB (B367/B370): the video's destination is set at the next keyframe, not at the re-aim
        s._fec_relay.feed(P_FRAME)
        s._fec_relay._group = ["mid-way"]
        s._fec_relay.feed(IDR)
        after = s.order.log[held_at:]
        self.assertEqual(after[0], ("video_to", None))
        self.assertEqual(after[-1], ("video_to", (SECOND, 50000)))
        self.assertEqual([e[0] for e in after], ["video_to", "sound_target", "sound_held", "pads_to",
                                                 "floor_splice_idr", "video_to"])
        self.assertEqual(s._session_io.audio._warm_target, (SECOND, 50001))
        self.assertEqual(s._fec_relay.scheme_for, SECOND)                 # the second device's own FEC scheme
        self.assertEqual((s._fec_relay._group, s._fec_relay._pending, list(s._fec_relay._pace_queue)), ([], [], []))
        self.assertEqual(s.stops, [])                                      # never restarted
        row = [r for r in rows if r["step"] == "warm_start"][0]
        self.assertEqual((row["warm"], row["floor_kbps"], row["floor_step"]), (True, 5000, "down_held"))

    def test_the_rate_goes_to_the_floor_and_climbs_from_it(self):
        s = Stream(rate=3500)                                 # the first device's ladder stepped down
        w, _ = warm(mods=modules(rung=None))                  # tonight: no start rung — the profile's 7000
        w.hold(s, {"pid": 7})
        w.start(s, SECOND, 50000, 7, lambda: self.fail("fresh"))
        # queue DB (B367/B368): 3500 is no level of the LAN path: up to the path's lowest (5000), after the resume
        self.assertEqual(s.transitions, [])
        w.resumed()
        self.assertEqual(s.transitions, [5000])
        self.assertEqual(s._active_bitrate_kbps, 5000)        # the ladder climbs from here, as on any start

    def test_already_at_the_floor_no_step_the_next_idr(self):
        s = Stream(rate=7000)
        w, rows = warm()
        w.hold(s, {"pid": 7})
        w.start(s, SECOND, 50000, 7, lambda: self.fail("fresh"))
        self.assertEqual(s.transitions, [])
        self.assertEqual([r for r in rows if r["step"] == "warm_start"][0]["floor_step"], "none")


class FallBack(unittest.TestCase):
    def _fell_back(self, why, s=None, mods=None, pid=7, clock=None, hold_pid=7, before=None):
        s = s or Stream(rate=7000)
        w, rows = warm(clock=clock, mods=mods)
        self.assertTrue(w.hold(s, {"pid": hold_pid}))
        if before:
            before(s)
        box = []
        out = w.start(s, SECOND, 50000, pid, fresh_for(s, box))
        self.assertEqual(box, ["fresh"])
        self.assertTrue(out["fresh"])
        self.assertEqual(s.stops, [False])                    # the held stream ended by the fresh start's own stop
        row = [r for r in rows if r["step"] == "warm_start"][0]
        self.assertEqual((row["warm"], row["why"]), (False, why))

    def test_another_game_window(self):
        self._fell_back("another_game_window", pid=8)

    def test_the_hold_expired(self):
        c = Clock()
        self._fell_back("hold_expired", clock=c, before=lambda s: setattr(c, "t", c.t + switch_warm.HOLD_S + 1))

    def test_the_encoder_died(self):
        self._fell_back("not_running", before=lambda s: setattr(s._process, "alive", False))

    def test_the_home_trial_sets_the_relay(self):
        self._fell_back("home_trial", before=lambda s: setattr(s._fec_relay, "trial_scheme", "xor8_2"))

    def test_the_rate_must_fall_without_the_splice(self):
        self._fell_back("rate_needs_a_restart", s=Stream(rate=7000), mods=modules(rung=Rung(2500), step=False))

    def test_the_sound_codec_differs(self):
        codec = types.SimpleNamespace(active=True, declared=lambda ip: ("pcm",))
        s = Stream()
        s._session_io.audio._audio_codec_opus = object()      # the running sound is Opus; the second declared PCM
        self._fell_back("sound_codec_differs", s=s, mods=modules(codec=codec))

    def test_a_reaim_that_raises(self):
        def broken(s):
            s._fec_relay._configure_scheme = lambda ip: (_ for _ in ()).throw(OSError("x"))
        self._fell_back("reaim_failed:OSError", before=broken)

    def test_not_held_is_todays_start(self):
        s = Stream()
        w, rows = warm()
        box = []
        w.start(s, SECOND, 50000, 7, fresh_for(s, box))
        self.assertEqual(box, ["fresh"])
        self.assertEqual(rows, [])

    def test_a_stream_that_cannot_be_held_is_stopped_as_without_the_line(self):
        s = Stream()
        s._process.alive = False
        w, rows = warm()
        self.assertFalse(w.hold(s, {"pid": 7}))
        self.assertEqual(rows[0]["why"], "not_running")
        self.assertIsNone(w.held)


class GiveBack(unittest.TestCase):
    def test_an_unclaimed_hold_ends_and_the_next_start_is_fresh(self):
        s = Stream()
        w, rows = warm()
        w.hold(s, {"pid": 7})
        timer = NoTimer.last
        self.assertEqual(timer.args[0][0], switch_warm.HOLD_S)
        w._expire(*timer.args[1]["args"])                     # the 50-s timer fires: nobody joined
        self.assertEqual(s.stops, [True])
        self.assertIsNone(w.held)
        box = []
        w.start(s, FIRST, 50000, 7, fresh_for(s, box))        # the first device's RESUME: today's start
        self.assertEqual(box, ["fresh"])

    def test_the_first_devices_resume_is_reaimed_back(self):
        s = Stream()
        w, _ = warm()
        w.hold(s, {"pid": 7})
        out = w.start(s, FIRST, 50000, 7, lambda: self.fail("fresh"))
        self.assertTrue(out["warm"])
        s._fec_relay.feed(IDR)                                # queue DB (B370): at the next keyframe
        self.assertEqual(s._fec_relay._client, (FIRST, 50000))
        self.assertTrue(NoTimer.last.cancelled)


class InThePlugin(unittest.TestCase):
    """The real games plugin and switch: the pause holds (not stops), the second device's start re-aims."""

    def test_absent_no_warm_and_the_stream_stopped(self):
        for env in ({}, F.ALL, {**F.ONE, "PRIVYHUB_SWITCH_WARM": "1"}):      # without SAVE_ASIDE: never warm
            r = F.rig(env)
            self.assertIsNone(r.p._switch.warm)
            self.assertNotIn("warm", r.get(TAB, "status")["cast"]["switch"])
        self.assertFalse(switch._warm_line({"PRIVYHUB_SWITCH_WARM": "yes"}))

    def test_with_the_line_hold_then_reaim_at_the_seconds_start(self):
        r = F.rig(WARM)
        self.assertIsNotNone(r.p._switch.warm)
        self.assertEqual(r.get(TAB, "status")["cast"]["switch"]["warm"], 1)
        calls = []

        class Probe:
            def hold(self, stream, status):
                calls.append(("hold", bool(status.get("paused"))))
                return True

            def start(self, stream, ip, port, pid, fresh):
                calls.append(("start",))
                self.fresh = fresh                     # today's start, kept for a fall-back (not called here)
                stream.active = True                   # the rig's stream stand-in: re-aimed, running
                return {"active": True, "warm": True}

            def stepping_status(self):                 # queue DB (B367): no step down holding the lock
                return None

            def resumed(self):
                calls.append(("resumed",))

        r.p._switch.warm = Probe()
        stops = []
        real_stop = r.p._native_stream.stop
        r.p._native_stream.stop = lambda fast=False: (stops.append(fast), real_stop())[1]
        out = r.post(TAB, "cast-switch")
        self.assertTrue(out["ok"])
        self.assertEqual(calls, [("hold", True)])            # held at the pause, the game paused
        self.assertEqual(stops, [])                          # not stopped
        paused = [x for x in r.rows("switch") if x["step"] == "switch_paused"][0]
        self.assertEqual(paused["stream"], "held")
        r.p._recovery.note_stream_start = lambda: None        # the rig's recovery stand-in (the stream start's row)
        st = r.post(TAB, "native-stream-start")
        self.assertTrue(st.get("warm"))
        self.assertEqual(calls[-1], ("start",))
        self.assertEqual(r.ready(TAB)["cast_move"]["state"], "done")
        self.assertEqual(calls[-1], ("resumed",))           # queue DB (B367): a step up waits for this


class SoundSenders(unittest.TestCase):
    """The real PCM and Opus loops: absent = every tick to the start's device; held = nothing sent; re-aimed = the
    second device, the sequence going on."""

    def _run(self, codec, script):
        import native_session_io as nsio
        import audio_codec as ac

        class Sock:
            def __init__(s):
                s.log = []

            def setsockopt(s, *a):
                pass

            def setblocking(s, *a):
                pass

            def sendto(s, d, a):
                s.log.append((a, int.from_bytes(bytes(d)[6:8], "little")))

            def close(s):
                pass

        a = nsio.NativeAudioStreamer(ROOT / "nowhere_b362")
        a._redundancy_copies, a._redundancy_offset_packets = 1, 4
        sock = Sock()
        a._linux_stop_event = threading.Event()
        n = {"k": 0}

        def wait_until(deadline):
            n["k"] += 1
            script(a, n["k"])
            if n["k"] > 30:
                a._linux_stop_event.set()
                return False
            return True

        a._linux_wait_until = wait_until
        a._client_ip, a._client_port = FIRST, 50001
        if codec == "opus":
            a._audio_codec_opus = ac.OpusSession(128, 10)
            ac.run_opus_sender(a, a._audio_codec_opus, FIRST, 50001, sock_factory=lambda: sock)
        else:
            import socket as real
            old_sock, old_codec = nsio.socket, nsio.AUDIO_CODEC
            nsio.socket = types.SimpleNamespace(socket=lambda *x: sock, AF_INET=real.AF_INET,
                                                SOCK_DGRAM=real.SOCK_DGRAM, SOL_SOCKET=real.SOL_SOCKET,
                                                SO_SNDBUF=real.SO_SNDBUF)
            nsio.AUDIO_CODEC = None
            a._linux_prepare_sender_scheduler = lambda: True
            try:
                a._linux_sender_loop()
            finally:
                nsio.socket, nsio.AUDIO_CODEC = old_sock, old_codec
        return sock.log

    def _switch_script(self, a, k):
        if k == 11:
            a._warm_held = True
        if k == 21:
            a._warm_target = (SECOND, 50001)
            a._warm_held = False

    def _check(self, codec):
        try:
            absent = self._run(codec, lambda a, k: None)
        except (OSError, ImportError) as exc:            # no libopus here
            self.skipTest(f"{codec}: {exc}")
        self.assertEqual({d for d, _ in absent}, {(FIRST, 50001)})
        self.assertEqual(len(absent), 30)
        log = self._run(codec, self._switch_script)
        firsts = [s for d, s in log if d == (FIRST, 50001)]
        seconds = [s for d, s in log if d == (SECOND, 50001)]
        self.assertEqual(len(firsts), 10)                     # ticks 1-10 to the first device
        self.assertEqual(len(seconds), 10)                    # ticks 21-30 to the second; 11-20 held, nothing sent
        self.assertEqual(len(log), 20)
        self.assertEqual(seconds[0] - firsts[-1], 11)         # the sequence went on through the hold

    def test_pcm(self):
        self._check("pcm")

    def test_opus(self):
        self._check("opus")


if __name__ == "__main__":
    unittest.main()
