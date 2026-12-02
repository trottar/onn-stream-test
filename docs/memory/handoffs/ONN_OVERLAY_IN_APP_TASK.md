---
memory_schema: 1
as_of: 2026-12-02
status: TASK HANDOFF — session A, on the user's go. Written by session B (queue CK, B290); NOT RUN. The overlay built into the app (B287's library, B288's app side) against the system's overlay app, on the onn on the house's Wi-Fi, B289's line on for both. Design: handoffs/APP_OVERLAY_DESIGN.md §5
---

# ONN OVERLAY IN APP — the system's overlay app against the in-app node, one sitting on the onn

**Before anything:**
- Queue CK committed; `git status --short` empty. No game running.
- Only `privyhub-companion` and `privyhub-diag` active (and the review timer). Read the companion's lines; do not
  assume a count (twenty-two with the home trial).
- The onn on F `b35e7179…`, every `debug.privyhub.*` empty. Read, do not change, the PrivyHub "Hub host" setting the
  onn used on 12-02 through the system app: the in-app part needs it to be a local name or a local address
  (`OverlayInApp.isLocalHost`). If it is an overlay address, stop and ask the user before changing anything.

**The way back (written first, before any change):**
- F's APK, its sha256 read and written beside its file name first; `adb install -r` F **over** the new build, never
  an uninstall (the app's data and the user's settings stay).
- `setprop debug.privyhub.overlay_in_app ""` and `setprop debug.privyhub.overlay_hub ""`.
- The sitting's drop-in out (below); daemon-reload; one restart with no game running; twenty-two lines read back.
- The onn back on the Wi-Fi the user names at the close. The in-app node's sign-in: the user may remove that device
  from the overlay's admin page from their phone; the app's own copy goes with F's install only if the user asks
  (`files/overlay/`; F never reads it).

**The build (session A's, from the committed tree):**
- `sha256sum ~/privyhub_toolchains/out/privyoverlay.aar` = `f284d215…` (`PrivyHub/overlay/AAR_PIN`) **first**; a
  mismatch = stop. Rebuilding it with `overlay/build_aar.sh` gives the same hash (checked 2026-12-02).
- `./gradlew :app:assembleDebug -Pprivyhub.overlayAar=$HOME/privyhub_toolchains/out/privyoverlay.aar` (the build
  stops itself on a hash mismatch). The APK's sha256 and size written before it is installed; it is about 17 MB
  larger than F (both ABIs).
- `adb install -r` over F. Then, while adb reaches the onn: `setprop debug.privyhub.overlay_in_app 1`, and
  `setprop debug.privyhub.overlay_hub <the hub's node name>` only if the Hub host is an address, not a name. The
  name is typed on the hub, never written in the record.

**The user's two hand steps, in plain words:**
1. "Please move the TV box to the house's Wi-Fi" (Settings → Network on the onn, as they did on 12-02).
2. "Open PrivyHub. A code will show on the TV: scan it with your phone and approve it there. Nothing to type on
   the TV." Then wait for the menu. (A tablet or the system app is not used for this.)

**The hub's line for both parts:** the sitting's drop-in `overlay-home.conf` with exactly `[Service]` and
`Environment=PRIVYHUB_OVERLAY_HOME_START=1`; daemon-reload; one restart with no game running. It is the sitting's,
not a line: `e3_state --check` reads 23 while it is in. The onn sampler on (`PRIVYHUB_ONN_SAMPLER=1`, its drop-in as on
11-30). If the sampler cannot reach the onn in a part, that part's CPU is "not read"; do not ask about adb at the TV.

**The parts** (one PS2 game, one pad, save 1 each time; **7 minutes each, told by the clock**: "play until <time>"):
- **S, the system's overlay app:** the user turns the system overlay app **on**. The app's probe then answers through
  it, so the in-app node is stopped and the report says `path: overlay_system` (`lan_answered_through_vpn`).
- **I, the in-app node:** the user turns the system overlay app **off**. The probe is silent, the in-app node
  carries the stream, `path: overlay_in_app`, `overlay_conn` direct or relayed.
  If I's report says `path: direct` (`lan_answered`), the onn reached the hub's local address without any overlay:
  the in-app part did not run; say so and stop the comparison there.
- **The order drawn**, written in the pre-registration. The user hears only "first" and "second" and which app to
  turn on or off; between parts they back out to the menu and switch the system app themselves.

**Read per part** (`session_review.py ingest --settle-min 0` into a table copy; the rows; the raw client report):
- the user's one line; if it is mixed, ask once which it is closer to, "smooth" or "frame drops";
- **the arrivals over 50 ms**, loss after FEC a minute, unrecoverable groups a minute, late frames a minute;
- press to shown p50 / p95 and `downlink`;
- **the report's `path`, `path_why`, `overlay_conn`** — read from the raw client report: the session review's raw
  copy drops keys with "path" in their name (KNOWN_ISSUES, B288);
- the table's `path`: `overlay-home` when B289 found the peer at home (the `remote_config` row's `overlay_home.why`
  either way); the start rung and the climb;
- **the app's CPU and the others' CPU** (the sampler), and the system app's own CPU in S.

**The rule (written in the pre-registration before any data; the design's §5):** the in-app node is kept for the next
step if I's line is no worse than S's **and** I's app CPU + others' CPU is no more than S's total + 10 % of a core
**and** I's late frames and unrecoverable groups are no worse than S's beyond the spread between the two parts'
halves (no direct part tonight). Not shown = the step stays behind its property. A part under 4 minutes is "short"
and is not replayed. **Nothing is adopted in the sitting.**

**At the close:** the user says where the onn stays (which Wi-Fi, which way: the system app, the in-app node, or the
hub's own Wi-Fi). The onn's pin (F) moves only at their word; otherwise the way back above.

**The record:** `evidence/ONN_OVERLAY_IN_APP_<date>.md`, ten lines first: the pre-registration and its hash; per part
the readings above; the rule's verdict; the way back done. One `KNOWN_ISSUES` insertion. Nothing committed. No
address, endpoint, node name, sign-in link, SSID, title or pad id in the record.
