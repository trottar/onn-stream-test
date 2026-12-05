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
import threading
import time
from typing import Any, Callable, Mapping

FLAG_ENV = "PRIVYHUB_SWITCH_WARM"
HOLD_S = 50.0          # the move's 45-s bound and a margin: an unclaimed hold ends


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
        if current != floor and getattr(ns, "STEP_IN_PLACE", None) is None:
            return "rate_needs_a_restart"
        return None

    def start(self, stream: Any, client_ip: str, port: int, pid: Any,
              fresh: Callable[[], dict[str, Any]]) -> dict[str, Any]:
        """The stream re-aimed at `client_ip` (warm), or today's fresh start (with a row saying why)."""
        held = self.take()
        if held is None:
            return fresh()
        t0 = time.monotonic()
        try:
            with stream._lock:
                why = self._cannot_reaim(stream, held, client_ip, pid)
                if why is None:
                    self._reaim_locked(stream, client_ip, int(port))
        except Exception as exc:
            why = "reaim_failed:" + type(exc).__name__
        if why is not None:
            self._row("warm_start", warm=False, why=why)
            return fresh()                              # today's start: its _stop_locked ends the held stream first
        reaim_ms = int((time.monotonic() - t0) * 1000)
        current = int(getattr(stream, "_active_bitrate_kbps", 0) or 0)
        floor = self.floor_kbps(stream, client_ip)
        step = "none" if current == floor else "splice"
        if step == "splice":
            self._beside(lambda: self._to_floor(stream, floor, current))
        self._row("warm_start", warm=True, reaim_ms=reaim_ms, rate_kbps=current, floor_kbps=floor, floor_step=step)
        payload = stream.status()
        payload["warm"] = True
        payload["bootstrap"] = "in_band_h264_parameter_sets"
        payload["fec_enabled"] = True
        payload["fec_group_size"] = getattr(stream, "FEC_GROUP_SIZE", None)
        payload["source_bitrate_kbps"] = getattr(stream, "BITRATE_KBPS", None)
        return payload

    def _reaim_locked(self, stream: Any, client_ip: str, port: int) -> None:
        """Under the stream's lock: video, then sound, then pads, at the second device."""
        relay = stream._fec_relay
        with relay._lock:
            relay._client = (client_ip, port)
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
        audio._warm_held = False                         # the sound goes to the second device from this tick
        pads = stream._session_io.controller.reaim(client_ip=client_ip, port=stream.INPUT_PORT)
        if pads is None:                                 # not running: today's pads (four new, the 0.35-s wait)
            stream._session_io.ensure_controller(client_ip=client_ip, input_port=stream.INPUT_PORT)

    def _to_floor(self, stream: Any, floor: int, current: int) -> None:
        t0 = time.monotonic()
        try:
            out = stream.adaptive_level_transition(floor)
            video = out.get("video", {}) if isinstance(out, dict) else {}
            self._row("warm_floor", ok=True, from_kbps=current, to_kbps=floor, in_place=video.get("in_place"),
                      ms=int((time.monotonic() - t0) * 1000))
        except Exception as exc:
            self._row("warm_floor", ok=False, from_kbps=current, to_kbps=floor, why=type(exc).__name__,
                      ms=int((time.monotonic() - t0) * 1000))
