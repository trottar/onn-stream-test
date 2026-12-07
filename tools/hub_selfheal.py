#!/usr/bin/env python3
"""B405 (queue DG) — the hub heals itself when it loses the outside. Written and tested; NOT installed.

One run a minute (tools/systemd/hub-selfheal.timer starts tools/systemd/hub-selfheal.service, as root, because a link
bounce, a network service restart and a reboot need root). Installed, root runs a root-owned copy at
/usr/local/sbin/hub_selfheal.py, never this file in the user's repository. Each run reads three signs, compares them with the state the
last run left, and acts at most once:

  the signs (each read on its own; none of them writes an address anywhere)
    router     the default gateway (read from /proc/net/route) answers one ping            -- local, shown in rows only
    lookup     a name lookup (getent ahosts, 5 s) of LOOKUP_NAMES answers                    -- the outside
    relay      the overlay's own state (`tailscale status --json`, as companion/rows_more.py reads it): running,
               Self.Online, and no health warning about its relay or connectivity            -- the outside

  a minute's verdict
    up         the lookup answers (and the relay is not known to be down)
    down       the lookup fails and the relay is down or cannot be read
    doubtful   the lookup fails but the relay is up (or the lookup answers while the relay is down). A doubtful minute
               does not START the clock and does not STOP it: on 12-06 the relay flapped (44 drops and 44 recoveries
               an hour), so a clock reset by every relay recovery would never have reached three minutes.
    The router's answer never decides: on 12-06 the local network still carried traffic while the outside was gone.

  the ladder (minutes from the first "down" minute)
    3 min      step one: the network link taken down and up (`ip link set IF down; ip link set IF up`)
    +2 min     step two: the network service restarted (NetworkManager on this hub; found read-only at run time)
    10 min     step three: the hub restarts itself cleanly (`systemctl reboot`), once, only when
                 - nobody is playing a game (the companion's games status: active or paused) and nobody is watching a
                   movie (an established connection to the movie server's port from anything but this hub itself);
                   if the games status cannot be read while the companion's port is open, that counts as busy
                   (the safe side: a game we cannot see is not cut); with someone busy it looks again every minute;
                 - no restart by this tool in the last 6 hours;
                 - not between 03:45Z and 05:30Z (the hub's nightly window) and not within 30 minutes of 16:37Z (the
                   daily catch-up). No step at all runs inside the nightly window.
    After a restart the ladder starts again from that boot (steps one and two again; a second restart waits 6 hours).
    The outside back (one "up" minute) ends the episode with one row and clears the ladder.

Rows (logs/hub_selfheal.jsonl, one JSON object a line) only when the verdict changes or a step is taken or held: UTC
time, plain words, the three signs as yes/no/unknown, minutes lost. No address, MAC, SSID, name of a device, or title.

Modes. DRY RUN unless told to act: without `--act` (or HUB_SELFHEAL_ACT=1 in its environment) every step is only
written as "would ...", and the ladder moves on as if it had been done, so the rows show what it would have done.

  python3 tools/hub_selfheal.py [--act] [--log PATH] [--state PATH] [--iface eno1]
  python3 tools/hub_selfheal.py --show          (the signs now, nothing written, nothing done)

The state file (default /var/lib/hub-selfheal/state.json; the unit's StateDirectory) survives the restart, so the run
after the boot knows a restart happened and when.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import socket
import subprocess
import sys
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LOG = ROOT / "logs" / "hub_selfheal.jsonl"
DEFAULT_STATE = Path("/var/lib/hub-selfheal/state.json")
LOOKUP_NAMES = ("deb.debian.org", "controlplane.tailscale.com")
GAMES_STATUS_URL = "http://127.0.0.1:8765/plugins/games/status"
COMPANION_PORT = 8765
MEDIA_PORT = 8000

LOST_BEFORE_LINK_S = 3 * 60
LINK_SETTLE_S = 2 * 60
LOST_BEFORE_REBOOT_S = 10 * 60
REBOOT_GAP_S = 6 * 3600
NIGHT_START = (3, 45)        # UTC
NIGHT_END = (5, 30)          # UTC
CATCHUP_AT = (16, 37)        # UTC
CATCHUP_MARGIN_S = 30 * 60
RELAY_WORDS = ("relay", "derp", "connectivity", "not connected", "home region")


def iso(t: float) -> str:
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def in_nightly_window(t: float) -> bool:
    d = dt.datetime.fromtimestamp(t, dt.timezone.utc)
    m = d.hour * 60 + d.minute
    return NIGHT_START[0] * 60 + NIGHT_START[1] <= m < NIGHT_END[0] * 60 + NIGHT_END[1]


def near_catchup(t: float) -> bool:
    d = dt.datetime.fromtimestamp(t, dt.timezone.utc)
    at = d.replace(hour=CATCHUP_AT[0], minute=CATCHUP_AT[1], second=0, microsecond=0).timestamp()
    return any(abs(t - (at + k * 86400)) < CATCHUP_MARGIN_S for k in (-1, 0, 1))


# ---- the real world (every effect goes through here, so the tests can put fakes in its place) ----

class RealHub:
    def __init__(self, iface: str = "eno1") -> None:
        self.iface = iface

    def now(self) -> float:
        import time
        return time.time()

    def boot_id(self) -> str:
        try:
            return Path("/proc/sys/kernel/random/boot_id").read_text().strip()
        except OSError:
            return ""

    def _gateway(self) -> str | None:
        try:
            for line in Path("/proc/net/route").read_text().splitlines()[1:]:
                f = line.split()
                if len(f) > 2 and f[1] == "00000000" and f[0] == self.iface:
                    return socket.inet_ntoa(bytes.fromhex(f[2])[::-1])
        except (OSError, ValueError):
            return None
        return None

    def router_answers(self) -> bool | None:
        gw = self._gateway()
        if gw is None:
            return False
        try:
            r = subprocess.run(["ping", "-n", "-q", "-c", "1", "-W", "2", gw], capture_output=True, timeout=5)
            return r.returncode == 0
        except Exception:
            return None

    def lookup_answers(self) -> bool | None:
        for name in LOOKUP_NAMES:
            try:
                r = subprocess.run(["getent", "ahosts", name], capture_output=True, timeout=5)
                if r.returncode == 0 and r.stdout.strip():
                    return True
            except subprocess.TimeoutExpired:
                continue
            except Exception:
                return None
        return False

    def relay_up(self) -> bool | None:
        try:
            r = subprocess.run(["tailscale", "status", "--json"], capture_output=True, text=True, timeout=15)
            d = json.loads(r.stdout) if r.stdout.strip() else None
        except Exception:
            return None
        return relay_from_status(d)

    def busy(self) -> tuple[bool, str]:
        return busy_from(self._games_status(), port_listening(COMPANION_PORT), movie_peers(MEDIA_PORT))

    def _games_status(self) -> dict[str, Any] | None:
        try:
            with urllib.request.urlopen(GAMES_STATUS_URL, timeout=5) as r:
                d = json.load(r)
            return d if isinstance(d, dict) else None
        except Exception:
            return None

    def network_service(self) -> str:
        return find_network_service(self.iface)

    def link_bounce(self) -> bool:
        a = subprocess.run(["ip", "link", "set", self.iface, "down"], capture_output=True, timeout=15)
        b = subprocess.run(["ip", "link", "set", self.iface, "up"], capture_output=True, timeout=15)
        return a.returncode == 0 and b.returncode == 0

    def service_restart(self, unit: str) -> bool:
        return subprocess.run(["systemctl", "restart", unit], capture_output=True, timeout=60).returncode == 0

    def reboot(self) -> bool:
        return subprocess.run(["systemctl", "reboot"], capture_output=True, timeout=30).returncode == 0


def relay_from_status(d: Any) -> bool | None:
    if not isinstance(d, dict):
        return None
    if d.get("BackendState") != "Running":
        return False
    if not (d.get("Self") or {}).get("Online", False):
        return False
    for h in d.get("Health") or []:
        if any(w in str(h).lower() for w in RELAY_WORDS):
            return False
    return True


def _tcp_rows(port: int):
    for name in ("/proc/net/tcp", "/proc/net/tcp6"):
        try:
            lines = Path(name).read_text().splitlines()[1:]
        except OSError:
            continue
        for line in lines:
            f = line.split()
            if len(f) < 4:
                continue
            lip, lport = f[1].rsplit(":", 1)
            rip, _ = f[2].rsplit(":", 1)
            if int(lport, 16) == port:
                yield rip, f[3]


def is_loopback_hex(rip: str) -> bool:
    rip = rip.upper()
    if len(rip) == 8:
        return rip.endswith("7F")                                   # 127.x.x.x, little-endian
    return rip == "00000000000000000000000001000000" or (rip.startswith("0000000000000000FFFF0000") and rip.endswith("7F"))


def port_listening(port: int) -> bool:
    return any(st == "0A" for _, st in _tcp_rows(port))


def movie_peers(port: int) -> int:
    return sum(1 for rip, st in _tcp_rows(port) if st == "01" and not is_loopback_hex(rip))


def busy_from(status: dict[str, Any] | None, companion_listening: bool, movies: int) -> tuple[bool, str]:
    if movies > 0:
        return True, "a device is watching a movie from the hub"
    if status is None:
        if companion_listening:
            return True, "the companion is up but its games status could not be read, so a game is assumed"
        return False, "the companion is not running, so no game can be playing"
    if status.get("active") or status.get("paused"):
        return True, "a game is playing (or paused) on the hub"
    return False, "nobody is playing or watching"


def find_network_service(iface: str) -> str:
    def active(u: str) -> bool:
        try:
            return subprocess.run(["systemctl", "is-active", "--quiet", u], timeout=10).returncode == 0
        except Exception:
            return False
    if active("NetworkManager"):
        try:
            out = subprocess.run(["nmcli", "-t", "-f", "DEVICE,STATE", "device"], capture_output=True, text=True,
                                 timeout=10).stdout
            if any(l.startswith(iface + ":") and "unmanaged" not in l for l in out.splitlines()):
                return "NetworkManager"
        except Exception:
            return "NetworkManager"
    if active("systemd-networkd"):
        return "systemd-networkd"
    return "networking"


# ---- one run ----

def verdict(lookup: bool | None, relay: bool | None) -> str:
    if lookup is True and relay is not False:
        return "up"
    if lookup is not True and relay is not True:
        return "down" if (lookup is False or relay is False) else "doubtful"
    return "doubtful"


def yn(v: bool | None) -> str:
    return "yes" if v is True else "no" if v is False else "unknown"


def mins(s: float) -> float:
    return round(s / 60.0, 1)


def run_once(hub, state: dict[str, Any], act: bool) -> list[dict[str, Any]]:
    """Advance the state by one minute's look; return the rows to write (empty most minutes)."""
    now = hub.now()
    rows: list[dict[str, Any]] = []
    did = (lambda done, dry: done if act else dry)

    def row(event: str, words: str, **extra: Any) -> None:
        r = {"at_utc": iso(now), "event": event, "mode": "act" if act else "dry_run", "words": words,
             "router_answers": yn(router), "lookup_answers": yn(lookup), "relay_up": yn(relay)}
        if state.get("lost_since") is not None:
            r["minutes_lost"] = mins(now - state["lost_since"])
        r.update(extra)
        rows.append(r)

    lookup = hub.lookup_answers()
    relay = hub.relay_up()
    router = hub.router_answers()
    v = verdict(lookup, relay)

    boot = hub.boot_id()
    if state.get("boot_id") and boot and boot != state["boot_id"] and state.get("lost_since") is not None:
        state["ladder_from"] = now
        state["step"] = "none"
        state.pop("held", None)
        row("new_boot", "The hub has started again; the outside is still being watched. The steps begin again from "
                        "this start (a second restart waits for the 6-hour gap).")
    state["boot_id"] = boot or state.get("boot_id")

    if v == "up":
        if state.get("lost_since") is not None:
            row("outside_back", "The outside answers again after %.1f minutes." % mins(now - state["lost_since"]))
            for k in ("lost_since", "ladder_from", "step", "step_at", "held"):
                state.pop(k, None)
        state["last_verdict"] = v
        return rows

    if state.get("lost_since") is None:
        if v == "down":
            state["lost_since"] = now
            state["ladder_from"] = now
            state["step"] = "none"
            row("outside_lost", "The outside does not answer (name lookups and the overlay's relay). Watching; the "
                                "first step comes after 3 minutes.")
        elif state.get("last_verdict") != v:
            row("doubtful", "One sign of the outside fails and the other answers. Not counted as lost.")
        state["last_verdict"] = v
        return rows
    state["last_verdict"] = v

    lost_for = now - state["lost_since"]
    ladder_for = now - state.get("ladder_from", state["lost_since"])
    step = state.get("step", "none")

    def hold(why: str, words: str) -> None:
        if state.get("held") != why:
            state["held"] = why
            row("held", words, why=why)

    if in_nightly_window(now):
        hold("nightly_window", "The outside is still lost, but it is the hub's nightly window (03:45-05:30Z): "
                               "nothing is done until it ends.")
        return rows

    if step == "none" and ladder_for >= LOST_BEFORE_LINK_S:
        ok = hub.link_bounce() if act else True
        state["step"], state["step_at"] = "link", now
        state.pop("held", None)
        row("link_bounced", "Step one: %s%s. Two minutes to see."
            % (did("the network link taken down and up", "would have taken the network link down and up"),
               "" if ok else " (it reported a failure)"), ok=ok)
        return rows

    if step == "link" and now - state.get("step_at", now) >= LINK_SETTLE_S:
        unit = hub.network_service()
        ok = hub.service_restart(unit) if act else True
        state["step"], state["step_at"] = "service", now
        state.pop("held", None)
        row("service_restarted", "Step two: %s (%s)%s."
            % (did("the network service restarted", "would have restarted the network service"), unit,
               "" if ok else " (it reported a failure)"), ok=ok, service=unit)
        return rows

    if step == "service" and ladder_for >= LOST_BEFORE_REBOOT_S and lost_for >= LOST_BEFORE_REBOOT_S:
        last = state.get("last_reboot_at")
        if last is not None and now - last < REBOOT_GAP_S:
            hold("restart_gap", "The outside is still lost after %.0f minutes, but the hub already restarted itself "
                                "at %s; no second restart before %s." % (mins(lost_for), iso(last),
                                                                          iso(last + REBOOT_GAP_S)))
            return rows
        if near_catchup(now):
            hold("catchup_window", "The outside is still lost, but the daily catch-up (16:37Z) is within 30 minutes: "
                                   "the restart waits.")
            return rows
        busy, why = hub.busy()
        if busy:
            hold("busy", "The outside is still lost, but %s; the restart waits and looks again every minute." % why)
            return rows
        state["last_reboot_at"] = now
        state["step"], state["step_at"] = "reboot", now
        state.pop("held", None)
        row("restarting", "Step three: the outside lost for %.0f minutes and nobody playing or watching: %s."
            % (mins(lost_for), did("the hub restarts cleanly", "would have restarted the hub cleanly")))
        return rows
    return rows


def load_state(p: Path) -> dict[str, Any]:
    try:
        d = json.loads(p.read_text())
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def save_state(p: Path, state: dict[str, Any]) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(state, sort_keys=True))
    os.replace(tmp, p)


def write_rows(p: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    new = not p.exists()
    # O_NOFOLLOW: run as root into the repo owner's logs/, so a link planted at the log's name is refused, not followed
    fd = os.open(p, os.O_WRONLY | os.O_APPEND | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o644)
    with os.fdopen(fd, "a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    if new and os.geteuid() == 0:                       # run as root: leave the log the repo owner's, as logs/ is
        st = p.parent.stat()
        os.chown(p, st.st_uid, st.st_gid)


def main(argv: list[str] | None = None, hub=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--act", action="store_true", help="really take the steps (default: dry run)")
    ap.add_argument("--log", type=Path, default=DEFAULT_LOG)
    ap.add_argument("--state", type=Path, default=DEFAULT_STATE)
    ap.add_argument("--iface", default="eno1")
    ap.add_argument("--show", action="store_true", help="print the signs now; write nothing, do nothing")
    a = ap.parse_args(argv)
    hub = hub or RealHub(a.iface)
    if a.show:
        l, r, g = hub.lookup_answers(), hub.relay_up(), hub.router_answers()
        b = hub.busy()
        print(json.dumps({"lookup_answers": yn(l), "relay_up": yn(r), "router_answers": yn(g),
                          "verdict": verdict(l, r), "busy": b[0], "busy_words": b[1],
                          "nightly_window": in_nightly_window(hub.now()), "near_catchup": near_catchup(hub.now())}))
        return 0
    act = a.act or os.environ.get("HUB_SELFHEAL_ACT") == "1"
    one_minute(hub, a.state, a.log, act)
    return 0


def one_minute(hub, state_path: Path, log_path: Path, act: bool) -> list[dict[str, Any]]:
    """Load, look, save the state and the rows, and only then (acting) restart: the next boot must find both."""
    state = load_state(state_path)
    rows = run_once(hub, state, act)
    save_state(state_path, state)
    write_rows(log_path, rows)
    if act and any(r["event"] == "restarting" for r in rows):
        hub.reboot()
    return rows


if __name__ == "__main__":
    sys.exit(main())
