package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/** B330: the return's watch stays up until the picture runs; a picture that stops goes as none; the same in play. */
class B330RunWatchTest {
    private fun w() = ResumeWatch(runMs = 5_000L, gapMs = 1_000L)
    private val A = ResumeWatch.Action.values().associateBy { it.name }

    /** Ticks every 250 ms from [from] to [to]; frames by [frames] (time -> shown). Returns the actions that are not NONE. */
    private fun run(x: ResumeWatch, from: Long, to: Long, frames: (Long) -> Long): List<Pair<Long, ResumeWatch.Action>> {
        val out = mutableListOf<Pair<Long, ResumeWatch.Action>>()
        var t = from
        while (t <= to) {
            val a = x.tick(t, frames(t))
            if (a != ResumeWatch.Action.NONE) out += t to a
            t += 250L
        }
        return out
    }

    @Test fun aPictureThatRunsIsHeldAndTheWatchStandsDown() {
        val x = w(); x.onReturn(0L, 0L)
        val acts = run(x, 250L, 8_000L) { t -> t / 16 }   // 60 a second from the start
        assertEquals(listOf("PICKED_UP", "HELD"), acts.map { it.second.name })
        assertTrue(acts[1].first - acts[0].first >= 5_000L)
        assertFalse(x.armed)
        assertEquals(1L, x.held)
    }

    @Test fun proof3sFrozenReturnNowEndsWithTheCode() {
        // 12-04 #4: 10 frames shown about 1 s after the return, then nothing for 27 s
        val x = w(); x.onReturn(0L, 0L)
        val acts = run(x, 250L, 30_000L) { t -> if (t < 1_000L) 0L else 10L }
        assertEquals(listOf("PICKED_UP", "STOPPED", "ASK_KEYFRAME", "END"), acts.map { it.second.name })
        val stop = acts[1].first; val end = acts[3].first
        assertTrue("stopped within the gap", stop - 1_000L in 1_000L..1_250L)
        assertTrue("the code within the bound after the stop", end - 1_000L in 15_000L..15_250L)
        assertEquals(1L, x.stoppedInRun); assertEquals(1L, x.ended); assertFalse(x.armed)
    }

    @Test fun theStoppedDecoderMayGiveWayThoughItShowedFrames() {
        val x = w(); x.onReturn(0L, 0L)
        run(x, 250L, 2_500L) { t -> if (t < 1_000L) 0L else 10L }   // picked up at 1000, stopped at ~2000
        assertTrue(x.armed)
        assertFalse("not before 1.5 s of nothing", x.mayGiveWay(2_250L, 0L, 10L))
        assertTrue(x.mayGiveWay(2_600L, 0L, 10L))
        // a fresh decoder (rebased to 0) that then shows nothing gives way by the old rule, within the limit
        x.rebase(0L)
        assertTrue(x.mayGiveWay(5_000L, 3_000L, 0L))
        assertTrue(x.mayGiveWay(7_000L, 5_100L, 0L))
        assertFalse("at most three a return", x.mayGiveWay(9_000L, 7_100L, 0L))
        assertEquals(3L, x.decoderResets)
    }

    @Test fun aRunningPictureNeverGivesWay() {
        val x = w(); x.onReturn(0L, 0L)
        run(x, 250L, 2_000L) { t -> t / 16 }
        assertTrue(x.inRun)
        assertFalse(x.mayGiveWay(2_000L, 0L, 0L))
    }

    @Test fun aStopThenPictureAgainRunsItsBoundAgain() {
        val x = w(); x.onReturn(0L, 0L)
        val acts = run(x, 250L, 14_000L) { t -> when { t < 3_000L -> t / 16; t < 5_000L -> 3_000L / 16; else -> t / 16 } }
        assertEquals(listOf("PICKED_UP", "STOPPED", "ASK_KEYFRAME", "PICKED_UP", "HELD"), acts.map { it.second.name })
    }

    @Test fun withoutARunTheWatchIsAsBefore() {
        val x = ResumeWatch(); x.onReturn(0L, 0L)
        val acts = run(x, 250L, 3_000L) { t -> if (t < 1_000L) 0L else 10L }
        assertEquals(listOf("PICKED_UP"), acts.map { it.second.name })
        assertFalse(x.armed)
        assertFalse(x.reportFields().containsKey("held"))
    }

    @Test fun inPlayFramesArrivingAndNoneShownIsHandedToTheWatch() {
        val p = PlayWatch(stuckMs = 2_000L)
        var t = 0L; var q = 0L; var shown = 0L
        while (t < 5_000L) { q += 30; shown += 30; assertFalse(p.tick(t, q, shown, false)); t += 500L }   // playing
        var hit = -1L
        while (t < 9_000L) { q += 30; if (p.tick(t, q, shown, false) && hit < 0) hit = t; t += 500L }    // queued rising, shown still
        assertTrue("stuck within its bound", hit in 6_500L..7_000L)
        val x = w()
        x.onStuckInPlay(hit, p.stillSinceMs, shown)
        assertTrue(x.armed); assertEquals(0L, x.returns); assertEquals(1L, x.stuckInPlay)
        assertTrue("the stopped decoder may give way", x.mayGiveWay(hit, 0L, shown))
        val acts = run(x, hit + 250L, hit + 20_000L) { shown }
        assertEquals(listOf("ASK_KEYFRAME", "END"), acts.map { it.second.name })
        assertTrue(x.reportFields()["stuck_in_play"] == 1L)
    }

    @Test fun inPlayNothingArrivingIsNotStuck() {
        val p = PlayWatch()
        var t = 0L
        while (t < 10_000L) { assertFalse("a paused hub sends nothing: not the decoder's fault", p.tick(t, 100L, 50L, false)); t += 500L }
        // and the resume watch already up: the play watch leaves it to it
        var q = 100L
        while (t < 20_000L) { q += 30; assertFalse(p.tick(t, q, 50L, true)); t += 500L }
    }

    @Test fun theDecoderPropertyIsReadOnlyForSoftware() {
        assertFalse(DecoderChoice.parse(null)); assertFalse(DecoderChoice.parse("")); assertFalse(DecoderChoice.parse("hardware"))
        assertTrue(DecoderChoice.parse("software")); assertTrue(DecoderChoice.parse(" software "))
        val nsa = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        assertTrue(nsa.contains("decoderProp   // B330"))
        assertTrue(nsa.contains("ResumeWatch(runMs = RESUME_RUN_MS, gapMs = RESUME_GAP_MS)"))
        assertTrue(nsa.contains("tickPlayWatch()   // B330"))
        assertTrue(File("src/main/java/streaming/BuildIdentity.kt").readText().contains("\"debug.privyhub.decoder\""))
    }
}
