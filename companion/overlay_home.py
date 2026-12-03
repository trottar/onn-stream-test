"""B289: an overlay session that is at home starts like home. `PRIVYHUB_OVERLAY_HOME_START=1`, read only with the
umbrella (`PRIVYHUB_REMOTE=1`). **Absent (or any other value) = today**: nothing imports this module; every overlay
session is `remote-*` and starts at the floor, as before.

**At home**, from what the hub's own overlay client reports about the session's peer (the peer whose overlay
address is the session's client address), all of:
- `tailscale status --json`, that peer's `Online` true and `CurAddr` non-empty (a direct path; `Relay` and
  `PeerRelay` are not read further);
- `CurAddr`'s address private (RFC 1918 or IPv6 ULA) and inside a prefix of the hub's upstream interface (the
  interface of the hub's IPv4 default route: `ip -j route show default`, then `ip -j addr show dev <it>`);
- `tailscale ping --c 1 --timeout 1s <the client's overlay address>`: one pong, via that same endpoint (not
  `via DERP(...)`), in at most `RTT_BOUND_MS`.

**What the others read:** a relayed peer (`CurAddr` empty, or the pong via DERP) -> `relayed`; a roaming peer (a
public `CurAddr`, or one outside the upstream network, or a pong via another endpoint) -> `not_upstream` /
`endpoint_moved`; a slow pong -> `slow`; any failed read -> `unread`. Each of these is not at home: today.

**The bound:** the record holds no overlay ping time; its round trips are the app's control calls (an HTTP request
and answer), 32-53 ms p50 on the house's Wi-Fi on 12-02 and 65-100 ms away (the session table),
which include the hub's own answer time. The overlay's ping has no such part, so `RTT_BOUND_MS = 25` sits under every
remote session's control p50 in the table and far over a ping across one house network. The far end on the hub's
upstream network is the main test; the ping is the guard against a peer that only looks local.

Nothing here logs an address, an endpoint or a name: a reading keeps only booleans, the rtt in ms and the why.

**B305 (queue CO): the house one step beyond the Opal.** The hub sits behind the Opal; the house's network is the
Opal's own upstream. On 12-03 the onn on the house's Wi-Fi read `direct` true, `private` **false**, `upstream` false:
its far end, as the hub's overlay client sees it, was the house's public address (both reach out through the house's
router), so B289's one test (a private far end inside the hub's upstream network) could never hold. The far end now
counts as near (`near`, with `how`) when any of these holds, and the ping's bound holds as well:
- `upstream`: private and inside the hub's upstream network (B289's, unchanged);
- `same_public`: an IPv4 address that is one of the hub's own public endpoints (`Self.Addrs` in the same `tailscale
  status --json`): the peer reaches out through the same router as the hub — the house, from behind the Opal;
- `beyond_upstream`: private, outside the hub's upstream network, and the pong direct via it: a private address the
  hub reaches without a relay is on a network the hub can route to (the house's, through the Opal); a phone far away
  on its own private network is never reachable at its private address (its far end reads public, its own).
What each guard catches: a phone far away reads its own public address (not the hub's) or a relay -> not near; a far
peer that happens to share the hub's public address (a carrier's shared NAT) or reaches a private address over a
tunnel -> the round trip over `RTT_BOUND_MS` (`slow`). How the house's network was known: inferred from the hub's own
endpoints, not read from the Opal.
"""

from __future__ import annotations

import ipaddress
import json
import re
import shutil
import subprocess
import threading
import time
from typing import Any, Callable, Mapping

FLAG_ENV = "PRIVYHUB_OVERLAY_HOME_START"
CLASS_HOME = "overlay-home"
RTT_BOUND_MS = 25.0
CACHE_S = 30.0
READ_TIMEOUT_S = 3.0

Runner = Callable[[list[str]], tuple[int, str]]

_PONG = re.compile(r"pong from .*? via (?P<via>\S+) in (?P<ms>[0-9.]+)\s*ms")


def enabled(environ: Mapping[str, str]) -> bool:
    return (environ.get(FLAG_ENV) or "").strip() == "1"


def _run(argv: list[str]) -> tuple[int, str]:
    try:
        cp = subprocess.run(argv, capture_output=True, text=True, timeout=READ_TIMEOUT_S)
    except (OSError, subprocess.TimeoutExpired):
        return 1, ""
    return cp.returncode, cp.stdout


def _ip_of(endpoint: str) -> Any:
    """The address of `ip:port` or `[v6]:port`; None if not one."""
    s = str(endpoint or "").strip()
    try:
        if s.startswith("["):
            return ipaddress.ip_address(s[1:s.index("]")])
        if s.count(":") == 1:
            return ipaddress.ip_address(s.rsplit(":", 1)[0])
        return ipaddress.ip_address(s)
    except ValueError:
        return None


# RFC 1918's three blocks and IPv6's unique-local block, built from integers (no literal), as remote_ladder's.
PRIVATE_NETWORKS = (
    ipaddress.ip_network((0x0A000000, 8)),
    ipaddress.ip_network((0xAC100000, 12)),
    ipaddress.ip_network((0xC0A80000, 16)),
    ipaddress.ip_network((0xFC << 120, 7)),
)


# the shared address range of RFC 6598 (the overlay's own), built from integers: never a router's public address
_SHARED_RANGE = ipaddress.ip_network((0x64400000, 10))


def _public4(ip: Any) -> bool:
    """B305: an IPv4 address a router shows the world: not private, loopback, link-local, unspecified or the overlay's."""
    return (ip is not None and ip.version == 4 and not _private(ip) and not ip.is_loopback and not ip.is_link_local
            and not ip.is_unspecified and not ip.is_multicast and ip not in _SHARED_RANGE)


def _private(ip: Any) -> bool:
    if ip is None:
        return False
    return any(ip.version == n.version and ip in n for n in PRIVATE_NETWORKS)


class OverlayHome:
    def __init__(self, runner: Runner = _run, which: Callable[[str], str | None] = shutil.which,
                 clock: Callable[[], float] = time.monotonic) -> None:
        self._runner = runner
        self._which = which
        self._clock = clock
        self._lock = threading.Lock()
        self._cache: dict[str, tuple[float, dict[str, Any]]] = {}
        self.reads = 0

    # -- the pieces ---------------------------------------------------------------------------------------------------
    def _upstream_networks(self) -> list[Any]:
        ip = self._which("ip") or "ip"
        rc, out = self._runner([ip, "-j", "route", "show", "default"])
        routes = json.loads(out) if rc == 0 and out.strip() else []
        dev = next((r.get("dev") for r in routes if isinstance(r, dict) and r.get("dev")), None)
        if not dev:
            return []
        rc, out = self._runner([ip, "-j", "addr", "show", "dev", str(dev)])
        nets = []
        for link in (json.loads(out) if rc == 0 and out.strip() else []):
            for a in (link.get("addr_info") or []) if isinstance(link, dict) else []:
                try:
                    nets.append(ipaddress.ip_network(f"{a['local']}/{a['prefixlen']}", strict=False))
                except (KeyError, ValueError):
                    pass
        return nets

    def _peer(self, ts: str, client: Any, own_public: set | None = None) -> dict[str, Any] | None:
        rc, out = self._runner([ts, "status", "--json"])
        status = json.loads(out) if out.strip() else None
        if not isinstance(status, dict):
            return None
        # B305: the hub's own public IPv4 endpoints, from the same read (none read = the test cannot hold)
        me = status.get("Self") if isinstance(status.get("Self"), dict) else {}
        if own_public is not None:
            own_public.update(a for a in (_ip_of(x) for x in (me.get("Addrs") or [])) if _public4(a))
        for p in (status.get("Peer") or {}).values():
            if isinstance(p, dict) and any(_same(client, x) for x in (p.get("TailscaleIPs") or [])):
                return p
        return {}

    # -- the reading --------------------------------------------------------------------------------------------------
    def read(self, client_ip: Any) -> dict[str, Any]:
        """{at_home, why, rtt_ms, direct, private, upstream}; never raises; no address in it."""
        key = str(client_ip)
        now = self._clock()
        with self._lock:
            hit = self._cache.get(key)
            if hit is not None and now - hit[0] < CACHE_S:
                return dict(hit[1])
        out = self._read(client_ip)
        with self._lock:
            self._cache[key] = (now, out)
            self.reads += 1
        return dict(out)

    def _read(self, client_ip: Any) -> dict[str, Any]:
        res: dict[str, Any] = {"at_home": False, "why": "unread", "rtt_ms": None, "direct": None,
                               "private": None, "upstream": None, "same_public": None, "how": None}
        own_public: set = set()
        try:
            client = ipaddress.ip_address(str(client_ip).split("%", 1)[0])
            ts = self._which("tailscale")
            if not ts:
                return res
            peer = self._peer(ts, client, own_public)
            if peer is None:
                return res
            if not peer:
                res["why"] = "no_peer"
                return res
            if not peer.get("Online"):
                res["why"] = "offline"
                return res
            cur = str(peer.get("CurAddr") or "")
            res["direct"] = bool(cur)
            if not cur:
                res["why"] = "relayed"
                return res
            far = _ip_of(cur)
            res["private"] = _private(far)
            nets = self._upstream_networks()
            res["upstream"] = bool(far is not None and any(far.version == n.version and far in n for n in nets))
            res["same_public"] = bool(far is not None and far in own_public)
            if res["private"] and res["upstream"]:
                res["how"] = "upstream"
            elif res["same_public"]:
                res["how"] = "same_public"
            elif res["private"]:
                res["how"] = "beyond_upstream"      # held only if the pong below is direct via it and within the bound
            else:
                res["why"] = "not_upstream"
                return res
            rc, pong = self._runner([ts, "ping", "--c", "1", "--timeout", "1s", str(client)])
            m = _PONG.search(pong or "")
            if not m:
                res["why"] = "unread"
                return res
            res["rtt_ms"] = float(m.group("ms"))
            via = m.group("via")
            if via.startswith("DERP"):
                res["why"] = "relayed"
                return res
            if _ip_of(via) != far:
                res["why"] = "endpoint_moved"
                return res
            if res["rtt_ms"] > RTT_BOUND_MS:
                res["why"] = "slow"
                return res
            res["at_home"], res["why"] = True, "at_home"
            return res
        except Exception:
            res["why"] = "unread"
            return res

    def at_home(self, client_ip: Any) -> bool:
        return bool(self.read(client_ip).get("at_home"))

    def last_for(self, client_ip: Any) -> dict[str, Any] | None:
        """The cached reading for a client (no new read), for the home trial's why."""
        with self._lock:
            hit = self._cache.get(str(client_ip))
        return dict(hit[1]) if hit is not None else None


def _same(a: Any, b: Any) -> bool:
    try:
        return ipaddress.ip_address(str(b)) == a
    except ValueError:
        return False


SHARED: OverlayHome | None = None
_SHARED_LOCK = threading.Lock()


def shared_from_environ(environ: Mapping[str, str]) -> OverlayHome | None:
    """One reader per process, only with the flag."""
    global SHARED
    if not enabled(environ):
        return None
    with _SHARED_LOCK:
        if SHARED is None:
            SHARED = OverlayHome()
        return SHARED
