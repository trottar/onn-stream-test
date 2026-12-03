# SESSION B — done, 2026-12-03 CM (QUEUE_2026-12-03CM: B297-B300; read line 01:01:33Z, limit 04:01Z, no work 03:45-05:30Z)

**Finished:** about 02:25Z, well before 03:45Z. The hand step first (the emulator's sign-in, approved by the user on
their phone), then B297, B298, B299, B300 in order.
**The proof PASSED** (B298, in the emulator): record `evidence/B297_OVERLAY_STREAM_PROOF_2026-12-03.md`
(sha256 `e53326ee…`, named in the task).

**Checked first:** only `privyhub-companion`, `privyhub-diag` and the session-review timer; **twenty-two**
`PRIVYHUB_*` lines (read); `git status --short` clean but for the prompt files, HEAD `8ab2fb43`; nobody playing.

**Rules kept:**
- No config, flag or drop-in of the live hub changed; no unit restarted; no sudo, no nft; the Opal untouched.
  **No adb to the onn or the tablet**: the emulator's serial only (`emulator-5580`), on its own adb server (5039).
  Nothing installed on the onn or the tablet; **no device APK built** (the test APK is x86_64, installed only in the
  emulator).
- **Titles and streams only to the emulator** (21 streams, 01:18-02:18Z), each only after reading that nobody was
  playing; each run watched for another device's stream (none came); **no save written, no slot touched** ("Don't
  Save" every time); the game ended after each run.
- **The emulator** headless; its test properties cleared; **off at 02:18:51Z**; its adb server stopped. Its node
  **stays signed in** (its name is in the final reply only).
- The sign-in link said once, in one reply; never in a file or a log; no picture of a code kept.
- **Redact check:** OK (the record says what was searched). No address, MAC, SSID, endpoint, real serial, pad id,
  title, game id, game path or key written.
- **Changed on the hub outside the tree (disclosed):** the hub's paired devices gained **"PrivyHub emulator test"**
  (paired ~01:12Z through the app's own "Pair with hub…" and a code window opened on the hub's loopback): the hub
  refuses an unpaired device over the overlay. To remove it: its entry (paired `2026-12-03T01:12`) in
  `~/.config/privyhub/paired_devices.json`. Left as is.
- **Goes live without a commit:** nothing now. `companion/press_timing.py`'s fix goes live at the next companion
  restart (none tonight).
- **Nothing deleted by hand.** One temp folder made and removed inside a single command (HEAD's `press_timing.py` copied
  out to show the new test fails on the old code). Left under `~/privyhub_toolchains/tmp/`: the run scripts
  (`cm_*.py`, `cm_prefs.sh`), their results (`cm_runs_*.jsonl`, `cm_directwatch_*.jsonl`, `cm_run_err*.txt`), one
  stall log (`cm_stall_014750Z.txt`, the emulator's codec lines), a logcat copy, the redact check, the test APK and
  drafts. `app/build/` holds the incremental test build.

## Items
- **B297:** 12-02 explained (the stream screen stopped the node itself; the declared address was the Tailscale
  app's; the default route named its tunnel = the three denials); fixed with tests; never silent (a 45 s bound with
  its line, `gate_timeout`, `start_*` codes, `decoder_no_output` / `stuck_<phase>` / `not_stable`).
- **B298:** passed — whole streams through the in-app node from the app's menu, both values, five in a row each on
  the final build `0cb05aaf…`; the hub's rows from the node's own address; presses in the hub's log; 3 of 21 streams
  stopped by the emulator's own decoder (not the network). Found and fixed: the hub's press log renumbering.
- **B299:** relayed explained; the emulator direct 4 s after first traffic; `overlay/node_read.py` (test
  `b299_node_read`, 5, three runs) is the sitting's one read.
- **B300:** `handoffs/ONN_OVERLAY_IN_APP_TASK.md` rewritten (third try); B295's and B290's texts below the line.
- **Tests:** JVM `B288OverlayInAppTest` 28 three runs; Go 16 three runs + `-race`; `b298_press_renumber` 3 three runs;
  old suites once: the whole JVM suite (477, 0 failures), `b234_press_timing`, `b291_emulator_check`,
  `b286_build_tools`, `b294_abi_choice`, `b238_one_build`, `b251_frame_pace`.
- **Paperwork:** the record; three KNOWN_ISSUES insertions; `TOOLCHAIN.md` (the new library and its sizes);
  `logs/b297_git_status.txt`; one line in `SESSION_B_STATUS.txt`; this file, last (so not in the git-status log).

## Not done
- Anything on the onn: tonight's fixes are unrun on 32-bit ARM, its decoder and the house's Wi-Fi (the sitting).
- `decoder_no_output` not seen live (no stall on the final build); the press-log fix not live.
- The emulator's decoder stalls not chased.
- The paired test device not removed (the user's choice).
