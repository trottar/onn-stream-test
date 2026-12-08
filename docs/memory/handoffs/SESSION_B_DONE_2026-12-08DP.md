# SESSION B — done, 2026-12-08 DP (QUEUE_2026-12-08DP: B433-B438)

**Read line:** 23:16:00Z (12-08). **Closed about 23:37Z**, inside the 90 minutes. All marks were met:
- B433 built by about 23:22Z (mark: minute 35);
- B436 by about 23:30Z (mark: minute 60);
- B434 and B435 by about 23:34Z (mark: minute 80);
- B437 and B438 after them.

The closed time, 16:30-16:45Z, was not near.

**Record:** `evidence/B433_TV_STARTS_AND_PHONE_PATH_2026-12-08.md`. It holds:
- the ten lines;
- per item: the evidence, the cause, what is built and behind what, what is not shown;
- B433's stages, then and now;
- the files by name, with their hashes;
- what the device builds must contain and what the hub needs;
- the tests and the redact check.

## The ten lines (short)

1. **B433:** the TV box's "ready" waited about 4 s for two clean ticks that its slow decoder kept failing, though its picture was on screen at 1.2 s.
2. **B433 built:** a join says ready at its first picture (`debug.privyhub.join_first_picture`). Expected about 2.2-2.5 s against 6.2 s; only the TV box can show it.
3. **B434:** the kept index was used. The 4.3 s before its read is **not singled out**. Built: the movie report's start stages, and the index kept 64 KB earlier (one hub read fewer).
4. **B435:** the menu's 11-20% is its steady cost with its own connection up, all day. The 1.1% was a 16-minute average. **Not singled out.** Built: the beat's share by thread, its window, and the stream threads left.
5. **B436:** the stall signals were the silence after the phone's game moved. The missing changes had two causes, a shared list and the hub's scrub depth; both are fixed. Built: other VPN, wifi and mobile, and the changes by direction. The path's lapses and the long taps are **not singled out**.
6. **B437 built:** told its game moved, a screen sends nothing more for it (`debug.privyhub.switch_quiet`).
7. **B438 built:** the told row on the poll; one access row a line.
8. **The hub needs one restart;** no new line (37 stay). One device build carries DI-DP.
9. **Tests:**
   - hub: 10 new, three runs; 6 of 6 mutations caught;
   - JVM: 15 new, three runs; the whole suite 878/0;
   - 8 old hub suites OK.
10. Nothing adopted, installed, restarted or committed.

## The checks

**At the start (23:16:00Z):**
- HEAD `b0f989ab`; "Queue DO" at `674abce0`;
- `git status --short` was empty.

**The companion, at the start and at about 23:34Z:**
- 37 `PRIVYHUB_` lines;
- the same process since 22:35:49Z, 0 restarts, one companion;
- no drop-in newer than queue DO's file.

The session-review timer, the self-heal timer and `link-watch.service` were running as expected and were left alone.

**Not done:**
- no config, flag or drop-in of the live hub changed;
- no unit restarted, installed or enabled;
- no adb, no device APK, nothing installed on a device;
- no sudo, no nft; the Opal untouched;
- no pairing made or removed; no second companion;
- the emulator not started;
- nothing reverted, stashed, reset, checked out or committed;
- the other chat's app work since `ac6df7cd` left as it is.

**Left outside the tree:**
- `~/b433_mut.*` (the mutation scratch; a removal was refused);
- `~/b433_runs/` (the runs' output, and 21 `b436_*` temporary folders from the first runs of one new test, before it had its own clean-up).

## What is not done, item by item

- **B433:** nothing is shown on the TV box: the milliseconds, and how play looks while its decoder settles.
- **B434:** the 4.3 s is not singled out. Not built: keeping the parsed index, an earlier first frame, making the player and its decoder ahead. The new stages decide whether any is worth it.
- **B435:** the steady menu cost is not taken down, because nothing is singled out. The new thread split will name it.
- **B436:**
  - why the phone's direct path lapses: not singled out (the new `other_vpn` / `wifi_and_mobile` fields will say);
  - which press waited 7-12.6 s: not recorded;
  - no tap time limit or quick retry built.
- **B437:** a request already in flight at the notice still lands.
- **B438:** none.

## YOU, now: commit

`logs/b433_git_status.txt` is written but ignored by git (`logs/` in `.gitignore`, as with queue DO's), so it stays out of the commit.


```
git add docs/memory/evidence/B433_TV_STARTS_AND_PHONE_PATH_2026-12-08.md docs/memory/handoffs/QUEUE_2026-12-08DP.md docs/memory/handoffs/SESSION_B_DONE_2026-12-08DP.md docs/memory/handoffs/SESSION_B_STATUS.txt docs/KNOWN_ISSUES.md PrivyHub/app/src/main/java/MainActivity.kt PrivyHub/app/src/main/java/streaming/BuildIdentity.kt PrivyHub/app/src/main/java/streaming/DeviceHealth.kt PrivyHub/app/src/main/java/streaming/DeviceHealthAndroid.kt PrivyHub/app/src/main/java/streaming/MovieIndex.kt PrivyHub/app/src/main/java/streaming/MovieReportAndroid.kt PrivyHub/app/src/main/java/streaming/NativeStreamActivity.kt PrivyHub/app/src/main/java/streaming/StallSignal.kt PrivyHub/app/src/main/java/streaming/JoinReady.kt PrivyHub/app/src/main/java/streaming/MovieStart.kt PrivyHub/app/src/main/java/streaming/SwitchQuiet.kt PrivyHub/app/src/test/java/streaming/B433B437TvStartsPhonePathTest.kt companion/device_diag.py companion/movie_move.py companion/rows_more.py tests/b433_dp/test_b438_rows.py tests/b433_dp/test_b436_movie_record.py && git commit -m "Queue DP: TV box ready at its first picture, a moved screen goes quiet, the phone's path rows (B433-B438)" && git status --short
```
