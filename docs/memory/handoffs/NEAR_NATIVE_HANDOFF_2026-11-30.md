# PrivyHub Development Handoff — Near-Native Local Streaming

**Date:** November 30, 2026  
**Status:** Research, architectural review, and proposed development direction  
**Priority:** Local gameplay quality, responsiveness, and sustained reliability

---

# 1. Objective

I want PrivyHub to reach a level of local game-streaming performance where someone playing a game at home cannot ordinarily tell that the game is being streamed from another machine.

This should be a fundamental quality standard for PrivyHub, not merely an optional optimization.

For PS2 and below, assuming the emulator itself is running at full speed, there should be no fundamental computational or networking reason that prevents us from achieving an essentially native gameplay experience on a healthy home network.

The desired experience includes:

- Consistent frame presentation.
- No noticeable frame drops or stuttering.
- No visible tearing or compression corruption.
- No audible interruptions.
- Minimal additional controller latency.
- Consistent responsiveness.
- Reliable four-player gameplay.
- Sustained performance over several hours.
- No need for routine manual recovery or stream restarts.

The goal is not simply to make the diagnostics report 60 FPS. The goal is to make the actual gameplay experience indistinguishable, or as close as practically possible, from a console connected directly to the television.

Remote streaming remains important, but the home experience should establish the quality ceiling and reference baseline.

# 2. Instructions for the Next Chat

This handoff contains preliminary research, interpretations of recent repository evidence, and potential engineering directions.

**Do not treat it as an approved implementation plan.**

Your task is to:

1. Inspect the current local repository and durable development memory.
2. Examine the latest raw session data and runtime evidence available locally.
3. Critically evaluate the observations and proposals in this handoff.
4. Identify incorrect assumptions, duplicated investigations, superseded findings, and missing technical information.
5. Research how established low-latency streaming implementations solve comparable problems.
6. Refine the proposed performance targets based on the actual hardware, architecture, and measurements.
7. Develop a coherent, evidence-driven optimization roadmap.
8. Present that refined plan before making substantial production changes.

You have access to more detailed local information than the chat that produced this handoff. Use that information to improve the analysis rather than simply executing the recommendations below.

Challenge the conclusions wherever appropriate.

Do not restart investigations that were previously resolved unless the new evidence specifically warrants reopening them.

---

# 3. Repository and Project Memory

Repository:

https://github.com/trottar/onn-stream-test

The local working tree is authoritative. GitHub is a synchronized checkpoint and historical reference, not necessarily the newest implementation.

Begin by examining:

- `docs/memory/CURRENT.md`
- `docs/memory/MEMORY.md`
- `docs/memory/handoffs/CURRENT_HANDOFF.md`
- `docs/ROADMAP.md`
- `docs/KNOWN_ISSUES.md`
- Relevant recent evidence, architecture, investigation, and decision files.
- Latest local commits and uncommitted changes.

Particularly relevant evidence:

- `ONN_FRAME_PACE_2026-11-30.md`
- `ONN_CONFIRM_D_2026-11-30.md`
- `ONN_GUARD_2026-11-30.md`
- `B240_ONN_ON_C_AND_WHAT_THE_EYE_SEES_2026-11-30.md`
- `B237_DEVICE_AND_ONE_BUILD_GROUNDWORK_2026-11-30.md`
- `B232_KEEP_RAW_STEP_HOLD_PRESS_TIMING_2026-11-29.md`
- `B226_SESSION_REVIEW_2026-11-29.md`
- `D_BASE_CLOSEOUT_2026-09-23.md`
- `B2_HOST_ON_OPAL_2026-09-21.md`
- Previous LINK-R1 network-band investigations.
- Previous capture, encoder, packet-loss, decoder, and audio investigations.

Relevant diagnostic infrastructure includes:

- `tools/session_review.py`
- `tools/frame_pace_read.py`
- `tools/diag_read.py`
- `tools/diag_check.py`
- `tools/e1_suite.py`
- `logs/session_review/raw/`
- `logs/session_review/sessions.jsonl`
- `logs/games/native_frame_sizes.jsonl`
- `logs/games/native_stream_heartbeat.log`
- `logs/games/native_stream_recovery.log`
- `logs/games/decoder_sessions/`
- `~/privyhub_diag/`

Determine the actual current availability and schema of each source before using it.

# 4. Current Architecture and Development State

The following is based on the synchronized repository inspected on November 30. Verify against the local working tree.

## Hardware

Reference hub:

- HP EliteDesk 805 G6 Mini.
- AMD Ryzen 5 PRO 4650G.
- 16 GB RAM.
- Linux-native server.
- Hardware-accelerated video encoding.

Clients:

- Walmart onn Android TV device.
- Android tablet.
- Shared Android streaming implementation with device-specific settings where necessary.

Home network reference topology:

```text
Linux hub
    |
    | Ethernet
    |
Home Opal router
    |
    | Wi-Fi
    |
onn / Android clients
```

The PrivyHub network remains an independent trust domain.

The ordinary household network is upstream connectivity and should not become part of the PrivyHub trust domain.

## Streaming architecture

The established reference profile includes:

- H.264.
- 1280 × 720.
- 60 FPS.
- 7 Mbps upper reference bitrate.
- GOP of 15.
- 8+1 FEC.
- 90,000-byte encoded-frame cap.
- Native UDP-based streaming.
- Opus audio in the currently adopted configuration.
- Live bitrate adaptation.
- In-place bitrate transitions.
- Existing link-recovery and state-preservation mechanisms.
- Android hardware decoding.

The current PS1 source rendering configuration includes a higher-resolution source.

Do not assume every emulator uses identical capture or encoding parameters.

## Development status

The synchronized repository indicates:

- Phase C streaming architecture is closed.
- The original Linux baseline is closed.
- The remote foundation is closed at its current checkpoint.
- Extended emulation Phase H reached its checkpoint.
- PS2, N64, and GameCube support have been enabled.
- Feature parity, PrivyParty, and handheld work remain active.
- Phase E resource characterization remains active, with several subdivisions already completed.

The original September roadmap and Linux-port audit are historical references. They do not represent the complete current state.

## Latest adopted streaming state

At the inspected November 30 checkpoint:

- Twenty-one companion environment lines are adopted.
- APK E, `990770b1…`, is installed on the onn.
- `debug.privyhub.frame_pace=1` is selected.
- The frame-pacing experiment did not satisfy its formal acceptance rule, but the user preferred the smoother configuration.
- The frame-pacing debug property is cleared by an onn reboot.
- Shown-frame pacing and press-timing instrumentation are enabled.
- The tablet remains on a different APK.
- The TV loss guard defaults to off in the newer shared-client implementation.

Do not alter these settings until you understand the latest local state and experimental history.

---

# 5. Most Important Recent Findings

## 5.1 The hub is probably not the primary performance bottleneck

The B237 device-specific session analysis separated onn and tablet sessions.

| Metric | onn | Tablet |
|---|---:|---:|
| Play sessions | 186 | 159 |
| Recorded gameplay | 14.1 hours | 10.0 hours |
| Median late frames/minute | 6.99 | 0.0 |
| p90 late frames/minute | 15.8 | 1.5 |
| Sessions classified as bad | 55 | 4 |
| Sessions of at least 5 minutes classified as bad | 2/50 | 0/34 |
| Hub classified as on time | 186/186 | 159/159 |

Of the onn's 55 bad sessions:

- 40 were attributed to the onn.
- 15 were attributed to the link.
- None were attributed to the hub under the existing classifier.

This suggests the client or its delivery path is an important limitation.

However:

- The two devices were not tested under identical conditions.
- Most tablet sessions were remote sessions.
- Only seven tablet sessions in this corpus were at home.
- The devices have different hardware decoders.
- The devices used different APKs and settings.
- Session lengths affect the statistics.
- Startup effects disproportionately influence short sessions.
- The existing classifier may not represent perceptible gameplay quality adequately.

Do not conclude from these results alone that the onn hardware must be replaced.

The data instead provides an opportunity to isolate what the tablet is doing better.

## 5.2 Emulator speed remains insufficiently measured

The B240/B241 analysis found that the hub was generally delivering approximately 60 encoded frames per second during the relevant PS2 session.

Host CPU, encoder utilization, load, and temperature were within their usual ranges.

However:

**The hub producing 60 encoded frames per second does not establish that the emulator itself is producing correctly timed game frames at full speed.**

PCSX2 emulator speed is not adequately captured by the existing host telemetry.

Repeated source frames can be encoded at 60 FPS while the emulator itself is struggling.

The existing small-frame instrumentation may help identify repeated or unchanged content, but small frames alone cannot distinguish intentional static content from emulator stalls.

The next chat should examine whether source-level frame timing and actual emulator speed can be measured reliably.

## 5.3 Recent frame-pacing experiments were heavily confounded by packet loss

November 30 PS2 experiment:

| Setting | Packet loss/min after FEC | Subjective experience |
|---|---:|---|
| Two-refresh pacing | 194 | Rough |
| Pacing off | 41 | Mostly smooth |
| One-refresh pacing, first stream | 1,313 | Unplayable |
| One-refresh pacing, second stream | 21 | Smoothest |

The one-refresh setting produced both the worst and best experiences.

Backing out to the menu and returning to the game reduced the measured loss rate from approximately 1,313 to 21 packets per minute.

This is approximately a 63-fold difference with the same frame-pacing setting.

Important implications:

- Frame pacing alone cannot explain the variation.
- The stream restart may have changed something important.
- The underlying delivery conditions were not consistent across experimental arms.
- Packet loss and perceived roughness were associated in this small experiment.
- A controlled test is needed before selecting a permanent pacing implementation.

The experiments were short, with one run per condition and incomplete pre-registered durations.

The formal result remains **NOT SETTLED**.

## 5.4 Presentation timing is distinct from decoder throughput

The onn was operating at approximately 59.9402 Hz.

The latest presentation instrumentation found large numbers of:

- Missed display refreshes.
- Frames not shown.
- Irregular display gaps.
- Empty presentation beats.
- Dropped frames within the pacer.

The pacing mechanism substantially reduced the number of frames never shown, but it could not reliably provide a frame at each presentation opportunity.

This suggests that a presentation scheduler cannot compensate fully for irregular upstream delivery.

The difference between 60 FPS and 59.94 Hz should be handled correctly, but it cannot by itself explain hundreds of irregular events per minute.

## 5.5 Loss concealment introduces its own trade-offs

The prior loss guard could hold the last displayed frame instead of allowing visible corruption.

One recorded session contained:

- Nine loss-guard episodes.
- Ninety-nine held frames.
- A maximum hold of 424 ms.

The possible choices are therefore not simply good versus bad.

They include:

- Brief visible corruption.
- Brief display freeze.
- Dropped frames.
- Waiting for a recovery frame.
- Additional buffering.
- Stream recovery.

The objective should be to remove the underlying loss and improve recovery speed, rather than merely selecting the least objectionable failure presentation.

The subsequent ONN_GUARD experiment did not establish the guard as the sole cause of the reported frame drops.

---

# 6. Current Latency Measurements

The November 30 D confirmation test measured 608 controller presses during a PS2 LAN session.

| Stage | Median latency |
|---|---:|
| Controller send wait | 18.6 ms |
| Controller uplink | 5.5 ms |
| Host input application | 0.09 ms |
| Input application to capture | 7.6 ms |
| Capture to forwarding | 23.6 ms |
| Video downlink | 5.5 ms |
| Receive to shown | 12.4 ms |

Measured application press-to-shown:

- p50: 68.1 ms.
- p95: 106.0 ms.

These numbers are useful because they begin decomposing the latency instead of treating streaming as a single black box.

The two largest reported software intervals are:

1. Controller send wait.
2. Capture-to-forwarding.

At 60 FPS, a frame lasts approximately 16.67 ms.

These two intervals warrant particular attention.

## Measurement limitations

Before optimizing them, verify precisely what each timestamp represents.

In particular:

- Are the host and client clocks synchronized adequately?
- How are uplink and downlink latency estimated?
- Does capture-to-forwarding include encoder processing, frame-period waiting, queueing, or timestamp attribution artifacts?
- Does controller send wait include operating-system input batching?
- Does the press stamp actually identify the first game frame responding to the input?
- How does an in-place bitrate transition affect timing attribution?
- Does the display timestamp represent actual visible presentation or a compositor event?

The current measurement does not fully include:

- Physical controller radio latency.
- The original game's input-processing latency.
- Television processing.
- Actual photon emission.

Do not describe the measured press-to-shown value as a complete physical input-to-photon measurement.

Individual stage medians should not be added together and treated as the measured end-to-end median.

---

# 7. Historical Investigations That Must Be Respected

Previous work has already identified and addressed several important problems.

The durable memory records:

- The encoder's large-frame tail was a significant packet-loss mechanism.
- A 90 KB encoded-frame cap reduced video loss substantially.
- The audio startup burst was addressed.
- Audio cushioning and redundancy reduced starvation.
- Sender-pacing experiments over previously tested ranges did not explain the main loss mechanism.
- Linux host Ethernet connectivity to the home Opal was established.
- The previous synthetic UDP pathology was paused and had not been observed after the B2 topology change.
- Live bitrate adaptation was implemented.
- Bitrate transitions were moved onto the existing stream.
- Recovery and save-preservation behavior were extensively validated.
- Fixed 8+1 FEC was retained through the previous Phase C decision.
- Previous 1080p characterization was closed with explicit limitations.

The earlier Linux Realtek `rtw88` power-management and UDP-buffer failures are historical.

They should not be assumed to explain the November problems.

The previous audit reported thousands of Linux UDP send and receive errors, but the later network topology and streaming implementation supersede that environment.

Reopen any of these investigations only if the new measurements demonstrate a relevant failure or untested mechanism.

---

# 8. External Research Directions

Research established real-time streaming systems for applicable engineering methods.

Do not replace PrivyHub's native architecture simply because another implementation exists.

The following are research candidates rather than recommendations already proven appropriate for PrivyHub.

## 8.1 Sunshine and Moonlight

Investigate:

- Linux GPU-native capture.
- VA-API encoding.
- Low-latency encoder configuration.
- Frame pacing.
- Decoder queue management.
- Video packetization.
- FEC implementation.
- Keyframe requests.
- Reference-frame invalidation.
- Controller event transmission.
- Network feedback.
- Recovery after packet loss.

Primary references:

- https://github.com/LizardByte/Sunshine
- https://github.com/moonlight-stream/moonlight-android
- https://github.com/moonlight-stream/moonlight-common-c

The goal is to learn from mature implementations without restoring them as mandatory PrivyHub dependencies.

## 8.2 Android media and display architecture

Investigate:

- MediaCodec low-latency capabilities.
- Hardware-specific decoder behavior.
- Input and output buffer scheduling.
- Surface presentation timestamps.
- Choreographer.
- Display refresh-rate synchronization.
- Android Frame Pacing.
- SurfaceFlinger and BufferQueue behavior.
- Android thread scheduling.
- Low-latency audio playback.

Primary references:

- https://developer.android.com/reference/android/media/MediaCodec
- https://developer.android.com/games/sdk/frame-pacing
- https://source.android.com/docs/core/graphics

Determine whether the Realtek decoder is fundamentally limited or whether the surrounding Android implementation is introducing avoidable irregularity.

Do not assume that enabling an advertised low-latency mode will automatically solve output stalls. Previous PrivyHub experiments already established that decoder time and output-gap time are not interchangeable.

## 8.3 Linux capture and encoding

Investigate:

- X11 capture timing.
- FFmpeg queueing and buffering.
- VA-API encoder pipeline depth.
- Encoder rate control.
- Hardware frame surfaces.
- DMA-BUF.
- DRM/KMS capture.
- GPU-native color conversion.
- Zero-copy or reduced-copy pipelines.
- Encoder synchronization.
- Keyframe-size management.

Primary references:

- https://ffmpeg.org/documentation.html
- https://github.com/intel/libva
- https://docs.kernel.org/driver-api/dma-buf.html

Investigate whether the existing capture-to-forwarding interval is reducible without replacing the validated generic capture architecture.

## 8.4 Real-time transport

Research:

- RTP and RTCP feedback.
- Picture Loss Indication (PLI).
- Full Intra Request (FIR).
- Selective retransmission.
- Deadline-aware packet recovery.
- Burst-loss-resistant FEC.
- Packet interleaving.
- Congestion classification.
- Socket overflow reporting.
- Kernel transmit and receive timestamps.
- Queueing delays and packet bursts.

Primary references:

- RFC 4585.
- RFC 5104.
- RFC 4588.
- https://docs.kernel.org/networking/timestamping.html
- https://man7.org/linux/man-pages/man7/socket.7.html

Do not implement a new transport protocol before establishing what the current one is failing to accomplish.

## 8.5 Research questions

For every technique, determine:

- Is this already implemented in PrivyHub?
- Was it previously tested and rejected?
- Does it address an observed mechanism?
- Is it compatible with the current encoder and decoder?
- Does it benefit the home path?
- Does it preserve remote-streaming compatibility?
- What new latency, bandwidth, complexity, or security cost does it introduce?
- Can it be tested behind a reversible flag?

The preceding chat identified these as promising external research directions. A complete source-level comparison and verification of upstream implementations remains to be performed.

---

# 9. Proposed Engineering Directions

These are hypotheses and candidates. Refine, reorder, reject, or expand them based on local evidence.

## A. Frame-level hitch attribution

**Suggested priority: Highest**

Move beyond session averages and determine where each perceptible interruption originates.

Possible failure stages:

```text
Emulator rendering
        ↓
Source-frame availability
        ↓
Capture
        ↓
Color conversion
        ↓
Hardware encoding
        ↓
Packetization / FEC
        ↓
Host transmission
        ↓
Network delivery
        ↓
Android packet reception
        ↓
Frame reconstruction
        ↓
MediaCodec input
        ↓
MediaCodec output
        ↓
Presentation scheduler
        ↓
Android compositor
        ↓
Television
```

For significant interruptions, attempt to identify the first stage at which timing became abnormal.

Potential signatures:

| Signature | Candidate mechanism |
|---|---|
| Emulator frame already late | Emulator/source problem |
| Capture missing expected frame | Capture scheduling |
| Encoder completion late | Encoding or synchronization |
| Frames emitted in bursts | Host buffering or packetization |
| Host regular, packet arrival irregular | Network or receive-side scheduling |
| Packets received, reconstruction incomplete | Loss/FEC problem |
| Complete frames queued, output late | Decoder problem |
| Decoder output regular, display irregular | Presentation/compositor problem |
| Last frame held intentionally | Recovery or loss-concealment policy |

Use existing logs first.

Only introduce instrumentation necessary to distinguish mechanisms that cannot currently be separated.

A useful final result would be a per-event timeline showing the first abnormal boundary, the duration, and the downstream consequences.

The most important question is whether the large number of missed display beats originates upstream of the pacer or within the presentation pipeline itself.

## B. Controller transmission optimization

**Suggested priority: High**

Investigate the reported 18.6 ms median controller send wait.

Determine whether it originates from:

- Periodic state-transmission scheduling.
- Android input batching.
- Input-thread scheduling.
- Synchronization or locking.
- Queueing.
- Controller event coalescing.
- Timing-measurement semantics.

One potential architecture is:

```text
Meaningful input change
        ↓
Immediate state transmission

Periodic heartbeat
        ↓
State reconciliation
```

Immediate input transmission may reduce latency while preserving the existing periodic full-state refresh.

However, inspect the current implementation before proposing changes.

Any optimization must preserve:

- Short presses and releases.
- Analog input.
- Four-player input.
- Sequence ordering.
- Packet-loss tolerance.
- Disconnect recovery.
- Neutral-state handling.
- Existing controller safety mechanisms.

A preliminary target is an application-side controller send wait of 5 ms or less under healthy conditions, if supported by the actual implementation and measurement definition.

## C. Capture-to-forwarding optimization

**Suggested priority: High**

The latest measurement reported 23.6 ms median capture-to-forwarding.

Decompose this interval into:

- Capture waiting.
- Frame acquisition.
- Memory copies.
- Color conversion.
- Encoder submission.
- Encoder processing.
- Encoder output synchronization.
- Packetization.
- Transmission queueing.

Potential optimization candidates:

| Method | Expected purpose |
|---|---|
| Existing capture optimization | Remove avoidable scheduling delay |
| Queue-depth reduction | Reduce frame age |
| Reduced memory copying | Improve efficiency |
| GPU-native capture | Avoid CPU transfers |
| DMA-BUF integration | Enable reduced-copy pipelines |
| Emulator-integrated capture | Potentially bypass desktop capture |

Prefer improving the existing generic path first.

Emulator-specific capture should not become mandatory unless the evidence establishes a major benefit unavailable through generic approaches.

## D. Controlled onn-versus-tablet comparison

**Suggested priority: Very high**

The historical corpus strongly suggests client-dependent behavior, but the comparisons are confounded.

Design a matched test using:

- The same hub.
- The same game and save.
- The same capture and bitrate profile.
- The same application source revision where practical.
- The same relevant client settings.
- The same network conditions.
- The same controller count.
- Comparable test duration.
- Comparable game actions.

Compare:

- Packet arrival timing.
- Post-FEC loss.
- Complete-frame delivery.
- Decoder processing.
- Decoder output cadence.
- Presentation cadence.
- Input latency.
- Audio continuity.
- Subjective experience.

Do not test simultaneous competing streams unless specifically investigating concurrency.

This should help determine whether the difference is primarily:

- Client networking.
- Hardware decoding.
- Android scheduling.
- Display presentation.
- Device-specific application behavior.
- Network location or RF conditions.

A different decoder does not necessarily imply that the onn is incapable of meeting the desired target.

## E. Investigate why restarting a stream improves performance

The November 30 one-refresh experiment is particularly interesting because performance changed dramatically after backing out and returning.

Determine what the operation actually resets:

- Receiver socket.
- Socket queues.
- Decoder instance.
- Surface.
- Presentation scheduler.
- FEC state.
- Sequence-number tracking.
- Encoder state.
- Adaptive controller.
- Stream identity.
- Recovery state.
- Network configuration.

Inspect the exact lifecycle path and compare telemetry immediately before and after the restart.

Do not conclude that any particular reset is responsible without isolating it.

The result could reveal a persistent bad state that ordinary adaptation does not detect or correct.

## F. Faster video-loss recovery

The reference GOP is 15 frames, corresponding to approximately 250 ms at 60 FPS.

A damaged reference frame may cause visible corruption or freezing until a usable recovery frame arrives.

Investigate whether the existing system could improve recovery through:

- Immediate feedback.
- On-demand keyframes.
- Reference-frame invalidation.
- Deadline-aware retransmission.
- Faster incomplete-frame abandonment.
- Improved FEC placement.

Determine which capabilities already exist in the current implementation.

Important constraint:

Large encoded frames have previously contributed to packet loss.

Any on-demand recovery frame must respect the established frame-size and transport constraints.

Do not create a recovery mechanism that causes a second congestion event.

## G. Home network reliability

Preserve Wi-Fi as an intended client capability.

The hub is already intended to be connected directly to the home Opal by Ethernet.

Historical LINK-R1 evidence indicated a substantial improvement when switching from 2.4 GHz to 5 GHz.

One recorded 5 GHz window contained:

- Zero uplink silences of at least 250 ms.
- Zero hitch seconds.

The corresponding 2.4 GHz observations were substantially worse.

Research and measure:

- Current Wi-Fi band.
- Channel utilization.
- Airtime contention.
- Retransmission behavior.
- Radio power management.
- Router queueing.
- Packet burst behavior.
- Multiple Bluetooth controllers sharing nearby spectrum.
- Network conditions during long sessions.
- Background household traffic.

A temporary wired-client comparison, if available, could serve as a diagnostic control.

However, Ethernet-only client operation is not the desired solution.

Do not require replacement networking hardware without representative evidence.

Do not weaken network isolation to improve performance.

Never request that the user paste or disclose IP addresses.

## H. Presentation scheduler refinement

Once upstream delivery behavior is understood, investigate a deadline-aware presentation scheduler.

Desired characteristics:

- Alignment with the actual display refresh rate.
- Bounded frame queue.
- Predictable presentation delay.
- Rejection of stale frames.
- Correct handling of 59.94 versus 60 FPS.
- No long-term clock drift.
- No accumulating latency.
- Minimal visible interruptions.

Compare:

- Immediate presentation.
- One-refresh pacing.
- Two-refresh pacing.
- Adaptive deadline-based presentation.

Do not choose a setting solely because it produces the lowest count in one pacing statistic.

The November 30 experiment demonstrated that objective presentation counts and subjective experience can disagree when upstream loss varies.

## I. Adaptive optimization

The current system already has bitrate adaptation and a starvation-based step-up hold.

Investigate whether the controller correctly distinguishes:

- Network congestion.
- Random packet loss.
- Burst loss.
- Decoder starvation.
- Decoder overload.
- Presentation failure.
- Encoder backlog.
- Emulator slowdown.

Reducing bitrate should not be the default response to a decoder or presentation problem.

Increasing FEC should not be the default response to congestion.

The historical B237 analysis did not establish that higher bitrate rungs cause more late frames on the onn.

Any new controller should use evidence specific to the failure mechanism.

---

# 10. Proposed Local Gameplay Acceptance Standard

Provisionally name this milestone:

**Local Native-Equivalent Gameplay (LNEG)**

The name and thresholds are suggestions. They are not adopted project decisions.

The following is an initial engineering budget to refine.

| Metric | Initial target | Optimized target |
|---|---:|---:|
| Application input send wait, median | ≤10 ms | ≤5 ms |
| Capture-to-forwarding, median | ≤15 ms | ≤10 ms |
| LAN RTT, median | ≤10 ms | ≤5 ms |
| Application press-to-shown, median | ≤50 ms | ≤35 ms |
| Application press-to-shown, p95 | ≤80 ms | ≤60 ms |
| Unplanned presentation gaps over 50 ms | ≤1 per 10 min | 0 |
| Visible corruption | 0 | 0 |
| Audible interruptions | 0 | 0 |
| Unplanned recovery pauses | 0 | 0 |
| Continuous gameplay | 30 minutes | 3 hours |
| Controllers | 4 | No meaningful degradation |

These thresholds need careful scrutiny.

Some may be unnecessarily strict, poorly defined, or not directly achievable with the onn hardware.

Others may be insufficient.

The next chat should derive realistic thresholds from:

- Measured direct-play latency.
- Source game timing.
- Hardware capability.
- Actual display cadence.
- Existing successful sessions.
- Subjective detection experiments.
- Physical latency measurements where practical.

## Direct-play reference

The most important proposed addition is a comparison against direct gameplay.

```text
Same emulator
Same game
Same scene
Same controller
Same display where practical

Direct gameplay
        versus
PrivyHub streamed gameplay
```

The target should emphasize **additional latency introduced by PrivyHub**, not merely absolute latency.

The original game, emulator, controller, and display contribute latency even without streaming.

Where practical, use a physical measurement method such as a high-frame-rate camera to validate the application's timestamp measurements.

## Frame cadence

Do not require every game to produce 60 unique frames per second.

Some games naturally render at:

- 30 FPS.
- Approximately 60 FPS.
- 50 FPS.
- Other system-specific or variable rates.

The requirement is faithful and consistent presentation of the source content.

Intentional repeated frames should not be counted as failures.

Likewise, average rendered FPS is insufficient as an acceptance measure.

A stream can average nearly 60 FPS while exhibiting perceptible interruptions.

## Perceptual validation

Now that the user has explicitly identified perceptual quality as a project goal, consider adding a properly defined subjective acceptance gate.

Potential characteristics:

- Matched gameplay scenarios.
- Configuration order hidden from the player.
- Repeated tests.
- Objective and subjective results recorded separately.
- Tests that distinguish input lag, stutter, corruption, and audio defects.
- Direct-play comparisons where practical.

Do not substitute a single favorable subjective observation for sustained runtime validation.

---

# 11. Suggested Investigation Sequence

The preceding chat suggested this provisional order:

| Step | Investigation |
|---|---|
| 1 | Frame-level hitch attribution |
| 2 | Controller transmission latency |
| 3 | Capture/encoder timing decomposition |
| 4 | Controlled onn/tablet comparison |
| 5 | Stream restart and persistent bad-state investigation |
| 6 | Feedback-driven video recovery |
| 7 | Presentation scheduling |
| 8 | Four-controller regression |
| 9 | Long-duration LAN acceptance |
| 10 | Remote regression |

This sequence is not binding.

The next chat should examine dependencies and determine whether certain steps should precede others.

For example, it may make more sense to establish a matched client comparison and actual emulator-speed telemetry before decomposing individual latency stages.

Use existing evidence to minimize unnecessary manual testing.

---

# 12. Continuous Optimization Infrastructure

PrivyHub already collects a substantial amount of session information.

This should become a long-term advantage.

Rather than relying exclusively on manually initiated diagnostic sessions, consider improving the existing continuous review infrastructure to identify:

- Recurring hitch signatures.
- Device-specific regressions.
- Startup versus sustained-play problems.
- Time-dependent deterioration.
- Emulator-specific performance.
- Game-specific performance.
- Controller-count effects.
- Capture-backend differences.
- Encoder-profile differences.
- Network-path effects.
- APK-specific regressions.
- Differences between objective metrics and perceived quality.

Potential review output:

```text
Session quality
    |
    +-- Source timing
    +-- Capture timing
    +-- Encode timing
    +-- Transport timing
    +-- Decoder timing
    +-- Presentation timing
    +-- Audio continuity
    +-- Input responsiveness
    +-- Recovery events
```

The system should distinguish confidence levels.

A suspected cause is not a confirmed cause.

The existing session classifier should be evaluated against what the user actually experiences.

The goal is to develop an increasingly informative system through normal gameplay, rather than forcing the user to repeatedly perform long manual tests for every small optimization.

Use retained raw data to develop hypotheses and replay decision logic. Use controlled runtime tests to establish causality.

Do not allow an automated optimizer to make uncontrolled production changes.

---

# 13. What Not to Do

At this stage, avoid:

- Replacing the entire streaming architecture.
- Restoring Sunshine/Moonlight as mandatory dependencies.
- Purchasing more powerful hub hardware without evidence.
- Abandoning the onn prematurely.
- Increasing buffers indiscriminately.
- Increasing FEC indiscriminately.
- Reducing every game to 30 FPS.
- Lowering image quality simply to hide unexplained failures.
- Adding emulator-specific workarounds before establishing general mechanisms.
- Treating average FPS as sufficient evidence of smooth gameplay.
- Assuming every problem is caused by Wi-Fi.
- Assuming every problem is caused by MediaCodec.
- Reopening resolved September investigations without new evidence.
- Changing several unrelated variables in one experiment.
- Breaking existing remote functionality.
- Weakening PrivyHub's network trust boundaries.

Preserve stable subsystems unless evidence establishes that they require modification.

---

# 14. Expected Deliverable from the Next Chat

Before making production changes, produce a refined assessment containing:

## A. Current verified state

What is actually running locally, including:

- Hub configuration.
- Client builds.
- Adopted flags.
- Stream profiles.
- Relevant current hardware and network state.
- Latest runtime evidence.

## B. Critical review of this handoff

Identify:

- Findings supported by local evidence.
- Findings that need qualification.
- Findings that are contradicted by newer evidence.
- Proposals that duplicate completed work.
- Important mechanisms omitted from this handoff.

## C. External research synthesis

Compare the relevant PrivyHub implementation with established streaming systems.

Identify concrete implementation techniques that could be reused or adapted.

Verify technical claims against actual upstream documentation and source code.

## D. Prioritized hypotheses

For each hypothesis, describe:

- Supporting evidence.
- Contradictory evidence.
- Expected improvement.
- Confidence.
- Diagnostic necessary to settle it.
- Implementation complexity.
- Risk to validated subsystems.

## E. Refined acceptance criteria

Develop a defensible definition of near-native local gameplay.

Include direct-play comparisons, perceptual quality, frame cadence, latency distributions, and sustained reliability.

## F. Proposed development roadmap

Establish:

- What should be investigated first.
- What can be determined from existing logs.
- What requires additional instrumentation.
- What requires controlled manual testing.
- What should remain deferred.
- What constitutes completion.

## G. First recommended action

Propose one narrow, evidence-supported next action.

Do not begin by modifying multiple subsystems.

---

# 15. Development Philosophy

Continue following the established PrivyHub workflow:

```text
Existing evidence
        ↓
Narrow hypothesis
        ↓
Targeted diagnostic
        ↓
Fresh measurements
        ↓
Inspect raw evidence
        ↓
One coherent change
        ↓
Controlled validation
        ↓
Adopt or reject
        ↓
Update durable memory
```

Maintain the project memory continuously.

Record important decisions, rejected hypotheses, runtime evidence, architecture findings, and roadmap changes in the appropriate `docs/memory/` locations.

Treat new optimization work as developmental until validated and explicitly adopted.

The broader objective remains a modular, inexpensive, hardware-agnostic, local-first home infrastructure platform.

Near-native gameplay is important because it establishes whether PrivyHub's fundamental streaming infrastructure is mature enough to support increasingly demanding applications.

It also establishes the performance reference for future remote streaming, handheld clients, external gaming computers, cameras, and other real-time media sources.

---

# 16. Limitations of This Handoff

The chat producing this handoff inspected the synchronized GitHub repository and recent November 30 evidence, but did not have access to the authoritative local working tree or complete live raw session data.

The external research directions are preliminary. A comprehensive upstream source-code comparison remains necessary.

No source code, runtime configuration, APK, or durable-memory file was modified.

The proposed milestone name, thresholds, hypotheses, and investigation sequence are suggestions rather than adopted decisions.

The next chat should explicitly improve this handoff using its superior local context.

---

# Final Guiding Question

**What is the minimum set of architectural and implementation improvements necessary to make PrivyHub's local gameplay experience practically indistinguishable from direct gameplay, while preserving the inexpensive hardware, wireless-client capability, modularity, and privacy-first philosophy of the project?**

Do not assume that the answer is more hardware, more buffering, or a different streaming protocol.

Determine the answer from the actual system and established engineering research.

The next phase of this work should be thoughtful analysis and refinement, followed by disciplined, measurable optimization.
