package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * B243 (client): debug.privyhub.shown_pace=1 -- the time between frames handed to the screen, as a histogram and
 * as display refreshes missed. Absent: no object (the decoder's hook stays null, nothing is reported or sent).
 */
class B243ShownPaceTest {
    private val ms = 1_000_000L

    @Test
    fun absentIsNull() {
        assertTrue(!ShownPace.parse(null) && !ShownPace.parse("") && !ShownPace.parse("0") && !ShownPace.parse("yes"))
        assertTrue(ShownPace.parse("1") && ShownPace.parse(" 1 "))
        assertNull(ShownPace.fromSystem { 60f })                       // the JVM has no SystemProperties: off
    }

    @Test
    fun theDecoderHookIsNullByDefaultAndTheSourceGuardsEveryUse() {
        // the hook is a null-safe call on the render path; the activity sets it only from a non-null ShownPace
        val src = File("src/main/java/streaming/AvcLowLatencyDecoder.kt").readText()
        assertTrue(src.contains("var onShown: ((Long) -> Unit)? = null"))
        assertTrue(src.contains("onShown?.invoke(System.nanoTime())"))
        val act = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        assertEquals(2, Regex("shownPace\\?\\.let \\{ sp -> d\\.onShown = ").findAll(act).count())
        assertEquals(1, Regex("shownPace\\?\\.let \\{ sp -> root\\.put\\(\"shown_pace\"").findAll(act).count())
        assertEquals(1, Regex("\\(shownPace\\?\\.heartbeatQuery\\(\\) \\?: \"\"\\)").findAll(act).count())
    }

    @Test
    fun bucketsAndMissedRefreshesAt60Hz() {
        val p = ShownPace(60f)
        assertEquals(16_666_666L, p.periodNs)
        var t = 1_000 * ms
        p.onShown(t)
        for (gap in listOf(16_667_000L, 16_667_000L, 33_333_000L, 50_000_000L, 66_667_000L, 150 * ms, 17 * ms)) {
            t += gap
            p.onShown(t)
        }
        // 16.7 -> <=20 (x2), 33.3 -> 33-50 (just over 33), 50.0 -> 33-50, 66.7 -> 50-100, 150 -> >100, 17 -> <=20
        assertEquals(listOf(3L, 0L, 2L, 1L, 1L), p.histogram())
        // missed: 33.3 -> 1, 50 -> 2, 66.7 -> 3, 150 -> 8 (9 periods), the steady ones 0
        assertEquals(14L, p.missedTotal())
        assertEquals(150.0, p.maxGapMs(), 0.001)
    }

    @Test
    fun aPauseIsNotALateFrame() {
        val p = ShownPace(60f)
        p.onShown(0L)
        p.onShown(16_667_000L)
        p.onShown(16_667_000L + 2_500 * ms)                           // the pause menu: 2.5 s with no frame
        p.onShown(16_667_000L + 2_500 * ms + 16_667_000L)
        assertEquals(listOf(2L, 0L, 0L, 0L, 0L), p.histogram())
        assertEquals(1L, p.pausesTotal())
        assertEquals(0L, p.missedTotal())
    }

    @Test
    fun heartbeatWindowResetsEachRead() {
        val p = ShownPace(60f)
        var t = 0L
        p.onShown(t)
        for (i in 0 until 3) { t += 16_667_000L; p.onShown(t) }
        t += 120 * ms; p.onShown(t)
        assertEquals("&shown_hist=3,0,0,0,1&shown_missed=6", p.heartbeatQuery().substringBefore("&shown_over25"))   // B262: today's two fields first, unchanged
        assertEquals("&shown_hist=0,0,0,0,0&shown_missed=0", p.heartbeatQuery().substringBefore("&shown_over25"))   // B262: today's two fields first, unchanged
        t += 16_667_000L; p.onShown(t)
        assertEquals("&shown_hist=1,0,0,0,0&shown_missed=0", p.heartbeatQuery().substringBefore("&shown_over25"))   // B262: today's two fields first, unchanged
        assertEquals(listOf(4L, 0L, 0L, 0L, 1L), p.histogram())     // the session's totals are kept
    }

    @Test
    fun anUnreadableRefreshRateIsSixtyHertz() {
        assertEquals(ShownPace.DEFAULT_PERIOD_NS, ShownPace(0f).periodNs)
        assertEquals(60f, ShownPace(Float.NaN).refreshHz)
        assertEquals(20_000_000L, ShownPace(50f).periodNs)
    }
}
