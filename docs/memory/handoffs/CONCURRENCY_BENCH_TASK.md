---
memory_schema: 1
as_of: 2026-12-04
status: TASK — written by session B (B331), not run. The concurrency bench for the user's contract of 2026-12-04 ("two game streams as the maxed out; usual activity is one game with up to 3 other non-gaming activities (4 total)"). Designed only; no real device, nobody playing, no save
---

# CONCURRENCY BENCH — one game plus up to three other things, then two games, on the hub alone

**The record's first line must say:** "THE BENCH, NOBODY PLAYING: one game + 1 / 2 / 3 others: fits / fits / … ;
two games light+light / light+heavy / heavy+heavy: fits / … — the first row that did not fit, and what ran out."
Record: `docs/memory/evidence/CONCURRENCY_BENCH_<date>.md`. No address, title, game id, path, pad id or serial in it.

## Rules (all of them, the whole run)
- Start only when nobody is playing (`/plugins/games/status` `active` and `paused` false) and read it again every
  60 s: if a game starts, both bench companions stop at once (no save) and the run ends as "stopped: someone played".
- Never between 03:45Z and 05:30Z; a run that cannot finish by 03:45Z does not start. Not during the 16:37Z catch-up.
- No save written: no SAVE, no state, nothing pressed. Everything runs from a scratch root (own HOME, data, logs,
  saves, states) on the main disk with `TMPDIR` there (the hub's /tmp is a small tmpfs). The user's save folders:
  listing and hashes read before and after, unchanged. The scratch goes at the end by the bench's own cleanup.
- The live companion stays running, idle and untouched: no restart, no drop-in, no line counted.
- **After:** both bench companions and every child gone, the ports free, the framebuffer back (read back), no audio
  sink left over, the scratch removed by the bench itself, `git status --short` as before.

## The cells (1 min to settle, then 10 min read; each once, in this order)
Light = SNES (Snes9x) or PS1; heavy = PS2 (PCSX2) or GameCube (Dolphin); named in the record by system only.
| # | game streams | other activities |
|---|---|---|
| 1 | one heavy | none (the baseline) |
| 2 | one heavy | a video |
| 3 | one heavy | a video + a second device's menus |
| 4 | one heavy | a video + menus + the guide's refresh (the contract's usual 4) |
| 5-7 | two: light+light, light+heavy, heavy+heavy | none |
| 8 (only if 7 fits) | heavy+heavy | a video |
**Video:** a paced reader takes one library video from the bench range server in 2 MB ranges at its own bitrate,
read-only. **Menus:** the library list and twenty covers every 2 s. **Guide:** a forced refresh every 2 min with
`PRIVYHUB_EPG_GRAB_NONET=1` (its start-up cost; nothing leaves the hub). Live TV plays on the device, not the hub.

## What is read (every 2 s unless said)
- **Each stream's own on-time measures:** the encoder's fps and speed (its log); the relay's per-second frame row;
  at the null far end: frames per second, the gap between frames (p50 / p99 / max), gaps of 100 ms or more, audio
  packets per second and their gaps; encoder restarts.
- **CPU by process** (each emulator, encoder, companion, the range server, the grab tree; `/proc/<pid>/stat`, and
  `tools/host_resource_sampler.py` as each stream starts it) and the whole hub. **GPU:** `gpu_busy_percent` every 1 s
  (drawing only). **Memory:** MemAvailable, swap-in. **Disk:** read MB/s, wait, busy for the library's disk and the
  system disk; the video reader's late ranges. Temperatures from the sampler.

## The bar for "fits" (every 10-s window of the 10 minutes)
Each stream: encoder ≥ 59.5 fps (≥ 59.4 for a 59.94 system), speed ≥ 0.99; at the far end p99 gap ≤ 25 ms, no gap
≥ 100 ms, 0 restarts, audio without a gap ≥ 100 ms; and within 2 % of cell 1 for the same system. The hub: CPU ≤ 75 %
of all threads on average and no window ≥ 90 %; GPU busy p95 ≤ 85 %; MemAvailable never below 1.5 GiB
(CAPABILITY_MODEL §6), no swap-in; the video never 2 s behind. Short of one = "does not fit: <what ran out>".

## What the hub lacks for this, and the smallest scratch way (bench only, nothing committed)
1. **A second encoder session and game state:** one companion holds one game, and a new stream start stops the old
   one. Two bench companions from a scratch copy, control ports 18765 and 18766 (as B318's test companion), their
   fixed stream ports (48100/48101/48102/48110) moved +1000 and +2000 in the scratch copy only, so neither touches
   the live companion's. Both without the recovery and ladder lines (a silent far end must not pause the game; the
   ladder held at its top, the worst case).
2. **A second screen to capture:** one X display, 1920x1080; two 720p windows overlap there, and no Xvfb is installed
   (it would draw in software anyway). Way: widen the display's framebuffer for the run (`xrandr --fb 2560x1080`),
   game B's window moved past the monitor's edge; the way back `xrandr --fb 1920x1080`, written first. First minute:
   one still grab of each window, neither black.
3. **A null far end:** a scratch script on the hub's loopback that takes each stream's video and audio ports, counts
   and timestamps, sends nothing back. No real device.
4. **Pads:** each bench companion makes its own four virtual pads with the same names; nothing is pressed; game B may
   see eight (written down, harmless here).
5. **The encoder block's own load** is not readable without root; read through fps and speed.
