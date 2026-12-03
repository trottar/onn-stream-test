# SESSION B — done, 2026-12-03 CN (QUEUE_2026-12-03CN: B301-B304; read line 02:53:27Z, no work 03:45-05:30Z)

**Finished:** about 03:17Z, before 03:45Z. B301, B302, B303, B304 in order; B303's emulator proof after B304's first
text (the task's §0 updated with it).
**Record:** `evidence/B301_CHECK_BAR_AND_INAPP_STREAM_2026-12-03.md`.

**Checked first:** only `privyhub-companion`, `privyhub-diag` and the session-review timer active; **twenty-two**
`PRIVYHUB_*` lines (read; 22 drop-ins); `git status --short` clean, HEAD `3a1871fd`; nobody playing (`active` and
`paused` false).

**Rules kept:**
- No config, flag or drop-in of the live hub changed; no unit restarted; no sudo, no nft; the Opal untouched.
  **No adb to the onn or the tablet**; nothing installed on either; **no device APK built** (the test APK is x86_64,
  `85c9799a…`, installed only in the emulator).
- **The emulator, for B303's proof only, under CM's rules:** started 03:04Z after reading nobody was playing (and before
  each restart and the stream); **one stream** (03:13:29Z, 69 s), "Don't Save", the game ended, **no save written, no
  slot touched**; **off at 03:15:18Z**, its adb server stopped. Its display density lowered for the settings dialog's
  one step and reset. Left in its app: the new setting on, the Hub host the hub's name + `.local`, CM's companion name;
  its node still signed in.
- **Redact check: OK** (`~/privyhub_toolchains/tmp/cn_redact.py`: CM's check — addresses, MACs, sign-in links, game ids,
  serials, client ids, the overlay's names — plus the 4 pad ids in the onn's heartbeats, the library's 280 titles and game
  paths) over the record, this file, every added line of the tree's diff, the new files and the git-status log. No address, MAC, SSID, endpoint, real serial, pad id, title, game id, game path, key or
  sign-in link written. The hub's name was read into variables for the emulator's settings, never printed into a file.
- **Goes live without a commit:** nothing (app code only; the next build).
- **Nothing deleted by hand.** Left under `~/privyhub_toolchains/tmp/`: `cn_b301_read.py` and its rows
  (`cn_b301_rows.json`), `cn_focus.py`, `cn_redact.py`, the test runs' output (`cn_jvm_*.txt`), the build log
  (`cn_build_x86.log`), the test APK (`cn_test_x86_64.apk`), the stream's result (`cn_run_b303.jsonl`,
  `cn_run_b303_err.txt`). `PrivyHub/app/build/` holds the incremental x86_64 build (git-ignored).

## Items
- **B301:** the bar from the onn's own F streams (paths from the hub's audit rows): 79.7 % at 60 s, 80.6 % at 84 s,
  82.0 % at 120 s, no picture gap over 2 s; **tonight's 87.6 % (86.3 % at 60 s) passes**; the old 90 % fails 6 of 7 F
  streams at 60 s. The ~480 = the pacer's catch-up drops (481, in `frame_pace`); `frame_ledger` added to the report
  (`streaming/FrameLedger.kt`, the decoder's `ledger()`, three new counters: queue rejected, input too big, release
  failed). Test `B301FrameLedgerTest` 5.
- **B302:** tonight against 12-02 21:08Z, minute for minute: shown 86.0 / 90.8 % and 93.0 / 98.1 %; arrivals over 50 ms
  2.65 / 1.49 % and 1.00 / 0.22 %; loss, the hub's rate and press to shown the same. The overflows (59 a minute)
  likely the in-app node's own work on the TV's processor; not proven; candidates listed, none made.
- **B303:** "Use PrivyHub's own connection" beside the Hub host; stored; off by default; the property still decides;
  `overlay_decided_by`. Test `B303OwnConnectionSettingTest` 5. **Shown in the emulator** across two restarts with no
  property: a stream through the in-app node, direct, `overlay_decided_by: setting`.
- **B304:** `handoffs/ONN_OVERLAY_IN_APP_TASK.md` rewritten (fourth try): §0 tonight's result, §4 the onn's bar,
  §6 the stored setting at the close; the third-try text below the line (with the second and first).
- **Tests:** JVM `B301FrameLedgerTest` 5 and `B303OwnConnectionSettingTest` 5, three runs, 0 failures; the old suites
  once: the whole JVM suite **487, 0 failures** (`B288OverlayInAppTest`'s line on the old `lazy` read moved to the new).
- **Paperwork:** the record; three KNOWN_ISSUES insertions; `logs/b301_git_status.txt`; one line in
  `SESSION_B_STATUS.txt`; this file, last (so not in the git-status log).

## Not done
- Anything on the onn: the ledger, the setting and the bar are unrun there (the next build and sitting).
- The emulator proof used a `.local` Hub host to make the hub's name silent (in the emulator the plain name answers
  locally and value `1`'s rule rightly goes direct); the onn with the Tailscale app off is not the same network.
- The menu's first load before the node is up ("Companion unreachable" until Refresh) found, not fixed.
- The settings dialog's Save below a 720-px screen found, not fixed (reached on the onn by the D-pad).
- B302's candidates (the node's GC and cores, thread priorities, a larger input queue) not made: each needs a device.
- A tool that reads the bar from a report (today read by hand from §4's numbers) not written.
