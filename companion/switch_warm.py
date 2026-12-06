"""B362 (queue DA): the stream kept warm across a switch, behind `PRIVYHUB_SWITCH_WARM=1`.

Read only with PRIVYHUB_SWITCH (and PRIVYHUB_CAST) on, and used only with `PRIVYHUB_SWITCH_SAVE_ASIDE=1` (the switch's
pause is that line's `_cast_pause_and_stop`). **Absent = tonight's hub byte for byte**: nothing constructs `Warm`, the
switch's pause stops the stream (B360's fast stop under SAVE_ASIDE, else today's), every start is today's.

What a switch changes in a stream is only its destination. Today the second device gets a fresh capture and encoder:
1.24-1.36 s to its start, then 2.2-2.8 s to a picture (the 12-05 fast proof). Here:

- **At the switch (`hold`)**, instead of the stream's stop: the first device's packets stop — the relay's destination
  cleared (video), the sound held (nothing sent) — while the capture and the encoder (one ffmpeg: x11grab →
  h264_vaapi → RTP → the loopback relay) keep running on the paused game. The pads are left as they are (the game is
  paused; they are re-aimed at the join, B361). A hold not claimed within `HOLD_S` (the 45-s move bound and a margin)
  ends: the stream stopped as B360 stops it.
- **At the second device's stream start (`start`)**, in place of `NativeStreamManager.start`: the relay re-aimed at the
  second device (its FEC scheme by its address, its marks), the sound re-aimed (`_warm_target`), the pads re-aimed
  (B361's), the port the second device asked for. **The rate goes to the floor** — the rate a fresh start would use for
  this device (`START_RUNG`'s first target, else the profile's) — by B32's splice (a new encoder spliced onto the same
  RTP stream, its first frame an IDR; `step_in_place.py`), run beside the answer; the ladder climbs from there as on any
  start. **The keyframe:** the encoder has no runtime IDR (`keyframe_request.py`, NO_RUNTIME_IDR): the second device's
  first picture is the encoder's next IDR (GOP 15 frames at 60 fps: at most 0.25 s), or the splice's IDR where the rate
  falls. The app's receiver configures its decoder from the in-band parameter sets, which come with an IDR.
- **Every failure falls back** to today's fresh start inside the same call (`fresh()`: `start()`'s own `_stop_locked`
  ends the held stream first), with a `warm_start` row saying why. A give-back is as today (the first device's RESUME
  starts its stream: re-aimed back to it, or fresh).

**What differs between a TV's and a handheld's stream** (read in the code, not measured): nothing in the encoder — the
profile is chosen once at the companion's start (`native_stream.py` `_apply_profile_selection`; 1280x720 at 60 fps,
GOP 15, for every device); the app's start sends only the port and its pad words, no size. What differs is per device,
by its address and its app: the relay's FEC scheme (`_configure_scheme(client_ip)`: the direct path's own scheme under
B258), the start rate (`START_RUNG`, by path class), the marks (B275), and the sound's codec (Opus only to a device that
declared it, G4-W2). A PS2 game launched for a handheld keeps its 4:3 picture (G6-SCREEN1b), switched warm or fresh:
the game is not relaunched in a switch. So every class pair is warm — TV→TV, TV→handheld, handheld→TV, handheld→handheld
— except where: the second device did not declare the sound codec the running sound uses; the impairment shim or the
home trial sets the relay; the game's window changed (another process); the stream is not running; the rate must fall
and B32's splice is not on (PRIVYHUB_STEP_IN_PLACE); or the rate is a sized rung (1080p). Those start fresh.
"""

from __future__ import annotations

import os
import sys
import threading
import time
from typing import Any, Callable, Mapping

FLAG_ENV = "PRIVYHUB_SWITCH_WARM"
HOLD_S = 50.0          # the move's 45-s bound and a margin: an unclaimed hold ends
GATE_MAX_S = 3.0       # B370: a re-aimed video's gate opens on any packet after this (never a stream left dark)
LAN_LEVELS = (5000, 5500, 6000, 7000)     # the probe's validated list, if the probe cannot be read


# ---- B370: a re-aimed stream begins as a fresh one does, at a keyframe --------------------------------------------

def starts_keyframe(packet: bytes) -> bool:
    """An RTP H.264 packet that begins an access unit a decoder can start from: an SPS (7) or an IDR slice (5), alone,
    first in a STAP-A (24), or the start of an FU-A (28). Anything unreadable: False."""
    try:
        if len(packet) < 13 or (packet[0] >> 6) != 2:
            return False
        off = 12 + 4 * (packet[0] & 0x0F)
        if packet[0] & 0x10:                                 # a header extension
            off += 4 + 4 * int.from_bytes(packet[off + 2:off + 4], "big")
        if len(packet) <= off:
            return False
        nal = packet[off] & 0x1F
        if nal in (5, 7):
            return True
        if nal == 24 and len(packet) > off + 3:
            return (packet[off + 3] & 0x1F) in (5, 7)
        if nal == 28 and len(packet) > off + 1:
            return bool(packet[off + 1] & 0x80) and (packet[off + 1] & 0x1F) in (5, 7)
    except Exception:
        return False
    return False


class KeyframeGate:
    """The relay's destination set only at a packet a decoder can start from (B370), and, on a step down, only after
    the floor's encoder is spliced in (B367: the device never sees the higher rate). Until then nothing is sent (the
    relay's destination stays None, as in the hold). At the gate: the FEC group, the pace queue and the shown-pace
    frame begin there, as at a fresh start. Installed on the relay instance's parser (the one per-packet call before
    the send); removed at its own opening."""

    def __init__(self, relay: Any, target: tuple[str, int], splice: Any = None,
                 clock: Callable[[], float] = time.monotonic, max_s: float = GATE_MAX_S) -> None:
        self.relay, self.target, self._clock, self.max_s = relay, target, clock, max_s
        self.need: tuple[Any, int] | None = None
        if splice is not None:
            self.need = (splice, int(splice.status().get("splices", 0)))
        self.armed_at = clock()
        self.opened_at: float | None = None
        self.opened_by = ""
        self.dropped = 0
        self._real_parse = type(relay)._parse_simple_rtp

    def install(self) -> None:
        self.relay._parse_simple_rtp = self.parse

    def no_splice(self) -> None:
        """The floor's step ended without a splice (failed, or today's restart): the next keyframe, whatever its rate."""
        self.need = None

    def held_ms(self) -> int | None:
        return None if self.opened_at is None else int((self.opened_at - self.armed_at) * 1000)

    def parse(self, packet: bytes) -> Any:
        parsed = self._real_parse(packet)
        if self.opened_at is None:
            why = self._admits(packet)
            if why:
                self._open(why)
            else:
                self.dropped += 1
        return parsed

    def _admits(self, packet: bytes) -> str:
        if self._clock() - self.armed_at >= self.max_s:
            return "bound"
        if self.need is not None:
            splice, before = self.need
            if int(getattr(splice, "splices", 0)) <= before:
                return ""
        return "keyframe" if starts_keyframe(packet) else ""

    def _open(self, why: str) -> None:
        relay = self.relay
        with relay._lock:
            relay._client = self.target
            relay._group = []
            relay._group_timestamp = None
            relay._pending = []
            relay._pending_first_ns = 0
            relay._pace_queue.clear()
            if getattr(relay, "_send_pace", None) is not None:
                relay._send_pace_ts = None
        self.opened_at = self._clock()
        self.opened_by = why
        try:
            del relay._parse_simple_rtp                     # the class's parser again
        except AttributeError:
            pass


class _LevelsProbe:
    """B368: B32's probe with the second device's own path's levels (and the level the stream is on now), so the step
    from one path's ladder to the other's is not refused for the other path's rate. Everything else is the probe's."""

    def __init__(self, levels: tuple[int, ...]) -> None:
        from diagnostics import c3_linux_actuator_probe as probe   # noqa: PLC0415
        self._probe = probe
        self.LINUX_VALIDATED_ADAPTIVE_BITRATES_KBPS = tuple(levels)
        self.REMOTE_LADDER = None

    def __getattr__(self, name: str) -> Any:
        return getattr(self._probe, name)


def path_levels(client_ip: Any) -> tuple[int, ...]:
    """The levels the second device's own path accepts, by its address (as G5-S3 and G8-S2 class it): a LAN path the
    probe's validated list (5000-7000); a remote (overlay) path, with PRIVYHUB_REMOTE_LADDER, the same and 4000."""
    try:
        from diagnostics.c3_linux_actuator_probe import LINUX_VALIDATED_ADAPTIVE_BITRATES_KBPS as lan  # noqa: PLC0415
        levels = tuple(int(k) for k in lan)
    except Exception:
        levels = LAN_LEVELS
    live = sys.modules.get("adaptive_bitrate_live")
    if live is not None and getattr(live, "REMOTE_LADDER", None) is not None:
        try:
            import remote_ladder as rl          # noqa: PLC0415
            if rl.routing_evidence_of(client_ip) == rl.EVIDENCE_OVERLAY:
                levels = (rl.REMOTE_RUNG_KBPS,) + levels
        except Exception:
            pass
    return tuple(sorted(set(levels)))


def target_kbps(current: int, floor: int, levels: tuple[int, ...]) -> int:
    """B368: the level a warm join's stream goes to — a level of the second device's path, at or below its floor, and
    no higher than the stream is now (start low and climb): the highest such level; if none is that low, the path's
    lowest. `current` itself when it is already one."""
    if not levels:
        return current
    cap = min(int(current), int(floor)) if floor else int(current)
    below = [k for k in levels if k <= cap]
    return max(below) if below else min(levels)


def enabled(environ: Mapping[str, str] | None = None) -> bool:
    env = os.environ if environ is None else environ
    return (env.get(FLAG_ENV) or "").strip() == "1"


class Warm:
    def __init__(self, log: Callable[..., None], clock: Callable[[], float] = time.monotonic,
                 timer: Callable[..., Any] = threading.Timer, beside: Callable[[Callable[[], None]], None] | None = None,
                 modules: Any = None) -> None:
        self._log = log
        self._clock = clock
        self._timer_factory = timer
        self._beside = beside or (lambda fn: threading.Thread(target=fn, name="privyhub-warm-floor",
                                                              daemon=True).start())
        self._modules = modules        # tests: a stand-in for the stream module's flags (START_RUNG, AUDIO_CODEC, ...)
        self._lock = threading.Lock()
        self.held: dict[str, Any] | None = None
        self._timer: Any = None
        self.levels = path_levels         # tests: a stand-in for the second device's path's levels
        self._stepping: dict[str, Any] | None = None     # B367: the start's answer, while its step down holds the lock
        self._after_resume: tuple[Any, ...] | None = None  # B367: a step up, run once the game resumed

    def _row(self, step: str, **fields: Any) -> None:
        try:
            self._log("switch", step=step, **fields)
        except Exception:
            pass

    def _ns(self) -> Any:
        if self._modules is not None:
            return self._modules
        import native_stream as ns          # noqa: PLC0415 (the live module: its flags as set at this moment)
        return ns

    # ---- the hold, at the switch ------------------------------------------------------------------------------------

    def _cannot_hold(self, stream: Any) -> str | None:
        relay = getattr(stream, "_fec_relay", None)
        if relay is None or getattr(stream, "_session_io", None) is None:
            return "no_stream"
        try:
            if not stream._linux_host():
                return "not_linux"
            if not stream._running_locked():
                return "not_running"
        except Exception:
            return "not_running"
        if getattr(relay, "trial_scheme", None) is not None:
            return "home_trial"
        try:
            import native_fec_relay as nfr      # noqa: PLC0415
            if getattr(nfr, "_impairment", None) is not None:
                return "impairment_shim"
        except Exception:
            pass
        return None

    def hold(self, stream: Any, status: Mapping[str, Any] | None) -> bool:
        """The first device's packets stopped, the capture and encoder left running. False = not held (the caller
        stops the stream as without the line)."""
        lock = getattr(stream, "_lock", None)
        if lock is None:
            return False
        with lock:
            why = self._cannot_hold(stream)
            if why is not None:
                self._row("warm_hold", ok=False, why=why)
                return False
            relay = stream._fec_relay
            with relay._lock:
                relay._client = None                     # the first device's video packets stop here
            audio = stream._session_io.audio
            audio._warm_held = True                      # ... and its sound
            token = {"pid": (status or {}).get("pid"), "at": self._clock(),
                     "rate": int(getattr(stream, "_active_bitrate_kbps", 0) or 0)}
        with self._lock:
            self._cancel_timer_locked()
            self.held = token
            try:
                t = self._timer_factory(HOLD_S, self._expire, args=(stream, token))
                t.daemon = True
                t.start()
                self._timer = t
            except Exception:
                self._timer = None
        self._row("warm_hold", ok=True, rate_kbps=token["rate"])
        return True

    def _cancel_timer_locked(self) -> None:
        if self._timer is not None:
            try:
                self._timer.cancel()
            except Exception:
                pass
            self._timer = None

    def _expire(self, stream: Any, token: dict[str, Any]) -> None:
        with self._lock:
            if self.held is not token:
                return
            self.held = None
            self._timer = None
        try:
            stream.stop(fast=True)
        except Exception:
            pass
        self._row("warm_hold_ended", why="not_claimed", after_s=HOLD_S)

    def take(self) -> dict[str, Any] | None:
        with self._lock:
            held, self.held = self.held, None
            self._cancel_timer_locked()
        return held

    # ---- the re-aim, at the second device's stream start -----------------------------------------------------------

    def floor_kbps(self, stream: Any, client_ip: str) -> int:
        rung = getattr(self._ns(), "START_RUNG", None)
        base = int(getattr(stream, "BITRATE_KBPS", 0) or 0)
        if rung is None:
            return base
        try:
            return int(rung.encoder_kwargs(client_ip).get("bitrate_kbps", base))
        except Exception:
            return base

    def _cannot_reaim(self, stream: Any, held: dict[str, Any], client_ip: str, pid: Any) -> str | None:
        if held.get("pid") is not None and pid is not None and str(held["pid"]) != str(pid):
            return "another_game_window"
        if self._clock() - float(held.get("at", 0.0)) > HOLD_S:
            return "hold_expired"
        why = self._cannot_hold(stream)
        if why is not None:
            return why
        ns = self._ns()
        codec = getattr(ns, "AUDIO_CODEC", None)
        if codec is not None and getattr(codec, "active", False):
            running_opus = getattr(stream._session_io.audio, "_audio_codec_opus", None) is not None
            try:
                import audio_codec as ac        # noqa: PLC0415
                declared = ac.CODEC_OPUS in codec.declared(client_ip)
            except Exception:
                declared = False
            if running_opus != declared:
                return "sound_codec_differs"
        current = int(getattr(stream, "_active_bitrate_kbps", 0) or 0)
        floor = self.floor_kbps(stream, client_ip)
        try:
            from diagnostics.c3_linux_actuator_probe import LINUX_RUNG_LEVELS   # noqa: PLC0415
            if current in LINUX_RUNG_LEVELS:
                return "sized_rung"
        except Exception:
            pass
        if (target_kbps(current, floor, self.levels(client_ip)) != current
                and getattr(ns, "STEP_IN_PLACE", None) is None):
            return "rate_needs_a_restart"
        return None

    def start(self, stream: Any, client_ip: str, port: int, pid: Any,
              fresh: Callable[[], dict[str, Any]]) -> dict[str, Any]:
        """The stream re-aimed at `client_ip` (warm), or today's fresh start (with a row saying why).

        B367: the start is answered before any step takes the stream's lock. A step down (the stream above the second
        device's floor) runs beside, and the video is held until the floor's encoder is spliced in, so the device's
        first packet is the floor's keyframe (never the higher rate); a step up (the stream below its path's levels,
        e.g. the remote path's 4000 joined on a LAN) runs after the game resumed. B370: the video starts at a keyframe.
        """
        held = self.take()
        with self._lock:
            self._after_resume = None
        if held is None:
            return fresh()
        t0 = time.monotonic()
        gate = None
        current = floor = target = 0
        levels: tuple[int, ...] = ()
        try:
            with stream._lock:
                why = self._cannot_reaim(stream, held, client_ip, pid)
                if why is None:
                    current = int(getattr(stream, "_active_bitrate_kbps", 0) or 0)
                    floor = self.floor_kbps(stream, client_ip)
                    levels = self.levels(client_ip)
                    target = target_kbps(current, floor, levels)
                    gate = self._reaim_locked(stream, client_ip, int(port), down=target < current)
        except Exception as exc:
            why = "reaim_failed:" + type(exc).__name__
        if why is not None:
            self._row("warm_start", warm=False, why=why)
            return fresh()                              # today's start: its _stop_locked ends the held stream first
        reaim_ms = int((time.monotonic() - t0) * 1000)
        payload = stream.status()                       # B367: before any step takes the stream's lock
        payload["warm"] = True
        payload["bootstrap"] = "in_band_h264_parameter_sets"
        payload["fec_enabled"] = True
        payload["fec_group_size"] = getattr(stream, "FEC_GROUP_SIZE", None)
        payload["source_bitrate_kbps"] = getattr(stream, "BITRATE_KBPS", None)
        step = "none" if target == current else ("down_held" if target < current else "up_after_resume")
        self._row("warm_start", warm=True, reaim_ms=reaim_ms, rate_kbps=current, floor_kbps=floor,
                  target_kbps=target, floor_step=step, levels=list(levels))
        if step == "down_held":
            with self._lock:
                self._stepping = dict(payload)
            self._beside(lambda: self._to_floor(stream, target, current, levels, gate))
        elif step == "up_after_resume":
            with self._lock:
                self._after_resume = (stream, target, current, levels)
        return payload

    def stepping_status(self) -> dict[str, Any] | None:
        """B367: while a warm join's step down holds the stream's lock, the second device's ready reads the start's
        answer instead of waiting for the lock (up to the splice and B32's 0.75-s check). None = read the stream."""
        with self._lock:
            return dict(self._stepping) if self._stepping is not None else None

    def resumed(self) -> None:
        """B367: the second device's game resumed — a step up waiting for it runs now, beside."""
        with self._lock:
            pending, self._after_resume = self._after_resume, None
        if pending is not None:
            stream, target, current, levels = pending
            self._beside(lambda: self._to_floor(stream, target, current, levels, None))

    def _reaim_locked(self, stream: Any, client_ip: str, port: int, down: bool = False) -> KeyframeGate:
        """Under the stream's lock: video, then sound, then pads, at the second device. The video's destination is set
        by the gate (B370: at the next keyframe; on a step down, the floor's, B367)."""
        relay = stream._fec_relay
        splice = None
        if down:
            sip = getattr(self._ns(), "STEP_IN_PLACE", None)
            if sip is not None and hasattr(sip, "install"):
                splice = sip.install(relay, fps=int(getattr(stream, "FPS", 60) or 60))
        gate = KeyframeGate(relay, (client_ip, port), splice=splice, clock=self._clock)
        with relay._lock:
            relay._client = None                          # until the gate (held since the switch)
            relay._configure_scheme(client_ip)
            relay._group = []
            relay._group_timestamp = None
            relay._pending = []
            relay._pending_first_ns = 0
            relay._pace_queue.clear()
            send = relay._send_socket
        try:
            import native_fec_relay as nfr      # noqa: PLC0415
            if getattr(nfr, "_dscp", None) is not None and send is not None:   # B275 (absent: nothing)
                nfr._dscp.mark(send, nfr._dscp.VIDEO, "video", client_ip)
        except Exception:
            pass
        stream._client_port = port
        audio = stream._session_io.audio
        audio._warm_target = (client_ip, int(stream.AUDIO_PORT))
        audio._client_ip = client_ip
        audio._client_port = int(stream.AUDIO_PORT)
        audio._warm_restart = True                       # B370: its sequence and timestamp begin at (0, 0)
        audio._warm_held = False                         # the sound goes to the second device from this tick
        pads = stream._session_io.controller.reaim(client_ip=client_ip, port=stream.INPUT_PORT)
        if pads is None:                                 # not running: today's pads (four new, the 0.35-s wait)
            stream._session_io.ensure_controller(client_ip=client_ip, input_port=stream.INPUT_PORT)
        gate.install()
        return gate

    def _step(self, stream: Any, target: int, current: int, levels: tuple[int, ...]) -> Any:
        """B368: B32's step with the second device's path's levels (and the current one) as the accepted list, under
        the stream's lock as the ladder's own step is. Without B32's module (a stand-in): the ladder's actuator."""
        sip = getattr(self._ns(), "STEP_IN_PLACE", None)
        if sip is None or not hasattr(sip, "run_in_place_transition"):
            return stream.adaptive_level_transition(target)
        probe = _LevelsProbe(tuple(sorted(set(levels) | {int(current)})))
        with stream._lock:
            return sip.run_in_place_transition(stream, target, probe=probe)

    def _to_floor(self, stream: Any, floor: int, current: int, levels: tuple[int, ...] = (),
                  gate: KeyframeGate | None = None) -> None:
        t0 = time.monotonic()
        try:
            out = self._step(stream, floor, current, levels)
            video = out.get("video", {}) if isinstance(out, dict) else {}
            self._row("warm_floor", ok=True, from_kbps=current, to_kbps=floor, in_place=video.get("in_place"),
                      ms=int((time.monotonic() - t0) * 1000), **self._gate_fields(gate))
        except Exception as exc:
            self._row("warm_floor", ok=False, from_kbps=current, to_kbps=floor, why=type(exc).__name__,
                      ms=int((time.monotonic() - t0) * 1000), **self._gate_fields(gate))
        finally:
            if gate is not None and gate.opened_at is None:
                gate.no_splice()                         # no splice came: the next keyframe, at the rate it is
            with self._lock:
                self._stepping = None

    @staticmethod
    def _gate_fields(gate: KeyframeGate | None) -> dict[str, Any]:
        if gate is None:
            return {}
        return {"video_held_ms": gate.held_ms(), "video_gate": gate.opened_by or "waiting"}
