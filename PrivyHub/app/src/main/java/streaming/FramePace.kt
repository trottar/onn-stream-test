package com.safeiot.privyhub.streaming

import org.json.JSONObject
import java.util.ArrayDeque

/**
 * B261: the default is now by device class ([choose]): one refresh on "tv", off on "handheld"; the property set
 * still decides. Below, "absent" is B252's own rule, which the property set still follows.
 *
 * B252: decoded frames released on the display's own beat, behind the system property `debug.privyhub.frame_pace`.
 * Absent (or empty, `0`, or anything but 1-4) = today: no object, the decoder releases each frame the moment it is
 * decoded, nothing reported. `1`-`4` = the buffer's target in display refreshes (`1` the default to try).
 *
 * The rule, once per display refresh (a "beat", [onBeat]):
 * - while more than [target] + 1 frames wait, the OLDEST is dropped (counted: `dropped_to_catch_up`) -- so the
 *   pacer can never fall behind: a frame waits at most [target] refreshes beyond its first chance;
 * - then the oldest waiting frame (if any) is released for this refresh; none waiting = the panel repeats the last
 *   frame (counted: `empty_beats`, apart from those inside a pause of 2 s or more with nothing at all).
 * So a frame that arrives late by less than [target] refreshes still has its own refresh, a burst is dropped down to
 * the target (the delay never grows), and a stall drains the buffer and then fills it again from the next arrivals.
 * A 60 fps stream into a 59.94 Hz panel fills the buffer by one frame every ~16.7 s; the catch-up rule then drops
 * one, here and counted, instead of the display dropping one unseen.
 *
 * Generic over the frame (the decoder's output buffer index; a test's number) and driven by the caller's clock, so
 * the JVM tests run it on a made-up clock.
 */
class FramePace<T>(val target: Int, periodNs: Long) {
    companion object {
        const val PROPERTY = "debug.privyhub.frame_pace"
        const val MAX_TARGET = 4
        const val PAUSE_NS = 2_000_000_000L
        private const val CAP = 1 shl 16

        /** The property's value: 1-4 = the target in refreshes; anything else = null (off, today). */
        fun parse(value: String?): Int? {
            val n = value?.trim()?.toIntOrNull() ?: return null
            return if (n in 1..MAX_TARGET) n else null
        }

        /** The property, read through reflection; a failed read is absent (off). */
        fun targetFromSystem(): Int? =
            try {
                val get = Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
                parse(get.invoke(null, PROPERTY) as? String)
            } catch (_: Throwable) {
                null
            }

        // B261: the user's blind choice ("the smoother one", the frame-pace sitting 2026-11-30) made to stick: a
        // default by device class, as the loss guard's (B244). The property set (anything but empty) decides on
        // either device exactly as [parse] does: 1-4 the target, `0` or anything else off. Not set: on a "tv" (the
        // onn) one refresh; on a "handheld", or a device whose class is not known, off (today's) until the tablet
        // has its own sitting -- no object, the handheld's picture path byte for byte today's.
        const val DEFAULT_TV_TARGET = 1
        const val WHY_PROPERTY = "property"
        const val WHY_TV = "default: tv"
        const val WHY_HANDHELD = "default: handheld"
        const val WHY_OTHER = "default: class not known"

        /** B261: the target (null = off) and why. */
        data class Choice(val target: Int?, val why: String)

        fun choose(value: String?, deviceClass: String?): Choice {
            if (!value?.trim().isNullOrEmpty()) return Choice(parse(value), WHY_PROPERTY)
            return when (deviceClass) {
                BuildIdentity.TV -> Choice(DEFAULT_TV_TARGET, WHY_TV)
                BuildIdentity.HANDHELD -> Choice(null, WHY_HANDHELD)
                else -> Choice(null, WHY_OTHER)
            }
        }

        /** B261: [choose] on the property read through reflection; a failed read is "not set". */
        fun chooseFromSystem(deviceClass: String?): Choice =
            choose(
                try {
                    val get = Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
                    get.invoke(null, PROPERTY) as? String
                } catch (_: Throwable) {
                    null
                },
                deviceClass
            )

        private fun pct(v: LongArray, n: Int, q: Double): Long? {
            if (n == 0) return null
            val s = v.copyOf(n).also { it.sort() }
            return s[((n - 1) * q).toInt()]
        }
    }

    val periodNs: Long = if (periodNs in 4_000_000L..50_000_000L) periodNs else 16_666_667L

    private class Waiting<T>(val item: T, val arrivedNs: Long, val firstBeat: Long)

    private val lock = Any()
    private val waiting = ArrayDeque<Waiting<T>>()
    private var beat = 0L                    // beats seen
    private var lastBeatNs = Long.MIN_VALUE
    private var lastArrivalNs = Long.MIN_VALUE
    private var framesIn = 0L
    private var released = 0L
    private var dropped = 0L
    private var emptyBeats = 0L
    private var maxWaiting = 0
    private val delays = LongArray(CAP)    // added delay per released frame, ns (beats waited beyond the first chance)
    private var nDelays = 0
    private var maxDelayNs = 0L

    /** A decoded frame, in decode order, at [nowNs]. Its first chance is the next beat. */
    fun offer(item: T, nowNs: Long) {
        synchronized(lock) {
            waiting.addLast(Waiting(item, nowNs, beat + 1))
            framesIn += 1
            lastArrivalNs = nowNs
            if (waiting.size > maxWaiting) maxWaiting = waiting.size
        }
    }

    /** What one beat does: the frames to drop (oldest first) and the frame to release for this refresh (or null). */
    class Decision<T>(val drop: List<T>, val release: T?)

    /** One display refresh, at its time [beatNs] (increasing). */
    fun onBeat(beatNs: Long): Decision<T> {
        synchronized(lock) {
            beat += 1
            lastBeatNs = beatNs
            val drop = ArrayList<T>(0)
            while (waiting.size > target + 1) {
                drop.add(waiting.removeFirst().item)
                dropped += 1
            }
            val w = waiting.pollFirst()
            if (w == null) {
                // a pause (nothing at all for 2 s) is not a late frame
                if (framesIn > 0 && beatNs - lastArrivalNs < PAUSE_NS) emptyBeats += 1
                return Decision(drop, null)
            }
            released += 1
            val added = maxOf(0L, beat - w.firstBeat) * periodNs
            if (nDelays < CAP) delays[nDelays++] = added
            if (added > maxDelayNs) maxDelayNs = added
            return Decision(drop, w.item)
        }
    }

    /** The frames still waiting that [mine] picks (a decoder closing: its own), handed back oldest first and not
     *  counted as drops; the others (a rebuilt decoder's) stay. */
    fun drain(mine: (T) -> Boolean): List<T> =
        synchronized(lock) {
            val out = ArrayList<T>()
            val it = waiting.iterator()
            while (it.hasNext()) {
                val w = it.next()
                if (mine(w.item)) {
                    out.add(w.item)
                    it.remove()
                }
            }
            out
        }

    fun waitingCount(): Int = synchronized(lock) { waiting.size }

    // for the JVM tests (no org.json there)
    internal fun droppedTotal(): Long = synchronized(lock) { dropped }
    internal fun releasedTotal(): Long = synchronized(lock) { released }
    internal fun emptyBeatsTotal(): Long = synchronized(lock) { emptyBeats }
    internal fun maxWaitingSeen(): Int = synchronized(lock) { maxWaiting }
    internal fun maxAddedDelayNs(): Long = synchronized(lock) { maxDelayNs }
    internal fun addedDelayPctNs(q: Double): Long? = synchronized(lock) { pct(delays, nDelays, q) }

    /** The session report's `frame_pace` object. [refreshHz] the display's rate (for the expected 60-into-59.94 drops). */
    fun report(refreshHz: Float, sessionMs: Long): JSONObject =
        synchronized(lock) {
            JSONObject().apply {
                put("schema", "privyhub_frame_pace_v1")
                put("target_refreshes", target)
                put("period_ms", periodNs / 1_000_000.0)
                put("refresh_hz", refreshHz.toDouble())
                put("beats", beat)
                put("frames_in", framesIn)
                put("released", released)
                put("dropped_to_catch_up", dropped)
                put("empty_beats", emptyBeats)
                put("max_waiting", maxWaiting)
                pct(delays, nDelays, 0.5)?.let { put("added_delay_p50_ms", it / 1_000_000.0) }
                pct(delays, nDelays, 0.95)?.let { put("added_delay_p95_ms", it / 1_000_000.0) }
                put("added_delay_max_ms", maxDelayNs / 1_000_000.0)
                // a 60 fps stream into this panel: the drops a minute the rates alone make (59.94 Hz: 3.6)
                if (refreshHz in 20f..240f && refreshHz < 60f) put("rate_drops_expected_per_min", (60.0 - refreshHz) * 60.0)
                if (sessionMs > 0) put("dropped_per_min", dropped * 60_000.0 / sessionMs)
                put("note", "added delay = refreshes a frame waited beyond its first chance; dropped = oldest frames over the target, " +
                    "including the one a 60 fps stream makes every ~16.7 s on a 59.94 Hz panel")
            }
        }
}

/**
 * B252: the display's beat for the decoder thread. The main thread's Choreographer writes each vsync's time
 * ([noteVsync]); the decoder thread asks for the next refresh to fill. Before any vsync is seen the grid is anchored
 * on the first call (the period from the display's reported rate).
 */
class VsyncGrid(val periodNs: Long) {
    @Volatile
    private var anchorNs = 0L

    fun noteVsync(frameTimeNs: Long) {
        anchorNs = frameTimeNs
    }

    /** The first vsync at or after [tNs] on the grid. */
    fun vsyncAtOrAfter(tNs: Long): Long {
        var a = anchorNs
        if (a == 0L) {
            anchorNs = tNs
            a = tNs
        }
        val d = tNs - a
        val k = if (d <= 0L) -((-d) / periodNs) else (d + periodNs - 1) / periodNs
        return a + k * periodNs
    }
}
