package com.safeiot.privyhub.streaming

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Queue DM, B429 (under `debug.privyhub.movie_move`): the NOW PLAYING card only on the device that is playing, the
 * row's menu (a game: Switch here, Save, Load, End, Cancel; a movie: Switch here, Restart, Stop, Cancel), and Move to
 * gone from the END box and the STOP box. Pure rules and the source's wiring; what a screen shows, the TV's focus as
 * drawn and the times, only the devices show. Device names made up.
 */
class B429RowMenuTest {
    private val src = File("src/main/java/MainActivity.kt").readText()
    private val G = PlayingLines.KIND_GAME
    private val MV = PlayingLines.KIND_MOVIE
    private val gameRow = PlayingLines.Line(G, "Tablet", "", true)
    private val movieRow = PlayingLines.Line(MV, "TV", "dev-tv", true)

    private fun body(fn: String): String {
        val at = src.indexOf("private fun $fn(")
        assertTrue("no $fn", at >= 0)
        val next = src.indexOf("\n    private fun ", at + 10)
        return src.substring(at, if (next < 0) src.length else next)
    }

    // ---- the card, by state ----------------------------------------------------------------------------------

    private fun card(movieHere: Boolean, gameActive: Boolean, ownedHere: Boolean?, movingAway: String? = null,
                     offered: Boolean = true, switchOn: Boolean = true) =
        RowMenu.card(movieHere, RowMenu.gameCardShown(offered, gameActive, switchOn, ownedHere, movingAway))

    @Test fun the_card_by_state_for_a_game_and_a_movie() {
        assertEquals(RowMenu.Card.GAME, card(false, true, true))                    // the game playing here
        assertEquals(RowMenu.Card.NONE, card(false, true, true, movingAway = "TV")) // moved away a moment ago
        assertEquals(RowMenu.Card.NONE, card(false, true, false))                   // moved away / elsewhere
        assertEquals(RowMenu.Card.NONE, card(false, false, null))                   // nothing playing
        assertEquals(RowMenu.Card.GAME, card(false, true, true))                    // a game here, a movie elsewhere
        assertEquals(RowMenu.Card.MOVIE, card(true, true, false))                   // a movie here, a game elsewhere
        assertEquals(RowMenu.Card.NONE, card(false, true, false))                   // two things elsewhere: rows only
        assertEquals(RowMenu.Card.MOVIE, card(true, false, null))                   // a movie here alone
    }

    @Test fun property_off_or_no_switch_the_card_as_before() {
        assertEquals(RowMenu.Card.GAME, card(false, true, false, offered = false))
        assertEquals(RowMenu.Card.GAME, card(false, true, false, switchOn = false))
        assertEquals(RowMenu.Card.GAME, card(false, true, null))                    // the hub's owner word unknown
    }

    @Test fun the_card_is_the_whole_bar_save_load_end_and_the_box_go_with_it() {
        val show = body("showGameSessionBannerUi")
        val guard = show.indexOf("if (!rowMenuGameCardShown())")
        assertTrue(guard in 0 until show.indexOf("showNowPlaying()"))
        val leaves = body("rowMenuCardLeaves")
        assertTrue(leaves.contains("hideNowPlaying()"))   // the bar holds the box, SAVE, LOAD and END
        assertTrue(src.contains("gameSaveButton\n        )") || src.contains("nowPlayingBar.addView(\n            gameSaveButton"))
    }

    @Test fun the_card_gone_within_one_poll_of_a_move_away() {
        val redraw = body("playingLinesRedraw")
        assertTrue(redraw.contains("val want = rowMenuGameCardShown()"))
        assertTrue(redraw.contains("if (!want && nowPlayingBar.visibility == View.VISIBLE) rowMenuCardLeaves()"))
        // the poll's game read ends in showGameSessionBanner -> updateNowPlayingUi -> showGameSessionBannerUi (guarded)
        assertTrue(body("updateNowPlayingUi").contains("showGameSessionBannerUi()"))
    }

    @Test fun the_tv_focus_goes_to_the_row_when_the_card_leaves() {
        assertTrue(body("rowMenuCardLeaves").contains("if (nowPlayingBar.hasFocus()) rowMenuFocusToRow = true"))
        assertTrue(body("playingLinesRedraw").contains("host.getChildAt(0)?.takeIf { it.isFocusable }?.requestFocus()"))
    }

    // ---- the row's menu ----------------------------------------------------------------------------------------

    @Test fun the_menus_buttons_by_kind_in_order() {
        assertEquals(listOf("Switch here", "Save", "Load", "End", "Cancel"), RowMenu.items(G, true).map { it.label })
        assertEquals(listOf("Switch here", "Restart", "Stop", "Cancel"), RowMenu.items(MV, true).map { it.label })
        assertEquals(listOf("Save", "Load", "End", "Cancel"), RowMenu.items(G, false).map { it.label })
        assertEquals(listOf("Restart", "Stop", "Cancel"), RowMenu.items(MV, false).map { it.label })
        assertEquals("The game on Tablet", RowMenu.title(gameRow))
        assertEquals("The movie on TV", RowMenu.title(movieRow))
    }

    @Test fun the_tv_focus_starts_on_switch_here() {
        val items = RowMenu.items(G, true).filter { it != RowMenu.Item.CANCEL }
        assertEquals(RowMenu.Item.SWITCH_HERE, items[RowMenu.firstFocus(items)])
        val show = body("rowMenuShow")
        assertTrue(show.contains("lv.setSelection(com.safeiot.privyhub.streaming.RowMenu.firstFocus(items))"))
        assertTrue(show.contains("setNegativeButton(com.safeiot.privyhub.streaming.RowMenu.Item.CANCEL.label, null)"))
    }

    @Test fun each_button_asks_its_own_request() {
        assertEquals(RowMenu.Action.GameSwitch, RowMenu.action(gameRow, RowMenu.Item.SWITCH_HERE))
        assertEquals(RowMenu.Action.GameSave, RowMenu.action(gameRow, RowMenu.Item.SAVE))
        assertEquals(RowMenu.Action.GameLoad, RowMenu.action(gameRow, RowMenu.Item.LOAD))
        assertEquals(RowMenu.Action.GameEnd, RowMenu.action(gameRow, RowMenu.Item.END))
        assertEquals(RowMenu.Action.MovieSwitch("dev-tv"), RowMenu.action(movieRow, RowMenu.Item.SWITCH_HERE))
        assertEquals(RowMenu.Action.MovieRemote("dev-tv", "restart"), RowMenu.action(movieRow, RowMenu.Item.RESTART))
        assertEquals(RowMenu.Action.MovieRemote("dev-tv", "stop"), RowMenu.action(movieRow, RowMenu.Item.STOP))
        assertEquals(RowMenu.Action.Close, RowMenu.action(movieRow, RowMenu.Item.CANCEL))
        val run = body("rowMenuDo")
        assertTrue(run.contains("GameSwitch -> castTapBar()"))                      // the row's old press
        assertTrue(run.contains("GameSave -> showGameSlotDialog(action = \"save-state\")"))
        assertTrue(run.contains("GameLoad -> showGameSlotDialog(action = \"load-state\")"))
        assertTrue(run.contains("GameEnd -> showGameEndDialog(fromRow = true)"))
        assertTrue(run.contains("MovieSwitch -> movieMoveSwitchHere(a.holder)"))
        assertEquals("holder=dev-tv&do=restart", RowMenu.remoteForm("dev-tv", "restart"))
    }

    @Test fun a_press_on_a_row_opens_its_menu_never_a_switch_at_once() {
        val press = body("playingLinesPress")
        assertTrue(press.indexOf("if (movieMoveOffered) { rowMenuShow(line); return }") in 0 until
            press.indexOf("PlayingLines.press(line)"))
        assertTrue(RowMenu.rowPressable(true, PlayingLines.Line(G, "Tablet", "", false)))
        assertFalse(RowMenu.rowPressable(false, PlayingLines.Line(G, "Tablet", "", false)))
    }

    @Test fun the_menu_closes_by_itself_when_its_thing_ends_or_moves() {
        assertTrue(RowMenu.stillThere(gameRow, listOf(gameRow, movieRow)))
        assertFalse(RowMenu.stillThere(gameRow, listOf(movieRow)))                             // the game ended
        assertFalse(RowMenu.stillThere(gameRow, listOf(PlayingLines.Line(G, "TV", "", true)))) // it moved to the TV
        assertFalse(RowMenu.stillThere(movieRow, emptyList()))
        assertTrue(body("playingLinesRedraw").contains("if (!com.safeiot.privyhub.streaming.RowMenu.stillThere(open, lines)) rowMenuClose()"))
    }

    @Test fun save_load_and_end_reach_the_playing_device() {
        assertEquals("&row=1", RowMenu.gameRowQuery(true, false))
        assertEquals("", RowMenu.gameRowQuery(true, true))      // the holder's own calls as before
        assertEquals("", RowMenu.gameRowQuery(true, null))
        assertEquals("", RowMenu.gameRowQuery(false, false))    // the property off: as before
        assertTrue(src.contains("\"?slot=\$slot\$replaceQuerySuffix\" +\n                                com.safeiot.privyhub.streaming.RowMenu.gameRowQuery(movieMoveOffered, castOwnedHere)"))
        assertTrue(src.contains("\"/plugins/games/stop\" +\n                                com.safeiot.privyhub.streaming.RowMenu.gameRowQuery(movieMoveOffered, castOwnedHere).replaceFirst(\"&\", \"?\")"))
        // the row's End is the real END box, not B346's refused words
        assertTrue(body("showGameEndDialog").contains("if (!(fromRow && movieMoveOffered) && Cast.showsSwitchHere("))
    }

    @Test fun a_refused_save_load_or_end_says_the_hubs_words_never_saved_or_ended() {
        assertEquals("This game is playing on Tablet.", RowMenu.refusedWords(true, false, "This game is playing on Tablet."))
        assertEquals("The hub said no. Nothing was changed.", RowMenu.refusedWords(true, false, ""))
        assertNull(RowMenu.refusedWords(true, true, "x"))
        assertNull(RowMenu.refusedWords(false, false, "x"))                 // the property off: as before
        assertTrue(body("requestGameStateAction").contains("RowMenu.refusedWords(movieMoveOffered, result.optBoolean(\"ok\", true),"))
        assertTrue(body("stopGameOnCompanion").contains("RowMenu.refusedWords(movieMoveOffered, json.optBoolean(\"ok\", true),"))
    }

    @Test fun a_movies_restart_and_stop_are_done_where_it_plays_and_move_nothing() {
        val restart = RowMenu.remoteOf("remote", "restart", "Restarted from Phone", "r1")!!
        assertEquals("restart", restart.what)
        assertEquals("remote:r1", restart.key)
        assertEquals("stop", RowMenu.remoteOf("remote", "stop", "", "r4")!!.what)
        assertNull(RowMenu.remoteOf("moved", "", "x", "r2"))
        assertNull(RowMenu.remoteOf("remote", "seek", "", "r3"))
        assertNull(RowMenu.remoteFrom(null))
        val on = body("rowMenuOnRemote")
        assertTrue(on.contains("DO_STOP -> stopPlaybackAndRemoteSource()"))       // as its own STOP
        assertTrue(on.contains("DO_RESTART -> restartCurrentVod()"))              // as its own RESTART: clears the place
        assertFalse(on.contains("movieMoveSend") || on.contains("movieMoveSwitchHere"))
        assertTrue(body("restartCurrentVod").contains("clearProgress("))
        assertTrue(body("movieMoveOnNotice").contains("if (n.kind == \"remote\") return"))
        assertEquals("&rm=1", RowMenu.pollSuffix(true))
        assertEquals("", RowMenu.pollSuffix(false))
    }

    // ---- Move to gone ------------------------------------------------------------------------------------------

    @Test fun the_end_box_has_no_move_to_on_each_class_and_its_two_buttons_as_before() {
        assertFalse(RowMenu.endBoxHasMoveTo(true))
        assertTrue(RowMenu.endBoxHasMoveTo(false))
        val end = body("showGameEndDialog")
        val gone = end.indexOf("if (!com.safeiot.privyhub.streaming.RowMenu.endBoxHasMoveTo(movieMoveOffered))")
        assertTrue(gone in 0 until end.indexOf("castReadAll(host)"))
        assertTrue(gone < end.indexOf("castWithTargets("))
        assertTrue(end.contains("showGameEndDialogWith(emptyList())"))
        // no targets: no Move to label on any class, the third place is Cancel
        for (cls in listOf(BuildIdentity.TV, Cast.HANDHELD)) assertNull(Cast.moveLabel(cls, emptyList()))
        val with = body("showGameEndDialogWith")
        assertTrue(with.contains("\"Don't Save\"") && with.contains("stopGameOnCompanion()"))
        assertTrue(with.contains("endAfterSave = true"))
    }

    @Test fun stop_on_a_playing_movie_is_one_press_no_box() {
        assertFalse(RowMenu.stopOpensBox(true, true))
        assertTrue(RowMenu.stopOpensBox(false, true))
        val stop = body("movieStopPressed")
        assertTrue(stop.indexOf("stopPlaybackAndRemoteSource(); return }") in 0 until stop.indexOf("MovieStopBox.onStop("))
    }

    @Test fun no_control_sends_a_move_from_the_playing_device_when_offered() {
        // the END box returns before any target read; the STOP box is never opened; the row menu never moves
        assertFalse(body("rowMenuDo").contains("castMove(") || body("rowMenuDo").contains("movieMoveSend("))
        assertFalse(body("rowMenuOnRemote").contains("movieMoveSend("))
    }

    // ---- queue DI's stale-state rules still hold ----------------------------------------------------------------

    @Test fun queue_di_stop_and_title_rules_hold() {
        assertTrue(PlayingLines.stopStopsMovie(true, true))
        assertFalse(PlayingLines.titleTapIsGames(true, true, true))
        assertTrue(src.contains("PlayingLines.stopStopsMovie(movieMovePropertyOn,"))
    }

    // ---- the layout: no empty block, the rows fit ---------------------------------------------------------------

    @Test fun the_layout_at_the_phone_tablet_and_tv_widths_no_empty_block() {
        val long = PlayingLines.words("A rather long device name here", true)
        for (widthDp in listOf(360, 411, 800, 960)) {   // the phone upright, the tablet, the TV box
            assertTrue(PlayingLines.rowLinesNeeded(long, PlayingLines.charsPerRow(widthDp, 0)) <= 3)
            // elsewhere: no card, so no picture box at all (B427's empty box was the bar's preview frame)
            assertEquals(RowMenu.Card.NONE, card(false, true, false))
        }
    }
}
