---
memory_schema: 1
as_of: 2026-11-30
status: EVIDENCE — session A, with the user, the onn at home, 19:48-20:06Z. handoffs/ONN_BACKGROUND_TASK.md run in its order to §2, then STOPPED as the prompt says: the stop list from the first game held nothing stoppable (every process named was the onn's own system, refused by the never-touch rule or not an app), so §3 (the quiet switch, the second game) was not run. The way back taken: the sampler off, twenty-one lines. Nothing stopped on the onn; nothing adopted; nothing committed.
---

# ONN BACKGROUND — what else runs on the onn during a game, and the quiet switch (2026-11-30)

1. **One normal game** with the sampler on: PS2, 19:53:28-20:02:56Z (568 s), one pad, played. The user: "Done, played pretty smooth".
2. **What else ran on the onn during it, by kind: the system only.** The others used **98 % of one core at the median (p90 100 %)**; the app itself 119 %.
3. Of the others' CPU, the eight largest a sample (76 % of it) were all the system's own work for the game: the hardware video decoder's service 21 % of a core, the software codec 11 %, the screen's compositor 10 % + 7 %, sound 6 % + 6 %, the system server 4 %, Bluetooth (the pad) 4 % + 4 %. The other 24 % (about 23 % of a core) was spread below the eighth place (under about 5 % each a sample) and is **not named** by the sampler.
4. **No app** — the launcher, an app store, a media app, the screensaver, the voice search — was among the eight largest in any sample during the game (at the home screen before it, the launcher was first at 52 %).
5. Memory available at least 648 MB; no low-memory kills; thermal 0; the app's socket dropped nothing (0). Network: the onn's total only (no bytes by app on this kernel), at most 10.1 Mbps, 693 MB over the game.
6. **The stop list, proposed by §2's rule: nothing to stop.** Of the eleven names, ten were refused by the never-touch rule (the system; Bluetooth; not a package name — two of these are kernel threads). The eleventh, a system process (the software codec), passed the rule by its dotted name: a gap in the rule, shown, not proposed — it is not an app and stopping it is not offered.
7. **So §2 did not go as written** (no list to agree to; the quiet switch with an empty list does nothing, and a second game would compare a change that did not happen). Stopped before hand step 3; the user was not asked to agree to a list or play a second game.
8. **The way back:** `onn-sampler.conf` moved to `~/privyhub_dropins_off/`, daemon-reload, one restart 20:05:07Z with no game running; twenty-one lines, the three PrivyHub units as before. The quiet switch was never on; `data/onn_quiet_packages.txt` never written.
9. The game's own figures (one session, n 1, for the history): late frames 5.3 a minute; lost 19.2 a minute (none in resyncs); 7.0 unrecoverable FEC groups per 10 min; press to shown p50 67.2 / p95 110.8 ms; 624 refreshes missed a minute, 3.4 % of gaps over 50 ms; the panel at 59.94 Hz.
10. **For Cowork:** the onn's load during a game is the game's own decoding, display, sound and pad; what is left to try on the onn is the app's own thread priorities (B246's design), not stopping other apps. The sampler names only the eight largest a sample; naming the tail needs every process logged (not built).

## Before anything (19:48-19:52Z)
- 19:48Z: outside 03:45-05:30Z. `git status --short` empty at HEAD `aa20720b`; `PRIVYHUB_ONN_QUIET` in `companion/onn_background.py` (2).
- Active: `privyhub-companion`, `privyhub-diag`, the `privyhub-session-review.timer`; nothing else of PrivyHub's. No game running.
- The companion: twenty-one drop-ins, twenty-one lines.
- The onn: one device. The app read back: one path, `sha256sum` `e74c1ade…` (D), versionName 2cf187c6, versionCode 360.
- `debug.privyhub.press_timing` = 1 and `debug.privyhub.shown_pace` = 1 (already set; not set again). `loss_guard` empty.
- The display at the start: the onn asleep (screen off), so Android reported only a fallback mode (1920 x 1080, "59.0"). Read again once awake (below).

## 0. The way back (written before any change)
- Each switch is its own drop-in in `~/.config/systemd/user/privyhub-companion.service.d/`: `onn-sampler.conf`
  (`PRIVYHUB_ONN_SAMPLER=1`), `onn-quiet.conf` (`PRIVYHUB_ONN_QUIET=1`).
- **Off** = the drop-in moved to `~/privyhub_dropins_off/` (made if missing), `systemctl --user daemon-reload`, one
  `systemctl --user restart privyhub-companion` with no game running; the lines counted again (twenty-one with both off).
- The quiet switch only runs `am force-stop` at a session's start: nothing on the onn is uninstalled or disabled. A
  stopped app starts again when opened or when the onn restarts. **Nothing on the onn needs undoing.**
- The git-ignored list `data/onn_quiet_packages.txt` is written only after the user's reply to hand step 3; with the
  quiet switch off it is never read (it may stay; nothing reads it).
- Counts: if a switch is kept, the adopted line count moves in `tools/e1_suite.py` (ADOPTED and its preflight),
  `tools/party_add_game.py` BARS, the tests' made-up folders and CURRENT.md's table — counts only.

## 1. The sampler on (19:51-19:52Z)
- 19:51:45Z, after the user's "go": the onn awake; `dumpsys display` active mode 1920 x 1080 at **59.9402 Hz** (the default mode).
- `onn-sampler.conf` written (`PRIVYHUB_ONN_SAMPLER=1`), daemon-reload, one restart 19:51:54Z with no game running: active;
  twenty-two drop-ins, twenty-two lines. `adb devices`: one device.
- **The live read proved before play** (two direct reads 15 s apart into `~/onn_bg_work/proof_samples.jsonl`, not the
  session log; the onn on its home screen): both rows whole; memory available 769 / 764 MB; thermal 0; kills 0;
  the onn's network 2.9 kB/s; `other_net_bytes_per_s` **null: this onn's kernel gives no bytes by app**, so the
  network is the device's total only. At the home screen the others used
  113 % of one core (the launcher 52 %, the system 27 + 7 + 6 + 6 %, other apps 7 + 2 + 2 %).

## The first game (19:53-20:03Z)
- The user's reply: "Done, played pretty smooth". The system was not in the reply; it is read from the hub: PS2.
- `logs/games/onn_samples.jsonl`: 38 rows, 0 errors, 37 with differences (15.5-16 s apart), from 19:53:28 to 20:03:11Z.
- The table's row (`tools/session_review.py ingest --table ~/onn_bg_work/sessions_copy.jsonl`, a copy; the hub's own table untouched):

| column | value |
|---|---|
| onn_sample_rows / errors | 37 / 0 |
| onn_app_cpu_p50 | 119.2 |
| onn_other_cpu_p50 / p90 | 97.8 / 100.2 |
| onn_mem_available_min_mb | 648 |
| onn_lmk_kills | 0 |
| onn_other_net_mb | empty (not readable by app on this onn) |
| onn_net_max_kbps | 10,117 |
| onn_thermal_max_sampled | 0 |
| onn_top_other_kinds | the system 73.6 |
| onn_app_udp_drops | 0 |
| display_* | empty (D predates B247; expected) |

**Each other process's CPU over the game** (% of one core, averaged over 589 s of differences; from the names in the log):

| share | kind | what it is |
|---|---|---|
| 21.4 | the system | the hardware video decoder's service |
| 10.7 | the system | the software codec service |
| 10.4 | the system | the screen's compositor |
| 6.8 | the system | the display hardware's composer |
| 5.6 | the system | the sound server |
| 5.6 | the system | the sound hardware's service |
| 4.4 | the system | the system server |
| 3.9 | the system | the Bluetooth hardware's service |
| 3.5 | the system | Bluetooth |
| 0.1 | a kernel thread | the CPU frequency governor |
| 0.1 | a kernel thread | the memory reclaimer |
| ~23 | not named | below the eighth place in each sample |

**The never-touch rule on each name** (`companion/onn_background.py` `never_touch`): the four hardware services (refused, "the system"); Bluetooth (refused, "Bluetooth and input"); the compositor, the sound server, the system server and both kernel threads (refused, "not a package name"); the software codec service: **not refused** (its name has dots) — a gap in the rule; not an app, not proposed.

**The game's own figures** (the onn's report, `decoder_sessions`; the table copy):

| | first game |
|---|---|
| length | 568 s |
| late frames a minute | 5.3 (50) |
| lost a minute (in resyncs) | 19.2 (0) |
| unrecoverable FEC groups / 10 min | 7.0 (40) |
| press to shown p50 / p95 | 67.2 / 110.8 ms (129 presses) |
| refreshes missed a minute; share over 50 ms | 624; 3.4 % |
| the others' CPU p50 / p90; memory min; kills; network max | 98 / 100 %; 648 MB; 0; 10.1 Mbps |

## Stopped; the way back (20:05Z)
- The prompt: "If any step does not go as written: stop, take the way back, say why." The stop list had nothing to propose.
- `onn-sampler.conf` moved to `~/privyhub_dropins_off/`; daemon-reload; one restart 20:05:07Z with no game running: active,
  twenty-one drop-ins, twenty-one lines, no `PRIVYHUB_ONN_` line. Active: the companion, diag and the review timer only.
- Not run: §3 (the quiet switch, the second game), the side by side, hand steps 3-5. Nothing stopped on the onn.
- No counts changed (nothing kept). Nothing else changed on the hub.

## Outside git
- `~/onn_bg_work/` (the two proof reads, the table copy, the summary script). `~/privyhub_dropins_off/onn-sampler.conf`. Nothing deleted.
- The rows naming processes stay in the git-ignored `logs/games/onn_samples.jsonl`.
