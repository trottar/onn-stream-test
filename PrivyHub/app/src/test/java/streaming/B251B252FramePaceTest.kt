package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import kotlin.random.Random

/**
 * B251: the panel's render times paired with the releases (inside shown pace). B252: debug.privyhub.frame_pace --
 * decoded frames released on the display's beat through a small buffer. Every clock here is made up.
 */
class B251B252FramePaceTest {
    private val ms = 1_000_000L
    private val src60 = 16_666_667L                         // the hub's 60 fps
    private val panel = (1e9 / 59.94).toLong()             // the onn's panel, 16.683 ms

    // ------------------------------------------------------------------------------------------- B252: the switch
    @Test
    fun absentIsOffAndOnlyOneToFourTurnsItOn() {
        for (v in listOf(null, "", " ", "0", "5", "-1", "yes", "1.5")) assertNull(v, FramePace.parse(v))
        assertEquals(1, FramePace.parse("1"))
        assertEquals(2, FramePace.parse(" 2 "))
        assertEquals(4, FramePace.parse("4"))
        assertNull(FramePace.targetFromSystem())                 // the JVM has no SystemProperties: off
    }

    @Test
    fun theSourceKeepsTodayWithTheSwitchAbsent() {
        val dec = File("src/main/java/streaming/AvcLowLatencyDecoder.kt").readText()
        // the pacer's branch only with both set; today's release line and hooks untouched
        assertTrue(dec.contains("} else if (framePace != null && vsyncGrid != null) {"))
        assertTrue(dec.contains("var framePace: FramePace<PacedFrame>? = null"))
        assertTrue(dec.contains("var vsyncGrid: VsyncGrid? = null"))
        assertTrue(dec.contains("onShown?.invoke(System.nanoTime())"))
        assertTrue(dec.contains("val fp = framePace ?: return"))           // paceTick does nothing when absent
        assertTrue(dec.contains("var onShownPts: ((Long, Long) -> Unit)? = null"))
        assertEquals(1, Regex("setOnFrameRenderedListener").findAll(dec).count())   // only inside watchPanel
        val act = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        assertEquals(2, Regex("attachPanelAndPace\\(d\\)").findAll(act).count())
        assertTrue(act.contains("framePaceChoice.target?.let { VsyncGrid("))   // B261: the choice by device class
        assertEquals(1, Regex("framePace\\?\\.let \\{ fp ->\\s+val ms").findAll(act).count())   // the report key
        assertTrue(act.contains("shownPace?.let { sp ->\n            d.onShownPts"))           // B251 only with shown pace
    }

    // ------------------------------------------------------------------------------------- B252: the made-up clock
    private data class Ev(val t: Long, val beat: Boolean, val id: Int)

    /** Arrivals (decode-out times, increasing) and beats (one a panel period), run in time order. */
    private fun run(arrivals: LongArray, target: Int, periodNs: Long = panel, endNs: Long = arrivals.last() + 10 * periodNs):
        Pair<FramePace<Int>, List<Pair<Long, Int?>>> {
        val fp = FramePace<Int>(target, periodNs)
        val evs = ArrayList<Ev>()
        arrivals.forEachIndexed { i, t -> evs.add(Ev(t, false, i)) }
        var b = periodNs
        while (b <= endNs) { evs.add(Ev(b, true, -1)); b += periodNs }
        evs.sortWith(compareBy<Ev>({ it.t }, { if (it.beat) 1 else 0 }))
        val out = ArrayList<Pair<Long, Int?>>()
        for (e in evs) if (e.beat) out.add(Pair(e.t, fp.onBeat(e.t).release)) else fp.offer(e.id, e.t)
        return Pair(fp, out)
    }

    /** Today: each frame to the screen when decoded; each refresh shows the newest frame decoded before it. */
    private fun today(arrivals: LongArray, periodNs: Long = panel): IntArray {
        var repeats = 0; var never = 0; var i = 0; var b = periodNs
        var shownAny = false
        while (i < arrivals.size) {
            var n = 0
            while (i < arrivals.size && arrivals[i] <= b) { n++; i++ }
            if (n == 0 && shownAny) repeats++
            if (n > 1) never += n - 1
            if (n > 0) shownAny = true
            b += periodNs
        }
        return intArrayOf(repeats, never)
    }

    /** The onn's decode-out jitter: 60 fps, each frame late by 0-12 ms, one in 40 by a further 18-40 ms (a hiccup
     *  that the next frames queue behind). Fitted to the onn's shown_pace.hist of 2026-11-30 (a played PS2 session:
     *  <=20 ms 78 %, 20-33 16 %, 33-50 2.6 %, 50-100 3.3 %, >100 0.04 %). */
    private fun onnArrivals(n: Int, seed: Int): LongArray {
        val r = Random(seed)
        val a = LongArray(n)
        var prev = 0L
        for (i in 0 until n) {
            var t = 200 * ms + i * src60 + (r.nextDouble() * 12 * ms).toLong()
            if (r.nextInt(40) == 0) t += (18 * ms + r.nextDouble() * 22 * ms).toLong()
            t = maxOf(t, prev + 300_000L)                     // decode order: never before the previous
            a[i] = t; prev = t
        }
        return a
    }

    private fun gapHist(a: LongArray): DoubleArray {
        val h = LongArray(5)
        for (i in 1 until a.size) h[ShownPace.bucket(a[i] - a[i - 1])]++
        return DoubleArray(5) { h[it].toDouble() / (a.size - 1) }
    }

    @Test
    fun theOnnsJitterComesOutOneARefresh() {
        val a = onnArrivals(36_000, 7)                                       // ten minutes
        val h = gapHist(a)
        // the made-up jitter looks like the onn's histogram (shares of the gaps, loosely)
        assertTrue("<=20 ms ${h[0]}", h[0] in 0.65..0.90)
        assertTrue("20-33 ms ${h[1]}", h[1] in 0.08..0.30)
        assertTrue("over 33 ms ${h[2] + h[3]}", h[2] + h[3] in 0.01..0.10)
        val (rep0, nev0) = today(a).let { Pair(it[0], it[1]) }
        println("B252 replay (made-up onn jitter, 10 min): gaps <=20/20-33/33-50/50-100/>100 = " +
            h.joinToString("/") { "%.3f".format(it) } + "; today: refreshes shown twice $rep0, frames never shown $nev0")
        for (target in 1..2) {
            val (fp, out) = run(a, target)
            val ids = out.mapNotNull { it.second }
            for (i in 1 until ids.size) assertTrue("order", ids[i] > ids[i - 1])                // order kept
            assertEquals(36_000L, fp.releasedTotal() + fp.droppedTotal() + fp.waitingCount())   // every frame once
            // empty beats after the first frame and before the last: the panel repeats
            val first = out.indexOfFirst { it.second != null }
            val last = out.indexOfLast { it.second != null }
            val empty = out.subList(first, last).count { it.second == null }
            val maxDelay = fp.maxAddedDelayNs()
            println("B252 target $target: shown twice $empty, dropped ${fp.droppedTotal()} " +
                "(the rates alone: ~36 in 10 min), added delay p50 ${fp.addedDelayPctNs(0.5)!! / 1e6} " +
                "p95 ${fp.addedDelayPctNs(0.95)!! / 1e6} max ${maxDelay / 1e6} ms, max waiting ${fp.maxWaitingSeen()}")
            assertTrue("delay bounded", maxDelay <= target * panel)
            assertTrue("fewer than half of today's repeats", empty * 2 < rep0)
            if (target == 2) assertTrue("two refreshes absorb nearly all ($empty)", empty * 10 < rep0)
        }
    }

    @Test
    fun sixtyIntoFiftyNineNineFourIsACountedDrop() {
        val a = LongArray(3_600 * 2) { 5 * ms + it * src60 }                // two minutes, perfectly steady
        val (fp, out) = run(a, 1)
        val first = out.indexOfFirst { it.second != null }
        val last = out.indexOfLast { it.second != null }
        assertEquals(0, out.subList(first, last).count { it.second == null })   // never a repeat
        // 120 s x 0.06 frames/s = 7.2 frames more than the panel shows: dropped here, counted
        assertTrue("drops ${fp.droppedTotal()}", fp.droppedTotal() in 6L..9L)
        assertTrue(fp.maxAddedDelayNs() <= panel)
        val rep = today(a)
        assertTrue("today the display drops them unseen: ${rep[1]}", rep[1] in 6..9)
    }

    @Test
    fun aBurstNeverGrowsTheDelay() {
        for (target in 1..3) {
            val a = ArrayList<Long>()
            for (i in 0 until 120) a.add(3 * ms + i * src60)
            val burstAt = a.last() + 2 * ms
            for (k in 0 until 12) a.add(burstAt + k * 200_000L)              // twelve frames at once
            for (i in 1..120) a.add(burstAt + i * src60)
            val (fp, out) = run(a.toLongArray(), target)
            assertTrue(fp.maxAddedDelayNs() <= target * panel)
            assertTrue("dropped ${fp.droppedTotal()}", fp.droppedTotal() >= 12L - target - 1)
            // after the burst: one a refresh again, and the buffer back at or under its target + 1
            assertTrue(fp.maxWaitingSeen() <= 14)
            val ids = out.mapNotNull { it.second }
            for (i in 1 until ids.size) assertTrue(ids[i] > ids[i - 1])
        }
    }

    @Test
    fun aStallDrainsAndRecovers() {
        val target = 1
        val a = ArrayList<Long>()
        for (i in 0 until 60) a.add(4 * ms + i * src60)
        val stallEnd = a.last() + 500 * ms                                   // half a second: nothing decoded
        for (k in 0 until 30) a.add(stallEnd + k * 300_000L)                 // the decoder flushes what piled up
        for (i in 1..240) a.add(stallEnd + 2 * ms + i * src60)
        val (fp, out) = run(a.toLongArray(), target)
        assertTrue(fp.maxAddedDelayNs() <= target * panel)
        assertTrue(fp.emptyBeatsTotal() >= 25)                               // the stall is seen as repeats
        // the last three seconds: one frame a refresh, nothing empty
        val tail = out.filter { it.first > stallEnd + 1_000 * ms && it.first < stallEnd + 4_000 * ms }
        assertTrue(tail.size > 150)
        assertEquals(0, tail.count { it.second == null })
    }

    @Test
    fun aClosingDecoderTakesOnlyItsOwnFrames() {
        val fp = FramePace<Pair<String, Int>>(2, panel)
        fp.offer(Pair("old", 1), 1 * ms)
        fp.offer(Pair("new", 1), 2 * ms)
        fp.offer(Pair("old", 2), 3 * ms)
        assertEquals(listOf(Pair("old", 1), Pair("old", 2)), fp.drain { it.first == "old" })
        assertEquals(1, fp.waitingCount())
        assertEquals(Pair("new", 1), fp.onBeat(panel).release)
        assertEquals(0L, fp.droppedTotal())
    }

    @Test
    fun aPauseIsNotCountedAsEmptyBeats() {
        val a = LongArray(60) { 4 * ms + it * src60 }
        val (fp, _) = run(a, 1, endNs = a.last() + 5_000 * ms)
        // the beats more than 2 s after the last frame are a pause, not repeats
        assertTrue("empty ${fp.emptyBeatsTotal()}", fp.emptyBeatsTotal() < 130)
    }

    @Test
    fun theVsyncGridSnapsForwardAndFollowsTheAnchor() {
        val g = VsyncGrid(panel)
        g.noteVsync(1_000 * ms)
        assertEquals(1_000 * ms, g.vsyncAtOrAfter(1_000 * ms))
        assertEquals(1_000 * ms + panel, g.vsyncAtOrAfter(1_000 * ms + 1))
        assertEquals(1_000 * ms + 3 * panel, g.vsyncAtOrAfter(1_000 * ms + 2 * panel + 5 * ms))
        assertEquals(1_000 * ms, g.vsyncAtOrAfter(1_000 * ms - 5 * ms))           // a time before the anchor
        g.noteVsync(1_000 * ms + 10 * panel + 300_000L)                            // the real vsync drifted
        assertEquals(1_000 * ms + 11 * panel + 300_000L, g.vsyncAtOrAfter(1_000 * ms + 10 * panel + 400_000L))
    }

    // --------------------------------------------------------------------------------------- B251: the panel's side
    @Test
    fun panelTimesOnTheGridPairByPtsAndCountTheDropAndTheRepeat() {
        val sp = ShownPace(59.94f)
        val p = sp.periodNs
        var v = 10_000 * ms
        // frames 0..9 released 3 ms before each vsync and rendered 1.5 periods later on the grid; frame 5 is never
        // rendered (frame 6 replaced it): one frame never shown and one refresh shown twice
        for (i in 0 until 10) {
            sp.onReleased(i * 1_000L, v - 3 * ms)
            v += p
        }
        v = 10_000 * ms
        for (i in 0 until 10) {
            val render = v + p / 2 + p
            if (i != 5) sp.onPanel(i * 1_000L, render)
            v += p
        }
        val c = sp.panelCounts()
        assertEquals(9L, c["on_panel"])
        assertEquals(1L, c["never_shown"])
        assertEquals(1L, c["shown_twice"])
        assertEquals(c["gaps"], c["on_grid"])
        assertTrue(sp.trust().startsWith("panel"))
        val d = sp.delayPctNs(0.5)!!
        assertTrue("delay $d", d in (3 * ms + p / 2 + p - 1)..(3 * ms + p / 2 + p + 1))
    }

    @Test
    fun anEchoOfTheReleaseTimeIsNotThePanel() {
        val sp = ShownPace(60f)
        var t = 5_000 * ms
        for (i in 0 until 100) {
            t += 10 * ms + (i % 7) * ms                                       // off the grid, as released
            sp.onReleased(i.toLong(), t)
            sp.onPanel(i.toLong(), t)
        }
        assertTrue(sp.trust().startsWith("echo"))
        assertEquals(0L, sp.panelCounts()["never_shown"])
    }

    @Test
    fun noCallbacksSaysSoAndALateOneUndoesItsCount() {
        val sp = ShownPace(60f)
        assertEquals("no frames", sp.trust())
        sp.onReleased(1L, 1 * ms)
        assertTrue(sp.trust().startsWith("none"))
        sp.onReleased(2L, 18 * ms)
        sp.onReleased(3L, 35 * ms)
        sp.onPanel(2L, 30 * ms)                                               // 1 counted never shown
        assertEquals(1L, sp.panelCounts()["never_shown"])
        sp.onPanel(1L, 29 * ms)                                               // its callback came after all
        assertEquals(0L, sp.panelCounts()["never_shown"])
        assertEquals(1L, sp.panelCounts()["late_after_counted"])
        assertEquals(1L, sp.panelCounts()["out_of_order"])
        sp.onPanel(99L, 40 * ms)                                              // never released: unmatched, ignored
        assertEquals(1L, sp.panelCounts()["unmatched"])
    }

    @Test
    fun theOldShownPaceCountsAreUnchangedByThePanel() {
        val a = ShownPace(60f)
        val b = ShownPace(60f)
        var t = 0L
        for (g in listOf(16_667_000L, 33_333_000L, 16_667_000L, 50 * ms)) {
            t += g
            a.onShown(t)
            b.onShown(t); b.onReleased(t / 1000, t); b.onPanel(t / 1000, t + 20 * ms)
        }
        assertEquals(a.histogram(), b.histogram())
        assertEquals(a.missedTotal(), b.missedTotal())
    }
}
