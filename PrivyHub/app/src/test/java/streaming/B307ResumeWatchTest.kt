package com.safeiot.privyhub.streaming

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** B307 (queue CO): Home and back picks the picture up by itself within seconds, or ends cleanly with a code. */
class B307ResumeWatchTest {

    private fun run(w: ResumeWatch, untilMs: Long = 10_000L, frames: (Long) -> Long): List<Pair<Long, ResumeWatch.Action>> {
        val out = mutableListOf<Pair<Long, ResumeWatch.Action>>()
        var t = 1_000L
        w.onReturn(t, frames(t))
        while (t < 1_000L + untilMs && w.armed) {
            t += ResumeWatch.TICK_MS
            val a = w.tick(t, frames(t))
            if (a != ResumeWatch.Action.NONE) out += t - 1_000L to a
        }
        return out
    }

    @Test fun picture_back_at_once_is_picked_up_without_a_request() {
        val w = ResumeWatch()
        val acts = run(w) { t -> 500L + (t - 1_000L) / 16L }   // 60 a second from the return
        assertEquals(listOf(ResumeWatch.Action.PICKED_UP), acts.map { it.second })
        assertEquals(0L, w.keyframesAsked); assertEquals(1L, w.pickedUp); assertEquals(0L, w.ended)
        assertTrue(w.lastPickMs in 1L..500L)
    }

    @Test fun picture_after_the_hubs_own_recovery_is_picked_up() {
        // 12-03 in the emulator: the hub's keyframe came 5.5 s and 8 s after the return; the bound covers it
        val w = ResumeWatch()
        val acts = run(w, 20_000L) { t -> if (t - 1_000L < 9_000L) 0L else (t - 10_000L) / 16L }
        assertEquals(listOf(ResumeWatch.Action.ASK_KEYFRAME, ResumeWatch.Action.PICKED_UP), acts.map { it.second })
        assertEquals(0L, w.ended)
    }

    @Test fun picture_after_the_request_is_picked_up() {
        val w = ResumeWatch()
        val acts = run(w) { t -> if (t - 1_000L < 2_500L) 0L else (t - 3_500L) / 16L }
        assertEquals(listOf(ResumeWatch.Action.ASK_KEYFRAME, ResumeWatch.Action.PICKED_UP), acts.map { it.second })
        assertEquals(1_500L, acts[0].first)
        assertEquals(1L, w.keyframesAsked); assertEquals(1L, w.pickedUp)
    }

    @Test fun no_picture_ends_at_the_bound_with_one_request() {
        val w = ResumeWatch()
        val acts = run(w, 20_000L) { 0L }
        assertEquals(listOf(ResumeWatch.Action.ASK_KEYFRAME, ResumeWatch.Action.END), acts.map { it.second })
        assertEquals(15_000L, acts[1].first)
        assertEquals(1L, w.ended); assertFalse(w.armed)
        assertEquals("resume_no_picture", ResumeWatch.CODE)
    }

    @Test fun a_few_frames_are_not_a_pick_up() {
        val w = ResumeWatch()
        val acts = run(w, 20_000L) { t -> if (t - 1_000L >= 2_000L) 3L else 0L }   // three frames, then nothing
        assertEquals(ResumeWatch.Action.END, acts.last().second)
    }

    @Test fun disarmed_does_nothing_and_rearm_counts_again() {
        val w = ResumeWatch()
        w.onReturn(0L, 0L); w.disarm()
        assertEquals(ResumeWatch.Action.NONE, w.tick(10_000L, 0L))
        w.onReturn(20_000L, 100L)
        assertEquals(ResumeWatch.Action.PICKED_UP, w.tick(20_250L, 110L))
        assertEquals(2L, w.returns)
        val f = w.reportFields()
        assertEquals(listOf("returns", "picked_up", "keyframes_asked", "ended", "last_pick_ms", "kept_keyframe_shown", "decoder_resets"), f.keys.toList())
        assertEquals(250L, f["last_pick_ms"])
    }

    @Test fun the_activity_arms_on_a_return_and_ends_the_clean_way() {
        val act = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        val back = act.substringAfter("private fun endSurfaceHold(").substringBefore("return true")
        assertTrue(back.contains("armResumeWatch()"))
        val tick = act.substringAfter("private val resumeWatchTick").substringBefore("private fun ")
        assertTrue(tick.contains("ResumeWatch.Action.END ->"))
        assertTrue(tick.contains("statusView.text = ResumeWatch.MESSAGE"))   // B319: "... Code: resume_no_picture"
        assertTrue(tick.contains("capturePausedFrameAndFinish()"))
        assertTrue(tick.contains("KeyframeRequestPacket.encode("))
        assertTrue(act.substringAfter("override fun onPause()").substringBefore("override fun onResume()").contains("disarmResumeWatch()"))
        assertTrue(act.contains("root.put(\"resume_watch\""))
        // the loss guard's request first, the watch's only when the guard has none
        assertTrue(act.contains("{ g.tick() ?: resumeKeyframe.getAndSet(null) }"))
    }

    private val SPS = byteArrayOf(0, 0, 0, 1, 0x67, 1)
    private val PPS = byteArrayOf(0, 0, 0, 1, 0x68, 2)
    private fun idr(n: Byte) = byteArrayOf(0, 0, 0, 1, 0x67, 1, 0, 0, 0, 1, 0x68, 2, 0, 0, 1, 0x65, n)
    private fun p(n: Byte) = byteArrayOf(0, 0, 0, 1, 0x41, n)

    @Test fun the_keyframe_sent_while_away_is_kept_with_what_follows() {
        assertTrue(AwayKeyframe.hasIdr(idr(1))); assertFalse(AwayKeyframe.hasIdr(p(1)))
        assertFalse(AwayKeyframe.hasIdr(byteArrayOf(0, 0, 1))); assertFalse(AwayKeyframe.hasIdr(ByteArray(0)))
        val k = AwayKeyframe()
        k.onAccessUnit(p(0), 1L)                       // before any keyframe: nothing to start from
        assertEquals(null, k.take())
        k.onParameterSets(SPS, PPS)
        k.onAccessUnit(idr(1), 10L); k.onAccessUnit(p(2), 11L); k.onAccessUnit(p(3), 12L)
        val got = k.take()!!
        assertEquals(listOf(10L, 11L, 12L), got.map { it.second })
        assertEquals(null, k.take())                   // taken once
    }

    @Test fun too_much_after_the_keyframe_keeps_nothing_and_a_new_keyframe_starts_again() {
        val k = AwayKeyframe()
        k.onParameterSets(SPS, PPS)
        k.onAccessUnit(idr(1), 10L)
        for (i in 0 until AwayKeyframe.MAX_AFTER + 1) k.onAccessUnit(p(i.toByte()), 11L + i)
        assertEquals(null, k.take())                   // the decoder's queue of 4 could not hold it whole
        k.onAccessUnit(idr(1), 20L)
        for (i in 0 until 5) k.onAccessUnit(p(i.toByte()), 21L + i)
        k.onAccessUnit(idr(2), 30L)                    // a newer keyframe: start again from it
        assertEquals(listOf(30L), k.take()!!.map { it.second })
        val none = AwayKeyframe(); none.onAccessUnit(idr(1), 1L)
        assertEquals(null, none.take())                // no parameter sets: nothing to build a decoder with
    }

    @Test fun the_activity_keeps_while_away_and_feeds_on_return() {
        val act = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        val back = act.substringAfter("private fun endSurfaceHold(").substringBefore("armResumeWatch()")
        assertTrue(back.contains("awayKeyframe.take()"))
        assertTrue(back.contains("buildHeldDecoder(s0, p0)"))
        assertTrue(back.contains("presentationTimeUs = nowUs + i"))
        val lost = act.substringAfter("private fun beginSurfaceHold(").substringBefore("return true")
        assertTrue(lost.contains("awayKeyframe.clear()"))
        assertTrue(act.contains("else awayKeyframe.onAccessUnit(accessUnit, presentationTimeUs)"))
        assertTrue(act.contains("awayKeyframe.onParameterSets(sps, pps)"))
    }

    @Test fun a_fresh_decoder_counts_from_zero() {
        val w = ResumeWatch()
        w.onReturn(0L, 3L)                               // the decoder built from what came while away showed 3
        assertEquals(ResumeWatch.Action.ASK_KEYFRAME, w.tick(1_500L, 3L))
        w.rebase(0L)                                     // closed; the next keyframe builds a fresh one
        assertEquals(ResumeWatch.Action.NONE, w.tick(5_000L, 9L))
        assertEquals(ResumeWatch.Action.PICKED_UP, w.tick(5_250L, 10L))
        assertEquals(0L, w.decoderResets)                // B319: a reset is counted where it is made (mayGiveWay)
        val act = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        val build = act.substringAfter("private fun buildHeldDecoder(").substringBefore("val target = heldSurface")
        assertTrue(build.contains("if (!resumeWatch.mayGiveWay(System.nanoTime() / 1_000_000L, decoderBuiltAtMs, d.renderedFrameCount())) return"))   // B319
        assertTrue(build.contains("resumeRebase.set(true)"))
        assertTrue(act.contains("if (resumeRebase.getAndSet(false)) resumeWatch.rebase(0L)"))
    }
}
