package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * B365 (queue DB): the first device's stream screen reads the cast status as soon as its picture goes quiet (a warm
 * switch held its packets), so it closes on the notice well inside 1.0 s and before the 1.0-s "Reconnecting".
 */
class B365SwitchLastSecondsTest {

    /** The first device's screen, 100-ms checks from the hold (its last frame at 0 ms); returns the read's time. */
    private fun firstQuietRead(on: Boolean, lastFrameMs: Long = 0L, untilMs: Long = 2_000L): Long? {
        var read = false
        var t = 0L
        while (t <= untilMs) {
            val age = t - lastFrameMs
            if (Cast.quietReadDue(on, age, read)) return t
            t += Cast.QUIET_CHECK_MS
        }
        return null
    }

    @Test
    fun theQuietReadComesBeforeReconnectingEveryTime() {
        // the 12-05 proof: the notice was on the hub before the hold (told first); the screen read it only at its
        // next 1-s watch, 1.85-2.12 s once. Now: a read at 250-350 ms of quiet, whatever the hold's phase
        for (phase in 0L until Cast.QUIET_CHECK_MS) {
            val at = firstQuietRead(true, lastFrameMs = -phase)!!
            val age = at + phase
            assertTrue("read at quiet $age ms", age in Cast.QUIET_READ_MS until Cast.QUIET_READ_MS + Cast.QUIET_CHECK_MS)
            assertTrue(age < 1_000L)                 // the stream's "Reconnecting" is at 1,000 ms of quiet (DESYNC_MS)
        }
    }

    @Test
    fun oneReadAQuietSpellAndNeverWithoutAPicture() {
        assertTrue(Cast.quietReadDue(true, 300L, false))
        assertFalse(Cast.quietReadDue(true, 300L, true))       // already read this spell
        assertFalse(Cast.quietReadDue(true, -1L, false))       // no picture yet: the start's own gate, not quiet
        assertFalse(Cast.quietReadDue(true, 100L, false))      // frames still coming
        assertFalse(Cast.quietReadDue(false, 5_000L, false))   // not a switch hub's stream: tonight's 1-s watch only
        assertEquals(null, firstQuietRead(false))
    }

    @Test
    fun eachNewBehaviourHasItsProperty() {
        assertEquals("debug.privyhub.quiet_read", Cast.QUIET_READ_PROPERTY)
        assertEquals("debug.privyhub.warm_tick_ms", Cast.WARM_TICK_PROPERTY)
        assertEquals("debug.privyhub.warm_fall_back", Cast.WARM_FALL_BACK_PROPERTY)
        assertTrue(Cast.propertyOn(null))                   // absent: on
        assertTrue(Cast.propertyOn(""))
        assertFalse(Cast.propertyOn("0"))                   // 0: off (as before queue DB)
        assertFalse(Cast.propertyOn(" 0 "))
        for (p in listOf(Cast.QUIET_READ_PROPERTY, Cast.WARM_TICK_PROPERTY, Cast.WARM_FALL_BACK_PROPERTY)) {
            assertTrue(p, BuildIdentity.DEBUG_PROPERTIES.contains(p))
        }
    }

    // ---- B369: picture → resumed on a warm join ----

    /** The gate on its tick from the first frame (at `phase` ms into a tick): a baseline tick, then `ticks` clean. */
    private fun releaseAfterFirstFrame(ticks: Int, tickMs: Long, phase: Long): Long {
        var t = tickMs - phase            // the first tick after the first frame: the baseline
        var clean = 0
        while (clean < ticks) { t += tickMs; clean++ }
        return t
    }

    @Test
    fun aWarmJoinsGateTicksEvery250AndReleasesInsideTheBudget() {
        assertEquals(250L, Cast.warmTickMs(null))
        assertEquals(250L, Cast.warmTickMs(""))
        assertEquals(500L, Cast.warmTickMs("500"))        // puts it back
        assertEquals(500L, Cast.warmTickMs("0"))
        assertEquals(500L, Cast.warmTickMs("900"))
        assertEquals(100L, Cast.warmTickMs("20"))
        assertEquals(250L, Cast.warmTickMs("x"))
        assertTrue(Cast.fastGateOn(warm = true, joinGate = true, recovery = false, tickMs = 250L))
        assertFalse(Cast.fastGateOn(warm = false, joinGate = true, recovery = false, tickMs = 250L))   // a fresh start
        assertFalse(Cast.fastGateOn(warm = true, joinGate = false, recovery = false, tickMs = 250L))  // join gate off
        assertFalse(Cast.fastGateOn(warm = true, joinGate = true, recovery = true, tickMs = 250L))
        assertFalse(Cast.fastGateOn(warm = true, joinGate = true, recovery = false, tickMs = 500L))   // put back
        assertEquals(Pair(500L, 750L), Cast.releaseWindowMs(Cast.READY_TICKS_WARM, 250L))
        assertEquals(Pair(1_000L, 1_500L), Cast.releaseWindowMs(Cast.READY_TICKS_WARM, 500L))   // DA's, kept by the property
        for (phase in 0L until 250L step 10L) {
            val at = releaseAfterFirstFrame(Cast.READY_TICKS_WARM, 250L, phase)
            assertTrue("phase $phase: $at", at in 500L..750L)
            assertTrue(at <= 1_000L)                      // the budget: resumed ≤ 1.0 s after the picture
        }
    }

    // ---- B370: a warm join with no picture ----

    @Test
    fun aWarmJoinWithNoPictureFallsBackThenGivesBack() {
        val warm = Cast::noPicture
        // the proof's five: first output at 0.8-1.1 s, then quiet; before, given back at 45 s
        assertEquals(Cast.NoPicture.WAIT, warm(true, false, false, 2_000L, 900L))
        assertEquals(Cast.NoPicture.FRESH_START, warm(true, false, false, 2_500L, 1_400L))
        assertEquals(Cast.NoPicture.FRESH_START, warm(true, false, false, 2_500L, -1L))       // never a frame
        assertEquals(Cast.NoPicture.WAIT, warm(true, false, false, 4_000L, 40L))             // a picture flowing
        assertEquals(Cast.NoPicture.WAIT, warm(true, false, true, 9_000L, 5_000L))           // resumed: not this
        // the fresh start of that switch: its own bound, then the game goes back (the fail-fast answer)
        assertEquals(Cast.NoPicture.WAIT, warm(false, true, false, 5_000L, -1L))
        assertEquals(Cast.NoPicture.GIVE_BACK, warm(false, true, false, 6_000L, -1L))
        // a fresh start that is not a fall-back: never touched (tonight's gate and bounds)
        assertEquals(Cast.NoPicture.WAIT, warm(false, false, false, 40_000L, -1L))
        // both bounds well inside the hub's 45-s give-back
        assertTrue(Cast.WARM_PICTURE_BOUND_MS + Cast.FRESH_PICTURE_BOUND_MS + 2_000L < 45_000L)
    }

    @Test
    fun aSwitchFallsBackOnce() {
        assertFalse(Cast.fellBack("b370-move-a"))
        assertTrue(Cast.markFellBack("b370-move-a"))
        assertFalse(Cast.markFellBack("b370-move-a"))       // never twice
        assertTrue(Cast.fellBack("b370-move-a"))
        assertFalse(Cast.fellBack("b370-move-b"))
        assertFalse(Cast.markFellBack(""))                  // not a join
    }
}
