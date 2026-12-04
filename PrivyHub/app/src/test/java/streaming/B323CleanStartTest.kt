package com.safeiot.privyhub.streaming

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * B323 (queue CR): RESUME after the code is a clean start. 12-03 23:02:36Z (session A's proof, the twentieth return):
 * the code, then RESUME at once; the new stream's video arrived and was queued (1,483 frames), 0 shown, 14 held in the
 * codec, no `session_started` at the hub. The menu's message comes before the old screen's onDestroy, so the new
 * screen started while the old one still held its decoder, its sockets and its stop.
 */
class B323CleanStartTest {

    private val act = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
    private val dec = File("src/main/java/streaming/AvcLowLatencyDecoder.kt").readText()
    private val menu = File("src/main/java/MainActivity.kt").readText()

    @Test fun nothing_ending_and_no_codec_goes_at_once() {
        val g = TeardownGate()
        assertEquals(TeardownGate.Decision.GO_CLEAN, g.decide(2L, 0L, 0L, 0, 5_000L))
        assertEquals(0L, g.waitedClean)
    }

    @Test fun twelve_three_the_old_screen_still_ending_waits_then_goes_clean() {
        val g = TeardownGate()
        g.begin(1L, 0L)                                     // the code: the old screen starts to end
        // RESUME pressed 300 ms later: the new screen (token 2) waits
        assertEquals(TeardownGate.Decision.WAIT, g.decide(2L, 300L, 300L, 1, 5_000L))
        g.localDone(1L)                                     // its pipeline down, its decoder joined
        assertEquals(TeardownGate.Decision.WAIT, g.decide(2L, 300L, 1_300L, 0, 5_000L))   // its stop not yet at the hub
        g.hostDone(1L)
        assertEquals(TeardownGate.Decision.GO_CLEAN, g.decide(2L, 300L, 1_450L, 0, 5_000L))
        assertEquals(1L, g.waitedClean)
        assertEquals(0, g.endingOthers(2L))
    }

    @Test fun a_codec_still_alive_waits() {
        val g = TeardownGate()
        assertEquals(TeardownGate.Decision.WAIT, g.decide(2L, 0L, 10L, 1, 5_000L))
        assertEquals(TeardownGate.Decision.GO_CLEAN, g.decide(2L, 0L, 60L, 0, 5_000L))
    }

    @Test fun the_bound_lets_the_start_go_and_forgets_the_silent_screen() {
        val g = TeardownGate()
        g.begin(1L, 0L)                                     // never reports its end
        assertEquals(TeardownGate.Decision.WAIT, g.decide(2L, 0L, 4_999L, 0, 5_000L))
        assertEquals(TeardownGate.Decision.GO_AFTER_BOUND, g.decide(2L, 0L, 5_000L, 0, 5_000L))
        assertEquals(1L, g.wentAtBound)
        // the next start does not wait for it again
        assertEquals(TeardownGate.Decision.GO_CLEAN, g.decide(3L, 6_000L, 6_000L, 0, 5_000L))
    }

    @Test fun a_screen_does_not_wait_for_itself() {
        val g = TeardownGate()
        g.begin(2L, 0L)
        assertEquals(TeardownGate.Decision.GO_CLEAN, g.decide(2L, 0L, 0L, 0, 5_000L))
    }

    @Test fun both_marks_needed_in_either_order() {
        val g = TeardownGate()
        g.begin(1L, 0L); g.hostDone(1L)
        assertEquals(1, g.endingOthers(2L))
        g.localDone(1L)
        assertEquals(0, g.endingOthers(2L))
    }

    @Test fun the_live_codec_count_never_goes_below_zero() {
        val before = StreamTeardown.liveCodecs()
        StreamTeardown.codecOpened(); StreamTeardown.codecReleased(); StreamTeardown.codecReleased()
        assertTrue(StreamTeardown.liveCodecs() >= 0)
        assertTrue(StreamTeardown.liveCodecs() <= before)
    }

    @Test fun the_wiring() {
        // the start asks the gate first; the screen's end is marked at Back / the code and at its stop
        assertTrue(act.contains("if (!cleanStartGo(surface)) return"))
        assertTrue(act.indexOf("if (!cleanStartGo(surface)) return") < act.indexOf("sessionStarted = true\n"))
        assertTrue(act.contains("StreamTeardown.begin(teardownToken)\n\n        pausedFrameCaptureStatus"))
        assertTrue(act.contains("StreamTeardown.localDone(teardownToken)   // B323"))
        assertTrue(act.contains("StreamTeardown.hostDone(teardownToken)   // B323: the stop has reached the hub"))
        assertTrue(act.contains("cancelCleanStart()"))
        // the start after the code is watched: a picture, or the code again
        assertTrue(act.contains("if (intent.getBooleanExtra(EXTRA_AFTER_CODE, false)) {\n            armResumeWatch()"))
        assertTrue(menu.contains("openNativeGameStream(afterCode = true)"))
        assertTrue(menu.contains("if (afterCode) putExtra(NativeStreamActivity.EXTRA_AFTER_CODE, true)"))
        // every codec counted until released, a codec that could not start released at once
        assertTrue(dec.contains(").also { StreamTeardown.codecOpened() }"))
        assertTrue(dec.contains("StreamTeardown.codecReleased()   // B323: only now is this decoder gone"))
        assertTrue(dec.contains("try { codec.release() } catch (_: Exception) {}\n            StreamTeardown.codecReleased()"))
    }

    @Test fun the_report_counts_the_starts_after_the_code() {
        val w = ResumeWatch()
        assertTrue(!w.reportFields().containsKey("after_code_starts"))
        w.onReturn(0L, 0L); w.afterCodeStarts++
        assertEquals(1L, w.reportFields()["after_code_starts"])
        // the watch ends a start after the code that shows nothing with the code (a second RESUME)
        var a = ResumeWatch.Action.NONE
        var t = 0L
        while (a != ResumeWatch.Action.END && t <= w.boundMs) { a = w.tick(t, 0L); t += ResumeWatch.TICK_MS }
        assertEquals(ResumeWatch.Action.END, a)
    }
    @Test fun the_second_resume_after_two_codes_takes_the_software_decoder() {
        // the return's code (1): RESUME = the menu's own start, the default decoder
        assertTrue(!ResumeWatch.softwareFor(afterCode = true, codes = 1))
        // that start's code too (2): the second RESUME builds the software decoder
        assertTrue(ResumeWatch.softwareFor(afterCode = true, codes = 2))
        // never for a start from the menu
        assertTrue(!ResumeWatch.softwareFor(afterCode = false, codes = 5))
        assertTrue(act.contains("softwareCodec = softwareDecoder   // B323"))
        assertEquals(2, Regex("softwareCodec = softwareDecoder").findAll(act).count())
        assertTrue(act.contains("ResumeWatch.codesInARow++   // B323"))
        assertTrue(act.contains("ResumeWatch.codesInARow = 0   // B323: a picture"))
        assertTrue(act.contains("ResumeWatch.codesInARow = 0   // a start from the menu"))
        assertTrue(dec.contains("((if (softwareCodec) createSoftwareAvc() else null)"))
        assertTrue(dec.contains("i.name.startsWith(\"c2.android.\") || i.name.startsWith(\"OMX.google.\")"))
    }
}
