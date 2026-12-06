package com.safeiot.privyhub.streaming

import org.json.JSONArray
import org.json.JSONObject

/**
 * B391 (queue DF): the device's health, in every game report, in every movie report (B392) and on a beat of its own
 * (once a minute while the app is in front, whatever screen) to a hub whose status says `diag.device_health: 1`.
 * `debug.privyhub.device_health=0` = today's app: no watchdog, no frame listener, no block, no beat.
 *
 * This file is the pure part (counters, the choosing of the connection's words, the gate and the block's JSON), on the
 * caller's clock, so the JVM tests can hold it; [DeviceHealthAndroid] gathers on a background thread and sends.
 *
 * Never in a block: an address, a device id, a title, a movie's name or path, a network's name. Numbers, booleans and
 * short lower-case tokens only (the hub keeps nothing else either).
 */
object DeviceHealth {
    const val PROPERTY = "debug.privyhub.device_health"

    fun on(value: String?): Boolean = value?.trim() != "0"

    /** A block is gathered at most this often (the beat, a game report and a movie report share it). */
    const val MIN_GAP_MS = 10_000L
    /** The beat while the app is in front. */
    const val BEAT_MS = 60_000L
    /** The main thread not run for more than each of these: counted (and the worst kept) since the last block. */
    val STALL_MS = longArrayOf(100L, 700L, 3_000L)
    /** The watchdog's ping: posted to the main thread this often (only after the last one ran). */
    const val PING_MS = 100L
    /** Connection changes kept between two blocks (the oldest dropped first, the count kept). */
    const val CONN_CHANGES_MAX = 20

    // ---- the main thread -----------------------------------------------------------------------------------------

    /** The watchdog's counts: each late ping's delay noted; [take] gives them since the last block and starts again. */
    class StallCounter {
        private val counts = LongArray(STALL_MS.size)
        private var worst = 0L
        private var pings = 0L

        @Synchronized fun note(delayMs: Long) {
            pings++
            for (i in STALL_MS.indices) if (delayMs > STALL_MS[i]) counts[i]++
            if (delayMs > worst) worst = delayMs
        }

        /** Over 100 / 700 / 3000 ms, the worst and the pings (for the tests: [take] builds the JSON). */
        @Synchronized fun peek(): List<Long> = counts.toList() + worst + pings

        @Synchronized fun take(): JSONObject {
            val o = JSONObject()
            o.put("over_100_ms", counts[0]); o.put("over_700_ms", counts[1]); o.put("over_3000_ms", counts[2])
            o.put("worst_ms", worst); o.put("pings", pings)
            counts.fill(0L); worst = 0L; pings = 0L
            return o
        }
    }

    /** Skipped frames from each drawn frame's duration (FrameMetrics: only frames the app drew; no vsync asked). */
    class FrameCounter {
        private var frames = 0L
        private var skipped = 0L
        private var worstSkipped = 0L
        private var slow = 0L

        /** One drawn frame of [durationNs] at a refresh of [frameNs]: frames it held the screen beyond its own. */
        @Synchronized fun note(durationNs: Long, frameNs: Long) {
            if (frameNs <= 0L || durationNs <= 0L) return
            frames++
            val s = (durationNs / frameNs) - 1L
            if (s > 0L) { skipped += s; slow++; if (s > worstSkipped) worstSkipped = s }
        }

        /** Drawn, skipped, slow frames, the worst (for the tests). */
        @Synchronized fun peek(): List<Long> = listOf(frames, skipped, slow, worstSkipped)

        @Synchronized fun take(): JSONObject {
            val o = JSONObject()
            o.put("drawn", frames); o.put("skipped", skipped); o.put("slow_frames", slow); o.put("worst_skipped", worstSkipped)
            frames = 0L; skipped = 0L; worstSkipped = 0L; slow = 0L
            return o
        }
    }

    // ---- the connection ------------------------------------------------------------------------------------------

    /** The connection in use, in the report's words: its own ("in_app"), the Tailscale app's, or the hub's own network. */
    enum class Conn(val word: String) { IN_APP("in_app"), TAILSCALE_APP("tailscale_app"), HOME_NETWORK("home_network") }

    /**
     * Which connection carries the calls now and who decided. [inAppMode] the in-app mode (0 off); [decidedWhy] its
     * decision's why ("property" or "setting"); [fallbackOn] B395's fallback carrying the traffic; [viaOverlayHost]
     * the hub dialled by its overlay address (the Tailscale app's way) rather than the home network's.
     */
    fun connInUse(inAppMode: Int, decidedWhy: String, fallbackOn: Boolean, viaOverlayHost: Boolean): Pair<Conn, String> =
        when {
            inAppMode != 0 && fallbackOn -> Conn.TAILSCALE_APP to "fallback"
            inAppMode != 0 -> Conn.IN_APP to (if (decidedWhy == "property") "property" else "setting")
            viaOverlayHost -> Conn.TAILSCALE_APP to "setting"
            else -> Conn.HOME_NETWORK to "setting"
        }

    /** One change of the built-in connection's state (direct, relayed, no peer, restarted), or of B395's choice. */
    data class ConnChange(val atMs: Long, val state: String, val why: String)

    /** Every change since the last block, with its time (epoch ms); a state equal to the last is not a change. */
    class ConnLog {
        private val changes = ArrayList<ConnChange>()
        private var dropped = 0L
        private var last: String? = null

        @Synchronized fun note(atMs: Long, state: String, why: String = "") {
            val s = token(state) ?: return
            if (s == last && why.isEmpty()) return
            last = s
            changes.add(ConnChange(atMs, s, token(why) ?: ""))
            while (changes.size > CONN_CHANGES_MAX) { changes.removeAt(0); dropped++ }
        }

        @Synchronized fun lastState(): String? = last

        @Synchronized fun peek(): List<ConnChange> = changes.toList()

        @Synchronized fun take(): JSONObject {
            val arr = JSONArray()
            for (c in changes) {
                val o = JSONObject(); o.put("at_ms", c.atMs); o.put("state", c.state)
                if (c.why.isNotEmpty()) o.put("why", c.why)
                arr.put(o)
            }
            val o = JSONObject(); o.put("changes", arr); o.put("dropped", dropped)
            changes.clear(); dropped = 0L
            return o
        }
    }

    /** The process-wide log: the conn poller, the overlay's restarts and B395's choice all note into it. */
    val connLog = ConnLog()

    /** A short lower-case token, or null (anything that could name a thing never goes into a block). */
    fun token(s: String?): String? {
        val t = s?.trim()?.lowercase() ?: return null
        return if (Regex("^[a-z0-9_]{1,24}$").matches(t) && !Regex("^[0-9a-f]{13,}$").matches(t)) t else null
    }

    // ---- the gate --------------------------------------------------------------------------------------------------

    /** One block at most every [MIN_GAP_MS] (a block asked sooner reuses the last: never gathered twice). */
    class Gate(private val minGapMs: Long = MIN_GAP_MS) {
        private var lastAt = -1L
        @Synchronized fun mayGather(nowMs: Long): Boolean {
            if (lastAt >= 0L && nowMs - lastAt < minGapMs) return false
            lastAt = nowMs
            return true
        }
    }

    /** The beat is sent: the property on, the hub's status says the line is on, the app in front, a minute since. */
    fun beatNow(propertyOn: Boolean, hubSaysOn: Boolean, inFront: Boolean, sinceLastBeatMs: Long): Boolean =
        propertyOn && hubSaysOn && inFront && (sinceLastBeatMs < 0L || sinceLastBeatMs >= BEAT_MS)

    /** The hub's status says `diag.<key>: 1` (absent on a hub without the line: false). */
    fun hubSays(statusJson: JSONObject?, key: String): Boolean =
        statusJson?.optJSONObject("diag")?.optInt(key, 0) == 1

    // ---- the processor ---------------------------------------------------------------------------------------------

    /** The app's own processor share since the last block, in % of one core. */
    fun cpuPercent(cpuMsDelta: Long, wallMsDelta: Long): Double =
        if (wallMsDelta <= 0L || cpuMsDelta < 0L) 0.0 else Math.round(cpuMsDelta * 1000.0 / wallMsDelta) / 10.0

    /** `/proc/loadavg`'s first number, or null where the device refuses it (most Android 8+ devices refuse /proc/stat;
     *  loadavg is read where allowed and said "refused" otherwise). */
    fun parseLoad(text: String?): Double? = text?.trim()?.split(Regex("\\s+"))?.firstOrNull()?.toDoubleOrNull()

    /** The app's resident set from `/proc/self/statm` (pages), in MB. */
    fun rssMb(statm: String?, pageBytes: Long = 4096L): Long? =
        statm?.trim()?.split(Regex("\\s+"))?.getOrNull(1)?.toLongOrNull()?.let { it * pageBytes / (1024L * 1024L) }
}
