---
memory_schema: 1
as_of: 2026-12-02
status: TASK HANDOFF — session A, on the user's go. Rewritten by session B (queue CL, B295) after the 12-02 sitting stopped at the sign-in; NOT RUN. The in-app node (B292's library, proven in the emulator by B293) against the Tailscale app, on the onn on the house's Wi-Fi, both parts read by the sampler through the overlay. The first version (B290) is kept below the line. Design: handoffs/APP_OVERLAY_DESIGN.md §5
---

# ONN OVERLAY IN APP — the Tailscale app against the in-app node, one sitting on the onn (second try)

Words to the user: **"the Tailscale app"** (never "the system overlay app"), **"the code on the TV"**, one plain step
at a time, nothing about adb at the TV. Records still say "the overlay".

## 0. Before the user is asked anything (session A reads these, the user hears none of it)
- **The proof:** `evidence/B291_OVERLAY_ON_ANDROID_2026-12-02.md` — B293 **passed** in the hub's emulator (Android 14,
  SELinux enforcing): the app opened, the in-app node started, reached sign-in needed and showed the code's screen,
  no SELinux denial, its state file written; the same after a reopen and after an emulator restart. Library
  **`77af13ef…`** (`overlay/AAR_PIN`), test APK (x86_64, emulator only) **`031089a1…`**. Its first run on 32-bit ARM
  is this sitting: the emulator cannot run the onn's ABI.
- **The reason codes.** A start that fails shows "Private network not started … Code: `<code>`" on the TV, writes
  `PrivyHubOverlay: start failed code=<code>` to the app's log and puts `overlay_fail` in the next report. Read the
  code; nothing else is needed to know where it stopped:

  | code | means |
  |---|---|
  | `netlink_denied` | Android refused the node a kernel network read (12-02's failure; fixed by B292 — if seen, B292 missed a path) |
  | `no_interfaces` | the app gave the node no network interfaces (Java's list was empty or unreadable) |
  | `interfaces` | the node could not use the interfaces it was given |
  | `state_dir` | the node's folder under the app's files could not be made or written |
  | `port_in_use` | a loopback port the node needs is taken |
  | `start_other` | the node's start failed some other way (the log line has only the code) |
  | `control_unreachable` | the node wants a sign-in but the sign-in server never answered (no Internet from the onn, or the server down) |
  | `no_sign_in_code` | a sign-in is wanted but no code could be drawn |
  | `sign_in_not_done` | the code was on the TV for 5 minutes and nobody approved it |
  | `sign_in_refused` | the sign-in server refused the device |
  | `hub_not_found` | signed in, but the hub is not among the node's peers (the Hub host's name is not the hub's node name) |
  | `timeout` | the node did not come up in time |
  | `forwarder_<kind>` | the node is up but a loopback forwarder could not start |
  | `library_missing` | the APK has no library (built without `-Pprivyhub.overlayAar`) |
  | `no_hub_name` | the Hub host is an address and `debug.privyhub.overlay_hub` is not set |
  | `error` | anything else, including a bad interface list (the step is not named: say so in the record) |

- Queue CL committed; `git status --short` empty. No game running. Only `privyhub-companion` and `privyhub-diag`
  active (and the review timer); read the companion's lines, do not assume a count (twenty-two with the home trial).

## 1. Where the onn is now (read, do not change)
F (`b35e7179…`, 248b88a4 / 372), **the house's Wi-Fi, the Tailscale app on, the Hub host the hub's one-label name**
(the games list loads through the Tailscale app). Every `debug.privyhub.*` empty.

## 2. Reaching the onn for the install — through the overlay first
- On the hub: the onn's overlay address from `tailscale status --json` (its peer entry), held in a shell variable,
  **never written** in a record, log or chat. `adb connect` to it on the onn's adb port, then `get-state` and the
  app's path and sha256 (F). No discovery, no other address.
- **It answers:** install over it (§3), and the sampler reads the onn over the same path in both parts.
- **It does not answer:** one hand step: "Please move the TV box to the PrivyHub Wi-Fi" (Settings → Network); install
  over the hub's own Wi-Fi; then "Please move the TV box back to the house's Wi-Fi"; then try the overlay path
  once more. Still no answer: **stop before the parts** (the sampler cannot read them, so the rule cannot be decided)
  and take the way back's last step at the user's word; one KNOWN_ISSUES line.

## 3. The way back (written before any change), then the build
- **Way back:** F's APK, its sha256 read and written beside its file name first; `adb install -r -d` F **over** the
  new build, never an uninstall; `setprop debug.privyhub.overlay_in_app ""` (and `overlay_hub ""` if set) read back
  empty; the sitting's drop-ins out, daemon-reload, one restart with no game running, the lines read back. The
  in-app node's device: the user may remove it from the Tailscale admin page on their phone; its copy in the app
  (`files/overlay/`) stays unless they ask.
- **The build (from the committed tree):** `sha256sum ~/privyhub_toolchains/out/privyoverlay.aar` = `77af13ef…`
  first (a mismatch = stop; `overlay/build_aar.sh` rebuilds it to the same hash). Then
  `./gradlew :app:assembleDebug -Pprivyhub.overlayAar=$HOME/privyhub_toolchains/out/privyoverlay.aar -Pprivyhub.abi=armeabi-v7a`
  — the onn's ABI only, the library stored packed: **about 18.9 MB** (B294; the 12-02 build was 52.9 MB). Its sha256
  and size written before the install; `unzip -l` shows only `lib/armeabi-v7a/`. `adb install -r` over F.
- **The property:** `setprop debug.privyhub.overlay_in_app 2` (B292's measuring value: the in-app node carries the
  stream even while the Tailscale app is up). The Hub host is the hub's name, so `overlay_hub` is not set.

## 4. The sign-in (the user's one step that needs their phone)
"Please open PrivyHub on the TV. A code will show on the TV: scan it with your phone's camera and approve the new
device there. Nothing to type on the TV." Then wait. Read on the hub: a new peer of the app's node name online; the
app's log has `state=ready`. A code line on the TV instead: read it in §0's table, stop, the way back.

## 5. The parts
- **The hub's line for both:** the sitting's drop-in `overlay-home.conf` (`Environment=PRIVYHUB_OVERLAY_HOME_START=1`)
  and the sampler's (`PRIVYHUB_ONN_SAMPLER=1`); daemon-reload; one restart with no game running. `e3_state --check`
  reads the count plus these two while they are in.
- **The user changes nothing between parts:** the Tailscale app stays on in both. Session A sets the property from
  the hub between parts (over the overlay; no game running):
  - **S, the Tailscale app carries the stream:** `overlay_in_app 1`. The app's probe answers through the Tailscale
    app, the in-app node is stopped, the report says `path: overlay_system`.
  - **I, the in-app node carries it:** `overlay_in_app 2`. The report says `path: overlay_in_app`, `path_why: measure`,
    `overlay_conn` direct or relayed. Anything else in I: the in-app part did not run; say so; no verdict.
- **The order drawn** and written in the pre-registration. **7 minutes each, by the clock** ("please play until
  <time>"). To the user, one step at a time: "Please start <a normal game>, load save 1 with the SAVE / LOAD button,
  and play until <time>." Then "Please go back to the PrivyHub menu." Then the second part the same way.
- **What measuring costs the comparison:** in I the Tailscale app is still up beside the in-app node, so I's
  "others' CPU" carries the Tailscale app's idle work (its keepalives, its own connection to the overlay) that a
  real in-app setup would not have. I is read a little worse than it would be; the rule below is not loosened for it.
  The sampler's own reads go over the Tailscale app in both parts alike.

## 6. Read per part
`session_review.py ingest --settle-min 0` into a table copy; the rows; the raw client report:
- the user's one line ("smooth" or "frame drops"; if mixed, ask once which it is closer to);
- the arrivals over 50 ms, loss after FEC a minute, unrecoverable groups a minute, late frames a minute;
- press to shown p50 / p95 and `downlink`;
- the report's `path`, `path_why`, `overlay_conn`, `overlay_fail` from the raw client report (the session review's
  copy drops keys with "path" in the name);
- the table's `path` (`overlay-home` or not, and `overlay_home.why`), the start rung and the climb;
- the sampler: PrivyHub's CPU and everything else's CPU on the onn, a minute at a time.

## 7. The rule (written in the pre-registration before any data)
The in-app node is kept for the next step **only if all three hold**:
1. I's line is no worse than S's;
2. **CPU: in part I, the TV box's whole CPU — PrivyHub plus everything else — is no more than in part S plus a tenth
   of one core** (the sampler's per-minute total, the median of the part's minutes);
3. I's late frames and unrecoverable groups a minute are no worse than S's by more than the gap between S's own two
   halves.

A part under 4 minutes is "short" and not replayed. Not shown = the in-app node stays behind its property. **Nothing
is adopted in the sitting.**

## 8. At the close
The user says where the onn stays (which Wi-Fi; the Tailscale app on or off). The onn's pin (F) moves only at their
word; otherwise the way back. The record: `evidence/ONN_OVERLAY_IN_APP_<date>.md`, ten lines first (the
pre-registration and its hash; per part the readings; the rule's verdict; any reason code; the way back done); one
KNOWN_ISSUES insertion; nothing committed. No address, endpoint, node name, sign-in link, SSID, title or pad id.

---

## The first version (B290, run 12-02 and stopped at the sign-in), kept as written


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
