---
memory_schema: 1
as_of: 2026-11-30
status: EVIDENCE — queue BY (B237-B239), session B, software only. Read line 00:52:11Z, limit 02:52:11Z. Nothing adopted; nothing committed; nothing installed; no APK built; no unit restarted; no adb.
---

# B237 the device in the table, every statistic again by device; B238 the groundwork for one build; B239 session A's task (2026-11-30)

1. **The onn alone** (186 play sessions, 14.1 h, 11-03 → 11-26): late frames median **6.99 a minute, p90 15.8**; 55 bad (2 of its 50 of 5 min or more). At home 136, away 47 (all direct, 45 of them in W46). **Not better away, and not better by week:** home 6.7 / 8.9 / 6.8 / 4.3 in W45-W48; away 6.8 in W46, then one session a week.
2. **The tablet alone** (159, 10.0 h, 11-19 → 11-29): median **0.0, p90 1.5**; 4 bad (none of 5 min or more); 152 away, 7 at home.
3. **What of BV stands:** the hub on time (186 of 186, 159 of 159); the lateness is the onn's (40 of its 55 bad; the link 15); the ladder never reads late frames; the 11-22 and 11-26 readings (both the onn's); short sessions worse a minute.
   **No longer stands:** the 2.45 median (it fits neither device); "better away from home"; the away bad shares (12 % / 6 %); PS2 one pad away 0.0. All of those were the tablet.
   **Now not known:** whether more pads make the onn later; the onn's away trend after W46.
4. **For the onn, late frames do not rise with the rung.** Sessions of 5 min or more, with the same pads:
   - at home, at 7000: 2.38 (two pads, n 20);
   - away, top rung 7000: 2.76 (n 5);
   - away with one pad: 2.45 to 3.19.

   The away sessions that stayed at 4000 are the worst (13.6), but short (median 101 s): the ladder had not climbed yet.
5. **The step hold's replay:** 69 of its 75 blocked steps were the onn's (28 of 33 sessions; 4,696 of 4,952 s a rung lower). The tablet had 6.
6. **The proposals, made again per device:** one, the onn's ("PS2 with 3-4 pads: hold the ladder"). Its numbers are now 12.5 against 5.33 (BV's 0.32 was the tablet's). The tablet has none.
7. **The table:** every row has `device_class`, `screen`, `device_from` and `app_version`, by a rule written in the tool. The old file is set aside. The review scores like with like (same device, then the same system and pads).
8. **B238, the app** (shared code; the TV screen unchanged but the Diagnostics title):
   - versionName is the commit's short hash (`8d2d101f+dirty` in this tree), versionCode the commit count (355);
   - every report carries `app_version`, `app_version_code`, `device_class`, `screen` and `debug_properties`; every heartbeat carries the first three;
   - a touch press is now noted for press timing.
9. **B238, the hub:** the heartbeat keeps the three fields (each checked), the keeper's row carries them, and the table reads them. Old and new app against old and new hub all work (tested). Nothing is live until the next install and the next companion restart.
10. **Tests:** the new ones OK in three runs (11 + 6 Python, 7 JVM). The old ones once: 401 JVM (58 suites) OK; 48 Python suites, 45 OK. Three fail exactly as they do at HEAD (`b71_disc_swap`, `input_hold_b8`, `test_c3_f1_recovery_restart`); not changed. B239: `handoffs/ONE_BUILD_TASK.md`, not run.

## B237 — the device in the table

**THE DEVICE RULE** (`tools/session_review.py` docstring and `device_fields`; `device_from` names the line used):
1. the report's own `device_class` / `screen` (B238 builds): "report";
2. else the heartbeat rows' own fields: "heartbeat";
3. else a `handheld` block → the tablet on the handheld screen ("rule: handheld block"); else the decoder's name: `OMX.Exynos…` → the tablet on the TV screen, `c2.realtek…` → the onn on the TV screen ("rule: decoder name");
4. else empty ("not known").

A class only: never a serial or a model string. Values outside "tv" / "handheld" are not taken.

**The table brought up to date once** (`add-device`, 00:56Z; the old file copied aside first as `logs/session_review/sessions.jsonl.before_b237_set_aside`; the new one in one rename, only if the table had not changed; refuses while live, in the nightly window, or a second time). 2,308 rows:

| device_from | device | rows | play |
|---|---|---|---|
| rule: decoder name | the onn | 1,178 | 186 |
| rule: handheld block | the tablet (handheld screen) | 283 | 158 |
| rule: decoder name | the tablet (TV screen) | 2 | 1 |
| not known (no decoder name in the report, or heartbeat rows only) | — | 30 | 1 (a GameCube heartbeat-only stream, 11-26) |
| not known (launch only) | — | 815 | 0 |

- An ingest into a copy of the table afterwards added nothing; the daily `catchup` fills the columns from now on.
- `proposals.jsonl` was set aside the same way (`.before_b237_set_aside`) and rewritten with the per-device set.
- `logs/session_review.jsonl` (the past reviews) is not rewritten; reviews from now on are scored per device.

### The onn and the tablet, side by side (play sessions; late frames a minute p50 / p90, n)

| | the onn | the tablet |
|---|---|---|
| all | 6.99 / 15.8 (186) | 0.0 / 1.5 (159) |
| by week | W45 6.51 (37), W46 7.62 (81), W47 7.0 (52), W48 4.42 (16) | W47 0.0 (81), W48 0.0 (78) |
| home, by week | 6.66 / 8.91 / 6.78 / 4.33 (36 / 36 / 49 / 15) | W47 2.79 (7) |
| away, by week | W46 6.82 (45), W47 18.16 (1), W48 15.92 (1) | W47 0.0 (74), W48 0.0 (78) |
| by path | home 6.99 (136), direct 7.26 (47) | home 2.79 (7), direct 0.0 (100), relayed 0.0 (52) |
| by pads | 1: 6.19 (54), 2: 6.8 (101), 3: 8.31 (23), 4: 7.2 (8) | 1: 0.0 (158), 2: 1.54 (1) |
| by system | PS1 7.5 (103), PS2 6.13 (63), N64 7.28 (16), SNES 14.1 (2) | PS2 0.0 (155), PS1 0.0 (3), SNES 0.0 (1) |
| by top rung | 4000 13.88 (19), 5000 4.87 (10), 5500 2.59 (4), 6000 4.04 (4), 7000 6.76 (146) | 4000 0.0 (85), 5000 0.0 (48), 5500 0.0 (12), 6000 0.14 (4), 7000 1.36 (10) |
| by length | under 5 min 8.59 (136); 5-15 min 2.75 (39); 15-30 min 2.76 (11) | under 5 min 0.0 (125); 5-15 min 0.0 (32) |
| PS2 away by pads | 1: 7.26 (31), 2: 6.34 (11), 3: 15.6 (2), 4: 15.9 (1) | 1: 0.0 |
| bad | 55 of 186 (home 28 %, away 36 %) | 4 of 159 (home 1 of 7, relayed 3 of 52, direct 0 of 100) |
| bad of 5 min or more | 2 of 50 | 0 of 34 |
| whose (bad) | the onn 40, the link 15, the hub 0 | the tablet 2, the link 2, the hub 0 |
| the hub on time | 186 of 186 | 159 of 159 |

**The worst ten of 5 min or more:**
- **The onn:** led by 11-22 19:27Z PS2 (18.2 a minute; the link, loss after FEC 1,124 a minute) and 11-26 07:10Z PS2 with four pads (15.9). Then eight sessions of 5.5-9.2, seven of them away in W46, at the top rungs 5000-7000.
- **The tablet:** its worst is 5.07 (11-24, relayed); the other nine are 0.3-2.8.

The full tables: `python3 tools/session_review.py report --device tv` (and `handheld`, `all`).

### For the onn alone: do late frames go with the rung? (5 min or more; late frames a minute p50, n)

| pads | home, at 7000 | away, top 4000 | away, top 5000-6000 | away, top 7000 |
|---|---|---|---|---|
| 1 | 0.93 (1) | — | 2.45 (9) | 3.19 (4) |
| 2 | 2.38 (20) | 18.16 (1, the 11-22 link session) | 6.34 (3) | 2.76 (5) |
| 4 | 3.12 (3) | — | 7.62 (1) | 15.92 (1, 11-26) |

- Under 5 min: home 8.41 (112), away top 4000 13.6 (18, median 101 s long), away top 5000-7000 4.01 (5).
- The ladder climbs only after time, so a short away session stays at 4000. And the first 10 s carry most of the late frames (BV). Short sessions explain the 4000 row.
- **No sign that a higher rung makes the onn later.** Not known for three or four pads away (n 1-2).

### BV (B227) line by line

| BV said | by device | now |
|---|---|---|
| 346 play, median 2.45, p90 12.6; 59 bad, 2 of 84 of 5 min+ | the onn 6.99 / 15.8, 55 bad (2 of 50); the tablet 0.0 / 1.5, 4 bad (0 of 34) | **does not stand** as either device's figure |
| better away from home since W46, flat at home | the onn's away: 6.82 (W46, n 45), then one session a week; the onn at home flat (6.7 / 8.9 / 6.8 / 4.3); the 0.0 away in W47-W48 is the tablet | **better away: does not stand**; flat at home stands for the onn |
| home 27 % bad against away 12 % direct, 6 % relayed | the onn: home 28 %, away (direct only) 36 %; relayed sessions are all the tablet's | **does not stand** |
| PS2 away: one pad 0.0, two 6.3, three-four 15.6-15.9 | the onn: 7.26 / 6.34 / 15.6 (2) / 15.9 (1); the one-pad 0.0 was the tablet | one against two **does not stand**; three-four **not known** (n 3) |
| short sessions look worse a minute | the onn: under 5 min 8.59; 5 min or more 2.6-3.4 | **stands** |
| the hub on time 346 of 346 | 186 of 186, 159 of 159 | **stands** |
| the lateness is on the onn; bad: the onn 42, the link 17 | the onn 40, the link 15; the tablet 2, the link 2 | **stands**, with 2 of the 42 the tablet's |
| 83 % of late frames the onn's decoder itself (codec_ms) | not recomputed by device here | **not re-checked** (the tablet adds few late frames) |
| the ladder never reads late frames | the hub's, not a device's | **stands** |
| likely, more pads make the onn later | the onn: 1: 6.19, 2: 6.8, 3: 8.31, 4: 7.2; no steady rise | **now not known** |
| 11-22 19:27Z the link; 11-26 the onn's decoder and the pauses | both the onn's sessions | **stand** as written |
| proposal: PS2 three-four pads hold the ladder (12.5 against 0.32) | the onn: 12.5 (6) against 5.33 (57) | **stands, weaker** (still over twice) |

### The step hold's replay, per device (`tools/step_hold_replay.py`, a device column and table added)

| device | sessions | steps up (flag absent) | steps up (flag on) | blocked | sessions with a blocked step | seconds a rung lower |
|---|---|---|---|---|---|---|
| the onn | 186 | 71 | 63 | 69 | 28 | 4,696 |
| the tablet | 159 | 98 | 96 | 6 | 5 | 255 |
| not known | 1 | 0 | 0 | 0 | 0 | 0 |

All: 167 recorded steps up; 169 replayed (131 at the recorded time); 75 blocked (65 delayed, median 20 s; 10 never taken). The hold acts almost only on the onn: the onn is starved away from home, the tablet hardly ever.

## B238 — the groundwork for one build (no APK built)

| Where | What |
|---|---|
| `PrivyHub/app/build.gradle.kts` | versionName = `git rev-parse --short=8 HEAD` + "+dirty" when `git status --porcelain` shows anything; versionCode = `git rev-list --count HEAD`; "unknown" / 1 without git; `buildConfig = true` |
| `streaming/BuildIdentity.kt` (new) | the device class (leanback → "tv"; a touchscreen without it → "handheld"; else none, the key left out); the 21 `debug.privyhub.*` names; set ones listed with the value only when a plain token of 24 characters or fewer, else "set"; the heartbeat's encoded fields |
| `NativeStreamActivity.kt` | the report: `app_version`, `app_version_code`, `device_class`, `screen`, `debug_properties`; the heartbeat: `app_version`, `device_class`, `screen`; `gameScreen` "tv" (a hook) |
| `HandheldStreamActivity.kt` | `gameScreen` "handheld"; the touch event's own time handed to the write it caused |
| `NativeControllerSender.kt` `writePlayerState` | a write that changes the state is an event for press timing (a button newly down is a press), only with `debug.privyhub.press_timing=1` (BW's property); absent: nothing noted |
| `diagnostics/DiagnosticsActivity.kt` | the title's second line, "App version <name> (<code>)". The app showed no version anywhere before. |
| `companion/games/native_stream_heartbeat.py`, `companion/plugins/games.py` | `IDENTITY_FIELDS`; each checked (a hash of 7-40 hex characters with "+dirty", or "unknown"; "tv" / "handheld"); a bad value is dropped |
| `tools/diag_read.py` | the keeper's session row: the three keys from the session's report when it has them (no key otherwise, as before) |
| `tools/session_review.py` | reads them (THE DEVICE RULE's lines 1-2, `app_version`) |

**Tests:**
- `PrivyHub/app/src/test/java/streaming/B238BuildIdentityTest.kt` (7): the version against git; the class by feature; the encoding; the properties, with the list checked against every literal in the source; the touch press noted only with press timing, only on a change, at the touch's own time.
- `tests/b238_one_build/test_identity_hub.py` (6) on the real route:
  - the four pairings (HEAD's companion from `git archive`, and this one): every heartbeat accepted; an old app's row on the new hub is HEAD's row;
  - bad values dropped;
  - the report kept whole;
  - the keeper's row (checked through its expression, not a full keeper run);
  - HEAD's table reading a new report: ingested as today, without a device column.
- `tests/b237_device/test_device.py` (11).

## Files changed (uncommitted)

`tools/session_review.py`, `tools/step_hold_replay.py`, `tools/diag_read.py`, `companion/games/native_stream_heartbeat.py`, `companion/plugins/games.py`, the six app files above, the three new test files, `handoffs/ONE_BUILD_TASK.md`, `CURRENT.md` (the installed-where table), `KNOWN_ISSUES.md` (one insertion), this record.

**Outside git:**
- the live table and proposals rewritten, with the old files set aside;
- `~/b237_report_{tv,handheld,all}.md`, `~/b237_replay.md` and `~/b237_old_suites.txt` (scratch);
- `~/b237_tmp/`, used as TMPDIR for the tests: about 200 leftovers from the old suites, and HEAD's tree for the three failure checks.

Nothing was deleted. One empty folder, `/tmp/b237`, was made by mistake and left.
