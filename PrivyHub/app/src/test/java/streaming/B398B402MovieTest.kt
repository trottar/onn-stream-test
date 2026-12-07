package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** Queue DG, the app's halves of B398 (a movie's id never in a URL), B400 (a Play on names its movie by hash) and
 *  B402 (a moved movie file opens at once at its place). Pure rules; made-up movie, source and hub. */
class B398B402MovieTest {
    private val src = "movies_file_a_made_up_movie_mkv_1a2b3c"
    private val path = "/Movies/A%20Made%20Up%20Movie%20(1999).mkv"
    private val hash = "bf195269988e"   // the hub's vod_log.opaque_id(path), worked out by the hub's own code

    @Test
    fun b398_every_movie_call_names_the_action_only_in_its_path() {
        val calls = listOf(
            MovieMove.beatCall(src, hash, 27_000L, "playing"),
            MovieMove.beatCall(src, hash, 0L, "ended"),
            MovieMove.moveCall("dev-tv", "move", src, hash, 61_000L),
            MovieMove.moveCall("dev-tv", "play", src, hash, 0L),
            MovieMove.startedCall("r1", true))
        for (c in calls) {
            assertFalse(c.path, c.path.contains("?"))
            for (n in listOf(src, hash, "Made", "1999", ".mkv", path)) assertFalse(c.path.contains(n))
            assertTrue(c.path.startsWith("/plugins/games/movie-"))
        }
        assertTrue(calls[0].form.contains("src=$src"))
        assertTrue(calls[0].form.contains("movie=$hash"))
    }

    @Test
    fun b400_play_on_sends_the_range_rows_hash() {
        assertEquals(hash, MovieMove.playOnHash("vod", path))
        assertEquals(hash, MovieMove.playOnHash("vod", path.removePrefix("/")))
        assertEquals(MovieReport.movieHash("http://hub:8000$path?token=x"), MovieMove.playOnHash("vod", path))
        assertEquals("", MovieMove.playOnHash("hls", "/live/1.m3u8"))
        assertEquals("", MovieMove.playOnHash(null, null))
    }

    @Test
    fun b402_the_hubs_answer_first_then_the_catalog_else_todays_order() {
        // (the answer's JSON is read by vodFileFrom → vodFile; org.json is not on the JVM tests' path)
        val answer = MovieMove.vodFile("vod", 8000, path)
        assertEquals(MovieMove.VodFile(8000, path), answer)
        val catalog = MovieMove.vodFile("vod", 8001, path.removePrefix("/"))
        assertEquals(MovieMove.VodFile(8001, path), catalog)
        assertEquals("http://hub:8000$path", MovieMove.openAtOnce("hub", answer, catalog))
        assertEquals("http://hub:8001$path", MovieMove.openAtOnce("hub", null, catalog))
        assertNull(MovieMove.openAtOnce("hub", null, null))            // the start call first, as before
        assertNull(MovieMove.openAtOnce("", answer, catalog))
        assertNull(MovieMove.vodFile("hls", 8000, path))
        assertNull(MovieMove.vodFile("vod", 0, path))
        assertNull(MovieMove.vodFile("vod", 70_000, path))
        assertNull(MovieMove.vodFile("vod", 8000, ""))
        assertNull(MovieMove.vodFile("vod", 8000, "http://elsewhere/x.mkv"))
        assertNull(MovieMove.vodFileFrom(null))
    }

    @Test
    fun b402_the_budget_adds_up_to_three_seconds() {
        assertEquals(MovieMove.BUDGET_MS, MovieMove.SWITCH_BUDGET_MS.sumOf { it.second })
        assertEquals(listOf("told", "start", "open_head_tail", "place_and_picture"),
            MovieMove.SWITCH_BUDGET_MS.map { it.first })
    }
}
