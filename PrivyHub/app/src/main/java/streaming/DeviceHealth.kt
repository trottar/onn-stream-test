package com.safeiot.privyhub.streaming

import org.json.JSONArray
import org.json.JSONObject

/**
 * B391 (queue DF): the device's health, in every game report, in every movie report (B392) and on a beat of its own
 * (once a minute while the app is in front, whatever screen) to a hub whose status says `diag.device_health: 1`.
 * `debug.privyhub.device_health=0` = no frame listener, no block, no beat (no gathering, no sending). B404 (queue DG): the
 * main-thread watchdog and its once-a-minute log line run under their own property, [WATCHDOG_PROPERTY], on unless `0`,
 * whatever device_health says — so a proof reads the same line with device_health on and off.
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

    /** B404: the main-thread watchdog and its log line (0 = none; device_health does not decide it). */
    const val WATCHDOG_PROPERTY = "debug.privyhub.main_watchdog"
    /** The watchdog's line in the app's log, once a minute while the app is in front (tag [WATCHDOG_TAG]). */
    const val WATCHDOG_LINE_MS = 60_000L
    const val WATCHDOG_TAG = "PrivyHub-Watchdog"

    fun watchdogOn(value: String?): Boolean = value?.trim() != "0"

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
    // B436: the changes kept for every reader, and the readers' names (a beat, a game's report, a movie's report)
    const val CONN_RETAIN = 64
    const val READER_BEAT = "beat"
    const val READER_GAME = "game"
    const val READER_MOVIE = "movie"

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

        /** B404: the watchdog's log line since the last one, and a fresh start (numbers only). */
        @Synchronized fun takeLine(): String {
            val line = "main thread held over_100_ms=${counts[0]} over_700_ms=${counts[1]} over_3000_ms=${counts[2]} " +
                "worst_ms=$worst pings=$pings"
            counts.fill(0L); worst = 0L; pings = 0L
            return line
        }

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

    // B421: the connection in use and who decided are ConnWord's (one function for the beat, a game and a movie).

    /** One change of the built-in connection's state (direct, relayed, no peer, restarted), or of B395's choice. */
    data class ConnChange(val atMs: Long, val state: String, val why: String)

    /** B436: one reader's take: its changes, how many were older than the list keeps, and the changes by direction. */
    data class Taken(val changes: List<ConnChange>, val dropped: Long, val toRelayed: Int, val toDirect: Int)

    /**
     * Every change, with its time (epoch ms); a state equal to the last is not a change.
     * B436 (queue DP): each reader (the beat, a game's report, a movie's report) takes the changes since its own last
     * take. Before, one take cleared the log for all, so whichever read first took the others' changes: the phone's
     * 22:53:00 beat read relayed with no change, and its movie report went relayed → direct with an empty list.
     * Each take also counts the changes in it by direction (`to_relayed`, `to_direct`).
     */
    class ConnLog {
        private val changes = ArrayList<ConnChange>()   // the last [CONN_RETAIN], whoever has read them
        private var firstSeq = 0L                       // the sequence number of changes[0]
        private val cursors = HashMap<String, Long>()   // each reader's next sequence number
        private var last: String? = null

        @Synchronized fun note(atMs: Long, state: String, why: String = "") {
            val s = token(state) ?: return
            if (s == last && why.isEmpty()) return
            last = s
            changes.add(ConnChange(atMs, s, token(why) ?: ""))
            while (changes.size > CONN_RETAIN) { changes.removeAt(0); firstSeq++ }
        }

        @Synchronized fun lastState(): String? = last

        @Synchronized fun peek(): List<ConnChange> = changes.toList()

        /** The beat's take (the name kept for the callers that had one log). */
        fun take(): JSONObject = take(READER_BEAT)

        /** This reader's changes since its own last take (at most [CONN_CHANGES_MAX]; the older ones counted). */
        @Synchronized fun takeFor(reader: String): Taken {
            val end = firstSeq + changes.size
            val from = cursors[reader] ?: firstSeq
            cursors[reader] = end
            var start = maxOf(from, firstSeq)
            var dropped = (firstSeq - from).coerceAtLeast(0L)
            if (end - start > CONN_CHANGES_MAX) { dropped += end - start - CONN_CHANGES_MAX; start = end - CONN_CHANGES_MAX }
            val list = changes.subList((start - firstSeq).toInt(), changes.size).toList()
            return Taken(list, dropped, list.count { it.state == "relayed" }, list.count { it.state == "direct" })
        }

        fun take(reader: String): JSONObject {
            val t = takeFor(reader)
            val arr = JSONArray()
            for (c in t.changes) {
                val o = JSONObject(); o.put("at_ms", c.atMs); o.put("state", c.state)
                if (c.why.isNotEmpty()) o.put("why", c.why)
                arr.put(o)
            }
            val o = JSONObject(); o.put("changes", arr); o.put("dropped", t.dropped)
            o.put("to_relayed", t.toRelayed); o.put("to_direct", t.toDirect)
            return o
        }
    }

    // ---- B435 (queue DP): what the processor's share is spent on, and what of a stream is left on the menu --------

    /**
     * On 12-08 the TV box's menu read 1.1% of one core at 22:50:34 and 11.4% after its game. The 1.1% was a 16-minute
     * average, most of it with the app out of front and its own connection not running; every full minute on its menu
     * with that connection up read 11-20% all day, before a game as after it. So the beat now says how long its share
     * covers (`window_s`), which threads took it (`threads_top`, the five largest by name group, a share of one core
     * each), and on the menu how many of the stream screen's own threads are still alive (`stream_threads_left`).
     */
    const val THREADS_TOP = 5
    val STREAM_THREAD_PREFIXES = listOf("PrivyHub-Native", "PrivyHub-MediaC", "PrivyHub-Stall-", "PrivyHub-Cast-W",
        "PrivyHub-Cast-A", "PrivyHub-Paused", "PrivyHub-Stop-O", "PrivyHub-Relaun", "PrivyHub-Guard-", "PrivyHub-Client")

    /** One /proc/<pid>/task/<tid>/stat line: the thread's name (comm) and its user + system ticks; null if unread. */
    fun parseTaskStat(text: String?): Pair<String, Long>? {
        if (text == null) return null
        val open = text.indexOf('(')
        val close = text.lastIndexOf(')')
        if (open < 0 || close <= open || close + 2 > text.length) return null
        val rest = text.substring(close + 2).trim().split(' ')
        val u = rest.getOrNull(11)?.toLongOrNull() ?: return null      // field 14, utime
        val st = rest.getOrNull(12)?.toLongOrNull() ?: return null     // field 15, stime
        return text.substring(open + 1, close) to (u + st)
    }

    /** A thread's name as a short word: lower case, every run of digits "n", anything else "_"; never a number. */
    fun threadGroup(comm: String): String {
        val t = comm.lowercase().replace(Regex("[0-9]+"), "n").replace(Regex("[^a-z_n]+"), "_").trim('_').take(24)
        return token(t) ?: "other"
    }

    fun isStreamThread(comm: String): Boolean = STREAM_THREAD_PREFIXES.any { comm.startsWith(it) }

    /** Each thread's ticks between two looks, grouped by name, as a share of one core over [wallMs]; the largest few. */
    class ThreadCpu(private val hz: Long = 100L) {
        private var last: Map<Int, Pair<String, Long>> = emptyMap()

        @Synchronized fun take(now: Map<Int, Pair<String, Long>>, wallMs: Long): List<Pair<String, Double>> {
            val before = last
            last = now
            if (before.isEmpty() || wallMs <= 0L) return emptyList()
            val by = HashMap<String, Long>()
            for ((tid, cur) in now) {
                val prev = before[tid] ?: continue
                val d = cur.second - prev.second
                if (d > 0L) by[threadGroup(cur.first)] = (by[threadGroup(cur.first)] ?: 0L) + d
            }
            return by.entries.sortedByDescending { it.value }.take(THREADS_TOP)
                .map { it.key to Math.round(it.value * 1000.0 / hz / wallMs * 1000.0) / 10.0 }
        }
    }

    // ---- B436: what else carries the device's traffic (another VPN app; the wifi and the mobile network) ----------

    /** One network the device has: a VPN (any VpnService; the in-app connection is not one), wifi, mobile, and
     *  whether the VPN holds an address in 100.64.0.0/10 (the Tailscale app's range). Nothing else is kept. */
    data class Net(val vpn: Boolean, val wifi: Boolean, val mobile: Boolean, val cgnat: Boolean = false)

    fun isCgnat(a: ByteArray?): Boolean =
        a != null && a.size == 4 && (a[0].toInt() and 0xff) == 100 && (a[1].toInt() and 0xc0) == 64

    /** `other_vpn` yes or no; `other_vpn_is` none / tailscale_app / other (never a name); `wifi_and_mobile`. */
    data class NetFacts(val otherVpn: Boolean, val otherVpnIs: String, val wifiAndMobile: Boolean)

    fun netFacts(nets: List<Net>): NetFacts {
        val vpns = nets.filter { it.vpn }
        return NetFacts(vpns.isNotEmpty(),
            when {
                vpns.isEmpty() -> "none"
                vpns.all { it.cgnat } -> "tailscale_app"
                else -> "other"
            },
            nets.any { it.wifi && !it.vpn } && nets.any { it.mobile && !it.vpn })
    }

    fun netFactsJson(f: NetFacts): JSONObject = JSONObject().apply {
        put("other_vpn", f.otherVpn); put("other_vpn_is", f.otherVpnIs); put("wifi_and_mobile", f.wifiAndMobile)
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

    /** B404 (queue DG): the beat goes on while a movie plays even when no screen of the app is counted started; otherwise
     *  only while in front, as queue DF. (The menu releases its player when it stops and a game's screen keeps the
     *  display on, so this is a belt: 12-06's sparse beats came from the hub's word, see [HubWord].) A game's screen
     *  stopped is not kept: a game does not play on behind it. */
    fun beatKeeps(inFront: Boolean, screen: String): Boolean = inFront || screen == "movie"

    /** B404: the next beat's delay so beats keep their minute (the beat's own calls do not push the next one later). */
    fun nextBeatDelayMs(beatStartedMs: Long, nowMs: Long): Long = (BEAT_MS - (nowMs - beatStartedMs)).coerceIn(1_000L, BEAT_MS)

    /** B404 (queue DG): the hub's `diag.device_health` word, read at most every [HUB_WORD_MS] and kept when a read
     *  fails. 12-06: once the hub lost the outside, some of its /status answers took 9-10 s; the beat read /status
     *  before every beat with a 3-s time-out, so most beats were dropped (14-35 min apart). The movie's report reads it
     *  once at its start and kept its 30 s. A failed send asks for a fresh read at the next beat. */
    class HubWord {
        private var word: Boolean? = null
        private var readAt = -1L
        @Synchronized fun readDue(nowMs: Long): Boolean = word == null || readAt < 0L || nowMs - readAt >= HUB_WORD_MS
        /** [read] null = the read failed (the last word kept). */
        @Synchronized fun noteRead(nowMs: Long, read: Boolean?) { if (read != null) { word = read; readAt = nowMs } }
        @Synchronized fun sendFailed() { readAt = -1L }
        @Synchronized fun on(): Boolean = word == true
    }

    const val HUB_WORD_MS = 10 * 60_000L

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
