---
memory_schema: 1
as_of: 2026-11-30
status: TASK HANDOFF — session A, on the user's go, the onn at home. Written by session B (queue CB, B246); NOT RUN. Measure what else runs on the onn during a game; on the user's word stop the non-critical part of it; compare. Read first evidence/B246_ONN_BACKGROUND_AND_WAITS_2026-11-30.md
---

# ONN BACKGROUND — measure, then quiet, the onn's other apps

**Before anything:** queue CB committed; `git status --short` empty; no game running; only `privyhub-companion` and
`privyhub-diag` active (and the session-review timer); the companion's lines counted (twenty-one on 2026-11-30). Else
stop and say so. No address, serial, pad id, title or game path in the record; **other apps are named only in
git-ignored files (logs/, data/); the record names them by kind** ("the launcher", "an app store", "a media app").

## 0. The way back, written first
- Each switch is its own drop-in in `~/.config/systemd/user/privyhub-companion.service.d/` (`onn-sampler.conf`,
  `onn-quiet.conf`); off = the drop-in moved to `~/privyhub_dropins_off/`, `systemctl --user daemon-reload`, one restart
  with no game running; the lines counted as before.
- The quiet switch only force-stops (`am force-stop`): **nothing is uninstalled or disabled**; a stopped app starts
  again when it is opened or the onn restarts. Nothing on the onn needs undoing.

## 1. The sampler on, and one normal game
- `PRIVYHUB_ONN_SAMPLER=1` (drop-in), daemon-reload, one restart, no game running. Read `adb devices`: one device.
- The user: one normal game, 10 minutes (hand step 2). `logs/games/onn_samples.jsonl` gains a row every 15 s;
  `error` rows counted (an adb failure costs a row, never the session).
- Read, from the rows of that session: the app's CPU (% of one core), the others' CPU p50 / p90, memory available
  (min), low-memory kills, network (the device's total; by app only if the onn's kernel gives it: `other_net_bytes_per_s`
  null means it does not), thermal; and, from the names in the log, each other process's CPU share over the session.
  The table's columns (`tools/session_review.py ingest --table <a copy>`): `onn_other_cpu_p50/p90`,
  `onn_mem_available_min_mb`, `onn_lmk_kills`, `onn_other_net_mb`, `onn_top_other_kinds`.

## 2. The stop list, proposed by kind with each one's cost
- From §1: every package whose processes used CPU or network during the game, sorted by CPU, each with its kind and
  what stopping it costs the user (e.g. "an app store: its updates wait until it is opened"; "a media app: its next
  open is a cold start, a few seconds"; "the launcher's recommendations: refreshed later"). The never-touch rule
  (`companion/onn_background.py` `never_touch`) is run on each; any it refuses is shown as refused, with why.
- Written to `data/onn_quiet_packages.txt` (git-ignored) only after hand step 3's reply, exactly the packages the user
  agreed to.

## 3. The quiet switch on, a second game, side by side
- `PRIVYHUB_ONN_QUIET=1` (drop-in), daemon-reload, one restart, no game running (the sampler stays on).
- The user: a second normal game, 10 minutes, the same system and place if possible (hand step 4).
  `logs/games/onn_quiet.jsonl` says what was stopped and refused at the start.
- **Side by side**, the two sessions: late frames a minute, loss and unrecoverable FEC groups, press to shown p50 /
  p95 (press timing is on), shown pace (refreshes missed a minute, the share over 50 ms), the onn's own load
  (the others' CPU, memory available, kills, network). Nothing is called better or worse on one pair of sessions:
  the record says "one pair, n 1".

## 4. After
- Hand step 5: keep or remove each switch. Removed = §0.

## Hand steps for the user (one line each; the reply must contain what is named)
1. "Go": the onn at home, no game running, the hub may restart now and twice more. **Reply: "go".**
2. Play a normal game for 10 minutes, then end it. **Reply: "done", the system you played, and anything you noticed.**
3. Here is the proposed stop list, by kind, with what each costs. **Reply: "yes" to all, or the ones to leave out.**
4. Play a second normal game for 10 minutes (the same system and place if you can), then end it. **Reply: "done" and whether it felt different.**
5. Keep the sampler and the quiet switch on? **Reply: "keep both", "keep the sampler only", or "off".**

## The record
`evidence/ONN_BACKGROUND_<date>.md`: ten lines first (what ran by kind, what was stopped, the two sessions side by
side, the user's lines), then the tables; KNOWN_ISSUES insertions only; nothing committed but on the user's word.
