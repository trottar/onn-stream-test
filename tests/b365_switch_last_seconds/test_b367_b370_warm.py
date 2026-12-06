#!/usr/bin/env python3
"""B367 / B368 / B370 (queue DB, under PRIVYHUB_SWITCH_WARM): a warm join's start is answered before any step takes the
stream's lock; on a step down the video is held until the floor's encoder is spliced in (the device never sees the
higher rate); a step up waits for the resume; the step is to a level of the second device's own path; the video begins
at a keyframe with a fresh FEC group; the sound begins at (0, 0) with no old copies.

    python3 -m unittest discover -s tests/b365_switch_last_seconds -v

DA's stand-ins (tests/b359_switch_three_seconds/test_b362_warm.py) for the encoder, relay, sound and pads; the real
`switch_warm`; the real PCM and Opus senders. What only a real device can show: that its decoder starts cleanly from
the gated keyframe, and the splice's time on the hub. Addresses: documentation range, and the overlay range built from
integers (as remote_ladder does).
"""

from __future__ import annotations

import importlib.util
import ipaddress
import sys
import threading
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "companion"))

import switch_warm  # noqa: E402

_spec = importlib.util.spec_from_file_location("b362_standins_db", ROOT / "tests/b359_switch_three_seconds/test_b362_warm.py")
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)

FIRST, SECOND = B.FIRST, B.SECOND
OVERLAY = str(ipaddress.ip_address(0x64400000 + 7))        # inside G3's overlay space, made up
IDR, P_FRAME, HDR = B.IDR, B.P_FRAME, B.HDR
SPS = HDR + bytes([0x67, 0x42])
STAP_SPS = HDR + bytes([0x78, 0x00, 0x05, 0x67, 0x42])
FU_IDR_START, FU_IDR_MID = HDR + bytes([0x7C, 0x85]), HDR + bytes([0x7C, 0x05])
LAN = (5000, 5500, 6000, 7000)
REMOTE = (4000,) + LAN


def tearDownModule():
    B.tearDownModule()


class Splice:
    def __init__(self):
        self.splices = 0

    def status(self):
        return {"splices": self.splices}


class Sip:
    """B32's module: `install` (the relay's splice) and the step, which the test drives packet by packet."""

    def __init__(self, stream, raises=None, entered=None, release=None):
        self.stream, self.splice, self.raises = stream, Splice(), raises
        self.entered, self.release = entered, release
        self.probes = []

    def install(self, relay, fps=60):
        return self.splice

    def run_in_place_transition(self, manager, target, probe=None):
        self.probes.append(probe)
        relay = manager._fec_relay
        if self.entered is not None:
            self.entered.set()
            self.release.wait(5)
        relay.feed(P_FRAME)                     # the old encoder at the higher rate: never sent
        relay.feed(IDR)                         # ... its own IDR too: not the floor's
        if self.raises is not None:
            raise self.raises
        self.splice.splices += 1                # the floor's encoder spliced in: its first frame an IDR
        relay.feed(SPS)
        relay.feed(IDR)
        manager._active_bitrate_kbps = target
        manager.order.log.append(("floor_splice_idr", target))
        return {"video": {"in_place": True}}


def warm(stream, sip, rung=None, levels=LAN, beside=None):
    rows = []
    mods = types.SimpleNamespace(START_RUNG=rung, STEP_IN_PLACE=sip, AUDIO_CODEC=None)
    w = switch_warm.Warm(lambda ev, **f: rows.append({"event": ev, **f}), clock=B.Clock(), timer=B.NoTimer,
                         beside=beside or (lambda fn: fn()), modules=mods)
    w.levels = lambda ip: levels
    return w, rows


def row(rows, step):
    return [r for r in rows if r["step"] == step]


class Keyframes(unittest.TestCase):
    def test_what_a_decoder_can_start_from(self):
        for pkt, want in ((SPS, True), (IDR, True), (STAP_SPS, True), (FU_IDR_START, True), (FU_IDR_MID, False),
                          (P_FRAME, False), (HDR[:12], False), (bytes([0x40]) + IDR[1:], False)):
            self.assertEqual(switch_warm.starts_keyframe(pkt), want, pkt.hex())


class TheTargetLevel(unittest.TestCase):
    """B368: a level of the second device's own path, at or below its floor, no higher than now."""

    def test_the_table(self):
        T = switch_warm.target_kbps
        self.assertEqual(T(4000, 7000, LAN), 5000)       # the remote rung on a LAN: the LAN's lowest, then climbs
        self.assertEqual(T(4000, 5000, LAN), 5000)       # a LAN floor (START_RUNG=floor)
        self.assertEqual(T(7000, 4000, REMOTE), 4000)    # a LAN stream to the remote path: down to its floor
        self.assertEqual(T(7000, 5000, LAN), 5000)       # down to the floor
        self.assertEqual(T(5500, 7000, LAN), 5500)       # below the floor and a LAN level: no step (it climbs)
        self.assertEqual(T(4000, 4000, REMOTE), 4000)    # remote to remote: no step
        self.assertEqual(T(6000, 5000, REMOTE), 5000)

    def test_the_paths_levels_by_address(self):
        self.assertEqual(switch_warm.path_levels(SECOND), LAN)
        live = types.ModuleType("adaptive_bitrate_live")
        live.REMOTE_LADDER = object()                    # PRIVYHUB_REMOTE_LADDER on
        old = sys.modules.get("adaptive_bitrate_live")
        sys.modules["adaptive_bitrate_live"] = live
        try:
            self.assertEqual(switch_warm.path_levels(OVERLAY), REMOTE)
            self.assertEqual(switch_warm.path_levels(SECOND), LAN)
        finally:
            if old is None:
                sys.modules.pop("adaptive_bitrate_live", None)
            else:
                sys.modules["adaptive_bitrate_live"] = old


class StepDown(unittest.TestCase):
    """B367: answered first; the video held until the floor's keyframe."""

    def test_answered_before_the_step_and_the_device_sees_only_the_floor(self):
        s = B.Stream(rate=7000)
        sip = Sip(s)
        later = []
        w, rows = warm(s, sip, rung=B.Rung(5000), beside=later.append)
        w.hold(s, {"pid": 7})
        out = w.start(s, SECOND, 50000, 7, lambda: self.fail("fresh"))
        self.assertTrue(out["warm"])
        self.assertEqual(len(later), 1)                     # the step not yet run: the answer did not wait for it
        self.assertEqual(sip.probes, [])
        self.assertIsNone(s._fec_relay._client)             # nothing to the device yet
        self.assertTrue(s._session_io.audio._warm_restart)  # B370: its sound begins at (0, 0)
        self.assertEqual(w.stepping_status(), out)          # the ready reads this while the step holds the lock
        later[0]()                                          # the step, beside
        self.assertEqual(s._fec_relay._client, (SECOND, 50000))
        self.assertIsNone(w.stepping_status())
        sent_from = [i for i, e in enumerate(s.order.log) if e == ("video_to", (SECOND, 50000))][0]
        splice_at = s.order.log.index(("floor_splice_idr", 5000))
        self.assertLess(sent_from, splice_at)               # opened inside the step, at the splice's own SPS
        self.assertEqual(row(rows, "warm_start")[0]["floor_step"], "down_held")
        fl = row(rows, "warm_floor")[0]
        self.assertEqual((fl["ok"], fl["to_kbps"], fl["video_gate"]), (True, 5000, "keyframe"))
        self.assertEqual(sip.splice.splices, 1)

    def test_the_probe_accepts_the_new_paths_levels_and_the_current(self):
        s = B.Stream(rate=7000)
        sip = Sip(s)
        w, _ = warm(s, sip, rung=B.Rung(4000), levels=REMOTE)
        w.hold(s, {"pid": 7})
        w.start(s, OVERLAY, 50000, 7, lambda: self.fail("fresh"))
        probe = sip.probes[0]
        self.assertEqual(probe.LINUX_VALIDATED_ADAPTIVE_BITRATES_KBPS, REMOTE)
        self.assertIsNone(probe.REMOTE_LADDER)              # the class of the previous device is never read
        self.assertEqual(probe.REFERENCE_BITRATE_KBPS, 7000)  # everything else is the probe's
        self.assertEqual(s._active_bitrate_kbps, 4000)

    def test_the_ready_never_waits_for_the_step(self):
        s = B.Stream(rate=7000)
        entered, release = threading.Event(), threading.Event()
        sip = Sip(s, entered=entered, release=release)
        later = []
        w, _ = warm(s, sip, rung=B.Rung(5000), beside=later.append)
        w.hold(s, {"pid": 7})
        out = w.start(s, SECOND, 50000, 7, lambda: self.fail("fresh"))
        t = threading.Thread(target=later[0])
        t.start()
        self.assertTrue(entered.wait(2))                    # the step holds the stream's lock
        got = {}
        reader = threading.Thread(target=lambda: got.update(st=w.stepping_status()))
        reader.start()
        reader.join(1)
        self.assertFalse(reader.is_alive())
        self.assertEqual(got["st"], out)
        self.assertFalse(s._lock.acquire(timeout=0.05))     # (the stream's own status would have waited)
        release.set()
        t.join(5)

    def test_a_failed_step_opens_at_the_next_keyframe(self):
        s = B.Stream(rate=7000)
        sip = Sip(s, raises=RuntimeError("replacement_ffmpeg_unstable"))
        w, rows = warm(s, sip, rung=B.Rung(5000))
        w.hold(s, {"pid": 7})
        w.start(s, SECOND, 50000, 7, lambda: self.fail("fresh"))
        self.assertIsNone(s._fec_relay._client)
        s._fec_relay.feed(P_FRAME)
        self.assertIsNone(s._fec_relay._client)
        s._fec_relay.feed(IDR)
        self.assertEqual(s._fec_relay._client, (SECOND, 50000))
        fl = row(rows, "warm_floor")[0]
        self.assertEqual((fl["ok"], fl["why"], fl["video_gate"]), (False, "RuntimeError", "waiting"))


class StepUp(unittest.TestCase):
    def test_the_remote_rung_joined_on_a_lan_climbs_after_the_resume(self):
        s = B.Stream(rate=4000)                             # the 12-05 proof: 4000 → 7000 refused, stuck at 4000
        sip = Sip(s)
        w, rows = warm(s, sip)                              # tonight: no start rung (floor 7000)
        w.hold(s, {"pid": 7})
        w.start(s, SECOND, 50000, 7, lambda: self.fail("fresh"))
        s._fec_relay.feed(IDR)
        self.assertEqual(s._fec_relay._client, (SECOND, 50000))  # the picture at once, at 4000 (lower: allowed)
        self.assertEqual(sip.probes, [])
        st = row(rows, "warm_start")[0]
        self.assertEqual((st["floor_step"], st["target_kbps"]), ("up_after_resume", 5000))
        w.resumed()
        self.assertEqual(sip.probes[0].LINUX_VALIDATED_ADAPTIVE_BITRATES_KBPS, (4000,) + LAN)
        self.assertEqual(s._active_bitrate_kbps, 5000)      # a LAN level: the ladder climbs from it
        w.resumed()
        self.assertEqual(len(sip.probes), 1)                # once

    def test_a_new_start_forgets_a_step_up_not_run(self):
        s = B.Stream(rate=4000)
        w, _ = warm(s, Sip(s))
        w.hold(s, {"pid": 7})
        w.start(s, SECOND, 50000, 7, lambda: self.fail("fresh"))
        w.start(s, SECOND, 50000, 7, lambda: {"fresh": True})   # not held: today's start
        self.assertIsNone(w._after_resume)


class TheGate(unittest.TestCase):
    def test_fresh_fec_group_and_pace_at_the_keyframe(self):
        s = B.Stream(rate=7000)
        w, _ = warm(s, Sip(s))
        w.hold(s, {"pid": 7})
        w.start(s, SECOND, 50000, 7, lambda: self.fail("fresh"))
        r = s._fec_relay
        r.feed(P_FRAME)
        r._group, r._group_timestamp, r._pending = ["old P"], 9, ["old"]
        r._pace_queue.append("old")
        r.feed(FU_IDR_MID)                                  # the middle of an IDR: not a start
        self.assertIsNone(r._client)
        r.feed(FU_IDR_START)
        self.assertEqual((r._client, r._group, r._group_timestamp, r._pending, list(r._pace_queue)),
                         ((SECOND, 50000), [], None, [], []))
        self.assertNotIn("_parse_simple_rtp", r.__dict__)   # the class's parser again

    def test_never_left_dark(self):
        s = B.Stream(rate=7000)
        clock = B.Clock()
        w, _ = warm(s, Sip(s))
        w._clock = clock
        w.hold(s, {"pid": 7})
        w.start(s, SECOND, 50000, 7, lambda: self.fail("fresh"))
        s._fec_relay.feed(P_FRAME)
        self.assertIsNone(s._fec_relay._client)
        clock.t += switch_warm.GATE_MAX_S
        s._fec_relay.feed(P_FRAME)
        self.assertEqual(s._fec_relay._client, (SECOND, 50000))


class Sound(unittest.TestCase):
    """B370: the real PCM and Opus senders; a re-aimed sound begins at (0, 0) and sends no copy of the first's."""

    def _run(self, codec, copies):
        import native_session_io as nsio
        import audio_codec as ac
        log = []

        class Sock:
            def setsockopt(s, *a):
                pass

            def setblocking(s, *a):
                pass

            def sendto(s, d, a):
                log.append((a, int.from_bytes(bytes(d)[6:8], "little")))

            def close(s):
                pass

        a = nsio.NativeAudioStreamer(ROOT / "nowhere_b370")
        a._redundancy_copies, a._redundancy_offset_packets = copies, 2
        a._linux_stop_event = threading.Event()
        n = {"k": 0}

        def wait_until(deadline):
            n["k"] += 1
            if n["k"] == 11:
                a._warm_held = True
            if n["k"] == 21:
                a._warm_target = (SECOND, 50001)
                a._warm_restart = True
                a._warm_held = False
            if n["k"] > 30:
                a._linux_stop_event.set()
                return False
            return True

        a._linux_wait_until = wait_until
        a._client_ip, a._client_port = FIRST, 50001
        sock = Sock()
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
        return log

    def _check(self, codec):
        for copies in (1, 2):
            try:
                log = self._run(codec, copies)
            except (OSError, ImportError) as exc:
                self.skipTest(f"{codec}: {exc}")
            second = [q for d, q in log if d == (SECOND, 50001)]
            originals = sorted(set(second))
            self.assertEqual(originals, list(range(10)), (codec, copies))   # 0..9: a fresh sound's numbers
            # originals in order from 0; every copy after its own original (a copy of the first device's packets would
            # come ahead of the new sound's packet with that number)
            seen = []
            for q in second:
                if q not in seen:
                    self.assertEqual(q, len(seen), (codec, copies, second))
                    seen.append(q)
            if copies == 2:
                self.assertGreater(len(second), 10)             # copies were sent, all of the new sound's own

    def test_pcm(self):
        self._check("pcm")

    def test_opus(self):
        self._check("opus")


if __name__ == "__main__":
    unittest.main()
