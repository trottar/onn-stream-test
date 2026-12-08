---
memory_schema: 1
as_of: 2026-12-08
status: EVIDENCE — queue DN, B430 the rows hold still. In the tree, not committed; built for no device; nothing installed; the live hub untouched (37 lines, the same process since 19:54:27Z)
---

# B430 — the rows hold still (queue DN, 2026-12-08)

1. **The field that changed every second was none of the hub's:** queue DM's B429 (commit `1f50d53a`) ran "the card leaves" at every poll while a game was active and not playing here, and that path blanked the rows' compare (`playingLinesKey = ""`), so every row was removed and made again once a second.
2. The rows' own compare was steady (kind, holder, name, Switch here). A movie's place, beat age and the hub's text are not part of it. With only a movie elsewhere, the rows held, as queue DK said.
3. **Built (app only, under `debug.privyhub.movie_move`):** the card's leave path does nothing once the card is gone. The rows are named by kind and holder and changed in place only when the set or a row's words change. Rows that stay are never made again.
4. **The focus** stays on its row. When the focused row goes, it moves to the next row, else the row before, else the top row's STOP. **A press** is delivered to its row as it is when released. **The open menu** is not touched by a poll.
5. **The counters:** `rows_rebuilt` now counts real changes only. A new `focus_moved` counts the focus moved by the app itself.
6. **The hub needs nothing.** No restart, no new line; it stays at 37. Tests: 11 new, three forced runs, green. The whole JVM suite 857/0. The TV's focus as drawn and a finger's press are shown on no device.

## The evidence (read from `logs/device_health.jsonl`, the `menu` block; times Z on 12-08)

The queue's counters, read again, beside what this build should read in the same minute:

| Minute to | Device class | Screen | Read (`rows_rebuilt` of `polls`) | Should now read |
|---|---|---|---|---|
| 19:58:52 | tv | menu | 39 of 67 | 1 (the row's first draw; a game started elsewhere in the minute), `focus_moved` 0 |
| 19:59:52 | tv | menu | **60 of 60** | **0**, `focus_moved` 0 |
| 20:00:52 | tv | menu | 32 of 60 | the real changes only: at most 1 when the game left, 1 when it came back |
| 20:01:52, 20:02:52 | tv | menu | 0 of 60 | 0 (nothing elsewhere) |
| 19:59:37 | handheld (tablet) | game | 58 of 58 | 0 or 1 |
| 19:58:10 / 20:00:09 | handheld (phone) | menu | 24 of 34 / 32 of 38 | the real changes only (0-2) |
| 19:59:09 | handheld (phone) | menu | 0 of 158 | 0 (nothing playing elsewhere: the leave path never ran) |

Read from the code:
- `showGameSessionBannerUi` begins with queue DM's guard. When the card is not shown here, it calls `rowMenuCardLeaves()` and returns.
- `updateNowPlayingUi` calls the banner whenever `gameSessionActive` holds and no movie plays here. That is at every poll's game read, and at every tick of the playback timer.
- `rowMenuCardLeaves()` ran `hideNowPlaying()`, set `playingLinesKey = ""` and called `playingLinesRedraw()`. With the compare blank, `host.removeAllViews()` ran and every row was made again, counted at `rows_rebuilt`.

Since queue DM. Queue DK's record ("rebuild only on a change") was true for its build. The TV's symptom is the focused row taken away under the focus. Android then hands the focus to the next focusable view, another button; the user saw "It glows for a second then switches to another button." A handheld's press that began on the old view loses its release.

One thing is not read. The tablet's minute to 19:59:37 was on its game screen, and its menu still counted 58 rebuilds. The same path runs whenever the app holds a game as active but not playing here, e.g. on the sending side around a switch. Which of those the tablet was in is not read from the rows.

## What is built, and behind what

App only, under `debug.privyhub.movie_move` (the rows are drawn only when it is on and the hub offers `cast.movie`). `0` = no rows, as before queue DI.

- `rowMenuCardLeaves()`: returns at once when `RowsHold.cardAlreadyGone(rowMenuHidCard, barVisible)`, i.e. the card was taken away here and is not drawn. Otherwise it is as queue DM's: it notes the TV's focus on the card, hides the card and redraws the rows. It no longer blanks their compare.
- `playingLinesRedraw()`: the rows are compared by `RowsHold.plan(drawn, now, focusedRow)`. Nothing is done when nothing changed. Otherwise `playingLinesApply` makes the changes in place:
  - the focus is moved first, before a focused row is taken away;
  - rows that went are removed;
  - new rows are added at their index;
  - a row whose words changed gets its text and pressability set on the same view.
  
  Only when the rows that stay come in another order are they laid out again. The same views go back, and the focus returns to its row.
- Each row's view is tagged with what it names (`kind|holder`). Its click looks the row up by that tag at release (`RowsHold.pressTarget`). If the row went, the press does nothing.
- The open row's menu is closed only by `RowMenu.stillThere`, queue DM's rule; nothing rebuilds it.
- `MenuCounters`: `rows_rebuilt` is counted once a real change; `focus_moved` (new) once each time the rows' code moves the focus and Android takes it. The hub's health check takes any well-formed key, so it needs no change.

## What is not shown

- On no device:
  - the TV's focus staying on a row across a minute of polls;
  - the focus going to the next row or to STOP;
  - a finger's press across a poll on the handhelds;
  - the counters reading the real changes.

  Only the TV box shows the focus as drawn. Only the handhelds show a finger's press.
- The reorder path, where the rows that stay come in another order, is tested in the plan only. The hub's order is steady in every row read.
- On a handheld in touch mode, `requestFocus` usually returns false. The focus moves there are then not counted, and need not be.
- `RowMenu.stillThere` still compares the device name. If a holder's shown name changes while its row's menu is open, the menu closes. That happens only when the name itself changes, never at a plain poll. It is left as queue DM made it.
- No mutation run.

## The files by name

- `PrivyHub/app/src/main/java/streaming/RowsHold.kt` (new)
- `PrivyHub/app/src/main/java/MainActivity.kt`
  - `rowMenuCardLeaves`;
  - `playingLinesRedraw`;
  - new `playingLinesDrawn`, `playingLinesRowView`, `playingLinesRowWords`, `playingLinesRowParams`, `playingLinesApply`.
- `PrivyHub/app/src/main/java/streaming/MenuCounters.kt` (`focus_moved`)
- `PrivyHub/app/src/main/java/streaming/BuildIdentity.kt` (the property's comment names B430)
- `PrivyHub/app/src/test/java/streaming/B430RowsHoldTest.kt` (new, 11 tests)
- `docs/memory/handoffs/QUEUE_2026-12-08DN.md`, this record, `docs/KNOWN_ISSUES.md` (one line inserted), `logs/b430_git_status.txt`, `docs/memory/handoffs/SESSION_B_STATUS.txt` (one line), `docs/memory/handoffs/SESSION_B_DONE_2026-12-08DN.md`

## What the device builds must contain, and what the hub needs

Queues DI to DN together, **one build for all three devices** (the TV box, the tablet, the phone), from one tree:
- **DI:** B417-B419 (the rows).
- **DJ:** the movie's STOP box. It is left in the code, unused since DM.
- **DK:** B424-B427 (Move to fast path, class names, tap lane, one banner).
- **DL:** B428 (a movie onto the TV box).
- **DM:** B429 (the card only where it plays, the row's menu, no Move to in END or STOP).
- **DN:** B430 (the rows hold still).

The devices run the queue DM build now. B430 is the only difference, and it is the app's alone.

**The hub needs nothing for B430:** no restart, no new line; it stays at 37. Queue DM's companion restart was made at 19:54:27Z and already carries every hub part of DI-DM. `debug.privyhub.movie_move` on, as now. `debug.privyhub.device_health` on for the counters, as now.

## Tests

- **New:** `B430RowsHoldTest`, 11 tests, three forced runs (`--rerun`), 11/11 each. The first run had one failure, a source check that also matched the field's declaration. The check was narrowed to assignments, then the three runs were made. The tests:
  - sixty polls with the same answer change nothing and move no focus: a game elsewhere; a movie elsewhere whose place, beat age and text change at every poll; both; and with no focus;
  - queue DM's poll loop: 60 of 60 rebuilt; now the card leaves once and the rows change once;
  - a changed name is set in place, with the focus kept on the first row;
  - a second row is added in place, with the focus kept; another row going leaves the focus kept;
  - the focused row leaving: to the next row, else the one before, else STOP; a movie moving holder: to its new row;
  - identity by what a row names;
  - a press across a poll, a rename and a removal;
  - the open menu across 60 polls, ended, moved;
  - the counters, and every `requestFocus` in the apply counted;
  - no rebuild at a poll in the source;
  - the property off.
- **The whole JVM suite once:** 857 tests, 0 failures, 0 errors (846 + 11).
- **Old hub suites:** none run. No hub file changed, so none loads a changed file. The old JVM suites that load the changed files (B424-B427's counters, B429's source checks) are inside the whole suite. They passed unchanged.

## Redact check

The new and changed files were searched for:
- addresses, MAC forms and long hex;
- the real device names from the health rows (read by the script, not printed);
- titles, paths, sign-in words.

The result is written in `SESSION_B_DONE_2026-12-08DN.md`. The test's device names (Phone, Tablet, TV, Living room) and holders (`h-tablet`, `h-tv`) are made up.
