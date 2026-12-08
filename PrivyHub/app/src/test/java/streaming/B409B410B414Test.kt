package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** Queue DH, the app's halves: B409 the moved movie's place opened as the hub sends it (the lead the hub's, once);
 *  B410 a movie started while the hub was slow to answer (a give-back's RESUME in the proof) is reported like any
 *  other; B414 a reopen behind at a start is the start's own. Pure rules; made-up places and hub answers. */
class B409B410B414Test {
    // ---- B409 -------------------------------------------------------------------------------------------------------

    @Test
    fun b409_a_pickup_opens_at_the_hubs_place_as_it_comes() {
        // the proof's Move to: the press said 185,746; the hub now hands 184,746 (its one-second lead); the pickup
        // (pickupFrom, through openAt) opens it as it comes (org.json is not on the JVM tests' path: the rule itself)
        val p = MovieMove.openAt(184_746L)
        assertEquals(184_746L, p)                           // not 183,746: never led twice
        assertTrue(p <= 184_795L)                           // the first device's last row: never after it
    }

    @Test
    fun b409_the_place_rule_on_the_app() {
        assertEquals(0L, MovieMove.openAt(0L))
        assertEquals(0L, MovieMove.openAt(-5L))
        assertEquals(202_404L, MovieMove.openAt(202_404L))
        assertEquals(49_000L, MovieMove.resumeAt(49_000L, 50_000L))   // a RESUME: the hub's place as it comes
    }

    // ---- B410 -------------------------------------------------------------------------------------------------------

    @Test
    fun b410_a_failed_read_of_the_hub_is_not_off() {
        assertNull(MovieReport.hubOnAfterRead(null))                  // no answer in its time: not known
        assertNull(MovieReport.hubWord(false, false))
        assertEquals(true, MovieReport.hubWord(true, true))
        assertEquals(false, MovieReport.hubWord(true, false))         // the hub said no: off, as today
    }

    @Test
    fun b410_asked_again_once_per_send_and_always_at_the_end() {
        assertTrue(MovieReport.askHubAgain(null, 30_000L, 0L))
        assertFalse(MovieReport.askHubAgain(null, 29_999L, 0L))
        assertTrue(MovieReport.askHubAgain(null, 25_000L, 0L, final = true))   // moved on after 25 s: reported too
        assertFalse(MovieReport.askHubAgain(true, 60_000L, 0L, final = true))
        assertFalse(MovieReport.askHubAgain(false, 60_000L, 0L, final = true))  // a hub that said no is not asked again
        assertTrue(MovieReport.askHubAgain(null, 0L, -1L))
    }

    @Test
    fun b410_the_proofs_resume_ten_minutes_reported() {
        // the RESUME at 03:12:00Z: the start's read failed (the hub took 5 s); the hub answers at the next ask
        var hubOn: Boolean? = MovieReport.hubOnAfterRead(null)
        var askedAt = 0L
        var sent = 0
        for (now in 1_000L..615_000L step 1_000L) {
            if (now % MovieReport.SEND_MS != 0L) continue           // the sender's 30-s sends
            if (MovieReport.askHubAgain(hubOn, now, askedAt)) { askedAt = now; hubOn = MovieReport.hubWord(true, true) }
            if (hubOn == true) sent++
        }
        assertEquals(20, sent)                              // every 30 s from the first, as any other movie
    }

    // ---- B414 -------------------------------------------------------------------------------------------------------

    @Test
    fun b414_the_index_reads_at_a_start_are_the_starts_own() {
        val r = MovieReport.Record(0L, "in_app_direct")
        r.readOpened(0L, 0L, -1L)
        r.readBytes(50L, 8_500_000L)
        r.readClosed(60L)
        r.readOpened(70L, 500_000L, -1L)                    // 8 MB behind: the player's own reread at its start
        r.readBytes(80L, 1_000_000L)
        r.readOpened(100L, 1_200_000_000L, 5_000_000L)      // the index at the file's end
        r.readBytes(300L, 5_000_000L)
        r.readClosed(310L)
        r.readOpened(320L, 60_000_000L, -1L)                // back to the place: about 1 GB behind
        r.firstPicture(900L)
        val reads = r.readList()
        assertEquals(2, reads.size)
        for (x in reads) { assertEquals("reopen_behind", x["kind"]); assertEquals("start", x["own"]) }
        // after the first picture a reopen behind is trouble, as before (no mark)
        r.readBytes(1_000L, 1_000_000L)
        r.readOpened(9_000L, 60_500_000L, -1L)
        assertEquals(3, r.readList().size)
        assertNull(r.readList()[2]["own"])
    }

    @Test
    fun b414_after_an_error_a_reopen_is_trouble_even_before_the_picture() {
        val r = MovieReport.Record(0L, "in_app_direct")
        r.readOpened(0L, 0L, -1L)
        r.readBytes(100L, 4_000_000L)
        r.error(200L, "read_timeout", 2001, "app", "in_app_direct", 0L)
        r.readOpened(9_000L, 3_900_000L, -1L)
        assertNull(r.readList()[0]["own"])
        assertTrue(MovieReport.reopenIsTheStarts(-1L, 0))
        assertFalse(MovieReport.reopenIsTheStarts(900L, 0))
        assertFalse(MovieReport.reopenIsTheStarts(-1L, 1))
    }
}
