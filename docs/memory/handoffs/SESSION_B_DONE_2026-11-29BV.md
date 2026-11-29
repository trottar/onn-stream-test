# SESSION B — done, 2026-11-29 BV (QUEUE_2026-11-26BV rewritten 11-29: B226 one table of every session, B227 what it says, B228 the standing review and daily catch-up, B229-B231; read line 17:33:42Z, limit 19:33:42Z)

**Finished:** 18:01Z, inside the limit. B226-B231 all done (B230 and B231 as designs, as written).

**Checked first:**
- only `privyhub-companion` and `privyhub-diag` active;
- `git status --short` empty.

**Rules kept:**
- No config, flag, unit or rule file of the live hub changed; no unit restarted. No title, stream or adb; nothing fetched or installed.
- Nothing deleted: earlier runs of the table and the reviews were set aside by renaming (`*.runN_set_aside` under `logs/session_review/`). Scratch is in `~/b226_scratch/`.
- No sudo, no nft; the Opal not touched. The companion's environment was read for flag names only.
- No address, MAC, SSID, endpoint, serial, pad id, title, game id or game path in any record: sessions are named by UTC start and system. The redact check was OK on every new file.

## What was built (nothing adopted, nothing installed)

- `tools/session_review.py`, with these commands:
  - `ingest`: the table `logs/session_review/sessions.jsonl` (git-ignored), 2,308 rows;
  - `report`: B227's tables;
  - `minutes`: the minute-by-minute view;
  - `review`: one row to `logs/session_review.jsonl`, one plain line, and proposals to `logs/session_review/proposals.jsonl`;
  - `catchup`: daily; never 03:45-05:30Z; never while a session is live; nice 19 and idle I/O; its last line "catchup: N added, M skipped as not play";
  - `after-session`: nothing unless `PRIVYHUB_SESSION_REVIEW=1`.
- `tools/systemd/privyhub-session-review.{service,timer}` (daily 16:37Z) and `tools/systemd/privyhub-session-review-after.{path,service}`, written to the repo and **not installed**:
  - install (your go): `mkdir -p ~/.config/systemd/user && cp tools/systemd/privyhub-session-review.service tools/systemd/privyhub-session-review.timer ~/.config/systemd/user/ && systemctl --user daemon-reload && systemctl --user enable --now privyhub-session-review.timer`
  - remove: `systemctl --user disable --now privyhub-session-review.timer && rm ~/.config/systemd/user/privyhub-session-review.service ~/.config/systemd/user/privyhub-session-review.timer && systemctl --user daemon-reload`
- `tests/b226_session_review/`: 12 tests, OK in all three runs; 3 mutations caught. The old suites were not run: no file they cover changed.

## The answer

The fifteen lines are at the top of `evidence/B226_SESSION_REVIEW_2026-11-29.md`. In short:
- 346 play sessions (24.2 h, from 11-03); late frames median 2.45 a minute, p90 12.6; better away from home since W47.
- The hub was on time in every play session. The lateness is on the onn: 83 % of it is the onn's decoder itself.
- The live ladder never reads late frames: 171 steps up, 1 down.
- Three or four pads away from home look worse, but n=3.
- On 11-26: three pauses were the app leaving (shown) and two likely were.

## Not done

- Nothing of the queue. The keep-raw copy (B226's "what must be kept") is a proposal only, as the queue asks.

Records: `evidence/B226_SESSION_REVIEW_2026-11-29.md`, `KNOWN_ISSUES.md` (one line), `logs/b226_git_status.txt`, `handoffs/SESSION_B_STATUS.txt`.
