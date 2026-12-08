package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Queue DF, the app's pure rules of B391 (the health block's counters and their cost), B392 (a movie's record on
 * 12-06's five breaks), B394 (a movie's move: the paths, the place, the stages, the words) and B395 (the connection's
 * choice on 12-06's times: relayed at 09:18Z, no peer 09:54-09:55Z, a 17-s read). A made-up clock; nothing here shows
 * what a device, its decoder or its network does.
 */
class B391B395DiagMoveTest {

    // ---- B391 ------------------------------------------------------------------------------------------------------

    @Test
    fun b391_watchdog_counts_each_bound_once_and_takes_reset() {
        val c = DeviceHealth.StallCounter()
        listOf(5L, 120L, 650L, 701L, 2_999L, 3_001L).forEach { c.note(it) }
        // over 100: 120, 650, 701, 2999, 3001; over 700: 701, 2999, 3001; over 3000: 3001
        assertEquals(listOf(5L, 3L, 1L, 3_001L, 6L), c.peek())
    }

    @Test
    fun b391_frames_skipped_from_each_drawn_frames_duration() {
        val f = DeviceHealth.FrameCounter()
        val frame = 16_666_667L                  // 60 Hz
        f.note(10_000_000L, frame)               // on time
        f.note(40_000_000L, frame)               // held 2 frames: 1 skipped
        f.note(100_000_000L, frame)              // held 5 frames: 4 skipped (the worst)
        f.note(-1L, frame)                       // no duration: not counted
        assertEquals(listOf(3L, 5L, 2L, 4L), f.peek())
    }

    @Test
    fun b391_conn_log_notes_changes_only_and_never_a_name() {
        val l = DeviceHealth.ConnLog()
        l.note(1L, "direct"); l.note(2L, "direct"); l.note(3L, "relayed"); l.note(4L, "Living Room TV")
        l.note(5L, "0123456789abcdef01")            // a long hex (an id): refused
        assertEquals(listOf("direct", "relayed"), l.peek().map { it.state })
    }

    @Test
    fun b391_beat_only_with_the_line_said_in_front_and_a_minute_since() {
        assertTrue(DeviceHealth.beatNow(true, true, true, -1L))
        assertFalse(DeviceHealth.beatNow(true, false, true, -1L))         // a hub without the line: nothing sent
        assertFalse(DeviceHealth.beatNow(false, true, true, -1L))         // the property 0: today's app
        assertFalse(DeviceHealth.beatNow(true, true, false, 120_000L))    // not in front
        assertFalse(DeviceHealth.beatNow(true, true, true, 59_999L))
        assertTrue(DeviceHealth.beatNow(true, true, true, 60_000L))
        val g = DeviceHealth.Gate()
        assertTrue(g.mayGather(0L)); assertFalse(g.mayGather(9_999L)); assertTrue(g.mayGather(10_000L))
    }

    @Test
    fun b391_processor_share_and_parsers() {
        assertEquals(0.5, DeviceHealth.cpuPercent(300L, 60_000L), 1e-9)
        assertEquals(1.25, DeviceHealth.parseLoad("1.25 0.9 0.7 1/300 42")!!, 1e-9)
        assertNull(DeviceHealth.parseLoad(null))
        assertEquals(200L, DeviceHealth.rssMb("90000 51200 1000 1 0 1 0"))
    }

    /**
     * The cost of the always-on parts on this machine's processor: a watchdog ping noted 10 times a second, a drawn
     * frame noted 60 times a second, and a minute's block (the counters taken, the tokens checked). Printed as
     * percent of one core; the bar here is 1% with the TV's processor taken as 8x slower than this machine's. The TV's
     * own figure (the Handler post, FrameMetrics' callback, the reads of /proc) is shown only on the TV.
     */
    @Test
    fun b391_cost_of_the_counters_is_far_under_one_percent() {
        val c = DeviceHealth.StallCounter()
        val f = DeviceHealth.FrameCounter()
        val l = DeviceHealth.ConnLog()
        val seconds = 600                       // ten minutes of notes
        repeat(2) {                             // the first round warms the JIT
            val t0 = System.nanoTime()
            for (s in 0 until seconds) {
                for (i in 0 until 10) c.note((i * 13L) % 140L)
                for (i in 0 until 60) f.note(if (i % 20 == 0) 40_000_000L else 12_000_000L, 16_666_667L)
                if (s % 60 == 0) {
                    c.peek(); f.peek(); l.note(s.toLong(), if (s % 120 == 0) "direct" else "relayed"); l.peek()
                    DeviceHealth.token("tailscale_app"); DeviceHealth.rssMb("90000 51200"); DeviceHealth.parseLoad("1.0 1 1")
                }
            }
            val ns = System.nanoTime() - t0
            val pctHere = ns / (seconds * 1e9) * 100.0
            if (it == 1) {
                println("B391 cost: ${"%.5f".format(pctHere)}% of one core here, ${"%.4f".format(pctHere * 8)}% at 8x slower")
                assertTrue("cost $pctHere% here", pctHere * 8 < 1.0)
            }
        }
    }

    // ---- B392 ------------------------------------------------------------------------------------------------------

    @Test
    fun b392_movie_hash_is_the_hubs_range_row_id() {
        // the hub's vod_log.opaque_id on the same paths (made-up paths): 0e019f1303ea and b4ca1d651031
        assertEquals("0e019f1303ea", MovieReport.movieHash("http://hub:8000/media/m1.mp4?token=abc"))
        assertEquals("b4ca1d651031", MovieReport.movieHash("http://hub:8000/media/a%20b%2Bc.mkv?t=x"))
    }

    @Test
    fun b392_break_a_read_stalled_past_8_s_is_a_read_timeout() {
        // 12-06: the player's 8-s read timeout fired (a SocketTimeoutException under the player's own error)
        val e = RuntimeException("Source error", java.net.SocketTimeoutException("Read timed out"))
        assertEquals("read_timeout", MovieReport.causeOf(e))
        assertEquals("refused", MovieReport.causeOf(java.net.ConnectException("Connection refused")))
        assertEquals("reset", MovieReport.causeOf(java.net.SocketException("Connection reset")))
        assertEquals("http_416", MovieReport.causeOf(RuntimeException("x"), 416))
        assertEquals("no_host", MovieReport.causeOf(java.net.UnknownHostException("x")))
        assertEquals("other", MovieReport.causeOf(IllegalStateException("x")))
        val r = MovieReport.Record(0L, "in_app_direct")
        r.firstPicture(900L)
        r.readOpened(1_000L, 0L, -1L)
        r.readBytes(1_200L, 65_536L)
        assertFalse(r.readStalled(3_000L))
        assertTrue(r.readStalled(3_200L))               // no byte for 2 s: stalled (the B395 watcher sees it)
        r.error(9_200L, "read_timeout", 2001, "app", "in_app_relayed", 41_000L)
        val err = r.errorList().single()
        assertEquals("read_timeout", err["cause"]); assertEquals("app", err["retry_by"]); assertEquals("in_app_relayed", err["conn"])
        assertEquals(900L, r.firstPictureMs())
    }

    @Test
    fun b392_break_a_reopen_a_little_behind() {
        val r = MovieReport.Record(0L, "in_app_direct")
        r.readOpened(0L, 0L, -1L)
        r.readBytes(100L, 4_000_000L)
        r.readClosed(200L)
        r.readOpened(9_000L, 3_900_000L, -1L)          // the retry opens 100 kB behind the furthest byte
        val reads = r.readList()
        assertEquals(1, reads.size)
        assertEquals("reopen_behind", reads[0]["kind"]); assertEquals(100_000L, reads[0]["behind_bytes"])
        r.readOpened(10_000L, 4_000_000L, -1L)         // at the furthest byte: not behind
        assertEquals(1, r.readList().size)
    }

    @Test
    fun b392_break_a_17_s_read_is_a_slow_read_and_its_gaps() {
        val r = MovieReport.Record(0L, "tailscale_app")
        r.readOpened(1_000L, 0L, 2_097_152L)           // a 2 MB range
        r.readBytes(1_500L, 1_000_000L)
        r.readBytes(9_500L, 1_000_000L)                // 8 s with no byte inside it
        r.readBytes(18_000L, 97_152L)
        r.readClosed(18_000L)                          // 17 s from its open
        val kinds = r.readList().map { it["kind"] }
        assertEquals(listOf("read_gap", "read_gap", "slow_read"), kinds)
        val slow = r.readList().last()
        assertEquals(17_000L, slow["ms"]); assertEquals(2_097_152L, slow["bytes"])
        assertEquals(8_000L, r.readList()[0]["ms"])
        assertEquals(2_097_152L, r.bytesRead())
    }

    @Test
    fun b392_rebuffers_after_the_first_picture_and_the_send_rhythm() {
        val r = MovieReport.Record(0L, "in_app_direct")
        r.buffering(500L, 0L); r.ready(800L)            // before the first picture: the start, not a stall
        r.firstPicture(1_000L)
        r.buffering(60_000L, 58_000L); r.ready(63_500L)
        assertEquals(listOf(mapOf("at_ms" to 60_000L, "ms" to 3_500L, "pos_ms" to 58_000L)), r.stallList())
        assertTrue(r.sendDue(0L))
    }

    // ---- B394 ------------------------------------------------------------------------------------------------------

    @Test
    fun b394_property_and_the_hubs_word() {
        assertTrue(MovieMove.on(null)); assertTrue(MovieMove.on("1")); assertFalse(MovieMove.on(" 0 "))
        assertFalse(MovieMove.offered(true, null))      // a hub without `cast.movie`: nothing
        assertFalse(MovieMove.offered(false, null))
        assertEquals("", MovieMove.pollSuffix(false))   // an older hub hears nothing new
        assertEquals("&mm=1", MovieMove.pollSuffix(true))
        assertEquals(MovieMove.BEAT_MS, MovieMove.beatMs(null))
    }

    @Test
    fun b394_paths_carry_no_name() {
        // B398 (queue DG): the fields travel in a form body; the path names the action only
        assertEquals(MovieMove.Call("/plugins/games/movie-beat", "src=s1&movie=0e019f1303ea&pos=0&state=playing"),
            MovieMove.beatCall("s1", "0e019f1303ea", -5L, "playing"))
        assertEquals(MovieMove.Call("/plugins/games/movie-move",
            "target=c2&kind=move&src=s1&movie=0e019f1303ea&pos=61000"),
            MovieMove.moveCall("c2", "move", "s1", "0e019f1303ea", 61_000L))
        assertEquals(MovieMove.Call("/plugins/games/movie-started", "request=r1&answer=failed&gb=1"),   // B428: gb=1
            MovieMove.startedCall("r1", false))
    }

    @Test
    fun b394_resume_place_and_two_movies_in_the_bar() {
        assertEquals(61_000L, MovieMove.resumeAt(61_000L, 70_000L))   // the hub's place first
        assertEquals(69_500L, MovieMove.resumeAt(-1L, 70_000L))       // else its own, a little before
        assertEquals(0L, MovieMove.resumeAt(-1L, 200L))
        val two = listOf(MovieMove.Playing("Phone", "handheld", "aaaaaaaaaaaa", true, "Playing on Phone"),
            MovieMove.Playing("TV", "tv", "bbbbbbbbbbbb", false, "Playing on TV"))
        assertEquals(listOf("Playing on Phone · SWITCH HERE", "Playing on TV"), MovieMove.barRows(two))
    }

    @Test
    fun b394_stages_against_the_3_s_budget() {
        val s = MovieMove.Stages(10_000L)
        s.told(10_180L); s.started(10_900L); s.picture(12_700L); s.picture(13_500L)   // the first picture counts
        assertEquals(180L, s.toldMs); assertEquals(900L, s.startMs); assertEquals(2_700L, s.pictureMs)
        assertTrue(s.withinBudget())
        val late = MovieMove.Stages(0L); late.picture(3_001L)
        assertFalse(late.withinBudget())
        assertFalse(MovieMove.Stages(0L).withinBudget())                               // no picture: not within
    }

    @Test
    fun b394_setting_words_only_when_offered() {
        assertEquals("Let other devices start games here", MovieMove.settingWords(false, Cast.SETTING_LABEL))
        assertEquals("Let other devices start games and movies here", MovieMove.settingWords(true, Cast.SETTING_LABEL))
    }

    // ---- B395 ------------------------------------------------------------------------------------------------------

    private fun clock(hms: String): Long {
        val (h, m, s) = hms.split(":").map { it.toLong() }
        return ((h * 60 + m) * 60 + s) * 1000L
    }

    @Test
    fun b395_relayed_at_0918_is_not_trouble() {
        assertEquals(ConnFallback.Look.OK, ConnFallback.lookOf("relayed", -1L, 0))
        val c = ConnFallback.Chooser()
        var t = clock("09:18:00")
        while (t < clock("09:20:00")) {                 // two minutes relayed, the calls answering
            assertEquals(ConnFallback.Act.NONE, c.look(t, ConnFallback.lookOf("relayed", -1L, 0), false))
            t += 1_000L
        }
        assertFalse(c.carrying)
    }

    @Test
    fun b395_no_peer_0954_to_0955_falls_back_then_back_only_at_a_safe_point() {
        val c = ConnFallback.Chooser()
        val start = clock("09:54:00")
        val back = clock("09:55:00")
        var probeAt = -1L
        var t = start
        while (t < back) {
            val act = c.look(t, ConnFallback.lookOf("none", -1L, 0), false)
            if (act == ConnFallback.Act.PROBE_FALLBACK) {
                probeAt = t
                assertEquals(ConnFallback.Act.TO_FALLBACK, c.probed(t + 300L, true))
            }
            t += 1_000L
        }
        assertEquals(start + ConnFallback.TROUBLE_MS, probeAt)   // 4 s of no peer, then the Tailscale app asked
        assertTrue(c.carrying)
        // its own peer is back at 09:55: a movie plays (no safe point) for two minutes: it stays on the fallback
        t = back
        while (t < back + 120_000L) {
            assertEquals(ConnFallback.Act.NONE, c.look(t, ConnFallback.Look.OK, false)); t += 1_000L
        }
        assertTrue(c.carrying)
        assertEquals(ConnFallback.Act.TO_OWN, c.look(t, ConnFallback.Look.OK, true))   // the movie ended: back
        assertFalse(c.carrying)
        assertEquals(listOf("tailscale_app", "own"), c.changesSince(0).first.map { it.to })
    }

    @Test
    fun b395_no_fallback_there_changes_nothing_and_asks_again_after_a_bound() {
        val c = ConnFallback.Chooser()
        var t = 0L
        val probes = ArrayList<Long>()
        while (t <= 10_000L) {
            if (c.look(t, ConnFallback.Look.NO_PEER, false) == ConnFallback.Act.PROBE_FALLBACK) {
                probes.add(t); assertEquals(ConnFallback.Act.NONE, c.probed(t, false))
            }
            t += 1_000L
        }
        assertEquals(listOf(4_000L, 8_000L), probes)
        assertFalse(c.carrying)
    }

    @Test
    fun b395_a_17_s_read_is_judged_before_the_players_8_s_timeout_ends_it() {
        // the read's last byte at 0; "stalled" from 2 s (READ_GAP_MS); the look says READ_STALLED a second later;
        // the fallback asked 4 s after that; its answer within 1.5 s: chosen by 8.5 s at the latest, so the
        // player's own retry after its 8-s timeout opens on the fallback when the probe answers within 1 s
        val c = ConnFallback.Chooser()
        var probeAt = -1L
        var t = 0L
        while (t <= 17_000L && probeAt < 0L) {
            val stalledFor = if (t >= MovieReport.READ_GAP_MS) t - MovieReport.READ_GAP_MS else -1L
            if (c.look(t, ConnFallback.lookOf("direct", stalledFor, 0), false) == ConnFallback.Act.PROBE_FALLBACK) probeAt = t
            t += 1_000L
        }
        assertEquals(7_000L, probeAt)
        assertEquals(ConnFallback.Act.TO_FALLBACK, c.probed(probeAt + ConnFallback.PROBE_MS, true))
        assertTrue(probeAt + ConnFallback.PROBE_MS <= 8_500L)
        assertEquals("http://ts-hub:8000/m.mp4?t=1",
            ConnFallback.rewriteHost("http://loopback-host:8000/m.mp4?t=1", "loopback-host", "ts-hub"))
        assertEquals("http://a:8000/x", ConnFallback.rewriteHost("http://a:8000/x", "a", "a"))
    }
}
