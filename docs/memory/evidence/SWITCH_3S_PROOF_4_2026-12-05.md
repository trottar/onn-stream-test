SWITCH 3S PROOF 4: 2/20 checks as written (not met: none; not run: 18 — a real device, the phone, started a game at 01:16:52Z, 26 s after the proof's restart, and the run ended at once by the read line's rule); bar from the stream not run in 4 tries (was 0.54-1.28 s), from the menu not run, after a take-over not run; teardown: 0 closes, 0 on a notice, off-main stops ended 0/0, codecs released 0/0, FATAL or ANR 0; stalls asked 0, every ask may give way not shown, picture back without a fresh start 0, fresh start 0 (was 4 of 13); given back after a resume 0; cast-only device: listed not read, Play on not run, Move to not run; emulator's press → resumed not run (was 2.45 s), ≤ 3.0 s in 0/0 (not the judgement); lines out, ready: none (no check of any line ran); the companion's lines 27 → 27

---
memory_schema: 1
as_of: 2026-12-05
status: EVIDENCE — session A, handoffs/SWITCH_3S_PROOF_TASK.md part one with every "Queue DB / DC / DD (inserted)" part (_cowork_prompt.txt; read line 01:13:07Z on 12-06 UTC, 20:13 Eastern on 12-05; on HEAD e7cc1dbf plus queue DB's, DC's and DD's UNCOMMITTED tree, at the user's word). STOPPED at set-up: the phone started a game at 01:16:52Z, and by the read line's rule a real device starting a game ends the run at once, the proof drop-in out, nothing kept. No switch was made; no game was started by this run. Part two not run (it waits for the user's "ready"). Nothing committed by session A
---

## What happened, in order (UTC, 12-06)
- 01:13:07Z read line (20:13 Eastern): outside 01:45-05:30Z and 14:35-16:50Z; the limit ran to 02:53Z.
- 01:13-01:16Z the checks before anything (all met, below); the x86_64 test build of the working tree; the emulator on (01:16:01Z) with its log kept to scratch.
- **01:16:26.9Z the proof's one restart**, nobody playing (read just before): 31 lines; `cast.switch` = `{v: 1, fail_fast: 1, inflight: 1, save_aside: 1, one_call: 1, warm: 1}`.
- 01:16:41Z the two scripted devices paired under the test pairing ("Proof script", handheld with `sw=1`; "Proof cast-only", a TV on its menu without `sw=1`), each with its null sink and poller; the owner watcher on.
- **01:16:52.9Z the phone ("PrivyHub Phone") started a game**, from an overlay (remote) address: `launch_ports`, `state_reply paused`, `remote_config` (the overlay path), `session_started` at 01:16:59.0Z. The owner watcher raised its alarm at 01:16:53.9Z; no scripted step had begun (the emulator was on its menu after one REFRESH).
- **The run ended there** (01:17:20Z): the pollers and sinks stopped; **the proof drop-in moved out at 01:17:58.0Z** to `~/privyhub_dropins_off/switch-3s-proof.conf.2026-12-05d`, daemon-reload (27 drop-ins, none with the four lines). **No restart while the phone played:** the four lines stayed live in the running companion until the restart below.
- 01:18:57Z the phone's game ended (paused 01:18:55Z, then ended; about 2 minutes of play). The phone's game was never touched by this run.
- **01:22:10.5Z the one restart**, after nobody had played for 180 s and read again just before: **27** lines, the same names as before; `cast.switch` = `{v: 1, fail_fast: 1}`. The journal from the proof's restart to the close: no error, exception or traceback.

## The checks, one line each
1. **Met: before.**
   - **Units:** only `privyhub-companion` and `privyhub-diag` active; the `privyhub-session-review` timer installed and waiting.
   - **Lines:** **27** `PRIVYHUB_*` (names from the companion's environment), 27 drop-ins; none of INFLIGHT, SAVE_ASIDE, ONE_CALL, WARM in any.
   - **The tree:** HEAD `e7cc1dbf`. `git status --short` = the 32 entries of `logs/b378_git_status.txt` plus `?? docs/memory/handoffs/SESSION_B_DONE_2026-12-05DD.md`, nothing else, nothing missing (33 entries). The status, `sha256(git diff HEAD)` (`e65f98d4…`) and the 17 untracked files' hashes went to scratch first.
   - **Hub suites, all OK:** `b359_switch_three_seconds` 29, `b356_switch_inflight` 21, `b357_switch_fast` 12, `b346_switch` 19, `b352_switch_fail_fast` 8, `b365_switch_last_seconds` 23, `b372_tv_casts_and_stalls` 11.
   - **JVM on the working tree, all OK (a forced run, `--rerun-tasks`):** `B359SwitchThreeSecondsTest` 7, `B356SwitchInFlightTest` 8, `B238BuildIdentityTest` 7, `B365SwitchLastSecondsTest` 6, `B372TvCastsAndStallsTest` 20, `B378SwitchCloseAndAsksTest` 16, `B321LineAndLedgerTest` 4.
   - **Nobody playing** at the first read (`active` and `paused` false) and again just before the restart.
2. **Met: the proof drop-in.** `switch-3s-proof.conf`: `[Service]` and the four lines; daemon-reload; one restart at 01:16:26.9Z, nobody playing; **31** lines after (27 + the four); `cast.switch` as above. The journal from that restart to the close: no error, exception or traceback.
3. **Not run: 3a, 3b (four tries), 3c, the take-over of another game, the tap.**
4. **Not run: the teardown count** (no stream screen was opened on the emulator).
5. **Not run: step 4's twenty switches and five fresh starts; the stalls and asks (B379, B380); B374; every give-back; B372's casts; B381's send times.**
6. **Met as far as it went: saves.** No game started by this run, no SAVE pressed, nothing ended by this run. Slots 1-3 of every game, their pictures and the index: the same hashes before (01:14Z) and after (01:18Z, the phone still playing, and again at 01:22Z, after its game ended and the restart) (209 lines; the index `55103797…`, the same as proof 3's "after"). No recovery save (no recovery index).

## Before
- **The build: the WORKING tree, as the prompt asked** (queue DB's, DC's and DD's uncommitted app changes in it; not a clean worktree of HEAD).
  - The overlay library `8e45a2be…` = `AAR_PIN`.
  - x86_64 test build `e7cc1dbf+dirty` / **428**, `76bcecfb…`, 19,749,803 bytes, `lib/x86_64` only, in `PrivyHub/app/build/switch_3s_proof_4_e7cc1dbf_dirty/` (git-ignored). Its dex carries queue DD's strings (`switch close on notice: no transition`, `debug.privyhub.notice_close`, `debug.privyhub.ask_give_way`, `debug.privyhub.join_look_ms`) and queue DC's (`switch join stall: keyframe asked at once`).
  - Installed on the emulator over proof 3's copy (`aa0848a2…`) and read back `76bcecfb…`. No property set (`debug.privyhub.*` none).
- **The emulator:** headless, its own adb server and serial; its network on; never rooted (`shell`); its clock 0.090 s behind the hub's (three reads). Its log from boot to its power-off in scratch: no `FATAL`, `ANR`, "leaked" or StrictMode line from the app.
- **The pairing file:** `paired_devices.json` copied (`c6e0c10d…`, the same as proof 3's copy).

## The close
- **The proof drop-in out** (01:17:58Z) and daemon-reload; **one restart at 01:22:10.5Z** with nobody playing (a wait for 180 s with nobody playing, read again just before): **27** lines, the same names as before, 27 drop-ins, no proof drop-in; `cast.switch` = `{v: 1, fail_fast: 1}`; the journal since: no error. From 01:16:26.9Z to 01:22:10.5Z the four lines were live; the phone's game (01:16:52-01:18:57Z) ran under them, with no switch asked.
- **No line kept, no count moved** (the read line's message did not say "keep all", and by the rule a run ended by a real device keeps nothing). No source file edited, no KNOWN_ISSUES insertion.
- **B372's last read not done:** the test pairing was already removed when the run ended, so the cast-only device could not poll again after the restart.
- **The test pairing removed** at 01:18:20Z: `paired_devices.json` written back from the copy (the file then had only the two scripted devices added, no other entry changed); `cmp` equal; the scripted device's setup now refused (`unknown-device`).
- **Nothing left behind:** the pollers, sinks and owner watcher stopped; no listener (no `nc`); the emulator never rooted, powered off (clean), its adb server stopped.
- **`e3_state --check`** (01:19Z, the phone's game still running): `ok` false only because a game was running (`game_active` true, retroarch 1, encoder 1); `apk` CONFIRMED (the app's own report); PS1 files identical; the TV box on its own connection (not read over adb). Read again at 01:22Z after the restart: `ok` **true**, preflight `ok` true (`game_active` false), retroarch 0, encoder 0, `apk` CONFIRMED.
- **Rules kept:** no adb to a real device; nothing installed on one; no device APK built; no sudo, no nft; the Opal untouched; no second companion; no source file edited.
- **The tree at the close:** the same `git status --short` (33 entries), the same `sha256(git diff HEAD)` and the same untracked hashes as at the start, plus this record. **This run added or changed in the tree only this record** (`?? docs/memory/evidence/SWITCH_3S_PROOF_4_2026-12-05.md`). Queue DB's, DC's and DD's files are as their records list them (`B365_…`, `B372_…`, `B378_…`); `SWITCH_3S_PROOF_2_…` and `SWITCH_3S_PROOF_3_…` are session A's earlier runs; `_cowork_prompt.txt` and `_cowork_prompt_b.txt` are the user's prompt files.
- **Left outside the tree, not deleted:** the scratch folder `~/s3p4_scratch` (the scripts, the test pairing's dead keys and tokens, the emulator's log, the suite, build and JVM logs, the tree records); the build folder above (ignored).

## What I would change
1. **Run the proof when the user says nobody will play.** A Saturday evening at 20:13 Eastern is when the phone plays from outside; this run lasted 4 minutes before it. The read line could carry "nobody will play until <time>".
2. **Start the owner watcher before the proof's restart**, not after the pairing, so a start right after the restart is seen from its first second (here it was seen 1 s after the start, which was enough, but only by luck of order).
3. **The task could say what to do when a real device starts mid-set-up with the four lines live:** this run moved the drop-in out at once and waited for nobody playing (3 minutes quiet) before the one restart, so the phone's game was never cut.
