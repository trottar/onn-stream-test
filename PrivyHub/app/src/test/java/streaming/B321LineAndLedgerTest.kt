package com.safeiot.privyhub.streaming

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** B321 (queue CQ): the menu's line in a word; the frame ledger over a stream's decoders. */
class B321LineAndLedgerTest {

    @Test fun the_way_in_in_a_word_never_an_address() {
        assertEquals("PrivyHub", OverlayInApp.shownHost("localhost", "hub-a"))
        assertEquals("Tailscale", OverlayInApp.shownHost("hub-a.tail1234.ts.net", "hub-a"))
        assertEquals("Wi-Fi", OverlayInApp.shownHost("hub-a.lan", "hub-a"))
        assertEquals("Wi-Fi", OverlayInApp.shownHost("hub-a.local", "hub-a"))
        for (h in listOf("localhost", "hub-a.tail1234.ts.net", "hub-a.lan", "hub-a.local")) {
            val s = OverlayInApp.shownHost(h, "hub-a")
            assertTrue(s.split(' ').size <= 2 && !s.contains(h) && !s.contains("hub-a"))
        }
    }

    private fun c(rec: Long, rendered: Long, stale: Long = 0L, inCodec: Long = 0L, pd: Long = 0L, pw: Long = 0L) =
        FrameLedger.Counts(rec, 0L, 0L, 0L, 0L, inCodec, stale, pd, pw, 0L, rendered)

    @Test fun twelve_three_the_pacer_across_decoders_no_longer_leaves_a_negative() {
        // the first decoder: 7,000 in, 6,000 shown, 200 late; the pacer (the stream's) dropped 780 by then
        val first = c(7_000L, 6_000L, stale = 220L, pd = 780L)
        // after Home: a fresh decoder, 70 in, 5 shown, 62 in the codec; the pacer's count is the stream's: 783
        val second = c(70L, 5L, inCodec = 62L, pd = 783L)
        assertTrue(FrameLedger.unaccounted(second) < 0L)          // the old ledger, one decoder: negative (12-03: -778)
        val closed = FrameLedger.add(null, FrameLedger.decoderOnly(first))
        val all = FrameLedger.across(closed, second, 0L to 0L)!!
        assertEquals(7_070L, all.received)
        assertEquals(783L, all.pacerDropped)                                         // counted once
        assertEquals(7_070L - (220L + 62L + 783L + 6_005L), FrameLedger.unaccounted(all))
        assertTrue(FrameLedger.unaccounted(all) >= 0L)
    }

    @Test fun no_decoder_now_the_closed_ones_and_the_last_pacer() {
        val closed = FrameLedger.add(FrameLedger.decoderOnly(c(100L, 90L, pd = 5L)), FrameLedger.decoderOnly(c(50L, 40L, pd = 9L)))
        val all = FrameLedger.across(closed, null, 9L to 1L)!!
        assertEquals(150L, all.received); assertEquals(130L, all.rendered); assertEquals(9L, all.pacerDropped)
        assertNull(FrameLedger.across(null, null, 0L to 0L))
    }

    @Test fun the_wiring() {
        val act = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        // B378 (queue DD): the close on a notice stops its decoder off the main thread: a fourth close, its counts kept
        assertEquals(4, Regex("noteDecoderClosed\\((it|d)\\)").findAll(act).count())
        assertTrue(act.contains("FrameLedger.across(closedLedger, decoder?.ledger(), lastPacerLedger)"))
    }
}
