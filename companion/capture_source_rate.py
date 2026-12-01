"""B276: the capture and the encoder at the source's own rate, only with PRIVYHUB_CAPTURE_SOURCE_RATE=1.

For a system whose emulator runs at 59.94 (PS2 on PCSX2, GameCube on Dolphin; B250, B271) the x11grab input rate and
the encoder's output rate (`-r`, from the adopted E4-S5D line) become 60000/1001. Every other system (RetroArch, the
board game) keeps today's 60. Absent: nothing imported, every command byte for byte today's.

The games plugin sets the rate on the stream manager at each stream start from the emulator's launch kind; every
path that builds the encoder's command (the start, both fast restarts, a step in place) reads it there.
"""
from __future__ import annotations

from typing import Any

FLAG = "PRIVYHUB_CAPTURE_SOURCE_RATE"
NTSC = "60000/1001"
SOURCE_RATES = {"pcsx2": NTSC, "dolphin": NTSC}


def enabled(environ: Any) -> bool:
    return (environ.get(FLAG) or "").strip() == "1"


def rate_for(launch_kind: Any) -> str | None:
    """The capture rate for this launch kind; None = today's (the profile's fps)."""
    return SOURCE_RATES.get(str(launch_kind or ""))


def apply(command: list[str], rate: str | None) -> list[str]:
    """Today's argv with the value after `-framerate` (the capture) and after `-r` (the encoder's output, when the
    E4-S5D line put it there) set to `rate`. None = the argv unchanged."""
    if not rate:
        return command
    out = list(command)
    for i, arg in enumerate(out[:-1]):
        if arg in ("-framerate", "-r"):
            out[i + 1] = rate
    return out


def row(rate: str | None, launch_kind: Any) -> dict[str, Any]:
    """The start row: the rate chosen and why (the launch kind is an emulator's name, never a game)."""
    return {"capture_rate": rate or "profile", "launch_kind": str(launch_kind or ""),
            "why": "59.94 source" if rate else "not a 59.94 source: today's rate"}
