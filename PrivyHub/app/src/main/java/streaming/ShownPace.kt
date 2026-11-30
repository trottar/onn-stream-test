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
 */
class ShownPace(refreshHz: Float) {
    companion object {
        const val PROPERTY = "debug.privyhub.shown_pace"
        val EDGES_MS = longArrayOf(20, 33, 50, 100)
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
            }
        }
}
