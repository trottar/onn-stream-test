1. **Moves: 4 — a normal game's Switch here twice (phone → tablet, phone → TV) and a movie's Switch here twice (tablet → phone, phone → TV). No Move to, no Play on.** 2 of 4 inside 3,000 ms. The slowest: the movie onto the TV, 6,993 ms, its slowest stage the TV's own start (its first picture 6,618 ms after it began). The game onto the TV took 6,156 ms, about 5.2 s of that waiting for the TV's "ready".
2. **Places:** both movie moves started 1 s before the hub's place, as built. **Saves:** both switches kept their save before resuming. All 197 hashes are the same as the "before" list, the recovery index included, and no switch save is left.
3. **Row menu:** 2 Loads (tablet, TV), 2 Ends without a save (tablet, TV), 2 movie Restarts and 1 Stop (on the TV), all from the phone. Each acted on the playing device. Loads took 1,662 and 1,452 ms to play again. Ends were acknowledged in 283 and 213 ms, and the device was back on its menu in 1.7 s. No recovery save or offer was left.
4. **Refusals:** 6, all `not_owner` or `stream_not_owner` calls from the phone after it gave the game away. The latest came 23 s after (a stream heartbeat). Nothing was given back, and no move was refused.
5. **Stalls:** the phone's two game sessions sent 21 and 8 stall signals; the tablet and the TV sent 0. The TV's movie had 2 stalls (831 and 724 ms), one at each Restart. There were no reconnects and no lost surface.
6. **Connections:** every device used its own in-app connection. The tablet and the TV were direct throughout. The phone flipped between relayed and direct every 5 s in two separate minutes. **Hub link:** 0 missed seconds in the sitting, relay up throughout. The day has 5 missed seconds, all outside the sitting.
7. **The TV box:** a health beat every 60 s through the sitting on its own connection, with no gap over 90 s in it. Its menu used **11.4% of one core** with nothing playing (it was 1.1% before the game). Two main-thread blocks over 700 ms (819 and 745 ms). Its movie report: no read gaps, no errors.
8. **Bugs, most serious first:** (a) the TV's slow starts: the game's "ready" came 5.2 s after its stream start, though its own report shows a picture at 1.2 s; the movie took 6.6 s to its first picture. (b) The TV's idle menu at 11% of one core. (c) The phone was irregular: polls dropped 8 times, a movie beat was 5.3 s old at the move, the connection flipped every 5 s, it sent stall signals, and its slowest tap was 12.6 s. (d) The phone kept calling the hub 13 s and 23 s after it gave the game away. (e) Rows: two Restarts but one "told" row, and the phone's movie report started relayed and ended direct with no change listed.
9. **The nine lines' checks:** `PRIVYHUB_SWITCH_INFLIGHT` met · `PRIVYHUB_SWITCH_SAVE_ASIDE` met · `PRIVYHUB_SWITCH_ONE_CALL` met · `PRIVYHUB_SWITCH_WARM` met · `PRIVYHUB_DEVICE_HEALTH` **not met** (TV 11.4% of one core, check under 1%) · `PRIVYHUB_MOVIE_REPORT` met · `PRIVYHUB_ROWS_MORE` met (`move_left` not exercised: no move refused) · `PRIVYHUB_MOVIE_MOVE` **not met** (6,993 ms) · `PRIVYHUB_START_LOCAL` met (15-16 ms).
10. A read only. Nothing was changed: no drop-in, no restart, no line, no adb, no emulator, no sudo. Session A, read line 22:54:50Z on 12-08, done by 23:02Z, inside the 45-minute limit (23:39Z).

---
memory_schema: 1
as_of: 2026-12-08
status: EVIDENCE — the read of the user's second move sitting (MOVE_ON_TASK §3 and §4), session A. Read only. Nothing committed.
---

# The second move sitting's read (2026-12-08)

## Which moves belong to the sitting

- The hub was restarted at 22:35:49Z, and MOVE_ON_7's read-backs follow that restart.
- **All three devices were on a "Queue DO" build or later before the restart.** The TV box got `5c535397` / 466 at 22:34:20Z (MOVE_ON_7). The phone and the tablet have been on `674abce0` / 465 since about 22:26Z.
- **The sitting proper therefore begins at the restart.** The hub's first row from a device is the tablet's poll at 22:49:51Z.
- **No game, movie or move rows fall between 22:35:49Z and 22:49:51Z.** Every move below belongs to the sitting itself, and none to ordinary play before it.

## The table (from the hub's rows; the user's word column left empty, as asked)

Times are ms after the request's first row (the access row's end minus its ms).

| # | time (Z) | what | kind | from → to | press → picture, ms by stage | place right? | save right? | refused / given back | stall | connection from / to | hub link misses | health beats around, from / to | the user's word |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 22:50:51 | a normal game | Switch here | phone → tablet | told 0 · paused 43 · joined 46 (`pads=reaimed`) · one call 53 · warm 715 (`warm=true`, reaim 0) · kept 834 (`ok`, 789) · resume waited 1,640 · done 1,675 · ready 1,681. **1,675 of 3,000: met** | resumed only after its kept save | kept `ok=true`; no switch save left | `not_owner` (the phone's stream heartbeat, `moving=1`) +1.5 s; then `stream_not_owner` (the phone's stop) +13.2 s and `not_owner` (its stream heartbeat) +23.5 s | phone: 21 stall signals in its 15.1-s session; tablet: 0 | phone: own, in-app, direct (`overlay_in_app`, `lan_silent`, `setting`, `direct`) / tablet: the same, direct | 0 | phone: no beat until 22:52:00 (it opened 22:49:55) / tablet: 22:49:56 and 22:50:55 (menu then game), direct |  |
| 2 | 22:51:59 | a normal game | Switch here | phone → TV | told 0 · paused 136 · joined 136 (`pads=reaimed`) · one call 144 · kept 670 (`ok`, 533) · warm 946 (`warm=true`, reaim 1) · TV stream start 952 · resume waited 6,121 · done 6,156 · ready 6,162. **6,156: not met.** Slowest stage: TV stream start → its ready, about 5,170 ms | resumed only after its kept save | kept `ok=true`; no switch save left | `not_owner` (the phone's stream heartbeat) +0.4 s and (its stream stop) +1.8 s, both `moving=1` | phone: 8 stall signals in 11.9 s; TV: 0 | phone: own, started relayed, ended direct / TV: own, direct | 0 | phone: 22:52:00, connection flipped 4 times in the minute / TV: 22:51:34 and 22:52:34, direct; app 11.4% then 109.6% of one core |  |
| 3 | 22:53:02 | a movie `030a34a3346d` | Switch here (`switch`) | tablet → phone | started (`pos_ms` 20,780, beat age 324) → phone's start 80 → done 1,011 (`picture_ms` 1,012, 1 start beat). **Met** | **yes by the hub's rule, 1.0 s before.** The tablet played about 0.8 s more after the request, so its last row (22,455) is 1.7 s ahead of the phone's start | — | none | tablet: none; phone: none | tablet: `in_app_direct` / phone: `in_app_relayed` (its beat at 22:53:00 read relayed) | 0 | tablet: 22:52:55 (movie) and 22:53:55; phone: 22:53:00, relayed |  |
| 4 | 22:53:14 | a movie `030a34a3346d` | Switch here (`switch`) | phone → TV | started (`pos_ms` 30,091, beat age **5,304**) → TV start 72 → TV first read 665 → TV next read about 4,970 → done 6,992 (`picture_ms` **6,993**, 4 start beats). **Not met.** Slowest stage: the TV's own start; its report puts the first picture 6,618 ms after its start | **yes:** 1 s before the hub's place. The phone's last row (30,807, stopped at the switch) is 0.7 s ahead | — | none; no give-back while starting | phone: none; TV: none during the start | phone: `in_app_relayed` at start / TV: `in_app_direct` | 0 | phone: 22:53:00 and 22:54:01 (4 changes); polls dropped 8 times from 22:53:01 to 22:54:12 / TV: 22:53:34 (movie, 61.4%, main thread 745 ms) |  |

**Under the table:**
- **Moves:** two game Switch heres (1 of 2 within 3,000 ms) and two movie Switch heres (1 of 2 within 3,000 ms). There were no Move tos and no Play ons. No access row is a Move to (only `cast-switch` ×2 and `movie-switch` ×2), and there is no `move_started` or `cast_requested` row.
- **Places and saves:** the places were right in both movie moves, and the saves were right in both switches.
- **Refusals:** the 6 `not_owner` / `stream_not_owner` rows (below), and no others.
- **Stalls:** the phone's two game sessions (21 and 8 stall signals), and the TV movie's 2 restart stalls.
- **The hub's link:** 0 missed seconds from 22:35:49Z to 22:58Z. The relay read down 12 times from 22:37:40Z to 22:40Z, before the sitting, with no missed pings.

## The row menu, step by step (B429's script against the rows)

- **Script steps the rows show as done.** Step 1: the phone launches the game, 22:50:23Z; the launch's own load of slot 1 was confirmed by picture. Step 3: the tablet's Switch here (move 1). Steps 7 and 8 on the tablet: the phone's row Load, then End. Step 9: the phone launches again, 22:51:44Z. Step 5: the TV's Switch here (move 2). Steps 7 and 8 on the TV: the phone's row Load, then End. Step 10: the tablet's movie, 22:52:37Z. Step 12: the phone's Switch here (move 3). Then the TV's Switch here (move 4). Steps 11 and 13, done from the phone on the TV's movie: Restart twice, then Stop.
- **Not in the rows:**
  - step 2's Cancel and the TV's own row menu: nothing reaches the hub;
  - step 6, a row Save: no `save-state` call was made, and both Ends carry `saved: null`, so neither saved;
  - step 8's Save, and step 9's Don't Save from the playing device's own END;
  - step 14, STOP as one press;
  - step 15, the menu closing;
  - step 16, a game and a movie at once;
  - step 17, Play on.
- **Row Loads (B432), both from the phone, slot 1:**
  - on the tablet's game: call 22:51:18.089 → paused +135 → loaded, `confirmed: true`, checked by picture +1,622 → resumed +1,661 (`after: loaded`, `ok`). From the press to play again: **1,662 ms** (the access row);
  - on the TV's game: call 22:52:18.064 → paused +52 → loaded and checked +1,411 → resumed +1,452. **1,452 ms**.
- **Row Ends (B431), both from the phone, without a save:**
  - on the tablet: asked 22:51:25.429 → told +253 (`stream_watch`) → **acknowledged +283** → session ended → `session_end_bye` → `state_save_skipped` (`state_ended`) → ended +1,627. The tablet's session report came at +569; it shows no reconnect, no resync, no lost surface (`surface_hold.losses` 0) and 0 stalls. Its first menu poll came at +1,737;
  - on the TV: asked 22:52:26.248 → told +139 → **acknowledged +213** → ended +1,541. The TV's report came at +1,322, with the same: no reconnect, resync or lost surface, and 0 stalls. Back on its menu +1,646;
  - neither End left a recovery save: the recovery index's hash is unchanged, and the hub reads `active` and `paused` false. Neither End left an automatic-save offer.
- **Movie Restarts from the phone on the TV's movie:**
  - there were 2 calls (22:53:45.301 and 22:53:46.357) and one `movie_remote_told` (`via: beat`, +518 after the second);
  - the TV's own report shows **both** restarts, each a stall at position 0 (831 and 724 ms) and a re-open, about 0.1 s around each call by its clock;
  - the first call has no "told" row (bug (e)).
- **Movie Stop from the phone:** call 22:53:52.428 → told `via: beat` +382 → the TV's final report +424 → the TV's own stream stop at 22:53:53.3.
- **No `not_owner` refusal of any row call.**
- **`movie_remote`'s other side:** no game was playing at the time.

## The other things asked

- **Builds:**
  - from their own session reports, the phone and the tablet are on `674abce0` / 465 and the TV box on `5c535397` / 466. The stream heartbeats agree (39 rows, the same two builds);
  - the heartbeats now carry an **empty `apk_sha256`**. The hash starts are MOVE_ON_7's: TV `7a72d727…`, phone and tablet `04f5f3c8…`;
  - every device was on the "Queue DO" commit or later for the whole sitting.
- **Refusals (the hub's rows):**
  - 22:50:52.878, `not_owner`, `native-stream-heartbeat`, `moving=1`, phone;
  - 22:51:04.585, `stream_not_owner`, `stop`, phone;
  - 22:51:14.848, `not_owner`, `native-stream-heartbeat`, phone (the switch already done);
  - 22:52:00.236 and 22:52:01.704, `not_owner`, heartbeat and stop, `moving=1`, phone;
  - no `no_game`, `switch_refused`, `move_refused`, `cast_refused`, `join_refused`, `movie_refused`, `cast_failed`, `switch_join_failed`, `move_failed`, `movie_given_back`, `warm_floor ok=false` or `warm_hold_ended`;
  - the words of the answers are not in the rows.
- **Not exercised:**
  - `cast.playing` with a game and a movie both up, since the game ended at 22:52:27 and the movie began at 22:52:37;
  - two movies at once, so `holder` was not used;
  - a movie pulled by its own row while a game played;
  - a game call from a device whose movie was playing.
- **Surface lost after a switch:** none. All four session reports have `surface_hold.losses` 0, `restarted` 0 and `sequence_resyncs` 0.
- **The TV box's connection words in its three reports agree.**
  - The game report: `overlay_in_app`, `lan_silent`, `setting`, `direct`, conn `in_app` / `own_direct`.
  - The movie report: `in_app_direct`, `setting`, `own_direct`.
  - The health beat: `in_app`, `setting`, `own_direct`, own `direct`.
  - Its last beat before the sitting (22:34:35Z) was on the Tailscale app, with its own connection not running.
- **The movie onto the TV box (queue DL):**
  - 4 start beats (`via: started`), and its first picture 6,618 ms after its start;
  - no give-back while it was starting;
  - the hub answered each of its reads in at most 515 ms. The time went in the TV's own wait between its first read (22:53:14.75) and its next (22:53:19.06).
- **Menu counters, with a thing playing elsewhere and nothing changing:**
  - TV: 2 `rows_rebuilt` in 59 polls (22:51:34);
  - tablet: 3 in 60 (22:53:55);
  - phone: 4 in 14 and 2 in 15;
  - **near nothing on every class.** Before queue DN it was about one per poll;
  - `focus_moved` is 0 on every device;
  - the slowest tap: phone **12,559 ms** (and 12,138, 7,125 and 10,011 ms in other reports), tablet 1,041 ms, TV 433 ms.
- **The phone's connection:**
  - in its first app minute it went not running → direct → relayed → direct (22:49:55 to 22:50:18);
  - it then flipped relayed → direct → relayed → direct, 5 s apart, from 22:51:28 to 22:51:53 and again from 22:53:28 to 22:53:43;
  - its beat at 22:53:00 read relayed but listed no change;
  - its movie report started relayed and ended direct with an empty change list.
- **The hub's name for the TV box:** its rows keep the stored name, which is the app's default. With `PRIVYHUB_CLASS_NAMES` on and the TV polling `form=tv`, the hub's answers call it **"TV"**.
- **START_LOCAL:** the sitting's first movie start (22:52:37.826Z) took **16 ms**. The other two took 15 ms. All were under 1,000 ms.
- **The session index:** 4 device reports were saved and 4 index lines were written. That is one per report, and they name no id, name, title or address.
- **The TV box by itself:**
  - health beats at 22:50:34Z, then every 60 s to the time of this read, all on its own connection, with no gap over 90 s in the sitting. Before that, 22:34:35 → 22:50:34 is a 16-min gap with its app not in front;
  - the app's share of one core, in order: 1.1, 11.4, 109.6 (its game), 61.4 (its movie), 28.2, 11.6, 11.4;
  - main-thread blocks over 700 ms: 1 (819 ms, 22:50:34) and 1 (745 ms, the movie's start minute);
  - its movie reports: a row at 31 s and a final row, 2 restart stalls, no read gap, no errors.
- **Device health redact check:** the 17 rows since the restart hold no address, MAC, network name, game id, serial or device id.
- **The companion's journal since the restart:**
  - no error, exception or traceback;
  - 2 `401`s at 22:49:51 (the tablet's first calls before its session set-up);
  - one access line holds two rows run together (22:50:14.839, `media-check`).
- **The link watch report (`--report 2026-12-08`):** 1,095 minutes watched, 5 missed seconds (longest run 1 s), 6 minutes with the relay read down, 75 sessions. All of the sitting's sessions had 0 misses, and the 5 misses are all outside them.

## Bugs, most serious first, with their rows
1. **The TV's slow starts.**
   - The game: `native-stream-start` came 22:52:00.818 (ms 13), then `native-stream-ready` came 22:52:06.030. The TV's own report says first video output at 1,183 ms and a clean IDR at 858 ms, so its "ready" came about 4 s after its picture.
   - The movie: `picture_ms` 6,993, the TV's `first_picture_ms` 6,618, and a 4.3-s wait between its reads.
2. **The TV's menu at 11.4% of one core with nothing playing** (22:55:34, 22:56:34). It was 1.1% at 22:50:34.
3. **The phone was irregular.**
   - `target_off why=no_poll` 8 times from 22:53:01 to 22:54:12 (poll age about 3.5 s), and only 73 polls.
   - Its movie beat was 5.3 s old at move 4.
   - Its connection flipped every 5 s.
   - It sent 21 and 8 stall signals while its own pace shows no gap over 40 ms.
   - Its slowest taps were 7-12.6 s.
4. **The phone kept talking after its game moved.** Its stop came at +13.2 s and a stream heartbeat at +23.5 s after move 1, both refused as `not_owner`. The tablet's game was untouched.
5. **Rows.**
   - The first of two movie Restarts has no `movie_remote_told`.
   - The phone's connection changes (relayed → direct) are missing from its 22:53:00 beat and its movie report.
   - One journal line holds two access rows run together.

## The nine lines' checks (§4)
- **`PRIVYHUB_SWITCH_INFLIGHT`: met.** `told_ms` was 0 on both switches, with one join each and none half-done.
- **`PRIVYHUB_SWITCH_SAVE_ASIDE`: met.** `switch_kept ok=true` on both, before `switch_resume_waited` and `cast_done`. All 197 hashes are unchanged, the recovery index included.
- **`PRIVYHUB_SWITCH_ONE_CALL`: met.** One `move_joined` per switch (`pads=reaimed`), `switch_one_call ok=true`, and no second launch call.
- **`PRIVYHUB_SWITCH_WARM`: met.** `warm=true` on both, with no `warm_floor ok=false` and no `warm_hold_ended`.
- **`PRIVYHUB_DEVICE_HEALTH`: not met.**
  - The beats were one a minute (the phone's first came 125 s after its app opened; its count is within ±1), and the redact check found nothing.
  - But the TV box was at **11.4% of one core**, against a check of under 1%.
- **`PRIVYHUB_MOVIE_REPORT`: met.** Every movie watched has a final row by hash. The TV's 39-s movie also has a 30-s row.
- **`PRIVYHUB_ROWS_MORE`: met.**
  - All 2,028 access rows end in ` ms=N`.
  - `overlay_peers` has 23 rows in 23 minutes.
  - Each of the 4 game starts has a `start_steps` row.
  - There is one index line per report.
  - `move_left` was not exercised, since no move was refused.
- **`PRIVYHUB_MOVIE_MOVE`: not met.** Move 4 took 6,993 ms. Both places were 1 s before, every `movie` is the 12-hex hash, and the `movie-*` access rows name no movie.
- **`PRIVYHUB_START_LOCAL`: met.** The three movie starts took 16, 15 and 15 ms.

## Kept outside the repo (not deleted)
The saves' hashes after the sitting are kept in a scratch folder outside the tree. The "before" list and the hash script stay unchanged in MOVE_ON_7's folder, also outside it.
