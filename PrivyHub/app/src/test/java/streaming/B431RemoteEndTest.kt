package com.safeiot.privyhub.streaming

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Queue DO, B431 / B432 (under `debug.privyhub.movie_move`): a game ended from another device's row closes cleanly
 * where it was playing (the stream screen's read says `re=1`, an "ended" notice closes it with no reconnect and is
 * acknowledged), the End after the box's Save says the slot, and a row's Load is said on the playing screen. Pure
 * rules and the source's wiring; the screens as drawn only the devices show. Names made up.
 */
class B431RemoteEndTest {
    private val stream = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
    private val main = File("src/main/java/MainActivity.kt").readText()

    private fun n(kind: String, text: String = "Game ended from Phone", request: String? = "r1", age: Double = 0.4) =
        Cast.Notice(kind, text, request, false, age)

    @Test
    fun the_read_says_re_only_when_offered() {
        assertEquals("/plugins/games/cast-status?re=1", RemoteEnd.statusPath(true))
        assertEquals(Cast.STATUS_PATH, RemoteEnd.statusPath(false))
        assertEquals("/plugins/games/cast-status?re=1&ack=a%26b", RemoteEnd.ackPath("a&b"))
    }

    @Test
    fun the_screen_states_ended_closes_and_acks_never_reconnects() {
        val open = 60_000L
        assertEquals(RemoteEnd.Step.CLOSE_AND_ACK, RemoteEnd.step(true, n("ended"), open, closing = false))
        // off: today's close on a notice, no ack
        assertEquals(RemoteEnd.Step.CLOSE, RemoteEnd.step(false, n("ended"), open, closing = false))
        // a "moved" notice: closed as before, never acknowledged
        assertEquals(RemoteEnd.Step.CLOSE, RemoteEnd.step(true, n("moved", "Moved to TV"), open, closing = false))
        // already closing: nothing more (one ack, one close)
        assertEquals(RemoteEnd.Step.NOTHING, RemoteEnd.step(true, n("ended"), open, closing = true))
        // older than the screen: not this screen's
        assertEquals(RemoteEnd.Step.NOTHING, RemoteEnd.step(true, n("ended", age = 120.0), open, closing = false))
        // once closing, the desync check (the only way into "Reconnecting") is off
        assertFalse(Cast.desyncCheckOn(true))
    }

    @Test
    fun a_said_notice_is_shown_and_closes_nothing() {
        val said = n("said", "Loaded slot 1 from Tablet", null)
        assertEquals(RemoteEnd.Step.SAY, RemoteEnd.step(true, said, 60_000L, closing = false))
        assertEquals(RemoteEnd.Step.NOTHING, RemoteEnd.step(false, said, 60_000L, closing = false))
        assertFalse(Cast.closesStream(said))
    }

    @Test
    fun the_end_says_the_saved_slot_only_on_a_row_call() {
        assertEquals("&saved=2", RemoteEnd.savedSuffix("&row=1", 2))
        assertEquals("", RemoteEnd.savedSuffix("&row=1", null))
        assertEquals("", RemoteEnd.savedSuffix("&row=1", 0))
        assertEquals("", RemoteEnd.savedSuffix("", 2))             // the owner's own END: as before
        assertEquals("Ended on TV. Saved to slot 2", RemoteEnd.askerWords(true, "Ended on TV. Saved to slot 2", "Game ended"))
        assertEquals("Game ended", RemoteEnd.askerWords(false, "Ended on TV", "Game ended"))
        assertEquals("Game ended", RemoteEnd.askerWords(true, "", "Game ended"))
    }

    @Test
    fun the_watch_closes_before_it_acknowledges_and_reads_with_re() {
        val at = stream.indexOf("RemoteEnd.Step.CLOSE_AND_ACK ->")
        assertTrue(at >= 0)
        val close = stream.indexOf("closeOnNotice(notice)", at)
        val ack = stream.indexOf("RemoteEnd.ackPath(", at)
        assertTrue("the close (flag set) comes before the ack", close in (at + 1) until ack)
        assertTrue(stream.contains("RemoteEnd.statusPath(remoteEndOn)"))
        assertTrue(stream.contains("private val remoteEndOn: Boolean by lazy { MovieMove.fromSystem() }"))
        // closeOnNotice sets the flag first
        val fn = stream.indexOf("private fun closeOnNotice(")
        val flag = stream.indexOf("castClosingOnNotice = true", fn)
        val toast = stream.indexOf("Toast.makeText", fn)
        assertTrue(flag in (fn + 1) until toast)
    }

    @Test
    fun the_box_save_then_end_passes_its_slot_and_the_words_are_the_hubs() {
        assertTrue(main.contains("stopGameOnCompanion(savedSlot = slot)"))
        assertTrue(main.contains(".replaceFirst(\"&\", \"?\") +   // B429\n                                com.safeiot.privyhub.streaming.RemoteEnd.savedSuffix("))
        assertTrue(main.contains("json.optString(\"ended_text\"), \"Game ended\")"))
        assertTrue(main.contains("if (result.optBoolean(\"resumed\", false)) result.optString(\"text\") else \"\""))
    }
}
