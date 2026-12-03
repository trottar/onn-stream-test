#!/usr/bin/env python3
"""B299: the sitting's one read of the in-app node, from the hub, a minute into the stream.

    python3 -I PrivyHub/overlay/node_read.py            # two reads of the hub's overlay status, 5 s apart
    python3 -I PrivyHub/overlay/node_read.py --gap 10

Reads the hub's own overlay client (`tailscale status --json`, read only), finds the app nodes (Android peers whose
host name starts with "privyhub-app") and prints one line each, newest first:

    app node (signed in 2026-12-03 00:51Z): online, direct, 812 KB/s from the hub
    app node (signed in 2026-12-03 01:05Z): offline

No address, endpoint, node name or key is printed. "direct" = the hub has a current address for the peer (a path
without the relay); "relayed" = online, reached through the overlay's relay; "idle" = online, no path yet. The rate
is what the hub sent the node between the two reads (the stream's pictures, when one is running).
Exit status: 0 the newest online node is direct, 3 relayed, 4 idle, 5 no app node online, 2 the status unread.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from typing import Any

PREFIX = "privyhub-app"


def app_nodes(status: dict[str, Any]) -> list[dict[str, Any]]:
    """The app nodes in the status, newest sign-in first."""
    peers = (status.get("Peer") or {}).values()
    out = [p for p in peers if str(p.get("HostName", "")).startswith(PREFIX) and str(p.get("OS", "")) == "android"]
    return sorted(out, key=lambda p: str(p.get("Created", "")), reverse=True)


def path_of(p: dict[str, Any]) -> str:
    if not p.get("Online"):
        return "offline"
    if p.get("CurAddr"):
        return "direct"
    if p.get("Relay"):
        return "relayed"
    return "idle"


def line(before: dict[str, Any] | None, after: dict[str, Any], gap_s: float) -> str:
    created = str(after.get("Created", ""))
    when = (created[:10] + " " + created[11:16] + "Z") if len(created) >= 16 else "unknown"
    path = path_of(after)
    head = "app node (signed in %s): %s" % (when, "offline" if path == "offline" else "online, " + path)
    if path == "offline" or before is None or gap_s <= 0:
        return head
    tx = max(0, int(after.get("TxBytes") or 0) - int(before.get("TxBytes") or 0))
    return head + ", %d KB/s from the hub" % round(tx / 1024 / gap_s)


def read(status1: dict[str, Any], status2: dict[str, Any], gap_s: float) -> tuple[list[str], int]:
    first = {p.get("ID") or p.get("PublicKey"): p for p in app_nodes(status1)}
    nodes = app_nodes(status2)
    lines = [line(first.get(p.get("ID") or p.get("PublicKey")), p, gap_s) for p in nodes]
    online = [p for p in nodes if p.get("Online")]
    if not online:
        return lines or ["no app node on the overlay"], 5
    return lines, {"direct": 0, "relayed": 3, "idle": 4}[path_of(online[0])]


def status() -> dict[str, Any]:
    r = subprocess.run(["tailscale", "status", "--json"], capture_output=True, text=True, timeout=20)
    return json.loads(r.stdout)


def main(argv: list[str]) -> int:
    gap = float(argv[argv.index("--gap") + 1]) if "--gap" in argv else 5.0
    try:
        s1 = status()
        time.sleep(gap)
        s2 = status()
    except Exception:
        print("the hub's overlay status could not be read")
        return 2
    lines, code = read(s1, s2, gap)
    print("\n".join(lines))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
