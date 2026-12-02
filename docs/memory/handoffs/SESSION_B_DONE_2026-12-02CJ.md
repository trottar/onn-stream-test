# SESSION B — done, 2026-12-02 CJ (QUEUE_2026-12-02CJ: B283-B285; read line 07:50:44Z, limit 09:50:44Z)

**Finished:** 08:11Z, inside the limit, outside 03:45-05:30Z. All three items done, in order.

- The first read line came at 04:19Z, inside the nightly window. It was answered with the window line only, and nothing was done.

**Checked first:**
- Only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer.
- The companion's lines: **twenty-two** `PRIVYHUB_*` lines, with the home trial.
- `git status --short` clean; HEAD `329ce8dd`.
- No game running before the Opal and the onn were read.

**Rules kept:**
- Nothing installed, updated or removed. No sudo, no nft. No config, flag or unit of the live hub changed; no unit restarted. No title or stream.
- **apt:** only `apt-get -s` (a simulation, no lock).
- **The Opal:** read over the hub's existing key, read-only commands, the output masked on the hub. Nothing written on it.
- **adb:** one read of the onn's version lines (getprop), no game running, then disconnected.
- **The live session table** was not written: hash `6b42a114…` before and after. B285 used a copy.
- **Written outside git:** `logs/update_check/` (the weekly table, the faults, the reads, the onn's version read). One `kind: update` proposal row went to `logs/session_review/proposals.jsonl`.
- **One slip, in my own working output only:** one Opal read printed the two fixed-address entries' private LAN addresses before masking. They are in no file and no record.
- **Nothing deleted by hand.** Left on the main disk, not in the tree, under `~/privyhub_scratch/b283_2026-12-02/`:
  - the table copy;
  - the maker's page and bundle and one model-info reply (`dl/`);
  - the last mutation copy (`mut/`);
  - the redact check's added-lines file;
  - `tmp/`, used as TMPDIR.
- **The redact check:** OK on every new file and every added line.

**Goes live without a commit:** the catch-up's unit runs the working tree. Its next run, 16:37Z today, runs the update check's daily part: an apt simulation, the Opal over its key, and the maker's list. It fills `opal_faults` on the rows it adds.

## B283
- `tools/update_check.py full | daily | faults`. Read only.
- **Waits:**
  - 222 security packages of 225, from lists 47 days old. Automatic updates are off.
  - The kernel 6.12.111.
  - The Android build's pins.
- **Current:**
  - The Opal (4.8.5).
  - The emulators, ffmpeg, Mesa / VA-API, Tailscale, Python, the JDK.
  - The apps (248b88a4).
- **Android:** the onn 14, patch 2026-06-01. The tablet not known.
- **Choices A and B, for your hand:** the commands are in the record. I would choose both.

## B284
- Daily over the key into `logs/update_check/opal_faults.jsonl`. Ingest fills `opal_faults`.
- The update's restart cleared the Opal's log at 03:15:41Z; no faults since.
- B280's seven 11-30 faults are kept from its record: 3, 2, and 2 outside a session.

## B285
- **The 03:08Z stream** (fec arm, −71 dBm, 80 MHz) collapsed the way 11-30 21:34Z did: about 2,000 lost a minute, 15 client stalls. Its Opal faults are not known.
- **The Opal now:**
  - 4.8.5; channel 36 at 40 MHz, as set and in effect.
  - The hub's key and the onn's fixed address both survived.
- **The air:**
  - The firmware and the width landed together. The first session after both is `20261202T032456Z-ps2`.
  - NOT YET: 5 before, 1 after.
  - The catch-up's split now goes by session within a day.
  - The slow-row cut leans against 40 MHz. Written in `KNOWN_ISSUES`; the rule is unchanged.

## Tests
- `tests/b283_update_check`: 18 tests, three runs OK. 4 mutations caught.
- The 12 old suites covering `session_review.py`, once after the last change: all OK.

## Not done
- The tablet's Android patch date: not read.
- An upstream advisory list for the companion's packages: not used. They are Debian's packages, so Debian's security list covers them.
- The live table's older rows have no `opal_faults` field. Only rows ingested from now on get it.

**Record:** `evidence/B283_UPDATE_CHECK_2026-12-02.md`.
