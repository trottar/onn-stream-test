package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Queue DI, the app's half of B417 (a movie moves exactly like a game), B418 (a game and a movie at once) and B419 (the
 * TV's top not crammed), under `debug.privyhub.movie_move`. Pure rules only: what a device's screen draws and where a
 * press lands on it is the devices' to show. Names made up.
 */
class B417B419PlayingLinesTest {
    private fun movie(name: String, holder: String, switchHere: Boolean = true) =
        MovieMove.Playing(name, "handheld", "aaaaaaaaaaaa", switchHere, "Playing on $name", holder)

    // ---- B417: each control by class and state; the press by what the line names --------------------------------

    @Test fun the_game_and_the_movie_say_the_same_words() {
        assertEquals("Playing on Phone · SWITCH HERE", PlayingLines.words("Phone", true))
        val lines = PlayingLines.lines(true, true, "Phone", true, listOf(movie("Tablet", "dev-tab")))
        assertEquals(listOf("Playing on Phone · SWITCH HERE", "Playing on Tablet · SWITCH HERE"), lines.map { it.text })
        assertEquals("Playing on another device", PlayingLines.words("", false))
    }

    @Test fun a_press_on_a_movies_line_asks_for_that_movie_never_the_games_switch() {
        val lines = PlayingLines.lines(true, true, "Phone", true, listOf(movie("TV", "dev-tv"), movie("Tablet", "dev-tab")))
        assertEquals(PlayingLines.Press.GameSwitch, PlayingLines.press(lines[0]))
        assertEquals(PlayingLines.Press.MovieSwitch("dev-tv"), PlayingLines.press(lines[1]))
        assertEquals(PlayingLines.Press.MovieSwitch("dev-tab"), PlayingLines.press(lines[2]))
        assertEquals("holder=dev-tab", PlayingLines.movieSwitchForm("dev-tab"))
        assertEquals("", PlayingLines.movieSwitchForm(""))     // a hub before queue DI: the newest, as before
    }

    @Test fun a_line_without_switch_here_does_nothing() {
        val l = PlayingLines.lines(true, false, null, true, listOf(movie("TV", "dev-tv", switchHere = false)))
        assertEquals(PlayingLines.Press.Nothing, PlayingLines.press(l.single()))
        assertEquals("Playing on TV", l.single().text)
    }

    @Test fun a_line_from_a_hub_before_queue_di_has_no_holder() {
        // the poll's `id` is read by MovieMove.playingFrom (org.json: not on the JVM test path, the device's to show)
        assertEquals("", MovieMove.Playing("TV", "tv", "aaaaaaaaaaaa", true, "Playing on TV").holder)
        assertEquals(PlayingLines.Press.MovieSwitch(""), PlayingLines.press(
            PlayingLines.lines(true, false, null, true, listOf(MovieMove.Playing("TV", "tv", "a", true, "t"))).single()))
    }

    @Test fun the_sittings_cause_stop_on_a_playing_movie_stops_it_whatever_the_games_state() {
        // a movie playing here, a game held active (stale, as at 06:32:24.7 and 06:32:36.9): STOP stops the movie
        assertTrue(PlayingLines.stopStopsMovie(propertyOn = true, moviePlayingHere = true))
        // nothing playing here: the game's End dialog, as before
        assertFalse(PlayingLines.stopStopsMovie(propertyOn = true, moviePlayingHere = false))
        // property 0: as before (the dialog whenever a game is held active)
        assertFalse(PlayingLines.stopStopsMovie(propertyOn = false, moviePlayingHere = true))
    }

    @Test fun the_playing_movies_title_is_never_the_games_switch() {
        assertFalse(PlayingLines.titleTapIsGames(propertyOn = true, gameActive = true, moviePlayingHere = true))
        assertTrue(PlayingLines.titleTapIsGames(propertyOn = true, gameActive = true, moviePlayingHere = false))
        assertTrue(PlayingLines.titleTapIsGames(propertyOn = false, gameActive = true, moviePlayingHere = true))
        assertFalse(PlayingLines.titleTapIsGames(propertyOn = true, gameActive = false, moviePlayingHere = false))
    }

    // ---- the leftover line ------------------------------------------------------------------------------------------

    @Test fun a_games_line_only_while_the_game_is_another_devices() {
        assertTrue(PlayingLines.gameElsewhere(true, true, false, null))
        assertFalse(PlayingLines.gameElsewhere(true, false, false, null))      // the game ended: no line
        assertFalse(PlayingLines.gameElsewhere(true, true, true, null))        // it is this device's
        assertFalse(PlayingLines.gameElsewhere(true, true, null, null))        // the hub has no owner
        assertFalse(PlayingLines.gameElsewhere(true, true, false, "TV"))       // moving away from here
        assertFalse(PlayingLines.gameElsewhere(false, true, false, null))      // no switch on the hub
    }

    @Test fun the_listener_keeps_running_while_a_movie_plays_when_offered() {
        assertFalse(PlayingLines.listenerTreatsAsPlaying(offered = true))
        assertTrue(PlayingLines.listenerTreatsAsPlaying(offered = false))     // as before: off its menu
        val l = Cast.MenuListener()
        l.onResume(); l.onStatus(true, true)
        assertTrue(l.running)
        l.onPlaying(PlayingLines.listenerTreatsAsPlaying(true))
        assertTrue(l.running)                                                  // the lines stay fresh
        l.onPlaying(PlayingLines.listenerTreatsAsPlaying(false))
        assertFalse(l.running)
    }

    @Test fun property_off_no_rows() {
        assertTrue(PlayingLines.lines(false, true, "Phone", true, listOf(movie("TV", "dev-tv"))).isEmpty())
        assertFalse(PlayingLines.rowsShown(emptyList(), false))
    }

    // ---- B418: a game and a movie at once, two movies ---------------------------------------------------------------

    @Test fun a_game_and_two_movies_three_rows_each_its_own() {
        val lines = PlayingLines.lines(true, true, "Phone", true, listOf(movie("TV", "dev-tv"), movie("Tablet", "dev-tab")))
        assertEquals(listOf("game", "movie", "movie"), lines.map { it.kind })
        assertEquals(3, lines.map { it.key }.toSet().size)
    }

    @Test fun a_device_playing_a_movie_still_shows_the_game() {
        // this device plays a movie (the hub leaves it out of `movies`), the game is on the phone
        val lines = PlayingLines.lines(true, true, "Phone", true, emptyList())
        assertEquals(listOf("Playing on Phone · SWITCH HERE"), lines.map { it.text })
    }

    // ---- B419: the layout at the TV's sizes -------------------------------------------------------------------------

    private val longName = "The big living room television by the window"

    @Test fun the_tv_at_1080p_and_720p_a_long_name_is_never_cut() {
        // the TV class reports 960 dp wide at both 1080p and 720p (density 2.0 and 1.33); a narrower case too
        for (widthDp in listOf(960, 640)) {
            val chars = PlayingLines.charsPerRow(widthDp, 0)
            val text = PlayingLines.words(longName, true)
            val rows = PlayingLines.rowLinesNeeded(text, chars)
            assertTrue("width $widthDp: $rows lines", rows in 1..2)
            // the row wraps (isSingleLine false), so every word of the name is drawn: no ellipsis is possible
            assertTrue(text.contains(longName))
        }
    }

    @Test fun two_lines_two_rows_one_focus_stop_each() {
        val lines = PlayingLines.lines(true, true, longName, true, listOf(movie("Tablet", "dev-tab")))
        assertEquals(2, lines.size)
        assertTrue(lines.all { it.switchHere })                               // each row focusable, one stop each
        assertTrue(PlayingLines.rowsShown(lines, fullscreen = false))
        assertFalse(PlayingLines.rowsShown(lines, fullscreen = true))
    }

    @Test fun the_tv_draws_the_row_not_the_label_over_the_small_picture() {
        assertFalse(PlayingLines.gameLabelOverPicture(isTv = true, rowsShown = true))
        assertFalse(PlayingLines.gameLabelOverPicture(isTv = false, rowsShown = true))  // B427 (queue DK): the handheld too
        assertTrue(PlayingLines.gameLabelOverPicture(isTv = true, rowsShown = false))
    }

    @Test fun the_phone_upright_the_old_one_line_bar_cut_two_movies_the_rows_do_not() {
        // the old bar: two movies joined by a line break in a single-line text: only the first ever showed
        val two = listOf(movie("Phone", "dev-phone"), movie("TV", "dev-tv"))
        assertEquals(2, MovieMove.barRows(two).joinToString("\n").lines().size)
        assertEquals(2, PlayingLines.lines(true, false, null, true, two).size)
        // a phone upright (about 400 dp): a long name wraps to at most three lines
        assertTrue(PlayingLines.rowLinesNeeded(PlayingLines.words(longName, true), PlayingLines.charsPerRow(400, 0)) <= 3)
    }

    @Test fun rows_lines_needed_counts_wraps() {
        assertEquals(1, PlayingLines.rowLinesNeeded("a b c", 10))
        assertEquals(2, PlayingLines.rowLinesNeeded("aaaa bbbb cccc", 9))
        assertEquals(3, PlayingLines.rowLinesNeeded("aaaaaaaaaaaaaaaaaaaaaaaaa", 10))
    }
}
