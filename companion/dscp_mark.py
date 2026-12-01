"""B275: the stream's packets marked for the Wi-Fi's queues, only with PRIVYHUB_DSCP=1.

Imported by the relay, the two audio senders, the pad channel and the games plugin only under the flag; absent,
nothing here is imported and every socket is today's.

- Video: DSCP 40 (CS5) on the relay's send socket. The Linux AP stack's default maps the DSCP's top three bits to
  the 802.11 user priority, so CS5 -> UP 5 -> the video queue (AC_VI).
- Audio: DSCP 48 (CS6) on the audio sender's socket (Opus or PCM) -> UP 6 -> the voice queue (AC_VO).
- The pad channel: the controller socket sends only the press-timing frame tags; it gets the video's mark.
  The hub sends no keyframe datagram (the PHK1 requests travel the other way).

The direct path only: a client on the overlay is left unmarked (the tunnel's outer packet carries its own header),
and so is any client the overlay test cannot read (a failed test counts as overlay, as the relay's B258 does).

Each socket's mark is kept by role ("video", "audio", "pad"): the value asked, what `getsockopt` read back, the
address family, and why it was or was not applied. `status()` gives the start row and the report's hub side.
"""
from __future__ import annotations

import socket
import threading
import time
from typing import Any

FLAG = "PRIVYHUB_DSCP"
VIDEO = 40
AUDIO = 48
PAD = VIDEO

_lock = threading.Lock()
_marks: dict[str, dict[str, Any]] = {}


def enabled(environ: Any) -> bool:
    return (environ.get(FLAG) or "").strip() == "1"


def _is_overlay(client_ip: Any) -> bool:
    try:
        import remote_ladder
        return remote_ladder.routing_evidence_of(client_ip) == remote_ladder.EVIDENCE_OVERLAY
    except Exception:
        return True


def _family_name(sock: Any) -> str:
    fam = getattr(sock, "family", None)
    if fam == socket.AF_INET6:
        return "ipv6"
    if fam == socket.AF_INET:
        return "ipv4"
    return "unknown"


def apply(sock: Any, dscp: int) -> dict[str, Any]:
    """Set the DSCP on one socket by its family and read it back. Never raises."""
    tos = (int(dscp) & 0x3F) << 2
    family = _family_name(sock)
    out: dict[str, Any] = {"asked": int(dscp), "family": family, "read_back": None, "applied": False, "why": ""}
    try:
        if family == "ipv6":
            sock.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_TCLASS, tos)
            got = sock.getsockopt(socket.IPPROTO_IPV6, socket.IPV6_TCLASS)
        elif family == "ipv4":
            sock.setsockopt(socket.IPPROTO_IP, socket.IP_TOS, tos)
            got = sock.getsockopt(socket.IPPROTO_IP, socket.IP_TOS)
        else:
            out["why"] = "not an IP socket"
            return out
        out["read_back"] = int(got) >> 2
        out["applied"] = out["read_back"] == int(dscp)
        out["why"] = "marked" if out["applied"] else "read back differs"
    except Exception as exc:   # an OS that refuses the option: recorded, the socket as today
        out["why"] = "error: " + type(exc).__name__
    return out


def mark(sock: Any, dscp: int, role: str, client_ip: Any) -> dict[str, Any]:
    """The direct path's socket marked and the result kept under `role`; the overlay left as today."""
    if _is_overlay(client_ip):
        rec = {"asked": int(dscp), "family": _family_name(sock), "read_back": None, "applied": False,
               "why": "overlay path: not marked"}
    else:
        rec = apply(sock, dscp)
    rec["at_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with _lock:
        _marks[role] = rec
    return rec


def status() -> dict[str, Any]:
    """{"dscp": {"flag": 1, "video": {...}, "audio": {...}, "pad": {...}}}: the roles marked so far."""
    with _lock:
        roles = {k: dict(v) for k, v in _marks.items()}
    return {"dscp": {"flag": 1, **roles}}


def clear() -> None:
    with _lock:
        _marks.clear()
