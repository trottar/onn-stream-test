1. **Missed router pings, this run beside runs 1 / 2 / 3:** stage 0 nothing **0** (0 / 0 / 0); stage 1 the emulator and the app **0** (0 / 0 / 0); stage 2 the game **98 in 8 min 19 s of play, from 5 min 24 s in** (34 / 53 / 62 in the game); **then the LOSS inside the game itself** — the first time it came before any movie. Stages 3 and 4 not run (a loss). After the emulator's end: 2 single misses (10:44:49Z; 10:56:09Z during the teardown).
2. **The loss:** the router missed from 10:39:58Z (05:39:58 local) on and off, longest 14 s (10:41:18-31Z); lookups failed (8.0 s) from 10:41:25Z and without a break from **10:42:31Z (05:42:31)**; the probe called it at **10:42:52Z (05:42:52)** ("lookups failing 20 s") and ended the emulator (10:42:52.5-53.5Z); the router answered at **10:42:53Z (05:42:53)**, lookups 7.0 s at 10:42:54Z, 1.0 s to 10:43:05Z, normal (24 ms) at 10:43:09Z (05:43:09). Again in the same second as the emulator's end: whether it would have come back by itself cannot be told.
3. **The card:** **no link change this run** (carrier changes 10 at the start and the end; flow control read on); **rx_missed 0 throughout**; **rx_errors 86 → 87 between 10:39:32 and 10:39:42Z — 16-26 s before the first miss** — then 87 → 98 from 10:43:33 to 10:46:53Z (after the emulator's end, while the card carried ~8 Mbit/s out, below) and 98 → 102 by 10:53Z with the card nearly idle.
4. **WHAT OWNS THE ~1,000 PUBLIC TCP CONNECTIONS: `expressvpn-service` (root's ExpressVPN daemon; readable without sudo by its unit, not its name).** In about 2 s it opens ~1,000 outbound connections (seen: 39-46 connecting and 41-47 closing at a time) and closes them; what stays for 60 s is ~950-1,040 sockets in TIME-WAIT (the kernel's, no process). **Three bursts, about every 11 minutes, each lasting ~60 s:** first at **10:32:02-07Z** (957, gone by 10:33:12Z — the 1-s watcher was not on yet, owner by shape, size and spacing only), **10:43:05-06Z** (to 1,072; gone by 10:44:09Z; owner seen), **10:54:03-05Z** (to 976; gone by 10:55:08Z; owner seen). **Each burst crosses the card to the router: ~3,950 packets out and ~2,040 in within 5 s** (10:32:02-07Z, 10:54:02-07Z; at 10:43:02-07Z on top of the relay stream) — about 1,000 new connections through the router in ~2 s. Nothing of mine, the guard's, the emulator's or the companion's started or stopped at those seconds; the third came with the emulator gone and no trouble. Otherwise the count is 20-46: this session's own programs (`2.1.334` 9-23, `claude` 1-4, `claude-desktop` 1), `tailscaled` 4-9, the emulator's `netsimd` 2, ExpressVPN 1.
5. **Before, with or after?** The hub's first trouble (rx_errors +1 at 10:39:32-42Z, first miss 10:39:58Z) came **7.5 min after the first burst and 3 min before the second, with 27 public connections open** — not with a burst. The second burst came 12 s after the router answered again (10:42:53Z). During the trouble the count rose only to 83-133 (10:41:17-10:42:57Z), and those were effects: the emulator's `netsimd` trying to connect (27-54 at once), the overlay tool `tailscale` (most likely the companion's own netcheck, 24-28 connecting), `tailscaled` reconnecting (27), and closing sockets left behind with no readable owner.
6. **For your router log, the exact seconds** (UTC, local = UTC−5): misses 10:39:58 (05:39:58) to 10:42:52 (05:42:52), every one in the list below; the loss 10:42:31Z (05:42:31) to 10:42:53Z (05:42:53), the router silent at its tail 10:42:38-46Z (05:42:38-46); the ExpressVPN bursts 10:32:02-07Z, 10:43:05-07Z, 10:54:03-06Z (05:32:02-07, 05:43:05-07, 05:54:03-06 local).
7. **New, the hub after the emulator vanished:** the hub kept the emulator's game running paused and kept streaming it into the overlay (~4,840 packets per 5 s, still at 10:55Z); with the node gone relayed, `tailscaled` carried it out over the card at ~8 Mbit/s for two minutes (10:42:57-10:45:0xZ). The hub wrote its own saves: a slot-9 state and picture at 10:42:52Z and slot 0 (`.state`), a `.recovery` and the recovery index at 10:44:53Z. Slots 1-3, the index, PS2 slot 8 and your copies: unchanged. The games STOP call (10:48:07Z) answered 200 but the game still reads active and paused.

---
memory_schema: 1
as_of: 2026-12-07
status: EVIDENCE — session A, under _cowork_prompt.txt (the network trigger replay to MEASURE; the hub card's flow control back ON, the router's own watcher started by the user). Not a proof. The read line came at 10:23:56Z (05:23:56 local), outside the one closed time (16:30-16:45Z); limit 45 minutes (to 11:08:56Z). `/usr/sbin/ethtool -a eno1` read before anything: Autonegotiate on, RX on, TX on, RX negotiated on, TX negotiated on. On HEAD 3558564e; `git status --short` showed `_cowork_prompt.txt` and my uncommitted NETWORK_TRIGGER_2 and _3 records. No real device played or watched at the first read (no game, no movie source, the two other peers idle) or during the run. Stages 0-2 ran; the loss came in stage 2; stages 3 and 4 not run. No sudo, no nft, the router untouched and not logged into, no adb to any real device, nothing installed on one, no build (the test build was there), no source file edited, nothing reverted, stashed, reset, checked out or committed.
---

Times are UTC (the hub's clock) with the hub's local time (Eastern, UTC−5) beside them. Addresses are named by kind only. "peer3" is the overlay's label for the emulator's own node; the two other online peers (class android) were idle and relayed throughout.

## How the run was watched

- **The guard** (`tools/proof_guard.py`): `start --limit-min 43` at 10:25:12Z (the companion's lines before: 27), `watch` under `setsid`. Registered: the probe, the side sampler, the 15-s connection counter, the 1-s connection watcher (from 10:34:02Z), the logcat capture, the emulator, the emulator's device name. My mistake, fixed at once: the first three registrations named the `setsid` wrappers' pids (already gone); I re-registered the real pids and removed the three stale entries from the guard's state file at 10:25:3xZ so it could never act on a reused pid. Beaten at every step and through its own `wait`. Ended by my `end`; its watch wrote "the proof ended itself; the guard changed nothing" at 10:56:42Z. It never fired. The companion's lines after: 27.
- **The probe**: last run's, one line a second from 10:25:12Z to 10:56:21Z, now with the hub's local time on every line. Its dead-man ended the emulator by itself at the loss.
- **The side sampler**: last run's, every 5 s, with local time added.
- **New, the connection counter**: every 15 s from 10:25:12Z, the hub's TCP sockets to public addresses by process name and state (established, closing, waiting), and which process names started or stopped since the last read. Sockets of root's services cannot be named without sudo; they are given by their systemd unit (which `ss` shows without sudo). TIME-WAIT sockets have no process (the kernel holds them 60 s after a close).
- **New, the 1-s connection watcher** (from 10:33:55Z, added after the first burst): the same count each second, a line when it moves by 20 or more and once a minute; TIME-WAIT sockets tied to "inbound to a hub listener" or "outbound" by their local side. All three bursts' TIME-WAIT sockets were outbound.

## The stages

| stage | from - to Z (local) | what ran | router misses (runs 1 / 2 / 3) | longest run | lookups over 1 s / failed | relay down | the card: rx_errors / rx_missed / link | public TCP (15-s counter) | the emulator's path |
|---|---|---|---|---|---|---|---|---|---|
| 0 nothing | 10:25:22-10:29:36 (05:25:22-05:29:36) | the probe, the samplers | 0 (0 / 0 / 0) | — | 0 / 0 | 0 | 86 / 0 / steady | 30-46 | — |
| 1 the emulator and the app | 10:29:36-10:34:08 (05:29:36-05:34:08) | booted (11 s), the app read "Companion unavailable", one REFRESH (10:30:22Z) and the menu; 3 min on it | 0 (0 / 0 / 0) | — | 0 / 0 | 0 | 86 / 0 / steady | 21-35; **979 at 10:32:12-10:32:57Z (the first burst)** | direct → the hub's own (LAN) |
| 2 the game | 10:34:08-10:42:53 (05:34:08-05:42:53) | the same SNES game (same id), Start Fresh 10:34:33.9Z; **the loss at 8 min 19 s of play**; the emulator ended by the probe 10:42:52.5-53.5Z; no SAVE, no END (the emulator was gone) | **98** (34 / 53 / 62) | 14 s (10:41:18-31Z), then 9 s (10:42:38-46Z) | 15 / 6 (8.0 s) | 0 | 86 → 87 / 0 / steady | 22-33 until 10:41:12Z; 52-133 in the trouble | direct → the hub's own (LAN), to the end |
| after | 10:42:53-10:56:22 (05:42:53-05:56:22) | no emulator; the hub's game left paused; the watchers on to see whether the burst repeats | 2 (10:44:49Z; 10:56:09Z in the teardown) | 1 s | 4 / 0 (7.0 s, then 1.0 s ×3, all by 10:43:05Z) | 0 | 87 → 102 / 0 / steady | 20-29; **1,072 at 10:43:06Z and 976 at 10:54:04Z (bursts 2 and 3)** | relayed, then gone |

- **Every missed ping, UTC (local):** 10:39:58Z (05:39:58), 10:40:02 (05:40:02), 10:40:06 (05:40:06), 10:40:08 (05:40:08), 10:40:11 (05:40:11), 10:40:17-18 (05:40:17-18), 10:40:21 (05:40:21), 10:40:23-25 (05:40:23-25), 10:40:29 (05:40:29), 10:40:31-33 (05:40:31-33), 10:40:37 (05:40:37), 10:40:40-42 (05:40:40-42), 10:40:45 (05:40:45), 10:40:47 (05:40:47), 10:40:50-54 (05:40:50-54), 10:40:56-58 (05:40:56-58), 10:41:00-01 (05:41:00-01), 10:41:04 (05:41:04), 10:41:06 (05:41:06), 10:41:08 (05:41:08), 10:41:11-13 (05:41:11-13), **10:41:18-31 (05:41:18-31, 14 s)**, 10:41:33-34 (05:41:33-34), 10:41:37 (05:41:37), 10:41:40-41 (05:41:40-41), 10:41:44-46 (05:41:44-46), 10:41:50-51 (05:41:50-51), 10:41:54 (05:41:54), 10:41:56 (05:41:56), 10:41:59-42:01 (05:41:59-42:01), 10:42:04-05 (05:42:04-05), 10:42:07 (05:42:07), 10:42:09-10 (05:42:09-10), 10:42:12 (05:42:12), 10:42:14 (05:42:14), 10:42:16-18 (05:42:16-18), 10:42:21-25 (05:42:21-25), 10:42:27-28 (05:42:27-28), 10:42:32-33 (05:42:32-33), 10:42:35 (05:42:35), **10:42:38-46 (05:42:38-46, 9 s)**, 10:42:49 (05:42:49), 10:42:51-52 (05:42:51-52) | after: 10:44:49 (05:44:49), 10:56:09 (05:56:09).
- **Lookups over 1 s or failed:** 10:41:13Z 1.3 s; **failed 8.0 s at 10:41:25, 10:41:33, 10:42:16, 10:42:31, 10:42:38, 10:42:46Z**; 3.0-5.7 s at 10:41:37, :41, :48, :56, 10:42:07, :22Z; 1.0-1.2 s at 10:41:50, 10:41:59Z; after: 7.0 s 10:42:54Z, 1.0 s 10:42:55, 10:43:00, 10:43:05Z; 24 ms from 10:43:09Z.

## At the loss (the probe's rows)

- 10:42:52.483Z (05:42:52) LOSS called: "lookups failing 20 s", began 10:42:31.432Z (05:42:31), stage 2 (the game).
- The peers then: peer3 (the emulator's node) active, **direct, to the hub's own LAN address**; the two others idle, relayed. The overlay running, online, the relay up, no health words.
- Running then (top of the CPU list): the emulator's qemu (196 %), the hub's two game `ffmpeg`s (25 %, 0.9 %), the emulator's `netsimd` (16 %), the game's `AppRun` (9 %), python3 (the probe and samplers; the companion 2.3 %), this session's `2.1.334` (1.4 %), `tailscaled` (0.8 %).
- 10:42:52.5-10:42:53.5Z: the emulator ended the guard's way (`emu kill` rc 0, the process gone in 1.0 s).
- The returns: **the router at 10:42:53Z (05:42:53)**, the relay never read down, lookups at 10:42:54Z (7.0 s), normal at 10:43:09Z.
- The self-heal watcher wrote one row during the run: **10:41:46Z (05:41:46) "doubtful" — router no, lookups no, relay yes** ("One sign of the outside fails and the other answers. Not counted as lost.", mode dry_run). The file had 7 rows before and 8 after.

## The public TCP connections (the 15-s counter; a line where the count moved by 15 or more, or a named process started or stopped)

Kernel threads and my own short commands (ping, ss, ps, curl, the overlay's status read) are left out of "started/stopped". "root:<unit>" = a root service's socket, named by its unit (no sudo). "time-wait" = closed sockets the kernel holds 60 s, no process.

| time Z (local) | stage | total | time-wait | the rest, by owner (3 or more) | started / stopped since the last read |
|---|---|---|---|---|---|
| 10:25:12 (05:25:12) | 0 | 46 | 10 | `2.1.334` 23, root:tailscaled 6, `claude` 4 | — |
| 10:29:42 (05:29:42) | 1 | 34 | 4 | `2.1.334` 19, root:tailscaled 6, `claude` 3 | started: the emulator (`qemu-system-x86`, `netsimd`, `crashpad_handler`) |
| **10:32:12 (05:32:12)** | 1 | **979** | **957** | `2.1.334` 12, root:tailscaled 5 | — (nothing named started or stopped) |
| 10:33:12 (05:33:12) | 1 | 21 | 0 | `2.1.334` 11, root:tailscaled 5 | — |
| 10:34:42 (05:34:42) | 2 | 33 | 8 | `2.1.334` 15, root:tailscaled 5 | started: the hub's game (`AppRun`, `RetroArch-Linux`, 2 `ffmpeg`, `xfconfd`) |
| 10:39:42 (05:39:42) | 2 | 27 | 4 | `2.1.334` 12, root:tailscaled 5 | stopped: `xfconfd` |
| 10:41:27 (05:41:27) | 2 | 83 | 32 | root:session-35.scope 13 (closing), `netsimd` 11, `2.1.334` 10, root:tailscaled 6, root:privyhub-companion 4 (closing) | — |
| 10:41:42 (05:41:42) | 2 | 121 | 48 | `tailscale` 27 (connecting), `2.1.334` 10, root:tailscaled 8, `netsimd` 7, root:? 7 (closing) | — |
| 10:41:57 (05:41:57) | 2 | 103 | 61 | `2.1.334` 10, root:tailscaled 7, root:? 7 | started: root `python3` + `ping` (the self-heal watcher's check) |
| 10:42:42 (05:42:42) | 2 | 98 | 36 | `netsimd` 30 (connecting), `2.1.334` 9, root:tailscaled 9 | — |
| 10:42:57 (05:42:57) | 2 | 127 | 94 | root:tailscaled 9, `2.1.334` 10, root:session-35.scope 5 | stopped: the emulator (ended by the probe) |
| **10:43:12 (05:43:12)** | 2 | **1,069** | **1,040** | `2.1.334` 11, root:tailscaled 6 | — |
| 10:43:57 (05:43:57) | 2 | 982 | 956 | `2.1.334` 13, root:tailscaled 6 | — |
| 10:44:12 (05:44:12) | 2 | 26 | 0 | `2.1.334` 14, root:tailscaled 5 | — |
| **10:54:12 (05:54:12)** | after | **976** | **958** | `2.1.334` 10, root:tailscaled 5 | — |
| 10:55:12 (05:55:12) | after | 22 | 4 | `2.1.334` 10, root:tailscaled 5 | — |

**The 1-s watcher at the two bursts it saw (owner by state):**

| time Z (local) | total | outbound time-wait | root:expressvpn-service connecting / closing | the rest |
|---|---|---|---|---|
| 10:43:06 (05:43:06) | 536 | 412 | 46 / 47 | `2.1.334` 11, root:tailscaled 5, 8 closing |
| 10:43:07 (05:43:07) | 957 | 885 | 20 / 21 | the same |
| 10:43:08 (05:43:08) | 1,072 | 1,041 | 0 / 0 | the same |
| 10:44:07 (05:44:07) | 514 | 488 | — | — |
| 10:44:09 (05:44:09) | 26 | 0 | (1 established) | — |
| 10:54:04 (05:54:04) | 237 | 140 | 39 / 41 | `2.1.334` 9, root:tailscaled 5 |
| 10:54:05 (05:54:05) | 638 | 530 | 43 / 47 | the same |
| 10:54:06 (05:54:06) | 973 | 946 | 5 / 5 | the same |
| 10:55:06 (05:55:06) | 72 | 54 | — | — |
| 10:55:08 (05:55:08) | 22 | 4 | — | — |

- Outside the bursts ExpressVPN held 1 established connection. Its bursts are every ~11 minutes (10:32:02-07, 10:43:05-07, 10:54:03-06Z); runs 1-3 saw ~960-980 in their 5-s samples "for some twelve minutes" — this run's bursts lasted ~60 s each, so whatever it did then, it did not do the same this morning.
- `2.1.334`, `claude` and `claude-desktop` are this session's programs (Claude Code and the desktop app); the 15-s counter shows them steady (9-23) all run.

## The side sampler (every 5 s) around the first trouble, the loss and after

| time Z (local) | card out / in packets (kB out / in) | card rx_errors | overlay out / in packets | loopback packets / UDP in | public TCP |
|---|---|---|---|---|---|
| 10:39:22 (05:39:22) | +142 / +129 (32 / 27) | 86 | +4711 / +1667 | +23927 / +12443 | 23 |
| 10:39:32 (05:39:32) | +60 / +55 (7 / 6) | 86 | +4612 / +1666 | +23500 / +12280 | 22 |
| 10:39:42 (05:39:42) | +325 / +308 (53 / 64) | **87** | +4542 / +1696 | +23234 / +12282 | 27 |
| 10:39:57 (05:39:57) | +120 / +100 (14 / 9) | 87 | +4799 / +1760 | +24304 / +12656 | 28 |
| 10:40:02 (05:40:02) | +62 / +47 (5 / 5) | 87 | +4607 / +1623 | +23390 / +12156 | 28 |
| 10:40:27 (05:40:27) | +542 / +394 (90 / 171) | 87 | +4687 / +1656 | +23791 / +12415 | 31 |
| 10:41:17 (05:41:17) | +358 / +63 (39 / 15) | 87 | +4924 / +1696 | +24842 / +12966 | 52 |
| 10:41:22 (05:41:22) | +515 / +113 (77 / 48) | 87 | +5021 / +1725 | +25999 / +13167 | 85 |
| 10:41:32 (05:41:32) | +695 / +185 (109 / 97) | 87 | +5147 / +1699 | +25562 / +13367 | 133 |
| 10:41:52 (05:41:52) | +247 / +35 (25 / 4) | 87 | +4934 / +1618 | +24473 / +12736 | 99 |
| 10:42:32 (05:42:32) | +248 / +99 (56 / 16) | 87 | +5085 / +1685 | +25010 / +13082 | 82 |
| 10:42:42 (05:42:42) | +169 / +43 (15 / 5) | 87 | +4912 / +1677 | +24837 / +12837 | 98 |
| 10:42:47 (05:42:47) | +537 / +209 (96 / 32) | 87 | +4912 / +1686 | +25237 / +12844 | 128 |
| 10:42:52 (05:42:52) | +165 / +111 (22 / 12) | 87 | +4936 / +1527 | +23636 / +12055 | 128 |
| 10:42:57 (05:42:57) | +892 / +411 (998 / 33) | 87 | +4817 / +5 | +12897 / +3256 | 127 |
| 10:43:02 (05:43:02) | +4666 / +1693 (5049 / 114) | 87 | +4839 / +2 | +4309 / +3257 | 116 |
| 10:43:07 (05:43:07) | +8313 / +3743 (5365 / 297) | 87 | +4862 / +12 | +3281 / +3277 | 1072 |
| 10:43:37 (05:43:37) | +4142 / +1648 (5030 / 108) | **90** | +4839 / +2 | +3275 / +3253 | 1050 |
| 10:45:02 (05:45:02) | +3732 / +1441 (4412 / 97) | 97 | +4839 / +4 | +3248 / +3250 | 29 |
| 10:47:02 (05:47:02) | +54 / +51 (11 / 5) | 98 | +4853 / +2 | +3264 / +3264 | 21 |
| 10:53:02 (05:53:02) | +87 / +72 (18 / 12) | 101 | +4859 / +4 | +3270 / +3280 | 20 |
| 10:55:02 (05:55:02) | +52 / +47 (5 / 5) | 102 | +4843 / +2 | +3256 / +3256 | 979 |

- **The game's stream** (≈4,700 out / 1,650 in on the overlay per 5 s, all inside the hub while the emulator's node was direct) did not change at the first miss nor through the trouble; the card's own traffic stayed small (40-700 packets per 5 s). The card did receive less than it sent from 10:41:17Z (e.g. 247 out / 35 in), the shape of the earlier losses.
- **After the emulator's end** the overlay kept sending ~4,840 packets per 5 s (the hub's paused game, still at 10:55Z); from 10:42:57 to about 10:45:0xZ that went out over the card through the relay (~5 MB per 5 s); rx_errors rose 87 → 97 in those two minutes.

## The probe's table, per stage

The card column is the card's packets sent / received in the 10 s before the line and the card's own `rx_errors` / `rx_missed` (running totals). A line per minute; a line per 10 s in any minute where something moved.


### Stage 0 (10:25:22Z-10:29:36Z, 05:25:22-05:29:36 local)

| time Z (local) | router fails / max ms | lookups failed of read / max ms | relay | overlay peers active or direct (last read) | card tx/rx pkts in the 10 s before; rx_errors / rx_missed | load, avail MB |
|---|---|---|---|---|---|---|
| 10:25 (05:25) | 0 / 5 | 0 of 8 / 23 | up | (none active) | +371/+320; card rx_err 86 miss 0 | 0.10, 12175 |
| 10:26 (05:26) | 0 / 5 | 0 of 21 / 25 | up | (none active) | +292/+262; card rx_err 86 miss 0 | 0.09, 12180 |
| 10:27 (05:27) | 0 / 5 | 0 of 24 / 26 | up | (none active) | +261/+241; card rx_err 86 miss 0 | 0.03, 12183 |
| 10:28 (05:28) | 0 / 5 | 0 of 24 / 25 | up | (none active) | +257/+226; card rx_err 86 miss 0 | 0.18, 12189 |
| 10:29 (05:29) | 0 / 5 | 0 of 14 / 27 | up | (none active) | +253/+245; card rx_err 86 miss 0 | 0.14, 12180 |

### Stage 1 (10:29:36Z-10:34:08Z, 05:29:36-05:34:08 local)

| time Z (local) | router fails / max ms | lookups failed of read / max ms | relay | overlay peers active or direct (last read) | card tx/rx pkts in the 10 s before; rx_errors / rx_missed | load, avail MB |
|---|---|---|---|---|---|---|
| 10:29 (05:29) | 0 / 4 | 0 of 10 / 23 | up | (none active) | +348/+304; card rx_err 86 miss 0 | 0.48, 10123 |
| 10:30 (05:30) | 0 / 5 | 0 of 24 / 27 | up | peer3:direct→the hub's own (LAN) | +247/+218; card rx_err 86 miss 0 | 0.60, 9192 |
| 10:31 (05:31) | 0 / 4 | 0 of 24 / 23 | up | peer3:direct→the hub's own (LAN) | +196/+171; card rx_err 86 miss 0 | 0.29, 9198 |
| 10:32 (05:32) | 0 / 6 | 0 of 24 / 23 | up | peer3:direct→the hub's own (LAN) | +223/+183; card rx_err 86 miss 0 | 0.16, 9203 |
| 10:33 (05:33) | 0 / 5 | 0 of 24 / 23 | up | peer3:direct→the hub's own (LAN) | +481/+433; card rx_err 86 miss 0 | 0.23, 9206 |
| 10:34 (05:34) | 0 / 4 | 0 of 2 / 24 | up | peer3:direct→the hub's own (LAN) | +331/+316; card rx_err 86 miss 0 | 0.20, 9174 |

### Stage 2 (10:34:08Z-10:42:53Z, 05:34:08-05:42:53 local)

| time Z (local) | router fails / max ms | lookups failed of read / max ms | relay | overlay peers active or direct (last read) | card tx/rx pkts in the 10 s before; rx_errors / rx_missed | load, avail MB |
|---|---|---|---|---|---|---|
| 10:34 (05:34) | 0 / 6 | 0 of 22 / 24 | up | peer3:direct→the hub's own (LAN) | +372/+328; card rx_err 86 miss 0 | 1.15, 8958 |
| 10:35 (05:35) | 0 / 5 | 0 of 24 / 26 | up | peer3:direct→the hub's own (LAN) | +312/+241; card rx_err 86 miss 0 | 3.68, 8970 |
| 10:36 (05:36) | 0 / 6 | 0 of 24 / 24 | up | peer3:direct→the hub's own (LAN) | +243/+200; card rx_err 86 miss 0 | 5.11, 8960 |
| 10:37 (05:37) | 0 / 4 | 0 of 24 / 24 | up | peer3:direct→the hub's own (LAN) | +240/+204; card rx_err 86 miss 0 | 5.58, 8976 |
| 10:38 (05:38) | 0 / 5 | 0 of 24 / 24 | up | peer3:direct→the hub's own (LAN) | +238/+198; card rx_err 86 miss 0 | 7.36, 8970 |
| 10:39:0x (05:39:0x) | 0 / 5 | 0 of 4 / 24 | up | peer3:direct→the hub's own (LAN) | +199/+185; card rx_err 86 miss 0 | 6.63, 8955 |
| 10:39:1x (05:39:1x) | 0 / 4 | 0 of 4 / 23 | up | peer3:direct→the hub's own (LAN) | +198/+163; card rx_err 86 miss 0 | 6.14, 8957 |
| 10:39:2x (05:39:2x) | 0 / 5 | 0 of 4 / 21 | up | peer3:direct→the hub's own (LAN) | +246/+217; card rx_err 86 miss 0 | 6.17, 8958 |
| 10:39:3x (05:39:3x) | 0 / 4 | 0 of 4 / 21 | up | peer3:direct→the hub's own (LAN) | +224/+197; card rx_err 86 miss 0 | 6.72, 8948 |
| 10:39:4x (05:39:4x) | 0 / 4 | 0 of 4 / 22 | up | peer3:direct→the hub's own (LAN) | +458/+432; card rx_err 87 miss 0 | 6.07, 8961 |
| 10:39:5x (05:39:5x) | 1 / 1003 | 0 of 4 / 59 | up | peer3:direct→the hub's own (LAN) | +283/+240; card rx_err 87 miss 0 | 6.49, 8967 |
| 10:40:0x (05:40:0x) | 3 / 1006 | 0 of 5 / 523 | up | peer3:direct→the hub's own (LAN) | +183/+146; card rx_err 87 miss 0 | 6.75, 8968 |
| 10:40:1x (05:40:1x) | 3 / 1003 | 0 of 3 / 276 | up | peer3:direct→the hub's own (LAN) | +297/+150; card rx_err 87 miss 0 | 6.62, 8961 |
| 10:40:2x (05:40:2x) | 5 / 1003 | 0 of 2 / 23 | up | peer3:direct→the hub's own (LAN) | +315/+184; card rx_err 87 miss 0 | 5.91, 8956 |
| 10:40:3x (05:40:3x) | 4 / 1003 | 0 of 4 / 698 | up | peer3:direct→the hub's own (LAN) | +565/+465; card rx_err 87 miss 0 | 6.58, 8957 |
| 10:40:4x (05:40:4x) | 5 / 1003 | 0 of 5 / 262 | up | peer3:direct→the hub's own (LAN) | +111/+79; card rx_err 87 miss 0 | 6.99, 8969 |
| 10:40:5x (05:40:5x) | 8 / 1003 | 0 of 4 / 51 | up | peer3:direct→the hub's own (LAN) | +373/+161; card rx_err 87 miss 0 | 7.77, 8945 |
| 10:41:0x (05:41:0x) | 5 / 1003 | 0 of 2 / 687 | up | peer3:direct→the hub's own (LAN) | +72/+40; card rx_err 87 miss 0 | 7.80, 8959 |
| 10:41:1x (05:41:1x) | 5 / 1004 | 0 of 3 / 1287 | up | peer3:direct→the hub's own (LAN) | +351/+122; card rx_err 87 miss 0 | 7.15, 8952 |
| 10:41:2x (05:41:2x) | 10 / 1004 | 2 of 2 / 8008 | up | peer3:direct→the hub's own (LAN) | +826/+158; card rx_err 87 miss 0 | 7.58, 8927 |
| 10:41:3x (05:41:3x) | 5 / 1003 | 2 of 3 / 8008 | up | peer3:direct→the hub's own (LAN) | +1110/+312; card rx_err 87 miss 0 | 6.65, 8939 |
| 10:41:4x (05:41:4x) | 5 / 1004 | 0 of 3 / 3867 | up | peer3:direct→the hub's own (LAN) | +372/+114; card rx_err 87 miss 0 | 7.21, 8936 |
| 10:41:5x (05:41:5x) | 5 / 1003 | 0 of 5 / 3031 | up | peer3:direct→the hub's own (LAN) | +446/+79; card rx_err 87 miss 0 | 6.40, 8911 |
| 10:42:0x (05:42:0x) | 6 / 1003 | 0 of 2 / 3027 | up | peer3:direct→the hub's own (LAN) | +441/+190; card rx_err 87 miss 0 | 5.88, 8936 |
| 10:42:1x (05:42:1x) | 6 / 1003 | 2 of 2 / 8007 | up | peer3:direct→the hub's own (LAN) | +199/+94; card rx_err 87 miss 0 | 5.82, 8934 |
| 10:42:2x (05:42:2x) | 7 / 1004 | 0 of 2 / 5735 | up | peer3:direct→the hub's own (LAN) | +315/+167; card rx_err 87 miss 0 | 5.38, 8939 |
| 10:42:3x (05:42:3x) | 5 / 1003 | 3 of 3 / 8008 | up | peer3:direct→the hub's own (LAN) | +528/+198; card rx_err 87 miss 0 | 5.03, 8936 |
| 10:42:4x (05:42:4x) | 8 / 1006 | 2 of 2 / 8009 | up | peer3:direct→the hub's own (LAN) | +440/+107; card rx_err 87 miss 0 | 6.05, 8907 |
| 10:42:5x (05:42:5x) | 2 / 1003 | 0 of 0 / 0 | up | peer3:direct→the hub's own (LAN) | - | - |

### Stage after (10:42:53Z-10:56:22Z, 05:42:53-05:56:22 local)

| time Z (local) | router fails / max ms | lookups failed of read / max ms | relay | overlay peers active or direct (last read) | card tx/rx pkts in the 10 s before; rx_errors / rx_missed | load, avail MB |
|---|---|---|---|---|---|---|
| 10:42:5x (05:42:5x) | 0 / 4 | 0 of 2 / 7032 | up | peer3:direct→the hub's own (LAN) | +513/+309; card rx_err 87 miss 0 | 5.50, 11965 |
| 10:43:0x (05:43:0x) | 0 / 4 | 0 of 3 / 1021 | up | peer3:relayed | +5991/+2260; card rx_err 87 miss 0 | 4.81, 11981 |
| 10:43:1x (05:43:1x) | 0 / 4 | 0 of 2 / 24 | up | (none active) | +12761/+5460; card rx_err 87 miss 0 | 4.22, 11987 |
| 10:43:2x (05:43:2x) | 0 / 4 | 0 of 2 / 24 | up | (none active) | +8712/+3445; card rx_err 87 miss 0 | 3.72, 11985 |
| 10:43:3x (05:43:3x) | 0 / 4 | 0 of 2 / 24 | up | (none active) | +8843/+3443; card rx_err 88 miss 0 | 3.45, 11987 |
| 10:43:4x (05:43:4x) | 0 / 4 | 0 of 2 / 24 | up | (none active) | +8798/+3311; card rx_err 90 miss 0 | 3.40, 11988 |
| 10:43:5x (05:43:5x) | 0 / 4 | 0 of 2 / 26 | up | (none active) | +8936/+3293; card rx_err 91 miss 0 | 3.10, 12000 |
| 10:44:0x (05:44:0x) | 0 / 4 | 0 of 2 / 25 | up | (none active) | +9316/+3349; card rx_err 92 miss 0 | 2.78, 11962 |
| 10:44:1x (05:44:1x) | 0 / 4 | 0 of 2 / 24 | up | (none active) | +9162/+3269; card rx_err 93 miss 0 | 2.50, 11978 |
| 10:44:2x (05:44:2x) | 0 / 4 | 0 of 2 / 23 | up | (none active) | +9051/+3328; card rx_err 93 miss 0 | 2.27, 11979 |
| 10:44:3x (05:44:3x) | 0 / 4 | 0 of 2 / 21 | up | (none active) | +9152/+3444; card rx_err 96 miss 0 | 2.16, 11978 |
| 10:44:4x (05:44:4x) | 1 / 1003 | 0 of 2 / 21 | up | (none active) | +9334/+3587; card rx_err 96 miss 0 | 2.13, 11987 |
| 10:44:5x (05:44:5x) | 0 / 5 | 0 of 2 / 20 | up | (none active) | +9202/+3369; card rx_err 96 miss 0 | 1.96, 11994 |
| 10:45 (05:45) | 0 / 4 | 0 of 12 / 25 | up | (none active) | +272/+234; card rx_err 97 miss 0 | 1.72, 11997 |
| 10:46 (05:46) | 0 / 5 | 0 of 12 / 24 | up | (none active) | +160/+134; card rx_err 98 miss 0 | 1.68, 12010 |
| 10:47 (05:47) | 0 / 5 | 0 of 12 / 25 | up | (none active) | +255/+212; card rx_err 98 miss 0 | 1.47, 11984 |
| 10:48 (05:48) | 0 / 5 | 0 of 12 / 24 | up | (none active) | +254/+228; card rx_err 98 miss 0 | 1.79, 11996 |
| 10:49 (05:49) | 0 / 4 | 0 of 12 / 24 | up | (none active) | +216/+184; card rx_err 100 miss 0 | 1.90, 11995 |
| 10:50 (05:50) | 0 / 4 | 0 of 12 / 24 | up | (none active) | +173/+150; card rx_err 100 miss 0 | 2.95, 11992 |
| 10:51 (05:51) | 0 / 5 | 0 of 12 / 23 | up | (none active) | +184/+160; card rx_err 100 miss 0 | 2.13, 11995 |
| 10:52 (05:52) | 0 / 5 | 0 of 12 / 25 | up | (none active) | +177/+146; card rx_err 101 miss 0 | 1.45, 11998 |
| 10:53 (05:53) | 0 / 4 | 0 of 12 / 24 | up | (none active) | +174/+146; card rx_err 102 miss 0 | 2.02, 11994 |
| 10:54 (05:54) | 0 / 5 | 0 of 12 / 24 | up | (none active) | +188/+161; card rx_err 102 miss 0 | 1.63, 11998 |
| 10:55 (05:55) | 0 / 5 | 0 of 12 / 24 | up | (none active) | +189/+170; card rx_err 102 miss 0 | 1.78, 12007 |
| 10:56:0x (05:56:0x) | 1 / 1003 | 0 of 2 / 23 | up | (none active) | +324/+217; card rx_err 102 miss 0 | 1.66, 11970 |

## Saves and what was left

- **Hashes before (10:25:1xZ) and after (10:56:22Z), 272 and 274 lines:** **the same** for slots 1-3 of every game and their pictures, the index, the PS2 slot-8 file and its `.backup`, your two copies. **Changed, all written by the hub itself for the game the emulator was playing:** a slot-9 state (`.state9`) and its picture at **10:42:52Z** (the second the emulator was ended); slot 0 (`.state`) and its picture, a new `.recovery` state and its picture, and the recovery index (absent before) at **10:44:53Z** — two minutes after its player vanished, and before my STOP call (10:48:07Z). The switch-save index: absent before and after. I deleted nothing.
- **The game** was not ended the ordinary way: the probe ended the emulator mid-game at the loss (the prompt's rule), so no END, no Don't Save, no SAVE. The hub then held the game paused; I called the games STOP the guard's way (`POST /plugins/games/stop`, only because the owner was the emulator) at 10:48:07Z: **200, but the game still read active and paused at 10:48:10Z and at 10:56Z, and the hub was still streaming it into the overlay (~4,840 packets per 5 s) at 10:55Z.** I left it there.
- **The emulator:** ended by the probe; `emu.sh stop` after; its adb server ended; never rooted; the installed test build used; no test pairing, no drop-in, no companion restart.
- **Nothing of mine left running:** no qemu, probe, sampler, counter, watcher, logcat, emulator adb server or guard watch.
- **The tree:** HEAD `3558564e`; this record added; nothing else changed by me (the NETWORK_TRIGGER_2 and _3 records are still uncommitted).
- **Left outside the tree, not deleted:** `ntrig4_scratch` in the home folder (the probe's, samplers' and watchers' lines, the run log, the guard's folder, the logcat, the tables, the copied scripts). The probe's and the counters' lines hold no address, port or name.

## What I could not read

- Who sends ExpressVPN's bursts and why every ~11 minutes (its own logs and settings are root's); where its ~1,000 connections go (they are TCP to public addresses, out through the card: ~3,950 / ~2,040 packets and ~280 / ~150 kB per burst, so small connections, mostly opened and closed at once).
- The kernel's lines for 10:39-10:45Z (no sudo) — they would say what the 16 new `rx_errors` were.
- Nothing from the router's side: your router watcher's log is to lay beside the UTC seconds above.
