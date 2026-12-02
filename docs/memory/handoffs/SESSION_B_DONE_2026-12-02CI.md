# SESSION B — done, 2026-12-02 CI (QUEUE_2026-12-02CI: B280-B282; read line 02:41:33Z, limit 04:11:33Z)

**Finished:** 02:53Z, inside the limit. All three items done, in order.

**Checked first:**
- Only `privyhub-companion` and `privyhub-diag` active, plus the session-review timer.
- The companion's lines: **twenty-two** `PRIVYHUB_*` drop-in lines, with the home trial.
- `git status --short` clean; HEAD `eddcf69d`.
- No game running before the Opal was read.

**Rules kept:**
- No config, flag or unit of the live hub changed; no unit restarted.
- No title, stream or adb. Nothing installed. No APK built. No sudo, no nft.
- **The Opal:** read over the hub's existing key with read-only commands, the output masked. Nothing written, nothing restarted. **No scan run**: it would take the radio off its channel.
- **The hub's session table** was not written: `air` ran on a copy, hash `6b42a114…` before and after.
- **Nothing deleted.** Left on the main disk, not in the tree, under `~/privyhub_scratch/b281_2026-12-02/`:
  - the table copy;
  - four mutation copies;
  - the redact check's added-lines file;
  - an empty `tmp/` used as TMPDIR.
- The redact check is OK on every new file and every added line.

## B280
- **As set:** 5 GHz `auto` → 36 at 80 MHz, US. Power 25 dBm asked, 23 in effect.
- **What it may do:** 36-48 23 dBm; DFS 52-144 23 dBm; **149-161 25 dBm** (2 dB over 36).
- **The onn as the Opal sees it:** not readable. This driver keeps no signal, rate, retry or failure per station. Its log shows one stream at 80 MHz.
- **Found:** 7 firmware asserts on the best-effort send queue, all on 11-30: 6 inside that evening's onn play, 1 just before a short onn stream.
- **The one change for the user's hand:** 5 GHz **Bandwidth 40 MHz**, **Channel 36**.
  - Way back: 80 MHz, Auto.

## B281
- `session_review.py air [--since DATE]` and the catch-up's line. `AIR_RULE` is written in the tool; the width comes from the rates.
- Over a copy: **4 sessions since build F**. The rule needs 5 a side.

## B282
- Two insertions: `KNOWN_ISSUES` and the assessment's H1 row.
- Not shown; the marked part was worse. The likely reason is the video queue's 3.0-ms turn at 29 Mbps.

## Tests
- `tests/b281_air`: 11 tests, three runs OK. 4 mutations caught.
- The 11 old suites covering `session_review.py`, once: all OK.

## Not done
- The neighbours per channel: no scan run, and the cached list was empty.
- **Not known:**
  - which device the Opal's one 5 GHz station is (not shown without an address);
  - whether the onn can use 149-165;
  - whether the firmware applies the WMM turns.

**Record:** `evidence/B280_OPAL_RADIO_2026-12-02.md`.
