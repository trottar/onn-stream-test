# SESSION B — done, 2026-12-04 CV (QUEUE_2026-12-04CV: B340-B341; read line 23:21Z, limit 00:06Z)

**Finished:** about 23:27Z (minute 6), inside the 45 minutes and outside the nightly window.
**Record:** `evidence/B340_MENU_LISTENER_2026-12-04.md`.

**The marks** (minutes from the read line): reading done and the first edit at about minute 2; B340 built with its
tests (three runs, the whole JVM suite once) by about minute 5; B341 by minute 6. None missed.

**Checked first:** only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer. **Twenty-one**
`PRIVYHUB_*` lines, read (no cast line); 21 again at the close. `git status --short` clean (the prompt files are
ignored). Nobody playing, and the same at the close. `git log` since `ac6df7cd` read (11 commits: the G6 handheld
work and its builds, the next-build sitting, queues CT/CU/CV, B332-B339, the cast proof and its rerun); nothing of it
undone. The handheld layouts (G6-PHONE1/2) untouched: B340 changes no screen, only when the listener runs.

**Rules kept:** no config, flag or drop-in of the live hub changed; no unit restarted; no adb; nothing installed; no
APK assembled (the JVM tests compile the app's code only); the emulator not used; no sudo, no nft; the Opal
untouched; no second companion. The app's cast side is still shown only when the hub's status carries `cast`; an
older hub (no `cast`) never starts the listener, as before. No address, title, game id or path in any record.

**Done:**
- B340: `streaming/Cast.kt` (`MenuListener`), `MainActivity.kt` (the events wired through `castApply`). New
  `B340MenuListenerTest` 13 tests, three runs OK; with REFRESH and connection-up undone, 3 of them fail. Whole JVM
  suite once: 585 / 0.
- B341: `handoffs/CAST_PROOF_TASK.md` part two, 22 lines inserted, 0 removed; not run.
- Redact check OK on every file written or changed (the `.kt` files and MainActivity's added lines checked directly:
  the tool's list skips `.kt`).
- `KNOWN_ISSUES.md` one line inserted; `logs/b340_git_status.txt`; `SESSION_B_STATUS.txt` one line.

**Not done:** B340 on any device (B341's emulator check, then the TV box). The builds the proof needs don't exist yet:
they come from the commit that holds B340.

**Left on disk, not deleted:** in `~/tmp_b336`, copies of `MainActivity.kt` and the proof task from before the edits,
beside CU's leftovers.
