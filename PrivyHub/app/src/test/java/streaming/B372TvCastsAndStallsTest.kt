package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Queue DC, the app's half: B373 a join's stall after its first frame is a keyframe ask, not a restart; B374 no bound
 * after the resume; B375 the bar from the menu and the stream. Pure rules on a made-up clock (what the emulator's
 * decoder does with the ask is not a JVM question: only a device shows it).
 */
class B372TvCastsAndStallsTest {

    private data class Tick(val at: Long, val look: Cast.JoinLook)

    /**
     * A warm join on the gate's 250-ms tick from the start's answer (0 ms): its first frame at [firstMs], then quiet
     * until [backMs] (null = never back). Returns every look that was not WAIT.
     */
    private fun warmJoin(stallAsk: Boolean, firstMs: Long?, backMs: Long?, fellBack: Boolean = false,
                         warm: Boolean = true, untilMs: Long = 7_000L, resumedAtMs: Long? = null): List<Tick> {
        val w = Cast.JoinWatch(stallAsk)
        val out = mutableListOf<Tick>()
        var t = 0L
        var lastFrame = -1L
        var first = false
        while (t <= untilMs) {
            if (firstMs != null && t >= firstMs && !first) { first = true; lastFrame = firstMs }
            if (backMs != null && t >= backMs) lastFrame = t                // the picture flowing again
            if (resumedAtMs != null && t == resumedAtMs) w.onResumed()
            val age = if (lastFrame < 0L) -1L else t - lastFrame
            val look = w.look(t, warm, fellBack, released = false, readyInFlight = false, sinceAnswerMs = t,
                outputAgeMs = age, hadFirstFrame = first)
            if (look != Cast.JoinLook.WAIT) out.add(Tick(t, look))
            if (look == Cast.JoinLook.FRESH_START || look == Cast.JoinLook.GIVE_BACK) break
            t += Cast.WARM_TICK_MS
        }
        return out
    }

    // ---- B373 ---------------------------------------------------------------------------------------------------------

    @Test
    fun aStallAfterTheFirstFrameAsksAtHalfASecondNotAFreshStartAt2500() {
        // 12-05: the first frame at about 0.9 s, then nothing; the fall-back fired at 2.5 s, before the decoder's own
        // recovery at about 2.8 s. Now: the ask at 0.5 s of quiet, and the picture back 0.5 s later is kept
        val ticks = warmJoin(true, firstMs = 1_000L, backMs = 2_000L)
        assertEquals(listOf(Tick(1_500L, Cast.JoinLook.ASK_KEYFRAME)), ticks)
    }

    @Test
    fun noFrameAfterTheAskFallsBackAtItsOwnBound() {
        val ticks = warmJoin(true, firstMs = 1_000L, backMs = null)
        assertEquals(Cast.JoinLook.ASK_KEYFRAME, ticks[0].look)
        assertEquals(1_500L, ticks[0].at)
        assertEquals(Tick(1_500L + Cast.STALL_ASK_BOUND_MS, Cast.JoinLook.FRESH_START), ticks.last())
        assertEquals(2, ticks.size)
    }

    @Test
    fun theAsksBoundCoversTheNextIdrAndAFreshDecodersFirstOutput() {
        // GOP 15 at 60 fps: the next IDR at most 250 ms away; the emulator's fresh decoder's first output 360-550 ms
        assertTrue(Cast.STALL_ASK_BOUND_MS >= 250L + 550L)
        assertTrue(Cast.STALL_ASK_BOUND_MS % Cast.WARM_TICK_MS == 0L)
        assertTrue(Cast.STALL_QUIET_MS < Cast.WARM_PICTURE_BOUND_MS)
    }

    @Test
    fun aJoinWithNoFirstFrameKeepsB370sFallBack() {
        assertEquals(listOf(Tick(Cast.WARM_PICTURE_BOUND_MS, Cast.JoinLook.FRESH_START)),
            warmJoin(true, firstMs = null, backMs = null))
    }

    @Test
    fun withoutTheAskB370Unchanged() {
        // stall_ask=0: the stall falls back at 2.5 s from the answer, as before queue DC
        assertEquals(listOf(Tick(Cast.WARM_PICTURE_BOUND_MS, Cast.JoinLook.FRESH_START)),
            warmJoin(false, firstMs = 1_000L, backMs = null))
        for (since in listOf(0L, 1_000L, 2_499L, 2_500L, 6_000L)) for (age in listOf(-1L, 0L, 499L, 500L)) {
            for (warm in listOf(true, false)) for (fb in listOf(true, false)) {
                val w = Cast.JoinWatch(false)
                val got = w.look(since, warm, fb, false, false, since, age, true)
                val old = when (Cast.noPicture(warm, fb, false, since, age)) {
                    Cast.NoPicture.WAIT -> Cast.JoinLook.WAIT
                    Cast.NoPicture.FRESH_START -> Cast.JoinLook.FRESH_START
                    Cast.NoPicture.GIVE_BACK -> Cast.JoinLook.GIVE_BACK
                }
                assertEquals("since=$since age=$age warm=$warm fb=$fb", old, got)
            }
        }
    }

    @Test
    fun aFreshStartThatIsNotAJoinsFallBackIsNeverAsked() {
        assertEquals(emptyList<Tick>(), warmJoin(true, firstMs = 1_000L, backMs = null, warm = false))
    }

    @Test
    fun theFallenBackFreshStartAsksButKeepsItsSixSecondGiveBack() {
        val ticks = warmJoin(true, firstMs = 1_000L, backMs = null, fellBack = true)
        assertEquals(listOf(1_500L, 2_750L), ticks.filter { it.look == Cast.JoinLook.ASK_KEYFRAME }.map { it.at })
        assertEquals(Tick(Cast.FRESH_PICTURE_BOUND_MS, Cast.JoinLook.GIVE_BACK), ticks.last())
        assertFalse(ticks.any { it.look == Cast.JoinLook.FRESH_START })
    }

    @Test
    fun aFlappingPictureGetsTwoAsksThenB370sRule() {
        val w = Cast.JoinWatch(true)
        fun look(t: Long, age: Long) = w.look(t, true, false, false, false, t, age, true)
        assertEquals(Cast.JoinLook.ASK_KEYFRAME, look(1_500L, 500L))
        assertEquals(Cast.JoinLook.WAIT, look(1_750L, 100L))             // a frame after the ask
        assertEquals(Cast.JoinLook.ASK_KEYFRAME, look(2_250L, 500L))     // stopped again
        assertEquals(Cast.JoinLook.WAIT, look(2_500L, 100L))
        assertEquals(Cast.JoinLook.FRESH_START, look(3_000L, 500L))      // asks spent: quiet past 2.5 s falls back
        assertEquals(2, w.asks)
    }

    @Test
    fun aDecoderThatGaveWayAndShowsNothingIsStillQuiet() {
        val w = Cast.JoinWatch(true)
        assertEquals(Cast.JoinLook.ASK_KEYFRAME, w.look(1_500L, true, false, false, false, 1_500L, 600L, true))
        assertEquals(Cast.JoinLook.WAIT, w.look(2_000L, true, false, false, false, 2_000L, -1L, true))
        assertEquals(Cast.JoinLook.FRESH_START, w.look(2_500L, true, false, false, false, 2_500L, -1L, true))
    }

    @Test
    fun theResumeWatchLetsTheDecoderGiveWayAtTheNextParameterSets() {
        val r = ResumeWatch(runMs = 3_000L)
        assertTrue(r.onJoinStall(nowMs = 1_500L, stoppedAt = 1_000L, renderedNow = 1L))
        assertTrue(r.armed)
        assertTrue(r.mayGiveWay(nowMs = 1_500L, builtAtMs = 0L, rendered = 1L))     // at once (was 1.5 s after)
        assertEquals(1L, r.joinStalls)
        assertEquals(ResumeWatch.Action.NONE, r.tick(1_750L, 0L))                   // it asks nothing more itself
        assertEquals(0L, r.keyframesAsked)
        assertFalse(r.onJoinStall(2_000L, 2_000L, 0L))                             // already up: its rules stand
    }

    @Test
    fun thePlayWatchsStopKeepsItsOneAndAHalfSeconds() {
        val r = ResumeWatch(runMs = 3_000L)
        r.onStuckInPlay(nowMs = 3_000L, stoppedAt = 2_000L, renderedNow = 5L)
        assertFalse(r.mayGiveWay(nowMs = 3_000L, builtAtMs = 0L, rendered = 5L))
        assertTrue(r.mayGiveWay(nowMs = 3_500L, builtAtMs = 0L, rendered = 5L))
    }

    @Test
    fun aStopInTheRunAfterAJoinStallWaitsTheUsualGiveWay() {
        val r = ResumeWatch(runMs = 3_000L, gapMs = 1_000L)
        r.onJoinStall(1_000L, 1_000L, 1L)
        r.rebase(0L)
        assertEquals(ResumeWatch.Action.PICKED_UP, r.tick(1_500L, ResumeWatch(runMs = 1L).pickFrames))
        assertEquals(ResumeWatch.Action.STOPPED, r.tick(2_600L, ResumeWatch(runMs = 1L).pickFrames))
        assertFalse(r.mayGiveWay(2_700L, 0L, ResumeWatch(runMs = 1L).pickFrames))
    }

    // ---- B374 ---------------------------------------------------------------------------------------------------------

    @Test
    fun noBoundFiresAfterTheResumeEvenWhenTheLinkRecoveryReentersTheGate() {
        // 12-05 21:29:30Z: the fresh start resumed (cast_done 4.52 s), its picture then stopped, the link recovery
        // re-entered the gate ("not released"), and the 6-s bound gave back a game the hub had already moved here
        val w = Cast.JoinWatch(true)
        assertEquals(Cast.JoinLook.WAIT, w.look(1_000L, false, true, false, false, 1_000L, 100L, true))
        w.onResumed()
        for (t in 1_250L..12_000L step 250L) {
            assertEquals(Cast.JoinLook.WAIT, w.look(t, false, true, released = false, readyInFlight = false,
                sinceAnswerMs = t, outputAgeMs = 5_000L, hadFirstFrame = true))
        }
        assertTrue(w.resumed)
    }

    @Test
    fun theOrderBeforeB374WouldHaveGivenItBack() {
        val w = Cast.JoinWatch(false)
        // the same look without the resume (and before B373's ask): the fallen-back join's 6-s bound
        assertEquals(Cast.JoinLook.GIVE_BACK, w.look(6_500L, false, true, false, false, 6_489L, 5_000L, true))
    }

    @Test
    fun aReadyInFlightHoldsEveryBound() {
        val w = Cast.JoinWatch(true)
        assertEquals(Cast.JoinLook.WAIT, w.look(7_000L, true, false, false, true, 7_000L, 3_000L, false))
        assertEquals(Cast.JoinLook.WAIT, w.look(7_000L, false, true, false, true, 7_000L, 3_000L, true))
        assertEquals(Cast.JoinLook.FRESH_START, w.look(7_250L, true, false, false, false, 7_250L, 3_000L, false))
    }

    @Test
    fun aWarmJoinResumedBeforeItsAskBoundNeverFallsBack() {
        val ticks = warmJoin(true, firstMs = 1_000L, backMs = null, resumedAtMs = 2_000L)
        assertEquals(listOf(Tick(1_500L, Cast.JoinLook.ASK_KEYFRAME)), ticks)
    }

    // ---- B375 ---------------------------------------------------------------------------------------------------------

    @Test
    fun theMenuPollsEveryQuarterSecondOnlyWhileItsGameMayMove() {
        assertEquals(Cast.OWNER_POLL_MS, Cast.menuPollMs(true, true, true, null))
        assertEquals(Cast.OWNER_POLL_MS, Cast.menuPollMs(true, true, false, "Tablet"))
        assertEquals(Cast.POLL_MS, Cast.menuPollMs(true, true, false, null))        // another device's game
        assertEquals(Cast.POLL_MS, Cast.menuPollMs(true, true, null, null))
        assertEquals(Cast.POLL_MS, Cast.menuPollMs(true, false, true, null))        // no switch in flight: as before
        assertEquals(Cast.POLL_MS, Cast.menuPollMs(false, true, true, null))        // owner_poll=0: as before
    }

    @Test
    fun theBarFromTheMenuInsideOneSecondWhateverThePollsPhase() {
        // the notice is on the hub at the told time (0.02-0.06 s after the press); the menu sees it at its next poll.
        // 12-05: 1.01-1.02 s with the 1-s poll. Now, at the worst phase, the told time + 250 ms + the poll's answer
        val toldMs = 60L
        val answerMs = 150L
        for (phase in 0L until Cast.OWNER_POLL_MS) {
            var poll = -phase
            while (poll < toldMs) poll += Cast.menuPollMs(true, true, true, null)
            assertTrue("phase $phase", poll + answerMs < 1_000L)
        }
        var poll = -1L
        while (poll < toldMs) poll += Cast.POLL_MS                               // before: up to told + 1 s
        assertTrue(poll + answerMs >= 1_000L)
    }

    @Test
    fun theStreamsDesyncCheckStopsOnceTheNoticeIsRead() {
        assertTrue(Cast.desyncCheckOn(false))
        assertFalse(Cast.desyncCheckOn(true))
        assertTrue(Cast.closesStream(Cast.Notice("moved", "Moved to Tablet", "r", false, 0.1)))
    }

    @Test
    fun theNewPropertiesAreListed() {
        for (p in listOf(Cast.STALL_ASK_PROPERTY, Cast.OWNER_POLL_PROPERTY)) {
            assertTrue(p, BuildIdentity.DEBUG_PROPERTIES.contains(p))
        }
        assertTrue(Cast.propertyOn(null))
        assertFalse(Cast.propertyOn("0"))
    }
}
