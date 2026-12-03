"""B234: a press timed end to end -- the hub's half.

`PRIVYHUB_PRESS_TIMING=1`. **Absent (or anything but `1`) = today**: neither `native_session_io` nor
`native_fec_relay` imports this module; every hook there is skipped; nothing is sent, logged or changed.

The wire (both directions little-endian; every other byte today's):
- **client -> hub, the stamp, inside today's 36-byte PHI1 controller packet.** Two fields the hub has never read:
  `flags` (u16, today 0) = 0x8000 | the client's input sequence (15 bits; one more per batch of new input events),
  and `client_time_us` (u64, today the send time) = the client's monotonic time of the newest input event, in us.
  A hub without this flag ignores both, as it always has; the packet's length and every other field are as before.
- **hub -> client, the frame tag "PHF1"**, 56 bytes, sent from the controller socket to the address the stamped
  packets came from, and only after a stamped packet has arrived (an app that does not stamp never receives one):
  magic[4] "PHF1", version u8 1, kind u8 0, reserved u16 0, rtp_timestamp u32, seq u16 (the newest stamped input
  sequence applied before the frame's capture), flags u16 (bit 0: the capture time is known; bit 1: the sequence is
  bounded by the frame's forward time, the capture time not being known), then five i64 in the hub's monotonic us:
  the sequence's first receipt, its apply (uinput written), the frame's capture, the frame's forward (its first
  packet into the relay's send), the tag's own send.

The capture time: ffmpeg prints the x11grab input's first timestamp as wall-clock seconds
(`Duration: N/A, start: <s>` in logs/games/native_video_alpha.log); a frame's capture is that start plus its RTP
timestamp's distance from the run's first frame (90 kHz). A new run (an SSRC change or a timestamp jump) re-anchors on
the next new `start:` line; until it is found, or when a run starts without a timestamp jump (an in-place step whose
new encoder the relay splices onto the old timestamps), the capture is "not known" and the tag says so (flags bit 1).

Logged: one row per tagged frame in logs/games/press_timing.jsonl (rtp_timestamp, seq, the stage times in us,
capture known) and a status() with counters.
"""

from __future__ import annotations

import json
import os
import re
import struct
import threading
import time
from collections import OrderedDict, deque
from pathlib import Path
from typing import Any, Mapping

FLAG_ENV = "PRIVYHUB_PRESS_TIMING"
STAMP_BIT = 0x8000
SEQ_MASK = 0x7FFF
MAGIC = b"PHF1"
VERSION = 1
TAG = struct.Struct("<4sBBHIHHqqqqq")            # 56 bytes
CAPTURE_KNOWN = 0x1
BOUND_BY_FORWARD = 0x2
RTP_HZ = 90_000
REUSE_AFTER_S = 10.0                              # B298: a number seen this long ago and seen again = a new numbering
REUSE_GAP = 64                                    # ... or this far behind the newest
REANCHOR_FRAMES = 600                             # look for the new run's start line for up to ~10 s
_START_RE = re.compile(rb"start: ([0-9]{9,}\.[0-9]+)")
_REPO = Path(__file__).resolve().parent.parent
VIDEO_LOG = _REPO / "logs" / "games" / "native_video_alpha.log"
LOG = _REPO / "logs" / "games" / "press_timing.jsonl"


def flag_on(environ: Mapping[str, str]) -> bool:
    return (environ.get(FLAG_ENV) or "").strip() == "1"


def stamp_of(flags: int) -> int | None:
    """The stamped input sequence of a PHI1 packet's flags field, or None (an app that does not stamp)."""
    return (flags & SEQ_MASK) if (flags & STAMP_BIT) else None


def encode_tag(rtp_ts: int, seq: int, flags: int, recv_us: int, apply_us: int, cap_us: int, fwd_us: int,
               sent_us: int) -> bytes:
    return TAG.pack(MAGIC, VERSION, 0, 0, rtp_ts & 0xFFFFFFFF, seq & SEQ_MASK, flags, recv_us, apply_us, cap_us,
                    fwd_us, sent_us)


def decode_tag(data: bytes) -> dict[str, int] | None:
    if len(data) != TAG.size:
        return None
    magic, ver, _k, _r, ts, seq, flags, recv, apply, cap, fwd, sent = TAG.unpack(data)
    if magic != MAGIC or ver != VERSION:
        return None
    return {"rtp_timestamp": ts, "seq": seq, "flags": flags, "recv_us": recv, "apply_us": apply, "cap_us": cap,
            "fwd_us": fwd, "sent_us": sent}


def last_start(path: Path = VIDEO_LOG, tail: int = 262144) -> float | None:
    """The newest x11grab input start (wall-clock seconds) ffmpeg printed in the encoder log."""
    try:
        with open(path, "rb") as fh:
            fh.seek(0, 2)
            size = fh.tell()
            fh.seek(max(0, size - tail))
            found = _START_RE.findall(fh.read())
        return float(found[-1]) if found else None
    except (OSError, ValueError):
        return None


class PressTiming:
    def __init__(self, *, video_log: Path = VIDEO_LOG, log_path: Path | None = LOG, mono=time.monotonic,
                 wall=time.time) -> None:
        self._lock = threading.Lock()
        self._video_log = Path(video_log)
        self._log_path = log_path
        self._mono = mono
        self._wall = wall
        self._seqs: "OrderedDict[int, dict[str, int]]" = OrderedDict()     # seq -> recv_us, apply_us, ev_us
        self._applied: deque[tuple[int, int]] = deque(maxlen=512)        # (seq, apply_us) in apply order
        self._reply: tuple[Any, Any] | None = None                        # (socket, client address)
        self._last_tagged: int | None = None
        self._last_seq: int | None = None                                  # B298: the newest stamped sequence seen
        # the capture anchor
        self._last_ts: int | None = None
        self._last_ssrc: int | None = None
        self._run_first_ts: int | None = None
        self._run_frames = 0
        self._anchor: tuple[float, int] | None = None                    # (start wall s, first ts of the run)
        self._anchor_start: float | None = last_start(self._video_log)   # the start line already there
        self.counters = {"stamped_packets": 0, "sequences": 0, "frames": 0, "frames_capture_known": 0,
                         "tags_sent": 0, "tag_errors": 0, "runs": 0, "runs_anchored": 0, "renumbered": 0}

    # -- the controller bridge's thread ----------------------------------------------------
    def on_controller(self, flags: int, client_time_us: int, now_s: float, sock: Any, source: Any) -> int | None:
        seq = stamp_of(flags)
        if seq is None:
            return None
        with self._lock:
            self.counters["stamped_packets"] += 1
            self._reply = (sock, source)
            # B298: the app numbers its presses from 1 in every stream, and this object lives as long as the hub. A
            # number already seen, arriving after another, is a new numbering (a new stream, or the 15-bit counter
            # wrapped): the old numbers are dropped, or a new stream's presses read as applied and are never logged.
            # A late packet of the same stream (a few numbers back, within 10 s) is not.
            old = self._seqs.get(seq)
            if old is not None and seq != self._last_seq and (
                    now_s * 1e6 - old["recv_us"] > REUSE_AFTER_S * 1e6 or ((self._last_seq or 0) - seq) & SEQ_MASK > REUSE_GAP):
                self._seqs.clear()
                self._applied.clear()
                self._last_tagged = None
                self.counters["renumbered"] += 1
            self._last_seq = seq
            if seq not in self._seqs:
                self._seqs[seq] = {"recv_us": int(now_s * 1e6), "apply_us": 0, "ev_us": int(client_time_us)}
                self.counters["sequences"] += 1
                while len(self._seqs) > 1024:
                    self._seqs.popitem(last=False)
        return seq

    def on_applied(self, seq: int, now_s: float) -> None:
        with self._lock:
            rec = self._seqs.get(seq)
            if rec is not None and not rec["apply_us"]:
                rec["apply_us"] = int(now_s * 1e6)
                self._applied.append((seq, rec["apply_us"]))

    # -- the relay's thread ----------------------------------------------------------------
    def _capture_us(self, ts: int, ssrc: int, now_mono: float) -> int | None:
        new_run = (self._last_ssrc is not None and ssrc != self._last_ssrc) or self._last_ts is None or (
            ((ts - self._last_ts) & 0xFFFFFFFF) > 10 * RTP_HZ)
        if new_run:
            self.counters["runs"] += 1
            self._run_first_ts, self._run_frames, self._anchor = ts, 0, None
        self._run_frames += 1
        if self._anchor is None and self._run_frames <= REANCHOR_FRAMES and (self._run_frames % 30 == 1):
            st = last_start(self._video_log)
            if st is not None and st != self._anchor_start:
                self._anchor, self._anchor_start = (st, self._run_first_ts), st
                self.counters["runs_anchored"] += 1
        elif self._anchor is not None and self._run_frames % 120 == 0:
            st = last_start(self._video_log)
            if st is not None and st != self._anchor_start:      # a new run on the old timestamps: not known now
                self._anchor, self._anchor_start = None, st
                self._run_frames = REANCHOR_FRAMES + 1
        self._last_ts, self._last_ssrc = ts, ssrc
        if self._anchor is None:
            return None
        start, ts0 = self._anchor
        cap_wall = start + ((ts - ts0) & 0xFFFFFFFF) / RTP_HZ
        cap_mono = cap_wall - (self._wall() - self._mono())
        fwd_minus_cap = now_mono - cap_mono
        if not (0.0 <= fwd_minus_cap <= 1.0):
            return None
        return int(cap_mono * 1e6)

    def on_frame_packet(self, ts: int, ssrc: int, now_s: float) -> bytes | None:
        """Every RTP packet into the relay's send; acts on a frame's first packet. Returns the tag sent, if any."""
        with self._lock:
            if ts == self._last_ts and ssrc == self._last_ssrc:
                return None
            self.counters["frames"] += 1
            cap_us = self._capture_us(ts, ssrc, now_s)
            if self._reply is None:
                return None
            fwd_us = int(now_s * 1e6)
            bound = cap_us if cap_us is not None else fwd_us
            covered = None
            for seq, apply_us in reversed(self._applied):
                if apply_us <= bound:
                    covered = seq
                    break
            if covered is None or covered == self._last_tagged:
                if cap_us is not None:
                    self.counters["frames_capture_known"] += 1
                return None
            if cap_us is not None:
                self.counters["frames_capture_known"] += 1
            rec = self._seqs.get(covered) or {"recv_us": 0, "apply_us": 0}
            flags = CAPTURE_KNOWN if cap_us is not None else BOUND_BY_FORWARD
            sent_us = int(self._mono() * 1e6)
            tag = encode_tag(ts, covered, flags, rec["recv_us"], rec["apply_us"], cap_us or 0, fwd_us, sent_us)
            sock, addr = self._reply
            self._last_tagged = covered
        try:
            sock.sendto(tag, addr)
            with self._lock:
                self.counters["tags_sent"] += 1
        except Exception:
            with self._lock:
                self.counters["tag_errors"] += 1
        self._log({"rtp_timestamp": ts, "seq": covered, "capture_known": cap_us is not None,
                   "recv_to_apply_us": rec["apply_us"] - rec["recv_us"] if rec["apply_us"] else None,
                   "apply_to_capture_us": (cap_us - rec["apply_us"]) if cap_us is not None and rec["apply_us"] else None,
                   "capture_to_forward_us": (fwd_us - cap_us) if cap_us is not None else None,
                   "apply_to_forward_us": (fwd_us - rec["apply_us"]) if rec["apply_us"] else None})
        return tag

    def _log(self, row: dict[str, Any]) -> None:
        if self._log_path is None:
            return
        try:
            row = {"schema": "privyhub_press_timing_v1", "at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **row}
            try:
                from games.log_rotation import append_line
                append_line(Path(self._log_path), json.dumps(row, sort_keys=True), max_bytes=4 * 1024 * 1024, keep=3)
            except ImportError:
                with open(self._log_path, "a") as fh:
                    fh.write(json.dumps(row, sort_keys=True) + "\n")
        except Exception:
            pass

    def status(self) -> dict[str, Any]:
        with self._lock:
            return {"flag": FLAG_ENV + "=1", **self.counters}


_SHARED: PressTiming | None = None
_SHARED_LOCK = threading.Lock()


def shared_from_environ(environ: Mapping[str, str]) -> PressTiming | None:
    """The one instance the bridge and the relay share; None unless the flag is on."""
    global _SHARED
    if not flag_on(environ):
        return None
    with _SHARED_LOCK:
        if _SHARED is None:
            _SHARED = PressTiming()
        return _SHARED
