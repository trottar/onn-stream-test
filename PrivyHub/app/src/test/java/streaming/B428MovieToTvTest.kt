package com.safeiot.privyhub.streaming

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test

/**
 * Queue DL, B428 (under `debug.privyhub.movie_move`): a movie moved to a second device says how far its start has got
 * on its beat, a late picture after the hub's give-back stops itself, and a movie's index is read once and kept (and
 * read ahead on the menu). Pure rules and the source's wiring; the milliseconds and the screens are the devices' to
 * show. Names and sizes made up, the index's place and length from the movie of record (no name, no path).
 */
class B428MovieToTvTest {
    private val main by lazy { File("src/main/java/MainActivity.kt").readText() }

    @Before fun fresh() = MovieIndex.clear()

    // ---- part one: the start words ----------------------------------------------------------------------------------

    @Test fun the_start_words_in_order() {
        assertEquals("opened", MovieMove.startWord(false, false, false, 0L))
        assertEquals("reading", MovieMove.startWord(false, false, false, 1_310_720L))
        assertEquals("buffering", MovieMove.startWord(false, false, true, 9_594_692L))
        assertEquals("picture", MovieMove.startWord(true, false, true, 11_432_174L))
        assertEquals("failed", MovieMove.startWord(true, true, true, 0L))
    }

    @Test fun the_beat_carries_them_only_while_starting() {
        val plain = MovieMove.beatCall("src-1", "0123456789ab", 81_000L, "playing")
        assertEquals("src=src-1&movie=0123456789ab&pos=81000&state=playing", plain.form)   // today's beat, byte for byte
        val starting = MovieMove.beatCall("src-1", "0123456789ab", 81_000L, "playing",
            MovieMove.Start("req0000000a1", "reading", 1_310_720L))
        assertEquals(plain.form + "&req=req0000000a1&start=reading&read=1310720", starting.form)
        assertEquals(MovieMove.BEAT_PATH, starting.path)
    }

    @Test fun the_started_call_says_it_stops_itself() {
        assertEquals("request=r1&answer=started&gb=1", MovieMove.startedCall("r1", true).form)
        assertEquals("request=r1&answer=failed&gb=1", MovieMove.startedCall("r1", false).form)
    }

    @Test fun a_given_back_answer_stops_the_late_picture_in_its_words() {
        // the started call's answer: {"given_back": true, "text": …, "notice": {"kind": "given_back", "text": …}}
        assertEquals("Given back to Tablet", MovieMove.givenBack(true, "given_back", "Given back to Tablet", "x"))
        assertEquals("Given back to Tablet", MovieMove.givenBack(false, "given_back", "Given back to Tablet", ""))
        assertEquals("Given back to Tablet", MovieMove.givenBack(true, null, null, "Given back to Tablet"))
        assertNull(MovieMove.givenBack(false, null, null, ""))                    // {"state": "done"}: play on
        assertNull(MovieMove.givenBack(false, null, null, ""))                    // an older hub's {"state": "failed"}
        assertNull(MovieMove.givenBackFrom(null))
        assertTrue(MovieMove.stopsOnBeat(MovieMove.Notice("given_back", "Given back to Tablet", "r1", false, "", -1L)))
        assertTrue(MovieMove.stopsOnBeat(MovieMove.Notice("moved", "Moved to TV", "r1", false, "", -1L)))
        assertFalse(MovieMove.stopsOnBeat(MovieMove.Notice("move_failed", "x", "r1", true, "src-1", 5L)))
    }

    @Test fun a_waiting_request_answers_only_for_its_own_start() {
        assertTrue(MovieMove.awaitingHolds("src-1", 1_000L, "src-1", 8_851L))
        assertFalse(MovieMove.awaitingHolds("src-1", 1_000L, "src-2", 2_000L))          // another movie opened by hand
        assertFalse(MovieMove.awaitingHolds("src-1", 1_000L, "src-1", 1_000L + MovieMove.AWAIT_MS + 1))
        assertFalse(MovieMove.awaitingHolds("", 1_000L, "", 1_500L))
    }

    @Test fun the_app_wires_the_words_the_stop_and_the_guard() {
        assertTrue(main.contains("movieMoveSayPicture = req   // B428"))
        assertTrue(main.contains("MovieMove.beatCall(src, movie, pos, state, start)"))
        assertTrue(main.contains("MovieMove.givenBackFrom("))
        assertTrue(main.contains("if (movieMoveBeating) movieMoveStopHere(back)"))
        assertTrue(main.contains("MovieMove.awaitingHolds(movieMoveAwaitingSrc"))
        val stop = main.substringAfter("private fun movieMoveStopHere(text: String) {").substringBefore("releasePlayer()")
        assertTrue(stop.contains("movieMoveAwaiting = null"))
    }

    // ---- part two: the index kept ------------------------------------------------------------------------------------

    private val fileLength = 1_087_924_380L
    private val indexAt = 1_079_640_408L

    /** The head of record: `ftyp` (32 bytes), then `mdat` with a 64-bit size (its samples from byte 48). */
    private fun head(mdatSize: Long = indexAt - 32, extra: ByteArray = ByteArray(0)): ByteArray {
        val b = java.nio.ByteBuffer.allocate(64)
        b.putInt(32); b.put("ftyp".toByteArray()); b.put(ByteArray(24))
        b.put(extra)
        b.putInt(1); b.put("mdat".toByteArray()); b.putLong(mdatSize)
        return b.array()
    }

    @Test fun the_heads_atoms_say_where_the_index_begins() {
        assertEquals(indexAt, MovieIndex.indexPlace(head(), fileLength))
        val free = java.nio.ByteBuffer.allocate(8).putInt(8).put("free".toByteArray()).array()
        assertEquals(indexAt + 8, MovieIndex.indexPlace(head(extra = free), fileLength))
    }

    @Test fun no_read_ahead_when_the_head_does_not_say_so() {
        val front = java.nio.ByteBuffer.allocate(64).putInt(32).put("ftyp".toByteArray()).put(ByteArray(24))
            .putInt(4000).put("moov".toByteArray()).array()
        assertNull(MovieIndex.indexPlace(front, fileLength))                       // the index at the front
        assertNull(MovieIndex.indexPlace(head(mdatSize = 1_000_000L), fileLength))  // a small mdat: no far index
        assertNull(MovieIndex.indexPlace(head(mdatSize = fileLength - 32 - 40 * 1024 * 1024), fileLength))   // 40 MB: too big
        assertNull(MovieIndex.indexPlace(head().copyOf(40), fileLength))            // a short head
        assertNull(MovieIndex.indexPlace(head(), -1L))                              // its length unknown
    }

    @Test fun the_files_length_from_the_ranged_answer() {
        assertEquals(fileLength, MovieIndex.lengthFrom("bytes 0-63/1087924380"))
        assertEquals(-1L, MovieIndex.lengthFrom("bytes 0-63/*"))
        assertEquals(-1L, MovieIndex.lengthFrom(null))
    }

    @Test fun a_file_is_one_key_whichever_host_or_token() {
        val k = MovieIndex.key("http://own-loopback:9999/vod/a/b.mp4?token=x")
        assertEquals("/vod/a/b.mp4", k)
        assertEquals(k, MovieIndex.key("http://hub.example:9999/vod/a/b.mp4"))
    }

    @Test fun kept_far_reads_only() {
        assertTrue(MovieIndex.keeps(indexAt, fileLength - indexAt))                 // the index of record: 8.3 MB
        assertFalse(MovieIndex.keeps(48L, fileLength - 48))                         // the samples from the front
        assertFalse(MovieIndex.keeps(5_796_904L, fileLength - 5_796_904L))          // a place
        assertFalse(MovieIndex.keeps(indexAt, MovieIndex.MAX_BYTES + 1))
    }

    @Test fun a_kept_index_answers_reads_inside_it_and_only_those() {
        val bytes = ByteArray(8_283_972)
        MovieIndex.put("/vod/a/b.mp4", indexAt, bytes)
        assertNotNull(MovieIndex.find("/vod/a/b.mp4", indexAt, -1L))
        assertNotNull(MovieIndex.find("/vod/a/b.mp4", indexAt + 4096, 1024L))
        assertNull(MovieIndex.find("/vod/a/b.mp4", indexAt - 760, -1L))     // the read 760 bytes before it: the file
        assertNull(MovieIndex.find("/vod/a/b.mp4", 48L, -1L))
        assertNull(MovieIndex.find("/vod/a/c.mp4", indexAt, -1L))                // another movie
        assertNull(MovieIndex.find("/vod/a/b.mp4", fileLength - 10, 20L))       // past its end
        MovieIndex.put("/vod/a/c.mp4", indexAt, bytes)                           // one movie kept: the newest
        assertNull(MovieIndex.find("/vod/a/b.mp4", indexAt, -1L))
    }

    @Test fun the_app_keeps_and_reads_ahead_only_for_movies_offered() {
        assertTrue(main.contains("if (!isLive && movieMoveOffered) com.safeiot.privyhub.streaming.MovieIndex.Factory(movieReads)"))
        val ahead = main.substringAfter("private fun movieMoveReadIndexAhead(").substringBefore("private fun movieMoveFindByHash(")
        assertTrue(ahead.contains("if (player != null || !movieMoveOffered) return"))   // never while playing here
        assertTrue(ahead.contains("it.switchHere"))
        assertTrue(main.contains("movieMoveReadIndexAhead(list)   // B428"))
        val src = File("src/main/java/streaming/MovieIndex.kt").readText()
        assertFalse(src.contains("ExoPlayer"))                 // no player, no decoder ahead
        assertFalse(src.contains("MediaCodec"))
    }
}
