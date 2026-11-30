package com.safeiot.privyhub.streaming

import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.random.Random

/**
 * B259: why the pacer dropped 285-943 frames a minute in the onn's frame-pace sitting (2026-11-30) against B252's
 * made-up clock. The clock here is fitted to the sitting's own unpaced histogram (the 21:32:28 report's
 * `shown_pace.hist` [6682, 1255, 285, 399, 6]: 77 % / 14.5 % / 3.3 % / 4.6 % / 0.1 %): 60 fps, each frame 0-10 ms
 * late, and 6 % of frames 45-80 ms late (the frames behind one queue up behind it). The sitting's long output gaps
 * ended with an idle decoder (codec 10 ms, nothing queued), so the clumps arrive that way.
 */
class B259FittedClockTest {
    private val ms = 1_000_000L
    private val src = 16_666_667L
    private val panel = (1e9 / 59.94).toLong()

    private fun arrivals(n: Int, seed: Int): LongArray {
        val r = Random(seed)
        val a = LongArray(n)
        var prev = 0L
        for (i in 0 until n) {
            var t = 200 * ms + i * src + (r.nextDouble() * 10 * ms).toLong()
            if (r.nextDouble() < 0.06) t += (45 * ms + r.nextDouble() * 35 * ms).toLong()
            t = maxOf(t, prev + 300_000L)
            a[i] = t; prev = t
        }
        return a
    }

    /** (drops a minute, empty beats a minute, added delay p50 ms) for a target. */
    private fun run(a: LongArray, target: Int): Triple<Double, Double, Double> {
        val fp = FramePace<Int>(target, panel)
        var i = 0
        var b = panel
        while (i < a.size) {
            while (i < a.size && a[i] <= b) { fp.offer(i, a[i]); i++ }
            fp.onBeat(b)
            b += panel
        }
        val mins = (a.last() - a.first()) / 6e10
        return Triple(fp.droppedTotal() / mins, fp.emptyBeatsTotal() / mins, fp.addedDelayPctNs(0.5)!! / 1e6)
    }

    @Test
    fun theFittedClockLooksLikeTheSitting() {
        val a = arrivals(36_000, 3)
        val h = LongArray(5)
        for (k in 1 until a.size) h[ShownPace.bucket(a[k] - a[k - 1])]++
        val s = h.map { it.toDouble() / (a.size - 1) }
        assertTrue("<=20 ${s[0]}", s[0] in 0.72..0.84)
        assertTrue("20-33 ${s[1]}", s[1] in 0.10..0.20)
        assertTrue("50-100 ${s[3]}", s[3] in 0.03..0.07)
    }

    @Test
    fun clumpsMakeAsManyDropsAsEmptyBeatsAndOnlyDelayCutsThem() {
        val a = arrivals(36_000, 4)
        val t1 = run(a, 1)
        val t2 = run(a, 2)
        val t3 = run(a, 3)
        println("B259 fitted clock: target 1 $t1, target 2 $t2, target 3 $t3 (drops/min, empty/min, delay p50 ms)")
        // the sitting: one refresh 381-692 drops and 383-943 empty beats a minute; two refreshes 285 / 299
        assertTrue("t1 drops ${t1.first}", t1.first in 250.0..900.0)
        assertTrue("drops ~ empty beats", kotlin.math.abs(t1.first - t1.second) < 0.1 * t1.first)
        assertTrue(t2.first < t1.first && t3.first < t2.first)
        assertTrue("three refreshes halve them at least", t3.first * 2 < t1.first)
        assertTrue(t3.third >= 49.0)                        // at 50 ms of added delay
        // the 60-into-59.94 share is ~3.6 a minute: under 2 % of target 1's drops
        assertTrue(3.6 < 0.02 * t1.first)
    }
}
