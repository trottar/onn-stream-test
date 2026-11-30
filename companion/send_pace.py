"""B262: frames leaving the hub -- the hub's half of "where do the clumps come from".

Inside `PRIVYHUB_SHOWN_PACE=1` (B243's flag, already on the live hub). **Absent = today**: the relay never imports
this module, no hook runs, every frame-size row and status byte for byte as before.

Per frame, at the moment the relay hands the frame's FIRST packet to the socket (the unpaced path: right after
`sendto`; the paced path: the first packet of the paced burst), two numbers, each into a histogram with the client's
edges (shown pace's: up to 20, 20-33, 33-50, 50-100, over 100 ms):
- `send_gap`: the time since the previous frame's first packet left (a gap over 2 s is a pause, counted apart);
  and the count of frames that left more than 25 ms after the one before (`send_gaps_over_25`);
- `cap_to_send`: the frame's capture to that send, when the capture is known. The capture clock is press timing's
  (B234): ffmpeg's x11grab input start (`start: <s>` in the encoder log) plus the RTP timestamp's distance from the
  run's first frame (90 kHz); not known until the run is anchored, or for a run spliced onto old timestamps.
Per second (merged into the relay's 1-s frame-size row: `send_gap_hist`, `send_gaps_over_25`, `cap_to_send_hist`)
and per session (the relay's `frame_size_status()["send_pace"]`).
"""

from __future__ import annotations

import re
import threading
import time
from pathlib import Path
from typing import Any

SCHEMA = "privyhub_send_pace_v1"
EDGES_MS = (20, 33, 50, 100)
OVER_S = 0.025
PAUSE_S = 2.0
RTP_HZ = 90_000
REANCHOR_FRAMES = 600
KEEP_SECONDS = 1_800
_START_RE = re.compile(rb"start: ([0-9]{9,}\.[0-9]+)")
VIDEO_LOG = Path(__file__).resolve().parent.parent / "logs" / "games" / "native_video_alpha.log"


def bucket(gap_s: float) -> int:
    ms = gap_s * 1000.0
    for i, e in enumerate(EDGES_MS):
        if ms <= e:
            return i
    return len(EDGES_MS)


def last_start(path: Path = VIDEO_LOG, tail: int = 262144) -> float | None:
    """The newest x11grab input start (wall-clock seconds) ffmpeg printed (press timing's reading, B234)."""
    try:
        with open(path, "rb") as fh:
            fh.seek(0, 2)
            size = fh.tell()
            fh.seek(max(0, size - tail))
            found = _START_RE.findall(fh.read())
        return float(found[-1]) if found else None
    except (OSError, ValueError):
        return None


def _empty() -> dict[str, Any]:
    return {"send_frames": 0, "send_gap_hist": [0] * (len(EDGES_MS) + 1), "send_gaps_over_25": 0,
            "send_pauses": 0, "send_gap_max_ms": 0.0, "cap_to_send_hist": [0] * (len(EDGES_MS) + 1),
            "cap_known": 0}


class SendPace:
    def __init__(self, *, video_log: Path = VIDEO_LOG, mono=time.monotonic, wall=time.time,
                 start_reader=None) -> None:
        self._lock = threading.Lock()
        self._video_log = Path(video_log)
        self._mono = mono
        self._wall = wall
        self._read_start = start_reader or (lambda: last_start(self._video_log))
        self._last_send: float | None = None
        self._session = _empty()
        self._seconds: dict[int, dict[str, Any]] = {}
        # the capture anchor (press timing's rule)
        self._last_ts: int | None = None
        self._last_ssrc: int | None = None
        self._run_first_ts: int | None = None
        self._run_frames = 0
        self._anchor: tuple[float, int] | None = None
        self._anchor_start: float | None = self._read_start()

    def _capture_mono(self, ts: int, ssrc: int, now_mono: float) -> float | None:
        new_run = (self._last_ssrc is not None and ssrc != self._last_ssrc) or self._last_ts is None or (
            ((ts - self._last_ts) & 0xFFFFFFFF) > 10 * RTP_HZ)
        if new_run:
            self._run_first_ts, self._run_frames, self._anchor = ts, 0, None
        self._run_frames += 1
        if self._anchor is None and self._run_frames <= REANCHOR_FRAMES and (self._run_frames % 30 == 1):
            st = self._read_start()
            if st is not None and st != self._anchor_start:
                self._anchor, self._anchor_start = (st, self._run_first_ts), st
        elif self._anchor is not None and self._run_frames % 120 == 0:
            st = self._read_start()
            if st is not None and st != self._anchor_start:   # a new run on the old timestamps: not known now
                self._anchor, self._anchor_start = None, st
                self._run_frames = REANCHOR_FRAMES + 1
        self._last_ts, self._last_ssrc = ts, ssrc
        if self._anchor is None:
            return None
        start, ts0 = self._anchor
        cap_wall = start + ((ts - ts0) & 0xFFFFFFFF) / RTP_HZ
        cap_mono = cap_wall - (self._wall() - self._mono())
        d = now_mono - cap_mono
        return cap_mono if 0.0 <= d <= 1.0 else None

    def on_first_packet_sent(self, ts: int, ssrc: int, now_mono: float, now_wall: float | None = None) -> None:
        """A frame's first packet handed to the socket (the relay's thread)."""
        wall = self._wall() if now_wall is None else now_wall
        with self._lock:
            sec = self._seconds.get(int(wall))
            if sec is None:
                sec = self._seconds[int(wall)] = _empty()
                while len(self._seconds) > KEEP_SECONDS:
                    self._seconds.pop(next(iter(self._seconds)))
            for d in (self._session, sec):
                d["send_frames"] += 1
            if self._last_send is not None:
                gap = now_mono - self._last_send
                if gap > PAUSE_S:
                    for d in (self._session, sec):
                        d["send_pauses"] += 1
                elif gap >= 0.0:
                    b = bucket(gap)
                    for d in (self._session, sec):
                        d["send_gap_hist"][b] += 1
                        if gap > OVER_S:
                            d["send_gaps_over_25"] += 1
                        if gap * 1000.0 > d["send_gap_max_ms"]:
                            d["send_gap_max_ms"] = round(gap * 1000.0, 3)
            self._last_send = now_mono
            cap = self._capture_mono(ts, ssrc, now_mono)
            if cap is not None:
                b = bucket(now_mono - cap)
                for d in (self._session, sec):
                    d["cap_to_send_hist"][b] += 1
                    d["cap_known"] += 1

    def take_upto(self, second: int) -> dict[str, Any] | None:
        """The per-second fields of every second up to [second], merged, then forgotten (None: no frame sent)."""
        with self._lock:
            keys = [k for k in self._seconds if k <= second]
            if not keys:
                return None
            out = _empty()
            for k in keys:
                s = self._seconds.pop(k)
                for f in ("send_frames", "send_gaps_over_25", "send_pauses", "cap_known"):
                    out[f] += s[f]
                for f in ("send_gap_hist", "cap_to_send_hist"):
                    out[f] = [a + b for a, b in zip(out[f], s[f])]
                out["send_gap_max_ms"] = max(out["send_gap_max_ms"], s["send_gap_max_ms"])
            return out

    def status(self) -> dict[str, Any]:
        with self._lock:
            return {"schema": SCHEMA, "edges_ms": list(EDGES_MS), "over_ms": OVER_S * 1000.0,
                    **{k: (list(v) if isinstance(v, list) else v) for k, v in self._session.items()}}
