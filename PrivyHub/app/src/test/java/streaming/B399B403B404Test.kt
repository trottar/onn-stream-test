package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Queue DG, the app's pure rules of B399 (a full buffer is not trouble: the move-anything proof's 15-36 s gaps with
 * 15-30 s buffered), B403 (STOP is one press; Move to has its own control) and B404 (the beat keeps its minute when the
 * hub's status is slow; the watchdog under its own property). A made-up clock; nothing here shows what a device does.
 */
class B399B403B404Test {

    // ---- B399 ------------------------------------------------------------------------------------------------------

    @Test
    fun b399_waiting_for_data_is_buffering_or_under_three_seconds_ahead() {
        assertTrue(MovieReport.waitingForData(true, -1L))
        assertTrue(MovieReport.waitingForData(true, 30_000L))
        assertTrue(MovieReport.waitingForData(false, 0L))
        assertTrue(MovieReport.waitingForData(false, 2_999L))
        assertFalse(MovieReport.waitingForData(false, 3_000L))
        assertFalse(MovieReport.waitingForData(false, 15_000L))
        assertFalse(MovieReport.waitingForData(false, -1L))       // idle or ended: not reading at all
    }

    /** The proof's healthy movie: the player full (15-30 s ahead) stops reading for 15-36 s at a time. */
    @Test
    fun b399_full_buffer_gaps_are_not_stalls_and_write_no_read_gap() {
        val r = MovieReport.Record(0L, "not_in_app")
        r.readOpened(0L, 0L, -1L)
        r.readBytes(500L, 2_000_000L)
        r.firstPicture(1_937L)                                    // pass 1's first picture
        var t = 2_000L
        r.playerState(false, 15_000L)                             // ready, 15 s ahead
        r.readBytes(t, 1_000_000L)                                // the reads go on until the buffer is full
        val gaps = longArrayOf(15_000L, 22_000L, 36_000L, 18_000L, 30_000L)
        val ahead = longArrayOf(15_000L, 22_000L, 30_000L, 18_000L, 28_000L)
        for (i in gaps.indices) {
            r.playerState(false, ahead[i])
            for (s in 1..gaps[i] / 1_000L) {
                assertFalse("gap $i at ${s}s", r.readStalled(t + s * 1_000L))
            }
            t += gaps[i]
            r.readBytes(t, 1_000_000L)
        }
        assertTrue(r.readList().none { it["kind"] == "read_gap" })
    }

    /** Buffering with a 10-s gap: a stall (the fallback's trouble) and one read_gap. */
    @Test
    fun b399_buffering_with_a_ten_second_gap_is_a_stall() {
        val r = MovieReport.Record(0L, "in_app_direct")
        r.readOpened(0L, 0L, -1L)
        r.readBytes(500L, 1_000_000L)
        r.firstPicture(1_000L)
        r.playerState(false, 20_000L)
        r.readBytes(1_000L, 1_000L)
        r.readBytes(5_000L, 1_000L)                               // a 4-s pause with 20 s ahead: no read_gap
        r.playerState(true, -1L)                                  // the buffer ran out: buffering
        assertFalse(r.readStalled(6_000L))                        // under READ_GAP_MS
        assertTrue(r.readStalled(7_000L))
        assertTrue(r.readStalled(15_000L))
        r.readBytes(15_000L, 65_536L)
        val gaps = r.readList().filter { it["kind"] == "read_gap" }
        assertEquals(1, gaps.size)
        assertEquals(10_000L, gaps[0]["ms"])
    }

    /** Under 3 s ahead counts as waiting too; a gap that turns into a wait is noted when its byte comes. */
    @Test
    fun b399_low_buffer_is_waiting_and_a_gap_ending_in_a_wait_is_noted() {
        val r = MovieReport.Record(0L, "x")
        r.readOpened(0L, 0L, -1L)
        r.playerState(false, 25_000L)
        r.readBytes(1_000L, 10L)
        assertFalse(r.readStalled(20_000L))
        r.playerState(false, 2_500L)                              // drained to 2.5 s ahead, still no byte
        assertTrue(r.readStalled(23_000L))
        r.readBytes(24_000L, 10L)
        assertEquals(1, r.readList().count { it["kind"] == "read_gap" })
    }

    /** Before the player says anything a start waits for its data (queue DF's behaviour kept for a start). */
    @Test
    fun b399_a_start_counts_as_waiting_until_the_player_says_otherwise() {
        val r = MovieReport.Record(0L, "x")
        assertTrue(r.waiting())
        r.readOpened(0L, 0L, -1L)
        assertTrue(r.readStalled(2_000L))
        r.playerState(false, 10_000L)
        assertFalse(r.waiting())
        assertFalse(r.readStalled(2_000L))
    }

    /** The proof's 2 h 18 min of healthy, untouched play (5 probes then): with the player full, never a probe. */
    @Test
    fun b399_two_hours_of_full_buffer_gaps_never_probe_the_fallback() {
        val r = MovieReport.Record(0L, "in_app_direct")
        val c = ConnFallback.Chooser()
        r.readOpened(0L, 0L, -1L)
        r.firstPicture(1_900L)
        r.playerState(false, 30_000L)
        var stalledSince = -1L
        var nextByte = 1_000L
        var gap = 15_000L
        var probes = 0
        var t = 0L
        while (t <= 8_280_000L) {
            if (t == nextByte) { r.readBytes(t, 1_000_000L); nextByte = t + gap; gap = if (gap >= 36_000L) 15_000L else gap + 7_000L }
            val stalled = r.readStalled(t)
            stalledSince = if (stalled) (if (stalledSince < 0L) t else stalledSince) else -1L
            val look = ConnFallback.lookOf("direct", if (stalledSince >= 0L) t - stalledSince else -1L, 0)
            if (c.look(t, look, false) == ConnFallback.Act.PROBE_FALLBACK) { probes++; c.probed(t, false) }
            t += 1_000L
        }
        assertEquals(0, probes)
        assertTrue(r.readList().none { it["kind"] == "read_gap" })
    }

    @Test
    fun b399_conn_fallback_off_by_default_on_the_tv_class() {
        assertFalse(ConnFallback.onFor(null, BuildIdentity.TV))
        assertFalse(ConnFallback.onFor("", BuildIdentity.TV))
        assertTrue(ConnFallback.onFor("1", BuildIdentity.TV))
        assertFalse(ConnFallback.onFor("0", BuildIdentity.TV))
        assertTrue(ConnFallback.onFor(null, BuildIdentity.HANDHELD))
        assertTrue(ConnFallback.onFor("", null))
        assertFalse(ConnFallback.onFor(" 0 ", BuildIdentity.HANDHELD))
    }

    // ---- B403 ------------------------------------------------------------------------------------------------------

    @Test
    fun b403_stop_never_asks_and_move_is_shown_only_with_a_target() {
        val none = MovieStopControls.controls(true, true, emptyList())
        assertFalse(none.stopAsks); assertFalse(none.moveShown); assertNull(none.moveLabel)
        val one = MovieStopControls.controls(true, true, listOf("Living room TV"))
        assertFalse(one.stopAsks); assertTrue(one.moveShown); assertEquals("Move to Living room TV", one.moveLabel)
        val two = MovieStopControls.controls(true, true, listOf("A", "B"))
        assertFalse(two.stopAsks); assertTrue(two.moveShown); assertEquals("Move to…", two.moveLabel)
        // no movie playing here, or the hub not offering movie moves: no control
        assertFalse(MovieStopControls.controls(false, true, listOf("A")).moveShown)
        assertFalse(MovieStopControls.controls(true, false, listOf("A")).moveShown)
        assertFalse(MovieStopControls.controls(false, false, emptyList()).stopAsks)
    }

    @Test
    fun b403_press_goes_at_once_for_one_target_and_targets_are_looked_at_every_ten_seconds() {
        assertTrue(MovieStopControls.pressGoesAtOnce(1))
        assertFalse(MovieStopControls.pressGoesAtOnce(2))
        assertFalse(MovieStopControls.pressGoesAtOnce(0))
        assertTrue(MovieStopControls.targetsLookDue(5L, -1L))
        assertFalse(MovieStopControls.targetsLookDue(9_999L, 0L))
        assertTrue(MovieStopControls.targetsLookDue(10_000L, 0L))
    }

    // ---- B404 ------------------------------------------------------------------------------------------------------

    @Test
    fun b404_watchdog_has_its_own_property_listed() {
        assertEquals("debug.privyhub.main_watchdog", DeviceHealth.WATCHDOG_PROPERTY)
        assertTrue(DeviceHealth.WATCHDOG_PROPERTY in BuildIdentity.DEBUG_PROPERTIES)
        assertTrue(DeviceHealth.watchdogOn(null))
        assertTrue(DeviceHealth.watchdogOn(""))
        assertFalse(DeviceHealth.watchdogOn("0"))
        // device_health 0 does not decide the watchdog
        assertFalse(DeviceHealth.on("0"))
        assertTrue(DeviceHealth.watchdogOn("1"))
    }

    @Test
    fun b404_watchdog_line_counts_and_resets() {
        val c = DeviceHealth.StallCounter()
        for (d in longArrayOf(5L, 108L, 321L, 800L, 3_100L)) c.note(d)
        assertEquals("main thread held over_100_ms=4 over_700_ms=2 over_3000_ms=1 worst_ms=3100 pings=5", c.takeLine())
        assertEquals("main thread held over_100_ms=0 over_700_ms=0 over_3000_ms=0 worst_ms=0 pings=0", c.takeLine())
    }

    @Test
    fun b404_beat_keeps_while_a_movie_plays_and_keeps_its_minute() {
        assertTrue(DeviceHealth.beatKeeps(true, "menu"))
        assertTrue(DeviceHealth.beatKeeps(false, "movie"))
        assertFalse(DeviceHealth.beatKeeps(false, "menu"))
        assertFalse(DeviceHealth.beatKeeps(false, "game"))        // a game does not play on behind its stopped screen
        assertEquals(60_000L, DeviceHealth.nextBeatDelayMs(0L, 0L))
        assertEquals(55_000L, DeviceHealth.nextBeatDelayMs(0L, 5_000L))      // a 5-s status read does not push it later
        assertEquals(1_000L, DeviceHealth.nextBeatDelayMs(0L, 70_000L))
    }

    /** 12-06 after the cut-off: the beat's /status read failed most minutes (some answers took 9-10 s against its 3-s
     *  time-out); beats came 14-35 min apart. With the hub's word kept, every minute beats. */
    @Test
    fun b404_a_failing_status_read_no_longer_drops_the_beat() {
        val w = DeviceHealth.HubWord()
        var lastBeat = -1L
        var beats = 0
        var reads = 0
        var t = 0L
        while (t < 2 * 3_600_000L) {
            if (w.readDue(t)) {
                reads++
                // the first read answers; after that only one read in twenty answers
                val ok = reads == 1 || reads % 20 == 0
                w.noteRead(t, if (ok) true else null)
            }
            if (DeviceHealth.beatNow(true, w.on(), DeviceHealth.beatKeeps(true, "movie"), if (lastBeat < 0L) -1L else t - lastBeat)) {
                beats++; lastBeat = t
            }
            t += 60_000L
        }
        assertEquals(120, beats)
        // a read that failed is tried again each minute until one answers; a good word is kept 10 min
        assertTrue(reads > 12)
    }

    @Test
    fun b404_hub_word_rereads_after_ten_minutes_and_after_a_failed_send() {
        val w = DeviceHealth.HubWord()
        assertTrue(w.readDue(0L))
        assertFalse(w.on())
        w.noteRead(0L, null)                                       // never answered: still off, still due
        assertFalse(w.on()); assertTrue(w.readDue(1L))
        w.noteRead(1L, true)
        assertTrue(w.on()); assertFalse(w.readDue(60_000L))
        assertTrue(w.readDue(1L + DeviceHealth.HUB_WORD_MS))
        w.sendFailed()
        assertTrue(w.readDue(120_000L))
        w.noteRead(120_000L, false)                                // the hub turned the line off
        assertFalse(w.on())
    }
}
