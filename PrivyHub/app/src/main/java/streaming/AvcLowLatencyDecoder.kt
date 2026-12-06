package com.safeiot.privyhub.streaming

import android.media.MediaCodec
import android.media.MediaFormat
import android.os.Build
import android.view.Surface
import java.nio.ByteBuffer
import java.util.ArrayDeque
import java.util.concurrent.ArrayBlockingQueue
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.AtomicLong
import kotlin.concurrent.thread

data class DecoderMetrics(
    val queuedFrames: Long,
    val renderedFrames: Long,
    val droppedFrames: Long,
    val queueDepth: Int,
    val maxQueueDepth: Int,
    val inputWaits: Long,
    val queueOverflowDrops: Long,
    val staleOutputDrops: Long,
    val latestFeedDelayMs: Long,
    val maxFeedDelayMs: Long,
    val latestCodecMs: Long,
    val maxCodecMs: Long,
    val latestReceiveToDecodeMs: Long,
    val maxReceiveToDecodeMs: Long,
    val timestampAnomalies: Long,
    val spike20ms: Long,
    val spike50ms: Long,
    val spike80ms: Long,
    val spike250ms: Long,
    val spike500ms: Long,
    val codecInFlight: Long,
    val maxCodecInFlight: Long,
    val latestOutputGapMs: Long,
    val maxOutputGapMs: Long,
    val codecName: String,
    val hardwareAccelerated: Boolean,
    val vendorCodec: Boolean,
    val lowLatencyEnabled: Boolean
)

data class DecoderSlowEvent(
    val eventAtNs: Long,
    val receiveToDecodeMs: Long,
    val feedDelayMs: Long,
    val codecMs: Long,
    val codecInFlight: Long,
    val appQueueDepth: Int,
    val outputGapMs: Long
)

class AvcLowLatencyDecoder(
    surface: Surface,
    width: Int,
    height: Int,
    fps: Int,
    sps: ByteArray,
    pps: ByteArray,
    // D-BASE-P1: the v0.7 stale-presentation threshold, read once here so a
    // probe can characterize it. The product default is 60 and nothing in
    // the product path supplies anything else.
    private val staleOutputMs: Long =
        DEFAULT_STALE_OUTPUT_MS,
    // B323: the platform's software AVC decoder instead of the default (hardware) one; false = today
    softwareCodec: Boolean = false
) {
    // B234: press timing's render hook (the frame's pts, now us); null = today
    @Volatile
    var onRendered: ((Long, Long) -> Unit)? = null

    // B243: the shown-pace hook (the release time, System.nanoTime); null = today
    @Volatile
    var onShown: ((Long) -> Unit)? = null

    // B251: the release with its pts (pts us, the time asked of the screen ns); null = today
    @Volatile
    var onShownPts: ((Long, Long) -> Unit)? = null

    // B251: the decoder's on-frame-rendered callback (pts us, render time ns); set only through watchPanel
    @Volatile
    var onPanel: ((Long, Long) -> Unit)? = null

    // B252: frames released on the display's beat (both null = today: each released the moment it is decoded)
    @Volatile
    var framePace: FramePace<PacedFrame>? = null

    @Volatile
    var vsyncGrid: VsyncGrid? = null

    /** B252: a decoded frame waiting for its refresh (its owner: the decoder whose output buffer it is). */
    class PacedFrame(val owner: Any, val index: Int, val ptsUs: Long)

    private var paceNextSlotNs = 0L

    /** B251: ask the codec for its render times, delivered on [handler]'s thread to [cb] (only with shown pace). */
    fun watchPanel(handler: android.os.Handler, cb: (Long, Long) -> Unit) {
        onPanel = cb
        try {
            codec.setOnFrameRenderedListener({ _, ptsUs, renderNs -> onPanel?.invoke(ptsUs, renderNs) }, handler)
        } catch (_: Exception) {
        }
    }

    companion object {
        private const val INPUT_QUEUE_CAPACITY = 4
        private const val SLOW_EVENT_THRESHOLD_MS = 50L

        // C3.L2b: the 128-entry ring was flat FIFO, so an ordinary session
        // long enough to log >128 slow events evicted an actuator cycle's
        // rows before the report was ever written (C3.L2a E1). The capacity
        // is now segmented: MARKED holds events recorded while a cycle
        // window is open (see markCycleWindow) and is not touched by
        // ordinary-play evictions; RECENT is the unmarked rolling tail,
        // unchanged in behavior from the old ring except for its smaller
        // size. Total capacity (128) is unchanged from the predecessor.
        //
        // CL-B1: with the report in a POST body the transport no longer
        // caps its size, so both segments grow. MARKED: a transition's 2 s
        // cycle window logs ~5 slow events (rerun session 3 filled 64 in 12
        // of its 24 transitions), so 256 holds a 24-transition session twice
        // over. RECENT: ordinary play logs ~0.63 events/s (the same
        // session), so 1,024 covers ~27 min, longer than a 20-min hold.
        // The split and the eviction rules are unchanged.
        const val MAX_MARKED_SLOW_EVENTS = 256
        const val MAX_RECENT_SLOW_EVENTS = 1024

        // D-BASE-R4 item 2: the two rolling segments are both FIFO, so a
        // long session evicts its own worst events — the 7,341 ms event of
        // 2026-09-20T00:27 is not in its own report. These two lists are
        // ordered by magnitude instead of by time and are never evicted by
        // later ordinary traffic.
        const val MAX_TOP_SLOW_EVENTS = 16

        // D-BASE-P1. The product default; the literal this replaced.
        const val DEFAULT_STALE_OUTPUT_MS = 60L

        // Receive-to-output latency histogram over rendered frames:
        // 0-20, 20-40, ... 160-180, >180 ms.
        const val RX_TO_OUTPUT_BUCKETS = 10
        const val RX_TO_OUTPUT_BUCKET_MS = 20L

        // How long after a marked discontinuity (SSRC change or sequence
        // resync) slow events keep landing in the protected segment.
        // Generous relative to the measured cycle terms it must cover:
        // encoder spawn 115-215 ms, RTP silence ~152 ms, decoder output gap
        // 287-318 ms, resync-to-IDR 191-241 ms (evidence/C3_L1R1_*).
        const val DEFAULT_CYCLE_WINDOW_MS = 2_000L
    }

    private data class EncodedFrame(
        val data: ByteArray,
        val presentationTimeUs: Long
    )

    private val queue =
        ArrayBlockingQueue<EncodedFrame>(
            InAppCost.inputQueue()   // B312: debug.privyhub.input_queue (absent = INPUT_QUEUE_CAPACITY, 4)
        )

    private val queuedFrames = AtomicLong(0)
    private val renderedFrames = AtomicLong(0)
    private val droppedFrames = AtomicLong(0)
    private val inputWaits = AtomicLong(0)
    private val queueOverflowDrops = AtomicLong(0)
    private val staleOutputDrops = AtomicLong(0)
    // B301: the ledger's own counters (see FrameLedger)
    private val queueRejected = AtomicLong(0)
    private val inputTooBig = AtomicLong(0)
    private val releaseFailed = AtomicLong(0)
    @Volatile
    private var pendingHeld = 0
    private val maxQueueDepth = AtomicInteger(0)
    private val latestFeedDelayMs = AtomicLong(0)
    private val maxFeedDelayMs = AtomicLong(0)
    private val latestCodecMs = AtomicLong(0)
    private val maxCodecMs = AtomicLong(0)
    private val latestReceiveToDecodeMs = AtomicLong(0)
    private val maxReceiveToDecodeMs = AtomicLong(0)
    private val timestampAnomalies = AtomicLong(0)
    private val spike20ms = AtomicLong(0)
    private val spike50ms = AtomicLong(0)
    private val spike80ms = AtomicLong(0)
    private val spike250ms = AtomicLong(0)
    private val spike500ms = AtomicLong(0)
    private val codecInputs = AtomicLong(0)
    private val codecOutputs = AtomicLong(0)
    private val maxCodecInFlight = AtomicLong(0)
    private val latestOutputGapMs = AtomicLong(0)
    private val maxOutputGapMs = AtomicLong(0)

    private val feedTimesUs =
        ConcurrentHashMap<Long, Long>()

    private val slowEventsLock = Any()

    // Recent segment: unmarked ordinary-play events, rolling FIFO exactly
    // like the predecessor ring, just at half its old capacity.
    private val slowEvents =
        ArrayDeque<DecoderSlowEvent>(
            MAX_RECENT_SLOW_EVENTS
        )

    // Marked segment: events recorded while a cycle window (see
    // markCycleWindow) is open. Evicted only by its own overflow, never by
    // unrelated later ordinary-play spikes.
    private val markedSlowEvents =
        ArrayDeque<DecoderSlowEvent>(
            MAX_MARKED_SLOW_EVENTS
        )

    // D-BASE-R4 item 2: worst-of-session, by each of the two things a slow
    // event can be bad at. Kept sorted descending, bounded to
    // MAX_TOP_SLOW_EVENTS. The existing segments are untouched.
    private val topGapSlowEvents =
        ArrayList<DecoderSlowEvent>(
            MAX_TOP_SLOW_EVENTS
        )

    private val topLatencySlowEvents =
        ArrayList<DecoderSlowEvent>(
            MAX_TOP_SLOW_EVENTS
        )

    // D-BASE-R4 item 1: a gap that never ended. No frame closes it, so no
    // ordinary slow event is ever recorded for it and max_output_gap_ms
    // stays at whatever the last completed gap was — a 46 s terminal stall
    // reported 135 ms. This slot holds the largest such gap seen, refreshed
    // as it grows rather than appended, so one stall produces one row.
    private var terminalSlowEvent: DecoderSlowEvent? = null

    // D-BASE-P1: what the threshold is actually deciding on. Counted for
    // rendered frames only, so a higher threshold shows up as weight moving
    // into the buckets above 60 ms rather than as a changed total.
    private val rxToOutputHistogram =
        Array(RX_TO_OUTPUT_BUCKETS) {
            AtomicLong(0L)
        }

    // nanoTime() deadline; recordSlowEvent() routes to the marked segment
    // while System.nanoTime() is at or before this value. 0 means no window
    // is open. Only ever moved forward (see markCycleWindow).
    private val cycleWindowUntilNs = AtomicLong(0L)

    @Volatile
    private var lastOutputAtUs = 0L

    // D-BASE-P2: when the first frame left the decoder, so the audio
    // underrun burst can be placed relative to it. Diagnostic only.
    @Volatile
    private var firstOutputAtNs = 0L

    @Volatile
    private var running = true

    @Volatile
    private var lowLatencyEnabled = false

    private val codec =
        ((if (softwareCodec) createSoftwareAvc() else null)
            ?: MediaCodec.createDecoderByType(
                MediaFormat.MIMETYPE_VIDEO_AVC
            )).also { StreamTeardown.codecOpened() }   // B323: counted until released

    private val codecName: String
    private val hardwareAccelerated: Boolean
    private val vendorCodec: Boolean
    private val worker: Thread

    init {
        codecName =
            try {
                codec.name
            } catch (_: Exception) {
                "unknown"
            }

        if (
            Build.VERSION.SDK_INT >=
            Build.VERSION_CODES.Q
        ) {
            hardwareAccelerated =
                try {
                    codec.codecInfo
                        .isHardwareAccelerated
                } catch (_: Exception) {
                    false
                }

            vendorCodec =
                try {
                    codec.codecInfo.isVendor
                } catch (_: Exception) {
                    false
                }
        } else {
            hardwareAccelerated = false
            vendorCodec = false
        }

        val format =
            MediaFormat.createVideoFormat(
                MediaFormat.MIMETYPE_VIDEO_AVC,
                width,
                height
            )

        format.setInteger(
            MediaFormat.KEY_MAX_INPUT_SIZE,
            1024 * 1024
        )

        format.setInteger(
            MediaFormat.KEY_PRIORITY,
            0
        )

        format.setFloat(
            MediaFormat.KEY_OPERATING_RATE,
            fps.toFloat()
        )

        format.setByteBuffer(
            "csd-0",
            ByteBuffer.wrap(
                withStartCode(sps)
            )
        )

        format.setByteBuffer(
            "csd-1",
            ByteBuffer.wrap(
                withStartCode(pps)
            )
        )

        if (
            Build.VERSION.SDK_INT >=
            Build.VERSION_CODES.R
        ) {
            try {
                format.setInteger(
                    MediaFormat.KEY_LOW_LATENCY,
                    1
                )
                lowLatencyEnabled = true
            } catch (_: Exception) {
                lowLatencyEnabled = false
            }
        }

        try {
            codec.configure(
                format,
                surface,
                null,
                0
            )
            codec.start()
        } catch (error: Exception) {
            // B323: a codec that could not start is released here (it was never counted down before: leaked)
            try { codec.release() } catch (_: Exception) {}
            StreamTeardown.codecReleased()
            throw error
        }

        worker =
            thread(
                start = true,
                isDaemon = true,
                name = "PrivyHub-MediaCodec"
            ) {
                decoderLoop()
            }
    }

    fun queueAccessUnit(
        data: ByteArray,
        presentationTimeUs: Long
    ) {
        if (!running) {
            return
        }

        val frame =
            EncodedFrame(
                data = data,
                presentationTimeUs =
                    presentationTimeUs
            )

        if (!queue.offer(frame)) {
            // Preserve v0.7 behavior for diagnosis only.
            queue.poll()
            droppedFrames.incrementAndGet()
            queueOverflowDrops.incrementAndGet()

            if (!queue.offer(frame)) {
                droppedFrames.incrementAndGet()
                queueRejected.incrementAndGet()   // B301
                return
            }
        }

        queuedFrames.incrementAndGet()

        updateMax(
            maxQueueDepth,
            queue.size
        )
    }

    // D-BASE-R2: age of the newest decoder output, for the host-side
    // heartbeat. -1 while nothing has been output yet.
    // B7: the rendered-frame count, cheap (the stall signal's frame id)
    fun renderedFrameCount(): Long = renderedFrames.get()
    /** B330: the frames queued to the decoder so far (the play watch reads it beside the shown count). */
    fun queuedFrameCount(): Long = queuedFrames.get()

    /** B301: every frame between received and shown, named (FrameLedger); the pacer's terms 0 with it off. */
    fun ledger(): FrameLedger.Counts {
        val fp = framePace
        return FrameLedger.Counts(
            received = queuedFrames.get() + queueRejected.get(),
            queueOverflowDrops = queueOverflowDrops.get(),
            queueRejected = queueRejected.get(),
            inputTooBig = inputTooBig.get(),
            waitingBeforeCodec = (queue.size + pendingHeld).toLong(),
            inCodec = (codecInputs.get() - codecOutputs.get()).coerceAtLeast(0L),
            staleOutputDrops = staleOutputDrops.get(),
            pacerDropped = fp?.droppedTotal() ?: 0L,
            pacerWaiting = fp?.waitingCount()?.toLong() ?: 0L,
            releaseFailed = releaseFailed.get(),
            rendered = renderedFrames.get()
        )
    }

    fun lastOutputAgeMs(): Long {
        val lastUs = lastOutputAtUs

        if (lastUs <= 0L) {
            return -1L
        }

        return (
            System.nanoTime() / 1000L -
                lastUs
        ).coerceAtLeast(0L) /
            1000L
    }

    fun snapshot(): DecoderMetrics {
        return DecoderMetrics(
            queuedFrames = queuedFrames.get(),
            renderedFrames = renderedFrames.get(),
            droppedFrames = droppedFrames.get(),
            queueDepth = queue.size,
            maxQueueDepth = maxQueueDepth.get(),
            inputWaits = inputWaits.get(),
            queueOverflowDrops =
                queueOverflowDrops.get(),
            staleOutputDrops =
                staleOutputDrops.get(),
            latestFeedDelayMs =
                latestFeedDelayMs.get(),
            maxFeedDelayMs =
                maxFeedDelayMs.get(),
            latestCodecMs =
                latestCodecMs.get(),
            maxCodecMs =
                maxCodecMs.get(),
            latestReceiveToDecodeMs =
                latestReceiveToDecodeMs.get(),
            maxReceiveToDecodeMs =
                maxReceiveToDecodeMs.get(),
            timestampAnomalies =
                timestampAnomalies.get(),
            spike20ms = spike20ms.get(),
            spike50ms = spike50ms.get(),
            spike80ms = spike80ms.get(),
            spike250ms = spike250ms.get(),
            spike500ms = spike500ms.get(),
            codecInFlight =
                (
                    codecInputs.get() -
                        codecOutputs.get()
                ).coerceAtLeast(0L),
            maxCodecInFlight =
                maxCodecInFlight.get(),
            latestOutputGapMs =
                latestOutputGapMs.get(),
            maxOutputGapMs =
                maxOutputGapMs.get(),
            codecName = codecName,
            hardwareAccelerated =
                hardwareAccelerated,
            vendorCodec = vendorCodec,
            lowLatencyEnabled =
                lowLatencyEnabled
        )
    }

    fun slowEventsSnapshot():
        List<DecoderSlowEvent> {
        synchronized(slowEventsLock) {
            return slowEvents.toList()
        }
    }

    fun markedSlowEventsSnapshot():
        List<DecoderSlowEvent> {
        synchronized(slowEventsLock) {
            return markedSlowEvents.toList()
        }
    }

    // D-BASE-P2. 0 until the first frame has been output.
    fun firstOutputAtNs(): Long {
        return firstOutputAtNs
    }

    fun staleOutputThresholdMs(): Long {
        return staleOutputMs
    }

    fun rxToOutputHistogramSnapshot():
        List<Long> {
        return rxToOutputHistogram.map {
            it.get()
        }
    }

    private fun recordRxToOutput(
        latencyMs: Long
    ) {
        val index =
            (
                latencyMs / RX_TO_OUTPUT_BUCKET_MS
            ).toInt()
                .coerceIn(
                    0,
                    RX_TO_OUTPUT_BUCKETS - 1
                )

        rxToOutputHistogram[index]
            .incrementAndGet()
    }

    fun topGapSlowEventsSnapshot():
        List<DecoderSlowEvent> {
        synchronized(slowEventsLock) {
            return topGapSlowEvents.toList()
        }
    }

    fun topLatencySlowEventsSnapshot():
        List<DecoderSlowEvent> {
        synchronized(slowEventsLock) {
            return topLatencySlowEvents.toList()
        }
    }

    fun terminalSlowEventSnapshot():
        DecoderSlowEvent? {
        synchronized(slowEventsLock) {
            return terminalSlowEvent
        }
    }

    // D-BASE-R4 item 1. Called from the client's 500 ms tick and once more
    // at report assembly. While output is flowing this is a no-op; once the
    // age since the last output exceeds every completed gap, it raises
    // max_output_gap_ms and refreshes the terminal row. Returns the age it
    // observed so the caller can report output_age_at_end_ms.
    fun noteOutputStall(
        nowNs: Long
    ): Long {
        val ageMs = lastOutputAgeMs()

        if (ageMs < 0L) {
            return ageMs
        }

        if (ageMs <= maxOutputGapMs.get()) {
            return ageMs
        }

        updateMax(
            maxOutputGapMs,
            ageMs
        )

        // The frame that would have closed this gap never arrived, so
        // receive-to-output, feed delay and codec time do not exist for it.
        // -1 says that, rather than implying a measurement.
        val event =
            DecoderSlowEvent(
                eventAtNs = nowNs,
                receiveToDecodeMs = -1L,
                feedDelayMs = -1L,
                codecMs = -1L,
                codecInFlight =
                    (
                        codecInputs.get() -
                            codecOutputs.get()
                    ).coerceAtLeast(0L),
                appQueueDepth = queue.size,
                outputGapMs = ageMs
            )

        synchronized(slowEventsLock) {
            terminalSlowEvent = event
        }

        return ageMs
    }

    // C3.L2b: called from the RTP receiver's stream-discontinuity hook (an
    // SSRC change or a sequence resync) so slow events around an actuator
    // cycle land in the protected segment instead of the ordinary rolling
    // ring. Safe to call from another thread; only ever extends the window
    // forward, so a second discontinuity shortly after the first (the
    // C3.L1R1 sessions each saw one SSRC change and two sequence resyncs)
    // does not shrink or reset it.
    fun markCycleWindow(
        nowNs: Long,
        windowMs: Long = DEFAULT_CYCLE_WINDOW_MS
    ) {
        updateMax(
            cycleWindowUntilNs,
            nowNs + windowMs * 1_000_000L
        )
    }

    /** B323: the platform's own software AVC decoder (c2.android / OMX.google), or null where there is none. */
    private fun createSoftwareAvc(): MediaCodec? = try {
        val name = android.media.MediaCodecList(android.media.MediaCodecList.REGULAR_CODECS).codecInfos
            .firstOrNull { i ->
                !i.isEncoder && i.supportedTypes.any { it.equals(MediaFormat.MIMETYPE_VIDEO_AVC, true) } &&
                    (i.name.startsWith("c2.android.") || i.name.startsWith("OMX.google."))
            }?.name
        name?.let { MediaCodec.createByCodecName(it) }
    } catch (_: Exception) {
        null
    }

    /** B385: this decoder's own release has finished (its worker's stop and release ran). */
    @Volatile
    var released = false
        private set

    fun close() {
        running = false
        worker.interrupt()

        try {
            worker.join(1000)
        } catch (_: InterruptedException) {
            Thread.currentThread()
                .interrupt()
        }
    }

    private fun decoderLoop() {
        InAppCost.applyPriority(InAppCost.feedPriority())   // B312 (absent = the default priority)
        val info =
            MediaCodec.BufferInfo()

        var pending:
            EncodedFrame? =
            null

        try {
            while (running) {
                drainOutputs(info)
                paceTick()

                if (pending == null) {
                    pending =
                        try {
                            queue.poll(
                                2,
                                TimeUnit.MILLISECONDS
                            )
                        } catch (_: InterruptedException) {
                            if (!running) {
                                break
                            }
                            null
                        }
                }

                val frame = pending
                pendingHeld = if (frame != null) 1 else 0   // B301

                if (frame != null) {
                    val inputIndex =
                        codec.dequeueInputBuffer(
                            1_000
                        )

                    if (inputIndex >= 0) {
                        val inputBuffer =
                            codec.getInputBuffer(
                                inputIndex
                            )

                        if (
                            inputBuffer != null &&
                            frame.data.size <=
                            inputBuffer.capacity()
                        ) {
                            inputBuffer.clear()
                            inputBuffer.put(frame.data)

                            val feedAtUs =
                                System.nanoTime() /
                                    1000L

                            val feedDelayMs =
                                (
                                    feedAtUs -
                                        frame.presentationTimeUs
                                ).coerceAtLeast(0L) /
                                    1000L

                            latestFeedDelayMs.set(
                                feedDelayMs
                            )
                            updateMax(
                                maxFeedDelayMs,
                                feedDelayMs
                            )

                            feedTimesUs[
                                frame.presentationTimeUs
                            ] = feedAtUs

                            codec.queueInputBuffer(
                                inputIndex,
                                0,
                                frame.data.size,
                                frame.presentationTimeUs,
                                0
                            )

                            val inputs =
                                codecInputs
                                    .incrementAndGet()

                            val inFlight =
                                (
                                    inputs -
                                        codecOutputs.get()
                                ).coerceAtLeast(0L)

                            updateMax(
                                maxCodecInFlight,
                                inFlight
                            )
                        } else {
                            droppedFrames
                                .incrementAndGet()
                            inputTooBig.incrementAndGet()   // B301

                            codec.queueInputBuffer(
                                inputIndex,
                                0,
                                0,
                                frame.presentationTimeUs,
                                0
                            )
                        }

                        pending = null
                        pendingHeld = 0   // B301
                    } else {
                        inputWaits.incrementAndGet()
                    }
                }

                drainOutputs(info)
                paceTick()
            }
        } finally {
            // B252: this decoder's frames still waiting are the codec's to free at stop (not counted as drops); a
            // rebuilt decoder's stay with the pacer
            framePace?.drain { it.owner === this }
            try {
                codec.stop()
            } catch (_: Exception) {
            }

            try {
                codec.release()
            } catch (_: Exception) {
            }
            StreamTeardown.codecReleased()   // B323: only now is this decoder gone
            released = true   // B385
        }
    }

    private fun drainOutputs(
        info: MediaCodec.BufferInfo
    ) {
        while (running) {
            val outputIndex =
                codec.dequeueOutputBuffer(
                    info,
                    0
                )

            if (outputIndex >= 0) {
                val nowUs =
                    System.nanoTime() /
                        1000L

                val latencyMs =
                    (
                        nowUs -
                            info.presentationTimeUs
                    ).coerceAtLeast(0L) /
                        1000L

                val plausibleTimestamp =
                    latencyMs <= 10_000L

                if (plausibleTimestamp) {
                    latestReceiveToDecodeMs.set(
                        latencyMs
                    )
                    updateMax(
                        maxReceiveToDecodeMs,
                        latencyMs
                    )

                    if (latencyMs >= 20L) {
                        spike20ms.incrementAndGet()
                    }
                    if (latencyMs >= 50L) {
                        spike50ms.incrementAndGet()
                    }
                    if (latencyMs >= 80L) {
                        spike80ms.incrementAndGet()
                    }
                    if (latencyMs >= 250L) {
                        spike250ms.incrementAndGet()
                    }
                    if (latencyMs >= 500L) {
                        spike500ms.incrementAndGet()
                    }
                } else {
                    timestampAnomalies
                        .incrementAndGet()
                }

                val feedAtUs =
                    feedTimesUs.remove(
                        info.presentationTimeUs
                    )

                var frameFeedDelayMs = -1L
                var frameCodecMs = -1L

                if (feedAtUs != null) {
                    frameFeedDelayMs =
                        (
                            feedAtUs -
                                info.presentationTimeUs
                        ).coerceAtLeast(0L) /
                            1000L

                    frameCodecMs =
                        (
                            nowUs -
                                feedAtUs
                        ).coerceAtLeast(0L) /
                            1000L

                    latestCodecMs.set(
                        frameCodecMs
                    )
                    updateMax(
                        maxCodecMs,
                        frameCodecMs
                    )
                }

                val outputs =
                    codecOutputs
                        .incrementAndGet()

                val inFlight =
                    (
                        codecInputs.get() -
                            outputs
                    ).coerceAtLeast(0L)

                var frameOutputGapMs = 0L

                if (lastOutputAtUs > 0L) {
                    frameOutputGapMs =
                        (
                            nowUs -
                                lastOutputAtUs
                        ).coerceAtLeast(0L) /
                            1000L

                    latestOutputGapMs.set(
                        frameOutputGapMs
                    )
                    updateMax(
                        maxOutputGapMs,
                        frameOutputGapMs
                    )
                }

                lastOutputAtUs = nowUs

                if (firstOutputAtNs == 0L) {
                    firstOutputAtNs =
                        System.nanoTime()
                }

                // D-BASE-R4 item 1: a frame came out, so whatever gap the
                // terminal slot was holding has ended and is now an
                // ordinary completed gap (recorded as one below, and still
                // counted in max_output_gap_ms). The slot must mean only
                // "a gap that had not ended when the session ended",
                // otherwise `terminal: true` would label gaps that closed.
                if (terminalSlowEvent != null) {
                    synchronized(slowEventsLock) {
                        terminalSlowEvent = null
                    }
                }

                // D-BASE-R2: a row for the gap as well as for the
                // latency. On the low-latency build an arrival gap ends
                // with a frame that arrived and decoded fast, so the
                // session's worst output gap never qualified under the
                // latency trigger alone and left no per-event row. Such a
                // row carries a small codecMs and feedDelayMs on purpose:
                // that is what says the decoder was not holding anything.
                val latencySlowEvent =
                    plausibleTimestamp &&
                    latencyMs >=
                    SLOW_EVENT_THRESHOLD_MS

                val outputGapSlowEvent =
                    frameOutputGapMs >=
                    SLOW_EVENT_THRESHOLD_MS

                if (
                    latencySlowEvent ||
                    outputGapSlowEvent
                ) {
                    recordSlowEvent(
                        DecoderSlowEvent(
                            eventAtNs =
                                nowUs * 1000L,
                            receiveToDecodeMs =
                                latencyMs,
                            feedDelayMs =
                                frameFeedDelayMs,
                            codecMs =
                                frameCodecMs,
                            codecInFlight =
                                inFlight,
                            appQueueDepth =
                                queue.size,
                            outputGapMs =
                                frameOutputGapMs
                        )
                    )
                }

                if (latencyMs > staleOutputMs) {
                    // Same v0.7 stale-presentation policy; the threshold is
                    // a constant now so D-BASE-P1 can characterize it.
                    codec.releaseOutputBuffer(
                        outputIndex,
                        false
                    )
                    staleOutputDrops
                        .incrementAndGet()
                } else if (framePace != null && vsyncGrid != null) {
                    // B252: held for its refresh; released, hooked and counted rendered in paceTick
                    framePace?.offer(PacedFrame(this, outputIndex, info.presentationTimeUs), System.nanoTime())

                    if (plausibleTimestamp) {
                        recordRxToOutput(latencyMs)
                    }
                } else {
                    codec.releaseOutputBuffer(
                        outputIndex,
                        System.nanoTime()
                    )
                    // B234: this frame went to the screen now (null = today)
                    onRendered?.invoke(info.presentationTimeUs, System.nanoTime() / 1000L)
                    // B243: the time between frames shown (null = today)
                    onShown?.invoke(System.nanoTime())
                    // B251: the release with its pts, for the panel's render time (null = today)
                    onShownPts?.invoke(info.presentationTimeUs, System.nanoTime())

                    if (plausibleTimestamp) {
                        recordRxToOutput(latencyMs)
                    }

                    renderedFrames
                        .incrementAndGet()
                }

                continue
            }

            if (
                outputIndex ==
                MediaCodec
                    .INFO_OUTPUT_FORMAT_CHANGED
            ) {
                continue
            }

            break
        }
    }

    /**
     * B252: once per loop turn. Each display refresh V, one period before it: the pacer's beat for V; frames over
     * the target dropped (oldest first), the next one released asking the screen for V less 80 % of a period (the
     * first vsync at or after that is V, as ExoPlayer's release helper does). Late by over two periods (the thread
     * held up): the grid is re-read from now, and the next beat's catch-up drops what piled up.
     */
    private fun paceTick() {
        val fp = framePace ?: return
        val grid = vsyncGrid ?: return
        val p = grid.periodNs
        val now = System.nanoTime()
        if (paceNextSlotNs == 0L || now - paceNextSlotNs > 2 * p) {
            paceNextSlotNs = grid.vsyncAtOrAfter(now + p)
        }
        while (running && now >= paceNextSlotNs - p) {
            val slot = paceNextSlotNs
            val d = fp.onBeat(slot)
            for (f in d.drop) {
                if (f.owner !== this) continue
                try {
                    codec.releaseOutputBuffer(f.index, false)
                } catch (_: Exception) {
                }
            }
            val f = d.release
            if (f != null && f.owner === this) {
                val askNs = slot - p * 4 / 5
                try {
                    codec.releaseOutputBuffer(f.index, askNs)
                    onRendered?.invoke(f.ptsUs, askNs / 1000L)
                    onShown?.invoke(askNs)
                    onShownPts?.invoke(f.ptsUs, askNs)
                    renderedFrames.incrementAndGet()
                } catch (_: Exception) {
                    releaseFailed.incrementAndGet()   // B301: released by the pacer, not shown
                }
            }
            paceNextSlotNs = grid.vsyncAtOrAfter(slot + p / 2)
        }
    }

    private fun recordSlowEvent(
        event: DecoderSlowEvent
    ) {
        val insideCycleWindow =
            event.eventAtNs <=
                cycleWindowUntilNs.get()

        synchronized(slowEventsLock) {
            if (insideCycleWindow) {
                while (
                    markedSlowEvents.size >=
                    MAX_MARKED_SLOW_EVENTS
                ) {
                    markedSlowEvents.removeFirst()
                }
                markedSlowEvents.addLast(event)
            } else {
                while (
                    slowEvents.size >=
                    MAX_RECENT_SLOW_EVENTS
                ) {
                    slowEvents.removeFirst()
                }
                slowEvents.addLast(event)
            }

            insertTopLocked(
                topGapSlowEvents,
                event
            ) { it.outputGapMs }

            insertTopLocked(
                topLatencySlowEvents,
                event
            ) { it.receiveToDecodeMs }
        }
    }

    // Insertion sort into a descending, bounded list. MAX_TOP_SLOW_EVENTS
    // is 16, so this is cheaper than keeping a heap and keeps the list
    // ready to serialize without a second sort.
    private inline fun insertTopLocked(
        target: ArrayList<DecoderSlowEvent>,
        event: DecoderSlowEvent,
        key: (DecoderSlowEvent) -> Long
    ) {
        val value = key(event)

        if (
            target.size >= MAX_TOP_SLOW_EVENTS &&
            value <= key(target[target.size - 1])
        ) {
            return
        }

        var index = 0

        while (
            index < target.size &&
            key(target[index]) >= value
        ) {
            index += 1
        }

        target.add(index, event)

        while (target.size > MAX_TOP_SLOW_EVENTS) {
            target.removeAt(target.size - 1)
        }
    }

    private fun updateMax(
        target: AtomicLong,
        value: Long
    ) {
        while (true) {
            val old = target.get()

            if (
                value <= old ||
                target.compareAndSet(
                    old,
                    value
                )
            ) {
                return
            }
        }
    }

    private fun updateMax(
        target: AtomicInteger,
        value: Int
    ) {
        while (true) {
            val old = target.get()

            if (
                value <= old ||
                target.compareAndSet(
                    old,
                    value
                )
            ) {
                return
            }
        }
    }

    private fun withStartCode(
        nal: ByteArray
    ): ByteArray {
        val output =
            ByteArray(4 + nal.size)

        output[0] = 0
        output[1] = 0
        output[2] = 0
        output[3] = 1

        System.arraycopy(
            nal,
            0,
            output,
            4,
            nal.size
        )

        return output
    }
}
