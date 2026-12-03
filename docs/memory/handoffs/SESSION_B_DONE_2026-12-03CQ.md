# SESSION B — done, 2026-12-03 CQ (QUEUE_2026-12-03CQ: B318-B322; read line 20:19:19Z, limit 23:19Z)

**Finished:** about 22:00Z, inside the 180 minutes. **The marks:** the hub's half tested by 20:21Z (minute 2), the app's half
by 20:25Z (minute 6), the returns counted by 21:20Z (minute 61) — on the live path without the flag, after the test companion
was stopped at its 40-minute bound (20:26-21:06Z, one more try at 21:20Z). **Record:** `evidence/B318_HOME_AND_BACK_BUILT_2026-12-03.md`.

**Checked first:** only `privyhub-companion`, `privyhub-diag` and the session-review timer active; **twenty-two** `PRIVYHUB_*`
lines (read; read again at the close: 22); `git status --short` clean (CP committed); nobody playing (`active` and `paused`
false, before every run and at the close). The live companion's process the same from start to end (up since 16:43:27Z).

**Rules kept:** no config, flag or drop-in of the live hub changed; no live unit restarted; **no adb to the onn or the tablet**;
nothing installed on either; no device APK (three x86_64 test builds, the emulator only: `ea5189b7…`, `18e890da…`,
`9439bb83…`); no sudo, no nft; the Opal untouched. **The emulator under CM's rules:** about 15 streams, each ended Don't Save (or
by the test hub's own stop), its settings file and every `debug.privyhub.*` property put back as found; off 21:54Z, its adb
server stopped. Redact check OK (`co_redact.py` over the diff's added lines, the new files and the record).

**The test companion, exactly:** a scratch root `~/privyhub_toolchains/tmp/cq_hub/` (a copy of `companion/`, the SNES folder,
RetroArch and its settings — no saves, states or slot files — and a copy of the pairing folder as its own HOME), started by
`~/privyhub_toolchains/tmp/cq_hub_run.py` on its own control port (18765, later 48101), then inside a private user + network
namespace (`unshare -rn`, its own 8765 there) with the emulator; its env the live companion's lines + `PRIVYHUB_RETURN_KEYFRAME=1`
(in the namespace without the identity and audio-codec lines). It never touched the live port, files, saves or units. **Gone:**
every one of its processes (companion, media server, three unpacked RetroArch runs) and the namespace; its ports free.

## Items
- **B318:** built and tested (18, three runs); **not shown** — the emulator's in-app node never reached a hub port but 8765.
- **B319:** built and tested (8 + B307's 11, three runs). Found and fixed on the way: after the code the menu had no RESUME (no
  paused picture); the message now carries RESUME and OK.
- **B320:** twenty returns on the live path without the flag: 17 by themselves, 1 by one RESUME, 1 not judged, **1 frozen after
  RESUME**; with the flag: not shown.
- **B321:** all four built; tests JVM 4, hub 5, three runs; the line "Connected: PrivyHub" and the ledger (3 decoders,
  `unaccounted` 1) shown in the emulator.
- **B322:** not written (the twenty did not all pass).
- **Tests:** the whole JVM suite once 519, 0 failures; the old hub suites covering a changed file once: all pass but
  `b71_disc_swap` (fails the same at HEAD, CO) and `step_in_place` (failed once, passed on the rerun). `tests/b238_one_build`
  writes its own decoder report into the live log folder, as it always has.

## Not done
- B318 shown (the returns with the flag on); RESUME after the code shown in every case; B322's task; the "Wi-Fi" line on screen.

## Left outside the tree (nothing deleted by hand)
- `~/privyhub_toolchains/tmp/`: `cq_hub/` (729 MB; **it holds a copy of the hub's pairing folder** — delete it when you can),
  `cq_tmp/` (181 MB, RetroArch unpacked by extract-and-run), `cq_*.py` / `cq_*.sh` scripts, results, logs, three test APKs.
- In the live logs: the emulator's streams, as in CM-CO.

## Paperwork
The record; three KNOWN_ISSUES insertions; `logs/b318_git_status.txt`; one line in `SESSION_B_STATUS.txt`; this file, last.
Nothing adopted; nothing committed.
