package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Queue DD, the app's half: B378 the stream screen closes at once on a notice; B379 every ask of a join lets the
 * decoder give way; B380 the join's look every 100 ms. Pure rules on a made-up clock. How long the close takes on a
 * device, and what a device's decoder does after an ask, are not JVM questions: only a device run shows them.
 */
class B378SwitchCloseAndAsksTest {

    // ---- B378 -----------------------------------------------------------------------------------------------------------

    @Test
    fun onlyACloseOnANoticeHasNoTransition() {
        for (why in Cast.CloseWhy.values()) {
            assertEquals(why == Cast.CloseWhy.NOTICE, Cast.closeWithoutTransition(true, why))
            assertFalse("off: every close as before", Cast.closeWithoutTransition(false, why))
        }
    }

    @Test
    fun theNoticesThatCloseTheStreamAreMovedAndEnded() {
        fun n(kind: String) = Cast.Notice(kind, "words", "r1", false, 0.1)
        assertTrue(Cast.closesStream(n("moved")))
        assertTrue(Cast.closesStream(n("ended")))
        for (k in listOf("move_failed", "started", "", "cast")) assertFalse(k, Cast.closesStream(n(k)))
    }

    @Test
    fun thePipelineLeavesTheMainThreadOnlyOnAFinishOnANotice() {
        for (on in listOf(true, false)) for (fin in listOf(true, false)) for (notice in listOf(true, false)) {
            assertEquals(on && fin && notice, Cast.stopOffMainThread(on, fin, notice))
        }
    }

    @Test
    fun theProperty() {
        assertTrue(Cast.propertyOn(null))
        assertTrue(Cast.propertyOn(""))
        assertTrue(Cast.propertyOn("1"))
        assertFalse(Cast.propertyOn("0"))
        assertFalse(Cast.propertyOn(" 0 "))
        assertEquals("debug.privyhub.notice_close", Cast.NOTICE_CLOSE_PROPERTY)
    }

    // ---- B379 -----------------------------------------------------------------------------------------------------------

    private fun watch() = ResumeWatch(runMs = 5_000L, gapMs = 1_000L)

    @Test
    fun aSecondAskWhileTheWatchRunsLetsTheDecoderGiveWay() {
        // proof 3: the first ask gave way and the picture came back (picked up, the 5-s run); the picture stopped again
        // inside the run, and the second ask was sent with decoder_may_give_way=false. Now it may.
        val w = watch()
        assertTrue(w.onJoinStall(1_500L, 1_000L, 50L, everyAsk = true))
        assertTrue(w.mayGiveWay(1_600L, 0L, 50L))
        w.rebase(0L)
        assertEquals(ResumeWatch.Action.PICKED_UP, w.tick(2_000L, 12L))
        assertTrue(w.inRun)
        assertTrue("the second ask re-arms the stop", w.onJoinStall(2_600L, 2_100L, 15L, everyAsk = true))
        assertFalse(w.inRun)
        assertTrue("the decoder may give way at the next parameter sets", w.mayGiveWay(2_700L, 1_600L, 15L))
    }

    @Test
    fun queueDcsAskStandsWithThePropertyOff() {
        val w = watch()
        assertTrue(w.onJoinStall(1_500L, 1_000L, 50L))
        assertTrue(w.mayGiveWay(1_600L, 0L, 50L))
        w.rebase(0L)
        assertEquals(ResumeWatch.Action.PICKED_UP, w.tick(2_000L, 12L))
        assertFalse(w.onJoinStall(2_600L, 2_100L, 15L))   // the 12-05 row: decoder_may_give_way=false
        assertFalse(w.mayGiveWay(2_700L, 1_600L, 15L))
    }

    @Test
    fun aSecondAskAfterAFewFramesTooFewToPickUp() {
        // the stop's frame count is taken again at the second ask: the frames shown after the first ask no longer block
        val w = watch()
        assertTrue(w.onJoinStall(1_500L, 1_000L, 50L, everyAsk = true))
        assertTrue(w.mayGiveWay(1_600L, 0L, 50L))
        w.rebase(0L)
        assertEquals(ResumeWatch.Action.NONE, w.tick(2_000L, 4L))   // 4 frames: not picked up
        assertFalse("before the second ask the 4 frames block it", w.mayGiveWay(2_550L, 1_600L, 4L))
        assertTrue(w.onJoinStall(2_600L, 2_100L, 4L, everyAsk = true))
        assertTrue(w.mayGiveWay(2_700L, 1_600L, 4L))
    }

    @Test
    fun theRebuildLoopIsStillBounded() {
        // MAX_GIVE_WAY give-ways an ask, STALL_ASKS_MAX asks a join: 6 rebuilds at most
        val w = watch()
        var rebuilds = 0
        var t = 1_500L
        repeat(Cast.STALL_ASKS_MAX) {
            assertTrue(w.onJoinStall(t, t - 500L, 0L, everyAsk = true))
            repeat(10) { if (w.mayGiveWay(t + 10L, t, 0L)) { rebuilds++; w.rebase(0L) }; t += 250L }
        }
        assertEquals(Cast.STALL_ASKS_MAX * ResumeWatch.MAX_GIVE_WAY, rebuilds)
        assertEquals(6, rebuilds)
    }

    @Test
    fun theOrderAFirstAskQuietASecondAskThatMayGiveWayAFrameNoFreshStart() {
        // the join on the 100-ms look: first frame 1.0 s; quiet → ask 1; the picture back at 1.8 s, flowing to 2.1 s;
        // quiet → ask 2 (the resume watch still in its run) gives way; a frame at 3.0 s; no fresh start to 7 s
        val jw = Cast.JoinWatch(true)
        val rw = watch()
        var lastFrame = -1L
        var rendered = 0L
        val asks = mutableListOf<Pair<Long, Boolean>>()
        var t = 0L
        while (t <= 7_000L) {
            if (t == 1_000L) { lastFrame = t; rendered = 50L }
            if (t in 1_800L..2_100L || t >= 3_000L) { lastFrame = t; rendered++ }
            if (t % ResumeWatch.TICK_MS == 0L) rw.tick(t, rendered)
            val age = if (lastFrame < 0L) -1L else t - lastFrame
            val look = jw.look(t, warm = true, fellBack = false, released = false, readyInFlight = false,
                sinceAnswerMs = t, outputAgeMs = age, hadFirstFrame = lastFrame >= 0L)
            assertTrue("no fresh start at $t", look != Cast.JoinLook.FRESH_START && look != Cast.JoinLook.GIVE_BACK)
            if (look == Cast.JoinLook.ASK_KEYFRAME) {
                val mayGiveWay = rw.onJoinStall(t, t - age, rendered, everyAsk = true)
                asks.add(t to mayGiveWay)
                if (rw.mayGiveWay(t + 50L, 0L, rendered)) { rendered = 0L; rw.rebase(0L) }
            }
            t += Cast.JOIN_LOOK_MS
        }
        assertEquals(listOf(1_500L to true, 2_600L to true), asks)
    }

    @Test
    fun theSameOrderWithQueueDcsAskFallsBack() {
        // the 12-05 rows' order with ask_give_way=0, no frame after the second ask: the fall-back, as in proof 3
        val jw = Cast.JoinWatch(true)
        val rw = watch()
        var lastFrame = -1L
        var rendered = 0L
        var t = 0L
        val seen = mutableListOf<Pair<Long, Cast.JoinLook>>()
        while (t <= 7_000L) {
            if (t == 1_000L) { lastFrame = t; rendered = 50L }
            if (t in 1_800L..2_100L) { lastFrame = t; rendered++ }
            if (t % ResumeWatch.TICK_MS == 0L) rw.tick(t, rendered)
            val age = if (lastFrame < 0L) -1L else t - lastFrame
            val look = jw.look(t, true, false, false, false, t, age, lastFrame >= 0L)
            if (look == Cast.JoinLook.ASK_KEYFRAME) {
                val give = rw.onJoinStall(t, t - age, rendered)
                seen.add(t to look)
                if (seen.size == 2) assertFalse(give)
                if (rw.mayGiveWay(t + 50L, 0L, rendered)) { rendered = 0L; rw.rebase(0L) }
            }
            if (look == Cast.JoinLook.FRESH_START) { seen.add(t to look); break }
            t += Cast.JOIN_LOOK_MS
        }
        assertEquals(listOf(1_500L to Cast.JoinLook.ASK_KEYFRAME, 2_600L to Cast.JoinLook.ASK_KEYFRAME,
            3_600L to Cast.JoinLook.FRESH_START), seen)
    }

    @Test
    fun aWatchThatIsNotUpIsTakenAsBefore() {
        for (every in listOf(true, false)) {
            val w = watch()
            assertTrue(w.onJoinStall(1_500L, 1_000L, 50L, everyAsk = every))
            assertEquals(1L, w.joinStalls)
        }
    }

    // ---- B380 -----------------------------------------------------------------------------------------------------------

    @Test
    fun theAsksTimeForEachTick() {
        val at100 = (0L until 100L).map { Cast.askAtQuietMs(100L, it) }
        assertEquals(500L, at100.minOrNull())
        assertEquals(599L, at100.maxOrNull())
        val at250 = (0L until 250L).map { Cast.askAtQuietMs(250L, it) }
        assertEquals(500L, at250.minOrNull())
        assertEquals(749L, at250.maxOrNull())   // proof 3: 509-751 ms on the gate's tick
    }

    @Test
    fun theWatchAsksAtTheFirstLookPastHalfASecond() {
        // the JoinWatch looked at every tick, the picture stopped at each phase: the ask's quiet as the rule says
        for (tick in listOf(100L, 250L)) for (phase in listOf(0L, 1L, 37L, 99L)) {
            val jw = Cast.JoinWatch(true)
            val stopAt = 1_000L + phase
            var t = 1_000L
            var askedAge = -1L
            while (t < 3_000L && askedAge < 0L) {
                val age = if (t < stopAt) 0L else t - stopAt
                if (jw.look(t, true, false, false, false, t, age, true) == Cast.JoinLook.ASK_KEYFRAME) askedAge = age
                t += tick
            }
            assertEquals("tick $tick phase $phase", Cast.askAtQuietMs(tick, phase % tick), askedAge)
            assertTrue(askedAge in 500L until 500L + tick)
        }
    }

    @Test
    fun theLooksProperty() {
        assertEquals(100L, Cast.JOIN_LOOK_MS)
        assertEquals(100L, Cast.joinLookMs(null))
        assertEquals(100L, Cast.joinLookMs(""))
        assertEquals(100L, Cast.joinLookMs("x"))
        assertEquals(250L, Cast.joinLookMs("250"))
        assertEquals(250L, Cast.joinLookMs("0"))
        assertEquals(50L, Cast.joinLookMs("10"))
        assertEquals(250L, Cast.joinLookMs("900"))
        assertEquals(150L, Cast.joinLookMs(" 150 "))
    }

    @Test
    fun ownTickOnlyWhenFasterThanTheGates() {
        assertTrue(Cast.joinLookOwnTick(100L, Cast.WARM_TICK_MS))
        assertFalse("250 = tonight: the gate's tick looks", Cast.joinLookOwnTick(250L, Cast.WARM_TICK_MS))
        assertFalse(Cast.joinLookOwnTick(Cast.joinLookMs("0"), Cast.WARM_TICK_MS))
        assertTrue(Cast.joinLookOwnTick(Cast.QUIET_CHECK_MS, Cast.WARM_TICK_MS))
        assertEquals("the quiet read's own check", Cast.QUIET_CHECK_MS, Cast.JOIN_LOOK_MS)
    }

    // ---- every property listed ----------------------------------------------------------------------------------------

    @Test
    fun theThreePropertiesAreListed() {
        for (p in listOf(Cast.NOTICE_CLOSE_PROPERTY, Cast.ASK_GIVE_WAY_PROPERTY, Cast.JOIN_LOOK_PROPERTY)) {
            assertTrue(p, p in BuildIdentity.DEBUG_PROPERTIES)
        }
        assertEquals(listOf("debug.privyhub.ask_give_way", "debug.privyhub.join_look_ms", "debug.privyhub.notice_close"),
            listOf(Cast.ASK_GIVE_WAY_PROPERTY, Cast.JOIN_LOOK_PROPERTY, Cast.NOTICE_CLOSE_PROPERTY))
    }
}
