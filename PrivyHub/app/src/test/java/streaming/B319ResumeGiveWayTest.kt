package com.safeiot.privyhub.streaming

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * B319 (queue CQ): after a return the decoder gives way only when it has had 1.5 s and shown nothing, a few times a
 * return (12-03 on the onn: 60 resets, one at every in-band parameter set); at the bound the words stay on the menu
 * until dismissed and ride the report.
 */
class B319ResumeGiveWayTest {

    @Test fun no_give_way_while_not_armed() {
        val w = ResumeWatch()
        assertFalse(w.mayGiveWay(10_000L, 0L, 0L))
        assertEquals(0L, w.decoderResets)
    }

    @Test fun a_young_decoder_stays() {
        val w = ResumeWatch(); w.onReturn(0L, 0L)
        assertFalse(w.mayGiveWay(1_499L, 0L, 0L))
        assertTrue(w.mayGiveWay(1_500L, 0L, 0L))
        assertEquals(1L, w.decoderResets)
    }

    @Test fun a_decoder_that_showed_a_frame_stays() {
        val w = ResumeWatch(); w.onReturn(0L, 0L)
        assertFalse(w.mayGiveWay(9_000L, 0L, 1L))
        assertEquals(0L, w.decoderResets)
    }

    @Test fun twelve_three_parameter_sets_at_every_keyframe_give_three_resets_not_sixty() {
        // in-band SPS and PPS with every keyframe (every 15 frames at 60 a second) for the watch's 15 s, nothing shown
        val w = ResumeWatch(); w.onReturn(0L, 0L)
        var builtAt = 0L
        var t = 0L
        while (t < w.boundMs) {
            repeat(2) { if (w.mayGiveWay(t, builtAt, 0L)) builtAt = t }   // the SPS, then the PPS
            t += 250L
        }
        assertEquals(ResumeWatch.MAX_GIVE_WAY.toLong(), w.decoderResets)
        assertEquals(3L, w.decoderResets)
    }

    @Test fun the_count_starts_again_at_each_return() {
        val w = ResumeWatch(); w.onReturn(0L, 0L)
        repeat(5) { w.mayGiveWay(10_000L + it, 0L, 0L) }
        w.disarm(); w.onReturn(20_000L, 0L)
        assertTrue(w.mayGiveWay(30_000L, 20_000L, 0L))
        assertEquals(4L, w.decoderResets)
    }

    @Test fun the_words_and_the_notice() {
        assertEquals("Could not bring the game back. Code: resume_no_picture", ResumeWatch.MESSAGE)
        ResumeWatch.takeNotice()
        assertNull(ResumeWatch.takeNotice())
        ResumeWatch.leaveNotice()
        assertEquals(ResumeWatch.MESSAGE, ResumeWatch.takeNotice())
        assertNull(ResumeWatch.takeNotice())          // shown once
    }

    @Test fun the_report_says_the_code_was_shown() {
        val w = ResumeWatch(); w.onReturn(0L, 0L)
        var t = 0L
        while (w.armed) { t += 250L; w.tick(t, 0L) }
        assertEquals(1L, w.ended)
        assertEquals(1L, w.reportFields()["code"])
        val p = ResumeWatch(); p.onReturn(0L, 0L); p.tick(250L, 20L)
        assertFalse(p.reportFields().containsKey("code"))
    }

    @Test fun the_wiring() {
        val act = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        val build = act.substringAfter("private fun buildHeldDecoder(").substringBefore("} catch (error: Exception)")
        assertTrue(build.contains("resumeWatch.mayGiveWay(System.nanoTime() / 1_000_000L, decoderBuiltAtMs, d.renderedFrameCount())"))
        assertTrue(build.contains("decoderBuiltAtMs = System.nanoTime() / 1_000_000L"))
        val end = act.substringAfter("ResumeWatch.Action.END -> {").substringBefore("capturePausedFrameAndFinish()")
        assertTrue(end.contains("statusView.text = ResumeWatch.MESSAGE"))
        assertTrue(end.contains("ResumeWatch.leaveNotice()"))
        val menu = File("src/main/java/MainActivity.kt").readText()
        val resume = menu.substringAfter("override fun onResume()").substringBefore("override fun onStop()")
        assertTrue(resume.contains("ResumeWatch.takeNotice()"))
        assertTrue(resume.contains(".setCancelable(false)"))
        assertTrue(resume.contains(".setNegativeButton(\"OK\", null)"))
        assertTrue(resume.contains(".setPositiveButton(\"RESUME\") { _, _ -> if (gameSessionActive) openNativeGameStream(afterCode = true) }"))   // B323: a clean start
    }
}
