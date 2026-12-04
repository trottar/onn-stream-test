package com.safeiot.privyhub.streaming

import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.AtomicLong

/**
 * B323 (queue CR): a start is a clean start. 12-03 (twice, the second with the hub's half on): Home twice in ten
 * seconds, the code "Could not bring the game back", then RESUME on the menu's message opened a stream whose video
 * arrived at the full rate and was queued (1,469-1,483 frames) and never shown (0 rendered; 14 frames held inside the
 * codec), and the hub never logged the stream's start (its gate needs pictures). The message is shown by the menu's
 * onResume, which comes BEFORE the finishing stream screen's onDestroy: RESUME pressed at once opened a new stream
 * screen while the old one still held its decoder (a worker joined for 1 s at most, then left to stop by itself),
 * its sockets and its host stop (posted on a thread after the report). Here, process-wide:
 *  - each stream screen that is ending is [begin]-marked first (at the code, before the message, and at its stop),
 *    then [localDone] once its own pipeline is down and [hostDone] once its stop has reached the hub (or failed);
 *  - every MediaCodec the app built and has not released is counted ([codecOpened] / [codecReleased]);
 *  - a new stream's start waits ([decide]) until nothing is ending and no codec is alive, at most [WAIT_BOUND_MS];
 *    past it the start goes on (the start's own watch then ends it with the code, which a second RESUME clears).
 * The rule is pure ([TeardownGate]) and driven by the caller's clock, so the JVM tests run it on a made-up one.
 */
object StreamTeardown {
    /** 5 s: the old screen's decoder join (1 s), its report and stop POSTs on the local network (well under 1 s each
     *  on 12-03's rows), with room. */
    const val WAIT_BOUND_MS = 5_000L
    const val POLL_MS = 50L

    val gate = TeardownGate()
    private val live = AtomicInteger(0)
    private val tokens = AtomicLong(0)

    /** A stream screen's own token. */
    fun newToken(): Long = tokens.incrementAndGet()

    fun codecOpened() { live.incrementAndGet() }
    fun codecReleased() { live.updateAndGet { (it - 1).coerceAtLeast(0) } }
    fun liveCodecs(): Int = live.get()

    fun begin(token: Long, nowMs: Long = System.nanoTime() / 1_000_000L) = gate.begin(token, nowMs)
    fun localDone(token: Long) = gate.localDone(token)
    fun hostDone(token: Long) = gate.hostDone(token)

    /** For [token]'s start at [startAskedMs]: wait, or go (clean, or after the bound). */
    fun decide(token: Long, startAskedMs: Long, nowMs: Long = System.nanoTime() / 1_000_000L): TeardownGate.Decision =
        gate.decide(token, startAskedMs, nowMs, liveCodecs(), WAIT_BOUND_MS)
}

class TeardownGate {
    enum class Decision { GO_CLEAN, WAIT, GO_AFTER_BOUND }

    private class Ending(val sinceMs: Long) { var local = false; var host = false }

    private val ending = LinkedHashMap<Long, Ending>()

    /** The waits that went on clean, and those that went on at the bound (the report's numbers). */
    var waitedClean = 0L; private set
    var wentAtBound = 0L; private set

    @Synchronized
    fun begin(token: Long, nowMs: Long) {
        if (!ending.containsKey(token)) ending[token] = Ending(nowMs)
    }

    @Synchronized
    fun localDone(token: Long) {
        ending[token]?.let { it.local = true; settle(token, it) }
    }

    @Synchronized
    fun hostDone(token: Long) {
        ending[token]?.let { it.host = true; settle(token, it) }
    }

    private fun settle(token: Long, e: Ending) {
        if (e.local && e.host) ending.remove(token)
    }

    /** How many other stream screens are still ending (not [token] itself). */
    @Synchronized
    fun endingOthers(token: Long): Int = ending.keys.count { it != token }

    /**
     * [token]'s start, first asked at [startAskedMs]: go at once when no other screen is ending and no codec is
     * alive; else wait, up to [boundMs] from the ask; past it go (a screen that never reported its end, or a codec
     * that never stopped, must not keep the game from starting).
     */
    @Synchronized
    fun decide(token: Long, startAskedMs: Long, nowMs: Long, liveCodecs: Int, boundMs: Long): Decision {
        val busy = ending.keys.any { it != token } || liveCodecs > 0
        if (!busy) {
            if (nowMs > startAskedMs) waitedClean++
            return Decision.GO_CLEAN
        }
        if (nowMs - startAskedMs < boundMs) return Decision.WAIT
        // a screen that never reported its end is let go here, so the next start does not wait for it again
        ending.keys.filter { it != token }.forEach { ending.remove(it) }
        wentAtBound++
        return Decision.GO_AFTER_BOUND
    }
}
