package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * B351 (queue CY): the menu follows the owner without a REFRESH, and no way into the stream opens one on a game another
 * device owns. The names are made up ("Tablet", "Phone", "Living room").
 */
class B351MenuFollowsOwnerTest {
    private fun word(active: Boolean = true, paused: Boolean = true, here: Boolean? = true, owner: String = "Phone") =
        Cast.ownerWord(active, paused, here, owner, "g1")

    private fun moved(name: String) = Cast.Notice("moved", "Moved to $name", "r1", false, 0.2)

    @Test
    fun theOwnerWordIsReadEveryTwoSecondsOnlyWithTheSwitchAndTheListener() {
        assertEquals(2_000L, Cast.OWNER_READ_MS)
        assertEquals(2L, Cast.OWNER_READ_MS / Cast.POLL_MS)                 // every second tick of the 1-s listener
        assertTrue(Cast.ownerReadDue(switchOn = true, running = true, sinceLastMs = 2_000L))
        assertFalse(Cast.ownerReadDue(switchOn = true, running = true, sinceLastMs = 1_000L))   // never a busy loop
        assertFalse(Cast.ownerReadDue(switchOn = false, running = true, sinceLastMs = 60_000L)) // today's app: none
        assertFalse(Cast.ownerReadDue(switchOn = true, running = false, sinceLastMs = 60_000L)) // the menu not in front
    }

    @Test
    fun theBarIsRedrawnOnlyWhenTheOwnerWordChanged() {
        val mine = word(here = true, owner = "Phone")
        assertTrue(Cast.barChanged(null, mine))
        assertFalse(Cast.barChanged(mine.key, word(here = true, owner = "Phone")))
        // switched away: elsewhere, another owner
        assertTrue(Cast.barChanged(mine.key, word(here = false, owner = "Tablet")))
        // switched back
        assertTrue(Cast.barChanged(word(here = false, owner = "Tablet").key, mine))
        // a take-over by a third device (this one not the owner either way)
        assertTrue(Cast.barChanged(word(here = false, owner = "Tablet").key, word(here = false, owner = "Living room")))
        // the game ended by its owner
        assertTrue(Cast.barChanged(word(here = false, owner = "Tablet").key, word(active = false)))
        // paused / running
        assertTrue(Cast.barChanged(word(paused = true).key, word(paused = false)))
    }

    @Test
    fun anEndedGameCarriesNoOwner() {
        val w = Cast.ownerWord(false, false, true, "Phone", "g1")
        assertNull(w.ownedHere)
        assertEquals("", w.ownerName)
        assertEquals("", w.gameId)
    }

    @Test
    fun aNoticeThatChangesTheOwnerIsReadAtOnce() {
        assertTrue(Cast.noticeChangesOwner(moved("Tablet")))
        assertTrue(Cast.noticeChangesOwner(Cast.Notice("ended", "Tablet started another game.", null, false, 0.0)))
        assertTrue(Cast.noticeChangesOwner(Cast.Notice("move_failed", "Tablet didn't start it.", "r1", true, 0.0)))
        assertFalse(Cast.noticeChangesOwner(Cast.Notice("other", "x", null, false, 0.0)))
    }

    @Test
    fun aSwitchAwayShowsPlayingOnAtOnceAndHoldsUntilTheHubAgrees() {
        assertEquals("Tablet", Cast.movedToName(moved("Tablet")))
        assertNull(Cast.movedToName(Cast.Notice("ended", "Moved to x", null, false, 0.0)))
        // the hub keeps this device as owner until the other's picture is up: the bar says "Playing on Tablet"
        val hubStill = word(here = true, owner = "Phone")
        val shown = Cast.shownWord(hubStill, "Tablet", movedAgoMs = 1_500L)
        assertEquals(false, shown.ownedHere)
        assertEquals("Tablet", shown.ownerName)
        assertTrue(Cast.showsSwitchHere(true, true, shown.ownedHere))
        assertEquals("Playing on Tablet", Cast.playingOnLine(shown.ownerName))
        assertFalse(Cast.moveAwayOver(hubStill, 1_500L))
        // the hub agrees (the switch done): the hold is over, its own word shown
        val done = word(here = false, owner = "Tablet")
        assertTrue(Cast.moveAwayOver(done, 6_000L))
        assertEquals(done, Cast.shownWord(done, null, 6_000L))
        // the bound passed (the other device never started it): the hub's word again
        assertTrue(Cast.moveAwayOver(hubStill, Cast.MOVE_AWAY_HOLD_MS))
        assertEquals(hubStill, Cast.shownWord(hubStill, "Tablet", Cast.MOVE_AWAY_HOLD_MS))
        assertTrue(Cast.MOVE_AWAY_HOLD_MS > 45_000L)                       // past the hub's own move bound
        // the game ended meanwhile
        assertTrue(Cast.moveAwayOver(word(active = false), 1_000L))
    }

    @Test
    fun aRefreshNeverStopsARunningListener() {
        assertFalse(Cast.readStatusRemovesTick(running = true))   // before: removed, and never posted again
        assertTrue(Cast.readStatusRemovesTick(running = false))   // B340's three missed polls: stopped, then one read
        val m = Cast.MenuListener()
        m.onStatus(hubHasCast = true, paired = true)
        assertEquals(Cast.Act.START, m.onResume())
        assertEquals(Cast.Act.READ_STATUS, m.onRefresh())
        assertTrue(m.running)
        assertFalse(Cast.readStatusRemovesTick(m.running))
    }

    @Test
    fun everyEntryPointReadsTheOwnerFirst() {
        // RESUME PLAYING, the preview, the title, the game's page, the TV's Game Session line, a notice's RESUME: each
        // goes through openNativeGameStream, which with the switch reads the owner and then decides
        assertEquals(Cast.Entry.OPEN, Cast.entryAfterRead(true, word(here = true)))
        assertEquals(Cast.Entry.OPEN, Cast.entryAfterRead(true, word(here = null)))            // nobody owns it
        assertEquals(Cast.Entry.SWITCH_HERE, Cast.entryAfterRead(true, word(here = false, owner = "Tablet")))
        assertEquals(Cast.Entry.GONE, Cast.entryAfterRead(true, word(active = false)))
        assertEquals(Cast.Entry.OPEN, Cast.entryAfterRead(false, word(here = false)))         // today's app
        // a stale bar during a switch away: the shown word says elsewhere, so RESUME asks Switch here, never opens
        val held = Cast.shownWord(word(here = true), "Tablet", 2_000L)
        assertEquals(Cast.Entry.SWITCH_HERE, Cast.entryAfterRead(true, held))
    }

    @Test
    fun aRefusedStreamClosesItselfInPlainWords() {
        val hub = "This game is playing on Tablet. Choose it from the menu to take it over."
        assertEquals("Tablet", Cast.ownerRefusalName(hub))
        assertEquals("Living room", Cast.ownerRefusalName("This game is playing on Living room. Choose Switch here."))
        assertNull(Cast.ownerRefusalName("Native stream did not remain active"))
        assertNull(Cast.ownerRefusalName(null))
        assertNull(Cast.ownerRefusalName("This game is playing on . x"))
        assertEquals(
            "This game is playing on Tablet, so it can't open here. Choose Switch here on the menu to play it here.",
            Cast.refusedStreamWords("Tablet"),
        )
        assertTrue(Cast.REFUSED_CLOSE_MS in 500L..2_000L)                 // inside about two seconds
    }
}
