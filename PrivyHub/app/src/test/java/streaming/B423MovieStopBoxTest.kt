package com.safeiot.privyhub.streaming

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Queue DJ, B423: a movie's Move to lives inside its STOP box, as a game's lives inside its END box (under
 * `debug.privyhub.movie_move`). Pure rules and the source's wiring; what a device's box looks like, where its focus
 * really lands and what a press does on the screen are the devices' to show. Names made up.
 */
class B423MovieStopBoxTest {
    private val tv = Cast.Target("dev-tv", "Living room", Cast.TV)
    private val tab = Cast.Target("dev-tab", "Tablet", "handheld")
    private val phone = Cast.Target("dev-phone", "Phone", "handheld")
    private val main by lazy { File("src/main/java/MainActivity.kt").readText() }

    // ---- the box by state -----------------------------------------------------------------------------------------

    @Test fun a_target_opens_the_box() {
        assertEquals(MovieStopBox.StopPress.OPEN_BOX, MovieStopBox.onStop(true, true, true, listOf(tv)))
        assertEquals(MovieStopBox.StopPress.OPEN_BOX, MovieStopBox.onStop(true, true, true, listOf(tv, tab)))
    }

    @Test fun no_target_stops_at_once_no_box() {
        assertEquals(MovieStopBox.StopPress.STOP_NOW, MovieStopBox.onStop(true, true, true, emptyList()))
        assertNull(MovieStopBox.buttons(emptyList()))
        // the hub not offering movie moves: no box either
        assertEquals(MovieStopBox.StopPress.STOP_NOW, MovieStopBox.onStop(true, false, true, listOf(tv)))
    }

    @Test fun no_movie_here_or_property_off_stop_as_before() {
        assertEquals(MovieStopBox.StopPress.AS_BEFORE, MovieStopBox.onStop(true, true, false, listOf(tv)))
        assertEquals(MovieStopBox.StopPress.AS_BEFORE, MovieStopBox.onStop(false, true, true, listOf(tv)))
    }

    // ---- its buttons, their order, the first focus by class ---------------------------------------------------------

    @Test fun the_buttons_left_to_right_and_the_games_words_for_one_tv() {
        val b = MovieStopBox.buttons(listOf(tv))!!
        assertEquals(listOf(MovieStopBox.Place.NEUTRAL, MovieStopBox.Place.NEGATIVE, MovieStopBox.Place.POSITIVE),
            b.map { it.place })
        assertEquals(listOf("Move to TV", "Cancel", "Stop"), b.map { it.label })   // DI's note: "TV", as the game
    }

    @Test fun one_other_device_by_name_several_one_button() {
        assertEquals("Move to Tablet", MovieStopBox.buttons(listOf(tab))!![0].label)
        assertEquals("Move to…", MovieStopBox.buttons(listOf(tv, tab, phone))!![0].label)
        assertEquals(3, MovieStopBox.buttons(listOf(tv, tab, phone))!!.size)          // one Move to, as the game
    }

    @Test fun the_same_places_as_the_games_end_box() {
        val movie = MovieStopBox.buttons(listOf(tv))!!
        val game = MovieStopBox.gameButtons(listOf(tv))
        assertEquals(game.map { it.place }, movie.map { it.place })
        assertEquals(game[0].label, movie[0].label)                                      // Move to: the same words
    }

    @Test fun the_tvs_focus_starts_on_stop_touch_sets_none() {
        assertEquals(MovieStopBox.Place.POSITIVE, MovieStopBox.firstFocus(isTv = true))
        assertEquals("Stop", MovieStopBox.buttons(listOf(tv))!!.first { it.place == MovieStopBox.Place.POSITIVE }.label)
        assertNull(MovieStopBox.firstFocus(isTv = false))
        assertTrue(main.contains("dialog.getButton(AlertDialog.BUTTON_POSITIVE)?.requestFocus()"))
    }

    // ---- each button's request ------------------------------------------------------------------------------------

    @Test fun each_buttons_request() {
        assertEquals(MovieStopBox.Press.StopNow, MovieStopBox.press(MovieStopBox.Place.POSITIVE, listOf(tv)))
        assertEquals(MovieStopBox.Press.Cancel, MovieStopBox.press(MovieStopBox.Place.NEGATIVE, listOf(tv)))
        assertEquals(MovieStopBox.Press.MoveTo(tv), MovieStopBox.press(MovieStopBox.Place.NEUTRAL, listOf(tv)))
        assertEquals(MovieStopBox.Press.Choose(listOf(tv, tab)),
            MovieStopBox.press(MovieStopBox.Place.NEUTRAL, listOf(tv, tab)))
        assertEquals(MovieStopBox.Press.Cancel, MovieStopBox.press(MovieStopBox.Place.NEUTRAL, emptyList()))
        // wired: Stop stops, Move to is today's movie move, several go through the game's own chooser
        assertTrue(main.contains(".setPositiveButton(label(MovieStopPlace.POSITIVE)) { _, _ -> stopPlaybackAndRemoteSource() }"))
        assertTrue(main.contains("is com.safeiot.privyhub.streaming.MovieStopBox.Press.MoveTo -> movieMoveSend(p.target.id, \"move\")"))
        assertTrue(main.contains("castChooseThen(p.targets) { movieMoveSend(it.id, \"move\") }"))
    }

    // ---- the box closing by itself; a target leaving ----------------------------------------------------------------

    @Test fun the_box_closes_by_itself() {
        assertTrue(MovieStopBox.closesOn(movieStillHere = false))
        assertFalse(MovieStopBox.closesOn(movieStillHere = true))
        // the movie's end here and a Switch here elsewhere both end the beat (movieMoveEndBeat → the targets' stop)
        val stop = main.substringAfter("private fun movieMoveTargetsStop()").substringBefore("\n    }")
        assertTrue(stop.contains("movieStopBoxClose()"))
        assertTrue(main.contains("if (!movieMoveBeating || player == null) { movieStopBoxClose(); return }"))
    }

    @Test fun a_leaving_target_loses_its_button_at_the_next_read() {
        assertEquals(1_000L, MovieStopBox.lookMs(boxOpen = true))
        assertEquals(MovieStopControls.TARGETS_LOOK_MS, MovieStopBox.lookMs(boxOpen = false))
        assertNull(MovieStopBox.moveLabelAfter(emptyList()))
        assertEquals("Move to Tablet", MovieStopBox.moveLabelAfter(listOf(tab)))
        assertEquals("Move to TV", MovieStopBox.moveLabelAfter(listOf(tv)))
    }

    // ---- the top row on the TV with a movie playing; DI's rules kept ------------------------------------------------

    @Test fun the_top_row_holds_its_four_buttons_only() {
        assertFalse(main.contains("movieMoveButtonView"))                   // the button beside STOP is gone
        assertFalse(main.contains("bar.indexOfChild(stopButton) + 1"))       // nothing added beside STOP
        val xml = File("src/main/res/layout/activity_main.xml").readText()
        val top = xml.substringAfter("@+id/top_control_bar").substringBefore("</LinearLayout>")
        assertEquals(listOf("button_back", "breadcrumb_text", "button_refresh", "button_settings", "button_stop"),
            Regex("@\\+id/(\\w+)").findAll(top).map { it.groupValues[1] }.toList())
    }

    @Test fun queue_di_kept() {
        assertTrue(PlayingLines.stopStopsMovie(true, true))                   // never the game's End Game box
        assertFalse(PlayingLines.titleTapIsGames(true, true, true))
        assertTrue(main.contains("movieStopPressed()"))
        assertTrue(main.contains("private fun movieMovePlayOn(node: SourceNode)"))   // Play on by the long press
    }

    @Test fun the_games_end_box_unchanged() {
        val end = main.substringAfter("private fun showGameEndDialogWith(").substringBefore("private fun isIdempotent")
        assertTrue(end.contains("\"End Game\""))
        assertTrue(end.contains("\"Save a state before ending?\""))
        assertTrue(end.contains("\"Save\""))
        assertTrue(end.contains("\"Don't Save\""))
        assertTrue(end.contains("Cast.moveToLabel(castTargets)"))
        assertTrue(end.contains("builder.setNeutralButton(castMoveLabel)"))
        assertEquals(listOf("Move to TV", "Don't Save", "Save"), MovieStopBox.gameButtons(listOf(tv)).map { it.label })
    }
}
