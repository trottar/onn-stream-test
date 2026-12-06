# SESSION B — done, 2026-12-06 DF (QUEUE_2026-12-06DF: B388-B396)

**Read line:** 18:48:56Z. **Closed about 19:35Z**, about 46 of the 180 minutes. **Record:**
`evidence/B388_MOVE_ANYTHING_AND_DIAGNOSTICS_2026-12-06.md` (ten lines first, then each item, then the files by name).
Ran on the committed tree, HEAD `df89573a` ("Queues DB-DE: …").

**The checks:**
- **Units:** only `privyhub-companion` (up since 14:31:43Z) and `privyhub-diag` (up since 12-02); neither restarted.
- **The companion's lines:** 27, read from its running process at the end; none of the four new lines.
- **Nobody playing; the emulator never started** (no emulator process at the end).
- **Status at the start and the end:** `~/b388_scratch/start_status.txt` and `end_status.txt`.

**The marks** (minutes from the read line):
- B388-B390 by about 25 (35).
- B391-B393 by about 30 (85).
- B394 by about 31 for the hub; the app's part by about 30 more (140).
- B395 by about 36 (165).
- B396 by about 41.
- None missed.

**Done:** B388-B396 as the record says, each behind its own line or property:
- the hub's new lines are `PRIVYHUB_DEVICE_HEALTH`, `PRIVYHUB_MOVIE_REPORT`, `PRIVYHUB_ROWS_MORE` and
  `PRIVYHUB_MOVIE_MOVE`;
- B389 is under SAVE_ASIDE and B390 in the kept SWITCH;
- the six app properties are in `BuildIdentity.DEBUG_PROPERTIES`.

**Tests:**
- New tests, three forced runs: hub 38 ×3 OK; app 28 ×3 OK (`--rerun`).
- The whole JVM suite once: 722 tests, 0 failures.
- 112 old hub suites:
  - all OK apart from `b306_onn_own_connection`, which fails on HEAD too;
  - `client_contract` was given the new calls;
  - `session_identity` was run from its own folder.
- Hub mutations: 14 of 14 caught.

**Not done:**
- **B389:** the 06:54Z save is not offered again; that is written down only.
- **B392:** the user's Retry press is not hooked.
- **B394:**
  - Play on is a long-press (a movie has no page);
  - with two movies elsewhere, Switch here takes the newest;
  - the 3 s and the place are shown only on devices.
- **B395:** its own node does not rest while the fallback carries.
- **B391:** the TV box's own cost is not measured.
- **B396:** not run.

**Kept as they were:**
- nothing adopted, nothing committed;
- no config, drop-in or unit touched;
- no adb, no device, no APK for a device;
- the Opal untouched; no pairing made or removed;
- nothing reverted, stashed, reset or checked out.
- HEAD was unpacked (`git archive`) into `~/b388_scratch/head_tree` for the B306 check. That is not a checkout.

**Left outside the repo (not deleted):** `~/b388_scratch/` (about 2.8 GB): this queue's outputs, `head_tree`, and 205
temporary folders the old suites left in their TMPDIR there.
- A mutation trap was found and handled: a same-size mutant restored in the same second leaves its cached bytecode.
  The six hub files' times were bumped (content unchanged by hash), so `companion/__pycache__` matches the source
  again.

**Files:** as listed at the end of the record. `logs/b388_git_status.txt` (32 entries; `logs/` is ignored by git) holds
the tree's status before this file.
