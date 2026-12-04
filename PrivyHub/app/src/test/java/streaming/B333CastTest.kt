package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * B333: Play on TV and Move, the app's side ([Cast]). Shown only with the hub's word and a pairing; the setting's
 * defaults; the listener's pace; the calls' paths; the words; which notices close a stream.
 */
class B333CastTest {
    private val tv = Cast.Target("dev-tv", "Living room", Cast.TV)
    private val tv2 = Cast.Target("dev-tv2", "Bedroom", Cast.TV)
    private val tab = Cast.Target("dev-tab", "Tablet", Cast.HANDHELD)

    @Test
    fun shownOnlyWithTheHubsWordAndAPairing() {
        assertFalse(Cast.offered(hubHasCast = false, paired = true))     // an older hub, or the flag absent
        assertFalse(Cast.offered(hubHasCast = true, paired = false))     // not paired
        assertTrue(Cast.offered(hubHasCast = true, paired = true))
        assertFalse(Cast.listenerRuns(offered = false, menuInFront = true))
        assertFalse(Cast.listenerRuns(offered = true, menuInFront = false))
        assertTrue(Cast.listenerRuns(offered = true, menuInFront = true))
    }

    @Test
    fun theSettingDefaultsOnForATvOffForAHandheld() {
        assertTrue(Cast.takes(null, Cast.TV))
        assertFalse(Cast.takes(null, Cast.HANDHELD))
        assertFalse(Cast.takes(null, null))
        assertTrue(Cast.takes(true, Cast.HANDHELD))
        assertFalse(Cast.takes(false, Cast.TV))
        assertEquals("Let other devices start games here", Cast.SETTING_LABEL)
    }

    @Test
    fun theListenerAsksOnceASecondAndTheStreamEveryTwo() {
        assertEquals(1_000L, Cast.POLL_MS)
        assertEquals(2_000L, Cast.STREAM_WATCH_MS)
        assertTrue(Cast.RESULT_WAIT_MS > 15_000L + 90_000L)    // past the hub's own bounds
    }

    @Test
    fun paths() {
        assertEquals("/plugins/games/cast-poll?class=tv&menu=1&takes=1", Cast.pollPath(Cast.TV, true, true))
        assertEquals("/plugins/games/cast-poll?class=unknown&menu=0&takes=0", Cast.pollPath(null, false, false))
        assertEquals("/plugins/games/cast-targets?class=tv", Cast.targetsPath(Cast.TV))
        assertEquals("/plugins/games/cast-targets", Cast.targetsPath(null))
        assertEquals("/plugins/games/cast-request?id=a+b&target=dev-tv", Cast.requestPath("a b", "dev-tv", false))
        assertEquals("/plugins/games/cast-request?id=x&target=t&take_over=1", Cast.requestPath("x", "t", true))
        assertEquals("/plugins/games/cast-answer?request=r1&answer=cancelled", Cast.answerPath("r1", "cancelled"))
        assertEquals("/plugins/games/cast-answer?request=r1&answer=failed&text=no+disc",
            Cast.answerPath("r1", "failed", "no disc"))
        assertEquals("/plugins/games/cast-result?request=r1", Cast.resultPath("r1"))
        assertEquals("/plugins/games/cast-move?target=dev-tv", Cast.movePath("dev-tv"))
    }

    @Test
    fun todaysLaunchUrlUnlessACastOrATakeOver() {
        assertEquals("", Cast.launchSuffix(null, false))
        assertEquals("", Cast.launchSuffix("", false))
        assertEquals("&cast=r1", Cast.launchSuffix("r1", false))
        assertEquals("&take_over=1", Cast.launchSuffix(null, true))
        assertEquals("&cast=r1&take_over=1", Cast.launchSuffix("r1", true))
    }

    @Test
    fun moveGoesToTheOtherClassWithItsLabel() {
        assertEquals(Cast.TV, Cast.moveClass(Cast.HANDHELD))
        assertEquals(Cast.HANDHELD, Cast.moveClass(Cast.TV))
        assertNull(Cast.moveClass(null))
        assertNull(Cast.moveLabel(Cast.HANDHELD, emptyList()))           // no target: today's END dialog
        assertEquals("Move to TV", Cast.moveLabel(Cast.HANDHELD, listOf(tv)))
        assertEquals("Move to Tablet", Cast.moveLabel(Cast.TV, listOf(tab)))
        assertEquals("Move to…", Cast.moveLabel(Cast.HANDHELD, listOf(tv, tv2)))
    }

    @Test
    fun wordsForEveryAnswer() {
        assertEquals("Started on Living room.", Cast.resultWords("started", null, "Living room"))
        assertEquals("Cancelled on Living room.", Cast.resultWords("cancelled", "", "Living room"))
        assertEquals("Living room didn't answer in time.", Cast.resultWords("timed_out", null, "Living room"))
        assertEquals("Living room couldn't start it.", Cast.resultWords("failed", null, "Living room"))
        assertEquals("The hub's own words", Cast.resultWords("refused", "The hub's own words", "Living room"))
        assertFalse(Cast.isFinal("pending"))
        assertFalse(Cast.isFinal("picked"))
        for (s in listOf("started", "cancelled", "failed", "timed_out", "refused", "done")) assertTrue(s, Cast.isFinal(s))
    }

    @Test
    fun theTvsStartingLineCountsDown() {
        val p = Cast.Pickup("r1", "cast", "g", "Game One", "Tablet", 5, "Starting Game One — sent from Tablet")
        assertEquals("Starting Game One — sent from Tablet\nStarting in 5… (Cancel to stop it)", Cast.startingLine(p, 5))
        assertEquals("Starting Game One — sent from Tablet", Cast.startingLine(p, 0))
    }

    @Test
    fun onlyANewMovedOrEndedNoticeClosesTheStream() {
        val moved = Cast.Notice("moved", "Moved to Living room", "m1", false, 1.5)
        assertTrue(Cast.closesStream(moved))
        assertTrue(Cast.noticeIsNew(moved, streamOpenMs = 10_000L))
        assertFalse(Cast.noticeIsNew(moved, streamOpenMs = 1_000L))       // older than this stream: an earlier one
        assertTrue(Cast.closesStream(Cast.Notice("ended", "x", null, false, 0.0)))
        assertFalse(Cast.closesStream(Cast.Notice("move_failed", "x", "m1", true, 0.0)))
        assertEquals("moved|m1|Moved to Living room", Cast.noticeKey(moved))
        assertEquals("ended||x", Cast.noticeKey(Cast.Notice("ended", "x", null, false, 0.0)))
    }
}
