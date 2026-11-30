---
memory_schema: 1
as_of: 2026-11-30
status: TASK HANDOFF — session A, on the user's go, the onn at home. Written by session B (queue CD, B260); NOT RUN. Does a lower start rate or stronger FEC on the direct path, or the overlay path, take away the heavy loss at home? Read first evidence/B256_HOME_PATH_AND_LOSS_2026-11-30.md
---

# ONN HOME PATH — one sitting on the onn

**Before anything:**
- Queue CD committed; `git status --short` empty; no game running.
- Only `privyhub-companion` and `privyhub-diag` active (and the session-review timer); twenty-one drop-ins and lines.
- The onn on E `990770b1…` with `frame_pace` 1, `shown_pace` 1, `press_timing` 1 (a reboot clears them: set them back if so).
- Else stop and say so. No address, MAC, SSID, endpoint, serial, pad id, title or game path in the record; a network is "the hub's own Wi-Fi" or "the house's Wi-Fi". **The Opal is not touched.**

## 0. The way back, written first
- **The hub:** each drop-in this sitting adds is moved to `~/privyhub_dropins_off/`, then `systemctl --user daemon-reload` and one companion restart **with no game running**; twenty-one lines again, `e1_suite` `ADOPTED` = the live environ.
- **The onn:** nothing installed. E stays with its three properties; if the user moved the onn to another Wi-Fi for the overlay part, the user puts it back (asked in hand step 7).

## 1. Pre-register (before any change)
- Write `onn_home_path_preregistration.md` and sha256 it:
  - the parts: **D** direct as today; **S** direct with `PRIVYHUB_LAN_START_RUNG=5000`; **F** direct with `PRIVYHUB_FEC_SCHEME_LAN=xor8_2`; **O** the overlay path, only if hand step 1 says how;
  - their order, drawn with `python3 -c "import random; print(random.sample(['D','S','F'] + (['O'] if O else []), 3 + bool(O)))"` (recorded, **not told to the user**);
  - §3's rule and rows, as here.
- Each part's hub change is one drop-in (`lan-start.conf` or `fec-lan.conf`) added before the part and moved off after it, each with daemon-reload and one restart **with no game running**. D and O run on the twenty-one lines.

## 2. The hand steps (the onn at home, one pad, the same save every part, about 5 minutes each)
1. "Some of your games go through Tailscale at home: how do you put the onn on that at home, or is that only the tablet?" — reply **how (one line), or "only the tablet"** (then no part O).
2. "Pick one of your PrivyHub saves to use for every game." — reply **which save (1, 2 or 3)**.
3. "Start your game, LOAD that save, play about 5 minutes, end the game; how did it look?" — reply **one line**.
4. "The same again, the same save, about 5 minutes, end it; how did it look?" — reply **one line**.
5. "Once more, the same save, about 5 minutes, end it; how did it look?" — reply **one line**.
6. (only with part O) "Put the onn on Tailscale the way you said, then the same save, about 5 minutes; how did it look?" — reply **one line**.
7. (only with part O) "Put the onn back the way it was for home, and tell me when it is." — reply **"done"**.

Session A, between parts (no game running): the part's drop-in on or off, daemon-reload, one restart, the companion's lines read back.

**Each part, recorded** (from `tools/frame_pace_read.py` on its report, and `tools/session_review.py ingest` into a table copy):
- the user's line;
- lost a minute before and after FEC (`loss_pre/post_fec_per_min`) and unrecoverable groups a minute (`video.fec_unrecoverable_groups` / minutes);
- late frames a minute (`stale_per_min`);
- the panel's never-shown and shown-twice a minute, and press to shown p50 / p95;
- the link: `link_rssi_dbm`, `link_rx_mbps`, `link_frequency_mhz` medians (channel number only);
- the start rung (`start_rung` on the first sample row), and the relay's `scheme_source` (F: `lan_env`).

## 3. The rule (written before the data)
- **A part is better** if its unrecoverable groups a minute are under half part D's **and** the user's line is smooth where part D's is not.
- **Not shown** if the user's lines do not differ.
- Anything else: not settled; say what each part showed.
- **Caveat, written now:** loss varies most by session (the median 5.9 a minute, 10 of 146 sessions hold 60 %), and the link's receive rate decides much of it. Record each part's `link_rx_mbps` beside the rule; a part whose link read 29-58 Mbps most of the time is marked "slow link" and not counted as a pass.

## 4. The close
- Every drop-in of this sitting off (§0), twenty-one lines, `e1_suite` `ADOPTED` = the live environ.
- Nothing adopted in this sitting: a flag that passes goes to Cowork for adoption.
- The record: `evidence/ONN_HOME_PATH_<date>.md`.
