package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * B356 / B357 (queue CZ): the app's side of a switch in flight and the faster switch. The 12-05 app proof's rows not
 * met (evidence/SWITCH_APP_PROOF_2026-12-05.md 1, 3, 5, 10) as the app's states. Names made up.
 */
class B356SwitchInFlightTest {

    private val owned = Cast.ownerWord(true, false, true, "Phone", "g")

    @Test
    fun onlyWithTheHubsWords() {
        assertFalse(Cast.inflightOffered(switchOn = true, inflight = 0))
        assertFalse(Cast.inflightOffered(switchOn = false, inflight = 1))
        assertTrue(Cast.inflightOffered(switchOn = true, inflight = 1))
        assertFalse(Cast.oneCallOffered(switchOn = true, oneCall = 0))
        assertTrue(Cast.oneCallOffered(switchOn = true, oneCall = 1))
        assertFalse(Cast.usesJoinInAnswer(oneCall = false, hasJoin = true))     // an older hub's answer: the launch call
        assertFalse(Cast.usesJoinInAnswer(oneCall = true, hasJoin = false))     // the join failed there: the launch call
        assertTrue(Cast.usesJoinInAnswer(oneCall = true, hasJoin = true))
    }

    @Test
    fun row1TheMovingWordShowsTheOtherDeviceAtOnce() {
        // away: the bar says "Playing on Tablet" / SWITCH HERE from the status that says so, whatever owned_here says
        val shown = Cast.shownWithMoving(owned, "away", "Tablet")
        assertEquals(false, shown.ownedHere)
        assertEquals("Tablet", shown.ownerName)
        assertTrue(Cast.showsSwitchHere(true, shown.active, shown.ownedHere))
        assertTrue(shown.key != owned.key)                                    // the bar is redrawn
        // coming / busy / none: the word as the hub's owner word says
        assertEquals(owned, Cast.shownWithMoving(owned, "coming", "Tablet"))
        assertEquals(owned, Cast.shownWithMoving(owned, "busy", "Tablet"))
        assertEquals(owned, Cast.shownWithMoving(owned, null, null))
        // no game: nothing to show
        val none = Cast.ownerWord(false, false, null, "", "")
        assertEquals(none, Cast.shownWithMoving(none, "away", "Tablet"))
        assertEquals("another device", Cast.shownWithMoving(owned, "away", "").ownerName)
    }

    @Test
    fun row1And3TheNoticeRedrawsTheBarItself() {
        val moved = Cast.Notice("moved", "Moved to Tablet", "m1", false, 0.4)
        val takenOver = Cast.Notice("moved", "Moved to Tablet", null, false, 0.4)   // the take-over's notice
        val back = Cast.Notice("move_failed", "Tablet didn't start it. The game is paused here.", "m1", true, 0.1)
        for (n in listOf(moved, takenOver, back)) assertTrue(Cast.redrawOnNotice(true, n))
        assertFalse(Cast.redrawOnNotice(false, moved))                         // without the switch: today's app
        assertFalse(Cast.redrawOnNotice(true, Cast.Notice("other", "x", null, false, 0.0)))
        // and the held word the redraw draws
        val shown = Cast.shownWord(owned, Cast.movedToName(moved), 400L)
        assertEquals(false, shown.ownedHere)
        assertEquals("Tablet", shown.ownerName)
    }

    @Test
    fun theOwnerWordIsReadEverySecondWithTheInFlightHub() {
        assertEquals(1_000L, Cast.ownerReadMs(true))
        assertEquals(Cast.OWNER_READ_MS, Cast.ownerReadMs(false))
        assertTrue(Cast.ownerReadDue(true, true, 1_000L, inflight = true))
        assertFalse(Cast.ownerReadDue(true, true, 1_000L, inflight = false))   // as B351: every second tick
        assertFalse(Cast.ownerReadDue(false, true, 9_000L, inflight = true))
        assertFalse(Cast.ownerReadDue(true, false, 9_000L, inflight = true))
    }

    @Test
    fun row5ATapOnAGameMovingAwayIsTheQuestion() {
        // the status read after the tap says "away": the question, never a stream screen
        val shown = Cast.shownWithMoving(owned, "away", "Tablet")
        assertEquals(Cast.Entry.SWITCH_HERE, Cast.entryAfterRead(true, shown))
        assertEquals(Cast.Entry.OPEN, Cast.entryAfterRead(true, owned))         // the give-back: its own again
    }

    @Test
    fun row10ASwitchThisRunDidNotPressForIsNotJoined() {
        val switchPick = Cast.Pickup("m1", "move", "g", "Game", "Phone", 0, "Game — moved from Phone", switch = true)
        assertFalse(Cast.pickupJoins(switchPick, emptySet()))                 // the restarted app's first poll
        assertTrue(Cast.pickupJoins(switchPick, setOf("m1")))                 // pressed here (B352's guard then drops it)
        val movePick = Cast.Pickup("m2", "move", "g", "Game", "Phone", 0, "Game — moved from Phone")
        assertTrue(Cast.pickupJoins(movePick, emptySet()))                    // Move to <this device>: joined, as before
        val castPick = Cast.Pickup("c1", "cast", "g", "Game", "Phone", 5, "Starting Game — sent from Phone")
        assertTrue(Cast.pickupJoins(castPick, emptySet()))
    }

    @Test
    fun row5And10NotOwnerClosesWithWords() {
        assertTrue(Cast.notOwnerAnswer("not_owner"))
        assertFalse(Cast.notOwnerAnswer(""))
        assertFalse(Cast.notOwnerAnswer(null))
        assertEquals(Cast.refusedStreamWords("Tablet"), Cast.notOwnerWords("Tablet"))
        assertEquals(Cast.refusedStreamWords("another device"), Cast.notOwnerWords(""))
        assertTrue(Cast.notOwnerWords("Tablet").startsWith("This game is playing on Tablet"))
    }

    @Test
    fun b357TheReadyGateOnAJoin() {
        assertEquals(3, Cast.readyCleanTicks(recovery = false, join = true, gateOn = true))
        assertEquals(6, Cast.readyCleanTicks(recovery = false, join = true, gateOn = false))   // the property off
        assertEquals(6, Cast.readyCleanTicks(recovery = false, join = false, gateOn = true))   // a fresh start
        assertEquals(3, Cast.readyCleanTicks(recovery = true, join = false, gateOn = true))    // the recovery's own
        assertTrue(Cast.joinGateOn(null))
        assertTrue(Cast.joinGateOn(""))
        assertTrue(Cast.joinGateOn("1"))
        assertFalse(Cast.joinGateOn("0"))
        assertFalse(Cast.joinGateOn(" 0 "))
        assertTrue(Cast.joinGateFromSystem())                                   // no property on a JVM: on
    }
}
