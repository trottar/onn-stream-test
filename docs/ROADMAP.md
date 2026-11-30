# PrivyHub / Safe IoT Roadmap — Linux-First + Remote-Foundation Revision

**Revision date:** 2026-09-14 (position marker updated 2026-09-22, 2026-10-05, 2026-11-03, 2026-11-07)
**Predecessor synchronized checkpoint:** C1.1 + native-status privacy checkpoint `0c31c100ec721d687aff6aedbd79bc0cf9343810`
**Roadmap status:** Accepted project plan, **still authoritative and unchanged in structure**. Future secure remote access remains promoted to Phase G after Linux optimization.

---

## 0. Where the work actually is — 2026-11-07 (marker moved; earlier 2026-09-22, 2026-10-05, 2026-11-03)

**The roadmap below is not restructured; only this marker moves.** Authority for the current position is
`docs/memory/CURRENT.md` (the fifteen-line table, the APK, the units, the live work); the records are in
`docs/memory/evidence/`.

- **Phase E is ACTIVE:** E1 frozen, E2 measured (2026-10-06), E3 closed (2026-10-09), E4 closed on the host side
  (2026-10-15, `docs/memory/evidence/E4_CLOSEOUT_2026-10-15.md`).
- **Closed:** Phases A-C (C on 2026-10-05), D-BASE and the D series (the C7 / D8 checkpoint,
  `docs/memory/evidence/C7_D8_CHECKPOINT_2026-09-30.md`). **Phase F has not started.**
- **The G track CLOSED at its checkpoint 2026-11-07** (§G9: 9 met, 3 deferred with their reasons and contracts — the
  travel router, the handheld, Steam — and 2 open: the hub-overlay-down local check, the user's optional hand step, and
  the checkpoint commit, the user's). Its adoptions G-A1 … G-A10 and G-A13 (host) are in §G4 (G-A6 shelved; G-A8
  prepared, never applied). What it leaves open is §G9's list.
- **Phase H OPEN (2026-11-07) — H3 (PS2) first by the user's decision, then H0 (import), then H1 / H2.** Phase F has
  not started; Phase E stays ACTIVE as below.
- **Fifteen adopted lines** (`tools/e1_suite.py` `ADOPTED`), each from its own drop-in under the companion unit:
  live adaptive (C3-L4), the cached guide index (E3-S6A), Snes9x (E3-A2), recovery v2 (E3-A3B), the SNES capture fix
  (E4-S5D), the overlay provider and session identity v2 (G-A1), Opus (G-A2), the link report (G-A3), link recovery
  (G-A4), the fast restart (G-A5) and its unlock (G-A7), `PRIVYHUB_REMOTE=1` (G-A9; acts only on a remote-class
  session), the step in place (G-A10, 2026-11-02), the movie range log `PRIVYHUB_VOD_LOG=1` (G-A13 host,
  2026-11-07). **The one off switch for any line:** delete its drop-in,
  `daemon-reload`, restart the companion.
- **The client:** APK `8ba4d996…` (queue N) is CONFIRMED on the onn (HOME-3, 2026-11-07), every property empty: the
  hold and stable slots on by default (G-A11 / G-A12, B42); the player prompt and the movie retry built in and off
  (the retry's client default comes with queue O's APK).
  `0132b944…` (queue M, HOME-2) is the previous CONFIRMED one, kept; `fcd924c2…` (CL-B14) kept; `554ccf61…` is NOT
  CONFIRMED (HOME-1). B27 and B29 are not in the confirmed APK.
- **Units:** `privyhub-companion` and `privyhub-diag` (B36, the diagnostics keeper; `docs/DIAGNOSTICS.md`) run.
  `privyhub-link-n1` ended 2026-10-31; `privyhub-trip-log` ended 2026-11-01.
- **Live, not a line of its own:** B33 inside line 10 (off: `PRIVYHUB_REWIND_NEEDS_LOSS=0`).
- **Done lately:** the G9 checkpoint (2026-11-07, `docs/memory/evidence/G9_CHECKPOINT_2026-11-07.md`); G-A13 host
  (2026-11-07, the fifteenth line, `docs/memory/evidence/G_A13_VOD_LOG_ADOPTION_2026-11-07.md`); HOME-3 (2026-11-07:
  `8ba4d996…` CONFIRMED); queue N (B41-B45).
- **HOME-4+ (2026-11-08):** APK `cfe0211c…` (queue O) CONFIRMED, the chooser and the movie retry on by default; G-A14
  not adopted (C12 not met), fifteen lines (`docs/memory/evidence/HOME_4_PLUS_2026-11-08.md`).
- **Next:** B's queue O (the player prompt per the user's requirement — 1 player / 2 players / multitap chosen at every
  game start and unpause; the movie retry's client default; HOME-3's two VOD cosmetics; the PS2 probe design H3-P1),
  then A's H3-P1 run (the BIOS and a game on the external drive, the user's hand).

#### Superseded text (kept): the §0 marker as of 2026-10-05

> **Superseded (2026-11-03):** the text below is the 2026-10-05 position (Phase D "ACTIVE", "E3 next"); today's is
> above — see docs/memory/CURRENT.md.

**The roadmap below is not restructured; only this marker moves.**
Authority for the current position is `docs/memory/CURRENT.md`.

- **2026-10-05: Phase C CLOSED** (C5-CLOSE, the user's decisions: the
  1080p rung and the `remaster` preset not adopted, the 4x PS1 source
  stays). **Phase E ACTIVE since 2026-10-05: E1 FROZEN (E1-S1, the suite in
  `docs/memory/architecture/E1_WORKLOAD_SUITE.md`; the VOD row added
  2026-10-05); **E2 MEASURED 2026-10-06 (E2-S1)**; E3 next — the user picks
  the first optimization from E2's ordered list.**

- **Phase D is ACTIVE.** The Linux host runs the companion and the games
  path; D4 PS1 multitap parity is the open functional item.
- **Phase C RESUMED 2026-09-23.** The inserted investigation, **`D-BASE`
  baseline stream health, is CLOSED — BASELINE MET**
  (`docs/memory/evidence/D_BASE_CLOSEOUT_2026-09-23.md`; decision
  `docs/memory/decisions/D-BASE_BASELINE_BEFORE_ADAPTATION.md`, closed).
  Next: `C3.L3a` Part 2 (fix its probe's three defects first), then
  `C3.L4`; C1 is done. **2026-09-28: `C3.L3a` complete (four sessions
  pooled); `C3.L4` AUTHORIZED, single transition per event; live mode
  BUILT (`C3-L4-L1`: SILENT on a clean link, decrease proven on injection,
  increase rule unreachable in attract mode — the user's call; `nft` night
  next); C4 closed (8+1 stays); D7 complete on the adopted build; C5: 1080p60 NOT CAPABLE (stream) at parity, capability-gated; C5-M2's follow-up arms INCONCLUSIVE (link); C5-M3's low rungs screened (720p/4000 passes transport). **2026-10-01: C5 reopened by the user's reading (1080p60 through the ladder); C5-M4 Part 1 measured the PS1 source at native 1080p (4x holds 60); C5-M4A adopted the 4x PS1 source (1920×1080 window) through today's 720p/7000 stream. 2026-10-03: C5-M5 built the 1080p rung on the live ladder behind its flag (off by default, not adopted); the night WORKS AS A RUNG. 2026-10-03/04: C5-M5B set the rung's entry to 415 of 450 from the recorded data (no loss leave met its conditions) and put the PS1 look behind `PRIVYHUB_PS1_LOOK` (`remaster` holds 60 at 720p); not adopted.**
- **`D-BASE`'s loss column is closed.** The wireless-hop packet loss was
  traced to the encoder's per-frame burst and fixed by a 90,000-byte frame
  cap, now a declared field of `native_game_720p60_reference`
  (`D-BASE-P6`, `P6a`, `S3`). The residual correlates with nothing
  measured.
- **Done since:** the headless host (`H2`), the companion as a systemd
  unit (`H3`), link-drop recovery validated on real loss (`R3`-`R3d`),
  the audio cushion (12/17) and audio redundancy (2/4) adopted. **The
  roadmap's own order resumes: remaining Phase C on Linux, then Phase E.**

---

## 1. Current project position

As of 2026-11-03; the detail is in `docs/memory/CURRENT.md` and §0.

| Phase | Purpose | Status |
|---|---|---|
| **A — Emulator Subsystem** | Finish Games/emulation as a normal-use subsystem | **COMPLETE / PUSHED** |
| **B — Diagnostics & Clean Native Baseline** | Make PrivyHub self-diagnosing and remove active Sunshine/Moonlight legacy | **COMPLETE / PUSHED** |
| **C — Adaptive Streaming Architecture** | Portable profile/telemetry/readiness foundation; automatic adaptation on Linux | **CLOSED 2026-10-05** (C5-CLOSE) |
| **D — Linux Migration / Native Linux Baseline** | Move the core server to the Linux prototype and restore normal-use parity | **DONE** — D5-D7 complete; the D8 checkpoint `C7_D8_CHECKPOINT_2026-09-30.md` |
| **E — Linux Core Resource Characterization & Optimization** | Optimize and measure the Linux core with PS1-and-below only; select Prototype 2 from evidence | **ACTIVE** — E1 FROZEN; E2 MEASURED; E3 CLOSED (2026-10-09); E4 CLOSED, host side (2026-10-15) |
| **F — Media Library, VOD & Live TV UX** | Finish local media polish plus substantial Live TV/channel/guide work on Linux | **PLANNED AFTER E** (not started) |
| **G — Secure Remote Access / Portable Client Foundation** | Overlay/provider abstraction, portable trusted-LAN access, WAN session identity/auth, off-site PS1-and-below validation | **CLOSED at its checkpoint 2026-11-07** (§G9: 9 met / 3 deferred / 2 open); G-A1 … G-A10 and G-A13 (host) in §G4 |
| **H — Extended Emulation & User-Content Import** | Build safe user-content ingestion, then characterize N64, GameCube, and PS2 on the established local/remote foundation | **OPEN 2026-11-07** — H3 (PS2) first by the user's decision, then H0, then H1 / H2 ; **H7 PrivyParty: PC-side preparation started 2026-11-10 (separate repo); hub side not started** |
| **I — Home Infrastructure / Broader Plugin Expansion** | Home Assistant/devices, cameras/microphones, storage, broader clients and provider expansion | **FUTURE** |
| **J — Local Intelligence / Voice / Privacy-Aware AI** | Deterministic local automation, small local models, optional user-supplied cloud AI providers, bounded adaptive optimization | **FUTURE** |

### Retired roadmap item

The former OpenBIOS/Open Platform phase is removed from the main roadmap.

PrivyHub will not provide, download, redistribute, or silently substitute ROMs,
ISOs, BIOS/firmware, keys, or equivalent copyrighted/proprietary game content.

Where an emulator requires user-provided firmware/content, PrivyHub will provide
safe import/integration tooling instead.

Open/local dependencies remain an architectural preference when they provide a
practical benefit, but there is no dedicated OpenBIOS phase or Track O.

---

# Phase A — Emulator Subsystem

**Status: COMPLETE / PUSHED**

The existing Phase A implementation and evidence remain authoritative.

Core validated architecture includes:

- NES/SNES/Genesis/PS1 scope;
- RetroArch-managed emulator lifecycle;
- saves/states;
- cheats/mod profiles;
- input profiles;
- four-controller architecture;
- PS1 Port-1 multitap behavior;
- local metadata/art;
- normal End/teardown;
- native PrivyHub streaming/client path.

Do not reopen Phase A unless later platform migration produces new evidence.

---

# Phase B — Diagnostics & Clean Native Baseline

**Status: COMPLETE / PUSHED**

Checkpoint:

```text
ae616352897d418360dc740ef37343ea72e88098
```

Phase B established:

- unified health/diagnostic model;
- event history;
- Self-Test;
- GUI diagnostics;
- sanitized support bundle;
- retention controls;
- Android/client health feedback;
- Sunshine/Moonlight dependency inventory and removal;
- removal of the Moonlight Android package;
- native-only Games regression;
- clean repository/build checkpoint.

Architectural statement:

> PrivyHub native streaming is the only active Games streaming architecture.

---

# Phase C — Adaptive Streaming Architecture

**Status: CLOSED 2026-10-05** (C5-CLOSE, the user's decisions). Phase C
delivered explicit stream profiles, the C2 telemetry contract, live
adaptive bitrate on by default (validated under real loss), the FEC
decision (8+1, adaptive deferred), 1080p60 characterized and built as a
ladder rung behind its flag (not adopted), the 4x PS1 source, and the
generalized source contract — the reusable base for Phase G.
`docs/memory/evidence/C5_CLOSE_2026-10-05.md`. Earlier: RESUMED
2026-09-23 on Linux at C3 after `D-BASE` (baseline met).

Phase C turns the current proven native game stream into a reusable, measurable,
adaptive streaming platform.

**The Windows/GTX 970 reference host language below is historical.** Linux
migration has happened: the companion runs on the HP EliteDesk host with
`h264_vaapi`, wired directly into the Opal since `D-BASE-B2`. Measurements
are still intended to validate streaming architecture and client
capability, **not** to establish the eventual Linux minimum hardware
requirement.

### Phase C remote-readiness constraint

Phase C remains a local-streaming implementation phase, but its outputs are
critical prerequisites for future secure remote operation.

Design Phase C so that later WAN work can reuse, rather than replace:

- named stream profiles and capability gates;
- transport/FEC telemetry;
- RTT/jitter/loss/goodput/queue measurements;
- adaptation reason codes and bounded fallback behavior;
- source/capture -> profile/encoder -> transport/FEC -> decoder boundaries;
- status/session contracts that do not become more dependent on source address
  as durable client identity.

Do **not** add Tailscale, travel-router logic, WAN authentication, or remote
session routing in Phase C. Those belong to Phase G after the Linux core is
migrated and characterized.

Future WAN adaptation should protect interactivity first: reduce quality or
bitrate before allowing queue/buffer growth to create runaway latency. Random
loss and capacity pressure must remain distinguishable so FEC is not increased
blindly during congestion.

The current reference session is not just a 7 Mbps video stream. PCM16 stereo
audio is about 1.536 Mbps before packet/tunnel overhead, and 8+1 video FEC adds
parity overhead. Use roughly 10-11 Mbps outbound per reference session as a
planning estimate for later WAN testing without changing the stable PCM audio
path in Phase C.

## C1 — Explicit stream profiles

Convert current hard-coded behavior into named, inspectable profiles without
changing the validated 720p60 behavior.

Reference profile:

```text
Native Game 720p60
1280x720 @ 60
H.264
NVENC (Windows) / VAAPI (Linux, current)
~7 Mbps target
P1 / ultra-low-latency
GOP 15
no B-frames
max frame size 90,000 bytes   (Linux h264_vaapi, adopted 2026-09-22)
audio queue 12 / 17 packets   (5 ms each; adopted 2026-09-23)
audio redundancy 2 copies, 4-packet offset (adopted 2026-09-23)
RTP-sized UDP, 1200-byte packets
8 data + 1 XOR parity
payload type 96
```

The frame-size cap is a **transport** parameter: it bounds the per-frame
burst that meets the wireless queue, and adopting it cut packet loss 7-9x
at no measurable cost in bitrate, frame rate or encoder time
(`docs/memory/decisions/D-BASE-P6A_FRAME_CAP_ADOPTED.md`). It is honoured
by the Linux `h264_vaapi` path only; the NVENC path ignores it.

Profiles should separate:

- capture resolution/framerate;
- codec/encoder;
- bitrate bounds;
- GOP;
- latency tuning;
- FEC policy;
- audio policy;
- source type.

## C2 — End-to-end transport telemetry contract

Formalize the measurements that future adaptation consumes:

- delivered bitrate/goodput;
- packet loss;
- FEC recoveries;
- unrecoverable groups;
- jitter/inter-arrival behavior;
- RTT/echo latency where useful;
- sender pacing;
- queue/buffer growth;
- decoder starvation;
- stale-frame drops;
- rendered-frame continuity.

Every adaptation decision must be explainable from recorded measurements.

The contract should remain useful on both local and future overlay/WAN paths; later Phase G may add overlay/path-state fields without replacing the Phase C core.

## C3 — Adaptive bitrate

Change bitrate first while keeping resolution and 60 fps fixed.

Required behavior:

- bounded min/max;
- fast decrease / slow increase;
- hysteresis;
- congestion hold-down;
- no rapid oscillation;
- explicit diagnostics/reason codes;
- safe fallback to a known profile;
- protect latency before image quality: degrade quality before queue growth is allowed to run away.

**C3-F1 (2026-09-25):** recovery's encoder restart is level-preserving at
every ladder level, measured WORKING at 5000 / 5500 / 6000 / 7000. This is
the `C3.L4` precondition from `C6-D1` finding 7
(`docs/memory/evidence/C3_F1_RECOVERY_RESTART_LADDER_2026-09-25.md`).

**C3 status, 2026-09-28:** `C3.L3a` **complete** — four pre-registered
sessions pooled; at W 5.0 ramps marked 15/20 (29 marks vs 8.52 chance),
jumps 6/20 (6 vs 3.21), decoys at or below chance
(`docs/memory/evidence/C3_L3A_R4_SESSION4_2026-09-28.md`). **`C3.L4`
AUTHORIZED, single transition per event; live build pending** — the
user's reading: one restart per adaptation event straight to the target,
the existing hold-downs as minimum spacing, no ramps; no live run before a
fault-injection night with the user's `nft`
(`docs/memory/decisions/C3-L4_LIVE_AUTHORIZATION_2026-09-28.md`).

**`C3-L4-L1` (2026-09-28): the live mode is BUILT**, behind
`PRIVYHUB_ADAPTIVE_BITRATE_MODE=live`, off by default.

- **Tests and replays.** 43 live and 21 shadow tests pass; the shadow is
  unchanged. Parity with the shadow night is zero actions. On the
  recorded loss nights there is at most 1 transition in any 10 minutes.
- **Session A** (30 min, clean link): **SILENT**.
- **Session B** (injected FALLBACK): **PARTIAL (B6)**.
  - Met: one transition 7000 → 5000, a 171 ms gap, the blackout, and the
    second trigger refused by the hold-down.
  - Not met: the increase path never fired. The pre-registered rule, 90
    *consecutive* clean reports, is not reachable in attract mode (the
    clean counter peaked at 21 / 32).
- **Next.** The user's call on the increase rule, then the user's `nft`
  night, with the hand-step list in
  `docs/memory/evidence/C3_L4_L1_LIVE_CONTROLLER_2026-09-28.md`.

**`C3-L4-L2` (2026-09-29): the increase rule is the user's blend**
(`docs/memory/evidence/C3_L4_L2_INCREASE_RULE_2026-09-29.md`).

- **The rule.** "Clean" means fps ≥ 57, queue ≤ 1 and gap ≤ 150. The
  stream steps up one rung when ≥ 85 of the last 90 reports since the
  last SSRC change are clean.
- **Session B2 climbed 5000 → 5500 → 6000 → 7000**, one rung per event,
  and held 7000 for 14 min.
  - There was 0 loss at the four transitions.
  - The session scored **PARTIAL (W4)**: the pre-registered close-out
    loss row was missed on two non-transition bursts at 7000.
- **Also built:** per-report sample rows in live, and the user's `nft`
  harness `tools/c3_l4_nft_night.py`, dry-run tested.
- **Next**: the user's `nft` night.

**`C3-L4-N1` (2026-09-29): the first `nft` night, then the user's two
new rules.**

- **Night 1 is NOT "WORKS UNDER LOSS".** Under the capacity cap the
  controller never stepped down.
  - The client drops frames rather than queueing them, so the shadow's
    queue/gap triggers only met their bar inside freezes, which recovery
    owned.
  - Recovery restarted at 7000 nine times in F1.
  - F2 (loss alone), the recovery interlock and the kill switch all
    held.
  - Record: `docs/memory/evidence/C3_L4_NFT_NIGHT1_2026-09-29.md`.
- **The user approved two rules**, live only:
  - **the capacity trigger**: fps < 50 on 5/5 and lost ≥ 50 on ≥ 3/5 →
    FALLBACK 5000;
  - **the recovery-escalation backstop**: two recovery restarts at one
    level within 180 s → one FALLBACK after PLAYING.
- **Built and checked.**
  - Tests: 85 live, 21 shadow, 23 harness.
  - Replays: night 1's caps fire capacity at +13.6 / +16.7 / +19.7 s,
    and nothing fires on any clean-link series (the stop rule PASS).
  - A 30-min live hold was SILENT.
  - Record: `docs/memory/evidence/C3_L4_N1_CAPACITY_TRIGGER_2026-09-29.md`.
- **Next**: the user's `nft` night 2,
  `tools/c3_l4_nft_night.py --only F1,F3`, under its written
  pre-registration.

**`C3-L4-N2` (2026-09-29): night 2, then the user's mild rule.**

- **Night 2 is WORKS UNDER LOSS (F1, F3)**
  (`docs/memory/evidence/C3_L4_NFT_NIGHT2_2026-09-29.md`).
  - Capacity acted at +14 s; the blend climbed to 6000.
  - The recovery restart held 5000 on real loss.
  - **But 6000 under the cap sat degraded for 4 min**, under every bar.
- **The user approved `capacity_mild`**: ROUTINE one rung down on fps <
  57 on ≥ 4/5 and lost ≥ 50 on ≥ 3/5.
- **Built and checked** (102 live tests; the stop rule PASS).
  - On night 2's samples it steps 6000 → 5500 at 119 s into the rung,
    after the reversal hold-down.
  - A 30-min live hold made 0 transitions, but missed the close-out loss
    row on link bursts.
  - Record: `docs/memory/evidence/C3_L4_N2_MILD_CAPACITY_2026-09-29.md`.
- **Next**: the user's `nft` night 3, `--only F1`.

**`C3.L4` CLOSED (2026-09-30): live VALIDATED UNDER REAL LOSS.**

- Night 3 was **WORKS UNDER LOSS (F1)** with the pre-registered shape:
  capacity at +15.5 s, the climb to 6000, `capacity_mild` back at 121 s,
  then HOLD `oscillation` at 5500
  (`docs/memory/evidence/C3_L4_NFT_NIGHT3_2026-09-30.md`).
- The controller as built is authorized
  (`docs/memory/decisions/C3-L4_LIVE_AUTHORIZATION_2026-09-28.md`, the
  close; the rules tabled in `architecture/ADAPTIVE_BITRATE.md`).
- **Live stays behind `PRIVYHUB_ADAPTIVE_BITRATE_MODE=live`, off by
  default. Adoption, meaning live on by default, is pending the user.**
- **ADOPTED 2026-10-01 (`C3-L4-D1`): live is the default**, through the
  unit's drop-in `privyhub-companion.service.d/adaptive.conf`. The user's
  authorization, 2026-09-30: "do the loss row look first and then the
  live default".
  - The harness preflights now accept that one name.
  - Kill switches: delete the drop-in (off), or the disable route (shadow
    for one session).
  - Records: `docs/memory/decisions/C3-L4_LIVE_DEFAULT_2026-10-01.md`
    and `docs/memory/evidence/C3_L4_D1_LIVE_DEFAULT_2026-10-01.md`.
- Open, the user's: the ROUTINE reversal hold-down (~120 s) bounds the
  mild step's delay.

**The C3 required behaviour, and the record that shows each item:**

| item | shown by |
| --- | --- |
| bounded min/max | the ladder 5000-7000 (`LADDER_KBPS`). Decreases refuse `at_floor` at 5000 and increases stop at 7000. The nights never left it (`C3_L4_L1_LIVE_CONTROLLER_2026-09-28.md`; nights 2-3). |
| fast decrease / slow increase | capacity 7000 → 5000 at +14-16 s under a cap (nights 2 and 3); increases one rung per ≥ 93 reports (186 s), 111 / 93 on night 3 (`C3_L4_NFT_NIGHT3_2026-09-30.md`; B2 in `C3_L4_L2_INCREASE_RULE_2026-09-29.md`). |
| hysteresis and congestion hold-down | the blend's 85-of-90 window and the hold-down table. Night 3's two `hold_down` refusals of the mild step (`C3_L4_NFT_NIGHT3_2026-09-30.md`). |
| no rapid oscillation | the oscillation guard: night 3's third direction change became HOLD at 5500 for the session. The rate limit was never reached. |
| explicit diagnostics / reason codes | `trigger` and reason on every decision row; one `sample` row per report; `escalation_armed` rows (`C3_L4_L2_…`, `C3_L4_N1_…`). |
| safe fallback to a known profile | FALLBACK → 5000 on the reference profile; BACK resets to 7000; the disable route on night 1's K; recovery level-preserving (`C3_F1_…`, `C3_L4_NFT_NIGHT1_2026-09-29.md`). |
| protect latency before image quality | decreases act on fps and loss before any queue grows (queue ≥ 1 on ≤ 2 % of the reports under a cap on any night). Under the cap, recovery restarted 9 times on night 1 and 0 times on nights 2-3 (the three night records). |

## C4 — Adaptive FEC

Only after bitrate adaptation is stable.

Distinguish random packet loss from capacity pressure. Do not blindly increase
parity during congestion.

If fixed 8+1 remains the better engineering choice, explicitly defer dynamic FEC
with evidence rather than adding complexity for its own sake.

**C4-D1 (2026-09-24), the pre-registered rule applied to the stored
adopted-build corpus: BUILD (static k+2 first). Adaptive FEC is not
supported.** 8+1 leaves ~9.1 lost/min at the median, mostly two-packet gaps
inside one group. k+2 would restore at most 7.7/min (upper bound), point
estimate ~3.1, at 32 % parity against 16 %. No load column moves with the
loss. C4 moves to a design task, queued behind C3; its first step is a
measured k+2 / 8+1 arm, not an adoption
(`docs/memory/decisions/C4_ADAPTIVE_FEC_2026-09-24.md`).

**C4-M1 (2026-09-25): the measured arm (8+2, `xor8_2`, behind an override)
did NOT SHOW a post-FEC gain.** It won 1 of 3 pairs, with the A median at
69 % of B's. It did recover more, but raised pre-FEC loss 2-3×. The cost
rows were within noise. Nothing was adopted; the profile stays 8+1
(`docs/memory/evidence/C4_M1_FEC_ARM_2026-09-25.md`).

**C4 closed for Phase C (2026-09-28, the user's call: agreed, no
adoption).** `xor8_1` 8+1 stays; the 8+2 arm remains in the tree behind
`PRIVYHUB_FEC_SCHEME`, dormant
(`docs/memory/decisions/C4_ADAPTIVE_FEC_2026-09-24.md`, appended).

## C5 — 1080p60 capability characterization

**Current status — C5 CLOSED 2026-10-05 (C5-CLOSE), on the user's look
and decisions ("Yep agreed").** The user's words: Look 1 (the adopted 4x
source, 720p) and Look 3 (the same at the 1080p rung) *"looked the best,
little difference between them"*; Look 2 (`remaster`) *"was the worst, a
bit less smooth"*.

- **The 1080p rung: NOT ADOPTED.** Built and validated mechanically
  (C5-M5/M5B), it buys nothing visible on PS1 at the TV while costing
  ~1.8× the wire rate, the switch gaps (287-649 ms) and the onn's 1080p
  decode jitter (~300 spikes ≥ 20 ms/min). It stays behind
  `PRIVYHUB_ADAPTIVE_BITRATE_TOP=1080p`, off, for a 1080p-detail source
  (PS2-class, Phase H). Since C5-CLOSE its window skips reports while
  recovery is not PLAYING (S2b).
- **The `remaster` preset: NOT ADOPTED** (stays behind
  `PRIVYHUB_PS1_LOOK`). **The 4x PS1 source stays adopted** (C5-M4A).
- **Look 3, from the logs:** the first try was not at 1080p (its injected
  entry came 6.6 s in, and the 60-s session-age guard refused it).
  **The user repeated it the same night (C5-CLOSE-A): the entry acted
  132 s after PLAYING, and the stream ran ~1.5 min at 1920×1080 / 12600**
  (entry gap 329 ms). The user's words: *"Looked the same and loading the
  game still says 720"*. So the user has looked at the rung's picture and
  saw no difference from the 4x 720p stream, and the decision's grounds
  include the look. The on-screen 720 is the client's constant
  (`NativeStreamActivity.kt:66-67`), not the live size.
- What would reopen it: a 1080p-detail source or a different client.
- `docs/memory/evidence/C5_CLOSE_2026-10-05.md`;
  `docs/memory/decisions/C5_1080P60_CAPABILITY_2026-09-28.md` (the close).

**Earlier status — the user's reading of 2026-10-01: C5 was reopened.
1080p60 is a Phase C deliverable, delivered through the adaptive ladder
as a rung above 7000, not only a characterization.** C5-M1 and C5-M2
characterized the stream on a source with 720p detail (the 879×720
window, upscaled 1.5×) and on an unsettled link. C5-M4 is the
source-side step, with the PS1 source rendering natively at 1080p. The
rung itself, Part 2, is C5-M5 (built behind its flag, below). PS1 comes first, because it maps onto
PS2-class emulation later.

**C5-M4 Part 1 (2026-10-01): the PS1 source at native 1080p — measured
and proposed, nothing adopted.**

- The window becomes 1920×1080 through RetroArch fullscreen, with the 4:3
  picture pillarboxed. The companion's argv is unchanged.
- Beetle PSX HW offers 1x, 2x, 4x and 8x (no 3x).
- **1x, 2x and 4x hold 60** with no stream, with the adopted 7000 stream
  and with the c3 1080p arm. 8x misses by one 256-frame interval.
- **The candidate is 4x**: GPU 21 % against 15 % with the stream.
- Offline, on the 3D demo segment, content SSIM against the 4x reference
  as shown:
  - today 0.838;
  - **the 4x source through today's 720p/7000 0.873** (the quick win, at
    the same link cost);
  - 1080p/12,600/90 KB 0.902 (parity 0.912; GOP 30 0.908).
- The 1080p arms pulse at the IDR rate under the 90 KB cap.
- The proposed source config (a PS1 core override plus internal
  resolution 4x) is written, not applied. The rung's needs are listed for
  Part 2: ~15.4 Mbit/s on the wire, and the actuator's size change.
- `docs/memory/evidence/C5_M4_PS1_NATIVE_1080P_SOURCE_2026-10-01.md`.

**C5-M4A (2026-10-01): the quick win ADOPTED.** The PS1 source now
renders at 4x into a 1920×1080 window: a Beetle PSX HW core override,
plus internal resolution 4x in the base and the six per-title `.opt`.
This was the user's authorization ("Yes apply the 4x config"), adopted by
the pre-registered rows.

- The adopted 720p/7000 stream carries the 4x source.
- A 20-min hold met every row: RetroArch 59.999, client 59.94 fps, 27
  spikes/min, 0 transitions.
- The D7 regression passed 9/9 on the retry.
- The 2D cores are untouched.
- **Next: the rung (Part 2)**, after the 40 MHz change and the LINK-L1
  re-run.
- `docs/memory/decisions/C5-M4_PS1_4X_SOURCE_ADOPTION_2026-10-01.md`.

**C5-M5 (2026-10-02/03): the 1080p rung — BUILT, SHOWN, behind its flag,
NOT adopted.** It sits on the live ladder behind
`PRIVYHUB_ADAPTIVE_BITRATE_TOP=1080p`, off by default.

- **The level**: 12,600 kbps at 1920×1080, the c3 arm's argv.
- **Entry**: from 7000, after ≥ 435 clean of the last 450 reports.
- **Leave**: the existing triggers; the mild bar goes to 7000 / 720p.
- **Holds**: a 10-min re-entry hold; leave-entry-leave → HOLD.
- **What it showed:**
  - **The mid-session size change needs no client change** (R0a). R0b is
    not met as pre-registered on two clauses (record).
  - Tests 119/119, mutations 10/10. With the flag absent, the decisions
    are identical to the closed controller's (377 series).
  - The injection session passed.
  - The 2-h night (01:06) **WORKS AS A RUNG**, with one entry at 111.5
    min and 8.5 min at 1080p.
  - The 30-min daytime hold did not reach the entry (431 of 450).
- **What the replays say:** on this link the entry is rarely reached, and
  the mild bar does not catch the 1080p's bursty loss.
- **Next**: the user's picture look at 1080p (the gate), then the user's
  call on adopting the flag, and the rung's `nft` capacity night.
- `docs/memory/evidence/C5_M5_1080P_RUNG_2026-10-03.md`.

**C5-M5B (2026-10-03/04): the rung's rules from the data, and the PS1
look — behind flags, NOT adopted.** The selection criteria were
pre-registered before the replays.

- **Entry: ≥ 415 of 450** (E415), the strictest candidate that enters
  within 20 min on ≥ 7 of 10 real-input holds. It entered on 8.
- **Leave: unchanged.** No loss-based candidate met the conditions: the
  1080p loss here comes as rare, large bursts.
- Tests 120/120, mutations 14/14, stop rule 0 differences (386 series).
- S1b injection PASSES. S2b daytime is NOT RUNG SHOWN: recovery paused the
  game, then the guards refused the entry.
- S3b night: **DOES NOT WORK AS A RUNG by its rows.** One entry by its own rule at 15.1 min (434 of 450, one short of the old 435), then 104.9 min at 1080p with no leave, no oscillation and 0 recovery (fps 60.18, stale 0.70/min, loss 2.82/min). The miss is the session's spikes: 317.9/min against < 200, the 1080p decode's known rate on the onn (C5-M4's 1080p holds 328-607/min). The entry switch's gap was 649 ms.
- **The look**: `PRIVYHUB_PS1_LOOK=remaster` (4x + bilinear + dither off +
  PGXP) holds 60 at 720p, at +3.8 GPU points.
  - xBR and JINC2 miss 60, and MSAA is not offered (Vulkan-only).
  - At the rung the full preset drops one frame in 4.8 min, so
    `remaster-1080p` is not offered.
  - `tools/ps1_look.sh` is the user's one command per look.
- **Then**: the user's look on the TV and the user's calls — made
  2026-10-05 (C5-CLOSE, above).
- `docs/memory/evidence/C5_M5B_RUNG_RULES_AND_LOOK_2026-10-03.md`.

Characterize 1080p60 using the current development host and onn client.

This is a **stream/client capability test**, not a future Linux resource-sizing
benchmark.

1080p60 should become capability-gated rather than universally assumed.

**C5-M1 (2026-09-28): 1080p60 characterized — NOT CAPABLE (stream) at the
parity candidate** (15,750 kbps, cap 200,000 B). The onn's decoder is
capable (1920x1080 delivered, no client change) and so is the host encoder
(59.99 fps). Over the 5 GHz hop, all three candidate holds missed spikes
and post-FEC video loss, from the per-frame burst at 2.25× the frame
size. The candidate stays behind `PRIVYHUB_NATIVE_PROFILE_ID`, never the
default; nothing is adopted
(`docs/memory/evidence/C5_M1_1080P60_PROFILE_2026-09-28.md`,
`docs/memory/decisions/C5_1080P60_CAPABILITY_2026-09-28.md`).

**C5-M2 (2026-09-29/30): the three 1080p follow-up arms — INCONCLUSIVE
(link), twice.**

- The arms: parity with the 90 KB cap; 80 % with a scaled cap; 80 % with
  the 90 KB cap.
- In both screening nights the adopted 720p B holds missed the baseline
  on loss (3/4, then 4/4). The confirmation night was NOT RUN.
- No arm met the targets on either night.
- `docs/memory/evidence/C5_M2_1080P60_FOLLOWUP_2026-09-29.md`.

**C5-M3 (2026-09-30): the low rungs for Phase G.**

- Offline, content SSIM: 7000 0.994 … 4000 0.990, 3000 0.988, 540p/3500
  0.987. No 4 Hz IDR pulse at any rung.
- Transport, on the conclusive re-run:
  - **720p/4000 passes** (5.0 Mbit/s on the wire), and met every row on
    both nights;
  - 720p/3000 and 540p/3500 do not.
- Nothing joins the live ladder.
- `docs/memory/evidence/C5_M3_LOW_RUNG_SCREENING_2026-09-29.md`.

## C6 — Generalized native source abstraction

Create reusable boundaries for:

```text
source/capture
    ↓
profile/encoder
    ↓
transport/FEC
    ↓
client decoder
```

Games, browser/app, cameras/live sources, and later sources may share lifecycle,
transport, diagnostics, profile selection, and adaptation while preserving
source-specific capture/audio/buffering requirements.

## C7 — Phase C checkpoint

### D-071 Windows stop boundary

The Windows implementation is not required to complete an NVENC-specific
automatic bitrate/FEC controller before Linux migration.

Portable Windows results retained for Linux reuse include explicit profiles,
C2 telemetry, startup stabilization/readiness, fixed-bitrate evidence, and the
backend-neutral actuator capability model.

`video_only_restart` is bidirectionally functional but produces roughly one
second of gameplay interruption and is not accepted for seamless automatic
adaptation.

Automatic bitrate/FEC continuation, Linux bitrate-envelope revalidation, and
backend actuation classification move to Phase D/E.

Acceptance:

- explicit profiles;
- transport telemetry contract;
- adaptive bitrate runtime validated;
- adaptive FEC validated or explicitly deferred;
- 1080p60 characterized;
- generalized source contract established;
- Games regression passes;
- Phase C artifacts are explicitly reusable by future Phase G remote/WAN work without implementing remote transport here;
- clean checkpoint/push.

**C7 status, 2026-09-25 (`C6-D1`), re-read 2026-10-05 after C5's close** — each acceptance item and the record it rests on:

| item | status | record |
| --- | --- | --- |
| explicit profiles | ✓ | C1 (`native_stream_profiles.py`; cap, cushion, redundancy adopted) |
| transport telemetry contract | ✓ | C2 (`privyhub_stream_telemetry_v1`, heartbeat v3, decoder report v2) |
| adaptive bitrate runtime validated | ✓ **`C3.L4` CLOSED 2026-09-30: live VALIDATED UNDER REAL LOSS on three `nft` nights (1 NOT → capacity + backstop; 2 WORKS UNDER LOSS → `capacity_mild`; 3 WORKS UNDER LOSS, the pre-registered HOLD shape); live behind its flag; **live ON BY DEFAULT since 2026-10-01 (`C3-L4-D1`, the unit drop-in; the user's authorization 2026-09-30).** History: shadow built and SILENT; live AUTHORIZED 2026-09-28 (single transition per event); **live BUILT (`C3-L4-L1`): SILENT on a clean link, decrease proven on injection; the increase rule replaced by the user's blend (`C3-L4-L2`: climb 5000→7000 shown on injection); `nft` night 1 (2026-09-29): no decrease under a cap → the user's capacity trigger + recovery-escalation backstop built (`C3-L4-N1`: replays PASS, 30-min live hold SILENT); `nft` night 2 WORKS UNDER LOSS (2026-09-29) → the user's `capacity_mild` built (`C3-L4-N2`: stop rule PASS, 30-min hold 0 transitions); night 3 WORKS UNDER LOSS (2026-09-30)** | `C3_L4_D1_LIVE_DEFAULT_2026-10-01.md`; `decisions/C3-L4_LIVE_DEFAULT_2026-10-01.md`; `C3_L4_NFT_NIGHT3_2026-09-30.md`; the decision's close; `C3-L4-S1`; `C3.L3a` sessions 1-4; `decisions/C3-L4_LIVE_AUTHORIZATION_2026-09-28.md`; `C3_L4_L1_LIVE_CONTROLLER_2026-09-28.md`; `C3_L4_NFT_NIGHT1_2026-09-29.md`; `C3_L4_N1_CAPACITY_TRIGGER_2026-09-29.md`; `C3_L4_NFT_NIGHT2_2026-09-29.md`; `C3_L4_N2_MILD_CAPACITY_2026-09-29.md` |
| adaptive FEC validated or explicitly deferred | ✓ **explicitly deferred** (2026-09-28, the user's call): adaptive not supported; static 8+2 NOT SHOWN; 8+1 stays; arm dormant | `decisions/C4_ADAPTIVE_FEC_2026-09-24.md`, `C4_M1_FEC_ARM_2026-09-25.md` |
| 1080p60 characterized → **delivered through the ladder** (the user's reading, 2026-10-01) | ✓ **C5 CLOSED 2026-10-05 (C5-CLOSE, the user's decisions)**: 1080p60 characterized (C5-M1 NOT CAPABLE at parity; C5-M2 INCONCLUSIVE (link) twice) and **built as a ladder rung behind `PRIVYHUB_ADAPTIVE_BITRATE_TOP=1080p`** (C5-M5/M5B: no client change for the size switch, entry 415 of 450, 105 min at 1080p overnight; the window skips non-PLAYING reports since C5-CLOSE) — **NOT ADOPTED** on the user's look (no visible gain on PS1; cost: ~1.8× wire rate, 287-649 ms switches, the onn's 1080p decode jitter); the `remaster` preset NOT ADOPTED; **the 4x PS1 source ADOPTED** (C5-M4A). Low rungs screened for Phase G (C5-M3: 720p/4000 passes transport). Look 3's first try was at 720p (the entry refused by the 60-s age guard); **the repeated Look 3 was at 1080p (~1.5 min, C5-CLOSE-A) and "looked the same"**: the decision's grounds include the look | `C5_CLOSE_2026-10-05.md`; `decisions/C5_1080P60_CAPABILITY_2026-09-28.md`; `C5_M5B_RUNG_RULES_AND_LOOK_2026-10-03.md`; `C5_M5_1080P_RUNG_2026-10-03.md`; `C5_M4_PS1_NATIVE_1080P_SOURCE_2026-10-01.md`; `C5_M1_1080P60_PROFILE_2026-09-28.md` |
| generalized source contract established | ✓ on paper and as an unused interface | `architecture/NATIVE_SOURCE_CONTRACT.md` (`C6-D1`) |
| Games regression passes | ✓ all 9 scripted rows PASS (D7-R2); the user's hands-on rows reported fine (2026-09-28) | `D7_R1_LINUX_REGRESSION_2026-09-25.md` §R3 |
| reusable by Phase G remote/WAN | stated in the contract (a remote transport is another `Transport`; nothing implemented) | `architecture/NATIVE_SOURCE_CONTRACT.md` |
| clean checkpoint/push | **pending the user's commit of C5-CLOSE** (Code commits nothing); the checkpoint record (appended 2026-10-05) and the git status file are ready | `C7_D8_CHECKPOINT_2026-09-30.md`; `logs/c5_close_git_status.txt` |

**CL-B1 APK ADOPTED (2026-09-30)** by its pre-registered rule, as the
user authorized. The onn now carries **`de072762…835e`**
(`docs/memory/evidence/CL_B1_APK_ADOPTION_2026-09-30.md`,
`docs/memory/decisions/CL-B1_APK_ADOPTION_2026-09-30.md`). The history
follows.

**CL-B1 (2026-09-25):** the client's decoder report can travel as a POST
body, so the request line is no longer its ceiling. The companion accepts
both forms and raises the cap to 128,000, and the slow-event rings grew to
256 + 1,024. Built and tested; the adopted APK is reinstalled; adoption
waits for the user
(`docs/memory/evidence/CL_B1_DECODER_REPORT_BODY_2026-09-25.md`).

---

# Phase D — Linux Migration / Native Linux Baseline

> **Superseded (2026-11-03):** Phase D is done: D5 closed 2026-09-17, D6-R1 replayed 2026-09-24, D7 complete 2026-09-28, D8 checkpointed in `docs/memory/evidence/C7_D8_CHECKPOINT_2026-09-30.md`; Phase E is active — see docs/memory/CURRENT.md.

**Status: ACTIVE — D5 complete/runtime accepted; D7 native Linux regression next; D6 remains deferred unless new evidence reopens it**

Prototype 1 Linux server:

```text
HP EliteDesk 805 G6 Mini
Ryzen 5 PRO 4650G
16 GB RAM
256 GB NVMe
```

The system was intentionally purchased with more headroom than the expected
PS1-and-below requirement so migration can be separated from minimum-hardware
optimization.

Windows installed on the machine is not a project target.

## D1 — Linux appliance baseline

Select and install a stable Linux base with:

- minimal unnecessary services;
- reproducible packages/runtime;
- local-first networking;
- predictable PrivyHub service ownership;
- clean boot/start/stop;
- current data/source-control boundaries;
- diagnostics from the beginning.

Record hardware details relevant to later measurement, including RAM topology,
storage, firmware, thermals, and network interfaces.

## D2 — Migrate platform-neutral companion responsibilities

Preserve established contracts:

- source catalog;
- control API;
- session lifecycle;
- diagnostics/events;
- game identity;
- save/state ownership;
- user-content boundaries;
- plugin/provider contracts;
- capability reporting.

Linux should replace implementation details without needlessly changing these
contracts.

## D3 — Replace Windows-specific backends

Replace behind explicit platform boundaries:

```text
Windows Graphics Capture → Linux capture backend
NVENC                   → generic encoder API + Linux AMD hardware path
WASAPI process audio     → Linux source/process audio
ViGEm                    → Linux virtual input/uinput/evdev path
Windows lifecycle        → Linux service/process lifecycle
```

Preserve behavior, not Windows APIs.

## D4 — Restore PS1-and-below Games on Linux

Required scope:

```text
NES
SNES
Genesis
PS1
```

Preserve:

- discovery/launch;
- video/audio/input;
- four-player architecture where applicable;
- PS1 multitap behavior;
- saves/states;
- pause/resume;
- cheats/mod profiles;
- input profiles;
- metadata/art;
- teardown/recovery.

### D4 controller parity checkpoint — 2026-09-16

Runtime validated on Linux:
- integrated gameplay controls across three different games;
- three different input profiles;
- default/autoconfig and named-profile controller paths after D-084/D-085.

Still required inside D4 before normal-use Games parity is complete:
- PS1 multiplayer / multitap Linux parity;
- representative multiplayer regression after the multitap boundary is fixed;
- remaining D4 normal-use regression/acceptance.

The Windows Phase-A multitap result is the behavior reference. Do not redesign
the feature until a Linux diagnostic identifies the first divergent boundary.

### D4 multiplayer checkpoint — 2026-09-16

Runtime validated on Linux:
- PS1 Port-1 multitap in Crash Bash;
- Players 3/4 available;
- four independent remotes/controllers;
- D-087 XDG/user Config-root portability fix;
- D-087R1 external Config-path metadata fix.

The dedicated multiplayer blocker is closed.

Still required inside D4 before normal-use Games parity is complete:
- representative final normal-use regression/acceptance across the required
  Games lifecycle and feature paths.

After D4 acceptance, continue to D5 media/server restoration.

### D4 final Linux acceptance — 2026-09-16

**D4 status: COMPLETE / RUNTIME ACCEPTED WITH EXPLICIT NO-FIXTURE SKIPS.**

Final representative regression passed:
- Games library/search/art;
- SNES normal launch, video/audio/input, analog-to-D-pad convenience, End and
  uinput cleanup;
- PS1 normal launch, video/audio/input, pause/frozen preview, Save/Load, resume,
  End and uinput cleanup;
- cheat profile;
- IPS mod profile;
- named A8 input profile;
- fresh launch/recovery after repeated teardown;
- previously validated PS1 four-player Port-1 multitap.

Coverage-aware exclusions:
- NES had zero local fixtures and is not claimed as Linux runtime validated;
- Genesis had zero local fixtures and is not claimed as Linux runtime validated.

Final classification:
`D4_FINAL_GAMES_REGRESSION_CONFIRMED_WITH_NO_FIXTURE_SKIPS`

> **The multitap rule (2026-11-08, B63; `docs/memory/evidence/B63_PS1_MULTITAP_CAPABILITY_2026-11-08.md`):**
> - B54's hold-to-join put the port-1 multitap on any PS1 title a third pad joined. On a title without multitap
>   support, player 2 (on 1B) is then dead (HOME-7 C17).
> - **The rule now:** the multitap comes from a join or a pick only for a title whose metadata says it is
>   multitap-capable (`ps1_multitap: port1`, the Phase-A four-player set, or `ps1_multitap_capable: true`); unknown =
>   not. Any other PS1 title stays at 2 ports, and a third pad's hold shows the onn's note with no relaunch.
> - The onn's stored count is capped by the host at every launch. A default-on host change;
>   `PRIVYHUB_PS1_MULTITAP_CAPABILITY=0` = the earlier behaviour.
>
> **Checked at HOME-8 (2026-11-09, `docs/memory/evidence/HOME_8_N64_FIXES_2026-11-08.md`):** the incapable two-player
> title (HOME-7's T1) stayed at 2 ports with a stored count of 3 (`PS1 ports capped: 4 -> 2`), its `.opt` multitap
> migrated to disabled, the third hold showed the note, player 2 worked (C26); a capable four-player title kept four
> ports and three players joined at once (C27). The rule holds as written.

Proceed to D5 media/server restoration.

## D5 — Restore media/server functionality

<!-- PRIVYHUB_D093R2_D5_EXTERNAL_VOD_RUNTIME_VALIDATION:ROADMAP:BEGIN -->
### D5 external-VOD runtime checkpoint — 2026-09-16

D-092 is runtime validated through the normal onn path.

Confirmed:
- scanner-generated external-storage-backed VOD source-start;
- normal movie playback;
- Continue Watching.

Checkpoint-installer history:
- D-093 rolled back because its transformer expected the wrong D5 heading level;
- D-093R1 rolled back because its post-write validation expected a roadmap
  marker that its inserted roadmap block did not contain;
- D-093R2 corrects that installer-only consistency defect.

The temporary symlink is not the final storage architecture.

**Next D5 task:** first-class configurable bulk-media root, preserving the
repo-local default and clean unavailable-storage behavior.
<!-- PRIVYHUB_D093R2_D5_EXTERNAL_VOD_RUNTIME_VALIDATION:ROADMAP:END -->

Restore the currently working media/server functions at the Linux migration boundary without broadening scope:

- companion/control API;
- VOD;
- Live TV/EPG;
- browser/live source where active;
- camera source where active;
- diagnostics/Self-Test;
- Phase C profile/telemetry/stabilization infrastructure;
- existing media state/cache and working playback paths.

### D5 Prototype-1 bulk-media storage constraint

The current Linux Prototype 1 has limited internal disk capacity relative to the
VOD/movie library. During this phase, bulk VOD content may live on an external
hard drive.

D5 must preserve a configurable media-storage boundary:

- do not require bulk VOD assets to be copied into the PrivyHub project or
  internal system disk;
- keep small catalog/metadata/cache/configuration state internal where practical;
- treat an unavailable/unmounted external media root as storage unavailable,
  not as authoritative deletion of the user's library;
- do not hard-code a specific external mount path or removable-storage quirk;
- preserve a migration path from the temporary external disk to later dedicated
  server/storage infrastructure without redesigning VOD/library identity.

This is a deployment/architecture constraint, not a requirement that future
PrivyHub systems use removable storage.

### D5 final closeout — 2026-09-17

**D5 status: COMPLETE / RUNTIME VALIDATED.**

Final focused automated regression passed after the schema-v2 diagnostic
projection repair, followed by a clean manual onn smoke for Live TV playback,
Favorites/guide navigation, and VOD playback.

D5's validated Linux media/server baseline now includes external VOD, Live TV,
EPG, durable Linux TV state, guide UX/status, and responsive TV/Favorites
navigation.

D6 remains deferred. Proceed to D7 native Linux regression, then D8 Linux
baseline checkpoint.

## D6 — Replay deferred UDP investigation

Rerun the saved forward/reverse transport acceptance suite on the representative
Linux + home Opal + onn path.

Classify whether the prior packet timing/duplication pathology was:

- specific to the old Windows/test environment;
- reproduced on the representative Linux + home Opal + onn path;
- or indicative of a broader transport issue.

Do not reopen beyond evidence.

**D6-R1 (2026-09-24): REPLAYED; NOT REPRODUCED in either direction →
specific to the old environment.** Three valid runs each way, idle, on the
host-wired → Opal → onn path:
- same-stamp duplication 0-4 per run, against 476-2,626 on 2026-09-15;
- transformation ~14-20× lower; host UDP errors +0.

The 2026-09-15 runs had the host on its USB Wi-Fi adapter.
(`docs/memory/evidence/D6_R1_UDP_SUITE_REPLAY_2026-09-24.md`)

## D7 — Native Linux regression

Minimum normal-use regression:

```text
server boot/start
client discovery/control
media
Games launch
video/audio/controller
pause/resume
Save/Load
profiles/cheats/mod state
End/teardown
restart/recovery
```

**D7-R1 (2026-09-25): scripted and run twice** (`tools/d7_regression.py`).
- 8 of 10 rows PASS in both passes: boot, discovery, media, launch,
  video/audio/controller (automated part), pause/resume, Save/Load, End.
- restart/recovery VALIDATED (cited: `R3`-`R3d`, `R3c2`).
- profiles/cheats/mod state FAIL as scripted, from a script defect; every
  field read as expected. A next pass scores it directly.
- **NEEDS USER**: controller feel and picture, a ten-minute list
  (`docs/memory/evidence/D7_R1_LINUX_REGRESSION_2026-09-25.md`).

**D7-R2 (2026-09-25)**: the fixed script, in one full pass with a game
active, scored **all 9 scripted rows PASS**, the profiles row included.
restart/recovery is cited.

**D7: complete on the adopted build (2026-09-28)** — 9 scripted PASS,
1 cited (restart/recovery), and the hands-on rows reported fine by the
user with Tekken 3 ("everything ran fine … maybe the smallest of screen
artifacts in the beginning"; `D7_R1_LINUX_REGRESSION_2026-09-25.md` §R3).

## D8 — Linux baseline checkpoint

Acceptance:

- Linux is sufficient for normal core server operation;
- PS1-and-below works through Linux-native A/V/input paths;
- onn client remains functional; **met on D7-R1's scripted rows (2026-09-25)**;
- media/Live TV remain functional;
- deferred UDP suite replayed/reclassified; **met 2026-09-24 (`D6-R1`: not reproduced, specific to the old environment)**;
- no minimum-hardware claim yet;
- clean checkpoint/push.

Architectural statement:

> PrivyHub has a working Linux-native core suitable for formal resource characterization.

---

# Phase E — Linux Core Resource Characterization & Optimization

> **Superseded (2026-11-03):** E4 is CLOSED, host side (2026-10-15, `docs/memory/evidence/E4_CLOSEOUT_2026-10-15.md`), not ACTIVE; Phase E stays active with E1 frozen, E2 measured, E3 and E4 closed — see docs/memory/CURRENT.md.

**Status: ACTIVE (started 2026-10-05, the user's "let's start E1") — E1
FROZEN (E1-S1; VOD added 2026-10-05); E2 MEASURED (E2-S1, 2026-10-06); E3
CLOSED (2026-10-09, E3-A3); E4 ACTIVE — reference re-measured (E4-S1), the
CPU-time floor (E4-S2) and the memory floor (E4-S3, swap off) measured; grab
deferral (E4-S4) and the SNES capture fix (E4-S5) built behind flags, both
REJECTED by their bars on a lossy link; the memory floor closed at 1.5G swap
off (E4-S3B); the fix's bench and deferral's clean-link rerun INCONCLUSIVE
(E4-S5B, E4-S4B, 2026-10-10); the alpha proposal is the user's call.** (Was: NEXT; PLANNED AFTER D.)

Phase E deliberately limits the core emulator workload to:

```text
NES
SNES
Genesis
PS1
```

N64/GameCube/PS2 are excluded until the optimized core baseline exists.

The goal is not merely to benchmark the EliteDesk. It is to **optimize the Linux
implementation as far as worthwhile, measure the complete system, and derive a
lower-cost Prototype 2 from evidence**.

## E1 — Freeze the workload suite

**Status: FROZEN 2026-10-05 (E1-S1)** — the suite document is
`docs/memory/architecture/E1_WORKLOAD_SUITE.md` (it changes only by a
dated amendment); the record `docs/memory/evidence/E1_S1_WORKLOAD_SUITE_2026-10-05.md`.
One command (`tools/e1_suite.py`), one sampler set (`tools/e1_sampler.py`).
Runnable rows, each run twice: idle, PS1 local, SNES streamed, PS1 streamed
(= the 720p60 reference), the 1080p rung (flag, not adopted), the EPG grab
(metadata/storage), PS1 streaming + EPG grabs (concurrency). REPEATABLE: 6
of 7; the concurrency row NOT YET (the stream degrades under the grabs).
ABSENT: Live TV (no unattended channel start), browser and camera sources
(Windows-only; no camera), NES and Genesis (no fixtures). **Amended
2026-10-05 (E2-S1 §1):** E1-VOD added (direct play of a fixed file on the
onn; REPEATABLE); the 1080p-rung row kept by the user.

Representative workloads should include, where present:

- idle Linux + PrivyHub;
- Live TV;
- VOD;
- browser/live source;
- camera/live source;
- NES/SNES/Genesis;
- PS1 local emulation;
- PS1 + native streaming;
- 720p60 reference profile;
- higher Phase-C profiles where applicable;
- metadata/storage work;
- representative concurrent core workloads.

## E2 — Whole-system measurements

**Status: MEASURED 2026-10-06 (E2-S1)** —
`docs/memory/evidence/E2_S1_WHOLE_SYSTEM_2026-10-06.md`: every suite row at
20-min windows (SNES and CONC twice), the table with E1's 5-min means beside,
the known-good reference for this host, and the three pre-registered
answers. **CONC**: during EPG grabs the busiest core rises first and most
(no encoder dup/drop, no host tx drops, relay CPU flat) — hypothesis: the
grab start-up burst delays the stream's send threads. **SNES**: neither
emulator nor encoder starves the other at 20 min; bsnes costs 4.4-5.2 cores
and varies (NOT YET REPEATABLE). **Memory**: the first grab adds ~110 MB
anon to the companion, then steps. Ordered E3 candidates in §8 of the record.

Measure:

- total/per-core CPU;
- process CPU;
- RAM/working sets;
- swap;
- iGPU/render utilization;
- hardware video engine utilization;
- encoder headroom;
- storage latency/throughput;
- network/FEC/decoder telemetry;
- end-to-end latency;
- temperatures/throttling;
- wall/idle power where practical;
- concurrency behavior.

Do not infer lower-tier hardware requirements from one aggregate CPU percentage.

## E3 — Optimization loop

Use:

```text
measured bottleneck
      ↓
narrow hypothesis
      ↓
one optimization
      ↓
fresh benchmark
      ↓
accept / reject
```

Potential areas:

- unnecessary services;
- scheduling/priorities;
- memory footprint;
- avoidable copies;
- capture path;
- hardware encoder path;
- buffering;
- storage/cache behavior;
- plugin lifecycle;
- idle/background work;
- network pacing/buffers;
- concurrency policies.

Optimize before deriving the hardware floor.

**E3 status (QUEUE_2026-10-06, the five items in E2's order, each behind
its own flag, nothing adopted):**

| task | change (flag) | verdict | record |
| --- | --- | --- | --- |
| E3-S1 EPG grab vs stream | grabber at SCHED_IDLE / nice 19 / idle I/O (`PRIVYHUB_EPG_GRAB_PRIORITY=idle`) | **INCONCLUSIVE** (control 0.01 fps off-band); loss unmoved | `evidence/E3_S1_EPG_GRAB_PRIORITY_2026-10-06.md` |
| E3-S2 companion memory after a grab | `malloc_trim(0)` after each forced refresh (`PRIVYHUB_EPG_MALLOC_TRIM=1`) | **REJECTED** (PSS 155 MB at the window's end; the parse is live through each grab) | `evidence/E3_S2_COMPANION_GUIDE_RETENTION_2026-10-06.md` |
| E3-S3 grabber cost | node started directly, no `npm run` (`PRIVYHUB_EPG_DIRECT_NODE=1`) | **REJECTED** (3.3 CPU-s per grab vs bar 2.25; the cost is the node grabber's own start-up) | `evidence/E3_S3_GRABBER_COST_2026-10-06.md` |
| E3-S4 SNES core | a lighter core (`PRIVYHUB_SNES_CORE`, prepared, not applied) | **NOT RUN** (no lighter core installed; the fetch was refused by the session's permission policy) | `evidence/E3_S4_SNES_LIGHTER_CORE_2026-10-06.md` |
| E3-S5 streaming's fixed cost | the audio sender's pacer: one timed wait per packet (`PRIVYHUB_AUDIO_SENDER_PACING=frame`) | **REJECTED** (sender 13 → 2.5 % of a core; run 1's loss 106.5/min > 3 × control; run 2 met every clause) | `evidence/E3_S5_AUDIO_SENDER_COST_2026-10-06.md` |

Nothing ACCEPTED; nothing adopted. The queue ran all five, in order, on 2026-10-06.

**Queue B (`QUEUE_2026-10-06B.md`):**

| task | change (flag) | verdict | record |
| --- | --- | --- | --- |
| E3-S5B audio sender, decided | E3-S5's flag, 5 interleaved runs (C F C F F) | **REJECTED** (F2 underruns 18 > 16); loss not burstier (pooled median 10 vs 5, no minute > 100) | `evidence/E3_S5B_AUDIO_SENDER_PACING_DECISIVE_2026-10-06.md` |
| E3-S6 guide-metadata parse | cached slim index (`PRIVYHUB_EPG_GUIDE_INDEX=cached`) | **MEMORY ACCEPTED** (META companion 34 MB vs 161); **STREAM REJECTED** (CONC 773 / 1,273 loss/min; +1 s peak 21-28 vs 56-65) | `evidence/E3_S6_GUIDE_INDEX_2026-10-07.md` |

One item ACCEPTED (E3-S6's memory half); nothing adopted — the user's decision.

**Queue 2026-10-07 (`QUEUE_2026-10-07.md`) — E3's first adoption:**

| task | change (flag) | verdict | record |
| --- | --- | --- | --- |
| E3-S6A guide index adopted | `epg-index.conf`: `PRIVYHUB_EPG_GUIDE_INDEX=cached` (the user: "1. Adopt") | **ADOPTION STANDS** (META 33.6 MB, 257/0 grabs; PS1-STREAM 10.4 % / 59.98 fps; CONC reported 1,312/min) | `evidence/E3_S6A_GUIDE_INDEX_ADOPTION_2026-10-07.md` |
| E3-S5C audio sender, timed wait + final spin | `PRIVYHUB_AUDIO_SENDER_PACING=frame_spin`, 5 interleaved runs | **ACCEPTED** (sender 6 %, companion 17.6 %; underruns 13 / 9 / 5 vs 17 / 14; loss median 4 vs 2.5) — not adopted | `evidence/E3_S5C_AUDIO_SENDER_PACING_SPIN_2026-10-07.md` |
| E3-S4 SNES core, run | Snes9x 1.63 (`PRIVYHUB_SNES_CORE=snes9x`; the core placed by the user) | **ACCEPTED** (RetroArch 8.2 / 9.3 % of a core vs 436 / 517; host 7.4 / 7.9 % vs 43 / 50; REPEATABLE) — not adopted; the look and the licence are the user's | `evidence/E3_S4_SNES_LIGHTER_CORE_2026-10-07.md` (supersedes 2026-10-06's NOT RUN) |

E3-S6A adopted; E3-S5C and E3-S4 ACCEPTED, then decided in E3-A2:

| task | change (flag) | verdict | record |
| --- | --- | --- | --- |
| E3-A2 adopt `frame_spin` and Snes9x | `audio-pacing.conf`, `snes-core.conf` (the user: "Adopt frame_spin if you think helps"; after the look, "Sure it ran smoothly from what I can tell"); verified on PS1-STREAM ×2, SNES-STREAM, META | **Snes9x: ADOPTION STANDS** (RetroArch 8.9 %, host 8.05 %, 60 fps). **`frame_spin`: ADOPTION REVERTED** (valid run 2 underruns 24 > 20 on a noisy link; the replacement 14). One run invalid (recovery pause) and replaced under a hashed addendum | `evidence/E3_A2_FRAME_SPIN_AND_SNES9X_ADOPTION_2026-10-07.md` |

**E3's adoptions after E3-A2: two stood** (the guide index, the Snes9x
core). At E3's close (2026-10-09) three stand, with recovery v2; see
"E3 — CLOSED" below.

**E3's list, by item (E2-S1 §8's order):**

| item | status |
| --- | --- |
| 1. EPG grabs vs the stream (CONC) | the parse's share removed (S6, **adopted** S6A); the child's spawn share: pacing its requests (S7) cut CONC loss ~20× but slowed the guide cycle below the bar — REJECTED; a shorter delay (S7B, 1,500 ms) kept the cycle but not the gain — REJECTED; pacing not adopted |
| 2. the companion's memory after a grab | **solved by the index** (S6/S6A: ~34 MB, not ~160) |
| 3. the grabber's own cost | REJECTED as a launcher change (S3); **the node grabber's start-up remains** (a precompiled grabber, untested) |
| 4. the SNES core | **Snes9x adopted** (S4 ACCEPTED, A2 stands) |
| 5. streaming's fixed cost (the audio sender) | `=frame` REJECTED (S5/S5B); `=frame_spin` ACCEPTED (S5C) then REVERTED (A2, underruns); off |

**Queue 2026-10-08 (`QUEUE_2026-10-08.md`):**

| task | change (flag) | verdict | record |
| --- | --- | --- | --- |
| E3-R1 recovery's false pause | the host's controller-silence trigger at 5 s on two checks (`PRIVYHUB_RECOVERY_TRIGGER=v2`) | **INCONCLUSIVE** (today's rule not faithfully replayable at the records' 1-s resolution; stopped before runs). The probe: the harmful pause is an uplink stall with the client playing, and no exit | `evidence/E3_R1_RECOVERY_FALSE_PAUSE_2026-10-08.md` |
| E3-S7 the grab's spawn share | the grabber paced (`PRIVYHUB_EPG_GRAB_NET=paced`, `--delay=4000`); probe: CPU-off and network-off arms each removed the peak, so network | **REJECTED** (guide cycle 12 refreshes per channel < 20; loss 60-67/min > 3 × control) — but CONC loss 1,312 → ~60/min, 59.8 fps, resyncs 52 → 1-3 | `evidence/E3_S7_CONC_GRAB_SPAWN_2026-10-08.md` |
| E3-R2 the false pause, fixed | v2 threshold + an exit for a `controller_silence` pause (packets back, output fresh) + a silence-gap log (`PRIVYHUB_RECOVERY_TRIGGER=v2`) | **REJECTED** (iii: CONC rendered fps above its cross-night band; v: one gap 41 ms after a log write) — the replay, made faithful, held r1-r4; no recovery pause in 4 runs; a 1,253-ms uplink silence passed. Adoption waits for the user's nft paste | `evidence/E3_R2_RECOVERY_PAUSE_EXIT_2026-10-08.md` |
| E3-S7B the grab paced, shorter | `PRIVYHUB_EPG_GRAB_NET=paced` at `PRIVYHUB_EPG_GRAB_DELAY_MS=1500` (probe: today's request groups go back to back) | **REJECTED** (loss 309 / 346 per min, 59.33 fps, aligned 0-2 s 7.6 / 11.7) — the cycle held (20-21 refreshes, median 10 s), but per-grab cost equals tonight's unpaced grab | `evidence/E3_S7B_GRAB_PACING_SHORT_2026-10-08.md` |

**2026-10-09 (`E3-A3_…`, `E3-A3B_RECOVERY_V2_READOPTION_TASK.md`):**

| task | change | verdict | record |
| --- | --- | --- | --- |
| E3-A3 adopt recovery v2 | `recovery.conf`: `PRIVYHUB_RECOVERY_TRIGGER=v2` (the user: "Adopt", after the nft check passed: real drops unchanged, a 2-s controller drop no pause, an 8-s one resumed via `controller_return` 1.6 s after the clear) | **ADOPTION REVERTED** (ii: no valid run in either row after two replacements — all six windows voided by the client's own output-silence pauses on a poor link; v2 fired no controller pause and no save, and passed 27 silences > 1 s) | `evidence/E3_A3_RECOVERY_V2_ADOPTION_2026-10-09.md` |
| E3-A3B re-adopt recovery v2 | the same `recovery.conf` and state checks (the user: "Code application why not"); the bar judged on controller-trigger events only, client pauses reported | **ADOPTION STANDS** (0 controller pauses, 0 saves; host / companion CPU in band; gap log 0.003 point; two > 1-s silences the old rule would have paused on passed) | `evidence/E3_A3B_RECOVERY_V2_READOPTION_2026-10-09.md` |

### E3 — CLOSED (2026-10-09)

Every E3 item and its final verdict:

| item | verdict | adopted? |
| --- | --- | --- |
| S1 EPG grab priority (idle class) | INCONCLUSIVE | no |
| S2 `malloc_trim` after a grab | REJECTED | no |
| S3 the grabber's node started directly | REJECTED | no |
| S4 the SNES core (Snes9x) | ACCEPTED (S4, 10-07) → **ADOPTED** (A2) | **yes** (`snes-core.conf`) |
| S5 / S5B audio sender `=frame` | REJECTED / REJECTED | no |
| S5C audio sender `=frame_spin` | ACCEPTED → adopted by A2 → **REVERTED** by A2's bar (underruns 24 > 20) | no |
| S6 the cached guide index | MEMORY ACCEPTED → **ADOPTED** (S6A); STREAM REJECTED | **yes** (`epg-index.conf`) |
| S7 / S7B the grab paced (4,000 / 1,500 ms) | REJECTED / REJECTED | no (the user's decision: pacing not adopted) |
| R1 → R2 → A3 → A3B recovery's false pause (v2: gap log, 5-s two-check trigger, controller-return exit) | INCONCLUSIVE → REJECTED (bar defects) → nft check PASSED → adopted, REVERTED (A3's validity clause) → **ADOPTED** (A3B, stands) | **yes** (`recovery.conf`) |

**Three E3 adoptions stand** (the guide index, Snes9x, recovery v2).
**The adopted state at E3's close is four lines**, each through its own
drop-in in `~/.config/systemd/user/privyhub-companion.service.d/`:

- `PRIVYHUB_ADAPTIVE_BITRATE_MODE=live` (`adaptive.conf`, from C3-L4);
- `PRIVYHUB_EPG_GUIDE_INDEX=cached` (`epg-index.conf`);
- `PRIVYHUB_SNES_CORE=snes9x` (`snes-core.conf`);
- `PRIVYHUB_RECOVERY_TRIGGER=v2` (`recovery.conf`).

## E4 — Core Linux resource envelope

Produce:

- **Known-good reference:** 4650G/16 GB prototype;
- **Measured floor:** lowest demonstrated capability for defined workloads;
- **Recommended alpha:** floor plus reliability/update/concurrency headroom;
- **Optional higher tier:** stronger profiles without redefining Core.

**Status (2026-10-15, E4-C1): CLOSED on the host side** — the close-out
is `docs/memory/evidence/E4_CLOSEOUT_2026-10-15.md` (the reference, both
floors final, the alpha in two columns with margins, adopted / not adopted,
the link, E7's list). **Open, and not the host's: the link** — 60 stream
runs since 2026-10-09, 0 under D-BASE's loss row (< 10/min; the close-out
held 8.4); the watch (E4-S4D, session A) is the open item. The SNES capture
fix (E4-S5D): in adoption, session A, at the close-out's writing. The alpha
is the user's call (E6).

| item | result (final, E4-C1) | record |
| --- | --- | --- |
| E4-S1 known-good reference | **re-measured on the adopted state** (live, the guide index, Snes9x, recovery v2): idle 1.2 % host CPU / 5.3 W; PS1 streamed 10.9 %, stack 95 % of a core, 354 MB, 20.1 W, 59.53 fps; contended (PS1 + grabs) 21.4 %, stack 172 %, 856 MB, 25.7 W, 58.46 fps; heaviest (1080p rung) 15.3 %, 139 %, 22.0 W. Drift from E2: 14 of 89 metrics, explained by Snes9x (SNES 43-50 → 7.4 % host) and the guide index (META companion 153 → 34 MB). Found: the SNES encoder intermittently outputs 59 fps (a drop per second) | `docs/memory/evidence/E4_S1_REFERENCE_ON_ADOPTED_STATE_2026-10-09.md` |
| CPU-time floor (final) | **CPU-TIME, not slow-core; cgroup, not host.** PS1-STREAM 150 %, SNES-STREAM ≤ 100 %, META ≤ 100 %, CONC 400 % → **the stack 400 % today; 150 % with grab deferral** (CONC + deferral at 150 %: 0 s throttled, host-side gates pass; E4-S4 (d) link-INCONCLUSIVE) | `E4_S2_CPU_MEMORY_FLOOR_2026-10-09.md`, `E4_S4_GRAB_DEFERRAL_2026-10-10.md` |
| memory floor, swap off (final) | PS1-STREAM / SNES-STREAM **≤ 384M** (228 / 197 MB peak), META **1G** (976 MB), CONC **1.5G** (1,166 MB; addendum) → **the stack 1.5G** (between 1G and 1.5G). With swap every row passed at 1G (CONC pinned, 127.5 MB swapped) | `E4_S3_…`, `E4_S3B_MEMORY_FLOOR_1G_SWAPOFF_2026-10-10.md` |
| recommended alpha | **today:** ≥ 6 cores of this speed class (+50 % over 400 %), 1.5 GB stack no swap (+32 % over 1,166 MB; 2 GB to absorb a second activity), 8 GB system, VAAPI H.264 720p60. **With deferral:** ≥ 4 cores (+167 % over 150 %), 1.25 GB stack (~+30 % over 976 MB). **Optional higher tier:** C5's 1080p rung — host 139 % of a core, its floor not measured; limited by the client (onn spike row 317.9/min, switch gaps), not adopted | the user's call (E6); close-out §3 |

**Queue 2026-10-10 (`QUEUE_2026-10-10.md`):**

| task | result | verdict | record |
| --- | --- | --- | --- |
| E4-S3 the memory floor, swap off | `MemoryMax=` 768M / 512M / 384M with `MemorySwapMax=0`: PS1-STREAM and SNES-STREAM **≤ 384M** (228 / 197 MB peak, no pressure); CONC and META **> 768M** (the EPG grabber OOM-killed, the unit restarted); with E4-S2: the stack's memory floor between 768M and 1G, set by the grabber | MEASURED | `docs/memory/evidence/E4_S3_MEMORY_FLOOR_CLOSE_2026-10-10.md` |
| E4-S4 grab deferral while streaming (`PRIVYHUB_EPG_DEFER_WHILE_STREAMING=1`) | the deferral works: 0 grabs and 0 grabber processes in every flagged window, drains 6/6 in 33-36 s, the guide serves; CONC + flag at 150 %: every host-side gate passes, **0 s throttled** (E4-S2's CONC: 21 s throttled at 400 %). Stream quality on a lossy link: loss 530 / 364 per min vs the control's 148 | **REJECTED** (a: loss / rendered / resyncs; d: link-INCONCLUSIVE) — not adopted | `docs/memory/evidence/E4_S4_GRAB_DEFERRAL_2026-10-10.md` |
| E4-S5 the SNES 59-fps capture fault | **cause LOCATED**: the encoder adopts x11grab's probed input rate (`tbr`); the SNES window sometimes probes 59 / 59.94. Fix `PRIVYHUB_SNES_CAPTURE_FIX=output_rate` (output `-r 60`): capture 59.97 / 59.99, 0.05-0.1 dup+drop, but no bad probe occurred under it | **REJECTED** (rendered fps on the link) — not adopted | `docs/memory/evidence/E4_S5_SNES_CAPTURE_59FPS_2026-10-10.md` |

**Queue 2026-10-10B (`QUEUE_2026-10-10B.md`):**

| task | result | verdict | record |
| --- | --- | --- | --- |
| E4-S3B the memory floor at 1G, swap off | META **1G PASS** (976 MB peak, 0 events); CONC at 1G **OOM-killed before the window in both runs** (judged INCONCLUSIVE ×2: the kill gates are window-scoped); on a hashed addendum CONC **1536M PASS** (1,166 MB peak, 0 events). **The closed four-row floor, swap off: streams ≤ 384M, META 1G, CONC 1.5G → the stack 1.5G** (CONC's on the addendum). The runner's refresh loop backs off on a refused call (tool patch) | MEASURED (floor closed) | `docs/memory/evidence/E4_S3B_MEMORY_FLOOR_1G_SWAPOFF_2026-10-10.md` |
| E4-S5B the SNES capture fix on bad probes (a bench of 48 × 60-s encoder sessions) | with the flag, 4 / 4 bad probes (59, 59.94 ×3) output 60; the no-flag arm's one bad probe (59.94) output 59.94 but **0 drops**: the bench's `-f null` sink passes frames through, hiding drops in both arms (synthetic check: constant-rate mode drops 58/min at 59, 0 with `-r 60`); the fault live in the companion's own stream that night (59.944 fps); PS1 with the flag unchanged | **INCONCLUSIVE** (the mechanism did not reproduce in arm A) — not adopted | `docs/memory/evidence/E4_S5B_SNES_CAPTURE_PROBE_BENCH_2026-10-10.md` |
| E4-S4B grab deferral on a clean link | the clean-link gate (loss < 10) failed all four controls (426 / 66 / 652 / 109 per min, host-side clean); no flagged run | **INCONCLUSIVE (link)** — E4-S4's REJECTED stands; not adopted | `docs/memory/evidence/E4_S4B_GRAB_DEFERRAL_CLEAN_LINK_2026-10-10.md` |

**Queue 2026-10-10C, and 2026-10-15:**

| task | result | verdict | record |
| --- | --- | --- | --- |
| E4-S5C the capture bench, the companion's sink mode (cfr) | bad probes drop 58 (at 59) / 2-3 (at 59.94) without the flag, 0 with `-r 60`; good probes 0 in both arms. The session then stalled five days; the record written 10-15 | **INCONCLUSIVE** (the 59.94 drop count outside its pre-registered window) — not adopted | `docs/memory/evidence/E4_S5C_SNES_CAPTURE_PROBE_BENCH_CFR_2026-10-10.md` |
| E4-S4C the link watch | never started (the stall) | — | superseded by E4-S4D |
| E4-S5D adopt the SNES capture fix (`snes-capture.conf`; the user, 10-15) | session A | in adoption at E4-C1's writing | session A's record |
| E4-S4D the link watch, detached (`systemd-run --user`, to 2026-10-20T04:00Z) | session A | the open item | session A's record |
| **E4-C1 the close-out** | the reference, both floors final, the alpha in two columns, adopted / not, the link (60 runs since 10-09, 0 under 10/min), E7's list | **E4 CLOSED (host side)** | `docs/memory/evidence/E4_CLOSEOUT_2026-10-15.md` |

## E5 — Capability detection and graceful scaling

**Status (2026-10-15, E5-S1): model DRAFTED, probe v1 runs on the
reference; E5-S2: run on a second machine (the user's choice) and on the
alpha candidate.** The model is `docs/CAPABILITY_MODEL.md` (thresholds from
E4's numbers; "not measured; E5-S2" where none); the probe
`tools/capability_probe.py`; the run
`docs/memory/evidence/E5_S1_CAPABILITY_PROBE_2026-10-15.md` — the reference
`known-good` on all seven classes (storage, decode, NES, Genesis `unknown`).

PrivyHub should classify:

- CPU/RAM/storage;
- GPU/iGPU;
- hardware encode/decode;
- validated stream profiles;
- emulator tiers;
- concurrency headroom;
- network capabilities.

Features should enable only where the host/client pair is known to support them.

## E6 — Select Prototype 2 / friend-alpha hardware

Select from measured evidence, considering:

- price/availability;
- Linux compatibility;
- idle power;
- thermals/noise;
- hardware video acceleration;
- storage/RAM practicality;
- network reliability;
- margin above the measured floor.

Do not select the absolute cheapest machine merely because it has a superficially
similar benchmark score.

## E7 — Resource checkpoint

Acceptance (marked 2026-10-15, E4-C1 §6):

- repeatable workload suite — **met, in part** (E1: 6 of 7 rows; SNES on Snes9x; CONC NOT YET);
- PS1-and-below scope preserved — **met** (NES and Genesis rows ABSENT, no fixtures);
- worthwhile bottlenecks optimized — **met** (E3's three adoptions; the SNES capture fix in adoption; grab-vs-stream open: deferral not adopted);
- resource/power envelope documented — **met for this host** (E4-C1; socket watts, wall power ABSENT);
- capability model established — **not met** (DRAFTED, E5-S1; E5-S2 next);
- Prototype 2 class selected from evidence — **not met** (E6, the user's call);
- clean checkpoint/push — **not met** (the tree carries E4-S1..S5C and later uncommitted; the user's commit).

---

# Phase F — Media Library, VOD & Live TV UX

**Status: PLANNED AFTER E**

Phase F now covers both local media-library polish and a deliberate Live TV
cleanup/rebuild.

The existing Live TV playback path should be preserved where it is stable, but
the current channel organization and guide behavior should **not** be treated as
finished architecture.

## F1 — Recursive VOD artwork

Support local sidecar art and directory-oriented movie layouts without rewriting
canonical media.

Priority may include:

1. exact video-stem artwork;
2. `poster.*`;
3. `folder.*`;
4. cached provider art;
5. generated local thumbnail;
6. generic tile.

## F2 — VOD metadata cache

Potential fields:

- title/year/runtime;
- genre/description;
- poster;
- resolution/codecs;
- audio/subtitle information.

External lookup remains optional and cacheable. Normal browsing/playback must
remain local-first.

## F3 — Playback-state UX

Potential layers:

- resume position;
- watched/unwatched;
- recently played;
- favorites;
- collections/series;
- sort/filter/search;
- future per-user state.

Canonical media files remain untouched.

## F4 — Live TV channel normalization

Treat the current channel catalog as data that needs normalization rather than
as a finished list.

Goals:

- stable canonical channel identity;
- duplicate detection/merging;
- consistent display names;
- group/category normalization;
- source/provider provenance;
- hidden-channel state that remains recoverable;
- favorites;
- search/filter;
- deterministic sorting;
- pagination that behaves like pagination rather than artificial channel-number
  groups;
- graceful handling of dead/unavailable streams.

Do not bind user state to unstable provider ordering.

## F5 — EPG / guide foundation

Rebuild the guide around explicit identity/matching rather than best-effort UI
assumptions.

Required areas:

- XMLTV/provider ingestion where used;
- channel matching using stable IDs first and normalized-name fallback second;
- timezone handling;
- program start/end normalization;
- cache/refresh policy;
- stale-data behavior;
- no-guide fallback;
- diagnostics explaining unmatched channels;
- deterministic handling of multiple candidate matches.

The guide must remain optional to basic channel playback.

## F6 — Live TV guide UX

Once the underlying EPG data is trustworthy:

- current/next program;
- timeline/grid view where practical;
- channel details;
- jump to current time;
- category/favorites filters;
- clear "guide unavailable" behavior;
- responsive onn-TV navigation.

Do not hide data-quality failures behind empty UI.

## F7 — Media/TV checkpoint

Acceptance:

- recursive VOD library remains stable;
- metadata/art work offline after caching;
- Live TV channel list is normalized and manageable;
- guide matching/refresh behavior is diagnosable;
- normal channel playback does not depend on guide success;
- checkpoint/push.

---

# Phase G — Secure Remote Access / Portable Client Foundation

> **Superseded (2026-11-03):** not "FUTURE AFTER F": the G track has been under way since G1-S1 (2026-10-15) while Phase F has not started; its adoptions G-A1 … G-A10 are in §G4 — see docs/memory/CURRENT.md. The track CLOSED at its checkpoint on 2026-11-07 (§G9; G-A13's host half the fifteenth line).

> **Data waiting for Phase G (C5-M3, 2026-09-30):** three low rungs
> screened on the home link behind the profile selector, never on the live
> ladder. 720p/4000 passed transport at 5.0 Mbit/s on the wire; 720p/3000
> and 540p/3500 did not. The offline SSIM / IDR-pulse table and the
> on-air rates are in
> `docs/memory/evidence/C5_M3_LOW_RUNG_SCREENING_2026-09-29.md`. The remote
> floor is the user's choice when Phase G starts.

**Status: FUTURE AFTER F**

Phase G establishes secure optional remote use on top of the validated,
optimized Linux core before heavier emulator families are introduced.

This ordering is deliberate. Remote work adds NAT/SNAT, overlay routing,
identity/authentication, WAN latency/loss/jitter and portable-client variables.
Those should be characterized against the simplest mature PS1-and-below
workload instead of being mixed with new N64/GameCube/PS2 compatibility and
resource variables.

Local operation remains authoritative and must continue to function when remote
connectivity is absent.

## G0 — Correct trust topology and threat model

**Status (2026-10-15, G1-S1): WRITTEN** — `docs/REMOTE_TRUST.md` (the two
topologies, the threat model, the fail-closed rules; ROADMAP quoted or marked
"G1-S1 proposal"); the source-address audit
`docs/memory/evidence/g1_s1_2026-10-15/source_address_audit.md` (80 lines,
every one categorized for G3). Record:
`docs/memory/evidence/G1_S1_TRUST_TOPOLOGY_AND_OVERLAY_PROVIDER_2026-10-15.md`.

Home topology:

```text
Internet / ordinary household upstream
              |
          home Opal
   PrivyHub trust/network domain
      |                   |
future Linux hub      local PrivyHub clients/devices
```

The ordinary household router/Wi-Fi is upstream connectivity, not part of the
PrivyHub trust domain.

Remote topology:

```text
remote uplink
   |
travel GL-iNet-class router
portable trusted client LAN
   |
onn / future handheld
   |
secure overlay
   |
future Linux hub on the home Opal domain
```

The travel router owns uplink changes. Portable clients should remain configured
to the travel router's trusted LAN rather than being reconfigured for each
hotel/friend/work network.

Remote access must never flatten or expose the ordinary household LAN.

## G1 — Overlay provider abstraction

> **Superseded (2026-11-03):** ADOPTED, not "NOT ADOPTED": `PRIVYHUB_OVERLAY_PROVIDER=tailscale` (`overlay.conf`) is adopted line 6 since G-A1 (2026-10-16) — see docs/memory/evidence/G_A1_OVERLAY_AND_IDENTITY_ADOPTION_2026-10-16.md.

**Status (2026-10-15, G1-S1): BUILT behind `PRIVYHUB_OVERLAY_PROVIDER=none|tailscale`
(absent = today, byte for byte), NOT ADOPTED** — `companion/overlay/`
(contract, `none`, read-only `tailscale`), 17 tests OK; Tailscale not
installed on the hub (the user's install); the live smoke pending on the
stream (session A).

Use a provider boundary instead of hard-coding one overlay product into the
PrivyHub session architecture.

First prototype candidate:

- Tailscale terminated on the future Linux hub.

Future/provider alternatives may include:

- direct WireGuard;
- self-hosted/local-first coordination;
- another secure overlay that satisfies the same contract.

Tailscale is the preferred first implementation candidate, not the permanent
architecture contract. The home Opal does not need replacement merely to add
Tailscale if the Linux hub can terminate the home-side overlay.

Useful provider state should include, where available:

- connected/disconnected;
- direct vs relayed path;
- reachable overlay endpoint;
- MTU/path constraints;
- peer/session readiness;
- provider-specific diagnostics kept behind the provider abstraction.

## G2 — Portable trusted-LAN / travel-router baseline

Select and validate a travel GL-iNet-class router only when Phase G begins.

Do not choose the permanent travel-router model now.

Required behavior:

- onn/future handheld stays on the travel router's trusted LAN;
- router can join Ethernet or Wi-Fi uplinks;
- overlay survives ordinary uplink changes;
- client configuration does not depend on the visited network;
- loss of overlay fails closed for remote PrivyHub access;
- local client/router management remains possible without exposing PrivyHub
  services to the visited LAN.

## G3 — WAN session identity and application authorization

> **Superseded (2026-11-03):** ADOPTED, not "NOT ADOPTED / NOT INSTALLED": `PRIVYHUB_SESSION_IDENTITY=v2` (`session-identity.conf`) is adopted line 7 since G-A1 (2026-10-16) and the client's `identity_v2` is on (CL-B3); G3-S3's `59f736d2…` was installed and confirmed in CL-B3 and has since been replaced — the onn runs `fcd924c2…` — see docs/memory/evidence/G_A1_OVERLAY_AND_IDENTITY_ADOPTION_2026-10-16.md and docs/memory/CURRENT.md.

**Status (2026-10-15, G3-S1): HOST SIDE BUILT behind `PRIVYHUB_SESSION_IDENTITY=v2`
(absent = today, byte for byte), NOT ADOPTED** — `companion/session_identity.py`:
LAN pairing window + one-time code, nonce-signed setup, expiring tokens,
declared endpoints (not the source), per-device permissions failing closed,
`logs/session_audit.jsonl` with no addresses; today's client accepted only as
audited `legacy-lan` on the hub's LAN, never over the overlay. 38 tests OK;
the request handler replayed in process byte for byte. Next: G3-S2 (the
client side, an APK change); the live smoke pending on the stream. Record:
`docs/memory/evidence/G3_S1_SESSION_IDENTITY_HOST_SIDE_2026-10-15.md`;
identity model in `docs/REMOTE_TRUST.md` §5.

**G3-S2 (2026-10-16): CLIENT SIDE BUILT behind the client setting `identity_v2`
(default off = today's requests, byte for byte), NOT INSTALLED, NOT ADOPTED**:
device secret in app-private storage, the pairing screen with the hub's code,
nonce-signed setup (HMAC input byte for byte G3-S1's vectors), declared
endpoint, the token on control calls, refresh before expiry, the reason code
shown with one retry. 30 client unit tests OK; the handshake against G3-S1's
host logic 18/18; debug APK `77011eef…` built (release skipped by the user).
Next: CL-B2 (install after the watch; pair by hand; the live G3 smoke on the
LAN). Record: `docs/memory/evidence/G3_S2_SESSION_IDENTITY_CLIENT_SIDE_2026-10-16.md`.

**G3-S3 (2026-10-16): HARDENING AND THE HUB HOST BUILT behind the same flags
(absent / off = today, byte for byte), NOT INSTALLED, NOT ADOPTED.** Host: the
setup signs the audio port and the overlay address (v2 canon; v1 still
accepted), the stream-start ports bound to the signed ones
(`endpoint-port-mismatch`), the media target chosen by the request's routing
class, a per-session media token, the range server gated over the overlay
(the token header or `?media_token=`, checked by the companion on loopback,
audited), `diagnostics` grantable and default on, the status document's
permission set and media-token boolean. Client: "Hub host" (overrides the
companion host while `identity_v2` is on), the overlay interface address
declared, the token on TV-sync, EPG, diagnostics, the player's hub media
requests and artwork, reason codes shown with one retry. 80 host tests (the
handler replay extended: the range server byte for byte), G1 / G5 suites
green, 44 client unit tests, the handshake harness 24/24, debug APK
`59f736d2…` built, not installed. Next: CL-B3 (install, a LAN PS1-STREAM and
a VOD play with the flag and the setting on), then G4-S1 off-site. Record:
`docs/memory/evidence/G3_S3_HARDENING_AND_HUB_HOST_2026-10-16.md`; trust model
`docs/REMOTE_TRUST.md` §8.
**CL-B4 (2026-10-18): `sig_v` 3** in `companion/session_identity.py`: v2's fields plus the client's `audio_codecs`
signed (required under v3; `token_issued` records them); v1 / v2 byte for byte as HEAD's. The APK signs v3 (one v2
fallback for an older host). Live on the companion since 22:00Z. Record:
`docs/memory/evidence/CL_B4_APK_OPUS_DECODE_2026-10-18.md`.

The current LAN prototype may derive reachable media/controller targets from the
request source address. That mechanism is not a durable remote identity model
because a portable client may sit behind NAT/SNAT on the travel router.

Phase G must separate:

```text
client identity
session identity
reachable video/audio/controller endpoints
overlay/path state
authorization/permissions
```

Do not use source IP as durable client identity.

Secure overlay membership is transport protection, not sufficient PrivyHub
authorization. Possession of the travel router or access to the overlay must not
grant unrestricted application authority.

Add explicit application authentication/authorization with fail-closed session
setup and auditable permissions.

## G4 — PS1-and-below off-site remote baseline

> **Superseded (2026-11-03):** the line counts below ("the eighth" … "the thirteenth line", "the tools read N lines") and the APK pins are each as of its entry's date; the adopted environ is fourteen lines since G-A10 (2026-11-02, the last entry) and the onn runs `fcd924c2…` — see docs/memory/CURRENT.md. Since G-A13's host half (2026-11-07) the environ is fifteen lines and the onn runs `8ba4d996…`.

**Status (2026-10-16, G4-S1): first off-site session measured: 2 of 3 valid; see the record**
(`docs/memory/evidence/G4_S1_OFFSITE_FIRST_SESSION_2026-10-16.md`). Runs 1 and 2 reached PLAYING over the overlay (a
phone hotspot + the Tailscale app on the onn); gates 1-2 met, gate 3 not evaluable (the remote row records no
RetroArch FPS or encoder progress); run 2's hotspot toggle ended the session and the stream came back after a LAN
setup; run 3 not started. Overlay wire rate at 7000: 11.42 Mbit/s.
**Status (2026-10-18, G4-S2): off-site with the remote ladder: 1 of 2 runs, valid.** Run 1 (G5-S3 + G5-S4 cap 4000 +
G8-S2 floor) played over the overlay: start 4000 / `floor` / `path_class` remote, held 4000 (73 up-moves refused by
`remote_cap`, no transition), 7.75 loss/min, 59.92 fps; capture 60.004, dup+drop 0.0, the RetroArch counter not on
the title (gate 3 not evaluable). **Wire rate at 4000: 8.29 Mbit/s (~62 MB/min), not ~4.65** — the excess over the
encoder ~4.3 Mbit/s, as at 7000. Run 2 not run (the user's phone data). Record:
`docs/memory/evidence/G4_S2_OFFSITE_REMOTE_LADDER_2026-10-17.md`.
**G4-W1 (2026-10-18): wire overhead accounted: audio (PCM 2/4) is the largest term** — 3,213 kbit/s at every rung
(400 × 1,004 B), then FEC parity 889 / 1,229 (4000 / 7000), headers 179 / 292, control ~10; no fragmentation; the
overlay's ~69-74 B per packet is on the underlay, not the tailnet counter. The terms close to −0.1 % at 7000. G4-S1's
11.42 is KiB-based (11.70 decimal), so the excess is 4.27 / 4.69, not constant. Proposed: cut audio first (G4-W2).
Record: `docs/memory/evidence/G4_W1_WIRE_OVERHEAD_2026-10-18.md`.
**G4-W2 (2026-10-18): Opus audio path built behind a flag, host side; the APK decode and live test pending.**
`PRIVYHUB_AUDIO_CODEC=opus[,bitrate=<kbps>][,frame=<ms>]` (`companion/audio_codec.py`; absent = today, datagram for
datagram): 128 kbit/s CBR, 10-ms frames, PHA1 v2, today's duplication ~20 ms apart → 200 datagrams/s, 326.4 kbit/s
against PCM 2/4's 3,212.8 (−1.30 GB/h at any rung), +7.5 ms; same audio-ms lost under loss-1/loss-5 within noise, half
the holes. The client declares `audio_codecs` in `/session/setup`; an undeclared client is refused at stream start
(fails closed). Not adopted. Next: the APK's Opus decode (CL-B), a LAN smoke, an off-site run at 4000. Record:
`docs/memory/evidence/G4_W2_OPUS_AUDIO_PATH_2026-10-18.md`.
**CL-B4 (2026-10-18): the APK decodes Opus; the first live Opus session (LAN, 10 min) VALID, host gates held.** APK
`8e10497e…` CONFIRMED (sig_v 3 declares `audio_codecs`; MediaCodec `audio/opus`, in-order release that waits for the
copy). With `PRIVYHUB_AUDIO_CODEC=opus`: 200 datagrams/s, ~326 kbit/s; the LAN interface −2,952 kbit/s against
CL-B3 R1 at 7000 (−2,909 predicted); 0 audio frames lost net (68 recovered). **Underruns 40 against 9**: the decode is
synchronous on the receive thread (avg 3.3 ms, max 84 ms); decoder spikes 178/min against 87 (not located). Off-site
blocker: `audio_codec.py` records the overlay host only for sig_v 2. Flag removed; not adopted. Record:
`docs/memory/evidence/CL_B4_APK_OPUS_DECODE_2026-10-18.md`.
**CL-B5 (2026-10-18): the decode on its own thread; the paired A/B (PCM / Opus, one evening, same title) both VALID,
host gates held.** APK `043891e1…` CONFIRMED. **Underruns A 19 / B 11** (≤ 20; CL-B4's 40). The LAN interface
−2,909.5 kbit/s and −200.7 pkt/s, B against A (−2,908.8 / −200 predicted). Net loss 135 / 300 ms (2.3 / 2.6 holes/min).
The decode queue's depth max 19, wait max 186 ms, 0 drops. Decoder spikes 100 / 144 per min (B still higher, not
located). `audio_codec.py` records the overlay host for sig_v 2 and 3 (one line; the off-site blocker closed). The
user's lines: A "Sound is fine"; B "Run B nothing is running so I can't determine sound" (after B ended). **Run L
(2026-10-19, Opus, the listen): valid, underruns 13, "No visual or audio problems".** Flag removed; not adopted. Record:
`docs/memory/evidence/CL_B5_OPUS_DECODE_THREAD_AB_2026-10-18.md`.
**G-A2 (2026-10-19): `PRIVYHUB_AUDIO_CODEC=opus` ADOPTED (the user's decision): the eighth adopted line**
(`audio-codec.conf`). The tools (e1_suite, e3_state, e1_remote) read eight lines. The confirmation run (no flag file,
Opus by the drop-in alone) was VALID, host gates held: `sig_v` 3 / opus, 8,994 kbit/s and 1,177 pkt/s on the LAN at
7000, net audio loss 10 ms. **Its client side was worse than CL-B5's:** underruns 78 (CL-B5 Opus 11 / 13), ≥ 50-ms
decoder spikes 138, two > 1-s ctrl gaps; not located (the onn's thermal status 0). No listen. An old client is
refused at start with the reason. Off: delete the drop-in, restart. Record:
`docs/memory/evidence/G_A2_OPUS_ADOPTION_2026-10-19.md`.
**G-A3 (2026-10-23): `PRIVYHUB_LINK_REPORT=1` ADOPTED (the user's decision): the ninth adopted line**
(`link-report.conf`; diagnostics only: the client's RSSI, tx / rx Mbps, frequency and standard in each heartbeat row).
The tools (e1_suite, e3_state, e1_remote) read nine lines. The confirmation window (no flag file, the nine lines alone,
5 GHz) was VALID, with host gates met:
- 346 / 346 heartbeats with all five keys (the property path on `bf5114a2…`);
- silences 0.0 and hitch seconds 0.9 per 10 min (LINK-R1: 0 / 0).

Off: delete the drop-in, restart. Record: `docs/memory/evidence/G_A3_LINK_REPORT_ADOPTION_2026-10-23.md`.
**G-A4 (2026-10-24): `PRIVYHUB_LINK_RECOVERY=1` ADOPTED (the user's decision, after CL-B12): the tenth adopted line**
(`link-recovery.conf`; the umbrella implies the six: the input hold, B6, B8, the `state` path, the stall signal, the
stall resume). The tools (e1_suite, e3_state, e1_remote) read ten lines. The confirmation window (no flag file, no client
property, the ten lines alone, 5 GHz) was VALID, with host gates met and every row met:
- the umbrella's and the six modules' config rows by the drop-in alone, the stack all `implied 1`;
- 0 saves and 0 holds (no stall); silences 0 and hitch seconds 0 per 10 min;
- the teardown's bye, then `state_save_skipped` `client_bye`.

`link_recovery_config` still logs the six as `explicit` (B's log defect). Off: delete the drop-in, restart; the client
halves off with `debug.privyhub.stall_signal 0` / `restart_guard 0`. Record:
`docs/memory/evidence/G_A4_LINK_RECOVERY_ADOPTION_2026-10-24.md`.
**G-A5 (2026-10-26): `PRIVYHUB_RESTART_FAST=1` ADOPTED (the user's decision, "Go", after CL-B13): the eleventh
adopted line** (`restart-fast.conf`; B22, the guarded restart answered before the old teardown). The tools (e1_suite,
e3_state, e1_remote) read eleven lines. The confirmation window (no flag file, no client property, the eleven lines
alone, 5 GHz) was VALID, with host gates met and every row met:
- `restart_fast_config` and B21's `link_recovery_config` by the drop-ins alone;
- no `restart_fast` row (no Home press);
- 0 saves and 0 holds; silences 0.89 and hitch seconds 6.1 per 10 min;
- the bye, then `client_bye`.

The slow return (3.12 s once, the old audio's stop inside the lock) is open for B. **G-A6 (`PRIVYHUB_LINK_RECOVERY_WAN`)
SHELVED** (built, off): the class cannot tell the home radio through the overlay from a remote direct path. Off:
delete `restart-fast.conf`, restart. Record: `docs/memory/evidence/G_A5_RESTART_FAST_ADOPTION_2026-10-26.md`.
**G-A7 (2026-10-27): `PRIVYHUB_RESTART_FAST_UNLOCK=1` ADOPTED (the user's decision, "Go", after CL-B14): the twelfth
adopted line** (`restart-fast-unlock.conf`; B24, the ready at the new encoder's check, the old audio's stop after it
outside the lock). The tools (e1_suite, e3_state, e1_remote) read twelve lines. The confirmation window (no flag file,
no client property, the twelve lines alone, 5 GHz) was VALID, with host gates met and every row met:
- `restart_fast_config`, `restart_fast_unlock_config` and B21's `link_recovery_config` by the drop-ins alone;
- no `restart_fast` row (no Home press);
- 0 saves and 0 holds; silences 0.0 and hitch seconds 2.6 per 10 min; `link_notice` 0 in every heartbeat;
- the bye, then `client_bye`.

The slow return is closed (CL-B14: 1.15-1.86 s at four Home returns). The stray 8-byte relay frame at the old encoder's
exit is B's. Off: delete `restart-fast-unlock.conf`, restart; the host then runs G-A5's worker. Record:
`docs/memory/evidence/G_A7_RESTART_FAST_UNLOCK_ADOPTION_2026-10-27.md`.
**G4-S3 (2026-10-19): off-site at 4000 with Opus (adopted) — VALID, 1 of 1, host gates met (the RetroArch counter
read: 59.999).** Over the overlay on the phone hotspot (direct throughout): **the tailnet wire rate 5,299 kbit/s
median**, against the pre-registered ~5,370 ±10 % (met) and G4-S2's 8,243 with PCM (−35.7 %): ~40 MB/min, ~2.4 GB/h;
the whole run 443 MB. Loss 0.21/min, rendered 59.95, 70 `remote_cap` refusals, no transitions. Underruns 34 in the
window (three client starts), net audio loss 0, spikes ~45/min. The user: "Audio and visual looked good, consistent
with lan". Record: `docs/memory/evidence/G4_S3_OFFSITE_4000_OPUS_2026-10-19.md`.
**G4-S4 (2026-10-24): off-site FREE PLAY at a friend's house (their 5-GHz Wi-Fi, broadband) — MEASURED.** 100.1 min of
play in 13 client sessions over the tailnet. 71.1 min were under the four WAN lines (remote ladder, start `floor`,
cap 7000, WAN telemetry); the rest was on the ten adopted lines.
- **The link-recovery stack's first WAN exposure: 0 false holds.** 2 holds, both at the user's Home presses.
- **0 uplink silences ≥ 250 ms in play.** Hitch seconds **2.2 / 10 min** (1.8 under the four lines; the 5-GHz LAN
  3.9-9.9).
- The path was **direct** throughout the sampled play; relayed only around idle spans.
- The ladder climbed 4000 → 7000 in ~12.5 min in every long session, with no step-down and 0 clamps.
- Tailnet tx 5,322 kbit/s at 4000 and **8,849 at 7000** (G4-S1 with PCM 11,698), ~4.0 GB/h at 7000.
- Post-FEC 7.8 / min under the four lines; RTT p50 ~62 ms, p95 ~335 ms; rendered 59.9.
- Underruns 8-20 / min (a watch item).

The user: "Performance has been pretty damn good … maybe better than lan". Home now auto-resumes, with no pause
screen and the rung back at the floor: to B. Record: `docs/memory/evidence/G4_S4_OFFSITE_FREE_PLAY_2026-10-24.md`.

**G4-P2 (2026-10-17): the remote row records gate 3 from G4-S2** — `tools/e1_remote.py`
writes the home row's per-run RetroArch counter override (for the PS1-STREAM fixture),
starts the sampler with `--e2` and keeps `encoder.jsonl`, and reports `retroarch_fps`,
`capture_fps`, `dupdrop_per_min` as the gates' clauses read them (20 tests OK; the home
row byte for byte, by file and masked AST hash). G4-S1's gate 3 stays NOT EVALUABLE from
its files. Record: `docs/memory/evidence/G4_P2_REMOTE_ROW_GATE3_2026-10-17.md`.

**Status (2026-10-16, G4-P1): PREPARED, nothing run off-site** — `tools/e1_suite.py run --remote`
(a PS1-STREAM row over the overlay: both host flags read back, the user's launch, the
endpoint class + hash only, the path every 10 s, adb optional; 13 tests OK); the G4-S1
pre-registration drafted (`handoffs/G4-S1_OFFSITE_FIRST_SESSION_TASK.draft.md`: a phone
hotspot + the Tailscale app on the onn substituting for §G2's router; three gates, the rest
reported); the user's runbook `handoffs/G4_RUNBOOK_HOTSPOT.md`. **Blockers:** CL-B2's pairing,
the overlay flag on the companion, the Tailscale app on the onn (unverified). Record:
`docs/memory/evidence/G4_P1_OFFSITE_TEST_PREP_2026-10-16.md`.

> **Superseded (2026-11-03):** G4-P1's per-run flags are adopted lines now: the two host flags it read back per run are lines 6 and 7 (G-A1), and the WAN lines later set per run in `e3_flag.conf` are line 13, `PRIVYHUB_REMOTE=1` (G-A9), acting on every remote-class session — see docs/memory/evidence/TRIP_PREP_2026-10-29.md.

Use the mature Core workload first:

```text
NES
SNES
Genesis
PS1
```

Minimum real off-site onn validation:

- authenticated control/session setup;
- Games discovery/launch;
- video;
- process audio;
- controller input;
- Pause/Resume;
- Save/Load;
- End/teardown;
- reconnect/recovery;
- local behavior unchanged when overlay is absent.

The current 720p60 reference path should be treated as roughly 10-11 Mbps
outbound per session for planning once video, 8+1 parity, PCM16 stereo audio and
packet/tunnel overhead are considered. Measure the real envelope rather than
turning this estimate into a hard requirement.

**The "any house" diagnostic (2026-10-23, B13 / B14, built, not adopted):** the client's own Wi-Fi link (band, RSSI,
tx / rx rate) is reported by default (B13) and recorded on the host with `PRIVYHUB_LINK_REPORT=1` (G-A3 prepared, the
ninth line, the user's say-so); a plain on-screen notice tells the user when the box is on 2.4 GHz or weak and the one
thing to do (B14, `debug.privyhub.link_notice=1`). LINK-R1: 5 GHz 0 / 0 against 2.4 GHz 16-22 / 20 silences / hitch s
per 10 min. Records: `B13_LINK_REPORT_DEFAULT_ON_2026-10-23.md`, `B14_LINK_NOTICE_2026-10-23.md`.

> **Superseded (2026-11-03):** adopted: `PRIVYHUB_LINK_REPORT=1` is line 9 (G-A3, 2026-10-23), and the link notice is on by default in the confirmed `fcd924c2…` (CL-B14) — see docs/memory/evidence/G_A3_LINK_REPORT_ADOPTION_2026-10-23.md.

**G-A9 ADOPTED (2026-10-29, the user's "Yes", TRIP-PREP): `PRIVYHUB_REMOTE=1`, the thirteenth line (`remote.conf`).**
G4-S4's four (the remote ladder, the 4000 floor start, the 7000 cap, the WAN telemetry) act by themselves on an
overlay session; the LAN is today's (CL-B16 cell 1; TRIP-PREP's window).
- **Off:** delete `remote.conf`, `daemon-reload`, restart (outside 04:30-05:30Z), reverse
  `trip_prep_2026-10-29/g_a9_applied.diff`.
- **For the trip the onn runs `fcd924c2…`** (the loss guard out); the guard's return is a B item after the trip.
- The log-keeper `privyhub-trip-log` runs to 2026-11-01T23:59Z. Record: `docs/memory/evidence/TRIP_PREP_2026-10-29.md`.

> **Superseded (2026-11-03):** the trip is over: `privyhub-trip-log` stopped at its cap (2026-11-01T23:59Z) and was read in HOME-1, and `privyhub-diag` (B36) keeps the logs now; the onn still runs `fcd924c2…`, and the guard's return (G-A8) was never applied — see docs/memory/evidence/HOME_1_TRIP_CLOSE_AND_QUEUE_L_CELLS_2026-11-02.md.

**G-A10 ADOPTED (2026-11-02, the user's "Adopt", after HOME-1 C2): `PRIVYHUB_STEP_IN_PLACE=1`, the fourteenth line
(`step-in-place.conf`).** Each ladder step keeps the same stream: one IDR, no SSRC change; C2 measured 0.9 / 6.1 ms
against today's 235 / 428-ms gaps. The confirmation window (E1-PS1-STREAM, the LAN) ran with fourteen lines and the host
gates met, but saw no step (the LAN starts at the top).
- **Off:** delete `step-in-place.conf`, `daemon-reload`, restart, reverse `g_a10_2026-11-02/g_a10_applied.diff`.
- Record: `docs/memory/evidence/G_A10_STEP_IN_PLACE_ADOPTION_2026-11-02.md`.

**G-A13 (host) ADOPTED (2026-11-07, the user's "Reconnect by default yes" of 2026-11-06): `PRIVYHUB_VOD_LOG=1`, the
fifteenth line (`vod-log.conf`).** One redacted row per movie range request (`logs/vod_range.jsonl`) and a retrying
client's rows (`logs/vod_client.jsonl`); HOME-3 C5'' read from them. `--check` ok on fifteen; one local range request
wrote one row. The client's retry default comes with queue O's APK.
- **Off:** delete `vod-log.conf`, `daemon-reload`, restart, reverse `g_a13_2026-11-07/g_a13_applied.diff`.
- Record: `docs/memory/evidence/G_A13_VOD_LOG_ADOPTION_2026-11-07.md`.

**G-A14 ADOPTED (2026-11-08, the user's "PS2 always on — yes"): `PRIVYHUB_PS2=1`, the sixteenth line (`ps2.conf`).**
The PS2 launch kind (PCSX2 from the onn with the pads, the chooser, the hub's cards, SAVE / LOAD through PINE; B49-B53),
on HOME-6's C12'' and C14 met. `--check` ok on sixteen, `flags_absent` true.
- **Off:** delete `ps2.conf`, `daemon-reload`, restart, reverse `home6_2026-11-08/ga14/g_a14_applied.diff`.
- Record: `docs/memory/evidence/HOME_6_PS2_LOAD_2026-11-08.md`; patch `docs/memory/patches/G-A14_PS2_ADOPTION.md`.

**G-A15 ADOPTED (2026-11-08, the user's "Yes keep on but we should try to resolve the issues too"): `PRIVYHUB_N64=1`,
the seventeenth line (`n64.conf`).** The N64 launch kind (B59), on HOME-7's C21 / C22 met; C23 (the Home-hold freeze,
a title's mapping) open to B61. `--check` ok on seventeen, `flags_absent` true.
- **Off:** delete `n64.conf`, `daemon-reload`, restart, reverse `home7_2026-11-08/ga15/g_a15_applied.diff`.
- Record: `docs/memory/evidence/HOME_7_HOLD_TO_JOIN_N64_2026-11-08.md`; patch `docs/memory/patches/G-A15_N64_ADOPTION.md`.

**G-A16 ADOPTED (2026-11-09, the user's "Yes keep"): `PRIVYHUB_GAMECUBE=1`, the eighteenth line (`gamecube.conf`).**
The GameCube launch kind (Dolphin, B69), on HOME-9's C34-C36 met (the launch, the four pads, the layout, SAVE / LOAD also
after a relaunch, the Home hold, 60 fps through the stream). `--check` ok on eighteen, `flags_absent` true.
- **Off:** delete `gamecube.conf`, `daemon-reload`, restart, reverse `home9_2026-11-09/ga16/g_a16_applied.diff`.
- Record: `docs/memory/evidence/HOME_9_GC_2026-11-09.md`; patch `docs/memory/patches/G-A16_GAMECUBE_ADOPTION.md`.

## G5 — WAN-aware telemetry and adaptation

> **Superseded (2026-11-03):** G5-S1's WAN telemetry and the remote ladder, start floor and 7000 cap act on every remote-class session through adopted line 13, `PRIVYHUB_REMOTE=1` (G-A9); `PRIVYHUB_WAN_ADAPTATION` itself is not adopted — see docs/WAN_ADAPTATION_RULES.md.

**Status (2026-10-16, G5-S1): CLASSIFICATION BUILT behind `PRIVYHUB_WAN_TELEMETRY=1`
(absent = today, byte for byte), NOT ADOPTED** — `companion/wan_telemetry.py`: the
eleven measures below from Phase C's existing telemetry + the overlay path, each
with its source field; per-10-s-window and per-session classes (clean / lossy /
capacity-limited / latency-limited / path-changed / starved) on thresholds from
D-BASE and the live ladder; replays of three recorded runs reproduce their loss
(649.94 / 60.93 / 663.98 per min), none clean. The five priorities below written as
rules in `docs/WAN_ADAPTATION_RULES.md` (G5-S2 implements them). Live smoke pending
on the stream. Record: `docs/memory/evidence/G5_S1_WAN_TELEMETRY_CLASSIFICATION_2026-10-16.md`.

**G5-S2 (2026-10-16): THE RULES BUILT behind `PRIVYHUB_WAN_ADAPTATION=1` (absent =
the ladder exactly as adopted), NOT ADOPTED** — `companion/wan_adaptation.py`
gives the live ladder at most one suggestion per report (hold / step down / no step
up / remote floor 720p/4000), applied only as a constraint through the ladder's own
gates; R4 recorded as no FEC change; every suggestion in `decisions.jsonl` with
`source: wan_rules`. The remote floor is recorded, not actuated (the actuator's
validated ladder ends at 5000). Flag absent: the four named runs' recorded
decisions reproduced exactly and the controller's rows identical to HEAD's;
flag present, open loop, tabulated per rule with no claim of improvement. Live
smoke (LAN, 10 min) and the first off-site run with it (G4-S2) pending on the
stream. Record: `docs/memory/evidence/G5_S2_WAN_ADAPTATION_RULES_2026-10-16.md`.

**G5-S3 (2026-10-17): THE REMOTE LADDER BUILT behind `PRIVYHUB_REMOTE_LADDER=1`
(absent = today, byte for byte), NOT ADOPTED, unvalidated live** —
`companion/remote_ladder.py`: the session's routing class (G3's overlay test over
the class-matched target the gate hands the games plugin) reaches the ladder's
context as `path_class`; on a remote path only, the ladder and the actuator's
validated list gain 720p/4000 (`floor_4000` and the one-rung step from 5000 can
land there; nothing below 4000; refused on the LAN); `path_class` on every
ladder row, each 4000 actuation labelled with its rule and result. Flag absent:
actuator 200/200 cases, the games plugin's stream start and G5-S2's replay
identical. Flag present: no replayed run reaches 4000 — G4-S1 run 1's 2,259
loss/min is one report of 21,407 (the resync after its 24.5-s pause), not
sustained loss. Pending on the stream: the LAN smoke, then G4-S2. Record:
`docs/memory/evidence/G5_S3_REMOTE_LADDER_2026-10-17.md`.

**G5-S4 (2026-10-17): THE REMOTE RUNG CAP BUILT behind
`PRIVYHUB_REMOTE_RUNG_CAP=<kbps>` (needs G5-S3's flag; absent = today, byte for
byte), NOT ADOPTED, unvalidated live** — `companion/remote_cap.py`: the user's data
saver. Valid only at a remote rung (4000-7000); on a remote path the ladder's
target is clamped to it (the stream moves to the cap through the ladder's gates,
after the 60-s guard; never above it; the ladder's own steps below it); on the
LAN nothing; every clamp recorded `source: remote_cap`. Replay over G4-S1's runs:
at either cap about 60 s at 7000, then the cap. Arithmetic, not a result: 4000 is
2.3-3.5 GB/h by the basis, against 5.1 at 7000. Pending on the stream: the first
off-site run with the cap at 4000 (the user judges the picture). Record:
`docs/memory/evidence/G5_S4_REMOTE_RUNG_CAP_2026-10-17.md`.

**G5-S3 / G5-S4 LAN smoke (2026-10-17): PASSED on the LAN.** One 10-min PS1-STREAM with
`PRIVYHUB_REMOTE_LADDER=1`, `PRIVYHUB_REMOTE_RUNG_CAP=4000` and `PRIVYHUB_WAN_TELEMETRY=1`: host gates met;
`path_class` `lan` on every ladder row; the cap's configuration row once, no clamp, no 4000; 7000 held with no acted
decision on a lossy link (646.8 loss/min); companion 24.45 % of a core (CL-B3 W 25.44). Flags removed at teardown.
Not adopted; off-site pending (G4-S2). Record: `docs/memory/evidence/G5_S3_LAN_SMOKE_2026-10-17.md`.
**G5-S3 / G5-S4 off-site (2026-10-18, G4-S2 run 1): the remote floor and the cap held on a real remote path**
(start 4000 `floor` `remote`; 73 clamps as `refused`, `source: remote_cap`; no rung above 4000). G5-S2's rules and the
climb from 4000 off-site: not yet run (G4-S2 run 2 stopped for data).

Reuse Phase C telemetry/adaptation instead of creating a parallel WAN streamer.

Measure and classify:

- delivered goodput;
- packet loss;
- FEC recovery/unrecoverable groups;
- jitter/inter-arrival behavior;
- RTT/echo latency;
- sender pacing;
- queue/buffer growth;
- decoder starvation/stale drops;
- direct vs relayed overlay path where available;
- MTU/fragmentation symptoms;
- reconnect/path-change events.

Remote adaptation priority:

1. preserve control/session correctness;
2. prevent runaway latency;
3. reduce bitrate/quality when capacity tightens;
4. use FEC only when loss characteristics justify it;
5. recover upward slowly with hysteresis.

Do not hide a bad WAN path with ever-growing buffers.

## G6 — Portable handheld validation

When representative hardware exists, validate an X28-class Android handheld or
similar low-cost client:

- reuse the Android client where practical;
- hardware AVC decode;
- 720p60 baseline;
- built-in controls;
- Games/VOD/TV browsing;
- session/pause UX;
- battery/network behavior;
- travel-router operation;
- optional dock/TV use.

Absence of handheld hardware must not block the onn-based Phase G remote
foundation.

**Status 2026-11-19 — G6 OPEN** (secondary priority) with a Samsung Galaxy Tab S6 Lite (SM-P610):

- **G6-S1 MET**: the CONFIRMED APK `ca53df0d…` unchanged, sideloaded with no adb. It installs, launches, shows the
  catalog, takes touch and plays VOD. Paired, it streamed T88 on the hardware AVC decoder
  (`docs/memory/evidence/G6_S1_TABLET_FIRST_INSTALL_2026-11-19.md`).
- **Next:** G6-S2 (tablet interface) … G6-S6 (the physical handheld), and the portrait handheld mode G6-HM1 … G6-HM6.
  All are proposed, none started; each on the user's word.
- The plan, the conflict rules and the user's decisions: `docs/memory/architecture/G6_HANDHELD_PLAN_2026-11-19.md`.
- The G9 checkpoint table below is a record and is not changed.

## G7 — Existing-PC / Steam provider over the remote foundation

Use an existing gaming PC/laptop as optional external compute without making it
part of the core server requirement.

PrivyHub owns discovery, readiness, library/orchestration, permissions and
session UX.

Prefer a direct provider-to-client media path when the provider already solves
streaming better than routing media through the Linux hub, while preserving the
same PrivyHub authorization/session boundary.

## G8 — Adverse-network characterization

> **Superseded (2026-11-03):** the envelope was measured after this status (G8-S1, 18 of 22 valid, 2026-10-17); the line counts ("the ninth" … "the thirteenth line") and APK pins in the entries below are each as of its date — fourteen lines today, `fcd924c2…` confirmed — see docs/memory/CURRENT.md.

**Status (2026-10-16, G8-P1): HARNESS BUILT; ENVELOPE NOT MEASURED.** A
user-space impairment shim (`companion/impairment.py`) on the loopback video
hop, behind `PRIVYHUB_IMPAIRMENT=<profile>[@pre-fec|@post-fec][,seed=N]`
(absent = today: the FEC sender byte for byte, no port, no thread). The
profiles cover random loss, burst loss, delay, jitter, reordering and a rate
cap with a bounded queue, plus combinations. All eleven passed their tolerance
in process. `@post-fec` is the WAN-like placement; pre-FEC loss is never
FEC-recoverable. Video only; no `nft`, no `sudo`. The shim's own cost is 2.1-7.0 %
of a core, **over the ≤ 1-point bar**. Not adopted. Next proposed: G8-S1, the
envelope. Record: `docs/memory/evidence/G8_P1_IMPAIRMENT_SHIM_2026-10-16.md`.

**Status (2026-10-16, G8-S1): envelope: 5/22 cells measured (partial, 2026-10-16); resume pending.** Cells 1-5
(none off/on, loss-1 off/on, loss-5 off), all valid, every host gate met. The rest are not run. The driver was stopped
by its STOP file at 21:25:52Z. Record: `docs/memory/evidence/G8_S1_ADVERSE_NETWORK_ENVELOPE_2026-10-16.md`.

**Status (2026-10-17, G8-S1 final): envelope measured: 18/22 cells valid; the rate-cap profiles did not reach
PLAYING (open); see the record.** Resumed 00:21Z, all 22 cells done 04:30:30Z; every host gate met in every valid cell.
The four cap cells (cap-6000 / cap-4500, off and on) never reached PLAYING: the stream entered the shim at ~8.25
Mbit/s (the 7000 rung with FEC and audio), the cap held its rate, and 27-45 % was tail-dropped. The rules acted once
(delay-150 on, R2.1, 7000→6000). From cell 6 the companion ran session B's flag-absent G5-S3 / G5-S4 edits (disclosed,
bounded by B's in-process proofs). Record: `docs/memory/evidence/G8_S1_ADVERSE_NETWORK_ENVELOPE_2026-10-17.md`
(supersedes the 10-16 partial).

**G8-S2 (2026-10-17): start rung built behind a flag; the cap cells' live re-run pending.**
`PRIVYHUB_START_RUNG=<floor|cap|kbps>` (`companion/start_rung.py`; absent = today, byte for byte) starts a
stream at the active list's floor (5000 LAN, 4000 remote with G5-S3), at G5-S4's cap, or at a named rung; the
ladder's own increase rule climbs. In process through the real FEC sender and the shim: 5000 under cap-6000
still enters at ~6.1 Mbit/s (1.8-2.4 % tail-dropped); **4000 under cap-4500 enters at ~4.65 Mbit/s (5.5-5.8 %
dropped)** — the floor sits above that cap; no claim about PLAYING. Proposed next: G8-S3, the four cap cells
re-run with the flag. Record: `docs/memory/evidence/G8_S2_START_RUNG_2026-10-17.md`.

**Status (2026-10-17, G8-S3): start rung: PLAYING reached under cap-6000 at the 5000 start (G8-S3); the 5000
rung's live wire rate exceeds 6 Mbit/s; cap-4500 needs a rung below 5000, remote-only today.** 3/3 cells valid.
- Cells 1 and 2 (cap-6000, `START_RUNG=floor`, rules off / on): PLAYING in 9.1 s and 7.1 s, host gates met.
  - The ladder held 5000 for the window: `at_floor` down, no clean reports to go up.
  - The shim's input was 6,039 / 6,028 kbit/s mean, and 6.75 % / 9.18 % was tail-dropped.
  - Cell 1 stayed up for the window at 2,379 loss/min and 53.1 fps. Cell 2 went silent on the client 417 s in;
    recovery gave up after 5 restarts.
- Cell 3 (cap-4500 at 5000): `no_play`, 27.76 % dropped, as predicted.
- The mean wire rate matched G8-S2's bench (~6.1 Mbit/s). The drop is about 3× the bench's and is not explained by the
  mean: it comes with the per-second and frame-size spread.
- Record: `docs/memory/evidence/G8_S3_CAP_CELLS_START_RUNG_2026-10-17.md`.

**G8-S4 (2026-10-18): rate headroom built behind a flag; live test pending.** `PRIVYHUB_ENCODER_RC=<tight|headroom>`
(`companion/encoder_rc.py`; absent = today, byte for byte) narrows the encoder's 1-s CBR VBV: `tight` = CBR, maxrate T,
bufsize T×0.25 (250 ms); `headroom` = VBR, maxrate 1.1 T. Follows live rung changes (one `if` in the builder). Offline on
the host's VAAPI (C5-M3's attract reference, less bursty than live): `tight` at 5000 p95 5,605 → 5,298, max 5,976 →
5,535; through cap-6000 in process the tail drop 4.67 % → 3.42 % (per-second p95 17 % → 8 %), not to 0 — the wire mean
sits at the cap; `headroom` worse (8.72 %). Cost: −0.45 dB PSNR avg, −2.4 to −3.4 dB on the worst frame; CPU unchanged.
Not adopted. Proposed: G8-S5, G8-S3's cell 1 with `tight`. Record:
`docs/memory/evidence/G8_S4_ENCODER_RATE_HEADROOM_2026-10-18.md`.

**G8-S5 (2026-10-19): `tight` live under cap-6000 — MEASURED, 2/2 valid; the bench's p95 halving did not transfer; not
adopted.** G8-S3's cell 1 run twice, paired (flag absent, then `PRIVYHUB_ENCODER_RC=tight`). Both reached PLAYING at the
5000 floor with host gates met, and the encoder command was read back (B = A with `-maxrate 5000k -bufsize 1250k
-rc_mode CBR`). Before the control's pause (first 235 s): tail drop 6.52 → 4.43 %, per-second drop p95 19.68 → 15.75 %
(not halved), payload p95 5,758 → 5,367 kbit/s, largest frame 89,248 B in both, rendered 53.45 → 55.12 fps, loss 2,286 →
1,534/min. The control cell went silent 235 s in and recovery gave up; the `tight` cell held 600 s (one run each).
Record: `docs/memory/evidence/G8_S5_CAP_CELL_ENCODER_RC_TIGHT_2026-10-19.md`.

Exercise bounded representative conditions:

- reduced bandwidth;
- added latency;
- jitter;
- random loss;
- burst loss;
- reordering where practical;
- overlay path changes/direct-vs-relayed conditions.

Record the operating envelope and failure behavior. Avoid claiming a universal
Internet requirement from one ISP/path.

**LAN-R1 (2026-10-21): the ladder on a lossy LAN — a step-down rule built behind `PRIVYHUB_LAN_LOSS_RULE=1`, live
test pending.** The adopted ladder needs an fps term to step down, so Sunday's 50 lossy minutes stayed at 7000. The
rule steps one rung on 2 × 10 s of ≥ 4 FEC-unrecoverable groups, through every gate, floor 5000. Replayed: Sunday
6000 at 05:03Z; 0 asks in the clean windows. Not adopted. Record: `docs/memory/evidence/LAN_R1_LOSS_STEPDOWN_2026-10-21.md`.

**B1 (2026-10-22): the shim's blackout on both directions, built behind `PRIVYHUB_IMPAIRMENT=blackout-<D>s@both|@down`;
bench run pending (BENCH-R1).** Record: `docs/memory/evidence/B1_SHIM_BLACKOUT_BOTH_2026-10-22.md`.

**B2 (2026-10-22): the fast input hold, built behind `PRIVYHUB_INPUT_HOLD=<H ms>` inside recovery v2; bench run
pending (BENCH-R1).** Record: `docs/memory/evidence/B2_INPUT_HOLD_2026-10-22.md`.

**B3 (2026-10-22): the client's Wi-Fi link quality in its reports, built behind `debug.privyhub.link_report=1` /
`PRIVYHUB_LINK_REPORT=1`; APK pinned, not installed (CL-B8 pending).** Record:
`docs/memory/evidence/B3_CLIENT_LINK_REPORT_2026-10-22.md`.

**B4 (2026-10-22): rewind on the hold's release, built behind `PRIVYHUB_INPUT_HOLD_REWIND=1` (with the hold); bench run
pending (BENCH-R2: net unattended ≈ 0, rewind's CPU per core, PSX HW).** Record: `docs/memory/evidence/B4_INPUT_HOLD_REWIND_2026-10-22.md`.

**BENCH-R1 (2026-10-22): the loss and blackout cells — MEASURED, 8/8 valid; nothing adopted.** The death reproduced
(`blackout-4s@both`, 85 unattended frames per blackout against 84). The hold is not a candidate until its trigger is
fixed (18 false holds on a clean link; −73 % per blackout, not ≥ 90 %). The LAN loss rule is back to B: it stepped at
0.9-1.5 min, not 3-4. Record: `docs/memory/evidence/BENCH_R1_BLACKOUT_AND_LOSS_CELLS_2026-10-22.md`.

**BENCH-R2 (2026-10-22): the lock, the hold, the stall signal — MEASURED, 15/15 valid; nothing adopted; APK cb0935c8 CONFIRMED.** The Wi-Fi lock did not cut the uplink silences (the room did). The hold + rewind + stall stack is not a candidate: ~45 unattended frames per blackout, and stall pauses on a clean hour. The `@down` pause lands 0.2 s after the client's last frame. Beetle PSX HW's rewind is not confirmed (+1 GB, +16.6 points); snes9x's is untested. The bidirectional LAN rule never fired. Record: `docs/memory/evidence/BENCH_R2_LOCK_HOLD_STALL_CELLS_2026-10-23.md`.

**ML-R1 (2026-10-22): a hitch early-warning detector — MEASURED offline; not built into the companion; no flag.** It ranks better than the hand rules (AUPRC 0.67 against 0.40), but at a usable operating point it is about the 250-ms silence rule. Record: `docs/memory/evidence/ML_R1_HITCH_EARLY_WARNING_2026-10-23.md`.

**B5 (2026-10-22): the client's Wi-Fi lock (none was held), built behind `debug.privyhub.wifi_lock`; APK pinned, not
installed.** Record: `docs/memory/evidence/B5_CLIENT_WIFI_LOCK_2026-10-22.md`.

**B6 (2026-10-22): the hold's trigger from the data, H = 950 behind `PRIVYHUB_INPUT_HOLD_B6=1`, with the cap, the
rewind cap and the resume.** Record: `docs/memory/evidence/B6_INPUT_HOLD_TRIGGER_2026-10-22.md`.

**B7 (2026-10-22): the client's stall signal (a picture-only drop pauses the game), built behind
`debug.privyhub.stall_signal` / `PRIVYHUB_STALL_SIGNAL`; APK (B5 + B7) pinned.** Record:
`docs/memory/evidence/B7_CLIENT_STALL_SIGNAL_2026-10-22.md`.

**B1b (2026-10-22): `@both` drops the client's desync too.** Record: `docs/memory/evidence/B1B_SHIM_GATE_2026-10-22.md`.

**LAN-R2 (2026-10-22): the loss rule renamed to its purpose, `PRIVYHUB_LAN_LOSS_RULE=bidir` (step down when both
directions are bad); replayed 0 false asks with cells 1-4 added.** Record:
`docs/memory/evidence/LAN_R2_LOSS_RULE_RETHOUGHT_2026-10-22.md`.

**B8 (2026-10-22): the hold / stall ownership at the return, built behind `PRIVYHUB_INPUT_HOLD_B8=1` (the pre-hold
frames carried through the stall's handover; the resume at the first fresh heartbeat after the return).** Record:
`docs/memory/evidence/B8_HOLD_STALL_OWNERSHIP_2026-10-22.md`.

**B9 (2026-10-22): `PRIVYHUB_STALL_SIGNAL=1` = 400 ms; `PRIVYHUB_INPUT_HOLD_REWIND=1` rewinds snes9x / bsnes only, `all`
= B4, `state` = a scratch savestate for PS1 (A measures).** Record:
`docs/memory/evidence/B9_STALL_THRESHOLD_AND_REWIND_CORES_2026-10-22.md`.

**B10 (2026-10-22): the client's loss guard (freeze to the next IDR, one keyframe request, the corrupted-frame counter),
built behind `debug.privyhub.loss_guard` / `PRIVYHUB_LOSS_GUARD`; the host cannot force an IDR today; APK (B5 + B7 +
B10) pinned, not installed.** Record: `docs/memory/evidence/B10_CLIENT_LOSS_GUARD_2026-10-22.md`.

**BENCH-R3 (2026-10-22): the stack on SNES, the loss guard, the link — MEASURED, 6/6 valid; nothing adopted; APK
bf5114a2 CONFIRMED.** The stack is not a candidate on SNES:
- snes9x's hold-path rewind read PAUSED after 7 of 7 rewinds, leaving ~48 unattended frames per blackout;
- the resume came 2-3 s after the return;
- `@down`'s pause was resumed by recovery v2, not by `stall_end`.

The PS1 savestate fallback works (5 / 5 loads played, net 24 frames per blackout). The loss guard is a candidate for the
user's call: it held exactly the counted frames, with 0 timeouts, freezes up to 0.5 s, and more hitch seconds. The onn
streamed on 2.4 GHz, where the Opal sampler did not look; one tx-rate fall coincided with a cluster of uplink silences.
Record: `docs/memory/evidence/BENCH_R3_SNES_STACK_AND_LOSS_GUARD_2026-10-23.md`.

**B11 (2026-10-23): the client's self-restart guard, built behind `debug.privyhub.restart_guard=1` (the old session's
report and stop before a self-restart; the audio rebuilt after the host's start).** Record:
`docs/memory/evidence/B11_CLIENT_RESTART_GUARD_2026-10-23.md`.

**B12 (2026-10-23): `PRIVYHUB_INPUT_HOLD_REWIND=1` = `state` for every core; the stall's resume inside the one owner
behind `PRIVYHUB_STALL_RESUME=1` (no encoder restart under a young stall pause).** Record:
`docs/memory/evidence/B12_STATE_FOR_ALL_AND_STALL_RESUME_2026-10-23.md`.

**B13 (2026-10-23): the client's link report on by default; the ninth adopted line prepared (G-A3, not applied).**
Record: `docs/memory/evidence/B13_LINK_REPORT_DEFAULT_ON_2026-10-23.md`.

**CL-B10 (2026-10-23/24): B11-B14 on the onn, 4 / 4 cells valid, APK `da09e154…6cf` CONFIRMED and pinned.**
- **B12's state path / stall resume on snes9x: back to B, one row each.**
  - `@both`: net 24 per blackout, the resume 2.13 s after the return in 1 of 5.
  - `@down`: net 9, one `encoder_restart` in 1 of 5.
- **B11's guard: back to B.** No old report or `session_ended` before the new start, `restart_cause` null, 2,418
  underruns in 28 s.
- **B14's notice:** raised on 2.4 GHz at once and cleared on 5 GHz; "shown" awaits the user's word.
- **Same-hour band A/B:** 2.4 GHz 168 silences / 149 hitch s per 10 min; 5 GHz 0 / 0-9.

Record: `docs/memory/evidence/CL_B10_RESTART_GUARD_STATE_STALL_NOTICE_2026-10-23.md`.

**B14 (2026-10-23): the "any house" link notice, built behind `debug.privyhub.link_notice=1`; APK (B5 + B7 + B10 + B11 +
B13 + B14) `da09e154…` pinned, not installed.** Record: `docs/memory/evidence/B14_LINK_NOTICE_2026-10-23.md`.
The notice was shown: the user's word, 2026-10-24, "I saw that box" (CL-B10's gate MET).

**B15 (2026-10-24): the restart guard on every path, behind the same `debug.privyhub.restart_guard=1`.** CL-B10's Home
press started in a new activity instance (the old process gone); the guard's pending now lives in a private file, so
every start flushes it, with `restart_cause.trigger`. Record: `docs/memory/evidence/B15_RESTART_GUARD_ALL_PATHS_2026-10-24.md`.

**B16 (2026-10-24): the stall resume at the client's first decodable frame and the saves from a signal ≥ 400 ms, inside
`PRIVYHUB_STALL_RESUME=1`; APK (B5 + B7 + B10 + B11 + B13 + B14 + B15 + B16) `e2db0aa0…` pinned, not installed.**
Record: `docs/memory/evidence/B16_STALL_RESUME_SPEED_2026-10-24.md`.

**CL-B11 (2026-10-24): B15 + B16 on the onn, 3 / 3 cells valid, APK `e2db0aa0…6b33` CONFIRMED and pinned.**
- **B16's fast ready on snes9x: back to B, one row.** The resume came 133-458 ms after the return (CL-B10 427-2,130),
  with 0 restarts and 0 v2 handovers, and the saves at ≥ 400 ms. The miss is one silence save at each session's end.
- **B15's guard: back to B, one row.** On a new-instance return, the old report and the stop came before the start,
  with `restart_cause` `recreate` and `away_ms` 21,356. The miss is one 2-s interval of 221 underruns before the restart.
- Cell 1 on 5 GHz: 4.4-5.6 silences / 6.9-12.9 hitch s per 10 min.

Record: `docs/memory/evidence/CL_B11_GUARD_AND_FAST_READY_2026-10-24.md`.

**B17 (2026-10-24): the guard holds the audio until its start is answered, and the old session's end rides in the start
(`guard_end=1`; no separate stop), behind `debug.privyhub.restart_guard`.** Record:
`docs/memory/evidence/B17_GUARD_AUDIO_ORDER_2026-10-24.md`.

**B18 (2026-10-24): no save and no hold at a session's end (the client's `bye`), inside `PRIVYHUB_INPUT_HOLD_REWIND=1`.**
Record: `docs/memory/evidence/B18_NO_SAVE_AT_SESSION_END_2026-10-24.md`.

**B19 (2026-10-24): the client's `stall_signal` and `restart_guard` on by default (`0` off); APK (B5 … B19)
`20e3e339…` pinned, not installed.** Record: `docs/memory/evidence/B19_CLIENT_DEFAULTS_ON_2026-10-24.md`.

**B20 (2026-10-24): `PRIVYHUB_LINK_RECOVERY=1`, the stack's six lines as one; G-A4 (the tenth adopted line) prepared,
not applied.** Record: `docs/memory/evidence/B20_LINK_RECOVERY_UMBRELLA_2026-10-24.md`.

**CL-B12 (2026-10-24): B17-B20 on the onn with every client property empty, 3 / 3 cells valid, APK `20e3e339…563d`
CONFIRMED and pinned.**
- **The umbrella alone:** every behaviour row of the stack met. The resume came 108-349 ms after the return, with 0
  saves outside the blackouts and the bye at each teardown.
- **B17's order:** both Home returns went through the start (`create_to_start_ms` 280 / 96, no separate stop), with 0
  underruns after each new start.
- **Back to B on two narrow rows:** the `link_recovery_config` log line, and one 30-underrun interval at a Home press.
  G-A4 is the user's call.

Record: `docs/memory/evidence/CL_B12_DEFAULTS_AND_UMBRELLA_2026-10-24.md`.

**B21 (2026-10-24): `link_recovery_config` reports the import-time `apply()` (`implied` the six / `explicit` {} under
the umbrella alone).** Record: `docs/memory/evidence/B21_LINK_RECOVERY_CONFIG_LOG_2026-10-24.md`.

**B22 (2026-10-24): `PRIVYHUB_RESTART_FAST=1`, a guarded restart's start answered before the old teardown. The
client's release at the new stream's first fresh frame (inside `restart_guard`, armed by the host's key). APK (B5 …
B19 + B22) `6bddafc0…` pinned, not installed.** Record: `docs/memory/evidence/B22_RESTART_FAST_2026-10-24.md`.

**B23 (2026-10-24): `PRIVYHUB_LINK_RECOVERY_WAN=1`, the hold's H and the stall's threshold per path class from WAN-R1
(direct 450 / 200; the LAN, relayed and unknown as wired).** Record:
`docs/memory/evidence/B23_LINK_RECOVERY_WAN_THRESHOLDS_2026-10-24.md`.

**CL-B13 (2026-10-25): B22 and B23 on the onn, every client property empty, 4 / 4 cells valid, APK `6bddafc0…a927`
CONFIRMED and pinned.**
- **The fast restart** (`PRIVYHUB_RESTART_FAST=1`, four Home returns): the start answered in 6.6-8.6 ms, and the
  picture was back 1.74-2.00 s at three returns. Without the flag it was 7.52 / 6.73 s. Back to B on three rows:
  return 1 at 3.12 s (the old audio's stop in the worker), and the old encoder at +0.35 / +0.39 s at two returns.
- **The WAN class** (`PRIVYHUB_LINK_RECOVERY_WAN=1`, the onn on the overlay at home, direct): the class rows met, and
  3b met every row. 3a had one false hold at 450, and the guard reverted it. Back to B.
- G-A5 and G-A6 are the user's questions; neither is a candidate as read.

Record: `docs/memory/evidence/CL_B13_RESTART_FAST_AND_WAN_CLASS_2026-10-25.md`.

**B24 (2026-10-26): `PRIVYHUB_RESTART_FAST_UNLOCK=1` (inside the adopted fast restart): the ready at the new encoder's
check, the old audio's stop after it outside the lock (bounded, logged), the relay stopped before the old encoder's
kill. No client change.** Record: `docs/memory/evidence/B24_RESTART_FAST_UNLOCK_2026-10-26.md`.

**B25 (2026-10-26): the 2.4-GHz link notice on by default in the client (`debug.privyhub.link_notice`: `0` off); the
replay since G-A3 shows it in 3 / 3 sessions on 2.4 GHz and 0 / 42 on 5 GHz; APK (B5 … B19 + B22 + B25) `fcd924c2…`
pinned, not installed.** Record: `docs/memory/evidence/B25_LINK_NOTICE_DEFAULT_ON_2026-10-26.md`.

**CL-B14 (2026-10-27): B24's unlocked fast restart at four Home returns, with B25's APK, every client property empty:
valid, every row met; APK `fcd924c2…9b96` CONFIRMED and pinned.**
- The picture back 1.15-1.86 s after the new activity (CL-B13 with G-A5 alone: 1.74-3.12). The lock released at the
  new encoder's check. The old encoder's picture frames ended at the entry. The old audio stopped after the ready (the
  capture SIGKILLed at 300 ms at two returns).
- The notice on by default: 0 in every heartbeat on 5 GHz; never shown.
- G-A7 (`PRIVYHUB_RESTART_FAST_UNLOCK=1` as the twelfth line) is the user's question. For B: an 8-byte relay frame at
  the old encoder's exit.

Record: `docs/memory/evidence/CL_B14_RESTART_UNLOCK_AND_NOTICE_DEFAULT_2026-10-26.md`.

**B26 (2026-10-27): the stray 8-byte relay frame settled and fixed inside the adopted `PRIVYHUB_RESTART_FAST_UNLOCK=1`
(no new flag).** It was the old encoder's next frame's first packet, held by the relay's receive thread across its
stop, not an exit packet. In CL-B14 it never reached the onn. Now nothing from the old encoder is forwarded after the
stop's call. Record: `docs/memory/evidence/B26_RELAY_STOP_STRAY_PACKET_2026-10-27.md`.

**B27 (2026-10-27): the client's loss guard on by default (`debug.privyhub.loss_guard`: `0` off); the replay since
CL-B10 (~32 frames held a minute on the LAN, a > 0.5-s hold possible in 10 / 47 sessions, capped at 0.6 s); APK
(B5 … B25 + B27) `8b0fbb74…` pinned, not installed; G-A8 (`PRIVYHUB_LOSS_GUARD=1`, the thirteenth line) prepared, not
applied.** Next: CL-B15. Record: `docs/memory/evidence/B27_LOSS_GUARD_DEFAULT_ON_2026-10-27.md`.

> **Superseded (2026-11-03):** B27 (the loss guard on by default) is not in the confirmed APK, and G-A8 was prepared and never applied; the thirteenth line is G-A9's `PRIVYHUB_REMOTE=1` — see docs/memory/evidence/TRIP_PREP_2026-10-29.md.

**CL-B15 (2026-10-28): B27's loss guard on by default, on the bench, every client property empty: 2 / 2 cells valid;
APK `8b0fbb74…3f4e` CONFIRMED and pinned; back to B on L1-L3.**
- **1 % loss + the host flag:** 27.7 freezes a minute (~0.13 s each). One hold ran 685 ms past the 600-ms cap (a
  timeout, 7 frames shown). 9 long holds tripped the adopted stall stack. The host forced nothing (`NoRuntimeIdr`).
- **Clean, no flag:** 3.3 freezes a minute (≤ 0.27 s), 0 timeouts, today's behaviours otherwise.
- G-A8 (`PRIVYHUB_LOSS_GUARD=1`) is not a candidate as read. The controller's `bad_packets` was not read.

Record: `docs/memory/evidence/CL_B15_LOSS_GUARD_DEFAULT_2026-10-27.md`.

> **Superseded (2026-11-03):** `8b0fbb74…3f4e` is no longer on the onn: `9719ea82…` replaced it (CL-B16), then `fcd924c2…` (TRIP-PREP, the guard out) — see docs/memory/evidence/TRIP_PREP_2026-10-29.md.

**Queue K (2026-10-28), for the trip (leaving 2026-10-30): B28-B31 built, nothing adopted, no live run.**
- **B28:** `PRIVYHUB_REMOTE=1`, G4-S4's four WAN lines in one, each acting only on a remote-class session; the LAN
  today's byte for byte (as written, `START_RUNG=floor` would start the LAN at 5000). G-A9 (the thirteenth line)
  prepared. Record: `docs/memory/evidence/B28_REMOTE_UMBRELLA_2026-10-28.md`.
- **B29:** a loss-guard hold is no longer a stall to the client's stall signal; the cap runs on the hold's own clock.
  APK (B5 … B27 + B29) `9719ea82…` pinned, not installed. Record: `docs/memory/evidence/B29_GUARD_QUIET_STALL_2026-10-28.md`.
- **B30:** `tools/trip_log_keeper.py` (the trip's redacted, never-overwritten log copies) and `tools/trip_check.py`
  (six plain lines). Record: `docs/memory/evidence/B30_TRIP_LOG_KEEPER_2026-10-28.md`.
- **B31:** the user's trip runbook, `docs/memory/handoffs/TRIP_RUNBOOK_2026-10-30.md`.
- Next: CL-B16 (Wednesday), then Thursday's G-A9, the log-keeper and the trip check
  (`docs/memory/handoffs/SESSION_B_DONE_2026-10-28K.md`).

> **Superseded (2026-11-03):** G-A9 was adopted (TRIP-PREP, 2026-10-29); B29's `9719ea82…` was confirmed in CL-B16 and then replaced by `fcd924c2…`; B30's trip keeper ended 2026-11-01 and B36's `privyhub-diag` succeeds it — see docs/memory/evidence/TRIP_PREP_2026-10-29.md and docs/memory/evidence/HOME_1_TRIP_CLOSE_AND_QUEUE_L_CELLS_2026-11-02.md.

**CL-B16 (2026-10-29): the remote umbrella at home and the quiet guard, every client property empty, 5 GHz: 3 / 3 cells
valid; APK `9719ea82…0110` CONFIRMED and pinned; back to B on R3 and S1.**
- **The LAN with `PRIVYHUB_REMOTE=1`:** today's (7000, no remote rows), U1-U3 met. The evening's LAN was ~3× lossier
  than CL-B15 cell C's: 8 stall pauses (U4 not met).
- **The overlay at home:** `remote-direct`, the four in force, 4000 `floor`, the 7000 cap, 0 clamps, `wan` in `/status`.
  The climb was 2 steps in 13.6 min, held down after a real link stall (R3 not met). The `wan_sessions` row was never
  written.
- **1 % loss, the B29 client:** 0 timeouts, held = counter, max hold 469 ms. But 12 stall pauses with no silence behind
  them (S1 not met); 35.6 freezes a minute.
- G-A9 goes back to B as read (R3); the user may decide it before B.

Record: `docs/memory/evidence/CL_B16_REMOTE_UMBRELLA_AND_QUIET_GUARD_2026-10-29.md`.

> **Superseded (2026-11-03):** `9719ea82…0110` was replaced on the onn by `fcd924c2…` in TRIP-PREP (2026-10-29), where G-A9 was adopted — see docs/memory/evidence/TRIP_PREP_2026-10-29.md.

**Queue L (2026-10-31), from TRIP-R2 (Friday's off-site play): B32-B37 built / read, nothing adopted, no live run;
APK (B5 … B25 + B32 + B34 + B35; B27 / B29 out) `554ccf61…9902` pinned, NOT installed.**
- **B32:** the client keeps the session through a screen loss ≤ 12 s (`debug.privyhub.surface_hold=1`), logs each
  foreground loss (`surface_lost`) and keeps a pad's guide keys; the host steps the ladder on the same stream (one IDR,
  no SSRC change; `PRIVYHUB_STEP_IN_PLACE=1`); the explicit cap beside the umbrella now acts.
- **B33:** no rewind on a sub-second stall with no loss behind it (inside `PRIVYHUB_LINK_RECOVERY=1`; off
  `PRIVYHUB_REWIND_NEEDS_LOSS=0`); 4 of Friday's 5 state loads would have resumed. "Live again" mark: for the user.
- **B34:** stable player slots, gamepads only (`debug.privyhub.pad_slots=stable`); the PS1 config settled, no change.
- **B35:** the movie player retries for 150 s and resumes at the position (`debug.privyhub.vod_retry=1`); the range log
  (`PRIVYHUB_VOD_LOG=1`).
- **B36:** `privyhub-diag` (`tools/diag_keeper.py`, `~/privyhub_diag/`, 30-day retention, `sessions.jsonl`),
  `tools/diag_read.py <range>`, `tools/diag_check.py`; the dry run reproduces TRIP-R2 §1 (47 / 48 cells, one label).
- **B37 (read):** the "control echo" is the health POST's HTTP round trip; the path's RTT ≈ 28-47 ms Friday. Next
  measures: D3 (uplink one-way delay from the packet timestamps, host only), then D1 (a true echo), then D4 (send on
  the input event). Input → photon needs a bench cell.
- Next: HOME-1 when the user is home (`docs/memory/handoffs/SESSION_B_DONE_2026-10-31L.md`).
- **HOME-1 (2026-11-02):** the trip closed and read (`reads/diag_trip_20261103T004048Z.md`); `privyhub-diag` running;
  B33 live (C3 met: a resume, not a rewind).
  - **C2 met** (in place, 0.9 / 6.1 ms) → G-A10 to the user.
  - **C1 not met:** the report's count; the onn takes the guide key as Home.
  - **C4 not met:** the virtual-remote takes slot 0.
  - **C5 invalid:** the Settings route released the player.
  - `554ccf61…` not confirmed; `fcd924c2…` back. C1 / C4 / C5 go back to B
    (`evidence/HOME_1_TRIP_CLOSE_AND_QUEUE_L_CELLS_2026-11-02.md`).

**Queue M (2026-11-02), from HOME-1's C1 / C4 / C5: B38-B40 built, nothing adopted, no live run; APK (B5 … B25 + B32 +
B34 + B35 + B38 + B39; B27 / B29 out) `0132b944…e24f` pinned, NOT installed.**
- **B38:** the onn's virtual remote takes no slot (a face button and stick / hat axes needed, inside
  `debug.privyhub.pad_slots=stable`); the host counts the pad that moved (`updates_by_player` changed-only on the
  heartbeat row, `packets_by_player` the old count).
- **B39:** the hold's report counter fixed (a stale cached report); the guide-key consume dropped as impossible on
  the onn.
- **B40:** a hub-side VOD drop for the bench (`PRIVYHUB_VOD_DROP_TEST=1`, a file trigger, an RST), never to be
  adopted; it makes C5 valid.
- Next: HOME-2 (`docs/memory/handoffs/SESSION_B_DONE_2026-11-02M.md`).

**HOME-2 (2026-11-06): queue M on the onn; C1' MET, C4' MET, C5' NOT MET (valid); `0132b944…e24f` CONFIRMED, the pin
moved, every property empty; nothing adopted** (`docs/memory/evidence/HOME_2_HOLD_PADS_VOD_2026-11-03.md`).
- C1': a 3.5-s Home kept the session; the report `held` 1, `losses` 1, `restarted` 0, the whole session's duration.
- C4': two pads in slots 0 / 1, the virtual remote in none; only the moved pad counts.
- C5': B40's reset (`dropped: 1`, twice) absorbed by the player's own reconnect; B35 never reached.
- Next: the user's G-A11 / G-A12; C5' to B before G-A13.

**Queue N (2026-11-06), the user's decisions (G-A11 yes, G-A12 yes, the player prompt, H0 next): B41-B45 built /
written, nothing adopted, no live run; APK (B5 … B25 + B32 + B34 + B35 + B38 + B39 + B41 + B42 + B43; B27 / B29 out)
pinned, NOT installed** (`docs/memory/handoffs/SESSION_B_DONE_2026-11-06N.md`).
- **B41:** "Player N — press any button" up to the title's count (`debug.privyhub.player_prompt=1`, opt-in); the host's
  `players` in the start response; `claimed_by` on the slot rows.
- **B42:** G-A11 / G-A12 as client defaults (`surface_hold` / `pad_slots` absent = on; `0` / `off` off).
- **B43:** the movie retry refetches the token on a refusal and survives a companion restart; B40's `drop <seconds>`
  refusal window for the bench.
- **B44:** the G9 checkpoint draft, `docs/memory/handoffs/G9_CHECKPOINT_DRAFT_2026-11-06.md` (9 met / 3 deferred / 2
  open), for A to apply after HOME-3.
- **B45:** the H0 import contract designed, `docs/memory/architecture/H0_IMPORT_CONTRACT_DESIGN_2026-11-06.md`; slice 1a
  (PS1 dry run and manifest) is the next queue's.
- Next: HOME-3 (C1'' / C4'' with no property, C6 the prompt, C5'' `drop 45` and the restart), then G-A13 and the
  prompt's default, then the G9 checkpoint.

**HOME-3 (2026-11-07): queue N on the onn; C1'' MET, C4'' MET (no property; off checks met), C6 NOT MET (valid), C5''
(b) MET and (a) met on behaviour with two rows short; `8ba4d996…605f` CONFIRMED, the pin moved, every property empty;
nothing adopted** (`docs/memory/evidence/HOME_3_DEFAULTS_PROMPT_VOD_2026-11-06.md`).
- C1'' / C4'': G-A11 / G-A12 work by default; `0` / `off` give the old behaviour.
- C6: no prompt at a start while pads hold slots; a held-Start release re-claims. The user's requirement: the prompt at
  every start and every unpause. To B; the prompt's default not asked.
- C5'': `drop 45` → `vod_error` → retries → resumed at the position (first row 23 s, not ~30-35; the range row
  unwritten; "reconnecting…" left on screen); a companion restart → 401 → token refetched → resumed in 3.6 s.
- Next: the user's G-A13; the G9 checkpoint (A); H0 slice 1a (B, B45's four questions first).

## G9 — Remote foundation checkpoint

Acceptance:

- corrected trust topology documented;
- overlay provider abstraction established;
- first provider path validated;
- travel-router trusted-LAN baseline validated;
- source address separated from durable client/session identity;
- application authentication/authorization validated;
- real off-site onn PS1-and-below session validated;
- Phase C telemetry/adaptation reused under WAN conditions;
- adverse-network envelope documented;
- handheld validated if representative hardware is available, otherwise
  explicitly pending;
- Steam/external-compute provider integrated or explicitly deferred with a
  preserved provider contract;
- ordinary household LAN remains outside the PrivyHub trust domain;
- local operation remains functional without remote connectivity;
- clean checkpoint/push.

### CHECKPOINT 2026-11-07 — the G track CLOSED (9 met · 3 deferred · 2 open)

Applied from `docs/memory/handoffs/G9_CHECKPOINT_DRAFT_2026-11-06.md` (B44; every record opened there); the
checkpoint's record is `docs/memory/evidence/G9_CHECKPOINT_2026-11-07.md`. Records under `docs/memory/evidence/`.

| # | item | state | the evidence |
| --- | --- | --- | --- |
| 1 | corrected trust topology documented | **MET** | `docs/REMOTE_TRUST.md` §1-§3 (G1-S1; kept current by each adoption, §8a-§16); D-059 |
| 2 | overlay provider abstraction established | **MET** | `companion/overlay/` (G1-S1); line 6 adopted (`G_A1_…_2026-10-16.md`); Tailscale the first provider, not the contract |
| 3 | first provider path validated | **MET** | `G1_S2_…_2026-10-16.md` (live smoke); `G4_S1_…_2026-10-16.md` (first play); G4-S2..S4 and the trip (`TRIP_R2_…_2026-10-31.md`, every session `direct`) |
| 4 | travel-router trusted-LAN baseline validated | **DEFERRED** | no router bought or needed: the onn's own Tailscale stood in (hotspot, a friend's Wi-Fi, the trip); D-059 "do not choose a permanent travel-router model yet"; §G2 and REMOTE_TRUST §1 / §2 preserved; the cost: the onn joins each visited network itself |
| 5 | source address separated from durable client/session identity | **MET** | `g1_s1_2026-10-15/source_address_audit.md`; G3-S1 / S2 / S3; line 7 (G-A1) and the client's `identity_v2` (CL-B3); G4-S1's `token_issued` over the overlay |
| 6 | application authentication/authorization validated | **MET** | G3-S3 (media token, the gated range server, permissions, fail-closed); G-A1 + CL-B3; live on the LAN (`CL_B3_…`) and over the overlay (G4-S1 on) |
| 7 | real off-site onn PS1-and-below session validated | **MET** | `G4_S3_…_2026-10-19.md` (the first fully valid run); `G4_S4_…_2026-10-24.md` (100 min); `TRIP_R2_…` (36 sessions, ~3 h, 59.7-60.1 fps); the fixes through HOME-2 / HOME-3 |
| 8 | Phase C telemetry/adaptation reused under WAN conditions | **MET** | G5-S1, G5-S3, G5-S4, G8-S2, adopted together as line 13 (G-A9, `TRIP_PREP_2026-10-29.md`); line 14 (G-A10). Not adopted: G5-S2's rules (G5-S2-L never ran) |
| 9 | adverse-network envelope documented | **MET** (two questions open, below) | `G8_S1_…_2026-10-17.md`; G8-S2 / S3 / S4 / S5; `WAN_R1_…_2026-10-24.md`; `B37_…_2026-10-31.md`; `docs/CAPABILITY_MODEL.md` §7 |
| 10 | handheld validated if available, otherwise explicitly pending | **DEFERRED — explicitly pending** | no representative handheld in the project; §G6: its absence must not block G; the contract: the same client, REMOTE_TRUST §5-§6, the lost-device row |
| 11 | Steam/external-compute provider integrated or explicitly deferred with a preserved provider contract | **DEFERRED — with the contract** | not built; §G7's contract (PrivyHub owns discovery, readiness, library, permissions, session UX; a direct media path under the same authorization boundary); G3's identity and permissions are that boundary |
| 12 | ordinary household LAN remains outside the PrivyHub trust domain | **MET by design; not probed** | D-059; REMOTE_TRUST §1 / §2; the hub wired into the Opal (`B2_HOST_ON_OPAL_2026-09-21.md`); the overlay ends on the hub. No record probes it from the household side (the Opal is read-only) |
| 13 | local operation remains functional without remote connectivity | **OPEN — half shown** | shown: LAN play with the onn off the overlay, every remote line adopted (`CL_B16_…_2026-10-29.md` cell 3; HOME-1 / HOME-2 / HOME-3's LAN cells). Not scored: the hub's own overlay down. **The user's optional hand step:** one LAN game with the hub's Tailscale turned off by the user, then back on (`handoffs/G4_RUNBOOK_HOTSPOT.md` step 18) |
| 14 | clean checkpoint/push | **OPEN — the user's commit** | this work (G-A13 host, this block, the README paragraph, CURRENT) committed by the user is the checkpoint commit; the push is the user's |

**What the G track leaves open (none blocks items 1-12):**
- the loss guard's return: G-A8 (`PRIVYHUB_LOSS_GUARD=1`) PREPARED, never applied; the guard / stall interaction
  unsolved (`CL_B16_…` S1);
- G-A6 shelved (B23's WAN thresholds built and off; reopen only on a remote-path misfire signal);
- the WAN thresholds on a relayed path: every measured off-site play was `direct`;
- the envelope's two questions: G8-S6 (`tight` under a cap) QUEUED, never run; G5-S2-L never run;
- reconnect over the overlay: candidate evidence (G-A4, G4-S4, the trip) to read;
- the CONC row: the guide grabs under a live stream measured on the LAN only;
- E5-S2 / E6, the user's calls (the probe on a second machine; Prototype-2 / friend-alpha hardware);
- from HOME-3, to B (queue O): the player prompt per the user's requirement (C6), and the movie retry's client default
  with its two cosmetics ("reconnecting…" left on screen; a range row lost at a restart). Product behaviour, not G9
  items.
  - **Built in queue O (2026-11-07), not installed:**
    - B46, the chooser at every start / unpause (`evidence/B46_PLAYER_CHOOSER_2026-11-07.md`);
    - B47, the movie retry on by default and the two cosmetics (`evidence/B47_VOD_RETRY_DEFAULT_ON_2026-11-07.md`);
    - APK `cfe0211c…a65f`. A's HOME-4 confirms them (`handoffs/SESSION_B_DONE_2026-11-07O.md`).
- **The overlay built into the app — moved up by the user (2026-11-30: "maybe we should push up the tailscale built
  into the app directly ... instead of two separate apps").** One app on both device classes, no second app, no
  system VPN slot. Designed in `docs/memory/handoffs/APP_OVERLAY_DESIGN.md` (B265; nothing built, nothing installed).
  **Its place:** after the home-path sitting's verdict (`evidence/ONN_HOME_PATH_2026-11-30.md`), before the
  coordination server below. The first step is one build behind a property, absent = today, with its own sitting.
  - **Parked behind it: a coordination server on each hub** (the user, 2026-11-30: "Each user's hub would have their
    own headscale"; "Park on roadmap, we'll have to see what's practical and necessary"). Each hub would run its own
    open-source coordination server, so a household is self-contained. The app takes the server's address as a
    setting (B265), so this needs no app change. Open questions:
    - How does a phone or the onn away from home reach the hub when the home router opens no port? Through a relay
      we run, the hosted relays, or one opened port?
    - Is a hub's own server practical for a household, and is it necessary? Who updates it, and what happens to the
      paired devices if the hub is replaced?
    - Under the licences (headscale BSD 3-Clause; the client BSD 3-Clause with a patent grant; wireguard-go MIT), what
      must the hub and the app show, and is anything else owed?
    - Whose relays, then? The hosted relays work with a self-hosted server only as their terms allow; a self-hosted
      relay is "an advanced operation". Do we run one on the hub, or does the hub not need one at home?
    - Does pairing stay a one-use key minted by the hub (the design's), with nothing asked of the user beyond the TV?

---

# Phase H — Extended Emulation & User-Content Import

> **Superseded (2026-11-07):** Phase H is OPEN since the G9 checkpoint (2026-11-07). By the user's decision H3 (PS2)
> runs first, then H0 (import), then H1 / H2; the PS2 probe H3-P1 is designed in B's queue O and run by A with the BIOS
> and a game the user puts on the external drive — see docs/memory/CURRENT.md.

**Status: FUTURE AFTER G**

This phase adds the user-owned content pipeline before introducing heavier
console workloads. It runs after Phase G has established the reusable secure
remote/client contract so later emulator families can validate locally first and
then regress over that existing remote foundation.

PrivyHub will **not** provide or fetch ROMs, ISOs, BIOS/firmware, keys, or similar
game content.

## H0 — User-content import contract

Define a removable-media import layout, for example:

```text
PrivyHub-Import/
    bios/
        ps1/
        ps2/
        ...
    roms/
        n64/
        ...
    isos/
        gamecube/
        ps2/
        ...
    artwork/
    metadata/
```

Exact system folders should match emulator/storage requirements rather than this
example blindly.

The import system should:

- support ordinary USB mass storage;
- inspect before copying;
- provide a dry-run/manifest;
- hash files;
- detect duplicates;
- validate allowed extensions/types;
- perform stronger format/signature validation where practical;
- map content to the existing PrivyHub user-data layout;
- copy atomically;
- verify copied bytes;
- be safely repeatable/idempotent;
- never delete source USB files by default;
- preserve user saves/states separately;
- reject ambiguous/unknown files instead of guessing;
- keep ROM/ISO/BIOS content out of Git and support bundles;
- log sanitized import results without exposing private filenames/content where
  not required.

The import tooling should integrate content **into the existing infrastructure**
rather than create a second game-library path.

> **B56, H0 slice 1a (2026-11-08, B; `docs/memory/evidence/B56_IMPORT_SLICE_1A_2026-11-08.md`, the user's page
> `docs/IMPORT.md`):** `tools/import_usb.py` for **PS1**, behind `PRIVYHUB_IMPORT=1` (absent: it refuses, nothing
> written).
> - The commands: `inspect` → `plan` (hash, headers, duplicates by hash size-gated and by title, the destinations, the
>   space, a labels-only summary) → `apply` (re-checked, a temp copy beside the target, verify, a no-overwrite link,
>   the entry last, a rollback of only its own files) → `verify`.
> - The user's four defaults are built: a real BIOS when present ("(OpenBIOS)" on PlayStation until then); multi-disc
>   as one entry with an `.m3u` made on the hub; " · NEW" for 7 days; an `.iso` hidden when its `.chd` exists. The
>   marks are in `data/import/marks.json`, which the list reads (no client change).
> - The log holds counts and labels only. Tested on fixture trees; nothing imported.
> - **Next:** A's IMPORT-1 with the user's stick (`docs/memory/handoffs/SESSION_B_DONE_2026-11-08T.md`); then slice 1b
>   (the journal's resume across a crash, other systems) and the `.gitignore` line for `PrivyHub-Import/`.
>
> **IMPORT-1 (2026-11-08, A; `docs/memory/evidence/IMPORT_1_2026-11-08.md`):** slice 1a run for real **from the
> external movies drive** through a symlinked `PrivyHub-Import/` root (not a stick): 72 PS1 titles, **all DUPLICATE**
> (the hub already holds them), 0 placed, 1 stray file rejected; no PS1 BIOS on the drive (OpenBIOS stays); the drive
> untouched (hash equal); idempotent. The onn check is HOME-7's C19. **Next, slice 1b:** the tool taking a plain
> source folder (no symlinks needed); the other systems; the journal's resume across a crash.
>
> **B58, H0 slice 1b (2026-11-08, B; `docs/memory/evidence/B58_IMPORT_SLICE_1B_2026-11-08.md`, `docs/IMPORT.md`
> extended):** behind `PRIVYHUB_IMPORT=1`, `tools/import_usb.py` takes **a plain source folder** (`--source <folder>
> --system <ps1|snes|nes|genesis>`, read in place, no symlink root) as well as a stick, and **SNES / NES / Genesis**
> (header checks; the per-system duplicate check by hash and title; NEW for every system; the hidden rule PS1's only);
> N64 / GameCube folders reported "not supported yet", a PS2 folder "stays on the external drive"; **the journal**: an
> interrupted apply is cleaned, and resumed if its plan still accepts it, by the next apply, and the list (with the
> flag) never shows a half-placed title. Fixture trees only. **Next:** HOME-7's C19; then **IMPORT-2** (the drive's
> SNES / NES / Genesis folders through the plain form, duplicates expected; `SESSION_B_DONE_2026-11-08U.md`).
>
> **IMPORT-2 DEFERRED by the user (2026-11-08):** "I don't really care about the NES and Genesis. I'd rather do the
> PS2+ ones I have already in there (e.g. n64 and GameCube)". The handoff stays written, not run. N64 and GameCube are
> listed in place from the drive like PS2 (§H1, §H2), not imported.
>
> **The multi-disc reading (HOME-7 C19):** without the import flag the list reads "PlayStation (80)"; the library's
> multi-disc PS1 sets show one entry per disc (no `.m3u` in the library) — one entry per game waits on the user's word.
>
> **B68 (2026-11-09, B, on the user's "go m3u"; `docs/memory/evidence/B68_LIBRARY_M3U_2026-11-09.md`):**
> - **built, not applied:** `tools/library_m3u.py` `plan | apply | undo` behind `PRIVYHUB_IMPORT=1`. One `.m3u` per
>   multi-disc set beside its discs; never moves or deletes a disc; the list (today's `.m3u` rule) shows one entry per
>   set.
> - **The hub:** 6 sets (14 disc entries); no PrivyHub save states on them; one in-game memory card to copy
>   (`--migrate-states`).
> - **Disc swap from the onn:** listed for the next APK.
> - **A applies at HOME-9 only on the user's "apply m3u".**
>
> **The `.m3u` APPLIED (HOME-9, 2026-11-09, on the user's "apply m3u" with the card copy;
> `docs/memory/evidence/HOME_9_GC_2026-11-09.md`):** 6 `.m3u` written, the one in-game card copied; "PlayStation (72)"
> from "(80)"; one entry per set, starting on disc 1 (C33 met). The way back: `PRIVYHUB_IMPORT=1 python3
> tools/library_m3u.py undo`. The disc swap from the onn: the next APK ("Change disc").

> **B71 BUILT (2026-11-09, B; `docs/memory/evidence/B71_CHANGE_DISC_2026-11-09.md`):** "Change disc" for the `.m3u`
> sets. The host's `disc-swap` action uses RetroArch 1.22.2's `DISK_EJECT_TOGGLE` / `DISK_NEXT` / `DISK_PREV` (there is
> no set-index command). The index is read from RetroArch's own `Setting disc in tray: k/n` lines. The game stays
> paused; `discs` / `disc` are on the start response, the status and the rows. The paused bar gains **CHANGE DISC**
> (only when `discs` > 1) with a chooser and "Disc 2 of 4". Applied to the tree, uncommitted. The client part is in the
> APK `64d02f31…` (pinned, not installed). **Next: HOME-10 C38.**
>
> **HOME-10 C38 NOT MET (2026-11-09, A, the user at the TV; `docs/memory/evidence/HOME_10_POINTERS_DISC_2026-11-09.md`):**
> - [x] CHANGE DISC on the 4-disc set, absent on a one-disc title; five changes from the paused bar, every `disc_swap`
>   `ok` true, the game paused until RESUME (B71's host side right).
> - [ ] The change back with the game carrying on: 2→4 during the intro → black, 4→1 → still black; 4→1 at disc 4's
>   title screen → black (1→2 / 1→4 during the intro carried on). END ~95 % off the screen with CHANGE DISC.
> - `64d02f31…` NOT CONFIRMED; `5f72af4b…` reinstalled. To B: the bar's width; the black screen after an unprompted
>   change (the game's reaction vs the swap's sequence).
>
> **B73 / B74 BUILT (2026-11-09, B; `docs/memory/evidence/B73_PAUSED_BAR_2026-11-09.md`, `…/B74_DISC_CHANGE_SAFE_2026-11-09.md`):**
> - **B73:** the paused bar on a set reads SAVE · LOAD · **DISC** · END and ends at 880 of the onn's 960 dp. B71's bar
>   needed 1018 dp; END is visible to about 899 on the TV. One-disc bars are untouched.
> - **B74, settled:** the HOME-10 black screens were the game's reaction to a lid cycle outside its own prompt, as on a
>   console. Beetle applies the open, the index and the close in its state at the call and latches the lid bit until
>   the game reads it. The same five-change sequence carried on twice and went black three times by the game's state.
>   **The host sequence is unchanged.**
> - **B74, built:**
>   - a set's library launch starts on **disc 1** (RetroArch's disk index record is set first), or on the disc picked
>     under Extras → "Start on disc…";
>   - CHANGE DISC warns once ("Change discs only when the game asks for the next one …" → "I understand");
>   - after a change: "Disc j of n — if the game freezes, use LOAD or END";
>   - `launched_disc` on the rows.
> - Applied to the tree, uncommitted. The client part is in the APK `85220f99…` (pinned, not installed). **Next:
>   HOME-11 C40-C43.** A real disc prompt stays untested.
>
> **HOME-11 MET (2026-11-09, A, the user at the TV; `docs/memory/evidence/HOME_11_DISC_SAFE_2026-11-09.md`):**
> - [x] **B73:** SAVE · LOAD · DISC · END all on the screen, END whole, on the 4-disc set (C40).
> - [x] **B74:** the set left on disc 4 starts on disc 1 (`PS1 start disc: 1 of 4`, RetroArch's 1/4; C41); "Start on
>   disc…" → disc 4 (4/4); the warning once, the change `ok`, no message the second time (C42).
> - [x] B70's client half on this APK (C43).
> - **`85220f99…` CONFIRMED** and pinned. A real "insert disc N" prompt stays untested.

## H1 — N64

Evaluate representative N64 emulation, controllers, saves, local rendering,
native streaming, CPU/iGPU cost, latency, and compatibility.

Question:

> Does the optimized core/alpha hardware already have enough margin for N64?

> **H1 OPENED with B59 (2026-11-08, B; `docs/memory/evidence/B59_N64_LAUNCH_2026-11-08.md`):** N64 through RetroArch
> (decided 2026-11-06), behind `PRIVYHUB_N64=1`.
> - **The pieces:** the core Mupen64Plus-Next (GLideN64, native resolution); the titles listed in place from the
>   drive's N64 folder (`N64_DIR=` in the gitignored paths file); four ports always, so hold-to-join fills P1-P4 with
>   no relaunch; the C-buttons on the right stick; RetroArch's save states and recovery as PS1's; the N64 frame metric
>   `tools/n64_frames.py`.
> - **Not live yet:** the core must be fetched (A, the user's go).
> - **Next:** A's HOME-7+N64 C21-C23 (`docs/memory/handoffs/SESSION_B_DONE_2026-11-08V.md`), then B61 for any N64
>   fix, and G-A15 on the user's word.

> **HOME-7+N64 (2026-11-08, A; `docs/memory/evidence/HOME_7_HOLD_TO_JOIN_N64_2026-11-08.md`) — the first N64 run:** the
> core fetched on the user's "go N64" (the nightly per-core zip). C21 (13 titles; four ports; two pads by the hold; "Felt
> good to play") and C22 (SAVE / LOAD, a ~16-MB state) met; **C23 not met**: the Home hold froze the game (RetroArch's
> network commands timed out) and one title's buttons were dead; the internal rate 60 fps, 16.5 internal hitch s / 10
> min. **G-A15 ADOPTED** on the user's word (`PRIVYHUB_N64=1`, the seventeenth line) with the issues open → B61.

> **HOME-8 (2026-11-09, A; `docs/memory/evidence/HOME_8_N64_FIXES_2026-11-08.md`) — queue W's N64 fixes checked:** the
> freeze reproduced unattended on the title (a save into a running core hangs RetroArch; no stream, no capture) and gone
> on the TV with B61 (the hold pauses and resumes plainly, C25); the title's jump works with B62's `face_c` remap (C24).
> 3 min of N64 with no capture: 6.6 hitch s / 10 min (a Home-return second and one link-loss second) vs PS1 0.0 — the
> bar not met by the number; no freeze (C28). Open: the first start whose stream never got ready (after a Continue load).
>
> **B61-B62 (2026-11-08, B; inside the adopted `PRIVYHUB_N64=1`) — the HOME-7 N64 fixes:**
> - **B61** (`evidence/B61_N64_HOLD_FREEZE_2026-11-08.md`):
>   - the freeze began within ~2 frames of the hold's slot-9 save sent into a **running** Mupen64Plus-Next. RetroArch
>     then spun inside the core and never answered again. Every N64 save that worked was into a paused core;
>   - a synthetic fixture ROM (headless, no title) does not hang, with or without a capture, so T6's own reproduction
>     is A's;
>   - **built:** no state save into a running N64 core (the hold's release a plain resume; the slot-0 capture paused
>     first), and a bound on the silent-port retry storm.
> - **B62** (`evidence/B62_N64_MAPPING_2026-11-08.md`):
>   - "half the buttons" = ○ and △, which do nothing in the core's own layout; the title's jump is a C-button;
>   - **built:** a verified core remap at every N64 launch (○ = C-right, △ = C-up; the right stick keeps all four), a
>     per-title `n64_layout`, and the layout on the game's details line.
> - **Next:** A's HOME-8 (`docs/memory/handoffs/SESSION_B_DONE_2026-11-08W.md`).
>
> **B65-B67 (2026-11-09, B) — after HOME-8 (every fix met):**
> - **B65** (`evidence/B65_N64_CONTINUE_LOAD_2026-11-09.md`):
>   - the first start that never got ready was 14 s of link loss right after the stream began; the onn's 15-s start
>     gate latched "Game stream isn't ready", though the link was clean afterwards;
>   - the Continue load went into a paused core (not B61's hazard);
>   - **built:** the start gate re-arms while frames flow (B67's APK), and an N64 load only into a core answering
>     `PAUSED` (inside `PRIVYHUB_N64=1`).
> - **B66** (`evidence/B66_HITCH_HOLD_SPLIT_2026-11-09.md`): UX-R3 counts a hold's resume seconds apart. **The bars
>   compare `hitch_s_bar_per_10min`.** C28's 6.6 reads bar 3.3. The hub logs a `launch_ports` row.
> - **B67** (`evidence/B67_CLIENT_STRINGS_2026-11-09.md`):
>   - the N64 layout card, "This game supports 2 players", the onn's stored count capped, the pad-row order, the
>     re-arm;
>   - APK `5f72af4b…` pinned, not installed.
> - **Next:** A's HOME-9 (`docs/memory/handoffs/SESSION_B_DONE_2026-11-09X.md`).
>
> **HOME-9 (2026-11-09, A, the user at the TV; `docs/memory/evidence/HOME_9_GC_2026-11-09.md`):**
> - [x] **B65** — C30: T6's Continue loaded in 4 ms, no skip, ready in 12 s (the onn's re-arm not exercised).
> - [x] **B66** — C32: the N64 bar 0.0 vs PS1 0.0 (HOME-8 C28's open bar answered).
> - [x] **B67** — C29 / C31 met with every property empty: **APK `5f72af4b…` CONFIRMED**, pinned. To B: the card overlaps
>   the details line.

## H2 — GameCube

> **H2 OPENED with the H2-P1 probe design (2026-11-08, B60;
> `docs/memory/architecture/H2_P1_GAMECUBE_PROBE_DESIGN_2026-11-08.md`):**
> - **The emulator:** standalone Dolphin, not the unmaintained libretro core. Fetched with the user's go: an upstream
>   AppImage if published, else Debian 13's packages extracted in user space.
> - **The titles:** in place from the drive's GameCube folder.
> - **No IPC socket:** pause by hotkey, confirmed by the CPU thread's standing time; SIGSTOP as the fallback; save
>   states by hotkey, read back by the file's mtime and B52's picture check.
> - **The run:** pre-registered pass rows as H3-P1's. A runs it unattended to the menu, then the streamed play at the
>   TV once B61 builds the launch kind.
>
> **H2-P1 RUN (2026-11-09, A, unattended; `docs/memory/evidence/H2_P1_GAMECUBE_PROBE_2026-11-09.md`):** Dolphin
> **2609b**, the upstream Linux x64 AppImage from the official download page (way (a); the user's "Yes to dolphin").
> - Both titles (T1 the smallest `.rvz`, T2 the largest) ran twice at full speed in Vulkan on RADV at 1x, with wide
>   margins: `CPU thread` max 47 %, GPU ≤ 19 %, Tctl ≤ 61.5 °C.
> - P0a-P0c, P0e (the F10 hotkey), P0f (a state in ≤ 0.21 s), P1, P3, P4 and P5 were met on every run. P2's minimum
>   was not met on T2 run 1 (50 vs 55, capture-side; Dolphin's frames were clean).
> - The shader cache took T1's boot gaps 3 → 0. No drive stall and no spin-up.
> - No PID, audio or keep-awake workaround is needed.
> - **Next: B69**, the `dolphin` launch kind (the command, the hotkeys, `GCPadNew.ini` for the four virtual pads). Then
>   the streamed play at the TV (P0d, P7) after HOME-9.
>
> **B69 BUILT (2026-11-09, B; `docs/memory/evidence/B69_GAMECUBE_LAUNCH_KIND_2026-11-09.md`):** the `dolphin` launch kind
> behind `PRIVYHUB_GAMECUBE=1`, applied to the tree uncommitted, not adopted.
> - The config written whole per launch; `GCPadNew.ini` for the four virtual pads (✕ / □ / ○ / △ = A / B / X / Y,
>   R1 = Z, L2 / R2 = L / R, the sticks, the D-pad); the F10 pause confirmed by the `CPU thread`'s clock, else SIGSTOP.
> - SAVE / LOAD by Shift+F<n> / F<n> (the file check, B52's picture check); the hold, the stall and the give-up through
>   slots 9 / 8; four native ports; the `gamecube` list in place; Dolphin's log per launch; `tools/gc_frames.py`.
> - **Next: HOME-9+GC** (one sitting): queue X's cells, the `.m3u`, then C34-C36 on the TV; G-A16 on the user's word.
>
> **HOME-9+GC (2026-11-09, A, the user at the TV) — H2 feasibility CLOSED:** `docs/memory/evidence/HOME_9_GC_2026-11-09.md`.
> GameCube plays, pauses, saves and loads from the onn with PrivyHub's buttons, as PS1: C34 (launch → picture 10.2 s,
> the four pads by name `evdev/0/PrivyHub Virtual Gamepad P1` … `P4`, the layout "All as expected"), C35 (SAVE file
> stable 0.3 s; LOAD `picture ok 0.9s`, also into a relaunched Dolphin; the Home hold's verdict ok) and C36 (bar 0.0 vs
> PS1 0.0; Dolphin's counters 60 / 60 / 60, VIs 60.11 / s) met; P0d / P7 read here. **G-A16 ADOPTED:**
> `PRIVYHUB_GAMECUBE=1` the eighteenth line (`gamecube.conf`). To B: `gc_frames.py`'s 20-fps class, B66's split on
> the dolphin kind, the readings in the record.

> **B70 / B72 BUILT (2026-11-09, B; `docs/memory/evidence/B70_POINTERS_2026-11-09.md`, `…/B72_SMALL_READINGS_2026-11-09.md`):**
> - **B70, the two pointers:** the capture gets `x11grab -draw_mouse 0` (`PRIVYHUB_CAPTURE_POINTER=1` = before). The
>   stream activity swallows the pads' touchpad and any mouse, and hides and captures the onn's pointer
>   (`debug.privyhub.pointer_hide=0` = before).
> - **B72, the readings:**
>   - the N64 card sits above the details line;
>   - `diag_read`'s `fps (min)` is clamped, and B66's split now covers the dolphin kind (C35's bar 4.5 → 0.0);
>   - `gc_frames.py` classes a segment by its own median, with 20 a class and the VIs beside (C34's 224 → 39 hitches /
>     10 min);
>   - Dolphin's SDL is kept off the virtual pads (only `evdev/0/…P1-P4`);
>   - a stall during a picture check is not re-saved;
>   - the SAVE / LOAD replies become `state_reply` rows.
> - Applied to the tree, uncommitted. **Next: HOME-10 C37 / C39.**
>
> **HOME-10 (2026-11-09, A; `docs/memory/evidence/HOME_10_POINTERS_DISC_2026-11-09.md`):**
> - [x] **B70** no pointer in N64, PS1 and GameCube (C37; the host's `-draw_mouse 0` live, the touchpad inert on
>   `64d02f31…`).
> - [x] **B72** (a) the N64 card above the details line (C39); (e) Dolphin sees only the evdev four, no `SDL/` device.
> - The client halves return with the next APK: `64d02f31…` was not confirmed (C38, §H0) and `5f72af4b…` is back.

Evaluate bounded representative titles:

- native/default rendering first;
- modest upscale only after baseline;
- CPU/iGPU pressure;
- stream/encoder interaction;
- latency/stability;
- thermals;
- compatibility outliers.

## H3 — PS2

Evaluate representative easy/moderate/heavy titles:

- CPU thread pressure;
- iGPU pressure;
- hardware renderer;
- native/default resolution first;
- streaming overhead;
- game-specific compatibility;
- sustained thermal behavior.

User-supplied PS2 BIOS should enter only through the G0 import boundary.

> **H3-P1 (2026-11-07, designed in B48):** `docs/memory/architecture/H3_P1_PS2_PROBE_DESIGN_2026-11-07.md` — the
> feasibility probe with standalone PCSX2. BIOS and one or two games are on the movies drive at the user's folders
> (placeholders `<MOVIES_DRIVE>/PrivyHub/ps2/bios/` and `<MOVIES_DRIVE>/PrivyHub/ps2/games/`), and memory cards / saves
> are on the hub disk. **The line above is DEFERRED by the user's decision** ("PS2 setup first before user control
> import … see if these things work first"): for H3-P1 the BIOS is read in place on the drive, and H0's import later
> moves the files, when the boundary applies. The metrics and pass rows P0-P7 are pre-registered there. The run is A's,
> unattended then attended, and PCSX2 is fetched only with the user's go. The stream over PCSX2 is B49 (the launch,
> pause and keep-awake need code).
>
> **H3-P1 run (2026-11-07 / 08, `docs/memory/evidence/H3_P1_PS2_PROBE_2026-11-07.md`):** both titles at full speed in
> hardware Vulkan at 1x with wide margins. The capture and audio carry over by PID. P6 was not run: the user's pads are
> always on the onn, so the play test is streamed.
>
> **B49 (2026-11-08, `docs/memory/evidence/B49_PS2_LAUNCH_KIND_2026-11-08.md`):** the `pcsx2` launch kind behind
> `PRIVYHUB_PS2=1`. It covers the `ps2` system on the onn's list, the launch / pause / resume / exit, the pads (SDL,
> DualShock 2), the multitap at launch, the hub-side BIOS copy and saves, and the save-state behaviours off for PS2. No
> client change. Next: A's **H3-P2**, the streamed session on the TV through the onn with the user's pads, beside a PS1
> session (`docs/memory/handoffs/SESSION_B_DONE_2026-11-08P.md`).
>
> **B50 (2026-11-08, `docs/memory/evidence/B50_PS2_FIXES_2026-11-08.md`):** H3-P2's PS2 defects fixed inside
> `PRIVYHUB_PS2=1` — the audio wait reviewed (kept), formatted memory cards, a tear-free present, the SDL3 face names, the
> keeper's PS2 label, and the P2 capture window. Next: A's **HOME-4+**, one sitting at the TV (the chooser APK
> `cfe0211c…`, then PS2 two-player and a save). **G-A14** (`PRIVYHUB_PS2=1` as the sixteenth line) waits on the user's
> "PS2 always on" (`docs/memory/handoffs/SESSION_B_DONE_2026-11-08Q.md`).
>
> **HOME-4+ / B51 (2026-11-08):** the PS2 two-player cell met. The user saves only with PrivyHub's SAVE button, which
> answered B49's refusal for PS2, so **PS2 stays bench-only until SAVE / LOAD work for it as for PS1.** B51
> (`docs/memory/evidence/B51_PS2_SAVESTATES_PINE_2026-11-08.md`) sends them through PCSX2's PINE (0x09 / 0x0A) with the
> PS1 answers and index. Next: A's **HOME-5** (C12': SAVE, Stop, relaunch, LOAD on the TV), then **G-A14** if met
> (`docs/memory/handoffs/SESSION_B_DONE_2026-11-08R.md`).

> **HOME-5 (2026-11-08, A, the user at the TV):** `docs/memory/evidence/HOME_5_PS2_SAVE_2026-11-08.md`. PS2 SAVE
> with PrivyHub's button works like PS1 (C12'a, the write 0.5 s; C12'b the list; C12'd the files); **LOAD not met**
> (C12'c: the PINE load answers OK, then PCSX2's guest faults — `TLB Miss` — and the picture is black). **G-A14 not
> adopted;** H3 feasibility stays OPEN. The user's bench flag `b49-ps2.conf` stays on (PS2 playable, the load to B).

> **B55 (2026-11-08, B; `docs/memory/evidence/B55_PS2_RECOVERY_STATES_2026-11-08.md`):** the PS2 hold / stall through
> PINE states (the user's "Yes"), inside `PRIVYHUB_PS2=1`.
> - **Live:**
>   - the slot-9 save (PCSX2 slot 9, at a silence or the client's stall);
>   - its load at the hold's return and the stall resume. The load (≤ 0.31 s measured) blocks; B52's picture check runs
>     after the resume. That keeps B16's ≤ 1.0-s return; check-then-resume would be 1.45 s;
>   - the link give-up save (slot 8), with the recovery prompt's Resume / Copy / Discard.
> - **Off:** the rewind (PCSX2 has none).
> - A failed picture is the PS1-shaped `rewind_failed` row.
> - **Next:** A's HOME-7 C18 (Home, count to 2, back).

> **B57 (2026-11-08, B; `docs/memory/evidence/B57_PS2_RELAUNCH_STATE_2026-11-08.md`):** B54's multitap relaunch on PS2
> through PINE's **slot 7** (beside B55's 9 and 8), inside `PRIVYHUB_PS2=1`: save with B52's file-complete check →
> SIGTERM → the launch with `MultitapPort1` per the count → the hold to the ELF → load → B52's picture check →
> `state: loaded`; a failed step → the title restarts without the state (`state: restarted` and the reason), never a
> dead session. Expected ~9.5-13 s against B54's 15 s (the boot dominates). **Next:** A's HOME-7 C20 (a third pad in a
> PS2 game).

> **HOME-6 (2026-11-08, A, the user at the TV) — H3 feasibility CLOSED:** `docs/memory/evidence/HOME_6_PS2_LOAD_2026-11-08.md`.
> After B52 (MTVU off, the load after the boot, the picture check) PS2 plays, pauses, saves and loads from the onn with
> PrivyHub's buttons, as PS1: C12'' (SAVE 0.5 s, Stop, relaunch, LOAD `picture ok 0.9s`, 0 TLB Miss) and C14 met.
> **G-A14 ADOPTED:** `PRIVYHUB_PS2=1` the sixteenth line (`ps2.conf`). The CPU with MTVU off: EE mean 42 % / max 49 %
> of a core (T1). Still open: the hold / stall through PINE states (the user's question), the drive read-ahead, a heavy
> title's long play.
>
> **B52 / B53 (2026-11-08, `docs/memory/evidence/B52_PS2_LOAD_2026-11-08.md`, `…/B53_PCSX2_LOG_PER_LAUNCH_2026-11-08.md`):**
> - **B52, the load:** MTVU off; a load held until the game's ELF is up; "confirmed" = the window's picture moving with
>   PINE running and no `TLB Miss`, else PS1's error with the game paused.
> - **B53:** PCSX2's log per launch (`-logfile`), 30 days, copied by the keeper and counted per session by `diag_read`.
> - **Next:** A's **HOME-6** (a new save, Stop, relaunch, LOAD; the in-game LOAD), then **G-A14** if both are met
>   (`docs/memory/handoffs/SESSION_B_DONE_2026-11-08S.md`).

> **H3-P1 RUN (2026-11-07 / 08, A):** `docs/memory/evidence/H3_P1_PS2_PROBE_2026-11-07.md`. PCSX2 v2.8.2 (the
> user's "Yes"), Vulkan on RADV at 1x: T1 (light) and T2 (heavy, menu only) at full speed — P0a-P0c, P1, P3, P4 met;
> GPU median 17 / 23 %, Tctl max 56 / 62.5 °C. Not met as measured: P2's minimums (black seconds; the 59.94-Hz beat)
> and T1's P5 (one 552-ms drive second). **P6 not run** (the design's hub-local pads do not match how the user plays:
> the pads are on the onn over Bluetooth); it is folded into B49's streamed run (P7). B49: the PCSX2 launch kind, the
> SDL map of the virtual pads, pause / exit, the NVRAM write; not the PID / audio workarounds or the keep-awake.

> **H3-P2 RUN (2026-11-08, A, the user at the TV):** `docs/memory/evidence/H3_P2_PS2_STREAMED_2026-11-08.md`. PS2
> streamed to the onn for the first time (`PRIVYHUB_PS2=1` in a bench drop-in, removed after). The first launch failed
> (PCSX2 frozen before its audio stream; no release); A's change makes the launch wait for the PID's sink-input
> (uncommitted, to B49b). Then T1 and T2 launched in 6-9 s, paused / resumed in < 0.2 s, played with hitch 0.0 / 6.2 per
> 10 min ("It felt really good to play"). Open: P7f, one 643-ms drive read in T2, player 2 not shown, the save, the
> tears. The user's questions: PS2 as the sixteenth line; PS2 save states later.

> **HOME-4+ (2026-11-08, A, the user at the TV):** `docs/memory/evidence/HOME_4_PLUS_2026-11-08.md`. Queue O's APK
> `cfe0211c…` CONFIRMED (the chooser C7 / C9 / C8 and the movie retry C10 met with every property empty; the pin moved).
> PS2: **C11 met** (both pads driving players 1 and 2 in T1, no tearing noticed, B50's hub lines met); **C12 not met** —
> not run: PrivyHub's SAVE button answers 503 for PS2 (B49's design) and the user asked for PS2 saving to work like
> PS1's, so PS2 save states (PINE) move up from "later". **G-A14 not adopted:** PS2 stays bench-only, fifteen lines.

## H4 — Extended-emulation tiers

Possible evidence-driven outcome:

```text
CORE
  NES / SNES / Genesis / PS1

EXTENDED
  + N64

ENHANCED
  + selected GameCube / PS2
```

The actual boundaries come from runtime evidence.

> **For the user's decision (2026-11-09, B): what "selected PS2 / GameCube" means now.** Both run at full speed on
> their probe titles (H2-P1: both GameCube titles; H3-P1: PS2 T1 light, T2 heavy menu only). Both are adopted
> (G-A14, G-A16) and play, pause, save and load from the onn like PS1, with stream hitch bars at PS1's (0.0). So
> "selected" can no longer mean "the few that run"; four readings are open:
> - (a) **every title on the drive is offered** (today's listing), and "selected" is dropped: ENHANCED = PS2 + GameCube;
> - (b) **"selected" = titles read at the TV**: each title is played once from the onn and kept or hidden by the user,
>   with a per-title tag;
> - (c) **"selected" = a measured bar**: a title is listed only after its own hub probe (full speed, the hitch bar,
>   the drive's reads) — the P-runs per title, heavier work;
> - (d) **"selected" = PS2 heavy titles held back** (H3's T2 is unread in long play, the drive read-ahead open) while
>   GameCube is offered whole.
>
> B's suggestion: (a), with (d)'s caveat written beside PS2 until a heavy title's long play is read. The user's word
> decides.
>
> **The user's answer (HOME-10, 2026-11-09): "Keep all games"** — reading (a): every title on the drive is offered,
> "selected" dropped; ENHANCED = PS2 + GameCube.
>
> **Recorded as the H4 decision (2026-11-09, B, queue AA; the user's "Keep all games"):**
>
> ```text
> CORE      NES / SNES / Genesis / PS1
> EXTENDED  + N64
> ENHANCED  + PS2 + GameCube — every title on the drive offered ("selected" dropped)
> ```
>
> **The open caveat, written beside PS2:** a heavy PS2 title's long play is unread (H3's T2 was read at its menu only).
> The drive read-ahead stays unbuilt, because no stutter in play has been put down to the drive (PS2-R1). It is a
> caveat on a claim, not a hidden title: every title stays listed.

**H6 parity matrix (B75, 2026-11-09, design; waits for the user's ranking):** `docs/memory/architecture/H6_PARITY_MATRIX_2026-11-09.md`.

## H5 — Extended-emulation checkpoint

Acceptance:

- content import pipeline validated;
- no project-supplied ROM/ISO/BIOS requirement;
- N64 characterized;
- GameCube characterized;
- PS2 characterized;
- incremental resource costs compared with Phase F;
- local validation is followed by regression over the established Phase G remote contract where representative hardware is available;
- compatibility claims limited to tested evidence;
- base Core hardware remains independent unless evidence strongly justifies a
  change;
- clean checkpoint/push.

> **CLOSED (2026-11-09, the user's "Close H" at HOME-11; `docs/memory/evidence/H5_CHECKPOINT_2026-11-09.md`).** Each
> acceptance line is read from its own record there, with what stays open. The clean checkpoint / push is the user's
> commit.

## H6 — Feature parity across systems

**Status: OPEN (2026-11-09) — the first parity queue built (queue AC, B76-B81), waiting for A's ART-1 and HOME-12.**

**The matrix (B75):** `docs/memory/architecture/H6_PARITY_MATRIX_2026-11-09.md` — every per-game feature PS1 / SNES
have on the onn, checked against N64 (RetroArch), PS2 (PCSX2 2.8.2) and GameCube (Dolphin 2609b): 23 rows; N64 13
present / 6 missing / 4 impossible, PS2 13 / 9 / 1, GameCube 12 / 9 / 2.

**The user's answers (2026-11-09), gap by gap:**

| Gap | The answer | Where it went |
| --- | --- | --- |
| G1 art + details for N64 / PS2 / GameCube from RetroArch's library, as PS1's | **yes** | B76 |
| G2 PS2 / GameCube use the same Input Profiles | **yes** (the same profiles) | B77 (N64 confirmed by a test) |
| G3a N64 cheats from RetroArch's database | **yes** | B78 |
| G3b GameCube cheats | **Dolphin's built-in codes only** (no download) | B79 |
| G3c the PS2 `.pnach` drop-in; the user's own `.cht` on PS1 / SNES | "Maybe, I'll have to find them" → **the mechanism built; the files are the user's, later** | B81, `docs/CHEATS.md` |
| G5 PS2 widescreen per game | **yes** (with no-interlacing and 60 fps where the bundle has them) | B80 |
| G5 Mods on N64 / GameCube | **skipped** | deferred |
| G6 two-disc titles | **yes on PS2**; GameCube **deferred** ("I have more which might") | PS2 designed only: `docs/memory/architecture/H6_PS2_DISC_CHANGE_DESIGN_2026-11-09.md` |
| G7 "NEW" | "Sure, not sure what that means" → **not built** while imports are deferred (it marks newly imported titles; nothing is imported) | deferred |

**The order (B's, kept):** artwork → controls → cheats → widescreen → the drop-ins; then the PS2 disc change.

**Queue AC (2026-11-09; built, applied to the tree uncommitted, nothing adopted; APK `de6682dbaf00237c2f6477b68df4fa00e320c0a403ccb2d28863344dee86de28` NOT installed):**

| Item | What | Knob (absent / `0` = today) | Record |
| --- | --- | --- | --- |
| **B76** | N64 / PS2 / GameCube in the hub's fetcher (RetroArch's system names; matched by the file name; the details as PS1's; the cache per system); a dry run (counts per system, the misses as labels, nothing per title) | `PRIVYHUB_ART_SYSTEMS=1` (opt-in) | `evidence/B76_ART_THREE_SYSTEMS_2026-11-09.md` |
| **B77** | the assigned Input Profile onto PCSX2's DualShock 2 bindings and Dolphin's GameCube pad (B69's map = the identity); the Default profile = today's files | `PRIVYHUB_PROFILES_EXT=0` | `evidence/B77_PROFILES_PS2_GC_2026-11-09.md` |
| **B78** | N64 in the cheat tool and the launch (Mupen64Plus-Next), the rest PS1's | inside `PRIVYHUB_N64=1`; `PRIVYHUB_N64_CHEATS=0` | `evidence/B78_N64_CHEATS_2026-11-09.md` |
| **B79** | a GameCube title's disc id → Dolphin's bundled code names in Extras → Cheats; the ticked ones written to the user dir per launch; `GC cheats: n enabled` | inside `PRIVYHUB_GAMECUBE=1`; `PRIVYHUB_GC_CHEATS=0` | `evidence/B79_GC_CHEATS_2026-11-09.md` |
| **B80** | PCSX2's bundled widescreen / no-interlacing / 60-fps patches per PS2 title (Extras → "Patches…", remembered on the hub, the game's settings file per launch); `PS2 patches: …` | inside `PRIVYHUB_PS2=1`; `PRIVYHUB_PS2_PATCHES=0`; client `debug.privyhub.ps2_patches=0` | `evidence/B80_PS2_PATCHES_2026-11-09.md` |
| **B81** | the drop-in folders: PS2 `.pnach` per serial (or the user's folder), the user's `.cht` on PS1 / SNES; `docs/CHEATS.md` | `PRIVYHUB_CHEAT_DROPINS=0` | `evidence/B81_CHEAT_DROPINS_2026-11-09.md` |
| design | the PS2 disc change without PCSX2's GUI: a relaunch on the next disc, the memory card carrying the game (size M) | — | `architecture/H6_PS2_DISC_CHANGE_DESIGN_2026-11-09.md` |

**Next (A):** ART-1 (unattended: the dry run, then the art fetch and the N64 cheat fetch on the user's word), then
HOME-12 at the TV (C44-C48), sketched in `docs/memory/handoffs/SESSION_B_DONE_2026-11-09AC.md`.

**ART-1 (2026-11-10, SKIPPED after stage 1 on the user's "Skip"):** the companion restarted with queue AC, clean; the
B76 dry run saw PS1 66 / 72 and SNES 44 / 44, **N64 / PS2 / GameCube not seen** — the fetcher's scan skips
`GamesPlugin.__init__` (the N64 cheat tool shares it); B76's and B78's fetch not run. **Next (B):** fix the scan, tested
through the real scan path; then ART-1 again, then HOME-12 (`docs/memory/evidence/ART_1_2026-11-10.md`).

**Queue AD (2026-11-10; built, applied to the tree uncommitted, nothing adopted, no APK):** **B82** — the tools'
scan sees every system the hub lists (`GamesPlugin.listed_systems()`, shared with the constructor; the three system
flags as the hub reads them), the tools no longer build the companion's plugins (HEAD's ran the startup reconcile in
every tool run), the dry run lists every system with its folder / list state (with `PRIVYHUB_ART_SYSTEMS=1`), the cheat
tool counts systems without a list as not offered (`evidence/B82_SCAN_ALL_SYSTEMS_2026-11-10.md`). **B83** — the
real-entry-point audit of B76-B81: one test per item through the CLI / the plugin as the companion builds it / the
launch; broken on the real path at HEAD only B76 and B78's tool part (the scan, fixed by B82)
(`evidence/B83_REAL_ENTRY_AUDIT_2026-11-10.md`). **Next (A):** ART-1 again from stage 1 (the restart loads B82; the
dry run must show seven systems — N64 13, PS2 115, GameCube 27 — before the user's "fetch"), then HOME-12
(`docs/memory/handoffs/SESSION_B_DONE_2026-11-10AD.md`).

**ART-1R (2026-11-10, ART-1 again after queue AD, fetched on the user's "fetch"):** B76's fetch run — the dry run
listed seven systems; art N64 13 / 13, PS2 100 / 115 (10 ambiguous, 5 no picture), GameCube 24 / 27 (1 no match,
2 no picture); details full on N64, PS2 / GameCube the picture and name only (RetroArch has no year / genre / players
lists for them). B78's fetch run — N64 cheats for 12 of 13 titles (one list rejected by the bound check). The records
and `box_art_available` survive a companion start without `PRIVYHUB_ART_SYSTEMS` (no drop-in). **Next (A):** HOME-12
at the TV — APK `de6682db…`, C44-C48 (`docs/memory/evidence/ART_1R_2026-11-10.md`).

**HOME-12 (2026-11-10, the first parity queue checked at the TV; APK `de6682db…` NOT CONFIRMED, `85220f99…` back
on):** [x] B76 art on N64 / PS2 / GameCube, details on N64 (C44 met); [x] B77 Input Profiles on PS2 / GameCube (C45
met); [x] B81's drop-in folders (present, empty); [ ] B78 N64 cheats — C46 stopped by the user at the cheat list
("we need to fix this bloat first"); [ ] B79 GameCube cheats (C47) and [ ] B80 PS2 widescreen (C48, the APK's own
cell) not run. **Next (B):** the cheat picker's Launch button reachable without walking the list; the list cleaned
for the TV (repeats folded, cheat-cartridge enabler / activator codes hidden, "Player 1" spelled out); a controller
picture of the current mapping in the profile editor; then a new APK and C46-C48 again
(`docs/memory/evidence/HOME_12_PARITY_2026-11-10.md`). **What stays open in H6:** PS2 / GameCube details (year /
genre / players) absent from RetroArch's database — a second source; the art misses (PS2 15, GameCube 3); one N64
cheat list rejected by the bound check; the PS2 disc change designed, not built; Mods and GameCube discs deferred;
the user's own cheat files (the folders ready, `docs/CHEATS.md`).

**Queue AE (2026-11-10; HOME-12's three requirements; built, applied to the tree uncommitted, nothing adopted):**
**B84** the cheat picker as PrivyHub's own screen — Launch / Cancel fixed at the top (Left from any row; Start on a pad),
a filter, sections (General, Player 1-4, Other, Your files) collapsed with counts, paging by a screen
(`evidence/B84_CHEAT_PICKER_2026-11-10.md`); **B85** every system's cheat list cleaned on the hub — lone cartridge
triggers hidden, "must be on" codes applied with any pick, "Player 1", parts folded, repeats as variants, heading rows
read (8 N64 + 1 SNES lists that failed now list) (`evidence/B85_CHEAT_LIST_CLEAN_2026-11-10.md`); **B86** the mapping
editor's controller picture and one set of letters ("Bottom (✕) → B") (`evidence/B86_MAPPING_PICTURE_2026-11-10.md`).
APK `c801caab…` pinned, NOT installed. **Next (A):** HOME-12 resumed — C49 the picker, C46 / C47 cheats seen, C48 PS2
widescreen, C50 the picture (`docs/memory/handoffs/SESSION_B_DONE_2026-11-10AE.md`).

**HOME-12R (2026-11-10, HOME-12 resumed at the TV; APK `c801caab…` NOT CONFIRMED, `85220f99…` back on):** [x] B84
the cheat picker (C49, its first real run); [x] B85 the cleaned lists (N64's sections; a PS1 cheat through the picker);
[x] B79 GameCube cheats (C47); [x] B86 the mapping picture (C50, "Much clearer"; "a big poorly drawn controller");
[ ] B78 N64 cheats — the launch fails on the hub (RetroArch has not loaded the cheat file when the hub toggles; C46 not
run); [ ] B80 PS2 widescreen — the onn's Save is a POST the hub takes only as GET (C48). **Next (B):** the N64 cheat
launch's wait; `ps2-patches` on the real HTTP route; the picture smaller and better drawn; then a new APK and C46 /
C48 again (`docs/memory/evidence/HOME_12R_PARITY_2026-11-10.md`). **What stays open in H6:** as HOME-12's line above
(PS2 / GameCube details, the art misses, the rejected N64 list, the PS2 disc change, Mods and GameCube discs, the
user's cheat files).

**Queue AF (2026-11-10; HOME-12R's findings; built, applied to the tree uncommitted, nothing adopted):** **B87** the
N64 cheat launch — RetroArch's own cheat-file name (one more dot-suffix stripped; titles with a dot inside their name
never got cheats, any RetroArch system) and a wait for RetroArch's evidence before any cheat command
(`evidence/B87_N64_CHEAT_LAUNCH_2026-11-10.md`); **B88** `ps2-patches` on the onn's POST and the client ↔ hub contract
test — all 46 client calls through the hub's real HTTP server (`evidence/B88_PS2_PATCHES_ROUTE_AND_CONTRACT_2026-11-10.md`);
**B89** the mapping picture redrawn, at most a fifth of the screen (`evidence/B89_MAPPING_PICTURE_REDRAWN_2026-11-10.md`).
APK `3f21e2c6…` pinned, NOT installed. **Next (A):** HOME-12's third sitting — (a) the APK's cells C51 / C52 / C53,
(b) the hub's C46 (`docs/memory/handoffs/SESSION_B_DONE_2026-11-10AF.md`).

**HOME-12T (2026-11-10, HOME-12's third sitting; APK `3f21e2c6…` NOT CONFIRMED, `85220f99…` back on):** the first
parity queue's boxes as they stand — [x] B76 art / details (C44); [x] B77 Input Profiles (C45); [x] B81 drop-in folders;
[x] B79 GameCube cheats (C47, HOME-12R); [x] B84 the picker and [x] B85 the cleaned lists (C51, a PS1 cheat again);
[x] B80 PS2 widescreen / B88 the POST route (C52: saved, read back, "It's widescreen"); [ ] B86 / B89 the mapping
picture — the drawing met, **the size not** ("hard to read unless up close", C53); [ ] B78 / B87 N64 cheats — the
cheat file now loads, but the launch takes ~107 s walking T81's 677-entry list and the onn gives up at 60 s (C46). The
client-side boxes (B80's screen, B84, B86 / B89) are met at the TV but ship only when an APK is CONFIRMED. **Next (B):**
the N64 cheat selection without walking the list (under 60 s on T81, and no game left running when the onn hangs up);
the picture larger, readable from the couch; then a new APK and C46 / C53 again
(`docs/memory/evidence/HOME_12T_PARITY_2026-11-10.md`). **What stays open in H6:** PS2 / GameCube details (a second
source) and the art misses (PS2 15, GameCube 3); the rejected N64 list; the PS2 disc change (designed); Mods and
GameCube discs (deferred); the user's own cheat files (the folders ready).

**Queue AG (2026-11-11; HOME-12T's two findings; built, applied to the tree uncommitted, nothing adopted):** **B90**
the cheat launch without walking the list — only the session's cheats staged, enabled, applied by RetroArch at load and
verified in a handful of pulses (≤ 1.13 s on 2,092-entry fixtures, three cores), SNES cheats staged where snes9x reads
them, and no game left running when the onn hangs up (`evidence/B90_CHEAT_STAGED_ENABLED_2026-11-11.md`); **B91** the
mapping picture beside the rows, its labels at the rows' text size (`evidence/B91_MAPPING_PICTURE_BESIDE_ROWS_2026-11-11.md`).
APK `218d9a82…` pinned, NOT installed. **Next (A):** HOME-12's fourth sitting — (a) the APK's cells C54 / C55 / C56,
(b) the hub's C46 with the launch's seconds (`docs/memory/handoffs/SESSION_B_DONE_2026-11-11AG.md`).

**HOME-12U (2026-11-11, HOME-12's fourth sitting; APK `218d9a82…` CONFIRMED, the pin moved):** the first parity
queue's boxes as they stand — [x] B76 art / details (C44); [x] B77 Input Profiles (C45); [x] B81 drop-in folders;
[x] B79 GameCube cheats (C47); [x] B84 the picker and [x] B85 the cleaned lists (C54); [x] B80 PS2 widescreen / B88 the
POST route (C52, C55); [x] B86 / B89 / B91 the mapping picture (C56, readable; the list's yellow still to do);
[x] B78 / B87 / B90 N64 cheats (C46: ~2 s, the effect seen); [ ] B90's SNES cheats — staged and loaded, the effect not
seen (C57). The client boxes now ship on the CONFIRMED app. **Next (B):** the changed rows yellow in the mapping list
(the user's requirement); the SNES cheat's effect settled on the bench (the code's form vs the core); then a new APK
and those two cells. **What stays open in H6:** the PS2 disc change (designed); a second source for PS2 / GameCube
details and the art misses (PS2 15, GameCube 3); the rejected N64 list; Mods and GameCube discs (deferred); the user's
own cheat files (the folders ready) (`docs/memory/evidence/HOME_12U_PARITY_2026-11-11.md`).

**Queue AH (2026-11-11; H6's last quick fixes, the user: "H6 only has a few quick fixes so let's do that then into
h7"):** **B92** the mapping list's changed rows yellow, as on the picture (APK `ca53df0d…` pinned, NOT installed); the
SNES cheat's miss settled as not the hub's (every SNES code form applies on the bench); the `GET active-cheats` 400s were
A's watcher. **Next (A):** HOME-12V, a short check — C58 the list's yellow (the APK), C59 an SNES cheat from the matching
list (the hub) (`docs/memory/handoffs/SESSION_B_DONE_2026-11-11AH.md`). Then H7's hub side.

**HOME-12V (2026-11-11, a short check; APK `ca53df0d…` CONFIRMED, the pin moved):** [x] B92 the changed rows yellow
in the mapping list (C58); [x] B90's SNES cheats (C59, a RAM code from the matching list). **The first parity queue's
boxes are all met** (B76-B81, B84-B92). **What stays open in H6:** the PS2 disc change (designed); a second source for
PS2 / GameCube details and the art misses (PS2 15, GameCube 3); the rejected N64 list; the user's own cheat files (the
folders ready); `activation_verified` reading RetroArch's flag, not the core's; Mods and GameCube discs (deferred)
(`docs/memory/evidence/HOME_12V_PARITY_2026-11-11.md`).

**Deferred:** Mods on N64 / GameCube; GameCube two-disc titles; "NEW"; the PS2 disc change's build (designed).

**Not parity gaps (no system has them):** play time, fast-forward / slow motion, screenshots, a rewind button,
per-game core options / AV settings.

**B75's status line (superseded by the above, kept):**

**Status: OPEN (2026-11-09), waiting for the user's ranking.** The matrix is B75's:
`docs/memory/architecture/H6_PARITY_MATRIX_2026-11-09.md` (artwork, controls, cheats and the other gaps per system).
The user ranks the gaps; the first ranked item is the next parity work.

## H7 — PrivyHub-native games; first: PrivyParty

**Status: OPEN — the hub side begun on the user's word 2026-11-11** (B93's proof tool; the first real state made at
HOME-12V, a 2-player PS1 title; the winner's memory addresses still to find). Before that: PLANNED (2026-11-10) — the
last item of Phase H. No work until the user says so ("I might just do it
next"). Adopted into the roadmap on the user's "Adopt" (2026-11-10); the wording was shown to the user first.

**PC-side preparation started on the user's word (2026-11-10), in a separate repo; the hub side not started.** The PrivyHub repo and the hub's Code sessions are not touched by the PC work; the hub pulls the game repo only when H7's hub side starts.

**The hub side begun (2026-11-11, the user: "H6 only has a few quick fixes so let's do that then into h7"):**
RetroArch's read-memory command answered on every core in use (B90 / B92 benches); **B93** `tools/h7_minigame_proof.py`
— the first step as a tool (load a state → run a fixed time → read memory → the winner), met on a synthetic SNES ROM
(3 / 3 each way; `evidence/B93_H7_MINIGAME_PROOF_2026-11-11.md`). **Waits for the user:** which SNES game for the real
proof, its state made at the TV, its score addresses; Godot on the hub and the game repo (fetches, on the user's word).

**HOME-12V (2026-11-11, on the user's word at the TV):** the first real state made — **a PS1 title, the user's pick
(not SNES)**, VS mode, 2 players: a "begin" state just before a fight and an "end" state after it; **player 1 won**.
The user's plan: that title is **the 2-player proof**, a second PS1 title the **4-player proof**. **What the real proof
still lacks:** the memory address(es) that decide the winner (rounds / health per player) — a search between the begin
and end states, to be designed; then the tool from the begin state, 3 runs, the winner player 1. Then the two saves
erased (the user's request). (`docs/memory/evidence/HOME_12V_PARITY_2026-11-11.md` §"The optional H7 step".)

**Design notes:** `docs/memory/architecture/H7_PRIVYPARTY_DESIGN_NOTES_2026-11-10.md` — the art direction (photo textures on low-polygon models, a fixed camera, gibberish speech with subtitles), one template body with proportion numbers, one shared animation set, the licensing rule and the emulator audit it needs, the PC / hub / drive workflow, what goes ahead on the PC and what waits, the open measurements. **The PC side's kickoff brief:** `docs/memory/handoffs/PRIVYPARTY_PC_KICKOFF_BRIEF_2026-11-10.md`. Real player photos never go into git.

**The idea (the user's):** new games made for PrivyHub at roughly PS2-era host demand. The first is **PrivyParty**,
a Mario Party-like board game whose mini games are selected emulator games plus PrivyHub's own.

**Two pieces:**
- **H7a, the PrivyParty board (Godot):** a native game, launched and captured as PCSX2 and Dolphin are (the started
  process's window and audio; the hub's four virtual pads). The code is a new launch kind.
- **H7b, emulated mini games:** a mini game = a game the house has + a save state + a win rule read from game memory.
  The board loads the state, runs it for a fixed time, reads the memory and names the winner.

**Decided (the user, 2026-11-10):**
- **Engine:** Godot on the hub, streamed as PCSX2 and Dolphin are. A short probe comes first (the virtual pads, pause
  and exit from the onn, host cost), as PS2 and GameCube had.
- **Mini games from every system:** SNES, N64, PS1, PS2 and GameCube. Built in that order: SNES and N64 first (the
  proof is on SNES; N64 gives four players), then PS1, then PS2 and GameCube as far as their switch time (~10-12 s)
  and memory reads allow. GameCube has no control socket, so a GameCube mini game depends on finding a way to read its
  memory.
- **Audience:** the user's house only in the first version. Mini games are made against the user's own library. Other
  houses are a later step.

**Known from this project's records:**
- Switching takes seconds (PS1 relaunch ~4-6 s, HOME-7 C17; PS2 ~12 s, HOME-7 C20; GameCube first picture ~10 s,
  HOME-9 C34), so a transition screen is needed.
- No state may be sent into a running N64 core (B61).
- The PS1 multitap works only on titles that support it (B63); the SNES multitap has never been run on this hub.
- PCSX2 has a control socket (PINE); Dolphin has none, so memory reads there are unproven.
- The capture, the audio and the pads are emulator-agnostic (H3-P1's and H2-P1's parts tables; B49, B69).

**To verify before any design (not checked):** RetroArch's read-memory command on the cores in use; Godot's fit on the
hub (the virtual pads, pause and exit from the onn, host cost); the memory addresses per mini game.

**First step when started (a proof; no board, no graphics):** one SNES game, one save state, one memory-read win rule,
driven by a script: load state → run a fixed time → read memory → print the winner. Met when the script names the
right winner from memory values, repeatably. Nothing perceptual is a gate.
*(Superseded 2026-11-11 by the statement below — queue AI, B95: the tool runs headless with no pads, so a fight is not
replayed from a state; the line above is kept as written.)*

**The proof's statement (B95, 2026-11-11):** Met on a real game when, read as they stand, the 'end' state names the
player the TV showed, the 'begin' state names no winner, and — where the user has made one — an 'end' state won by
another player names that player; the same on 3 loads each. The fixed run with real players is tested later, on the
stream.

**The hub side's steps so far (2026-11-11):** **B93** `tools/h7_minigame_proof.py` (load a state → run → read memory →
the winner; proved on a synthetic SNES ROM); **the first real states** (HOME-12V: T88, a 2-player PS1 fight — a "begin"
state and an "end" state, player 1 won; a second PS1 title named for the 4-player proof); **B94**
`tools/h7_rule_search.py` — from labelled states, the candidate win rules (a per-player counter, a per-player level that
empties, a single winner field), "decided" only when a template leaves exactly one (`evidence/B94_H7_RULE_SEARCH_2026-11-11.md`);
**B95** the tool reads a state as it stands (`--as-is`, no frame run), names "no winner yet", repeats loads and reports
the agreement (`evidence/B95_H7_STATE_AS_IS_2026-11-11.md`). **Waits:** the real search and proof on T88's states (A's
H7-P1, unattended; `docs/memory/handoffs/SESSION_B_DONE_2026-11-11AI.md`); the 4-player title; Godot's probe and the game
repo — both a fetch, on the user's word.

**H7-P1 (2026-11-11, the first real search, unattended):** T88's three states (begin, end P1, end P2) read headless —
the load matched the hub; B94's search **not decided** (a 8,520 / b 3,084 / c 163,475; it would split on a second "end"
won by P1) → **the first real proof: not decided**; no proof runs; the user's three saves kept (nothing erased).
**Waits:** the user's one more TV save (the "begin" slot loaded, player 1 wins, saved to an empty slot) or a B tie-break
among identical-looking candidates, then H7-P1 again; then the same read at the end of a fight played on the stream; the
4-player title; a stricter single-field template; N64's search; Godot's probe and the game repo — both a fetch, on the
user's word (`docs/memory/evidence/H7_P1_2026-11-11.md`).

**The first real search's result, and "decided" redefined (queue AJ, 2026-11-11):** on a real game thousands of
address pairs fit three states (H7-P1), so "exactly one candidate" can never be met. **B96:** candidates that are one
place in memory read several ways are one family; a rule must name the winner in states it never saw (each "end" held
out in turn); **"decided" = "strong" evidence only** — two "end" states per winner, two winners or more, a family passing
every fold, the top one by the stated order the answer; "weak" names the states that would make it strong. **B97:** the
game's own cheat list gives hints — the RAM addresses its per-player codes write (`tools/h7_cheat_hints.py`; 23 of 116
cached PS1 lists, none of the SNES lists) — ranked first and tested directly, never a verdict on their own; a level
template whose loser need not be 0 (a fight stopped by the clock). On fixtures: three states "weak", five "strong" and
the planted rule. **Next:** A's H7-P2 (unattended) on T88's states with the hints — "weak" at best with today's three
states; the user's two further "end" saves make "strong" possible; then the proof and, on the user's word, the erase.
(`evidence/B96_H7_HELD_OUT_AND_FAMILIES_2026-11-11.md`, `evidence/B97_H7_CHEAT_HINTS_AND_LEVEL_2026-11-11.md`)

**H7-P2 (2026-11-11, unattended):** the user's three T88 saves held as checked copies off their slots; the search with
folds and the cheat-list hints on three states — **"weak", not decided** (each winner seen once); **the game's cheat list
points at one per-player level** that reads equal before the fight and the winner's higher at each end (template h, the
only hinted pair that holds); no proof, nothing erased. **Waits:** the user's two more "end" saves (P1 into slot 2, P2
into slot 1 — copies kept) → H7-P2 with five states → the proof → the erase. **Open (B's notes):** (b2) and hinted pairs
to answer only when hinted; a fight played on the stream as the independent check. **The user's mini-game candidates:**
`runtime/h7_minigame_candidates.md` (git-ignored; titles stay out of git) (`docs/memory/evidence/H7_P2_2026-11-11.md`).

**H7-P3 (2026-11-11, unattended) — the first real rule, decided:** with the user's two mid-fight saves (P1 ahead in
slot 2, P2 ahead in slot 1) the search on five states is **"strong"**, template h — **the game's cheat list's per-player
pair reads who is ahead** in every save (0 / 0 at begin; the leader higher at both finished fights and both mid-fight
saves); accepted by the pre-registered rule; the proof met (5 states × 3 of 3); T88's proof slots 1-3 erased on the
user's word, checked copies of all five kept. **What it does not yet show:** the same read on a fight played on the
stream — the independent check (the leader sits at 140 in every "end" save; a falling number for both players is not
yet seen). **Open (B's notes):** (b2) and hinted pairs to answer only when hinted; non-hinted (a) / (b) / (c) families
also pass here — the hinted pair answers by B97's order. **Next after T88:** the 4-player title; the user's candidates
are in `runtime/h7_minigame_candidates.md` (git-ignored) (`docs/memory/evidence/H7_P3_2026-11-11.md`).

**T88's rule and the live read (queue AK, 2026-11-11):** **H7-P3's rule** — the game's cheat-list pair, one 2-byte level
per player, the larger leads, equal → "no winner yet" — decided from five saves and read back 3 of 3 from each. **B98:**
the search itself now refuses a (b2) or (c) answer unless the cheat list points at it, and says when the answer was a
pick among several. **B99, behind `PRIVYHUB_H7=1`:** `GET /plugins/games/h7-read` reads the kept rule from the game the
hub is running (PS1, SNES, N64) — the values, the leader, "no winner yet" — changing nothing; on fixtures a read once a
second leaves the frames unchanged and answers in one frame. **Waits:** the live check at the TV (A's H7-L1: the read
beside the user's own view at three pauses and a knockout, the stream's rows unchanged); a timed stop (a mini game's
fixed time, then the read); the 4-player title; PS2's read through PINE; N64's rule search (`evidence/B98_H7_ACCEPTANCE_IN_SEARCH_2026-11-11.md`,
`evidence/B99_H7_LIVE_READ_2026-11-11.md`).

**H7-L1 (2026-11-12, attended) — the live check, MET:** B99's read behind `PRIVYHUB_H7=1` for one sitting; the user
played T88's 2-player fight on the stream and at three pauses said who was ahead — the read named the same leader each
time (140 / 110, 110 / 110 even, 110 / 80), and the match's winner at the knockout (140 / 102); new rounds read equal;
the stream undisturbed (442 reads, 0 errors, median 38 ms). The first H7 rule is checked on a fight it never saw. Not
run: the Continue read (no Continue after H7-P3's erase) and the new-round cell (a menu). **Seen:** the number never
reaches 0 at a knockout — right for "who is ahead", not for "knocked out". **What waits:** a timed stop that reads the
leader when a clock ends; the 4-player title; B's three notes — a fold skipped as "not testable" should not pass, an N64
fixture whose code lands in memory, a lighter read path for faster reads (`docs/memory/evidence/H7_L1_2026-11-12.md`).

**H7-L1 met, and the first mini-game round (queue AL, 2026-11-12):** the live read named the leader in a fight the
user was playing (three pauses and the match's end; 442 reads, 0 errors; the stream as a normal session's). **Two
things a mini game must live with:** the number never reaches 0 at a knockout (the last blow is not taken off it), and a
new round resets both to full ("no winner yet" just after a knockout). **B100:** a fold the search could not test no
longer counts as passed. **B101, behind `PRIVYHUB_H7=1`:** the timed contest — `POST /plugins/games/h7-contest?seconds=N`
loads the mini game's kept state into the running PS1 / SNES game (scratch slot 8), arms when the bars fill, samples
once a second, and names the leader when the clock ends; it **ends running** (the onn cannot resume a pause it did not
ask for). **Waits:** A's H7-L2 at the TV (two 30-second contests); a knockout / round signal; the 4-player title; PS2
through PINE; N64's fixture and launch-with-state; a lighter read path (`evidence/B100_H7_UNTESTED_FOLD_2026-11-12.md`,
`evidence/B101_H7_TIMED_CONTEST_2026-11-12.md`).

**H7-L2 (2026-11-12, attended) — the first timed contests, MET:** B101's contest behind `PRIVYHUB_H7=1` for one
sitting; twice on "ready" the hub dropped T88's saved fight into the running game, timed 30 seconds and named who was
ahead — P1 (140 / 72), then P2 (128 / 140) — each the player the user said won; nothing of the user's touched; the stream
undisturbed. **Seen:** the end is invisible on the TV — both times the game's own round ended and reset the bars before
the user read them. **What waits:** the onn showing "time's up" (B's first note); arming by a rule-file setting; a
knockout / round signal; the 4-player title; PS2 through PINE; N64's fixture and launch-with-state; a lighter read path
(`docs/memory/evidence/H7_L2_2026-11-12.md`).

**The direction changed on the user's word (2026-11-12):** the result of a mini game comes from **the game's own end
screen, read by a small model trained on labelled frames** — not by a clock, not by memory work per game, not by a
player's claim ("we need to check per game start and end of each mini game so the end we take that screenshot. Then we
give that to the model to train."). **The clock (B101) and the memory read (B99) are shelved** behind their flag, off;
loading a kept state stays useful. **H7-V1 (2026-11-12, unattended):** T88's five kept states run headless with no pads
— 1,186 frames under `runtime/h7_frames/` (git-ignored): the end is a large line of text over the fight, the winner's
side shows in a round light and the post-match tally (independent of the characters), the win line names only the
character; the "begin" save never reaches a fight. **What waits:** Cowork's look at the frames; real fights with other
characters captured from the stream; the labelling; the model (`docs/memory/evidence/H7_V1_2026-11-12.md`).

**The result from the game's own end screen (queue AM, 2026-11-12):** the user's word — "I don't need automatic scoring
at all, I just need to know who got 1-4 in a game or who won"; the end found from labelled pictures by the tool itself,
no hand-drawn boxes, because it has to work for dozens of games. **B102, the learner** (`tools/h7_endscreen.py`): from
labelled runs it finds the screen's still part, the part that tells the outcomes apart, and a reference per outcome;
reads a picture as the screen → which outcome, or `unknown` (never a guess) → else `other`; ends after 3 agreeing reads
a second apart, only after the start was seen; a small shift / scale search. **On the user's game's frames (H7-V1's,
Cowork's labels):** the start, the P1 end and the P2 end told apart on the held-out halves (576 / 576), **0 fight frames
read as the screen**; the outcome part found by itself is one 124-pixel patch where the tally sits; a read ~1 ms;
pictures moved up to 8 px or rescaled 0.95-1.08 still read (with the search), and every miss reads `unknown`.
**B103, the mini game's two calls behind `PRIVYHUB_H7=1`:** `POST h7-start` loads the kept start (B101's load step
alone; PS1 / SNES; `?load=0` on any system) and starts a watcher; `GET h7-result` says `watching` / `ended` with the
side. The watcher reads the game's window in process once a second (settled the cheapest: ~12 ms, no frame lost,
nothing written; RetroArch's own screenshot lost 120 PS1 frames a minute and writes a file each time) and sends nothing
to the game. Absent / 0 = today, byte for byte (`docs/memory/evidence/B102_H7_END_SCREEN_LEARNER_2026-11-12.md`,
`B103_H7_START_AND_RESULT_2026-11-12.md`). **What waits:** **the live check** — A's H7-V2 at the TV, three matches with
other characters and one with the same character on both sides (`docs/memory/handoffs/SESSION_B_DONE_2026-11-12AM.md`);
**more games** (each needs its own labelled runs: a start and each end); **four-player placements**, which need each
place read on its own (one class per winning side is not 1-4); **a draw** (never shown — it reads `unknown`); **the onn's
"mini game over" picture** (the onn showing the result).

**The first results read from the screen — H7-V2 (2026-11-16): NOT MET**, stopped by the user after two matches ("it's
clearly broken. You need to diagnose this first"). The start loaded both times; the hub never said `ended` — it read every
live picture as `other`. **Cause:** the live window is ~13 grey levels darker than the headless frames the spec was learnt
from, and the reader compares absolute grey levels; with the offset taken out the same spec reads all 508 kept pictures
right (both ends on the user's sides, ~2-3 s after the select screen, no fight as the screen) — the other characters were
not the problem (`docs/memory/evidence/H7_V2_2026-11-16.md`). **What waits:** a tone-independent read and **re-learning
from this sitting's pictures** (the watcher's own way of seeing; other characters); `h7-start` after a missed end; then
H7-V2 again with the mirror match; B's notes — a finer search step, a patch per place for four players, K = 2; **a draw**;
**a second game** to show the labels-only recipe carries over; **the board's seam `play(players) -> scores`** calling
start and result; **the PrivyParty probe on the hub**.

**H7-V2's cause and the fix (queue AN, 2026-11-16):** H7-V2 failed because the reader compared absolute grey levels and the live window is darker than RetroArch's headless screenshots — a gain and an offset or a curve, whose source need not be settled. **B104, the tone-independent read** (`tools/h7_endscreen.py`, spec version 2): each picture's pixels ranked against its own tone over the screen's still part, so any gain, offset or monotone curve changes no reading; the game's picture found inside the window by the tool (the window's bars, one way for learn, read and the watcher); screenshots and window pictures learnt together; a version-1 spec refused ("learn it again"); `replay` over a kept run. On the real pictures: **0 fights read as the screen in every arrangement**; learnt from H7-V1's screenshots alone, 495 / 508 of H7-V2's live pictures right (the rest range-edge pictures, read `other`); learnt from everything, every class separable; **no reading changed under offsets ±30, gains 0.8-1.2, gammas 0.8-1.25 or their pairs**; replay: `ended` 2 s after each select screen returned, on the user's sides. Where the labels cannot show a difference (an end class seen with only one pair of characters) the learner says "not separable" and the reader `unknown` — never the wrong side (`docs/memory/evidence/B104_H7_TONE_INDEPENDENT_READ_2026-11-16.md`). **B105, the watcher's gaps** (behind `PRIVYHUB_H7=1`; absent = today): a start over a running watch replaces it (no relaunch after a missed end); **`recognised`** — within 8 s of a start with the load the watcher must read the start screen itself, and `false` means nobody plays; `POST h7-stop`; `h7-start?keep=1` keeps every picture the watcher reads under `runtime/h7_frames/` with its classes and distances (~5 ms a picture), the pictures the next game's labels come from; `last` carries the thresholds and the spec's version (`docs/memory/evidence/B105_H7_WATCHER_GAPS_2026-11-16.md`). **What waits:** **A's H7-V3** (`docs/memory/handoffs/SESSION_B_DONE_2026-11-16AN.md`) — part 1 unattended, no user and no onn (the game launched on the hub's display, `recognised` true on the live window, each kept end state brought into the running game → `ended` on its side, the mid-fight states never `ended`, stop and replace), then part 2 at the TV only if part 1 is fully met; **the mirror match**; **a draw**; **a second game by the labels-only recipe** from `keep=1` pictures; **four-player placements**; **the board's seam**; **the PrivyParty probe on the hub**.

**H7-V3 part 1 (2026-11-16, unattended) — NOT MET, stopped at the stream:** the spec learnt B104's way from both sources equals B104's arrangement 3 in every number (its score and replay included), so the reader is ready; but the game launched on loopback with no client stays paused, because **the stream to nobody is refused by adopted line 8** (`PRIVYHUB_AUDIO_CODEC=opus`: a stream starts only to a host that declared opus in a signed `/session/setup`, which a no-client caller cannot make), and `h7-start` needs the stream — no watch ran, no state was loaded; nothing of the user's touched; the flag off (`docs/memory/evidence/H7_V3_2026-11-16.md`). **What waits:** B — a no-client path that leaves the adopted lines and the pairing alone (a watcher-only mode without the stream, with the launch's pause released for it, or a bench-only loopback stream start), then **H7-V3 part 1 again**; only then **the sitting with the user** — two other pairs and a mirror match, with `recognised` checked before anyone plays; **a draw**; **the notice over the bars** (RetroArch's own notice after a load, measured by `recognised`'s seconds); **a second game by the labels-only recipe** with pictures from `keep=1`; **four-player placements**; **the board's seam**; **the PrivyParty probe on the hub**.

**H7-V4 (2026-11-16, attended) — MET: the hub proved itself, then knew who won three live matches.** On "ready" the hub, with nobody touching the pads, recognised T88's start screen (4.0 s at each of three starts) and called both kept end states on the right side 5.9 s after each load; only then did the user play. Three matches with characters the spec never saw as pairs — two other pairs and a mirror — each `ended` on the side the user named, 2.0 s after the select screen returned and before the user said "back"; never during a fight; nothing of the user's touched; the stream undisturbed (`docs/memory/evidence/H7_V4_2026-11-16.md`). **What waits:** for B — **a way to run the watcher with no client**, so a new game can be proved and its pictures kept unattended (H7-V3's gap); **the notice over the bars** (RetroArch's own notice keeps a read `unknown` ~3 s after a load); then **a draw**; **a second game by the labels-only recipe** with pictures from `keep=1`; **four-player placements**; **the board's seam** `play(players) -> scores` calling start and result; **the PrivyParty probe on the hub**.

**PrivyParty on the hub, step 1 — PP-H1 (2026-11-16, unattended): NOT MET by one scripted check; the game runs on the hub.** Godot 4.7.2-stable fetched on the user's go, its SHA-512 equal to the published line. The board game's checks on the hub: **24 of 25 pass** (9.5 min); **step 19 fails one of 125 assertions** (the body's Hips piece: "has a front, sides and a back"), deterministically, though all 25 pass on the PC. On the hub's display with the owner's pictures, in the heaviest scene (Witch Hill's darkest space, fog, mist and lamps on, four figures), **Forward+, Mobile and Compatibility each held 60.0 frames a second every second with vsync on — all fit**; headroom with vsync off Compatibility 370, Mobile 334, Forward+ 146; **Compatibility (OpenGL) the one to carry forward** (stated, not adopted); every run closed by the game's quit action (F10) with exit code 0; no stream, no flag, nothing else touched (`docs/memory/evidence/PP_H1_2026-11-16.md`). **What waits:** the PC side's look at step 19 on the hub, then the checks again; **step 2, a streamed probe** — the virtual pads as Godot's devices 0-3, pause and quit from the onn, capture and sound, the encoder's cost with the board's busy textures (Compatibility and Mobile to try under the encoder); **step 3, the adapter mini game** behind `play(players) -> scores` calling the hub's start and result; **step 4, the stream switched** between the board's window and the emulator's.

**Step 19's numbers and the board as a launch (queue AO, 2026-11-16):** **B107** — the body model as the board's repo has it (`models/template_body.glb`, sha256 `c3e5545e…`) gives the Hips piece **front 9, sides 4, back 18** against the bar "more than four", the same after PP-H1's import, two fresh imports, the import's compression off, and on the file read raw with no import at all; the fifth side corner is 0.089 short of the cut — the geometry, not the hub; whether the PC checks the same file is the PC side's to say (`docs/memory/evidence/B107_PP_STEP19_NUMBERS_2026-11-16.md`). **B108, behind `PRIVYHUB_PARTY=1`** — the board is a game entry in its own system, so **the onn as it is starts it from Games with no client change**; Godot started with its own `--fullscreen`, the renderer (Compatibility unless Mobile is said) and the owner's pictures from a config file off the repo; window and sound by the board's pid; the four virtual pads made before it starts (P1 = device 0 …); Home → the board's own pause (Esc), RESUME → Esc; SAVE / LOAD refused plainly; END → the board's quit (F10), the exit code in a row, SIGTERM only after 8 s with no exit (`docs/memory/evidence/B108_PARTY_LAUNCH_2026-11-16.md`). **What waits:** **PP-H2, the streamed probe** at the TV (A's task: `docs/memory/handoffs/SESSION_B_DONE_2026-11-16AO.md`); step 19 on the PC side; **the adapter mini game** behind `play(players) -> scores` calling `h7-start` / `h7-result`; **the stream switched** between the board's window and the emulator's; **the client's own entry for the board** (today it is a game entry; SAVE / LOAD / Cheats / Mods / Input Profile stay on the onn and are answered by the hub — a per-entry capability in the client would hide them); four onn pads (the onn's join closes at two for the board today).

**PrivyParty on the hub, step 2 — PP-H2 (2026-11-16, attended): MET — the user played the board game from the onn, streamed, with their own pads.** B108's launch behind `PRIVYHUB_PARTY=1` for the sitting only. The board's repo moved (step 19's check): **25 of 25 checks pass** on the hub. The hub first launched the board itself — fullscreen 1920 × 1080 at 0, 0, one sound stream by its pid, pads P1-P4 in order, F10 → exit code 0 — then the user started it from the onn (Games → PrivyParty → Launch on Companion → Start Fresh), joined two pads, played into the first mini game, paused with Home (Esc to the board), resumed (Esc), ended with END (F10, exit code 0), and ran it once more under Mobile; each pad drove its own figure ("Each pad works as expected"); the stream at 59.6-59.8 frames a second, the bitrate never acted, no stall; the encoder 38 % of a core under either renderer; nothing of the user's touched (`docs/memory/evidence/PP_H2_2026-11-16.md`). **What waits:** **step 3, the adapter mini game** behind `play(players) -> scores` calling `h7-start` / `h7-result`; **step 4, the stream switched** between the board's window and the emulator's; **four pads for the board** (the onn's join closes at two); **SAVE / LOAD / Cheats / Mods not offered for the board** (a client change; today a plain refusal); **one join instead of two** (the onn's hold and the board's own, and the onn's again after every RESUME).

**Steps 3 and 4 built behind the bench flags (queue AP, 2026-11-16): a mini game on the emulator from inside the board.** **B110** (`PRIVYHUB_PARTY=1` and `PRIVYHUB_H7=1`): with the board as the game session, the hub lists the titles that have a version-2 spec, a kept begin state and a small sidecar (`<game id>.party.json`: the players and each end class's scores; ids opaque to the board); a start sets the board's session aside (it keeps running), launches the title beside it, routes the seats' pads to ports 1 and 2, **switches the onn's stream to the title by the recovery's own full start (the session never ended; the last frame held ~1-2 s)**, loads the kept begin state and watches the end screen; the result is the scores **in the order of the seats given**, or given up (not recognised, 15 minutes, an unknown screen) — never a guess; the end hands everything back, and the hub does it itself if the board dies, END is pressed or the board stops asking (`docs/memory/evidence/B110_PARTY_MINIGAME_SESSION_2026-11-16.md`). **B111** — the board's side, two new files in the board's repo (the user commits there): `minigames/hub_minigame.gd` behind `play(players) -> scores` asks the hub, keeps the board from reacting to the pads while it waits (a node of its own; nothing edited), returns the hub's scores or a draw; its check passes (20 assertions); the picker offers it with no line changed (`B111_PARTY_BOARD_ADAPTER_2026-11-16.md`). **B112** — a bench way with no client (`PRIVYHUB_H7=1`, loopback only): a launched game's pause released and the watcher / the mini game run with no stream, never touching the adopted audio line or the client's identity (`B112_NO_CLIENT_BENCH_2026-11-16.md`). **What waits:** **PP-H3** — part 1 unattended on the bench, part 2 at the TV (`docs/memory/handoffs/SESSION_B_DONE_2026-11-16AP.md`); more mini games by the labels-only recipe with pictures from `keep=1`; four players and placements; a draw; the client's own entry and bar for the board; **one join instead of three** (the onn's, the board's, and the title's own character select).

**PrivyParty on the hub, steps 3 and 4 — PP-H3 (2026-11-16): NOT MET — one mini game right end to end, then the hub hung.** B110 / B111 / B112 behind `PRIVYHUB_PARTY=1` and `PRIVYHUB_H7=1` for the task only. **Part 1, unattended on the bench, fully met:** the board's session set aside, T88 launched beside it, seats 1,2 + the kept end P1 state → `end_P1` [1, 0], seats 2,1 + end P2 → `end_P2` [0, 1], the title gone and the board back each time, the board's own script's draw on the bench, the board quit by F10. **The sitting:** match 1 — the board drew its hub mini game, the TV changed to the title (3.6 s on the host), the pads drove it, the hub said `end_P1` [1, 0] and the board credited player 1 ("Player 1 won and PrivyParty gave win to player 1"); but the hand-back found the stream down (stopping the title took it) and the recovery brought the board back after ~7 s, with an Escape pause / resume to the board and a bitrate step to 5,000; **match 2's start deadlocked the companion** (a lock held between the pads' route and the stream switch), the title stood paused, the onn showed no END and the user left from its top bar; closed by F10 to the board and the companion's restart; nothing of the user's touched (`docs/memory/evidence/PP_H3_2026-11-16.md`). **What waits:** **B — the deadlock and the hand-back's order** (switch the stream before stopping the title), with a test of two mini games back to back through a live stream; then PP-H3's sitting again; **more mini games by the labels-only recipe** with pictures from `keep=1`; **four players and placements**; **a draw**; **a capture that follows a window with no restart**; **the onn's entry and bar for the board** (no END was offered while the title was stuck); **one join instead of three**; **the board on the PC drawing when it picks the hub mini game**; the board drawing at a full core behind the title.

**PP-H3's two faults fixed behind the bench flags (queue AQ, 2026-11-16).** **B114, the hang:** the mini game's start held the manager's lock across the stream switch; the switch's end waited on the live bitrate controller's lock, held by a client-health report that was waiting on the manager's lock — a ~1.2-s window in every 2-s report, which match 1 missed and match 2's route hit by 12 ms (the recovery's restart only moved the reports' phase). A test of two mini games back to back through a stubbed live stream, with the onn's reports, heartbeats and stall datagrams and status / result / Home / RESUME / END from other threads, hangs on HEAD exactly where PP-H3 did and passes now: no lock is held across a launch, a stream start or stop, or a wait on another thread; every route answers within 2 s while a mini game is on (status from a snapshot, Home / RESUME / END taken at once onto the mini game's own queue and acted on in order); a start stuck 30 s is given up by the hub itself; END from the onn always works (`docs/memory/evidence/B114_PARTY_MINIGAME_HANG_2026-11-16.md`). **B115, the hand-overs planned:** the way back switches the stream to the board's own window while the title still runs and only then stops the title, so the stream never goes down; both ways the recovery is told the capture restart is planned (a window from the switch to 3 s after it: the client's video stalls and desyncs in it are not taken — no pause, no Escape to the board, no 5-s handover — and the bitrate controller counts it as no recovery restart: no escalation, no step); a real stall during the match is handled as today (`B115_PARTY_HANDOVERS_2026-11-16.md`). **B116:** the board's own script draws at most 10 frames a second while it waits behind the title and has its own rate back before the hand-back (`B116_PARTY_BOARD_IDLE_2026-11-16.md`; the user commits the board's two files). **What waits:** **PP-H3b** — part 1 on the bench with two mini games back to back and the concurrent calls, then the sitting: three hub mini games (P1 to win, P2 to win, one with Home / RESUME) and END from the onn's bar during one (`docs/memory/handoffs/SESSION_B_DONE_2026-11-16AQ.md`); **more mini games** by the labels-only recipe with pictures from `keep=1`; **four players and placements**; **the client's own entry and bar for the board**; **one join instead of three**; **a capture that follows a window with no restart** (each hand-over is still a full stream start, ~3.6 s on the host, the last frame held ~4-5.5 s on the onn; the adopted fast restart would cut it first).

**PrivyParty on the hub, steps 3 and 4 again — PP-H3b (2026-11-16): MET — four hub mini games from inside the board, every hand-over planned, END always works.** Queue AQ's fixes (B114 / B115 / B116) behind `PRIVYHUB_PARTY=1` and `PRIVYHUB_H7=1` for the task only (twenty lines, back to eighteen). Part 1 on the bench fully met, with two mini games back to back under concurrent calls and END during a mini game (exit 0). In the sitting the board drew its hub mini game four times: three matches, each the user's winner and the seat the board credited (one with the seats reversed), Home / RESUME inside one, END at the fourth (exit 0); seven hand-overs switched on plan with no recovery act, no board key and no bitrate step; the onn held the last frame ~0.5 s each way; no route waited 2 s; Godot 17 % behind the title (was 98 %). **What waits:** a faster switch — the adopted fast restart for the hand-overs (`ended` → the board's picture is 2-3.5 s; one match's switches took 3.5 s on the host), then a capture that follows a window; more mini games by the labels-only recipe with pictures from `keep=1`; four players and placements; a draw; the onn's entry and bar for the board; one join instead of three; `tests/input_hold_b8`'s one failing assertion on HEAD. Nothing adopted (`docs/memory/evidence/PP_H3B_2026-11-16.md`).

**Four players — the user's direction and H7-C1 (2026-11-17).** The user, after PP-H3b: "I think we should ideally try all 4. Where the next game we try is a proper 4 player game. We then can can use <T88> as the duel mini game and the 4 player as an end of round mini-game." — and chose an N64 four-player fighting title (**T89**), "Four pads, four people". **H7-C1 (attended, no flag): NOT MET by one clause** — four pads joined; 794 pictures one a second over five four-player matches with set finishing orders (four as asked, one as played), no gap; the stream normal (59.8 frames a second, 7000, no stall); the two SAVEs the empty slots allowed (the start, the first results screen) kept off the repo; the clause: the hub's own `.state` is rewritten by every SAVE (its slot-0 step), which the pre-registration said would not change. **The plan:** Cowork labels the pictures (a placement per player); B — four seats on the board and the mini-game session (the onn's join to four, seats to ports 1-4, the board's script picking two-player hub titles for duels and four-player ones for the end of a round), T89's begin state, the learner reading a placement per player; A — unattended proofs from the kept SAVEs; the four-person sitting with the board (T88 for duels, T89 at the end of a round); then the smoother feel (a faster switch, one join, SAVE / LOAD hidden for the board); **then adoption — only on the user's own go at that time** (`docs/memory/evidence/H7_C1_2026-11-17.md`).

**Everything unlocked — the user's ask and H7-C2 (2026-11-17).** The user: "One adjustment is I have a cheat save (from extras) that has a cheat for all characters unlocked. Anyway that we could use that for the actual mini game incorporation? It wouldn't change the training so this is a feature for after." — then "I just created a save for <T89> and I also made an unlock all save for <T88>." and "Both are at the character selection screens". **H7-C2 (unattended): MET** — the hub launched both titles with the users' cheat setups by itself (the onn's own call, from loopback), loaded the users' cheat slot 1 and the kept states, and kept 243 pictures; both cheat slots show the unlocked grid, T88's kept end states show it under the setup, T89's kept begin stays locked under it; nothing of the users' touched. **What waits:** Cowork's labels for these pictures; then B — the readers taught the unlocked screens, the mini games launched with each title's cheat setup and its slot 1 as the begin; then H7-V5 and PP-H4 with everything unlocked (`docs/memory/evidence/H7_C2_2026-11-17.md`).

**H7-V5 — the mini games under the cheat setups, unattended (2026-11-17): NOT MET.** The specs learnt on the unlocked screens equal B126's expected numbers, and the board's routes started each title under its cheat setup with the users' unlocked begin loaded — but the hub's 8-s window recognised neither start screen (T88 just over its line, T89 far from it), so neither title's results were read and PP-H4 was not offered. **What waits:** B — the start's window under a setup (a longer `RECOGNISE_S`), and what T89's window shows after its setup begin is loaded; then H7-V5 again, then PP-H4 with everything unlocked (`docs/memory/evidence/H7_V5_2026-11-17.md`).

**H7-D1 (2026-11-17): MET — why H7-V5 missed both starts.** T88: RetroArch's notices cover the screen's corner for ~8 s after a launch (start read at 9 s in the board's order); T89: the watcher pictures the whole desktop, not the game's window its spec was learnt from. Next: B's fixes, then H7-V5 again (`docs/memory/evidence/H7_D1_2026-11-17.md`).

**H7-V5b (2026-11-17): MET — both mini games under the users' cheat setups, from the board, unattended.** T88 recognised at 10 s, its ends read right and its mid-fight never ended, SAVE / LOAD refused during it; T89 recognised at 2 s, its places and scores right for two seat orders. PP-H4 — the four-person sitting with everything unlocked — may be offered (`docs/memory/evidence/H7_V5B_2026-11-17.md`).

**Four players built behind the bench flags (queue AR, 2026-11-17).** The user's direction, in the user's words: *"I think we should ideally try all 4. Where the next game we try is a proper 4 player game. We then can can use <T88> as the duel mini game and the 4 player as an end of round mini-game."* **B122, places:** the end-screen learner reads **a place for every player** from Cowork's labels alone (spec version 3; no boxes): one screen per screen class (T89's start and results are different screens), the Place row's spacing and cells found from the place labels, one reference per place pooled over every column that showed it — so a place a column never showed is still read there. On T89's 794 pictures, each match held out in turn: every place right (eight of them new to their column), none wrong, no fight read as the screen; learnt from all five, the replay says `ended` with the right row 2 s after each results screen's Place row appears; T88 reads exactly as before (`docs/memory/evidence/B122_H7_PLACES_2026-11-17.md`). **B123:** `h7-start` loads an N64 title's kept begin state (only into a paused core — a running N64 core hangs on a state); the mini-game sidecar's places form (4, 3, 2, 1 points by default), the scores in the order of the seats (`B123_H7_N64_START_2026-11-17.md`). **B124, four seats:** the board takes four pads on the onn and four seats in a mini game; the board's script plays the hub's two-player titles for a duel and its four-player ones at a round's end (the board's rules call the mini game with all players at a round's end and with the two at a duel); **one line for the PC side** so the board's picker always takes the hub's game on the hub (else every other time, against its own button-mash) (`B124_PARTY_FOUR_SEATS_2026-11-17.md`). **What waits:** **H7-V5** — T89 proved with nobody at the TV on the bench (the spec from the labels, the kept begin loaded, the kept results screen → places [1, 2, 3, 4]); then **PP-H4** — four people, four pads, the board: duels to T88, a round's end to T89, the places credited (`docs/memory/handoffs/SESSION_B_DONE_2026-11-17AR.md`); then the smoother feel — **a faster switch, one join, SAVE / LOAD hidden for the board**; then adoption, **only on the user's own go**.

**Everything unlocked built behind the bench flags (queue AS, 2026-11-17).** The user's ask, in the user's words: *"One adjustment is I have a cheat save (from extras) that has a cheat for all characters unlocked. Anyway that we could use that for the actual mini game incorporation? It wouldn't change the training so this is a feature for after."* — *"I just created a save for <T89> and I also made an unlock all save for <T88>."* — *"Both are at the character selection screens".* **B126, the readers on the unlocked screens:** on H7-C2's pictures (Cowork's labels) **T88's spec as it stands already reads the unlocked select screen at the start and after either side wins**, with less headroom; learnt with the new pictures beside the old, every screen is told apart in every source with nothing read wrong and no fight read as the screen; **T89's spec reads the unlocked and the locked start and the results**, every place right, also with the new pictures in training. **One spec per title reads locked and unlocked alike** — no separate reader per setup. Two limits stated: Cowork's four T88 pictures under RetroArch's notices, labelled as the start, upset one fold (fine once they are `ignore`), and the darkest tone pair hides the unlocked screens (never a wrong read) (`docs/memory/evidence/B126_H7_UNLOCKED_SCREENS_2026-11-17.md`). **B127, the mini games under the setups:** a mini game can now name its title's cheat setup; the hub checks the setup is still on the hub before anything happens (else a plain refusal, nothing launched), launches the title with the onn's own Extras call, and starts it from the users' own unlocked slot copied as the setup's begin — loaded into the setup's own states folder; everything else (seats, the hand-overs, the places and scores) as before. Two things the users should know: a mini game's stop writes the title's in-game save into their setup, as any play of it does, and the onn's SAVE / LOAD in a mini game would use their setup's slots — not changed yet (`B127_PARTY_CHEAT_SETUPS_2026-11-17.md`). **What waits:** **H7-V5** — both titles proved with nobody at the TV, everything unlocked (the specs learnt, the users' cheat slot 1 copied as each setup's begin, the mini games started from the board on the bench, the kept end states → the right side / places); then **PP-H4**, the four-person sitting with both titles under their setups (`docs/memory/handoffs/SESSION_B_DONE_2026-11-17AS.md`); then **the smoother feel** — a faster switch, one join, SAVE / LOAD hidden for the board and in a mini game; then adoption, **only on the user's own go**.

**The start screen under a cheat setup, fixed behind the bench flags (queue AT, 2026-11-17).** H7-V5 missed both titles' start screens under the users' setups; H7-D1 kept the watcher's own pictures and showed two causes. **T89's** pictures were the whole desktop: the watcher kept the first game's window for the companion's whole life, and T88 — whose window fills the screen — ran first. **B129:** the watcher now reads the window owned by the game's own process (the stream's own rule), found again for every new game; on H7-D1's pictures cut that way T89's unlocked select screen reads from the second picture, and no fight is read as the screen (`docs/memory/evidence/B129_H7_GAME_WINDOW_2026-11-17.md`). **The onn's stream was never affected:** it finds the game's window afresh at every start and shows T89's window with black bars at the sides. **T88's** start was there at once, but RetroArch's notices (the cheat applied, the pads, the state loaded) covered a corner for ~8 s, one second past the hub's 8-s window. **B130:** under a cheat setup the hub now waits up to 15 s for the start (the slowest seen 9.00 s); a wrong screen says so 7 s later than before; without a setup nothing changes (`B130_H7_RECOGNISE_UNDER_SETUP_2026-11-17.md`). **B131:** the onn's SAVE and LOAD during a mini game get a plain line ("not during a mini game: nothing was saved") and a party row — and a correction to queue AS: they never reached the users' setups; the hub has refused them while the board is set aside since B110 (`B131_PARTY_SAVE_LOAD_REFUSED_2026-11-17.md`). **What waits:** **H7-V5 again** on the bench with B129-B131 (`docs/memory/handoffs/SESSION_B_DONE_2026-11-17AT.md`); then **PP-H4**, the four-person sitting; **the in-game save kept apart** if the users want their setups' in-game saves untouched by party nights (a mini game's stop writes the title's in-game save into the setup); **the smoother feel** — a faster switch, one join, SAVE / LOAD hidden for the board and in a mini game; then adoption, **only on the user's own go**.

**Choose, load, ready or practise — built (queue AU, 2026-11-17).** The user's asks, in the user's words: *"why don't we just cover things with a load screen while things are situated to avoid possible issues? It could be just a quick breakdown of the scores, items, coins, with character profiles situated near them for immersive feel"* — *"Eventually we will have multiple mini games and such. Perhaps this is a good time to first do the mini game selection screen similar to mario party. We select between two games or random. Then the loading screen shows up as the selected (or random) game is loaded and readied. This should be the same procedure for duels. The load screen then also includes the name of the mini game with a prompt to press button to join game. We could even add an option to practice if thts not too complicated (wouldn't even need the vision model for practice)"* — *"The practice should be there after the selection screen, on the load screen. Practice can be as many times as people want. Pressing enter in the practice (only in practice) leaves the practice and back to load screen with join to start or practice. The controllers are already setup per person in PrivyParty so this is a ready check that lasts until everyone readies up"*. **The choices:** one player picks (the last-placed; in a duel the one who started it); with one game, its card alone; practice on the load screen as often as wanted, left by the pad's Start button or after about 90 s; the ready check with no time limit. **Built:** the hub now **gets the game ready behind the board** — the TV stays on the board (the stream keeps the board's own window even with the game's window above it), the game is launched, its starting point loaded and read, then it waits paused — and **hands the TV over only on the board's go** (`docs/memory/evidence/B133_PARTY_PREPARE_AND_GO_2026-11-17.md`); the hub's list now **carries each game's name**, and **practice** is a kind of go: nothing read or scored, ended by any pad's Start or the time, the game made ready again behind the board (`B134_PARTY_TITLES_AND_PRACTICE_2026-11-17.md`); **the board's script** offers one or two cards (or Random), shows the load screen while the hub prepares, sends the go when the players are ready and the hub is, practises any number of times, and plays as before where the screens are missing (`B135_BOARD_CHOOSE_LOAD_READY_2026-11-17.md`). **The seam:** five methods on the board's presenter — the PC side builds the screens (`docs/memory/handoffs/PRIVYPARTY_PC_NOTE_SELECT_LOAD_JOIN_2026-11-17.md`). **What waits:** the PC side's selection and load screens; **H7-V6** on the bench (the new order, both titles, practices by time); **PP-H4** with the screens (`docs/memory/handoffs/SESSION_B_DONE_2026-11-17AU.md`); the board's own mini games on the same cards; a picture on a card; the smoother feel; adoption, **only on the user's own go**.

**No press reaches the title before the go — built (queue AV, 2026-11-17).** Cowork found the fault in queue AU's preparation: the title ran behind the board from its load until its start was read, with nobody's pads routed — and the load screen asks every player to press confirm in exactly those seconds; on the duel title's select screen that press picks a character, so two players readying up sent it into a fight before its start was read: "not recognised", a draw, every duel, and no bench presses anything. **The fix:** from the launch's answer to the go the title is never resumed — paused, every pad held neutral for a quarter of a second while its starting point is loaded and two frames are advanced (RetroArch's own frame advance), then the hub reads the paused picture, with RetroArch's "Paused." corner painted out first; the go starts it on its starting point with no second load; a practice's way back pauses it first (`docs/memory/evidence/B137_PARTY_NO_PRESS_BEFORE_GO_2026-11-17.md`). **What waits:** **H7-V6** on the bench with this order (the duel title and the four-player one, GET_STATUS paused every second until each go); **PP-H3c**, the first joint run of the board's script, the PC side's real screens and the stream — the user alone with two pads, both pressing confirm the moment the load screen shows; then **PP-H4** with four people (`docs/memory/handoffs/SESSION_B_DONE_2026-11-17AV.md`); adoption, **only on the user's own go**.

**A clean window for the mini game — built (queue AW, 2026-11-18).** H7-V6 kept the title paused and the pads quiet as queue AV built, but the hub never read either game's start in the paused window: RetroArch writes its own text on it — "Paused." in a corner, the launch's notices, a content banner with the game's name — and the four-player game's starting point was not yet drawn after two frames. **Now:** a mini game's own launch turns RetroArch's on-screen text off (nothing of it on the TV either; the users' own launches unchanged); after loading the starting point the hub steps the paused game forward a few frames at a time until the picture has visibly changed, or says plainly that it did not; and the pads' Select, RetroArch's hotkey button, no longer reaches a game waiting behind the board (`docs/memory/evidence/B139_PARTY_CLEAN_WINDOW_2026-11-17.md`, `B140_PARTY_BEGIN_SHOWN_2026-11-17.md`, `B141_PARTY_SELECT_HELD_2026-11-17.md`). **What waits:** **H7-V6** again on the bench; **PP-H3c**, the user alone with two pads; **PP-H4** with four people (`docs/memory/handoffs/SESSION_B_DONE_2026-11-17AW.md`); adoption, **only on the user's own go**.

**H7-V6 (2026-11-17): T88 and T89 NOT MET — neither title's start was recognised in the paused window.** On the bench, each title was prepared behind the board in the new order — paused at every second, its starting point loaded, two frames advanced, no route before a go — but the hub's reader did not see either start screen within 15 s (both reads far from it, where the running window read it at once). What the paused window showed is not known yet (no pictures in that order). **What waits:** B looks at the paused window and fixes the read for both titles; then H7-V6 again; PP-H3c and PP-H4 wait (`docs/memory/evidence/H7_V6_2026-11-17.md`).

**H7-D2 (2026-11-17): MET — what the paused window shows.** The duel title's starting screen is on the window after two frames; the only difference from a running window is RetroArch's "Paused." in a corner, and the reader's masking of that corner makes the read worse, not better. The four-player title's paused start reads with no frame at all, and the board's own start read it with more frames. Next: B's fix for both, then H7-V6 again (`docs/memory/evidence/H7_D2_2026-11-17.md`).

**H7-V6b (2026-11-18): T88 and T89 MET — a clean paused window, the hub's half.** On the bench, with RetroArch's own text off the mini game's window (queue AW), each title was prepared behind the board, paused at every second, and its starting screen read at once — about a second after its starting point was loaded, both titles, every time. The duel title held its ready for three minutes, took a go given before it was ready, came back from two practices by time and scored both ends; the four-player title came back from a practice and scored its results. No go loaded the game again; the users' files were unchanged. **What waits:** PP-H3c, the user alone with two pads at the TV (the onn must trust the hub's adb key again first); then PP-H4 (`docs/memory/evidence/H7_V6B_2026-11-18.md`).

**PP-H3c (2026-11-18): stopped after its bench half.** The hub passed its own gate — the board's checks and one held start of the duel title on the bench, paused, read at once, no reload, scored. The sitting at the TV did not start: the onn no longer accepts the hub's debugging key and shows no box to allow it, and the user stopped to look into that first. **What waits:** the onn's debugging trust, then PP-H3c again (`docs/memory/evidence/PP_H3C_2026-11-18.md`).

**PP-H3c, second try (2026-11-18): MET — one person, two pads, the board and the hub together.** With the onn trusting the hub again, the user played the board game with a pad in each hand to its hub mini games: every load screen held the game paused until the board said go, a practice could be left by Start or ran out on time, both real matches were scored and credited to the right player, Home and Resume worked mid-fight, and END closed everything. The users' files were unchanged. **Seen for B:** the sound dropped out for part of the second fight; the user asked for a "practice" banner on the TV. **What waits:** PP-H4, four people (`docs/memory/evidence/PP_H3C2_2026-11-18.md`).

**PP-H3d (2026-11-18): the sound now follows every switch — not met on paper by one switch.** The user alone with two pads played the board with its new sound, a practice with a band across the top of the TV, and a real match. After every switch the user played through, the onn's sound came back within about a second and stayed; the band showed in the practice only; the board's log, the practice, the match and its score all came out as planned. The one miss is the hub's own self-check, which ends its game before sound can arrive. Before the sitting the board was silent, because the PC side's new sound files had never been prepared on the hub; that was put right on the user's word. **What waits:** Cowork's word on that one read, then PP-H4 (`docs/memory/evidence/PP_H3D_2026-11-18.md`).

**The sound across a switch and a practice banner — built (queue AX, 2026-11-18).** PP-H3c was met: the board's screens, the hub's held order and the stream worked together with one person and two pads. Two things came back from the TV. "Audio was missing for half the fight": the onn's own heartbeat showed that after every hand-over between the board and a mini game the TV played no sound until the new game had run as long as the longest stretch already played, because the hub numbered each new stream's sound from zero and the onn ignores sound it thinks it has already played. On a real board night every mini game would have been silent. **Now** the hub carries the numbering on across a hand-over, so the new game's sound plays as it arrives; the TV app is unchanged. The user also said "it's hard to tell if we're in practice since they have the same screen so maybe a hub side banner at the top": a band reading "PRACTICE — press Start to go back" is now drawn across the top of the TV picture during a practice. It is added by the hub's encoder only, so the game's own window, which the hub reads, is untouched. Select stays held through practices, and the board's load screen is already up when a practice ends (`docs/memory/evidence/B143_PARTY_AUDIO_ACROSS_SWITCH_2026-11-18.md`, `B144_PARTY_PRACTICE_BANNER_2026-11-18.md`, `B145_PARTY_SMALL_THINGS_2026-11-18.md`). **What waits:** **PP-H3d**, the user alone with two pads for ten minutes, the sound read from the onn after every hand-over; **PP-H4** with four people (`docs/memory/handoffs/SESSION_B_DONE_2026-11-18AX.md`); a smoother feel to the hand-over itself (the second or so with no sound while the picture switches is still there); adoption, **only on the user's own go**.

**The band lower, the board prepared, an unseen practice — built (queue AY, 2026-11-18).** PP-H3d, the user alone with two pads, showed the sound back after every switch that could be read ("Everything worked as expected with sound"). It was recorded not met on one read only, a switch the task itself followed too quickly to read. The practice band was seen, "maybe a little too high, it was partially cut off". The TV app shows the whole picture, so the cut was the TV's own edge: the band now sits inside the picture's safe area, only as wide as its words. The board was silent at first because sounds pushed from the PC had never been prepared on the hub; now the hub checks the board's folder at each launch and has Godot prepare anything new first (a few seconds, only when needed). A practice ended within a second of starting no longer leaves the board waiting (`docs/memory/evidence/B147_PARTY_BAND_INSIDE_2026-11-18.md`, `B148_PARTY_BOARD_PREPARED_2026-11-18.md`, `B149_PARTY_UNSEEN_PRACTICE_2026-11-18.md`). **What waits:** **PP-H4**, four people with four pads, written afresh as one task (`docs/memory/handoffs/SESSION_B_DONE_2026-11-18AY.md`); the hand-over's own second or so with no sound; adoption, **only on the user's own go**.

**A practice is left by Select — built (queue AZ, 2026-11-18).** T89 starts its fight from the character screen only with Start, which used to end a practice; the user chose "Select/Share": now any pad's Select (Share) press, or the 90 s, ends a practice, and Start goes to the game as in a real one; the band says "PRACTICE — press Select (Share) to go back" and the board's load screen already says the same (the PC side) (`docs/memory/evidence/B151_PARTY_PRACTICE_LEFT_BY_SELECT_2026-11-18.md`). **What waits:** PP-H4 with these words (`docs/memory/handoffs/SESSION_B_DONE_2026-11-18AZ.md`); adoption, **only on the user's own go**.

**PP-H4 — four people, four pads: MET (2026-11-18).** The board at `674407d`, both bench flags for the task only. Part 1 on the bench and the streamed self-proof met; then four people played two rounds' ends in T89 and two duels in T88 from inside the board, each through the selection, the load screen with its ready check and a practice: every result the users' winner and the board's credit, five practices all left by Select with the band in exactly those, the sound back within 2 s of all 18 switches, the title paused at every held read, Home / RESUME and END clean; every file but T89's in-game save the same. The users want the host silent on every load screen (the PC side); the band "perfect", the sound "very nice, a little jarring during transitions" (`docs/memory/evidence/PP_H4_2026-11-18.md`). **What waits:** the host's voice and the board's second before the load screen (the PC side); the sound after the onn's Home (B); adoption, **only on the user's own go**.

**After PP-H4 — the switch's length, the sound after Home (queue BA, 2026-11-18).** PP-H4 was met with four people at the TV; the four said the band was "perfect" and the sound "worked very nicely, a little jarring during transitions", and after Home "audio lingered 15 seconds". The planned switches came in two lengths, 1.66-1.98 s and 3.48-3.61 s: the long ones were the old sound's stop waiting out 2 s for an audio capture stuck on its own pipe. Built behind the bench flags: a party's planned switch now stops the old picture and sound at once and starts the new sound before the encoder's check (expected ~1.0-1.4 s, the sound back within ~0.4-0.8 s); the launch row says whether the session's two keys were written. The sound after Home is the app's 12-s hold playing the board's sound, which the hub keeps sending. **What waits:** A's short solo check of the switch; the host's voice on the load screen and the second of bare board before it (the PC side); the sound after Home (the app's, or the hub's silence while the board is held paused); adoption, **only on the user's own go**.

**More mini games by one scripted path (queue BB, 2026-11-18).** The user's ask: "start just adding more and more duel/minj-games … deterministic scripts that streamline this … obviously not giving up accuracy or reliability for ease", and for four players "winner only for now". Built behind the bench flags: a tool that takes a title, known only by its code, through five stages — register (the user's saves collected), learn (the end-screen rules made and proved against T88's and T89's own numbers), bench (unattended, PP-H4 part 1's shape), solo (one person at the TV) and close — each one command and one verdict, a fixed task and prompt so no task is written per game; a title's result as data (`winner` or `places`). The first ten wait by code (T90-T99: PS1, N64, a PS2 and a GameCube one). **What waits:** A's first use on T88 (the switch's length and the PC side's quiet host proved on the onn), then the new titles one by one; a winner-only payout on the board (the PC side); PS1 four pads untried; PS2 and GameCube need a paused load and frame advance first; adoption, **only on the user's own go**.

**Before the tool runs alone (queue BC, 2026-11-19).** Cowork read the add-a-game tool and found five places a cheaper model running it alone could be misled; each is closed behind the bench flags: while a solo runs the hub offers only the title under test for its player count (so the board shows its one card), the read checks that the mini game played was that title, a switch too quick to hear is listed rather than failed, the game's own in-game saves are recorded rather than failed, and the lines suit one person with the pads, in the pads' own button words. A sixth command rehearses learn on a title already added, into a scratch rules folder — the first run of learn's real picture source; T88's kept saves lack a mid-match one, so the user makes one save for it. The board check's rare FAIL was the check's own counting, not the board. **What waits:** A's first use on T88 (register, learn, rehearse, solo, close: the switch's length, the keys, the PC side's quiet host on the onn); then new titles by the one line per code; adoption, **only on the user's own go**.

**The tool's first use (T88, 2026-11-19; queue BD).** The add-a-game tool took T88 — a title already added — through its stages with the user at the TV: register, learn, the solo (one person, one card, this title the only one played, its winner the hub's) and close all passed, and the switch between the board and the mini game is now proved on the onn at 1.06-1.32 s with the sound back within 0.6 s (it was 1.7-3.6 s). The host stayed quiet. The rehearsal of learn failed: the emulator was started without the hub's display. That is fixed — learn's pictures now come as the hub shows the game — and the rehearsal showed what a new title will need: each ending saved in two different matches when the endings differ only a little (T88's kept saves cannot meet learn's bar). **What waits:** the first new title by its code; the board's payout for a lone winner before any four-player `winner` title (the PC side); PS1 four pads; PS2 and GameCube (a paused load and frame advance first); adoption, **only on the user's own go**.

**More than one save per ending (2026-11-20; queue BE).** The rehearsal of T88 showed why one save per ending is not enough: when two end screens differ only in a small win tally, the tool cannot tell the tally from everything else that changed between the two saved matches (the characters, the cursor). Seen in two matches each, what changes with the match drops out and only what says who won stays. So a new two-player title now takes two saves of each player's win, each from a match with other characters or another stage, and when learning still falls short the tool says in one plain line which save to add next — at most four of each ending, and then that this game's end screen cannot show the hub who won, with what to try instead. The bars are the same every time. T88 needs two such saves from the user before its rehearsal can pass; its own rules are untouched.

**Every save read by rules that never saw it (2026-11-20; queue BF).** Learning could pass a game by who was playing rather than who won — nothing in the path read a match the rules had not learnt from. Now each saved win is set aside in turn, the rules learnt again without it, and that win must be read back as the right player's within two seconds; the rules the board uses are still learnt from every save. A game whose end screens look nearly alike now needs three wins of each player saved from different matches (one that looks clearly different, two), and the tool says in plain words when two saves look like the same match or a save looks like the other player's win. No bar was lowered.

**A winner read from the scores (2026-11-20; queue BG).** The first new title, T90, ends on a stats screen whose winner is the side with more points — no single look per winner to learn. A new result kind, `score`, reads it on the vision path: the session looks at two pictures of each saved final screen and passes in the two numbers; the tool checks every reading against the others and against the role, then learns where each side's number sits and the title's own digits from those saves, and reads every save back with a reader that never saw it. On the board the real numbers decide places, and a tie is a draw. A digit no save has shown is never guessed — the game waits — so a title needs its saves' final scores to share their digits; T90's four do not yet (1, 3, 8 and 9 appear once each). The task now stops at the questions, before any save, when a game shows its winner in a way the hub cannot read yet. No bar was lowered.

**Every digit, nothing hangs (2026-11-20; queue BH).** A score game's final screen often shows the whole line score, not just the final, so the session now reads every number on it, the tool checks that each side's quarters add up to its final, and the reader learns its digits from all of them. A game is added only when every digit from 0 to 9 has been read back by a reader that never saw the save showing it, so the board can read any final score. Should a final score still not be read at the TV, the mini game is given up at once instead of waiting fifteen minutes. Before the readings are accepted, the session takes one last look at every digit it read, set side by side, which catches a digit misread the same way everywhere. T90 needs one more saved match showing a 4 or a 6 (and a 1, 3, 7 or 8). No bar was lowered.

**Overtime counts, one match can teach a digit, and asking is rare (2026-11-21; queue BI).** T90's second run refused a match that went to overtime: it was the only save with an overtime number, and the tool took that for a misread although every row added up to its final. Now a column only one match fills is simply "shown only here", never a reason to read again, ask the user, or replace the save; at the TV the hub reads an overtime match's final like any other. A digit that one match shows several times now counts as learnt when each copy is read back by the others and the game draws its digits the same from match to match — measured on T90, where the same digit varies no more across matches than within one. The user is asked only when the session's own two readings of a match disagree twice or its numbers fail to add up twice, and then by the match (who won, the score, when and where it was saved), for the exact numbers in doubt, with the picture shown by Cowork. With these, T90 passes learn on the seven saves the user already made (checked in a scratch); no new match is needed. No bar was lowered.

**A word spelled by the player who lost (2026-11-21; queue BJ).** T91 is played in a mode where every miss earns a letter and the player who spells the word loses; its end screen is shot from wherever the match ended, so the background is different every time and the whole-screen reader could not learn it — it could not even tell the begin, because the mid-match screen is the same picture with other text in the middle. As the user set it out, the hub now reads only each player's letters in its corner: the tool finds the corners from the saves the session labels, learns the letters' colours and shapes, and trains on many made-up pictures of those same letters over other parts of the title's own screens until it reads every one it was not trained on; whether it passes is still decided only on the real saves. The user's own start (players and settings already chosen) serves as the begin. With this, T91 passes learn on the six saves the user already made (checked in a scratch); no new match is needed. Two players only; no bar was lowered.

**T90 and T91 added end to end (2026-11-21 / 2026-11-23).** T90 (`score`) and T91 (`letters`) each passed every stage — register, label, learn, bench, solo with the user at the TV, close; next, T92, a two-player sport whose scores stay low (queue BL: the user names the highest score, `--max-score`, and learn needs only the digits up to it).

**The front of the path rebuilt once (2026-11-24; queue BP, after Cowork's audit).** The user's five steps — three save slots; Code finds where the result is and what kind of game it is; the user collects what is needed and Code makes synthetic data for the gaps; train; test with PrivyParty — are now the tool's stages: `survey` (the session marks each player's result once, on the final screen's numbered boxes or a ruled grid, and confirms an enlarged cut-out; the regions are kept as numbers and nothing searches for them again), `label` on those regions only, `plan` (every symbol the result can show, how many real pictures show each, its last line the whole ask), `train` (templates from the regions' real glyphs, synthetic variants, and the user's rule that a symbol seen once counts when the title's font is rigid and every synthetic variant of it is read as itself). The rigidity bar, 0.0995, was set from T90 and T91 before T92 was looked at. On the new path T91 passes; T90 and T92 still need digits; their old rules are untouched. The hub keeps the pictures and readings of every score or letters mini game under the title's code (newest 200, both flags). Nothing adopted (`docs/memory/handoffs/SESSION_B_DONE_2026-11-24BP.md`).

**Carries over:** pads on the onn; hold-to-join for up to four; parity for anything shown on the onn; one flag, absent
= today; no project-supplied game content, so mini games match what the house has.

**Open (the user's):** which games become mini games.

**Parked, after the current ten PrivyParty games are added (the user, 2026-11-29): the hub comes back on its own after
a power cut.** First the hub's firmware power-on setting (power restored → on), read and set by the user, then the
pull-the-plug test: the hub boots unattended, the companion and the keeper come up, and the onn finds it with no hand
on the hub.

---

# Phase I — Home Infrastructure / Broader Plugin Expansion

**Status: FUTURE AFTER H**

PrivyHub expands from TV/media/games into a private local home-coordination
layer. Phase I builds on the secure remote/client foundation from Phase G rather
than inventing a second remote-access path.

## I1 — First-class plugin/provider architecture

Capabilities should be exposed once and callable from GUI, control API,
automation, voice, AI, and authorized remote sessions:

```text
games.launch()
vod.play()
tv.channel()
camera.show()
home.light.set()
home.scene.activate()
timer.create()
steam.launch()
```

Interfaces should invoke registered capabilities rather than duplicate device
logic.

## I2 — Home Assistant / device provider

Integrate mature local-first smart-home infrastructure rather than recreating
every protocol.

Potential capabilities:

- lights/switches;
- sensors;
- climate;
- scenes;
- blinds;
- Matter/Zigbee devices exposed by the home stack;
- automation state.

## I3 — Camera and microphone infrastructure

Treat cameras/microphones as explicit private device classes:

- local registration;
- live access;
- local recording where applicable;
- retention;
- local event/motion/audio metadata;
- explicit per-device permissions;
- no mandatory vendor cloud;
- intelligence layer separated from raw device access.

Microphones should support local deterministic/voice workflows without requiring
cloud transmission.

Remote camera/microphone access, if enabled, must reuse Phase G authentication,
authorization and transport boundaries.

## I4 — Storage / larger media server

Expand household storage:

- indexed media;
- larger DVD/VOD libraries;
- storage health;
- backup/maintenance;
- authorized optional remote streaming through the established Phase G boundary.

Storage capacity and compute sizing remain separate questions.

## I5 — Broader clients and household surfaces

Expand beyond the first onn/travel-client baseline:

- additional TV clients;
- handheld/docked use refinements;
- phone/tablet control surfaces;
- wall/control-panel clients;
- accessibility/alternate-input surfaces.

New clients reuse the established identity/session/permission model.

## I6 — Provider expansion

Expand providers beyond the initial Phase G Steam/external-compute work while
preserving one capability and permission model.

Potential areas:

- additional PCs;
- NAS/media services;
- local automation services;
- future local compute accelerators;
- specialized household devices.

## I7 — Home-infrastructure checkpoint

Acceptance:

- provider/plugin contracts are first-class;
- Home Assistant/device integration works locally;
- camera/microphone permissions are explicit;
- storage expansion preserves local-first behavior;
- broader clients reuse established identity/auth/session contracts;
- remote-capable features reuse Phase G rather than creating parallel exposure;
- clean checkpoint/push.

---

# Phase J — Local Intelligence / Voice / Privacy-Aware AI

**Status: FUTURE**

PrivyHub intelligence should be layered from deterministic/local to optional
external providers. No cloud AI provider is mandatory.

## J1 — Deterministic local automation first

Simple home behavior should remain explicit and inspectable:

```text
sensor/event
   ↓
local rule
   ↓
registered PrivyHub action
```

Examples:

- lights;
- timers;
- scenes;
- media controls;
- camera display;
- scheduled routines.

## J2 — Local voice foundation

Default path:

```text
wake word
   ↓
local speech/phrase recognition
   ↓
deterministic command registry
   ↓
validated plugin action
   ↓
local response/TTS
```

Core household commands must not require a cloud API.

## J3 — Small local intent model

A very small local model may map fuzzy language to constrained registered
actions.

Example:

```text
"make the living room a little darker"
        ↓
light.set_brightness(living_room, ...)
```

The model:

- sees a bounded action vocabulary;
- returns structured output;
- has no shell/device/network authority;
- fails safely;
- requires confirmation for sensitive actions;
- remains optional where deterministic matching is sufficient.

## J4 — Optional external AI provider abstraction

Allow a user to supply credentials for providers such as:

- OpenAI;
- Anthropic/Claude;
- other commercial APIs;
- user-hosted compatible endpoints;
- future local high-capability inference.

Potential provider capabilities:

```text
speech.transcribe()
language.interpret()
vision.describe()
vision.detect()
speech.synthesize()
```

Providers are plugins, not core dependencies.

## J5 — Privacy boundary / data-minimization policy

Cloud capability is **explicit opt-in** and should maximize local privacy even
when enabled.

Required principles:

- no silent local-failure → cloud-upload fallback;
- user-controlled API credentials;
- secrets stored separately from normal config/logging;
- per-provider and preferably per-device permissions;
- disclose what data type crosses the boundary;
- minimize payload before transmission;
- prefer local feature/event extraction over raw continuous media where
  sufficient;
- send only the minimum temporal/spatial/audio segment needed;
- redact/suppress unnecessary metadata;
- do not include unrelated household context;
- local-only modes remain available;
- provider outage never disables core home control;
- sensitive actions pass through the same local validation/permission layer;
- cloud models never receive arbitrary shell/device authority;
- AI/provider actions are auditable.

Possible user policies:

```text
home control       local only
basic voice        local only
general assistant  cloud allowed
camera analysis    off / event-only / explicit request
microphone cloud   off / push-to-talk / explicit request
```

## J6 — Privacy-aware camera/microphone intelligence

Preferred order:

```text
local deterministic event detection
        ↓
small local classifier/intent model
        ↓
optional external analysis of minimized selected data
```

Continuous microphone/camera feeds should not be exported merely because a cloud
provider is configured.

## J7 — Future first-party local LLM

Defer larger local open-weight inference until actual usage justifies the
hardware/cost.

It should plug into the same provider interface rather than create a parallel
control architecture.

## J8 — Local adaptive resource optimizer

Use machine telemetry to choose among bounded validated actions/profiles.

Progression:

```text
deterministic rules
      ↓
rolling statistics / adaptive thresholds
      ↓
simple lightweight models where useful
      ↓
more sophisticated ML only if evidence justifies it
```

Inputs may include CPU/RAM, hardware video engine, network/FEC, decoder state,
storage I/O, thermal state, active services, client capabilities, and concurrent
workloads.

Every adaptive decision remains diagnosable.

---

# Cross-cutting architecture rules

## Local-first, not necessarily local-only

Core operation must not require:

- cloud availability;
- subscription;
- metadata provider;
- external AI;
- remote authentication;
- vendor smart-home cloud.

Optional external providers are explicit additions.

Remote access is optional. Core local operation must not depend on an overlay,
travel router, WAN path, or remote authentication service being available.

## Network trust and remote authorization boundary

The home Opal defines the PrivyHub network/trust domain. The ordinary household
network is upstream connectivity only.

A secure overlay protects transport; it does not by itself authorize PrivyHub
actions. Remote sessions must pass the local PrivyHub identity/permission layer.

Source/request address is routing evidence, not durable client identity.

## User-owned content boundary

PrivyHub does not supply copyrighted/proprietary game content.

User ROMs/ISOs/BIOS/firmware remain runtime/user data:

- outside Git;
- outside support bundles;
- imported through explicit tooling;
- not silently fetched;
- not silently replaced.

## Privacy boundary is explicit

A local failure must never silently send microphone audio, camera images,
household state, filenames, or other private data to an external provider.

## Models request actions; they do not control the machine

Local or cloud models may request registered PrivyHub actions.

The local policy/permission layer remains authoritative.

## Diagnostics first

Dynamic behavior must explain why it changed.

Use:

```text
one narrow hypothesis
      ↓
one targeted diagnostic
      ↓
fresh evidence
      ↓
inspect raw measurements
      ↓
one coherent change
```

## Preserve validated subsystems

Do not disturb stable video/audio/controller/storage/media paths for unrelated
work.

## Capability-driven architecture

Avoid hard-coding assumptions about one PC/router/client.

Features and stream/emulator tiers should be enabled from measured capability.

## Fail closed

If identity, readiness, save integrity, import integrity, capture scope, or
permission cannot be established, preserve the data/session rather than guessing.

## Checkpoint discipline

At every meaningful milestone:

- update durable memory;
- preserve curated runtime evidence;
- run deterministic validation;
- checkpoint cleanly;
- push only after local state is proven.

---

# Near-term decision gates

## Gate 1 — Phase C telemetry

> **Superseded (2026-11-03):** passed: the C2 telemetry came first, and live adaptive bitrate is adopted line 1 (C3-L4); Phase C closed 2026-10-05 — see docs/memory/evidence/C7_D8_CHECKPOINT_2026-09-30.md.

Do not implement adaptive bitrate until the telemetry can distinguish:

- healthy path;
- capacity pressure;
- random loss;
- burst/jitter pathology;
- decoder starvation.

## Gate 2 — Phase D Live TV data model

> **Superseded (2026-11-03):** Phase D is done (the D5 TV / media closeout, 2026-09-17); the channel-identity work this gate guards is F4 / F5, and no Phase F record exists yet, so the rule now stands for Phase F — see docs/memory/CURRENT.md.

Do not polish the guide UI around unreliable channel/EPG identity.

First establish canonical channels, normalization, matching, refresh, and
diagnostics.

## Gate 3 — Linux backend selection

> **Superseded (2026-11-03):** passed: the Linux backends were set in Phase D, and Phase E has been active since 2026-10-05 — see docs/memory/evidence/C7_D8_CHECKPOINT_2026-09-30.md.

Before Phase E implementation, define the Linux equivalents for capture,
hardware encoding, source audio, input injection, service lifecycle, and
diagnostics while preserving stable behavioral contracts.

## Gate 4 — Linux acceptance

> **Superseded (2026-11-03):** passed: the Linux system was accepted at the D8 checkpoint (D7 complete 2026-09-28) before Phase E — see docs/memory/evidence/C7_D8_CHECKPOINT_2026-09-30.md.

Do not start hardware shrinking until the Linux system is functionally correct
and runtime validated.

## Gate 5 — Resource measurement quality

Do not select Prototype 2 from superficial aggregate CPU percentages.

Use whole-system measurements and hardware-acceleration evidence.

## Gate 6 — Remote foundation readiness

Do not begin Phase G WAN implementation until:

- Linux-native PS1-and-below core is functionally validated;
- Phase F resource/capability work is complete enough to avoid confusing host
  exhaustion with WAN failure;
- the deferred UDP suite has been replayed on the representative Linux + home
  Opal + onn path;
- Phase C telemetry/adaptation contracts are available for reuse.

Do not treat Tailscale, a specific travel-router model, or source IP as the
permanent architecture contract.

## Gate 7 — User-content import

Before enabling new N64/GameCube/PS2 libraries, validate the USB/removable-media
import path, idempotence, hashing, target mapping, and failure behavior.

## Gate 8 — Extended emulation

Do not allow N64/GameCube/PS2 to raise the Core minimum before incremental cost
is measured against the optimized Phase F baseline.

Run heavier-emulator local validation first, then regress over the established
Phase G remote contract rather than redesigning remote access per emulator.

## Gate 9 — Cloud AI

Do not add an external AI provider without:

- explicit opt-in;
- credential boundary;
- per-capability privacy model;
- data minimization;
- no silent fallback;
- local action validation.

## Gate 10 — Larger local AI

Do not make a substantial local LLM a base hardware requirement without product
evidence that justifies it.

---

# Immediate sequence

> **Superseded (2026-11-03):** this diagram's letters predate the phase table (it names D "Media", E "Linux Migration", F "Optimization"); the work ran A, B, C, D-BASE, the rest of C on Linux, then E, with the G track under way since 2026-10-15 and Phase F not started — see §0 and docs/memory/CURRENT.md.

```text
A COMPLETE / PUSHED
        ↓
B COMPLETE / PUSHED
        ↓
C Adaptive Streaming
  C1 profiles
  C2 telemetry
  C3 adaptive bitrate
  C4 FEC decision
  C5 1080p characterization
  C6 generalized source abstraction
  C7 checkpoint
  (all designed for future Phase G WAN reuse)
        ↓
D Media / VOD / Live TV
  local library polish
  channel normalization
  EPG/guide rebuild
  checkpoint
        ↓
E Linux Migration
  HP 805 G6
  Linux-native A/V/input/server
  PS1-and-below parity
  Linux + home Opal + onn UDP replay
  checkpoint
        ↓
F Linux Optimization / Resource Characterization
  freeze PS1-and-below
  measure
  optimize
  measure again
  derive capability envelope
  select Prototype 2
        ↓
G Secure Remote Access / Portable Client Foundation
  corrected trust topology
  overlay-provider abstraction
  travel-router trusted LAN
  application auth/session identity
  off-site onn PS1-and-below
  WAN telemetry/adaptation
  handheld when available
  Steam/external compute
  adverse-network characterization
        ↓
H User Content + Extended Emulation
  safe USB import
  N64
  GameCube
  PS2
  local + remote regression
  capability tiers
        ↓
I Home Infrastructure / Broader Plugins
  Home Assistant/devices
  cameras/microphones
  storage
  broader clients
  provider expansion
        ↓
J Local Intelligence / Voice / AI
  deterministic local control
  local voice
  small local intent model
  optional OpenAI/Claude/other providers
  privacy-aware camera/microphone analysis
  future local LLM
  bounded adaptive optimizer
```

---

## Guiding statement

PrivyHub should be designed around the smallest reliable **Linux-native,
local-first core** that can deliver the validated household experience with
appropriate headroom.

Optional capabilities should scale upward:

```text
CORE
  media / Live TV / local services
  PS1-and-below
  normal native streaming
  deterministic local home control
  basic local voice

EXTENDED
  stronger stream profiles
  secure remote/portable-client foundation
  N64
  additional concurrency

ENHANCED
  selected GameCube / PS2
  heavier local processing

OPTIONAL EXTERNAL COMPUTE
  existing gaming PC / Steam
  user-enabled cloud AI providers

FUTURE LOCAL AI
  stronger local open-weight inference
```

The HP EliteDesk 805 G6 exists to establish and optimize the Linux reference
with enough headroom to avoid confusing migration failures with minimum-hardware
limits.

Prototype 2 should be selected only after Phase F produces evidence for a
cheaper, appropriately sized alpha appliance.

## D-072 execution sequencing clarification

> **Superseded (2026-11-03):** done as written: C resumed on Linux (2026-09-23) and closed 2026-10-05, then Phase E; the G track then started ahead of F (G1-S1, 2026-10-15) — see §0.

Phase C is **paused at the Windows boundary, not complete**.

After Phase D establishes the Linux-native baseline, return to the remaining
Phase C work on Linux before Phase E resource characterization:

- C3 automatic bitrate controller using the actual Linux actuator capability;
- C4 adaptive FEC or explicit evidence-backed deferral;
- C5 1080p60 capability characterization;
- C6 generalized native source abstraction;
- C7 final Phase C acceptance/checkpoint.

Authoritative execution order:

`D Linux baseline -> resume remaining C on Linux -> E Linux characterization -> F media/VOD/Live TV -> G remote`

The Windows 5500/6000/7000 ladder and restart-actuator evidence are retained as
development evidence, not universal Linux constants.
