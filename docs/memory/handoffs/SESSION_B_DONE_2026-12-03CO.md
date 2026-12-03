# SESSION B — done, 2026-12-03 CO (QUEUE_2026-12-03CO: B305-B312; read line about 06:10Z, no work 03:45-05:30Z)

**Finished:** 08:27Z, inside the 180 minutes. B305 to B312 in order (B307's runs ran beside B312's write-up).
**Record:** `evidence/B305_INAPP_LIVING_WITH_2026-12-03.md`.

**Checked first:** only `privyhub-companion`, `privyhub-diag` and the session-review timer active; **twenty-two**
`PRIVYHUB_*` lines (read; read again at the close: 22); `git status --short` clean but for the prompt files; nobody
playing (`active` and `paused` false).

**Rules kept:**
- No config, flag or drop-in of the live hub changed; no unit restarted; no sudo, no nft; the Opal untouched.
- **No adb to the onn or the tablet.** B306's one try (the far end of the onn's app node) was **refused by this
  session's permission layer before it ran**; not retried, not worked around. Nothing installed on either; **no device
  APK built** (nine x86_64 test builds, the emulator only).
- **The emulator under CM's rules:** about 25 streams, nobody playing read before each, each ended "Don't Save" (no
  user slot touched); its display size / density and the B312 properties set and reset; off at **08:19:04Z**, its adb
  server stopped. Its app left with the setting on and the Hub host `<hub>.local` (as CN left it).
- **Redact check OK** (`~/privyhub_toolchains/tmp/co_redact.py`) over the diff's added lines, the new files, the record
  and the handoffs; one address-like source comment reworded first. No address, MAC, SSID, endpoint, real serial, pad
  id, title, game id, game path, key or sign-in link written.
- **Goes live without a commit:** the hand-run tools read from the tree (`e3_state --check` reads `ok` true now).
- **Nothing deleted by hand.** Left under `~/privyhub_toolchains/tmp/`: `co_*` scripts, results, logs and nine test APKs
  (168 MB); `co_home_after_inapp.json` holds the menu's text with a game's title (outside the tree, never copied in).

## Items
- **B305:** 12-03's far end was the house's public address, the hub's own (the house one step beyond the Opal). The
  read counts it (`same_public`) and a private far end beyond the Opal (`beyond_upstream`), same 25 ms ping; a far phone
  reads away. Tests 12 + b289's 17. `OVERLAY_HOME_ON_TASK.md` (not run).
- **B306:** nothing scheduled needs the onn's adb; the hand-run checks say "the onn is on its own connection: not read
  over adb" and take the app's own report (its build, its APK hash from the next build); `e3_state --check` true. It
  read the rotated heartbeat logs too after the emulator's heartbeats filled the live one. Tests 12.
- **B307:** before, 3 of 5 Home-and-back froze; after, never frozen in 29 counted returns (21 picked up by themselves,
  8 ended with `resume_no_picture` and the resume prompt). Open: RESUME after the code during the hub's own stall
  recovery shows no picture (a hub keyframe). Without the node not shown (the emulator's direct path is refused by the
  hub). Tests 11.
- **B308:** scroll, buttons on screen, no keyboard, D-pad to every row and Cancel — at 1920×1080 (213, 320),
  1200×2000 (240, 320), 1280×720. Tests 2.
- **B309:** "Connected: <the hub's name>, through PrivyHub's own connection" (shown). In `B306B309B310Test`.
- **B310:** `stale_output_drops` / `queue_overflow_drops` on every heartbeat; a "late frames" column. Tests 10.
- **B311:** the trial: 3 draws, "not yet", no one left to draw. `HOME_TRIAL_OFF_TASK.md` (not run).
- **B312:** the 13 ms and the late frames placed (the socket queue and the node's bursts; the app's stages equal); five
  properties, absent = tonight's build, shown harmless (7 streams, no code). `ONN_INAPP_COST_TASK.md`. Tests 3.
- **Tests:** the new JVM tests 20, three runs, 0 failures; the hub's new tests (b305 12, b306 12, b310 10, b289 17)
  three runs; the whole JVM suite once **507, 0 failures**; the hub's suites covering a changed file once: 59 of 61 pass;
  `b71_disc_swap` and `input_hold_b8` fail the same at HEAD (older than tonight).
- **Paperwork:** the record; six KNOWN_ISSUES insertions; `logs/b305_git_status.txt`; one line in
  `SESSION_B_STATUS.txt`; this file, last (so not in the git-status log).

## Not done
- **B306's adb try** (refused by the permission layer): the onn's adb reach from the hub is unread. The user can run it.
- **B307 without the node** (not possible in the emulator); **RESUME after the code** in the hub's stall-recovery case.
- Anything on the onn: every app change is unbuilt for it (the next build and sitting).
- B312's candidates' effect on the onn (the task's); whether the node's Go runtime reads GOGC / GOMAXPROCS.
