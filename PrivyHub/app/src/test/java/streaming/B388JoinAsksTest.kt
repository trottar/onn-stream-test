package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Queue DF, B388: proof 6's two fix-ups of a warm join's asks, on proof 6's own times (a made-up clock, the join
 * looked at every 100 ms as B380's tick). What a real decoder and its media server do is not a JVM question.
 *
 * - `debug.privyhub.rebuild_not_yet`: a decoder rebuilt by a give-way with no frame yet is "not yet" until its first
 *   frame or 300 ms (proof 6: the second ask spent 0.34-0.75 s after the first, inside the rebuild's own 300 ms).
 * - `debug.privyhub.fall_back_after_ask`: no fall-back sooner than 1.0 s after the join's last ask (proof 6: 0.47 s and
 *   0.99 s after the second ask).
 */
class B388JoinAsksTest {

    /** One join's picture on the made-up clock (ms, the first ask at 0): when frames were shown and the rebuild. */
    private class Pic(val frames: List<Long>, val rebuiltAt: Long = -1L, val rebuiltFirstFrame: Long = -1L) {
        fun age(now: Long): Long {
            if (rebuiltAt in 0L..now) {
                return if (rebuiltFirstFrame in rebuiltAt..now) 16L else -1L   // the new decoder's own: flowing, or none yet
            }
            val last = frames.filter { it <= now }.maxOrNull() ?: return 600L
            return now - last
        }
        fun notYet(now: Long): Long =
            Cast.rebuildNotYetMs(now, -1L, if (rebuiltAt in 0L..now) rebuiltAt else -1L,
                if (rebuiltFirstFrame in 0L..now) 1L else 0L)
    }

    /** Looks every 100 ms from [from] to [to]; the first ask is made by the watch itself at 0 (quiet 503 ms). */
    private fun run(w: Cast.JoinWatch, p: Pic, sinceAnswerAt0: Long, from: Long = 0L, to: Long = 2_000L,
                    tick: Long = 100L, base: Long = 0L): List<Pair<Long, Cast.JoinLook>> {
        val out = mutableListOf<Pair<Long, Cast.JoinLook>>()
        var t = from
        while (t <= to) {
            val look = w.look(base + t, true, false, false, false, sinceAnswerAt0 + t, if (t == 0L) 503L else p.age(t), true,
                p.notYet(t))
            if (look != Cast.JoinLook.WAIT) out.add(t to look)
            t += tick
        }
        return out
    }

    // ---- the rebuilt decoder's "not yet" ----------------------------------------------------------------------------

    /** 14:12-14:25Z's pattern: the old decoder shows the keyframe at 0.25 s (the ask answered), the give-way rebuilds at
     *  0.32 s, and the new decoder's first frame is 0.28 s after its build. */
    private val proofPic = Pic(frames = listOf(250L), rebuiltAt = 320L, rebuiltFirstFrame = 600L)

    @Test fun off_the_second_ask_is_spent_inside_the_rebuilds_300_ms_as_proof_6() {
        val looks = run(Cast.JoinWatch(true), proofPic, 1_600L)
        assertEquals(listOf(0L to Cast.JoinLook.ASK_KEYFRAME, 400L to Cast.JoinLook.ASK_KEYFRAME), looks)
        assertTrue(looks[1].first in 340L..750L)                   // proof 6's 0.34-0.75 s
    }

    @Test fun on_no_second_ask_while_the_rebuilt_decoder_is_not_yet_and_its_frame_comes() {
        val looks = run(Cast.JoinWatch(true, rebuildNotYet = true), proofPic, 1_600L)
        assertEquals(listOf(0L to Cast.JoinLook.ASK_KEYFRAME), looks)   // the picture back, the second ask kept
    }

    @Test fun on_a_rebuilt_decoder_still_dark_at_300_ms_is_judged_then() {
        val dark = Pic(frames = listOf(250L), rebuiltAt = 320L)        // no first frame at all
        val looks = run(Cast.JoinWatch(true, rebuildNotYet = true), dark, 1_600L, to = 700L)
        assertEquals(listOf(0L to Cast.JoinLook.ASK_KEYFRAME, 700L to Cast.JoinLook.ASK_KEYFRAME), looks)
        assertTrue(looks[1].first - 320L >= Cast.REBUILD_SPACING_MS)
    }

    @Test fun a_give_way_waiting_for_its_release_is_not_yet_only_for_300_ms() {
        assertEquals(0L, Cast.rebuildNotYetMs(1_000L, 1_000L, -1L, 0L))
        assertEquals(299L, Cast.rebuildNotYetMs(1_299L, 1_000L, -1L, 0L))
        assertEquals(300L, Cast.rebuildNotYetMs(1_300L, 1_000L, -1L, 0L))   // judged from here, never held for good
        assertEquals(-1L, Cast.rebuildNotYetMs(1_300L, -1L, 1_000L, 3L))    // it has shown a frame
        assertEquals(-1L, Cast.rebuildNotYetMs(1_300L, -1L, -1L, 0L))       // not a rebuilt decoder
        val w = Cast.JoinWatch(true, rebuildNotYet = true)
        assertEquals(Cast.JoinLook.WAIT, w.look(0L, true, false, false, false, 3_000L, -1L, true, 299L))
        assertEquals(Cast.JoinLook.ASK_KEYFRAME, w.look(100L, true, false, false, false, 3_100L, -1L, true, 300L))
    }

    // ---- no fall-back sooner than 1.0 s after the last ask ---------------------------------------------------------

    /** 14:16:08Z: the second ask (at 2.93 s from the answer), a frame at 0.05 s after it, then a rebuild at 0.17 s that
     *  shows nothing (`no picture in 3402 ms (output_age_ms=-1)`): the fall-back 0.47 s after the ask. */
    private fun secondAskThenDark(w: Cast.JoinWatch): List<Pair<Long, Cast.JoinLook>> {
        // the first ask spent earlier (asks = 1), its frame came; the second ask is this look at 0
        assertEquals(Cast.JoinLook.ASK_KEYFRAME, w.look(10_000L, true, false, false, false, 1_530L, 503L, true, -1L))
        assertEquals(Cast.JoinLook.WAIT, w.look(10_100L, true, false, false, false, 1_630L, 20L, true, -1L))
        val p = Pic(frames = listOf(50L), rebuiltAt = 170L)
        return run(w, p, 2_930L, from = 0L, to = 1_500L, tick = 1L, base = 11_400L).filter { it.second != Cast.JoinLook.ASK_KEYFRAME || it.first == 0L }
    }

    @Test fun off_the_fall_back_runs_0_47_s_after_the_second_ask_as_proof_6() {
        val looks = secondAskThenDark(Cast.JoinWatch(true, rebuildNotYet = true))
        assertEquals(0L to Cast.JoinLook.ASK_KEYFRAME, looks[0])
        assertEquals(470L to Cast.JoinLook.FRESH_START, looks[1])     // 0.17 + 0.30: the proof's 0.47 s
    }

    @Test fun on_the_fall_back_waits_for_1_0_s_after_the_last_ask() {
        val looks = secondAskThenDark(Cast.JoinWatch(true, rebuildNotYet = true, fallBackAfterAsk = true))
        assertEquals(0L to Cast.JoinLook.ASK_KEYFRAME, looks[0])
        assertEquals(1_000L to Cast.JoinLook.FRESH_START, looks[1])
    }

    @Test fun on_the_0_99_s_case_too_and_a_give_back_is_held_the_same() {
        val w = Cast.JoinWatch(true, fallBackAfterAsk = true)
        assertEquals(Cast.JoinLook.ASK_KEYFRAME, w.look(0L, true, false, false, false, 2_000L, 503L, true))
        assertEquals(Cast.JoinLook.WAIT, w.look(50L, true, false, false, false, 2_050L, 10L, true))   // a frame followed
        assertEquals(Cast.JoinLook.ASK_KEYFRAME, w.look(600L, true, false, false, false, 2_600L, 550L, true))
        assertEquals(Cast.JoinLook.WAIT, w.look(650L, true, false, false, false, 2_650L, 10L, true))
        // off: the 2.5-s fall-back at 0.99 s after the second ask (the proof's 14:23:00Z); on: held to 1.0 s
        assertEquals(Cast.JoinLook.WAIT, w.look(1_590L, true, false, false, false, 3_590L, 600L, true))
        assertEquals(Cast.JoinLook.FRESH_START, w.look(1_600L, true, false, false, false, 3_600L, 600L, true))
        val off = Cast.JoinWatch(true)
        off.look(0L, true, false, false, false, 2_000L, 503L, true); off.look(50L, true, false, false, false, 2_050L, 10L, true)
        off.look(600L, true, false, false, false, 2_600L, 550L, true); off.look(650L, true, false, false, false, 2_650L, 10L, true)
        assertEquals(Cast.JoinLook.FRESH_START, off.look(1_590L, true, false, false, false, 3_590L, 600L, true))
        // the fresh start's own give-back (6 s) is a fall-back too: held 1.0 s past its last ask
        val fresh = Cast.JoinWatch(true, fallBackAfterAsk = true)
        assertEquals(Cast.JoinLook.ASK_KEYFRAME, fresh.look(0L, false, true, false, false, 5_500L, 503L, true))
        assertEquals(Cast.JoinLook.WAIT, fresh.look(100L, false, true, false, false, 5_600L, 10L, true))
        assertEquals(Cast.JoinLook.ASK_KEYFRAME, fresh.look(700L, false, true, false, false, 6_200L, 600L, true))
        assertEquals(Cast.JoinLook.WAIT, fresh.look(750L, false, true, false, false, 6_250L, 10L, true))
        assertEquals(Cast.JoinLook.WAIT, fresh.look(1_300L, false, true, false, false, 6_800L, 550L, true))
        assertEquals(Cast.JoinLook.GIVE_BACK, fresh.look(1_700L, false, true, false, false, 7_200L, 950L, true))
        val freshOff = Cast.JoinWatch(true)
        freshOff.look(0L, false, true, false, false, 5_500L, 503L, true); freshOff.look(100L, false, true, false, false, 5_600L, 10L, true)
        freshOff.look(700L, false, true, false, false, 6_200L, 600L, true); freshOff.look(750L, false, true, false, false, 6_250L, 10L, true)
        assertEquals(Cast.JoinLook.GIVE_BACK, freshOff.look(1_300L, false, true, false, false, 6_800L, 550L, true))
    }

    @Test fun both_properties_listed_and_on_unless_0() {
        assertTrue(Cast.REBUILD_NOT_YET_PROPERTY in BuildIdentity.DEBUG_PROPERTIES)
        assertTrue(Cast.FALL_BACK_AFTER_ASK_PROPERTY in BuildIdentity.DEBUG_PROPERTIES)
        assertTrue(Cast.propertyOn(null)); assertTrue(Cast.propertyOn("")); assertTrue(!Cast.propertyOn("0"))
    }
}
