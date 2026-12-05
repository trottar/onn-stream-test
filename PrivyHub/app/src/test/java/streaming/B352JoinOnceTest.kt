package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** B352 (queue CY): one press, one join, one stream screen; a taken port is never a crash. */
class B352JoinOnceTest {

    @Test
    fun endsSwitchHereJoinsOnceWhenThePollHandsTheSwitchBack() {
        // 12-05 case 10(b): the switch's answer launched the join; the next poll's "move" pickup of the same id
        // launched it again 53 ms later. The answer marks the id; the pickup's begin is dropped.
        val g = Cast.JoinGuard()
        assertTrue(g.press(0L))
        g.answered()
        assertTrue(g.begin("m1", 1_200L))              // the switch's answer
        assertFalse(g.begin("m1", 1_253L))             // the poll's pickup of the same move
        assertEquals(1, g.dropped)
    }

    @Test
    fun theButtonCannotBePressedTwice() {
        val g = Cast.JoinGuard()
        assertTrue(g.press(0L))
        assertFalse(g.press(100L))                     // the switch still out
        g.answered()
        assertTrue(g.begin("m1", 1_000L))
        assertFalse(g.press(1_100L))                   // its join still starting
        g.settled()                                    // the stream screen came and went: the menu back
        assertTrue(g.press(30_000L))
    }

    @Test
    fun aSecondJoinInsideOneIsDroppedWhateverItsId() {
        val g = Cast.JoinGuard()
        assertTrue(g.begin("m1", 0L))
        assertFalse(g.begin("m2", 500L))
        assertTrue(g.begin("m2", Cast.JOIN_HOLD_MS + 1L))   // a failed launch never blocks for good
        g.settled()
        assertFalse(g.begin("m1", Cast.JOIN_HOLD_MS * 3))   // an id joined once is never joined again
        assertTrue(g.begin("m3", Cast.JOIN_HOLD_MS * 3))
    }

    @Test
    fun everyPlaceSwitchHereLivesGoesThroughTheSameGuard() {
        // the menu bar, END's dialog and the game's page all call castSwitchHere (one guard instance per activity):
        // a press from one while another's switch is out is dropped
        val g = Cast.JoinGuard()
        assertTrue(g.press(0L))       // END's dialog
        assertFalse(g.press(50L))     // the menu bar, pressed meanwhile
        assertFalse(g.press(60L))     // the game's page
    }

    @Test
    fun oneStreamScreenPerStart() {
        val o = Cast.StreamOpenGuard()
        assertTrue(o.open(0L))
        assertFalse(o.open(113L))                      // the second stream start 113 ms later
        o.menuBack()
        assertTrue(o.open(60_000L))
        assertTrue(o.open(60_000L + Cast.OPEN_HOLD_MS))   // a screen that never came never blocks for good
        assertEquals(1, o.dropped)
    }

    @Test
    fun aTakenPortIsOneRetryThenNull() {
        var tries = 0
        val slept = mutableListOf<Long>()
        val r = BindSoft.open({ tries += 1; throw java.net.BindException("bind failed: EADDRINUSE") },
            sleep = { slept.add(it) })
        assertNull(r)
        assertEquals(2, tries)
        assertEquals(listOf(BindSoft.RETRY_MS), slept)
    }

    @Test
    fun aPortFreedByTheRetryIsUsed() {
        var tries = 0
        val r = BindSoft.open({ tries += 1; if (tries == 1) throw java.net.BindException("in use") else "socket" },
            sleep = {})
        assertEquals("socket", r)
        assertEquals(2, tries)
    }

    @Test
    fun aRealTakenPortFailsSoft() {
        val held = java.net.DatagramSocket(0)
        try {
            val r = BindSoft.open({ java.net.DatagramSocket(held.localPort) }, sleep = {})
            assertNull(r)
        } finally {
            held.close()
        }
    }

    @Test
    fun theHubIsToldOnlyWhenItSaysFailFast() {
        assertTrue(Cast.failFastOffered(switchOn = true, failFast = 1))
        assertFalse(Cast.failFastOffered(switchOn = true, failFast = 0))    // tonight's hub: the 45-s bound tells it
        assertFalse(Cast.failFastOffered(switchOn = false, failFast = 1))
    }

    @Test
    fun theWordsArePlain() {
        assertFalse(BindSoft.WORDS.contains("EADDRINUSE"))
        assertFalse(BindSoft.WORDS.contains("bind"))
        assertTrue(BindSoft.WORDS.contains("menu"))
    }
}
