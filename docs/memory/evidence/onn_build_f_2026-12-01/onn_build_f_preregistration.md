# ONN BUILD F AND THE CLUMPS — pre-registration (session A, 2026-12-01, 00:33Z, before any install)

Task: docs/memory/handoffs/ONN_BUILD_F_AND_CLUMPS_TASK.md (queue CF, 248b88a4).
F = `PrivyHub/app/build/one_build_248b88a4/app-debug.apk`, 248b88a4 / 372, sha256 `b35e7179…`.

## The parts (the onn at home, one PS2 game, one pad, save 1 in every part, 5 minutes each)
- **as_today**: `debug.privyhub.wifi_lock` as read before anything (empty, not set).
- **low_latency**: `debug.privyhub.wifi_lock=low_latency`.
- Set before each part with no game running, read back.

## The order (drawn 00:33:06Z; not told to the user until the rules are read)
`python3 -c "import random; print(random.sample(['as_today','low_latency'], 2))"` → **as_today, low_latency**.

## Read per part
`clumps_at`; `hub_send_over_50_share`, `arr_last_over_50_share`, `shown_over_50_share`; `hub_send_gaps_over_25`;
`stale_per_min`; the panel's never-shown a minute; loss after FEC a minute and unrecoverable groups; the link's
receive rate p50 and its rows at ≤ 58 Mbps; press to shown p50 / p95. Each number names its field.

## The rules (written before the data)
- **Where the clumps are:** each part's `clumps_at`, said as it reads: sent / air / app / not clumped.
- **The lock is better** if its part's `arr_last_over_50_share` is under half the as-today part's, **and** the user's
  line is no worse. The lock is **worse** if the reverse holds (the as-today part's share under half the lock's, and
  the lock part's line no better). Otherwise **not shown**.
- **Short parts:** under 4 minutes = short, recorded as such, not replayed; a short part's numbers are said with
  "short".
- Nothing is adopted in the sitting but F at the user's word. The Wi-Fi lock is only reported.
