# ONN OVERLAY IN APP (second try) — pre-registration (2026-12-02 23:52Z, session A; before any install, drop-in or data)

**The build under test:** `0ddbd49c` / 385, sha256 `16499a9f8bd2e1d1d42f33502b96dcd381ec7d60a1297932340823abece58831`,
18,861,969 bytes, the onn's ABI only (`unzip -l`: `lib/armeabi-v7a/` only; `libgojni.so` 21,093,216 bytes deflated
to 8,960,946), built from the committed tree (`git status --porcelain` empty before and after) with the library
`77af13ef…` (= `overlay/AAR_PIN`, checked first). Installed over F (`b35e7179…`) with `adb install -r`, never an
uninstall, over the overlay path.

**The hub for both parts:** the sitting's drop-ins `overlay-home.conf` (`PRIVYHUB_OVERLAY_HOME_START=1`) and
`onn-sampler.conf` (`PRIVYHUB_ONN_SAMPLER=1`); one restart, no game running. The sitting's: no count moves.

**The parts** (the onn on the house's Wi-Fi, the Tailscale app on in both; one PS2 game, one pad, save 1; 7 minutes
each by the clock; one stream a part; the user changes nothing between parts; session A sets the property from the
hub with no game running):
- **S, the Tailscale app carries it:** `debug.privyhub.overlay_in_app 1`. Expected `path: overlay_system`.
- **I, the in-app node carries it:** `debug.privyhub.overlay_in_app 2`. Expected `path: overlay_in_app`,
  `path_why: measure`, `overlay_conn` direct or relayed. **Anything else in I:** the in-app part did not run; said so;
  **no verdict**.

**The drawn order** (`secrets.randbelow(2)`, 23:51:28Z): **I first, then S.** The user hears only "first" / "second"
and the clock time.

**Read per part:** the user's one line (if mixed or unclear: recorded verbatim, asked once "smooth" or "frame drops");
`arr_last_over_50_share`; loss after FEC a minute; unrecoverable groups a minute; late frames a minute
(`stale_per_min`); press to shown p50 / p95 and `downlink`; the raw client report's `path`, `path_why`,
`overlay_conn`, `overlay_fail`; the table's `path` (`overlay-home` or not; `overlay_home.why`), the start rung and the
climb; the sampler's PrivyHub CPU and everything else's CPU, a minute at a time; the halves of each part.

**The rule (the task's §7):** the in-app node is **kept for the next step only if all three hold**:
1. **the line:** I's line is no worse than S's (smooth ≥ frame drops);
2. **the CPU:** in I, the TV box's whole CPU (PrivyHub + everything else; the sampler's per-minute total, the median
   of the part's minutes, in % of one core) ≤ S's + 10 (a tenth of one core). Either part's CPU not read = this
   clause "not read", and the verdict cannot be "kept";
3. **late frames and unrecoverable groups a minute:** each of I's no worse than S's by more than the gap between
   S's own two halves (|S first half − S second half|, a minute).
Not shown = the in-app node stays behind its property. **A part under 4 minutes is "short"**, said in the verdict,
not replayed. **Nothing is adopted in the sitting;** the build stays on the onn only at the user's word at the close.
