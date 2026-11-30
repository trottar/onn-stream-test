package com.safeiot.privyhub.streaming

import org.json.JSONObject

/**
 * B243: what the eye sees -- the time between frames handed to the screen, behind the system property
 * `debug.privyhub.shown_pace=1`. Absent (or anything but `1`) = today: no object, the decoder's hook stays null, no
 * report key, no heartbeat field.
 *
 * Each frame the decoder releases for display (`releaseOutputBuffer(index, now)`, the moment it goes to the screen;
 * not the panel's own scan-out, which the app cannot see) is one point. Between two points:
 * - the histogram: up to 20, 20-33, 33-50, 50-100, over 100 ms ([EDGES_MS]);
 * - refreshes missed against the display's own pace: the gap's whole display periods beyond the first, rounded
 *   (a 33 ms gap at 60 Hz = 1 refresh shown twice); a steady 60 fps on a 60 Hz panel misses none;
 * - a gap over [PAUSE_NS] is a pause or a stop, not a late frame: counted apart, not in the histogram.
 * Per session (the report's `shown_pace`) and per heartbeat window (`shown_hist`, `shown_missed`, reset each read).
 *
 * B251 (the same property): what the panel really shows. Each release is also noted with its frame's pts and the
 * time asked of the screen ([onReleased]); the decoder's on-frame-rendered callback ([onPanel], `MediaCodec`'s
 * `OnFrameRenderedListener`: the pts and the system time the frame was rendered) is paired with it by pts. The
 * report's `panel` object says: frames on the panel; frames released but never shown (a later frame's callback came
 * first); refreshes that showed a frame twice (the gaps between render times, in whole periods beyond the first);
 * the delay from release to the panel (p50 / p95 / max); and [trust]: whether the render times are the panel's own
 * (on the vsync grid, after the release) or an echo of the release time, or absent. Android documents the callback
 * as informational, possibly late and batched, and allowed to miss frames that were rendered; a missed callback
 * reads as one frame never shown plus one refresh shown twice, so both counts are upper bounds.
 */
class ShownPace(refreshHz: Float) {
    companion object {
        const val PROPERTY = "debug.privyhub.shown_pace"
        val EDGES_MS = longArrayOf(20, 33, 50, 100)
        // B251
        const val PANEL_CAP = 1 shl 17
        const val PANEL_CAP_PENDING = 512
        const val GRID_SLACK_NS = 1_500_000L
        const val PAUSE_NS = 2_000_000_000L
        const val DEFAULT_PERIOD_NS = 16_666_667L

        fun parse(value: String?): Boolean = value?.trim() == "1"

        /** The property, read through reflection; a failed read is absent (off). */
        fun fromSystem(refreshHz: () -> Float): ShownPace? =
            try {
                val get = Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
                if (parse(get.invoke(null, PROPERTY) as? String)) ShownPace(try { refreshHz() } catch (_: Throwable) { 0f }) else null
            } catch (_: Throwable) {
                null
            }

        fun bucket(gapNs: Long): Int {
            val ms = gapNs / 1_000_000.0
            for ((i, e) in EDGES_MS.withIndex()) if (ms <= e) return i
            return EDGES_MS.size
        }
    }

    val refreshHz: Float = if (refreshHz in 20f..240f) refreshHz else 60f
    val periodNs: Long = if (refreshHz in 20f..240f) (1_000_000_000.0 / refreshHz).toLong() else DEFAULT_PERIOD_NS

    private val lock = Any()
    private var lastNs = -1L
    private val hist = LongArray(EDGES_MS.size + 1)
    private val window = LongArray(EDGES_MS.size + 1)
    private var missed = 0L
    private var windowMissed = 0L
    private var pauses = 0L
    private var maxGapNs = 0L
    private var shown = 0L

    fun missedOf(gapNs: Long): Long = maxOf(0L, (gapNs + periodNs / 2) / periodNs - 1)

    // B251: the panel's side, paired by pts with the release
    private val released = LinkedHashMap<Long, Long>()      // pts us -> time asked of the screen ns, release order
    private val neverShownRecent = LinkedHashSet<Long>()    // pts counted never shown, should a late callback come
    private var releases = 0L
    private var callbacks = 0L
    private var onPanelFrames = 0L
    private var neverShown = 0L
    private var lateAfterCounted = 0L
    private var unmatched = 0L
    private var evicted = 0L
    private var panelLastNs = -1L
    private val panelHist = LongArray(EDGES_MS.size + 1)
    private var shownTwice = 0L
    private var panelPauses = 0L
    private var panelGaps = 0L
    private var onGrid = 0L
    private var outOfOrder = 0L
    private val delays = LongArray(PANEL_CAP)
    private var nDelays = 0
    private var maxDelayNs = Long.MIN_VALUE
    private var beforeRelease = 0L
    private var echoes = 0L

    /** B251: the decoder released the frame with [ptsUs], asking the screen for [askedNs] (System.nanoTime). */
    fun onReleased(ptsUs: Long, askedNs: Long) {
        synchronized(lock) {
            releases += 1
            released[ptsUs] = askedNs
            while (released.size > PANEL_CAP_PENDING) {
                released.remove(released.keys.first())
                evicted += 1
            }
        }
    }

    /** B251: the decoder's on-frame-rendered callback: the frame with [ptsUs] rendered at [renderNs]. */
    fun onPanel(ptsUs: Long, renderNs: Long) {
        synchronized(lock) {
            callbacks += 1
            if (!released.containsKey(ptsUs)) {
                if (neverShownRecent.remove(ptsUs)) {
                    neverShown -= 1
                    lateAfterCounted += 1
                } else {
                    unmatched += 1
                    return
                }
            } else {
                // every frame released before this one and still without a callback was never shown
                val it = released.entries.iterator()
                while (it.hasNext()) {
                    val e = it.next()
                    if (e.key == ptsUs) break
                    it.remove()
                    neverShown += 1
                    neverShownRecent.add(e.key)
                    if (neverShownRecent.size > 256) neverShownRecent.remove(neverShownRecent.first())
                }
                val asked = released.remove(ptsUs)!!
                val d = renderNs - asked
                if (nDelays < PANEL_CAP) delays[nDelays++] = d
                if (d > maxDelayNs) maxDelayNs = d
                if (d < -1_000_000L) beforeRelease += 1
                if (d in -500_000L..500_000L) echoes += 1
            }
            onPanelFrames += 1
            if (panelLastNs >= 0L) {
                val gap = renderNs - panelLastNs
                if (gap < 0L) {
                    outOfOrder += 1
                    return
                }
                if (gap > PAUSE_NS) {
                    panelPauses += 1
                } else {
                    panelGaps += 1
                    panelHist[bucket(gap)] += 1
                    shownTwice += missedOf(gap)
                    val r = gap % periodNs
                    if (minOf(r, periodNs - r) <= GRID_SLACK_NS) onGrid += 1
                }
            }
            panelLastNs = renderNs
        }
    }

    /** B251: what the render times can be trusted for, from the session's own numbers. */
    internal fun trustLocked(): String {
        if (callbacks == 0L) return if (releases == 0L) "no frames" else "none: the decoder gave no render times"
        val matched = (onPanelFrames - unmatched).coerceAtLeast(0L)
        if (releases > 0 && matched * 2 < releases) return "partial: under half the releases have a render time"
        if (nDelays > 0 && echoes * 10 >= nDelays.toLong() * 9) return "echo: the render time is the release time asked, not the panel"
        if (panelGaps > 0 && onGrid * 10 >= panelGaps * 9 && beforeRelease * 100 <= nDelays) return "panel: render times on the display's vsync grid, after the release"
        return "unclear: neither an echo nor on the vsync grid"
    }

    internal fun trust(): String = synchronized(lock) { trustLocked() }
    internal fun panelCounts(): Map<String, Long> = synchronized(lock) {
        mapOf("callbacks" to callbacks, "on_panel" to onPanelFrames, "never_shown" to neverShown, "shown_twice" to shownTwice,
              "late_after_counted" to lateAfterCounted, "unmatched" to unmatched, "out_of_order" to outOfOrder,
              "pauses" to panelPauses, "on_grid" to onGrid, "gaps" to panelGaps, "echoes" to echoes, "before_release" to beforeRelease)
    }
    internal fun panelHistogram(): List<Long> = synchronized(lock) { panelHist.toList() }
    internal fun delayPctNs(q: Double): Long? = synchronized(lock) { pct(q) }

    private fun pct(q: Double): Long? {
        if (nDelays == 0) return null
        val s = delays.copyOf(nDelays).also { it.sort() }
        return s[((nDelays - 1) * q).toInt()]
    }

    private fun panelReportLocked(): JSONObject =
        JSONObject().apply {
            put("releases", releases)
            put("callbacks", callbacks)
            put("frames_on_panel", onPanelFrames)
            put("never_shown", neverShown)
            put("refreshes_shown_twice", shownTwice)
            put("hist", org.json.JSONArray(panelHist.toList()))
            put("pauses_over_2s", panelPauses)
            pct(0.5)?.let { put("release_to_panel_p50_ms", it / 1_000_000.0) }
            pct(0.95)?.let { put("release_to_panel_p95_ms", it / 1_000_000.0) }
            if (nDelays > 0) put("release_to_panel_max_ms", maxDelayNs / 1_000_000.0)
            put("on_vsync_grid_share", if (panelGaps > 0) onGrid.toDouble() / panelGaps else JSONObject.NULL)
            put("echo_share", if (nDelays > 0) echoes.toDouble() / nDelays else JSONObject.NULL)
            put("before_release", beforeRelease)
            put("late_callbacks_after_counted", lateAfterCounted)
            put("unmatched_callbacks", unmatched)
            put("out_of_order", outOfOrder)
            put("pending_at_end", released.size)
            put("evicted_unresolved", evicted)
            put("trust", trustLocked())
        }

    /** The decoder: a frame released to the screen at [nowNs] (System.nanoTime). */
    fun onShown(nowNs: Long) {
        synchronized(lock) {
            shown += 1
            if (lastNs >= 0L) {
                val gap = nowNs - lastNs
                if (gap > PAUSE_NS) {
                    pauses += 1
                } else if (gap >= 0L) {
                    val b = bucket(gap)
                    hist[b] += 1
                    window[b] += 1
                    val m = missedOf(gap)
                    missed += m
                    windowMissed += m
                    if (gap > maxGapNs) maxGapNs = gap
                }
            }
            lastNs = nowNs
        }
    }

    /** The heartbeat's fields for the window since the last call, then the window cleared. */
    fun heartbeatQuery(): String =
        synchronized(lock) {
            val q = "&shown_hist=" + window.joinToString(",") + "&shown_missed=" + windowMissed
            window.fill(0L)
            windowMissed = 0L
            q
        }

    // for the JVM tests (no org.json there)
    internal fun histogram(): List<Long> = synchronized(lock) { hist.toList() }
    internal fun missedTotal(): Long = synchronized(lock) { missed }
    internal fun pausesTotal(): Long = synchronized(lock) { pauses }
    internal fun maxGapMs(): Double = synchronized(lock) { maxGapNs / 1_000_000.0 }

    /** The session report's `shown_pace` object. */
    fun report(): JSONObject =
        synchronized(lock) {
            JSONObject().apply {
                put("schema", "privyhub_shown_pace_v1")
                put("refresh_hz", refreshHz.toDouble())
                put("frames_shown", shown)
                put("edges_ms", org.json.JSONArray(EDGES_MS.toList()))
                put("hist", org.json.JSONArray(hist.toList()))
                put("refreshes_missed", missed)
                put("pauses_over_2s", pauses)
                put("max_gap_ms", maxGapNs / 1_000_000.0)
                // B251: what the panel showed (empty counts when the decoder gives no render times)
                put("panel", panelReportLocked())
            }
        }
}
