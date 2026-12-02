# ONN OVERLAY IN APP — pre-registration (2026-12-02 22:03Z, session A; before any install, any drop-in, any data)

**The build under test:** `66794a09` / 382, sha256 `18bd7ee15a8d2e67e582168f4681b04b3221700aeefe08c1acc09c97a5973aef`,
52,928,464 bytes, built from the committed tree with the overlay library `f284d215…` (= `overlay/AAR_PIN`). Installed
over F (`b35e7179…`) with `adb install -r`, never an uninstall; `debug.privyhub.overlay_in_app=1`.

**The hub for both parts:** the sitting's drop-ins `overlay-home.conf` (`PRIVYHUB_OVERLAY_HOME_START=1`, B289) and
`onn-sampler.conf` (`PRIVYHUB_ONN_SAMPLER=1`); one restart, no game running. They are the sitting's: no count moves.

**The parts** (the onn on the house's Wi-Fi; one PS2 game, one pad, save 1; 7 minutes each by the clock; one stream a part):
- **S, the system's overlay app:** switched on by the user. Expected: the report's `path` `overlay_system`
  (`lan_answered_through_vpn`), the in-app node stopped.
- **I, the in-app node:** the system's overlay app switched off. Expected: `path` `overlay_in_app`, `overlay_conn`
  direct or relayed. **If I's report says `path: direct`** (`lan_answered`): the in-app part did not run; said so, and
  the comparison stops there (no verdict).

**The drawn order** (`secrets.randbelow(2)`, 22:03:11Z): **S first, then I.** The user hears only "first" / "second"
and whether to switch the system's overlay app on or off.

**Read per part:** the user's one line (if mixed or unclear: recorded verbatim, asked once "smooth" or "frame drops");
the arrivals over 50 ms (`arr_last_over_50_share`); loss after FEC a minute; unrecoverable groups a minute; late frames
a minute (`stale_per_min`); press to shown p50 / p95 and `downlink`; the raw client report's `path`, `path_why`,
`overlay_conn`; the table's `path` (`overlay-home` when B289 found the peer at home; the `remote_config` row's
`overlay_home.why`), the start rung and the climb; the app's CPU and the others' CPU from the sampler (and the system
app's own CPU in S) — **"not read" when the sampler cannot reach the onn** (an `error` row or no row); the halves of
each part (first and second half of the stream) for late frames and unrecoverable groups.

**The rule (the design's §5, as the task words it):** the in-app node is **kept for the next step** if all three hold:
1. **the line:** I's line is no worse than S's (smooth ≥ frame drops);
2. **the CPU:** I's app CPU + others' CPU ≤ S's total (app + others, the system app among the others) + 10 % of one
   core (means over the part's sampler rows, % of one core). If either part's CPU is not read: this clause is
   **"not read"** and the verdict cannot be "kept"; it says so;
3. **late frames and unrecoverable groups:** I's late frames a minute and unrecoverable groups a minute are each no
   worse than S's plus the spread between the two parts' halves (for each measure: the larger of |S's first half −
   S's second half| and |I's first half − I's second half|, a minute). No direct part tonight.
Not shown = the step stays behind its property. **A part under 4 minutes is "short"**, said in the verdict, not replayed.
**Nothing is adopted in the sitting**; the build stays on the onn only at the user's word at the close.
