---
memory_schema: 1
as_of: 2026-12-03
status: TASK HANDOFF — session A, on the user's go. Rewritten by session B (queue CN, B304) after the third try (12-03): the first stream through the in-app node on the onn RAN (direct, no code, the start from the app node) and was stopped by a bar taken from the emulator; §4's bar is now the onn's own (B301). NOT RUN with this text. The in-app node against the Tailscale app, on the onn on the house's Wi-Fi; the 60-second check first, and no part unless it passes; at the close the user's choice kept by the app's stored setting. The earlier texts (B300, B295, B290) are kept below the line. Design: handoffs/APP_OVERLAY_DESIGN.md §5
---

# ONN OVERLAY IN APP — the Tailscale app against the in-app node, one sitting on the onn (fourth try)

Words to the user: **"the Tailscale app"** (never "the system overlay app"), **"a normal game"**, one plain step at
a time, nothing about adb at the TV. **Every wait has a length said with it**; a step that runs past what was said
gets a new length said before it runs on. Records still say "the overlay".

## 0. What this rests on (session A reads it; the user hears none of it)
- **12-03, the third try** (`evidence/ONN_OVERLAY_IN_APP_2026-12-03.md`): **the stream ran on the onn through the
  in-app node** — 84 s, `path: overlay_in_app`, direct at start and end, no code, the launch and the stream's start
  from the app node, pictures all the way (max gap 288 ms), 0 unrecoverable groups. **Stopped on the old bar** (frames
  shown 87.6 % against 90 %, a bar taken from the emulator). **Under §4's bar below it passes.**
- **The bar's source:** `evidence/B301_CHECK_BAR_AND_INAPP_STREAM_2026-12-03.md` — the onn's own F streams: frames shown
  over received 79.7-90.8 % at 60 s (the pacer's catch-up drops, 124-664 a minute on every onn stream); the 90 % bar
  would have failed 6 of 7. The report now carries `frame_ledger` (every frame between received and shown, `unaccounted`
  last) and `overlay_decided_by` (`property` or `setting`).
- **The emulator proof** (`evidence/B297_OVERLAY_STREAM_PROOF_2026-12-03.md`, sha256 `e53326ee…`) and CM's fixes stand.
  **The stored setting (B303) shown in the emulator:** ticked in Settings, two restarts, no property, a 69-s stream
  through the in-app node, the report `overlay_decided_by: setting`. **Not proven:** the setting on the onn; the onn
  has run the in-app node for one 84-s stream. With the setting on, the menu's first load can run before the node is
  up ("Companion unreachable" until Refresh): if the TV shows it, "Please press Refresh at the top of the screen.
- **The codes:** as the third version's §0 table below (unchanged).

## 1. Before anything
- Queue CN committed; `git status --short` empty. Nobody playing. Only `privyhub-companion` and `privyhub-diag` active
  (and the review timer); read the companion's lines, do not assume a count (twenty-two with the home trial).
- The onn's in-app node is already signed in (12-03 00:51Z; its copy in the app's files, kept by `install -r`). No phone
  step unless the TV shows a code; if it does, §4 of B295 below, word for word.
- The onn: F, the house's Wi-Fi, the Tailscale app on, the Hub host the hub's one-label name, every `debug.privyhub.*`
  empty (read, do not change).

## 2. The Tailscale app on the TV — checked before every step that goes through it
As the third version's §2 below, word for word.

## 3. The way back (written first), the build, the install
As the third version's §3 below, with: **the build from the tree with CN committed** (the ledger, the setting); the
library `8c173f0e…` read first; its sha256 and size written before the install. Then `setprop
debug.privyhub.overlay_in_app 2` — **the property decides for the sitting** (the setting stays off; the report says
`overlay_decided_by: property`). The way back adds nothing: F has no setting, and `install -r -d` F keeps the app's
settings file, where a stored `overlay_own_connection` is ignored by F.

## 4. The first check: one 60-second stream through the in-app node, read on the hub — before any part
- Nothing of the parts runs before it. To the user and on the hub as the third version's §4 below (the start, `node_read.py`
  at 60 s, "Don't Save", the game ended).
- **Read:** the raw client report: `path: overlay_in_app`, `path_why: measure`, `overlay_decided_by: property`,
  `overlay_conn` / `overlay_conn_start`, no `overlay_fail`; the companion's log: the start **from the app node's own
  overlay address** (compared in memory, never written); `decoder.max_output_gap_ms` and `shown_pace.max_gap_ms`;
  **frames shown** = `decoder.rendered_frames` / `decoder.queued_frames`, and `frame_ledger.unaccounted`.
- **Pass =** the path `overlay_in_app`, no code, the start from the app node, **no picture gap over 2 s**, and **frames
  shown at or over the onn's own lowest tenth at the stream's length: 79.7 % at 60 s, 80.6 % at 84 s, 82.0 % at 120 s**
  (a report between two lengths: the shorter's bar). Relayed is not a fail: say it, keep it in the pre-registration,
  read it again a minute into part I. `frame_ledger.unaccounted` not 0: say it in the record; not a fail.
- **Not passed:** the code (§0) or what is missing, said in one plain sentence to the user ("The test did not work; we
  will stop here tonight, and I will put the TV back as it was — about five minutes."); no part; the way back; the
  record's first line says so. A fail costs the user ten minutes and no more.

## 5. The parts — only after §4 passed
As the third version's §5 below (S and I, 7 minutes each, the order drawn and pre-registered, the rule, §2's check before
each part, `node_read.py` a minute into part I, the hub's line with its words to the user first). Per part also:
frames shown per minute, `frame_ledger`, and the decoder's queue overflows a minute (B301's record, B302: the in-app
node's clumps are the thing to read).

## 6. At the close — the user's choice kept by the stored setting
- The user says where the onn stays (which Wi-Fi; the Tailscale app on or off; **which connection**). The onn's pin (F)
  moves only at their word; otherwise the way back.
- **Their choice is the in-app node:** the new build stays; the property is cleared (`setprop
  debug.privyhub.overlay_in_app ""`, read back empty) and **the choice is kept by the app's own setting**, which a
  restart of the TV does not clear: one hand step at the TV — PrivyHub → Settings → **"Use PrivyHub's own connection"**
  (right under the Hub host) → tick → Save. Before sending the user in, count the presses to the box and to Save on the
  hub's emulator or the onn's screen (the list is long); say them. Then one short stream: the report says
  `overlay_decided_by: setting`, `path: overlay_in_app`. If the box will not stay ticked or the report says otherwise:
  the property `1` for tonight, one KNOWN_ISSUES line, and the way back at the user's word.
- **Their choice is the Tailscale app:** the way back (F), as the third version's §3.
- The record: `evidence/ONN_OVERLAY_IN_APP_<date>.md`, ten lines first (§4's verdict on the onn's bar first, then the
  pre-registration and its hash, the parts, the rule's verdict, any code, the setting's state at the close, the way
  back). Nothing committed. No address, endpoint, node name, sign-in link, SSID, title or pad id.

---

## The third version (B300, run 12-03: the stream ran on the onn, stopped on the 90 % bar), kept as written

# ONN OVERLAY IN APP — the Tailscale app against the in-app node, one sitting on the onn (third try)

Words to the user: **"the Tailscale app"** (never "the system overlay app"), **"a normal game"**, one plain step at
a time, nothing about adb at the TV. **Every wait has a length said with it** ("about two minutes"); a step that
runs past what was said gets a new length said before it runs on. Records still say "the overlay".

## 0. The proof this rests on (session A reads it; the user hears none of it)
- **`evidence/B297_OVERLAY_STREAM_PROOF_2026-12-03.md`**, sha256 **`e53326ee1c0e5dab65a8f27c61d0a6853732bf8e6c3f2ef523dd0883b59f4dcb`** (as written by queue CM). In the
  hub's Android 14 emulator, from the app's own menu: **whole streams through the in-app node** — pictures for over
  three minutes under each value, five starts and ends in a row under value `1` and value `2` on the final build,
  `path: overlay_in_app`, direct, 0 lost, the game ended each time, the hub's rows from the app node's address.
  Library **`8c173f0e…`** (`overlay/AAR_PIN`); test APK (x86_64, emulator only) `0cb05aaf…`.
- **What 12-02 hit, fixed by CM (B297)** — the build must come from a tree with CM committed:
  the stream screen stopped the node itself (it took the menu's loopback host for "not local"), so no start call
  left the TV; the session declared the Tailscale app's address instead of the node's; the default route named the
  Tailscale app's tunnel (the three SELinux denials, no port mapping).
- **Not proven by the emulator:** 32-bit ARM under a stream; the onn's own decoder; the house's Wi-Fi. The
  emulator's decoder stalled in 3 of 21 streams (its own; the network clean) — so the first check below reads
  frames shown, not only frames received.
- **The codes.** A failed step shows its code on the TV, logs `PrivyHubOverlay: … code=<code>` and puts
  `overlay_fail` in the next report. Read the code; nothing else is needed to know where it stopped:

  | code | means |
  |---|---|
  | `netlink_denied`, `no_interfaces`, `interfaces`, `state_dir`, `port_in_use`, `start_other` | the node did not start (B292's table, below the line) |
  | `control_unreachable`, `no_sign_in_code`, `sign_in_not_done`, `sign_in_refused` | a sign-in was wanted and did not happen |
  | `hub_not_found`, `timeout`, `forwarder_<kind>`, `library_missing`, `no_hub_name`, `error` | as in B295's table, below the line |
  | `loopback_host` | the stream screen was handed a loopback host and the node is up for no Hub host (CM: should not happen) |
  | `gate_timeout` | the stream screen waited 45 s for its path (the sign-in's own minutes not counted) |
  | `start_not_sent` | the start call found nothing listening on the TV (12-02's failure) |
  | `start_no_answer`, `start_cut_off`, `start_no_name`, `start_bad_answer`, `start_refused`, `start_failed` | the start call left and was not answered / was cut / no name / a bad answer / the hub said no / other |
  | `decoder_no_output` | the stream came and the TV's decoder showed nothing for 15 s |
  | `stuck_<phase>`, `not_stable` | the start gate waited 15 s in that phase / frames came but never steady |

## 1. Before anything
- Queue CM committed; `git status --short` empty. Nobody playing. Only `privyhub-companion` and `privyhub-diag`
  active (and the review timer); read the companion's lines, do not assume a count (twenty-two with the home trial).
- **The onn's in-app node is already signed in** (2026-12-03 00:51Z; its copy is in the app's files, which F's
  `install -r` kept). **No phone step** unless the TV shows a code; if it does, §4 of B295 below, word for word.
- The onn: F, the house's Wi-Fi, the Tailscale app on, the Hub host the hub's one-label name, every `debug.privyhub.*`
  empty (read, do not change).

## 2. The Tailscale app on the TV — checked before every step that goes through it
Every step from the hub to the onn goes through the Tailscale app on the TV: adb, the install, the property, the
sampler's reads, and part S's stream. **Before each, read that it is up:** on the hub, `tailscale status --json`,
the onn's own peer entry (the TV's, not an app node), `Online` true — held in a variable, never printed.
**Down:** say to the user, and nothing else: "Please open the Tailscale app on the TV and switch it on. Tell me
when it says Connected." Read again after their word; still down after two tries: stop, the way back's last step at
their word, one KNOWN_ISSUES line. (12-02: it went down once mid-setup.)

## 3. The way back (written first), the build, the install
As B295's §3 below, with: **the build from the tree with CM committed**; `sha256sum
~/privyhub_toolchains/out/privyoverlay.aar` = **`8c173f0e…`** first (`overlay/build_aar.sh` rebuilds it to the
same hash); `-Pprivyhub.abi=armeabi-v7a`, about 18.9 MB; its sha256 and size written before the install. To the
user before the install: "I am putting a new PrivyHub on the TV. It takes about two minutes; nothing to do."
Then `setprop debug.privyhub.overlay_in_app 2`. The Hub host is the hub's name: `overlay_hub` not set.

## 4. The first check: one 60-second stream through the in-app node, read on the hub — before any part
- **Nothing of the parts runs before it** (no drop-in, no restart, no pre-registered order).
- To the user: "Please open PrivyHub on the TV and start a normal game — no need to load a save. Play for one
  minute; I will tell you when to stop." At **60 s**, on the hub: `python3 -I PrivyHub/overlay/node_read.py`
  (the node's status a minute in: online, direct or relayed, and the rate the hub sends it). Then: "Thank you —
  please go back to the PrivyHub menu and choose Don't Save." The game ended (`/plugins/games/status`).
- **Read:** the raw client report: `path: overlay_in_app`, `path_why: measure`, `overlay_conn` / `overlay_conn_start`,
  no `overlay_fail`; **frames shown** (`decoder.rendered_frames`) at least 90 % of frames received; lost after FEC
  and late frames a minute; the companion's log: the stream's start came **from the app node's own overlay
  address** (compared in memory with the node's entry; never written).
- **Pass =** path `overlay_in_app`, no code, pictures shown, the start from the app node. **Relayed is not a fail**:
  say it, keep it in the pre-registration, read it again a minute into part I.
- **Not passed:** the code (§0) or what is missing, said in one plain sentence to the user ("The test did not work;
  we will stop here tonight, and I will put the TV back as it was — about five minutes."); no part; the way back;
  the record's first line says so.

## 5. The parts — only after §4 passed
As B295's §5-§7 below (S and I, 7 minutes each, the order drawn and pre-registered, the rule), with:
- before each part, §2's check; between parts, to the user: "I am setting up the second part — about three
  minutes. Please stay on the PrivyHub menu.";
- in part I, a minute in: `node_read.py` again (direct or relayed, said in the record);
- the hub's line for the parts (the sitting's two drop-ins, one restart): to the user first, "The hub restarts
  — about a minute; the TV may say the hub is away."

## 6. At the close
As B295's §8 below. The record: `evidence/ONN_OVERLAY_IN_APP_<date>.md`, ten lines first (§4's verdict first, then
the pre-registration and its hash, the parts, the rule's verdict, any code, the way back). Nothing committed. No
address, endpoint, node name, sign-in link, SSID, title or pad id.

---

## The second version (B295, run 12-02: signed in, then no stream), kept as written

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
