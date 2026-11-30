---
memory_schema: 1
as_of: 2026-11-30
status: DESIGN — B265 (queue CE), session B. The overlay built into the app, moved up by the user ("maybe we should push up the tailscale built into the app directly ... instead of two separate apps"). Designed, nothing built, nothing installed. For the user's go: the install list in §6
---

# The overlay built into the one app — design (B265)

## 1. Today, from the source
**The app's sockets** (`PrivyHub/app/src/main/java`), all to one host: the "companion host", or under
`identity_v2` the stored "Hub host" (`PrivyHubIdentity.effectiveHost`, `hub_host`, empty = today):

| socket | protocol | who dials | thread |
|---|---|---|---|
| control: start, stop, report, heartbeat, status, menus (`httpPost` in `NativeStreamActivity`, `TvStateSyncClient`, `TvEpgRepository`) | HTTP over TCP, the companion's control port | the app | worker threads |
| artwork / media (`VodRetryAndroid`, range server; identity header under `identity_v2`) | HTTP over TCP | the app | worker / player |
| video (`RtpH264Receiver`): RTP + FEC parity | UDP, a fixed local port, 2 MiB buffer | **the hub sends** to the address the start request came from | the receiver's own thread |
| audio (`NativeAudioReceiver`): Opus | UDP, a fixed local port, 64 KiB | **the hub sends** | its own receive + play threads |
| pad (`NativeControllerSender`): PHI1 up; PHF1 tags, keyframe datagrams | UDP, `connect`ed to the hub's controller port | the app; the hub answers to the source | the send loop; the tag reader |
| route probe (`UdpRoute`, identity) | a UDP `connect` that sends nothing | — | caller |

There is no discovery: no broadcast, multicast or NSD in the streaming code. The host is a setting.

**The hub tells the paths apart by the client's source address only.** `remote_ladder.routing_evidence_of`
(also `wan_adaptation.is_overlay_address`, `session_identity`): an address in the overlay's IPv4 range or its IPv6
prefix = overlay, anything else = the local network. That choice sets the ladder, the start rung, FEC by path
(`PRIVYHUB_FEC_SCHEME_LAN`), the WAN thresholds and the table's `path` (`lan` / `remote-direct` / relayed).
**A node inside the app changes nothing on the hub:** its packets arrive on the hub's own overlay interface from the
app node's overlay address, so the hub classifies it exactly as it does the system app today.

## 2. The design
- **The library:** the overlay's open-source Go client used as an embedded node (`tsnet`: "a fully self-contained
  Tailscale node inside your process using a userspace TCP/IP stack (gVisor)"; "No root privileges required").
  It is built for Android as one `.aar` (gomobile bind, the way `tailscale-android` builds its `libtailscale`) and
  goes into the one app on both device classes. It does not use the system's VPN slot (no `VpnService`), and there is
  no second app.
- **Each socket's way through it: a loopback forwarder, so today's Kotlin sockets stay as they are.** The node
  listens on its overlay address for the video and audio ports and hands each datagram to the app's own sockets on
  loopback (the hub still "sends to the start request's address", which is now the node's). The app's HTTP calls
  and the pad's `connect` go to a loopback port the node forwards to the hub's overlay address. The app changes only
  the host it dials (loopback), and only when the overlay is chosen.
- **The path, chosen per session and said in the report:** at start, the hub's control port on the local network,
  with a ~300 ms answer, = direct (today, byte for byte). Otherwise the in-app overlay is used. New report keys:
  `path` (`direct` / `overlay_in_app` / `overlay_system`, the last when the start went to an overlay address through
  the system app) and `path_why`.
- **The coordination server's address is a setting** (`overlay_control_url`; empty = the hosted one), passed to
  the node's `ControlURL`. A hub's own server later is only a new value here: the parked item needs no app change.
- **Pairing on a TV with a remote (no browser on the onn):** at home, on the direct path, the app asks the hub for a
  one-use pre-auth key and joins with it. With the hosted server, the hub needs an API credential to mint keys; that
  is the user's step in the admin console, stored on the hub, never in a record. With a hub's own server, the hub
  mints the key itself. Fallback: the node's sign-in URL shown on the TV as a QR code, approved from a phone.
- **Where the node's key is kept:** the node's state directory (`Dir`, default store `tailscaled.state`) in the
  app's private files (`files/overlay/`). It is excluded from backup, never logged, and removed with the app's data.
- **Beside the system's overlay app:** they are two nodes, each with its own key and its own overlay address. The
  in-app node's packets go to the hub's real endpoint, which is outside the overlay range, so the system app's VPN
  routes do not carry them. A start request typed to an overlay address still goes through the system app, as
  today, and is reported as `overlay_system`. Rule: the in-app node is used only when the "Hub host" is empty or a
  local name. Excluding PrivyHub in the system app's split tunnelling is not needed.

## 3. The costs (the record's numbers where it has them)
- **CPU on the onn:** the system overlay app took **44.7 % of one core** (mean and median, 13 of 13 samples), and the
  others' CPU went 103 % → 147 % (`evidence/ONN_HOME_PATH_2026-11-30.md`, part O, at 4000 kbps, `remote-direct`).
  The in-app node does the same WireGuard crypto and a userspace stack, plus one loopback hop per datagram.
  **Expect the same order (≈ 45 % of a core); not measured.** It is counted under the app's CPU, not "others".
- **Per packet:** ~820 RTP packets a second at the home rate (B256), plus FEC parity (0.16 of packets) and Opus
  audio. That is about 1,000 a second through gVisor, ChaCha20-Poly1305 and one loopback copy. Per-packet µs on the
  onn's cores are **not known**; step 1 measures them.
- **Added delay:** not in the record. The press table's `downlink` stage and B262's arrival histograms measure it.
- **Packet size:** RTP 1,200 bytes (`pkt_size=1200`) + UDP/IP 28 = 1,228 inner bytes, and FEC parity 23 + 1,200 +
  28 = 1,251. Both are under the overlay's MTU of 1,280 (the hub's log: `mtu=1280`), so there is no fragmentation and
  the FEC groups are unchanged (8 data + 1 parity, or 8+2). The outer packet adds 60 bytes (IPv4 + UDP + WireGuard
  32), so 1,288 on the air (+4.9 %).
- **The APK:** 9.8 MB today (`app-debug.apk`, 2026-11-30). The Go library for one ABI is **not known** on this hub;
  step 1 measures it (an ABI filter keeps it to the onn's and the tablet's).

## 4. The licences, from the libraries' own files (read 2026-11-30)
- `tailscale/tailscale`: BSD 3-Clause ("Copyright (c) 2020 Tailscale Inc & contributors."), with a `PATENTS` grant
  ("perpetual, worldwide, non-exclusive, no-charge, royalty-free" for that implementation; it ends on a patent suit).
- `tailscale/tailscale-android`: the BSD 3-Clause text ("Tailscale & AUTHORS"). `WireGuard/wireguard-go`: the MIT
  text. `juanfont/headscale` (the parked item): BSD 3-Clause ("Juan Font").
- **What we owe:** the notices and the disclaimer reproduced in the app (an "open-source licences" screen), and no
  use of their names to endorse the app.
- **Relays and the hosted server, not ours:** Tailscale's terms count the coordination server as "Hosted Software".
  Use is "solely for your own personal use or internal business purposes", and nothing may "cause performance
  degradation". The relay page has no bandwidth clause, calls the relays "a fallback option when a direct connection
  isn't possible", and documents self-hosted relays (`cmd/derper`) as "an advanced operation".
- **Open for the user:** whether a product shipped to other households may use the hosted server under a personal
  account. The terms read as personal or internal use. That is the case for the parked hub-own server.

## 5. The first step that proves it
- **One build behind a property:** `debug.privyhub.overlay_in_app=1`. Absent = today byte for byte: the library
  is not loaded, no forwarder runs, no report key. Set: the node starts at the stream's start if the direct probe
  fails.
- **Its sitting on the onn, at home, one save, parts in a drawn order:**
  - direct;
  - the system overlay app;
  - the in-app node (the system app off; the onn on the network the user names, said in the record).
- **Each part reads:** the user's one line, late frames, loss after FEC, unrecoverable groups, press to shown and
  `downlink`, B262's three histograms, the app's CPU and the others' CPU (`PRIVYHUB_ONN_SAMPLER=1`), and the
  report's `path`.
- **The rule before the data:** the in-app node is kept for the next step if its line is no worse than the system
  app's part, and the app's CPU plus the others' CPU is no more than the system app's part's total + 10 % of a core.
  Late frames and unrecoverable groups must be no worse than the system app's part beyond the spread between the
  other two parts. Not shown = the step stays behind its property.

## 6. The build — on the hub now, and what it would need (for the user's go; nothing installed)
- **On the hub (read only):**
  - OpenJDK 21 (21.0.12, build 1), the Gradle wrapper 9.5.0, AGP 9.3.2;
  - the Android SDK: platform android-37.0, build-tools 36.0.0, cmdline-tools, platform-tools;
  - the system overlay 1.104.5 (as the hub's own node). **No Go, no NDK, no gomobile.**
- **Would need installing:**
  1. a Go toolchain at the version the overlay's `go.mod` asks for;
  2. the Android NDK (through `sdkmanager`);
  3. `gomobile` / `gobind` (`go install`);
  4. the overlay's source at a pinned tag (a module download).
- **Disk:** 119 GB free. The `.aar` would be built outside the tree and pinned by hash, as the APKs are.
