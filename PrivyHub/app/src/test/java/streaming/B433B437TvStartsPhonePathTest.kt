package com.safeiot.privyhub.streaming

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Queue DP: B433 a join says ready at its first picture (`debug.privyhub.join_first_picture`); B436 each reader of
 * the connection's changes gets its own, with the direction counted, and the networks beside the in-app connection
 * (`debug.privyhub.device_health`); B437 a stream screen told its game moved sends nothing more for it
 * (`debug.privyhub.switch_quiet`). Pure rules and the source's wiring; the milliseconds only the devices show.
 */
class B433B437TvStartsPhonePathTest {
    private val stream = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
    private val health = File("src/main/java/streaming/DeviceHealthAndroid.kt").readText()

    // ---- B433 ----------------------------------------------------------------------------------------------------

    @Test
    fun b433_a_join_is_ready_at_its_first_picture_and_nothing_else_is() {
        assertTrue(JoinReady.releaseAtPicture(on = true, join = true, recovery = false, waiting = false, renderedFrames = 1L))
        assertFalse("off: the join's clean ticks", JoinReady.releaseAtPicture(false, true, false, false, 1L))
        assertFalse("a fresh start keeps its six ticks", JoinReady.releaseAtPicture(true, false, false, false, 1L))
        assertFalse("a link recovery keeps its ticks", JoinReady.releaseAtPicture(true, true, true, false, 1L))
        assertFalse("no picture yet", JoinReady.releaseAtPicture(true, true, false, false, 0L))
        assertFalse("still waiting (key frame, audio, pads)", JoinReady.releaseAtPicture(true, true, false, true, 5L))
        assertTrue(JoinReady.on(null)); assertTrue(JoinReady.on("")); assertTrue(JoinReady.on("1")); assertFalse(JoinReady.on(" 0 "))
        assertTrue(BuildIdentity.DEBUG_PROPERTIES.contains(JoinReady.PROPERTY))
    }

    @Test
    fun b433_the_check_sits_after_the_wait_list_and_before_the_clean_ticks() {
        val fn = stream.substring(stream.indexOf("private fun updateStabilization("))
        val waitReturn = fn.indexOf("waitingPhase.isNotEmpty()")
        val check = fn.indexOf("JoinReady.releaseAtPicture(joinFirstPicture, castMove.isNotEmpty(), recoveryActive")
        val baseline = fn.indexOf("!stabilizationBaselineSet")
        assertTrue(waitReturn in 1 until check); assertTrue(check < baseline)
        assertTrue(fn.substring(check, baseline).contains("requestGameplayRelease()"))
        assertTrue(stream.contains("private val joinFirstPicture: Boolean by lazy { JoinReady.fromSystem() }"))
    }

    // ---- B436 ----------------------------------------------------------------------------------------------------

    @Test
    fun b436_each_reader_gets_every_change_and_the_directions_are_counted() {
        val l = DeviceHealth.ConnLog()
        l.note(1L, "direct"); l.note(2L, "relayed"); l.note(3L, "direct"); l.note(4L, "relayed")
        val beat = l.takeFor(DeviceHealth.READER_BEAT)
        assertEquals(listOf("direct", "relayed", "direct", "relayed"), beat.changes.map { it.state })
        assertEquals(2, beat.toRelayed); assertEquals(2, beat.toDirect)
        // the movie's report after the beat: the same changes (before: the beat's take had cleared them)
        assertEquals(4, l.takeFor(DeviceHealth.READER_MOVIE).changes.size)
        l.note(5L, "direct")
        assertEquals(listOf(5L), l.takeFor(DeviceHealth.READER_BEAT).changes.map { it.atMs })
        assertEquals(listOf(5L), l.takeFor(DeviceHealth.READER_MOVIE).changes.map { it.atMs })
        assertEquals(5, l.takeFor(DeviceHealth.READER_GAME).changes.size)
        assertTrue(l.takeFor(DeviceHealth.READER_BEAT).changes.isEmpty())
    }

    @Test
    fun b436_a_long_minute_keeps_the_newest_and_counts_the_rest() {
        val l = DeviceHealth.ConnLog()
        for (i in 0 until 30) l.note(i.toLong(), if (i % 2 == 0) "direct" else "relayed")
        val t = l.takeFor(DeviceHealth.READER_BEAT)
        assertEquals(DeviceHealth.CONN_CHANGES_MAX, t.changes.size); assertEquals(10L, t.dropped)
        assertEquals(29L, t.changes.last().atMs)
        for (i in 30 until 130) l.note(i.toLong(), if (i % 2 == 0) "direct" else "relayed")
        val u = l.takeFor(DeviceHealth.READER_BEAT)
        assertEquals(80L, u.dropped)                 // 100 new: 64 kept by the log, 20 listed
        assertEquals(129L, u.changes.last().atMs)
        assertTrue(l.peek().size <= DeviceHealth.CONN_RETAIN)
    }

    @Test
    fun b436_the_networks_say_yes_or_no_and_never_a_name() {
        val wifi = DeviceHealth.Net(vpn = false, wifi = true, mobile = false)
        val cell = DeviceHealth.Net(vpn = false, wifi = false, mobile = true)
        assertEquals(DeviceHealth.NetFacts(false, "none", false), DeviceHealth.netFacts(listOf(wifi)))
        assertEquals(DeviceHealth.NetFacts(false, "none", true), DeviceHealth.netFacts(listOf(wifi, cell)))
        // a VPN rides on wifi (its own capabilities say wifi too): not a second network
        val tsVpn = DeviceHealth.Net(vpn = true, wifi = true, mobile = false, cgnat = true)
        val otherVpn = DeviceHealth.Net(vpn = true, wifi = true, mobile = false, cgnat = false)
        assertEquals(DeviceHealth.NetFacts(true, "tailscale_app", false), DeviceHealth.netFacts(listOf(wifi, tsVpn)))
        assertEquals(DeviceHealth.NetFacts(true, "other", false), DeviceHealth.netFacts(listOf(wifi, otherVpn)))
        assertEquals("other", DeviceHealth.netFacts(listOf(wifi, tsVpn, otherVpn)).otherVpnIs)
        assertTrue(DeviceHealth.isCgnat(byteArrayOf(100, 100, 1, 2)))
        assertTrue(DeviceHealth.isCgnat(byteArrayOf(100, 127, 0, 1)))
        assertFalse(DeviceHealth.isCgnat(byteArrayOf(100, 63, 0, 1)))
        assertFalse(DeviceHealth.isCgnat(byteArrayOf(100, -128, 0, 1)))
        assertFalse(DeviceHealth.isCgnat(byteArrayOf(10, 8, 0, 1)))
        assertFalse(DeviceHealth.isCgnat(ByteArray(16))); assertFalse(DeviceHealth.isCgnat(null))
    }

    @Test
    fun b436_wiring_the_beat_the_game_and_the_movie_read_their_own() {
        assertTrue(health.contains("block(DeviceHealth.READER_BEAT)"))
        assertTrue(health.contains("fun blockForReport(reader: String = DeviceHealth.READER_GAME)"))
        assertTrue(health.contains("fun block(reader: String = DeviceHealth.READER_MOVIE)"))
        assertTrue(health.contains("DeviceHealth.connLog.take(reader)"))
        assertTrue("the live reading noted before the take", health.indexOf("try { connNote() }") < health.indexOf("val said = ConnWord.now"))
        assertFalse("the gathered block keeps no connection of its own", health.contains("o.put(\"connection\", c)"))
    }

    // ---- B437 ----------------------------------------------------------------------------------------------------

    @Test
    fun b437_told_it_moved_nothing_is_sent_but_its_report() {
        assertTrue(SwitchQuiet.silences(true, "moved"))
        assertFalse(SwitchQuiet.silences(true, "ended"))   // B431's acknowledgement stays
        assertFalse(SwitchQuiet.silences(false, "moved"))
        for (c in SwitchQuiet.Call.values()) {
            assertTrue(SwitchQuiet.mayCall(false, c))
            assertEquals(c == SwitchQuiet.Call.REPORT, SwitchQuiet.mayCall(true, c))
        }
        assertTrue(BuildIdentity.DEBUG_PROPERTIES.contains(SwitchQuiet.PROPERTY))
    }

    @Test
    fun b437_a_quiet_monitor_sends_no_stall_no_end_and_no_bye() {
        val m = StallMonitor(150L)
        val stalled = StallInputs(outputAgeMs = 400L, renderedFrames = 10L, inGate = false, released = true)
        assertTrue(m.tick(0L, stalled) != null)
        m.quiet = true
        m.requestBye()
        for (t in 1L..20L) assertNull(m.tick(t * 50L, stalled))
        assertNull(m.tick(2_000L, stalled.copy(outputAgeMs = 5L)))
        assertEquals(1L, m.stallsSent); assertEquals(0L, m.endsSent); assertEquals(0L, m.byesSent)
    }

    @Test
    fun b437_wiring_the_flag_is_set_at_the_close_and_read_by_each_sender() {
        val close = stream.substring(stream.indexOf("private fun closeOnNotice("))
        assertTrue(close.indexOf("movedQuiet = true") in 1 until close.indexOf("runOnUiThread"))
        assertTrue(close.indexOf("stallMonitor?.quiet = true") < close.indexOf("runOnUiThread"))
        assertTrue(stream.contains("if (SwitchQuiet.mayCall(movedQuiet, SwitchQuiet.Call.STOP)) httpPost("))
        assertTrue(stream.contains("!SwitchQuiet.mayCall(movedQuiet, SwitchQuiet.Call.HEARTBEAT)"))
        assertTrue(stream.contains("!SwitchQuiet.mayCall(movedQuiet, SwitchQuiet.Call.READY)"))
    }
}

/** Queue DP, B434 (the movie's start stages, `debug.privyhub.movie_report`) and B435 (the beat's processor share by
 *  thread and the stream's threads left on the menu, `debug.privyhub.device_health`). */
class B434B435StartStagesThreadsTest {
    private val stream = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
    private val decoder = File("src/main/java/streaming/AvcLowLatencyDecoder.kt").readText()
    private val report = File("src/main/java/streaming/MovieReportAndroid.kt").readText()
    private val main = File("src/main/java/MainActivity.kt").readText()
    private val index = File("src/main/java/streaming/MovieIndex.kt").readText()

    @Test
    fun b434_the_stages_to_the_first_picture() {
        val s = MovieStart(1_000L)
        s.open(1_010L, 0L, false)                                   // the head
        s.open(5_300L, 1_079_639_648L, false)                       // the index's place, from the hub
        s.open(5_310L, 1_079_640_408L, true)                        // the kept index
        s.open(5_600L, 48L, false); s.open(5_900L, 2_308_006L, false)
        s.tracks(6_100L); s.tracks(9_000L)
        s.decoderMade(6_400L, 480L); s.decoderMade(9_000L, 1L)
        s.picture(7_618L); s.picture(9_000L)
        s.open(8_000L, 5L, false)                                   // after the picture: not a start's read
        assertEquals(listOf(MovieStart.Open(10, "head", false), MovieStart.Open(4_300, "far", false),
            MovieStart.Open(4_310, "far", true), MovieStart.Open(4_600, "head", false), MovieStart.Open(4_900, "mid", false)),
            s.opensList())
        val t = s.terms().toMap()
        assertEquals(5_100L, t["tracks_ms"]); assertEquals(5_400L, t["decoder_ms"]); assertEquals(480L, t["decoder_init_ms"])
        assertEquals(6_618L, t["picture_ms"])
        val fresh = MovieStart(0L).terms().toMap()
        assertEquals(-1L, fresh["tracks_ms"]); assertEquals(-1L, fresh["picture_ms"])
        val many = MovieStart(0L); repeat(30) { many.open(it.toLong(), 0L, false) }
        assertEquals(MovieStart.MAX_OPENS, many.opensList().size)
    }

    @Test
    fun b434_wiring_reads_memory_and_network_the_decoder_and_the_body() {
        assertTrue(index.contains("try { onHit?.invoke(dataSpec.position) } catch (_: Throwable) {}"))
        assertTrue(report.contains("MovieIndex.onHit = { pos -> start.open(System.currentTimeMillis(), pos, true) }"))
        assertTrue(report.contains("MovieIndex.onHit = null"))
        assertTrue(report.contains("if (isNetwork) start.open(System.currentTimeMillis(), dataSpec.position, false)"))
        assertTrue(report.contains("start.decoderMade(System.currentTimeMillis(), initializationDurationMs)"))
        assertTrue(report.contains("body.optJSONObject(\"record\")?.put(\"start\", startJson())"))
        assertTrue(main.contains("exoPlayer.addAnalyticsListener(it.analytics)"))
    }

    @Test
    fun b435_a_thread_line_its_name_and_its_ticks() {
        val line = "4242 (PrivyHub-Native) S 1 2 3 4 5 6 7 8 9 10 120 35 0 0 20 0 30 0"
        assertEquals("PrivyHub-Native" to 155L, DeviceHealth.parseTaskStat(line))
        assertEquals("a) b" to 3L, DeviceHealth.parseTaskStat("7 (a) b) R 1 2 3 4 5 6 7 8 9 10 1 2 0"))
        assertNull(DeviceHealth.parseTaskStat("7 (x) R 1 2"))
        assertNull(DeviceHealth.parseTaskStat(null)); assertNull(DeviceHealth.parseTaskStat("no stat"))
        assertEquals("privyhub_native", DeviceHealth.threadGroup("PrivyHub-Native"))
        assertEquals("pool_n_thread_n", DeviceHealth.threadGroup("pool-12-thread-3"))
        assertEquals("com_safeiot_pri", DeviceHealth.threadGroup("com.safeiot.pri"))
        assertEquals("other", DeviceHealth.threadGroup("!!!"))
        assertFalse(DeviceHealth.threadGroup("0123456789abcdef0123").any { it.isDigit() })
    }

    @Test
    fun b435_the_share_by_thread_over_the_window() {
        val c = DeviceHealth.ThreadCpu(hz = 100L)
        assertTrue(c.take(mapOf(1 to ("main" to 100L), 2 to ("pool-1-thread-1" to 0L)), 0L).isEmpty())
        val top = c.take(mapOf(1 to ("main" to 160L), 2 to ("pool-1-thread-1" to 300L), 3 to ("pool-1-thread-2" to 9L),
            4 to ("new" to 50L)), 60_000L)
        // 300 ticks = 3 s in 60 s = 5% of one core; 60 ticks = 1%; a thread new since the last look is not counted
        assertEquals(listOf("pool_n_thread_n" to 5.0, "main" to 1.0), top)
        val many = DeviceHealth.ThreadCpu()
        val a = (1..9).associateWith { "t$it" to 0L }
        many.take(a, 0L)
        assertEquals(DeviceHealth.THREADS_TOP, many.take((1..9).associateWith { ("abcdefghi"[it - 1]).toString() to it * 10L }, 1_000L).size)
    }

    @Test
    fun b435_every_thread_the_stream_screen_starts_is_counted_when_left() {
        val names = Regex("name *= *\"(PrivyHub-[A-Za-z-]+)\"").findAll(stream + decoder).map { it.groupValues[1] }.toSet()
        assertTrue(names.size >= 10)
        for (n in names) assertTrue(n, DeviceHealth.isStreamThread(n.take(15)))   // the kernel keeps 15 characters
        assertFalse(DeviceHealth.isStreamThread("PrivyHub-Health"))
        assertFalse(DeviceHealth.isStreamThread("PrivyHub-MovieR"))
        assertFalse(DeviceHealth.isStreamThread("com.safeiot.pri"))
    }
}

/** Queue DP, B434: the read ahead keeps from a little before the index's place, so the player's first read of the
 *  index (760 bytes before the place on 12-08) is served from memory too (`debug.privyhub.movie_move`). */
class B434IndexLeadTest {
    @Test
    fun b434_the_players_first_index_read_is_inside_the_kept_copy() {
        val place = 1_079_640_408L
        val from = MovieIndex.keepFrom(place)
        assertEquals(place - MovieIndex.LEAD_BYTES, from)
        assertTrue(1_079_639_648L >= from)                          // the read the 12-08 rows show
        assertEquals(MovieIndex.MIN_FAR_BYTES, MovieIndex.keepFrom(MovieIndex.MIN_FAR_BYTES + 10L))
        MovieIndex.clear()
        MovieIndex.put("/m.mp4", from, ByteArray((1_087_924_380L - from).toInt()))
        assertTrue(MovieIndex.find("/m.mp4", 1_079_639_648L, -1L) != null)
        assertTrue(MovieIndex.find("/m.mp4", place, -1L) != null)
        assertNull(MovieIndex.find("/m.mp4", from - 1L, -1L))
        MovieIndex.clear()
    }
}
