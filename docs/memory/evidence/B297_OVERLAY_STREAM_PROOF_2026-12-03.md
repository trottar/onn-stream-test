---
memory_schema: 1
as_of: 2026-12-03
status: EVIDENCE — session B, queue CM (B297-B300), 01:01-02:3xZ, no user at the TV after the one hand step (the emulator's sign-in, approved on the user's phone). A whole stream ran through the in-app node in the hub's Android 14 emulator, from the app's own menu. Nothing adopted; nothing committed; nothing installed on the onn or the tablet; no device APK built
---

# B297-B300 — a whole stream through the in-app node, in the emulator (2026-12-03)

1. **Yes: whole streams ran through the in-app node in the emulator**, from the app's own menu (GAMES → SNES → a
   title → Launch → Start Fresh): pictures for 3 min 9 s under each value (final build), report
   `path: overlay_in_app`, `why` `measure` / `lan_silent`, `overlay_conn` direct; the game ended with "Don't Save" each time.
2. **Five starts and ends in a row, both values, on the final build** (`0cb05aaf…`): value `2` 01:53-02:04Z,
   value `1` 02:07-02:18Z, each one 3-minute and four 1-minute streams: **10 of 10 showed pictures, direct, 0 lost, ended**.
3. **Pictures not shown in 3 of 21 streams: the emulator's own decoder** (`c2.goldfish.h264.decoder`, which decodes on
   the hub through the emulator) took every frame and gave none — network clean (0 lost). Now a code: `decoder_no_output`.
4. **Lost 0, late 0, unrecoverable 0 a minute** in every stream; **press to shown 51 ms and 53 ms** (one press
   each); the hub's press log got presses 1-6. A new stream's presses went unlogged: a hub bug, fixed (not live).
5. **The hub's rows:** all 20 launches and stream starts of 01:42-02:07Z came from the emulator node's own
   overlay address (compared in memory, never written); the session token and box art audited `routing_evidence: overlay`.
6. **B297, 12-02's silent stream screen:** the menu handed the stream screen its loopback host; the gate read that
   as "not local", chose direct and **stopped the node and its forwarders**, so the start call met a closed port
   on the TV itself and never left it; box art on loopback 8000 was refused for the same reason. Fixed, with tests.
7. **The three SELinux denials** all come from one gap: our default route named the Tailscale app's tunnel (no gateway),
   so the node had no router fact (no port mapping). Fixed: a VPN is never the default route. `somaxconn` is harmless.
8. **B299:** a fresh node is relayed and the hub sees it direct **4 s after the first traffic**; every stream
   started direct. The sitting's one read: `python3 -I PrivyHub/overlay/node_read.py` a minute in.
9. **Builds:** library **`8c173f0e…`** (adds the node's own overlay address; built twice, the same hash;
   `overlay/AAR_PIN`); test APK (x86_64, emulator only) **`0cb05aaf…`**. B300: the sitting's task rewritten.
10. Tests: JVM `B288OverlayInAppTest` 28 (7 new) three runs; Go 16 three runs + `-race`; `b299_node_read` 5 and
    `b298_press_renumber` 3, three runs each; old suites once: the whole JVM suite (477, 0 failures), `b234_press_timing`,
    `b291_emulator_check`, `b286_build_tools`, `b294_abi_choice`, `b238_one_build`, `b251_frame_pace` — all OK.

---

## Rules kept
- Checked first: only `privyhub-companion`, `privyhub-diag` and the session-review timer active; **twenty-two**
  `PRIVYHUB_*` lines (read); `git status --short` clean but for the prompt files (HEAD `8ab2fb43`); nobody playing.
- No config, flag or drop-in of the live hub changed; no unit restarted; no sudo, no nft; the Opal untouched. **No adb
  to the onn or the tablet**: the emulator's own serial (`emulator-5580`) on its own adb server (port 5039) only.
  Nothing installed on the onn or the tablet; no device APK built.
- Titles and streams only to the emulator, only while nobody was playing (read before every launch:
  `emu.sh game-running` reads the games plugin and the source runner); every run watched the hub's audit for another
  device's stream and would have ended at once (none came). **No save written, no slot touched**: every game ended
  with "Don't Save" (no `.srm`, `.state` or `.sav` written in the run windows).
- The sign-in link said once, in one reply, nowhere else; the screen read from its structure in memory (no picture).
- **Pairing (needed, disclosed):** the hub refuses an unpaired device over the overlay (`legacy-overlay`), so the
  test copy was paired as **"PrivyHub emulator test"** (~01:12Z) through the app's own "Pair with hub…" and a code window
  opened on the hub's loopback. It stays in the hub's paired devices until removed (below, in the DONE file).
- Other devices seen: the user's tablet took a session token at 01:20:17Z (a status call; no stream).
- **Redact check: OK** on this record, the task, the new script and tests, the changed sources and the added lines of
  KNOWN_ISSUES and the status files: no address but loopback, the emulator's host alias and the documentation
  range in tests, and the Kotlin test's made-up addresses (checked in memory: none is a hub address, in a hub subnet,
  a gateway or an overlay address); no MAC, link, game id, client id, device serial or node name (the hub's node name is the product's
  own name, so that one is not searched). The emulator's own serial (`emulator-5580`) is named, as in CL.

## B297 — why the stream screen sent no start call (values 2 and 1), from the kept log and the source

The kept log (`~/onn_overlay_work2/app_log_redacted.txt`, 12-02 19:50-19:55 local) and the source agree:

| step | what happened | where |
|---|---|---|
| 1 | The menu opened the stream screen with `getCompanionHost()`. Under the property, with the node up, that is **loopback** (the forwarders), not the stored Hub host. | `MainActivity.openNativeGameStream` |
| 2 | The stream screen's gate asked `choose("127.0.0.1")`: loopback is not a local-looking host → **`direct`, `host_not_local`** | `OverlayGate.ensure` |
| 3 | On a non-in-app path the gate calls `setDirect()`: **the node and its loopback forwarders stopped** | `OverlayRuntime.setDirect` |
| 4 | The start POST went to loopback 8765, where nothing listened any more: **no start call left the TV** (the hub got none). The old catch put its error on the screen only, so the kept log has no line for it — the source and the hub's side say it | the start call's catch |
| 5 | The direct branch logged nothing; the catch showed the raw message; the stabilization screen waited at "Starting encoder" — the user's "It won't stabilize" | `NativeStreamActivity` |
| 6 | The menu's resume started the node again (19:54:31, 19:54:53: `state=ready conn=relayed`), so it looked up | the menu |

The same under value `1`: the menu's host is loopback whenever the node is up.

**Behind it, a second fault:** the session setup declared the device's own interface addresses as the overlay
host. On the onn that is the **Tailscale app's** tunnel address, so even with the start sent the hub would have sent
the media to the Tailscale app, not through the in-app node; in the emulator (no Tailscale app) the hub refused the
setup (`endpoint-class-mismatch`).

**The media forwarder's refused connections** (loopback 8000: the menu's box art, `ConnectException` ×18 at
19:54:12-13 and 19:54:36, and two box-art reads cut mid-way at 19:54:12.64, "unexpected end of stream") are step 3
again: the forwarders stopped with the node the moment the stream screen opened. Not a forwarder fault. After the fix, box art loads through it (129
requests from the emulator node's address class, all answered; `media_session` audited `overlay`).

**Fixed (ours), each with a test** (`B288OverlayInAppTest`, 28 tests, three runs; Go `TestOverlayAddressOnlyWhenRunning`):
- the menu passes the stored Hub host under the property (`effectiveHost(getStoredCompanionHost())`);
- the gate maps a loopback ask to the host the node is up for (`resolveStored`); none = code `loopback_host`;
- a node that was up and is stopped for another path says so in the log and drops the session token (`pathChanged`);
- the library gives the node's own overlay address (`OverlayAddress`, only while running); the session declares it
  and the pad's route uses it (`ownAddress`), so the hub sends the media through the in-app node;
- **never silent:** every gate decision is logged (`start path=… why=…`, `stream start path=… why=… conn=…`); the
  screen says what it waits for, with its bound ("Connecting to the hub through the private network (up to 45 s)…";
  the sign-in's own minutes not counted), then fails with **`gate_timeout`**; a start call not sent or not answered
  is a code on the screen, in the log (`stream start failed code=…`) and in the next report (`overlay_fail`):
  `start_not_sent`, `start_no_answer`, `start_no_name`, `start_bad_answer`, `start_refused`, `start_cut_off`,
  `start_failed`; no address on the screen;
- under the property, the stabilization give-up is a code too: **`decoder_no_output`** (the decoder took frames and
  showed none), `stuck_<phase>`, or `not_stable`. Not yet seen live: no stall came on the final build (below).

## The three SELinux denials (the onn, 12-02) — what they still cost

`/proc/net/route` read and a netlink route bind at 19:51:26 (the bind again at the restart, 19:54:32), `somaxconn`
at 19:51:26. One chain: our `defaultRoute()` named **the active network**, which on the onn was the Tailscale app's
VPN (no gateway). The node's monitor, given no gateway, falls back to reading the route table (denied), then netlink
(denied). **Cost:** no router address, so no port mapping (UPnP / NAT-PMP / PCP) and no gateway for its link checks:
fewer ways to a direct path. `somaxconn` is Go's listen-backlog read: it falls back to a default, harmless. (The
fourth denial in the log, a thermal read at 19:54:12, is the app's own thermal reader, not the node.)
**Fixed:** `pickDefaultRoute` never picks a VPN — the active network with a gateway, else one with the Internet and a
gateway (test `theDefaultRouteIsNeverTheTailscaleAppsTunnel`). The emulator logs `route given=true gateway=true`
and no denial. Not run on the onn yet.

## B298 — the proof, in the emulator

All from the app's own menu, driven on the emulator's screen (its structure, no picture), with a virtual pad.
Values: `2` = the in-app node always (`why=measure`); `1` = the hub's local address silent (a made-up Hub host the
emulator cannot reach, the hub's node name by `debug.privyhub.overlay_hub`): `why=lan_silent`. (With value `1` and
the hub's real name, the emulator reaches the hub directly through the hub machine's own network — `lan_answered`,
direct: the plain case does not run the node there, rightly.)

| set | build | streams | pictures shown | lost / late / unrecoverable | conn at start → end |
|---|---|---|---|---|---|
| value 2, first | mid-CM | 01:18-01:35Z: 1 × 3 min 24 s, 1 × 3 min 19 s, 4 × 79 s | 5 of 6 (12,162 of 12,192 in the 3-minute one) | 0 / 0 / 0 | direct |
| value 1, first | `94ed600e…` | 01:40-01:51Z: 1 × 3 min 7 s, 4 × 66-69 s | 3 of 5 (11,213 of 11,235 in the 3-minute one) | 0 / 0 / 0 | direct → direct |
| **value 2, final** | **`0cb05aaf…`** | 01:53-02:04Z: 1 × 3 min 9 s, 4 × 69 s | **5 of 5** (11,296 of 11,317; 4,083-4,092 of ~4,115) | 0 / 0 / 0 | direct → direct |
| **value 1, final** | **`0cb05aaf…`** | 02:07-02:18Z: 1 × 3 min 9 s, 4 × 67-69 s | **5 of 5** (11,294 of 11,317; 4,007-4,098 of ~4,120) | 0 / 0 / 0 | direct → direct |

- **Every stream started and ended:** the start answered in about 4 s from the tap, the game ended each time
  (`active` false within the minute), the report written, `path: overlay_in_app` with its `why`.
- **The 3 streams with no pictures** (01:26, 01:45, 01:48Z): the transport was clean (frames 3,928-11,937 received,
  0 lost, ~60 fps in), the decoder queue full (in flight 13-15), output 0-3 frames, output gap 65-198 s; the
  emulator's log shows the decoder created and fed, no error, no output. That is the emulator's decoder, which
  hands the work to the hub; the onn uses its own hardware decoder. The screen said "Stability timeout — game
  remains paused" at 15 s; now also a code (`decoder_no_output`). The sitting's first 60-second stream reads
  frames shown, so an onn-side stall would stop it before any part.
- **Pad:** the controller channel carried in every stream (packets 31-95 thousand sent, 0 send errors, one player
  joined). **The hub's input log** (`logs/games/press_timing.jsonl`, one row per press it applied and timed):
  presses 1-4 at 01:20:16-18Z (value 2) and 5-6 at 01:50:42Z (value 1). **Why only those:** the app numbers its
  presses from 1 in every stream and the hub kept every number it had seen for as long as it ran, so a new stream's
  presses 1..n read as already applied and were not logged; only numbers above the night's highest were. **Fixed**
  in `companion/press_timing.py` (a number seen again after another = a new numbering; test `b298_press_renumber`,
  which fails on the old code). **Not live**: it reaches the hub at the next companion restart (none tonight).
- **Press to shown:** 51 ms (value 2, `downlink` 2.3 ms) and 53 ms (value 1) — one press each, so p50 = p95.
- **`overlay_conn`:** direct at every stream's start and end. What the emulator's network makes of it: the emulator
  is behind its own NAT on the hub, so "direct" is the node's UDP to the hub's address through that NAT — the
  easiest case there is; the onn on the house's Wi-Fi is a real second machine.

## B299 — relayed and direct

- **Why the onn's node was relayed (12-02):** (1) no gateway fact (above), so no port mapping; (2) the bug restarted
  the node three times in four minutes, and each restart begins its path search again; (3) almost no traffic after
  `ready`: the stream never started, and the node looks for a direct path when traffic flows. Which one weighed most
  is not known from the log.
- **What an embedded node needs to go direct:** its own UDP to the hub and back (it has it: a userspace node in the
  app's process; the Tailscale app's tunnel carries only overlay addresses, and the hub advertises no routes, so
  the node's own packets go out on Wi-Fi); Android's interfaces and **the real default route with its gateway**
  (now so); **to stay up** (now so); and **traffic** to the hub, then seconds.
- **What the emulator shows:** a fresh node reports `ready conn=relayed`; the hub's view of it turned **direct 4 s
  after the menu's first traffic** (01:52:35 → 01:52:39Z) and stayed direct; every stream started direct.
- **What the app does and says while relayed:** the stream starts anyway (a relay is slower, not broken); the TV shows
  one line, "Connected through a relay, not directly: the picture may lag until a direct path is found."; the log
  has `stream start … conn=relayed`; the report keeps `overlay_conn_start` and `overlay_conn` (end).
- **The one read for the sitting** (on the hub, a minute into the stream, read only, nothing identifying printed):
  `python3 -I PrivyHub/overlay/node_read.py` → "app node (signed in …): online, direct, N KB/s from the hub";
  exit 0 direct, 3 relayed, 4 no path yet, 5 no app node online, 2 unread. Live tonight: "online, direct, 700 KB/s".

## Builds
- Library `8c173f0e15aac3389a5f5f107e915283c50ad5c319125444837f49b121b9c3f2` (`overlay/AAR_PIN`; built twice, the same hash).
- Test APK (x86_64, the emulator only) `0cb05aaf4cf50494ee22fb4cdeb3840c5b7aa6640b948778248627bdf7398083`,
  19,566,070 bytes (an incremental build, so not a size to compare; the onn's is built by session A from the commit).

## Not done
- Nothing on the onn: the fixes for 12-02 (the stream screen, the route, the declared address) are unrun on 32-bit ARM.
- `decoder_no_output` not seen live (no stall on the final build); the press-log fix not live (no restart).
- The emulator's decoder stalls: not chased (the emulator's, not the onn's).
