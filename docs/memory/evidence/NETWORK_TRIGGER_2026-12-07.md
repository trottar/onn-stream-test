1. **Yes, the hub lost the outside once, in stage 5 (THE CUT).** The router stopped answering at 06:28:38Z, 3 s after the emulator's movie started (Start Over 06:28:35Z, playing 06:28:37Z), 45 s after the emulator's 10-s cut ended, and 2 min after stage 4's game ended. It lasted 21 s. Name lookups failed (8 s each) for the same time.
2. **It came back by itself, not because the emulator was ended.** The router answered again at 06:28:59.4Z, the second the probe called the loss; the probe then ended the emulator (06:28:59-06:29:02Z). Lookups answered at 06:29:02Z (7 s, then 1 s) and were normal (19 ms) by 06:29:07Z. The overlay never read the relay as down (21 s is under its own detection). The hub's self-heal watcher saw it too: one "doubtful" row at 06:28:41Z (router no, lookups no).
3. **The same stage from a clean start did not do it again:** a fresh boot after 9 quiet minutes with the emulator off and no game before it, the same cut, a 6-minute movie, 4 minutes on the menu: **1 missed ping in 10.5 minutes (06:40:44Z), no lookup over 20 ms, no loss.** So the cut and a movie's start do not do it alone; what came before stage 5's first run was stage 4's game.
4. **Before the loss, the game.** In stage 4, 4 min 40 s into the emulator's game, the router began missing pings (34 misses, up to 6 s in a row, lookups up to 1.6 s) from 06:23:04Z until 06:26:35Z, **one second after the game ended**. Then 92 s with no miss; misses again from 06:28:07Z (14 s after the cut, while the app's menus loaded), then the loss. Stages 0-3 (nothing, the emulator, the app, an 8-minute movie): 0 misses in 31 minutes.
5. **The emulator's connection at that moment:** the app's own log says `start path=overlay_in_app why=lan_silent`, then `state=ready conn=relayed`; the hub's overlay saw the emulator's node on a **direct** path **to the hub's own LAN address** from its first read to the loss (relayed only after it was ended). **The card's counters:** no error, drop, FIFO error, missed frame or carrier change, link up throughout; during the loss the card kept sending (32-46 packets/s) and received almost nothing (1-2 packets/s); pause frames not readable. The 12-06 cut-off has the same shape in the hub's own 10-minute history: received 4-5 packets/s, sent 55-75, no errors, for two hours.
6. **My reading of how:** the hub keeps talking but stops hearing — either the router stops answering the hub, or the hub's card (r8169) stops taking frames in — and it comes on while the emulator's game or a movie's first seconds push a heavy stream through the hub's overlay to the emulator's node. **For:** the misses began during the game and stopped 1 s after it; the loss began 1 s after the movie's first-seconds burst (the overlay 3,708 packets in 5 s); 0 misses with the emulator off, before and after; the 12-06 kernel lines "transmit queue timed out" and "can't disable ASPM" are this card's. **Against:** that stream never touched the card (it runs inside the hub, to its own address), the card carried only 17-46 packets/s, the hub's load was 1.1-1.2 at the loss, the first 8-minute movie and the repeat did not do it, and the loss lasted 20 s after the burst had ended. **Not seen without sudo:** whether the router's replies reached the wire (a capture), this boot's kernel lines (r8169 watchdog, ASPM), the card's own counters (`ethtool -S`: pause, missed, ring), the router's side.
7. **A real device at home on PrivyHub's own connection: cannot say.** Its stream would cross the card for real (the emulator's never did), so if the card is the weak point a real device loads it more. But the self-heal watcher, on since the evening of 12-06, has written a loss only while the emulator ran (12-07 03:13Z and today 06:28Z), and no one watched before it. What ties the emulator, or a game, to the misses is not known.
8. **Before any proof runs again:** read the kernel's lines for 06:23-06:29Z (item 10); keep this run's probe and its dead-man (it ended the emulator by itself 3 s after calling the loss, which a silent session cannot) in every proof; play no game on the emulator on this hub until the cause is known; and give the proof a stop of its own at the first 20-s loss, not after the run.
9. **The nightly window:** nothing of PrivyHub's runs between 03:45Z and 05:30Z any more. The old nightly watch (LINK-N1) last ran the night ending 2026-10-31 05:30Z and is not installed. What really runs there is Debian's own, each a second or a few: the fixed ones at 04:30Z and 04:59-05:08Z, logrotate at a random time 05:00-06:00Z, fstrim on Mondays at a random time 05:00-06:40Z. **The shortest window that keeps clear of what is really there: 04:55-05:10Z** (03:55-04:10Z in summer time); none is needed at all for PrivyHub.
10. **The one thing to do by hand:** on the hub, run `sudo journalctl -k --since "2026-12-07 06:15 UTC" --until "2026-12-07 06:35 UTC"` and paste me the lines that name r8169, eno1, NETDEV, ASPM or link (or say there are none). They say whether the card itself hiccuped at 06:23-06:29Z.

---
memory_schema: 1
as_of: 2026-12-07
status: EVIDENCE — session A, under _cowork_prompt.txt (the network trigger run). Not a proof. The read line came at 05:46Z (00:46 Eastern), outside both closed windows; limit 75 minutes (to 07:01Z). On HEAD d84c19d3 ("Queue DG: …"); `git status --short` showed only `_cowork_prompt.txt` and the uncommitted record of proof 2. No real device played or watched at the first read or during the run. Stages 0-5 ran; the loss came in stage 5; stage 5 was repeated once from a clean start; stages 6 and 7 not run (the prompt's stop after a confirmed loss). No sudo, no nft, the Opal untouched, no adb to any real device, nothing installed on one, no build, no source file edited, nothing reverted, stashed, reset, checked out or committed.
---

Times are UTC (the hub's clock). Addresses are named by kind only. "peer3" is the overlay's label for the emulator's own node in this run; the hub's overlay had two other peers online (both phones/tablets of class android, idle, relayed) throughout.

## How the run was watched

- **The guard** (`tools/proof_guard.py`): `start --limit-min 72` at 05:48:37Z (the companion's lines before: 27), `watch` under `setsid`. Registered: the probe, the side sampler, the emulator (twice: each boot), the two logcat captures, the emulator's device name. Beaten at every step and through its own `wait` for every wait. Ended by my `end` at 06:49:5xZ; its watch wrote "the proof ended itself; the guard changed nothing" at 06:50:07.755Z. It never fired. The companion's lines after: 27 (read from its process)..
- **The probe** (`~/ntrig_scratch/probe.py`, started 05:48:38Z, before stage 0, kept to the end): one line a second — one ping to the router (yes/no, ms); every 5 s a name lookup through the hub's own resolver path (`getent ahosts`, two public names, 4-s limit); every 10 s the overlay (`tailscale status --json`: running, online, relay, health words with names cut, every online peer's path and the KIND of address a direct path goes to) and the card's counters (`/sys/class/net/eno1/statistics`: packets, errors, drops, FIFO, missed, carrier changes, link state) and the hub's one-minute load and free memory. **At a LOSS** (router silent 20 s / lookups failing 20 s / relay down 60 s) it wrote the second it began, the peers' paths and what was running, then ended the emulator the guard's way (`adb emu kill`, then the qemu process) and timed each sign's return. It needed nothing from me, so a silent session could not stop it.
- **The side sampler** (from 06:27:27Z, after stage 4 moved): every 5 s the UDP and ICMP counters, the card's, the overlay's and the hub's own loopback packet counters, and a count of the hub's TCP and UDP connections by the KIND of far address.
- **Pause frames:** not shown (no `ethtool` on the hub, and its counters need it).

## What I wrote down before the stages (from the logs alone)

Written at 05:52Z, during stage 0's quiet minutes (the reads began before stage 0; the note was finished inside it, with nothing of mine running but the probe).

| | 12-06 | 12-07 |
|---|---|---|
| the first sign | 20:37:18Z, the overlay's "UDP is blocked" (the HUB_DOWN record); the first 5-s answer 20:43:26Z; `GET /status` 3-10 s every minute from 20:50:28Z to 23:08:50Z | 03:11:25Z (`GET /status` 4.8 s, a source start 5.0 s; again 03:12:06Z); the self-heal: router and lookups no at 03:13:31Z, relay lost 03:14:36Z, back 03:25:16Z (10.7 min) |
| the emulator, the five minutes before | its evening pass: a game 20:31-20:33Z ended Don't Save, menus; the app restarted 20:34:18Z; B390 20:34-20:36Z | its movie from 03:06Z; the 10-s cut 03:07:18-28Z; Move to, Switch here, STOP, two RESUMEs (03:09-03:11Z) |
| the scripted devices, the five minutes before | B390: Proof older launched and ended a game; Proof switch launched, moved it to Proof older, which ended it Don't Save (to 20:35:46Z) | the movie's Move to and give-backs (Proof switch); the B390 games had ended at 03:04:39Z |
| the emulator's overlay path | relayed 20:22-20:30Z, **direct from 20:31Z** to the end (23:08Z) | **direct from 03:03:51Z** to 03:21:51Z (relayed only after it was powered off) |
| games in the 10 minutes before | yes (the emulator's and the scripted devices') | yes (the scripted devices', 03:03-03:05Z) |

The emulator's `device_health` rows carry no path (only "in_app" and the fallback). On 12-06 they came every minute until 20:49Z, then every 15-35 minutes to 23:01Z; on 12-07 every minute through the loss.

The companion's access rows slower than 2 s (action and ms only):
- 12-06: `cast-poll` 2.1-3.1 s many times from 20:27Z; `cast-move` 2.8 s, `stop` 2.9 s, `launch` 2.1 s (20:34-20:35Z); `native-stream-start` 5.0 s (20:43:26Z); `GET /status` 14.1 s (20:45:03Z); then **`GET /status` 3.2-10.0 s every minute from 20:50:28Z to 23:08:50Z** (the steps 3.2, 5.0, 6.2, 9.2, 10.0 s are a name lookup's timeouts).
- 12-07: `cast-move` 2.8 s and its polls (03:04:33Z), `stop` 3.0 s (03:04:42Z); `GET /status` 4.8 s and the source start 5.0 s (03:11:25Z), the same at 03:12:06Z; `GET /status` 9.2, 5.0, 6.2, 6.2, 10.0 s (03:13-03:17Z). (Three rows read as `ms=2659127`, `2013127`, `157127`: two log lines run together; not counted.)

The hub's own 10-minute network history (sysstat; the card and the overlay; no errors on either in any row):

| Eastern (12-06) | card in / out packets/s | overlay in / out packets/s |
|---|---|---|
| 15:30 | 11.5 / 16.1 | 4.1 / 2.4 |
| 15:40 | 17.3 / 29.4 | 112.7 / 233.9 |
| 15:50 | 21.0 / 44.3 | 149.3 / 298.8 |
| 16:00-18:00 (the cut-off) | **3.6-6.0 / 55.6-75.6** | 34-77 / 15-30 |
| 22:00 (12-07 02:55-03:05Z) | 15.5 / 15.9 | 0.1 / 0.1 |
| 22:10 | 25.4 / 29.3 | 28.0 / 17.9 |
| 22:20 (the 12-07 loss) | 10.3 / **51.3** | 51.7 / 28.5 |
| 22:30 | 22.9 / 40.7 | 6.8 / 3.3 |

## The stages

| stage | from - to (Z) | what ran | router misses | lookups over 1 s / failed | relay down | the emulator's path |
|---|---|---|---|---|---|---|
| 0 nothing | 05:49:05-05:54:08 | the probe | 0 | 0 / 0 | 0 | — |
| 1 the emulator | 05:54:09-05:59:36 | booted, the app not opened (no app process) | 0 | 0 / 0 | 0 | — |
| between | 05:59:37-06:00:36 | as it was | 0 | 0 / 0 | 0 | — |
| 2 the app open | 06:00:37-06:06:39 | the app on its menu (REFRESH once: it opened blank) | 0 | 0 / 0 | 0 | direct → the hub's own LAN |
| between | 06:06:40-06:07:44 | | 0 | 0 / 0 | 0 | direct |
| 3 a movie | 06:07:45-06:16:21 | the first movie tile, Start Over 06:08:17.8Z, played 8 min, STOP 06:16:19Z | 0 | 0 / 0 | 0 | direct |
| between | 06:16:22-06:17:26 | | 0 | 0 / 0 | 0 | direct |
| 4 a game | 06:17:27-06:26:39 | the first SNES tile, Start Fresh 06:18:24Z, 8 min, END → Don't Save 06:26:34.5Z; no SAVE | **34 (06:23:04-06:26:35)** | 2 / 0 | 0 | direct |
| between | 06:26:40-06:27:43 | | 0 | 0 / 0 | 0 | direct |
| 5 the cut | 06:27:44-06:30:00 | wifi and data off 06:27:43.5Z, on 06:27:53.5Z; the menus; a movie Start Over 06:28:35.3Z | **30, incl. the LOSS 06:28:38-06:28:58** | 6 / 4 | 0 | direct, until the emulator was ended |
| after | 06:30:01-06:30:53 | the emulator off | 0 | 0 / 0 | 0 | — |
| 5 again | 06:38:49-06:49:24 | a fresh boot (06:38Z), the app opened; the same cut (off 06:38:48.7Z, on 06:38:58.8Z); a movie (playing 06:39:22Z) 6 min, STOP 06:45:26.8Z; the menu 4 min | **1 (06:40:44Z)** | 0 / 0 | 0 | relayed for its first read, then direct → the hub's own LAN |

Stage 2's app log: `net watch on`; `start path=overlay_in_app why=lan_silent`; `route given=true gateway=true`; `state=ready conn=relayed` (2 s after start); `cast first poll ok … ms_since_connection_up=96`. So **the app's own log says relayed**, and the hub's overlay, from its first read 37 s later, says **direct, to the hub's own LAN address** (the emulator's network is the hub's own, so its node's packets come from the hub itself). Stage 5's cut: `net change kind=lost` at the off, `available`, `caps`, `link` at the on.

Every missed router ping (minute:second, 06:xx): 23:04 23:43 24:40 24:45 24:46 24:50 24:53 24:56 25:01 25:07 25:33 25:35 25:37 25:47 25:51 25:54-25:57 26:02-26:07 26:13 26:14 26:16 26:18-26:20 26:23 26:32 26:35 | 28:07-28:09 28:17 28:19 28:20 28:24 28:26 28:35 **28:38-28:58** | the repeat: 40:44 only.

### Stage 0 (a line per minute)

| time (Z) | router fails / max ms | lookups failed / max ms | relay | overlay peers active or direct (last read) | NIC tx/rx pkts, err/drop | load, free MB |
|---|---|---|---|---|---|---|
| 05:49 | 0 / 5 | 0 of 17 / 19 | up | (none active) | +222/+230, 0/0 | 0.30, 11025 |
| 05:50 | 0 / 5 | 0 of 24 / 19 | up | (none active) | +321/+291, 0/0 | 0.15, 11037 |
| 05:51 | 0 / 5 | 0 of 24 / 19 | up | (none active) | +375/+359, 0/0 | 0.28, 11016 |
| 05:52 | 0 / 5 | 0 of 24 / 21 | up | (none active) | +215/+923, 0/0 | 0.14, 10928 |
| 05:53 | 0 / 5 | 0 of 24 / 20 | up | (none active) | +90/+93, 0/0 | 0.15, 11034 |
| 05:54 | 0 / 5 | 0 of 3 / 18 | up | (none active) | +146/+152, 0/0 | 0.21, 11028 |

### Stage 1

| time (Z) | router fails / max ms | lookups failed / max ms | relay | overlay peers active or direct (last read) | NIC tx/rx pkts, err/drop | load, free MB |
|---|---|---|---|---|---|---|
| 05:54 | 0 / 6 | 0 of 21 / 21 | up | (none active) | +143/+130, 0/0 | 0.66, 7881 |
| 05:55 | 0 / 5 | 0 of 24 / 18 | up | (none active) | +103/+101, 0/0 | 0.29, 7862 |
| 05:56 | 0 / 5 | 0 of 24 / 18 | up | (none active) | +189/+184, 0/0 | 0.26, 7858 |
| 05:57 | 0 / 5 | 0 of 24 / 19 | up | (none active) | +109/+113, 0/0 | 0.21, 7875 |
| 05:58 | 0 / 5 | 0 of 24 / 19 | up | (none active) | +97/+100, 0/0 | 0.08, 7869 |
| 05:59 | 0 / 5 | 0 of 14 / 17 | up | (none active) | +96/+98, 0/0 | 0.18, 7864 |

### Stage 2

| time (Z) | router fails / max ms | lookups failed / max ms | relay | overlay peers active or direct (last read) | NIC tx/rx pkts, err/drop | load, free MB |
|---|---|---|---|---|---|---|
| 06:00 | 0 / 6 | 0 of 10 / 17 | up | peer3:direct→the hub's own (LAN) | +100/+96, 0/0 | 0.13, 7861 |
| 06:01 | 0 / 5 | 0 of 24 / 18 | up | peer3:direct→the hub's own (LAN) | +116/+110, 0/0 | 0.13, 9407 |
| 06:02 | 0 / 5 | 0 of 14 / 19 | up | peer3:direct→the hub's own (LAN) | +120/+119, 0/0 | 0.10, 9404 |
| 06:03 | 0 / 5 | 0 of 12 / 17 | up | peer3:direct→the hub's own (LAN) | +110/+111, 0/0 | 0.24, 9407 |
| 06:04 | 0 / 4 | 0 of 12 / 19 | up | peer3:direct→the hub's own (LAN) | +136/+134, 0/0 | 0.13, 9403 |
| 06:05 | 0 / 5 | 0 of 12 / 19 | up | peer3:direct→the hub's own (LAN) | +92/+94, 0/0 | 0.13, 9397 |
| 06:06 | 0 / 4 | 0 of 8 / 18 | up | peer3:direct→the hub's own (LAN) | +103/+101, 0/0 | 0.28, 9389 |

### Stage 3

| time (Z) | router fails / max ms | lookups failed / max ms | relay | overlay peers active or direct (last read) | NIC tx/rx pkts, err/drop | load, free MB |
|---|---|---|---|---|---|---|
| 06:07 | 0 / 4 | 0 of 3 / 17 | up | peer3:direct→the hub's own (LAN) | +205/+187, 0/0 | 0.07, 9387 |
| 06:08 | 0 / 4 | 0 of 12 / 18 | up | peer3:direct→the hub's own (LAN) | +116/+111, 0/0 | 0.53, 9207 |
| 06:09 | 0 / 5 | 0 of 12 / 20 | up | peer3:direct→the hub's own (LAN) | +118/+122, 0/0 | 1.43, 9196 |
| 06:10 | 0 / 5 | 0 of 12 / 19 | up | peer3:direct→the hub's own (LAN) | +132/+128, 0/0 | 0.61, 9211 |
| 06:11 | 0 / 4 | 0 of 12 / 20 | up | peer3:direct→the hub's own (LAN) | +87/+76, 0/0 | 2.06, 9219 |
| 06:12 | 0 / 5 | 0 of 12 / 22 | up | peer3:direct→the hub's own (LAN) | +134/+122, 0/0 | 1.77, 9191 |
| 06:13 | 0 / 5 | 0 of 12 / 18 | up | peer3:direct→the hub's own (LAN) | +122/+112, 0/0 | 0.91, 9203 |
| 06:14 | 0 / 4 | 0 of 12 / 19 | up | peer3:direct→the hub's own (LAN) | +88/+89, 0/0 | 1.83, 9184 |
| 06:15 | 0 / 5 | 0 of 12 / 19 | up | peer3:direct→the hub's own (LAN) | +89/+89, 0/0 | 2.01, 9209 |
| 06:16 | 0 / 4 | 0 of 4 / 18 | up | peer3:direct→the hub's own (LAN) | +159/+149, 0/0 | 1.67, 9205 |

### Stage 4 (a line per 10 s from 06:23Z, where the misses began)

| time (Z) | router fails / max ms | lookups failed / max ms | relay | overlay peers active or direct (last read) | NIC tx/rx pkts, err/drop | load, free MB |
|---|---|---|---|---|---|---|
| 06:17 | 0 / 4 | 0 of 7 / 18 | up | peer3:direct→the hub's own (LAN) | +116/+118, 0/0 | 0.96, 9160 |
| 06:18 | 0 / 5 | 0 of 12 / 22 | up | peer3:direct→the hub's own (LAN) | +186/+170, 0/0 | 2.68, 8971 |
| 06:19 | 0 / 5 | 0 of 12 / 18 | up | peer3:direct→the hub's own (LAN) | +158/+134, 0/0 | 5.07, 8970 |
| 06:20 | 0 / 6 | 0 of 12 / 20 | up | peer3:direct→the hub's own (LAN) | +165/+139, 0/0 | 5.44, 8952 |
| 06:21 | 0 / 5 | 0 of 12 / 20 | up | peer3:direct→the hub's own (LAN) | +191/+158, 0/0 | 8.31, 8954 |
| 06:22 | 0 / 6 | 0 of 12 / 19 | up | peer3:direct→the hub's own (LAN) | +192/+165, 0/0 | 6.71, 8953 |
| 06:23:0 | 1 / 1005 | 0 of 2 / 18 | up | peer3:direct→the hub's own (LAN) | +172/+146, 0/0 | 5.98, 8949 |
| 06:23:1 | 0 / 4 | 0 of 2 / 18 | up | peer3:direct→the hub's own (LAN) | +225/+193, 0/0 | 5.67, 8940 |
| 06:23:2 | 0 / 4 | 0 of 2 / 17 | up | peer3:direct→the hub's own (LAN) | +175/+151, 0/0 | 6.22, 8949 |
| 06:23:3 | 0 / 4 | 0 of 3 / 242 | up | peer3:direct→the hub's own (LAN) | +223/+174, 0/0 | 6.38, 8953 |
| 06:23:4 | 1 / 1003 | 0 of 3 / 17 | up | peer3:direct→the hub's own (LAN) | +268/+188, 0/0 | 6.42, 8965 |
| 06:23:5 | 0 / 4 | 0 of 2 / 21 | up | peer3:direct→the hub's own (LAN) | +188/+155, 0/0 | 6.70, 8965 |
| 06:24:0 | 0 / 4 | 0 of 2 / 19 | up | peer3:direct→the hub's own (LAN) | +164/+136, 0/0 | 8.12, 8964 |
| 06:24:1 | 0 / 5 | 0 of 2 / 17 | up | peer3:direct→the hub's own (LAN) | +163/+138, 0/0 | 7.64, 8964 |
| 06:24:2 | 0 / 5 | 0 of 2 / 18 | up | peer3:direct→the hub's own (LAN) | +188/+161, 0/0 | 7.37, 8954 |
| 06:24:3 | 0 / 6 | 0 of 2 / 16 | up | peer3:direct→the hub's own (LAN) | +169/+143, 0/0 | 6.70, 8963 |
| 06:24:4 | 3 / 1003 | 0 of 2 / 17 | up | peer3:direct→the hub's own (LAN) | +263/+197, 0/0 | 6.86, 8951 |
| 06:24:5 | 3 / 1004 | 0 of 3 / 259 | up | peer3:direct→the hub's own (LAN) | +183/+135, 0/0 | 6.34, 8955 |
| 06:25:0 | 2 / 1003 | 0 of 2 / 19 | up | peer3:direct→the hub's own (LAN) | +176/+132, 0/0 | 6.70, 8958 |
| 06:25:1 | 0 / 6 | 0 of 2 / 476 | up | peer3:direct→the hub's own (LAN) | +470/+400, 0/0 | 6.86, 8961 |
| 06:25:2 | 0 / 5 | 0 of 4 / 476 | up | peer3:direct→the hub's own (LAN) | +215/+134, 0/0 | 7.44, 8959 |
| 06:25:3 | 3 / 1005 | 0 of 3 / 17 | up | peer3:direct→the hub's own (LAN) | +186/+107, 0/0 | 7.32, 8950 |
| 06:25:4 | 1 / 1003 | 0 of 2 / 262 | up | peer3:direct→the hub's own (LAN) | +399/+154, 0/0 | 6.87, 8956 |
| 06:25:5 | 5 / 1004 | 0 of 3 / 712 | up | peer3:direct→the hub's own (LAN) | +570/+313, 0/0 | 6.20, 8966 |
| 06:26:0 | 6 / 1004 | 0 of 3 / 1588 | up | peer3:direct→the hub's own (LAN) | +292/+93, 0/0 | 6.60, 8953 |
| 06:26:1 | 5 / 1003 | 0 of 5 / 506 | up | peer3:direct→the hub's own (LAN) | +303/+99, 0/0 | 6.77, 8957 |
| 06:26:2 | 2 / 1003 | 0 of 3 / 19 | up | peer3:direct→the hub's own (LAN) | +728/+397, 0/0 | 5.96, 8969 |
| 06:26:3 | 2 / 1003 | 0 of 2 / 251 | up | peer3:direct→the hub's own (LAN) | +145/+118, 0/0 | 5.12, 9078 |

### Between 4 and 5

| time (Z) | router fails / max ms | lookups failed / max ms | relay | overlay peers active or direct (last read) | NIC tx/rx pkts, err/drop | load, free MB |
|---|---|---|---|---|---|---|
| 06:26 | 0 / 5 | 0 of 4 / 18 | up | peer3:direct→the hub's own (LAN) | +202/+181, 0/0 | 3.79, 9078 |
| 06:27 | 0 / 4 | 0 of 8 / 19 | up | peer3:direct→the hub's own (LAN) | +174/+195, 0/0 | 2.00, 9066 |

### Stage 5 (a line per 10 s through the loss)

| time (Z) | router fails / max ms | lookups failed / max ms | relay | overlay peers active or direct (last read) | NIC tx/rx pkts, err/drop | load, free MB |
|---|---|---|---|---|---|---|
| 06:27 | 0 / 4 | 0 of 4 / 105 | up | peer3:direct→the hub's own (LAN) | +320/+244, 0/0 | 2.47, 9066 |
| 06:28:0 | 3 / 1003 | 0 of 3 / 18 | up | peer3:direct→the hub's own (LAN) | +240/+213, 0/0 | 2.09, 9079 |
| 06:28:1 | 2 / 1003 | 0 of 2 / 19 | up | peer3:direct→the hub's own (LAN) | +168/+135, 0/0 | 1.99, 9058 |
| 06:28:2 | 3 / 1003 | 0 of 2 / 21 | up | peer3:direct→the hub's own (LAN) | +129/+117, 0/0 | 1.68, 9063 |
| 06:28:3 | 3 / 1003 | 0 of 1 / 255 | up | peer3:direct→the hub's own (LAN) | +238/+91, 0/0 | 1.42, 9069 |
| 06:28:4 | 10 / 1004 | 2 of 2 / 8006 | up | peer3:direct→the hub's own (LAN) | +320/+10, 0/0 | 1.20, 8718 |
| 06:28:5 | 9 / 1003 | 2 of 2 / 8008 | up | peer3:direct→the hub's own (LAN) | +459/+21, 0/0 | 1.10, 8990 |
| 06:29 | 0 / 5 | 0 of 13 / 7031 | up | (none active) | +237/+238, 0/0 | 0.43, 12571 |
| 06:30 | 0 / 5 | 0 of 0 / 0 | up | - | - | - |

The NIC column is the card's packets sent / received in the 10 s before the line, and its errors / drops (all kinds summed). "Lookups failed / max ms" counts the lines that carry a fresh lookup (one lookup can show on two lines).

### Stage 5 from the side sampler (every 5 s)

| time (Z) | card out / in packets | overlay out / in packets | the hub's own loopback packets / UDP datagrams in | UDP buffer overflows | UDP to a closed port | TCP connections to public addresses |
|---|---|---|---|---|---|---|
| 06:27:42 | +164 / +156 | +146 / +306 | +3282 / +1557 | +0 | +0 | 19 |
| 06:27:47 | +165 / +124 | +7 / +7 | +832 / +38 | +0 | +0 | 19 |
| 06:27:52 | +49 / +51 | +2 / +2 | +194 / +3 | +0 | +0 | 19 |
| 06:27:57 | +153 / +117 | +220 / +314 | +1425 / +1557 | +114 | +5 | 24 |
| 06:28:02 | +202 / +151 | +130 / +241 | +2506 / +1109 | +48 | +3 | 26 |
| 06:28:07 | +138 / +134 | +199 / +385 | +2104 / +1643 | +90 | +0 | 24 |
| 06:28:12 | +58 / +47 | +80 / +146 | +1462 / +987 | +0 | +0 | 24 |
| 06:28:17 | +68 / +49 | +116 / +223 | +1633 / +1476 | +0 | +0 | 24 |
| 06:28:22 | +106 / +88 | +147 / +198 | +1819 / +1045 | +82 | +0 | 24 |
| 06:28:27 | +70 / +64 | +173 / +434 | +2264 / +1685 | +46 | +0 | 24 |
| 06:28:32 | +179 / +88 | +89 / +134 | +978 / +996 | +10 | +0 | 28 |
| 06:28:37 | +72 / +42 | +1908 / +3708 | +15917 / +23655 | +112 | +0 | 28 |
| 06:28:42 | +55 / +3 | +8 / +3 | +306 / +11 | +0 | +0 | 30 |
| 06:28:47 | +173 / +2 | +10 / +1 | +267 / +10 | +0 | +0 | 58 |
| 06:28:52 | +151 / +10 | +7 / +2 | +320 / +12 | +0 | +1 | 33 |
| 06:28:57 | +235 / +7 | +5 / +1 | +588 / +4 | +0 | +1 | 87 |
| 06:29:02 | +544 / +226 | +7 / +7 | +568 / +14 | +0 | +4 | 79 |
| 06:29:07 | +95 / +101 | +3 / +4 | +26 / +6 | +0 | +5 | 77 |
| 06:29:12 | +138 / +136 | +4 / +4 | +20 / +4 | +0 | +0 | 78 |

- The movie's first seconds (06:28:32-37Z) are the burst: the overlay 3,708 packets in, the loopback 15,917, UDP 23,655 in 5 s, with 112 UDP buffer overflows. **The card is quiet then (72 out, 42 in).** One second later the router stops answering.
- During the loss the card sends 55-235 packets per 5 s and receives 2-10; the overlay to the emulator goes nearly silent (the player had its buffer); the hub's TCP connections to public addresses pile up (28 → 87) as its programs retry.
- At 06:29:02Z the card receives 226 in 5 s: the backlog answered.

### At the loss (the probe's rows)

- 06:28:59.442Z LOSS called: "router silent 20 s", began 06:28:38.377Z, stage 5.
- The peers at that moment: peer3 (the emulator's node) active, **direct, to the hub's own LAN address**, 26 MB in / 568 MB out since it joined; the two other peers idle, relayed. The overlay: running, online, a relay, no health words.
- Running at that moment (the top of the CPU list): the emulator's qemu (100 % of one core), its network helper `netsimd` (7 %), the probe, tailscaled (0.4 %), the desktop's own processes. Also seen in the list: a VPN client's daemon (`expressvpn-daem`, running since the boot; its state not readable without its command, which is not installed for this user).
- 06:28:59.4-06:29:02.4Z: the emulator ended the guard's way (`emu kill`, rc 0; the process gone in 3 s).
- The returns: **the router at 06:28:59.442Z, before the end began** (21.1 s after the loss began); lookups at 06:29:02Z (7.0 s, then 1.0 s at 06:29:03Z, 19 ms at 06:29:07Z); the relay never read down. The probe's own "back" rows say "3.0 s after the emulator's end" for all three: that is when it first looked, after the end was done; the per-second lines above are the true times.
- The five-minute and ten-minute steps were not needed.

## The repeat of stage 5, from a clean start

- **The clean start:** the emulator had been off since 06:29:02Z. Its first boot was refused at 06:30:53Z: `emu.sh` saw the hub's movie source still standing (an id set, no runner), the movie the ended emulator had been playing. My command then waited on the absent emulator until I stopped it at 06:37:39Z (7 minutes; the guard was beaten again at 06:37:4xZ, inside its 10). I stopped that dead movie source with **the app's own STOP call** (`POST /stop`, the call the app's STOP sends; 200), and `emu.sh` then read "no game".
- **The repeat:** booted 06:38Z (10 s after adb saw it), the app opened 06:38:22Z (its log again `start path=overlay_in_app why=lan_silent`, `state=ready conn=relayed`), REFRESH; **the cut** 06:38:48.7-06:38:58.8Z; **a movie** (the first movie tile; playing 06:39:22.2Z) for 6 minutes; STOP 06:45:26.8Z; **the menu** 4 minutes to 06:49:24Z.
- **The result: one missed ping (06:40:44Z), lookups 17-20 ms throughout, the relay up, the card's sent and received counts equal minute by minute. No loss.** The emulator's node: relayed at the first read after the boot, then direct to the hub's own LAN address to the end.
- **The difference from stage 5's first run:** the first run came right after stage 4's 8-minute game (whose last 3½ minutes already missed pings); the repeat came after 9 quiet minutes with the emulator off and no game. So the cut and a movie's start do not do it alone.

| time (Z) | router fails / max ms | lookups failed / max ms | relay | overlay peers active or direct (last read) | NIC tx/rx pkts, err/drop | load, free MB |
|---|---|---|---|---|---|---|
| 06:38 | 0 / 4 | 0 of 2 / 19 | up | peer3:relayed | +223/+202, 0/0 | 0.51, 9592 |
| 06:39 | 0 / 4 | 0 of 12 / 19 | up | peer3:direct→the hub's own (LAN) | +138/+135, 0/0 | 0.19, 9510 |
| 06:40:0 | 0 / 4 | 0 of 2 / 18 | up | peer3:direct→the hub's own (LAN) | +106/+93, 0/0 | 0.16, 9509 |
| 06:40:1 | 0 / 4 | 0 of 2 / 17 | up | peer3:direct→the hub's own (LAN) | +120/+120, 0/0 | 0.13, 9506 |
| 06:40:2 | 0 / 4 | 0 of 2 / 18 | up | peer3:direct→the hub's own (LAN) | +96/+95, 0/0 | 0.11, 9503 |
| 06:40:3 | 0 / 5 | 0 of 2 / 18 | up | peer3:direct→the hub's own (LAN) | +116/+116, 0/0 | 0.25, 9518 |
| 06:40:4 | 1 / 1004 | 0 of 2 / 18 | up | peer3:direct→the hub's own (LAN) | +164/+140, 0/0 | 0.81, 9518 |
| 06:40:5 | 0 / 5 | 0 of 2 / 17 | up | peer3:direct→the hub's own (LAN) | +83/+80, 0/0 | 0.76, 9515 |
| 06:41 | 0 / 5 | 0 of 12 / 19 | up | peer3:direct→the hub's own (LAN) | +94/+88, 0/0 | 1.25, 9503 |
| 06:42 | 0 / 4 | 0 of 12 / 19 | up | peer3:direct→the hub's own (LAN) | +129/+116, 0/0 | 1.17, 9481 |
| 06:43 | 0 / 5 | 0 of 12 / 19 | up | peer3:direct→the hub's own (LAN) | +234/+218, 0/0 | 0.56, 9481 |
| 06:44 | 0 / 6 | 0 of 12 / 19 | up | peer3:direct→the hub's own (LAN) | +322/+322, 0/0 | 2.47, 9481 |
| 06:45 | 0 / 5 | 0 of 12 / 20 | up | peer3:direct→the hub's own (LAN) | +169/+156, 0/0 | 1.01, 9472 |
| 06:46 | 0 / 5 | 0 of 12 / 18 | up | peer3:direct→the hub's own (LAN) | +102/+104, 0/0 | 0.46, 9485 |
| 06:47 | 0 / 5 | 0 of 12 / 18 | up | peer3:direct→the hub's own (LAN) | +91/+110, 0/0 | 0.36, 9496 |
| 06:48 | 0 / 5 | 0 of 12 / 18 | up | peer3:direct→the hub's own (LAN) | +97/+98, 0/0 | 0.35, 9503 |
| 06:49 | 0 / 4 | 0 of 5 / 19 | up | peer3:direct→the hub's own (LAN) | +147/+149, 0/0 | 0.25, 9495 |

## The nightly window (read only)

The rule keeps runs off the hub from 03:45Z to 05:30Z (04:30-05:30Z with 45 minutes before it). What really runs on the hub then (the hub's timers are in Eastern time; these are this winter's UTC times):

| when (Z) | what | last ran | how long |
|---|---|---|---|
| every minute | the self-heal watcher (`hub-selfheal.timer`, watch-only) — it holds its own steps in 03:45-05:30Z, it does not need the window | 05:49:46Z today | under 1 s |
| every 10 min | sysstat's sample (`sysstat-collect.timer`, and cron's `debian-sa1 1 1` at :05, :15, …) | 05:50:01Z | under 1 s |
| 04:30Z | `anacron.timer` (hourly 07:30-23:30 Eastern; this is its last of the day) | 04:31:09Z today | under 1 s |
| 04:59Z | cron's `debian-sa1 60 2` (two samples a minute apart) | not readable (cron's log is in the system journal) | about 1 min |
| 05:00Z | `dpkg-db-backup`, `exim4-base`, `sysstat-rotate` | 05:00:09Z today | under 1 s each |
| 05:07Z | `sysstat-summary` | 05:07:09Z today | under 1 s |
| 05:00-06:00Z, random | `logrotate.timer` (midnight Eastern + up to 1 h) | 12-06 05:05:18Z; today's came late after the 23:08Z restart, at 05:51:44Z | under 1 s |
| Mondays 05:00-06:40Z, random | `fstrim.timer` | today 05:15:06-05:15:11Z | 5 s |
| not in the window | `privyhub-session-review.timer` 16:37Z (its catch-up refuses inside 03:45-05:30Z); `apt-daily` and `apt-daily-upgrade` (random, morning Eastern); `man-db`; `e2scrub_all`/`xfs_scrub_all` (Sundays 08:10Z); `systemd-tmpfiles-clean`; the diagnostics keeper's one deletion at each UTC date change (00:00Z) | | |

- **The companion** does nothing by the clock in that window (its rows are per minute or per event); **the diagnostics keeper** copies on its own cadence and deletes only at 00:00Z.
- **The old "nightly watch"** (LINK-N1, the transient unit `privyhub-link-n1`, 04:30-05:30Z each night): its last night was the one ending 2026-10-31 05:30Z, when it stopped at its cap (its status reads "CRASHED: KeyError" at 05:30:05Z, its last minute). It is **not installed** (no unit, no timer). Nothing of PrivyHub's needs the hour.
- **Two pieces of PrivyHub refer to the window** (rules, not jobs): the self-heal holds its steps in 03:45-05:30Z (`tools/hub_selfheal.py`), and the session review's catch-up refuses in 03:45-05:30Z (`tools/session_review.py`, `NIGHTLY` and `GUARD_MIN`). A shorter window means changing both.
- **The shortest window that keeps a run clear of what is really there: 04:55-05:10Z** (03:55-04:10Z while the clocks are on summer time), covering sa1, the midnight-Eastern three and sysstat's summary. The random logrotate (05:00-06:00Z) and the Monday fstrim (05:00-06:40Z) take seconds and cannot be dodged by a short window; nothing in the list loads the hub for more than a minute.

## Saves and what was left

- **Hashes before (05:49:04Z) and after (06:49:50Z), 272 lines each, `cmp` equal:** slots 1-3 of every game and their pictures, the index (`68566319…`), every file of the states folders, the PS2 slot-8 file (`9d1be8c0…`) and its `.backup` (`83d546a9…`), your two copies in `~/kept_for_user_2026-12-06/` (the same). The recovery index and the switch-save index: absent before and after.
- **Games and movies:** the stage-4 game ended by its owner (the emulator) with END → Don't Save; no SAVE pressed. Stage 3's and the repeat's movies stopped with the app's STOP. **Stage 5's movie was not ended by its owner:** the probe ended the emulator at the loss (the prompt's rule), and I stopped its leftover source with the app's own STOP call before the repeat (above).
- **The emulator:** powered off the ordinary way (`emu.sh stop`, "stopped") at 06:49:33Z; its adb server ended; never rooted; no `debug.privyhub.*` set; the test build already installed was used (not rebuilt). It never had a test pairing: no scripted device, no drop-in, no companion restart in this run (stage 7 not run).
- **Nothing left running:** no qemu, probe, side sampler, logcat, adb server on the emulator's port, or guard watch (pgrep and the listening ports read after).
- **The tree:** HEAD `d84c19d3`; this record added; nothing else changed by me.
- **Left outside the tree, not deleted:** `~/ntrig_scratch` (the probe's and the side sampler's lines, the run log, the guard's folder, the two emulator logs, the tables). The emulator's logs there name the movie (the app's own `Opening media:` line); the probe's lines hold no address or name.

## What I could not read, and why

- **A capture of the card's traffic** (did the router's replies reach the hub?): needs root (`tcpdump`). No sudo.
- **This boot's kernel lines** (r8169's watchdog, ASPM, link): `dmesg` refused ("Operation not permitted"); the system journal is not readable by this user.
- **The card's own counters** (pause frames sent and received, missed frames, ring): `ethtool` is not installed, and its counters need it. The PCIe link's ASPM state files are not there for this card; the kernel's ASPM policy reads `default`; the card's power control reads `on`.
- **The router's side** (its log, a block, its table): not reachable from the hub without its admin.
- **What the VPN daemon was doing**: its command is not installed for this user.
- **The emulator's own path as the app sees it after start**: the app writes `conn=` only at start (relayed); the hub's overlay is the only later word (direct).
