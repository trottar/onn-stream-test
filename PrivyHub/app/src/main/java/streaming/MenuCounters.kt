package com.safeiot.privyhub.streaming

import java.util.concurrent.AbstractExecutorService
import java.util.concurrent.ExecutorService
import java.util.concurrent.TimeUnit

/**
 * B426 (queue DK): a laggy menu minute read from the hub next time. Under `debug.privyhub.device_health` (the health
 * beat's own property; small counters, no names): how many times the menu card, the rows and the banner were drawn
 * or rebuilt, how many polls ran (and failed), and the slowest wait from a press's request being queued to its answer.
 * The beat's `menu` block; none when nothing was counted.
 *
 * And, under `debug.privyhub.tap_lane` (on unless `0`): the menu's one-second reads (the cast poll and the owner read)
 * run on their own thread, so a read stuck on a slow or changing connection no longer holds the presses' requests
 * behind it (before: one thread for both; a request waits up to its 2.5-s connect and 5-s read limits).
 */
object MenuCounters {
    const val TAP_LANE_PROPERTY = "debug.privyhub.tap_lane"

    fun tapLaneOn(value: String?): Boolean = value?.trim() != "0"

    fun tapLaneFromSystem(): Boolean = tapLaneOn(try {
        Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            .invoke(null, TAP_LANE_PROPERTY) as? String
    } catch (_: Throwable) {
        null
    })

    class Counts {
        private var menuDraws = 0L
        private var rowsRebuilt = 0L
        private var bannerDraws = 0L
        private var polls = 0L
        private var pollFails = 0L
        private var taps = 0L
        private var tapWorstMs = 0L
        private var focusMoved = 0L   // B430 (queue DN): the focus moved by the app itself (the rows' code)

        @Synchronized fun menuDrawn() { menuDraws++ }
        @Synchronized fun rowsRebuilt() { rowsRebuilt++ }
        @Synchronized fun bannerDrawn() { bannerDraws++ }
        @Synchronized fun poll(ok: Boolean) { polls++; if (!ok) pollFails++ }
        @Synchronized fun focusMoved() { focusMoved++ }
        @Synchronized fun tap(waitMs: Long) { taps++; if (waitMs > tapWorstMs) tapWorstMs = waitMs }

        @Synchronized fun peek(): Map<String, Long> = linkedMapOf(
            "menu_draws" to menuDraws, "rows_rebuilt" to rowsRebuilt, "banner_draws" to bannerDraws,
            "polls" to polls, "poll_fails" to pollFails, "taps" to taps, "tap_worst_ms" to tapWorstMs,
            "focus_moved" to focusMoved)

        /** The minute's counts, then zero; null when nothing was counted. */
        @Synchronized fun take(): Map<String, Long>? {
            val out = peek()
            menuDraws = 0; rowsRebuilt = 0; bannerDraws = 0; polls = 0; pollFails = 0; taps = 0; tapWorstMs = 0; focusMoved = 0
            return if (out.values.all { it == 0L }) null else out
        }
    }

    val counts = Counts()

    /** The presses' executor: timed under the health beat's property (its `0`: the executor as it is). */
    fun presses(inner: ExecutorService): ExecutorService =
        if (DeviceHealth.on(try {
                Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
                    .invoke(null, DeviceHealth.PROPERTY) as? String
            } catch (_: Throwable) {
                null
            })) Timed(inner) else inner

    /** The beat's `menu` block (null: nothing counted this minute, no block). */
    fun takeJson(into: Counts = counts): org.json.JSONObject? =
        into.take()?.let { m -> org.json.JSONObject().also { o -> m.forEach { (k, v) -> o.put(k, v) } } }

    /** The presses' executor, each request timed from being queued to its end (the wait a press sees). */
    class Timed(private val inner: ExecutorService, private val clock: () -> Long = { System.nanoTime() / 1_000_000 },
                private val into: Counts = counts) : AbstractExecutorService() {
        override fun execute(command: Runnable) {
            val queued = clock()
            inner.execute {
                try {
                    command.run()
                } finally {
                    into.tap(clock() - queued)
                }
            }
        }
        override fun shutdown() = inner.shutdown()
        override fun shutdownNow(): MutableList<Runnable> = inner.shutdownNow()
        override fun isShutdown(): Boolean = inner.isShutdown
        override fun isTerminated(): Boolean = inner.isTerminated
        override fun awaitTermination(timeout: Long, unit: TimeUnit): Boolean = inner.awaitTermination(timeout, unit)
    }
}
