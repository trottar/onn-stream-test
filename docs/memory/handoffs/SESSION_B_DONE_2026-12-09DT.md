# SESSION B — done, 2026-12-09 DT (QUEUE_2026-12-09DT: B451, no arrow on the tiles)

**Read line:** 03:19:24Z (12-09). **Closed about 03:24Z**, well inside the 30 minutes. The closed time, 16:30-16:45Z, was not near.

**Record:** `evidence/B451_NO_ARROW_ON_TILES_2026-12-09.md`. It holds:
- the six lines;
- what is built, behind what, and what is not shown;
- the files by name;
- what the device builds must contain;
- how it is turned off;
- the tests and the redact check.

## The six lines (short)

1. **Built** behind `debug.privyhub.tiles_plain` (with the look and the even tiles): no tile draws the arrow; the "  >" is drawn as nothing, Live's channel lists included.
2. **The width goes back to the name.**
3. **Unchanged:** the text, what is heard, the order, the title's " > ", the rest of B449 and B450.
4. **Code:** the arrow's branch, plus one call for Live's lists. `0` = queue DS's tiles.
5. **Tests:** 9 new, three forced runs 9/9; the whole suite 936 / 0.
6. **Not shown:** nothing was seen on a device. The hub needs nothing.

## What is not done

- **Nothing seen on a device:**
  - the tiles without the arrow;
  - a name back on one line;
  - Live's headings without the " >".
- **TalkBack's speech** not heard.

## This queue's files

- `docs/memory/handoffs/QUEUE_2026-12-09DT.md`
- `docs/memory/evidence/B451_NO_ARROW_ON_TILES_2026-12-09.md`
- `docs/memory/handoffs/SESSION_B_DONE_2026-12-09DT.md`
- `docs/memory/handoffs/SESSION_B_STATUS.txt` (one line appended)
- `docs/KNOWN_ISSUES.md` (one line inserted)
- `logs/b451_git_status.txt` (ignored by git)
- `PrivyHub/app/src/main/java/streaming/TilesPlain.kt` (new)
- `PrivyHub/app/src/test/java/streaming/B451NoArrowOnTilesTest.kt` (new)
- `PrivyHub/app/src/main/java/streaming/LookAndroid.kt`
- `PrivyHub/app/src/main/java/streaming/BuildIdentity.kt`
- `PrivyHub/app/src/main/java/MainActivity.kt`
- `PrivyHub/app/src/test/java/streaming/B449B450TilesGradientTest.kt`
