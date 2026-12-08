package com.safeiot.privyhub.streaming

import org.json.JSONArray
import org.json.JSONObject

/**
 * B395 (queue DF): PrivyHub's own connection first, the Tailscale app as its fallback. Only when "Use PrivyHub's own
 * connection" is on (or the in-app property); `debug.privyhub.conn_fallback=0` = today's app (the setting decides, no
 * fallback). With the setting off nothing here runs.
 *
 * - The app uses its own connection, as today.
 * - **To the fallback:** its own connection cannot start, or loses the hub (no peer, its calls failing, or a movie's
 *   read stalled with no bytes) for longer than [TROUBLE_MS], **and** the Tailscale app's way to the hub answers (one
 *   status call, [PROBE_MS]): the menu's calls and a movie's reads go that way. A game's stream only at its next start.
 *   Why 4 s: the movie player's read time-out is 8 s (DefaultHttpDataSource's default); trouble judged at 4 s plus a
 *   1.5-s probe is 5.5 s, so the player's own retry at 8 s already opens the fallback's way and the movie goes on,
 *   where before it broke. A shorter bound would flip on a relayed hiccup (12-06: relayed spells of 1-2 min played on).
 * - **Back:** its own connection answered steadily for [STEADY_MS] (60 s, every look good), and only at a safe point:
 *   no movie read running (between movies) or at a retry the player makes anyway — never by breaking a read that works.
 * - The Tailscale app not answering: nothing changes from today, and the report says no fallback was there.
 * - Every change goes into the health block's connection changes (B391) and the movie's report (B392), with its time
 *   and why.
 *
 * Pure rules here, on the caller's clock; the Android watcher is [ConnFallbackAndroid].
 */
object ConnFallback {
    const val PROPERTY = "debug.privyhub.conn_fallback"
    const val TROUBLE_MS = 4_000L
    const val PROBE_MS = 1_500L
    const val STEADY_MS = 60_000L

    fun on(value: String?): Boolean = value?.trim() != "0"

    /** B399 (queue DG): until a full buffer's pause is shown not to read as trouble on a device, the fallback is off by
     *  default on the TV class (the TV box has the Tailscale app, so a probe would answer and move a healthy movie).
     *  `1` turns it on there; `0` is off everywhere; elsewhere unset = on, as queue DF. */
    fun onFor(value: String?, deviceClass: String?): Boolean = when (value?.trim()) {
        "0" -> false
        "1" -> true
        else -> deviceClass != BuildIdentity.TV
    }

    enum class Look { OK, NO_PEER, CALLS_FAILING, READ_STALLED, NOT_STARTED }
    enum class Act { NONE, PROBE_FALLBACK, TO_FALLBACK, TO_OWN }

    /** One second's look: the built-in node's word ("direct", "relayed", other = no peer, "" = not started), how long
     *  a movie's read has been seen stalled (-1 none; the read itself is "stalled" after MovieReport.READ_GAP_MS
     *  without a byte, B399: only while the player waits for data), the calls failed in a row. Relayed is not trouble by itself (12-06: relayed spells played on). */
    fun lookOf(conn: String, readStalledForMs: Long, failedCalls: Int): Look = when {
        conn.isEmpty() -> Look.NOT_STARTED
        conn != "direct" && conn != "relayed" -> Look.NO_PEER
        readStalledForMs >= 1_000L -> Look.READ_STALLED
        failedCalls >= 2 -> Look.CALLS_FAILING
        else -> Look.OK
    }

    data class Change(val atMs: Long, val to: String, val why: String)

    /** One device's choice. [look] each second; [probed] the Tailscale app's answer; [safePoint] between movies or at
     *  a retry. Thread-safe. */
    class Chooser {
        var carrying = false; private set
        var lastProbeAnswered: Boolean? = null; private set
        /** B421: the trouble that moved it to the fallback while it carries ("" otherwise), for the reports' why. */
        @Volatile var carryingWhy: String = ""; private set
        private var troubleSince = -1L
        private var troubleWhy = ""
        private var steadySince = -1L
        private var probing = false
        private val changes = ArrayList<Change>()
        private var seq = 0                      // changes ever made; each reader keeps its own cursor

        private fun add(c: Change) {
            changes.add(c); seq++
            while (changes.size > 50) changes.removeAt(0)
            DeviceHealth.connLog.note(c.atMs, "fallback_" + c.to, c.why)   // B391: in the health block at once
        }

        /** The changes after cursor [since] (a reader's own), and the new cursor. */
        @Synchronized fun changesSince(since: Int): Pair<List<Change>, Int> {
            val n = (seq - since).coerceIn(0, changes.size)
            return changes.takeLast(n) to seq
        }

        @Synchronized fun look(nowMs: Long, l: Look, safePoint: Boolean): Act {
            if (!carrying) {
                if (l == Look.OK) { troubleSince = -1L; return Act.NONE }
                if (troubleSince < 0L) { troubleSince = nowMs; troubleWhy = l.name.lowercase() }
                if (nowMs - troubleSince >= TROUBLE_MS && !probing) { probing = true; return Act.PROBE_FALLBACK }
                return Act.NONE
            }
            // carrying: back to its own only once it answered steadily, and only at a safe point
            if (l != Look.OK) { steadySince = -1L; return Act.NONE }
            if (steadySince < 0L) steadySince = nowMs
            if (nowMs - steadySince >= STEADY_MS && safePoint) {
                carrying = false; steadySince = -1L; troubleSince = -1L; carryingWhy = ""
                add(Change(nowMs, "own", "steady_${STEADY_MS / 1000}s"))
                return Act.TO_OWN
            }
            return Act.NONE
        }

        /** The probe's answer. Answered: the fallback carries from now. Not: nothing changes (today's), noted. */
        @Synchronized fun probed(nowMs: Long, answered: Boolean): Act {
            probing = false
            lastProbeAnswered = answered
            if (!answered) {
                add(Change(nowMs, "no_fallback", troubleWhy.ifEmpty { "trouble" }))
                troubleSince = nowMs          // judged again after another bound
                return Act.NONE
            }
            carrying = true; steadySince = -1L; carryingWhy = troubleWhy.ifEmpty { "trouble" }
            add(Change(nowMs, "tailscale_app", troubleWhy.ifEmpty { "trouble" }))
            return Act.TO_FALLBACK
        }

    }

    /** The process-wide chooser (one device, one connection). */
    val chooser = Chooser()
    @Volatile var fallbackHost: String? = null

    fun carrying(): Boolean = chooser.carrying

    /** The host the app dials: its own connection's loopback (as today), or the fallback's while it carries. */
    fun hostFor(ownLoopbackHost: String): String = fallbackHost.takeIf { carrying() && !it.isNullOrBlank() } ?: ownLoopbackHost

    /** The Tailscale app's way: the stored host when it is an overlay address, else the hub's overlay name. */
    fun fallbackHostFor(storedHost: String, hubName: String): String =
        if (OverlayInApp.isOverlayHost(storedHost)) storedHost else hubName

    /** A movie's read for a URL built on [fromHost] goes to [toHost] (same port, path and query). */
    fun rewriteHost(url: String, fromHost: String, toHost: String): String {
        if (fromHost.isEmpty() || toHost.isEmpty() || fromHost == toHost) return url
        val marker = "://$fromHost:"
        val i = url.indexOf(marker)
        return if (i < 0) url else url.substring(0, i) + "://" + toHost + ":" + url.substring(i + marker.length)
    }

    /** The report's part (no host ever): carrying or not, and whether the Tailscale app answered its last probe
     *  (null = never asked; false = no fallback was there). The changes themselves are in the health block's
     *  connection changes (noted at once) and in a movie's own record (its own cursor). */
    fun reportJson(): JSONObject {
        val o = JSONObject()
        o.put("on", propertyOnCached)
        o.put("carrying", chooser.carrying)
        o.put("tailscale_app_answered", chooser.lastProbeAnswered ?: JSONObject.NULL)
        return o
    }

    @Volatile var propertyOnCached = false

    fun changesJson(list: List<Change>): JSONArray {
        val arr = JSONArray()
        for (c in list) { val x = JSONObject(); x.put("at_ms", c.atMs); x.put("to", c.to); x.put("why", c.why); arr.put(x) }
        return arr
    }
}
