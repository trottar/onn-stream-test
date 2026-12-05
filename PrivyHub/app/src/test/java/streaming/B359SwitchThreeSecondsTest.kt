package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * B359 / B363 (queue DA): the two causes that kept the in-flight line out, and the gate on a warm join. The 12-05 fast
 * proof's rows (evidence/SWITCH_FAST_PROOF_2026-12-05.md 1 and 5) replayed as the app's states. Names made up.
 */
class B359SwitchThreeSecondsTest {

    // the first device's owner word while its game is switched away: the hub still says owned here, paused
    private val stillMine = Cast.ownerWord(true, true, true, "Phone", "g")

    private fun shownAway(word: Cast.OwnerWord) = Cast.shownWithMoving(word, "away", "Proof script")

    @Test
    fun proofRow1TheBarIsDrawnOverThePausedPictureAtOnce() {
        // 16:57:19Z: the moving word "away" at the first read, a paused picture on the bar (the game is paused)
        val w = shownAway(stillMine)
        val drawn = Cast.barDrawn(switchOn = true, inflight = true, ownedHere = w.ownedHere, ownerName = w.ownerName,
            paused = w.paused, hasPausedFrame = true)
        assertEquals("Playing on Proof script\nSWITCH HERE", drawn.label)
        assertTrue(drawn.labelShown)            // before: GONE for 4.4-4.7 s, until the other device resumed it
        assertTrue(drawn.pictureShown)          // over the picture (the label's own dim backing)
    }

    @Test
    fun theDrawnStateWithoutThePictureAndWithoutTheLine() {
        val w = shownAway(stillMine)
        // no picture: shown, as before
        assertTrue(Cast.barDrawn(true, true, w.ownedHere, w.ownerName, true, hasPausedFrame = false).labelShown)
        // an older hub (no in-flight line): today's drawing, the label hidden over a picture
        val old = Cast.barDrawn(true, false, false, "Tablet", true, hasPausedFrame = true)
        assertEquals("Playing on Tablet\nSWITCH HERE", old.label)
        assertFalse(old.labelShown)
        // this device's own paused game: RESUME PLAYING, hidden over its picture as today (the picture is the button)
        val mine = Cast.barDrawn(true, true, true, "Phone", true, hasPausedFrame = true)
        assertEquals("RESUME\nPLAYING", mine.label)
        assertFalse(mine.labelShown)
        assertEquals("GAME\nRUNNING", Cast.barDrawn(true, true, true, "Phone", false, false).label)
        // no switch at all: today's
        assertEquals("RESUME\nPLAYING", Cast.barDrawn(false, false, null, "", true, false).label)
    }

    @Test
    fun proofRow5ATapOnAGameMovingAwayOnlySaysSo() {
        // 17:04:44Z: the preview, the title and the game page's Resume, each tapped while the script's switch held
        val away = Cast.movingAwayTo(inflight = true, here = "away", toName = "Proof script")
        assertEquals("Proof script", away)
        val w = shownAway(stillMine)
        repeat(3) {
            assertEquals(Cast.Tap.MOVING_AWAY, Cast.tapAction(true, true, w.ownedHere, away))
        }
        assertEquals("It's moving to Proof script.", Cast.movingAwayWords(away))
        assertEquals("It's moving to another device.", Cast.movingAwayWords(null))
        assertEquals("another device", Cast.movingAwayTo(true, "away", ""))
    }

    @Test
    fun theTapOtherwiseAsBefore() {
        assertNull(Cast.movingAwayTo(true, "coming", "Tablet"))
        assertNull(Cast.movingAwayTo(true, "busy", "Tablet"))
        assertNull(Cast.movingAwayTo(false, "away", "Tablet"))          // an older hub: never
        assertEquals(Cast.Tap.SWITCH_HERE, Cast.tapAction(true, true, false, null))
        assertEquals(Cast.Tap.OPEN, Cast.tapAction(true, true, true, null))
        assertEquals(Cast.Tap.SWITCH_HERE, Cast.tapAction(true, false, false, "x"))   // no line: today's
        assertEquals(Cast.Tap.OPEN, Cast.tapAction(false, false, null, null))
    }

    @Test
    fun proofRow5ARefusalNeverOpensAStreamWithTheLine() {
        // the three rows: switch_refused reason=owned_here → not_owner call=native-stream-start (the app's open)
        assertEquals(Cast.Refusal.REDRAW, Cast.onSwitchRefused(inflight = true, refused = "owned_here"))
        assertEquals(Cast.Refusal.SAY, Cast.onSwitchRefused(inflight = true, refused = "moving"))
        assertEquals(Cast.Refusal.SAY, Cast.onSwitchRefused(inflight = true, refused = "busy"))
        assertEquals(Cast.Refusal.REDRAW, Cast.onSwitchRefused(inflight = true, refused = "no_game"))
        // without the line: B351's (a stale bar on this device's own game opens it)
        assertEquals(Cast.Refusal.OPEN_STREAM, Cast.onSwitchRefused(inflight = false, refused = "owned_here"))
        assertEquals(Cast.Refusal.REDRAW, Cast.onSwitchRefused(inflight = false, refused = "no_game"))
        for (r in listOf("owned_here", "moving", "busy", "no_game", "pause_failed", "")) {
            assertTrue(Cast.onSwitchRefused(true, r) != Cast.Refusal.OPEN_STREAM)
        }
    }

    @Test
    fun b363AWarmJoinResumesAfterTwoCleanTicks() {
        assertEquals(2, Cast.readyCleanTicks(recovery = false, join = true, gateOn = true, warm = true, warmGateOn = true))
        // the property puts it back to the join's three
        assertEquals(3, Cast.readyCleanTicks(false, true, true, warm = true, warmGateOn = false))
        assertFalse(Cast.warmGateOn("0"))
        assertTrue(Cast.warmGateOn(null))
        assertTrue(Cast.warmGateOn(""))
        assertTrue(Cast.warmGateOn("1"))
        // a join that fell back to a fresh start (no `warm` in the answer): three, as B357
        assertEquals(3, Cast.readyCleanTicks(false, true, true, warm = false, warmGateOn = true))
        // a fresh start keeps six, warm word or not
        assertEquals(6, Cast.readyCleanTicks(false, join = false, gateOn = true, warm = true, warmGateOn = true))
        // the join gate off (debug.privyhub.join_gate=0): six, as before
        assertEquals(6, Cast.readyCleanTicks(false, true, gateOn = false, warm = true, warmGateOn = true))
        // the recovery's own count
        assertEquals(3, Cast.readyCleanTicks(recovery = true, join = true, gateOn = true, warm = true, warmGateOn = true))
    }

    @Test
    fun b363OnlyTheHubsOwnWordMakesItWarm() {
        assertTrue(Cast.startWasWarm(true))
        assertFalse(Cast.startWasWarm(false))
        assertFalse(Cast.startWasWarm(null))               // an older hub, or the line off: no key
        assertTrue(BuildIdentity.DEBUG_PROPERTIES.contains(Cast.WARM_GATE_PROPERTY))
    }
}
