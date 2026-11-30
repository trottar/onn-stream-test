# ONN HOME PATH — pre-registration (session A, 2026-11-30, 22:21Z, before any change)

Task: docs/memory/handoffs/ONN_HOME_PATH_TASK.md (queue CD, 221aac19), with the prompt's one addition and one correction.

## The parts
- **D**: the direct path as today (the twenty-one lines + the sampler).
- **S**: the direct path with `PRIVYHUB_LAN_START_RUNG=5000` (drop-in `lan-start.conf`).
- **F**: the direct path with `PRIVYHUB_FEC_SCHEME_LAN=xor8_2` (drop-in `fec-lan.conf`).
- **O**: the overlay path (the twenty-one lines + the sampler), only if hand step 1 says how.

## The order (drawn 22:21:23Z; not told to the user until the rule is read)
- Correction (the prompt): part O, if it runs, is always last (hand step 6: the user must move the onn for it), so
  the draw is over D, S and F only: `python3 -c "import random; print(random.sample(['D','S','F'], 3))"`.
- **Drawn: D, S, F** (then O, if it runs).
- Each part's hub change is one drop-in, added before the part and moved off after it, each with daemon-reload and
  one restart with no game running. D and O run on the twenty-one lines (plus the sampler).

## The addition (the prompt): the onn's background sampler, the whole sitting
- `PRIVYHUB_ONN_SAMPLER=1` as its own drop-in (`onn-sampler.conf`), added with the first restart, moved off at the
  close. It only reads.
- Recorded for every part: the app's own CPU (`onn_app_cpu_p50`) and the others' CPU (`onn_other_cpu_p50` / p90).
- For part O: the share of one core used by the overlay's own app (from the sampler's named rows, its mean over the
  part), named in the record only as "the overlay app" — the tunnel's cost on the onn. If it is never among a
  sample's eight largest, recorded as "below the eighth place (under about 5 % of a core)".

## Recorded for each part
From `tools/frame_pace_read.py` on its report and `tools/session_review.py ingest` into a table copy:
- the user's line (verbatim; if unclear about smooth or frame drops, asked once which it is closer to);
- lost a minute before and after FEC (`loss_pre/post_fec_per_min`); unrecoverable groups a minute
  (`video.fec_unrecoverable_groups` / minutes);
- late frames a minute (`stale_per_min`);
- the panel's never-shown and shown-twice a minute; press to shown p50 / p95;
- the link: `link_rssi_dbm`, `link_rx_mbps`, `link_frequency_mhz` medians (channel number only);
- the start rung (`start_rung`), the relay's `scheme_source` (F: `lan_env`);
- the sampler: the app's CPU, the others' CPU; for O the overlay app's CPU.
- A part shorter than 4 minutes is recorded as **short** and said in the verdict; no replay.

## The rule (written before the data)
- **A part is better** if its unrecoverable groups a minute are under half part D's **and** the user's line is
  smooth where part D's is not.
- **Not shown** if the user's lines do not differ.
- Anything else: not settled; say what each part showed.
- **Caveat, written now:** loss varies most by session (the median 5.9 a minute, 10 of 146 sessions hold 60 %), and
  the link's receive rate decides much of it. Each part's `link_rx_mbps` is recorded beside the rule; a part whose
  link read 29-58 Mbps most of the time (over half its heartbeat rows at ≤ 58 Mbps) is marked **"slow link"** and
  not counted as a pass.

## Nothing adopted
A flag that passes goes to Cowork for adoption. At the close every drop-in of this sitting is off; twenty-one lines.
