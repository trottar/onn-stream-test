package com.safeiot.privyhub.streaming

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Queue DN, B430 (under `debug.privyhub.movie_move`): the rows hold still. A row is identified by what it names and
 * changed only when the set of rows or a row's words change, in place; the focus and a press stay on their row; the
 * queue DM build's rebuild at every poll (the card's "leaves" blanking the rows' compare) is gone. Pure rules, a poll
 * loop over them, and the source's wiring; the TV's focus as drawn and a finger's press only the devices show.
 * Device names and holders made up.
 */
class B430RowsHoldTest {
    private val src = File("src/main/java/MainActivity.kt").readText()
    private val G = PlayingLines.KIND_GAME
    private val MV = PlayingLines.KIND_MOVIE

    private fun body(fn: String): String {
        val at = src.indexOf("private fun $fn(")
        assertTrue("no $fn", at >= 0)
        val next = src.indexOf("\n    private fun ", at + 10)
        return src.substring(at, if (next < 0) src.length else next)
    }

    /** One poll's rows, as the app makes them: a game on [gameOn] (null: none) and the movies the hub names. */
    private fun rows(gameOn: String?, movies: List<MovieMove.Playing>): List<PlayingLines.Line> =
        PlayingLines.lines(true, gameOn != null, gameOn, true, movies)

    /** A movie elsewhere whose place and beat age change at every poll (the hub's text and the movie's words). */
    private fun movieAt(poll: Int, holder: String = "h-tablet", name: String = "Tablet") =
        MovieMove.Playing(name, "handheld", "movie at ${poll * 1000} ms, beat ${poll % 2} s ago", true,
            "Playing on $name · ${poll}s", holder)

    /** The rows across [polls] polls, the focus held on [focused]: rebuilt count and the focus moves. */
    private fun run(polls: Int, focused: String?, rowsAt: (Int) -> List<PlayingLines.Line>): Pair<Int, Int> {
        var drawn = rowsAt(0)
        var changed = 0
        var moved = 0
        for (i in 1..polls) {
            val now = rowsAt(i)
            val p = RowsHold.plan(drawn, now, focused)
            if (p.changed) changed++
            if (p.focus != RowsHold.Focus.Stay) moved++
            drawn = now
        }
        return changed to moved
    }

    @Test fun sixty_polls_the_same_answer_rebuild_nothing_and_move_no_focus() {
        val game = rows("Phone", emptyList())
        assertEquals(0 to 0, run(60, RowsHold.identity(game[0])) { rows("Phone", emptyList()) })        // a game elsewhere
        val m0 = rows(null, listOf(movieAt(0)))
        assertEquals(0 to 0, run(60, RowsHold.identity(m0[0])) { rows(null, listOf(movieAt(it))) })     // a movie, its place moving
        val both = rows("Phone", listOf(movieAt(0)))
        assertEquals(2, both.size)
        assertEquals(0 to 0, run(60, RowsHold.identity(both[1])) { rows("Phone", listOf(movieAt(it))) }) // both
        assertEquals(0 to 0, run(60, null) { rows("Phone", listOf(movieAt(it))) })                         // no focus
    }

    @Test fun the_queue_dm_poll_loop_rebuilt_every_poll_and_now_once() {
        // queue DM: the card's "leaves" ran at every poll and blanked the compare: 60 of 60
        var key = ""
        var dmRebuilt = 0
        repeat(60) {
            key = ""                                                   // rowMenuCardLeaves: playingLinesKey = ""
            val k = rows("Phone", emptyList()).joinToString("/") { it.key }
            if (k != key) { key = k; dmRebuilt++ }
        }
        assertEquals(60, dmRebuilt)
        // now: the card gone once, then the leave path does nothing; the rows change once (their first draw)
        var hid = false
        var barVisible = true
        var drawn = emptyList<PlayingLines.Line>()
        var rebuilt = 0
        var leaves = 0
        repeat(60) {
            if (!RowsHold.cardAlreadyGone(hid, barVisible)) { leaves++; hid = true; barVisible = false }
            val p = RowsHold.plan(drawn, rows("Phone", emptyList()), null)
            if (p.changed) rebuilt++
            drawn = rows("Phone", emptyList())
        }
        assertEquals(1, leaves)
        assertEquals(1, rebuilt)
    }

    @Test fun a_changed_name_updates_in_place_and_the_focus_stays_on_the_first() {
        val before = rows("Phone", listOf(movieAt(0)))
        val after = rows("Phone", listOf(movieAt(1, name = "Living room")))
        val p = RowsHold.plan(before, after, RowsHold.identity(before[0]))
        assertTrue(p.changed)
        assertTrue(p.removed.isEmpty()); assertTrue(p.added.isEmpty()); assertFalse(p.reordered)
        assertEquals(listOf(after[1]), p.retexted)
        assertEquals(RowsHold.Focus.Stay, p.focus)
    }

    @Test fun a_second_row_is_added_in_place_and_the_focus_stays_on_the_first() {
        val before = rows("Phone", emptyList())
        val after = rows("Phone", listOf(movieAt(0)))
        val p = RowsHold.plan(before, after, RowsHold.identity(before[0]))
        assertEquals(listOf(1 to after[1]), p.added)
        assertTrue(p.removed.isEmpty()); assertTrue(p.retexted.isEmpty()); assertFalse(p.reordered)
        assertEquals(RowsHold.Focus.Stay, p.focus)
        // and another row going, not the focused one: the focus stays
        val q = RowsHold.plan(after, before, RowsHold.identity(after[0]))
        assertEquals(listOf(RowsHold.identity(after[1])), q.removed)
        assertEquals(RowsHold.Focus.Stay, q.focus)
    }

    @Test fun the_focused_row_leaving_goes_to_the_next_row_else_the_one_before_else_stop() {
        val three = rows("Phone", listOf(movieAt(0), movieAt(0, holder = "h-tv", name = "TV")))
        val ids = three.map { RowsHold.identity(it) }
        // the first goes: to the next
        assertEquals(RowsHold.Focus.ToRow(ids[1]), RowsHold.plan(three, three.drop(1), ids[0]).focus)
        // the last goes: to the one before
        assertEquals(RowsHold.Focus.ToRow(ids[1]), RowsHold.plan(three, three.dropLast(1), ids[2]).focus)
        // all go: the top row's STOP, never a tile
        assertEquals(RowsHold.Focus.ToStop, RowsHold.plan(three, emptyList(), ids[1]).focus)
        // a movie moving from one holder to another is that row going and a new one coming: the focus to the new one
        val moved = rows(null, listOf(movieAt(0, holder = "h-tv", name = "TV")))
        val one = rows(null, listOf(movieAt(0)))
        assertEquals(RowsHold.Focus.ToRow(RowsHold.identity(moved[0])),
            RowsHold.plan(one, moved, RowsHold.identity(one[0])).focus)
    }

    @Test fun a_row_is_named_by_what_it_names_not_its_words() {
        val a = PlayingLines.Line(MV, "Tablet", "h-1", true)
        assertEquals(RowsHold.identity(a), RowsHold.identity(a.copy(name = "Phone", switchHere = false)))
        assertFalse(RowsHold.identity(a) == RowsHold.identity(a.copy(holder = "h-2")))
        assertFalse(RowsHold.identity(a) == RowsHold.identity(PlayingLines.Line(G, "Tablet", "h-1", true)))
    }

    @Test fun a_press_across_a_poll_reaches_its_row_as_it_is_now() {
        val before = rows("Phone", listOf(movieAt(0)))
        val pressed = RowsHold.identity(before[1])
        val sameAgain = rows("Phone", listOf(movieAt(1)))
        assertEquals(sameAgain[1], RowsHold.pressTarget(pressed, sameAgain))
        val renamed = rows("Phone", listOf(movieAt(2, name = "Living room")))
        assertEquals("Living room", RowsHold.pressTarget(pressed, renamed)!!.name)
        assertNull(RowsHold.pressTarget(pressed, rows("Phone", emptyList())))   // the row went: the press does nothing
        // the view keeps its tag and its click looks the row up when released (the press is not tied to a drawn copy)
        val view = body("playingLinesRowView")
        assertTrue(view.contains("tag = com.safeiot.privyhub.streaming.RowsHold.identity(line)"))
        assertTrue(view.contains("RowsHold.pressTarget(v.tag as String, playingLinesDrawn)"))
    }

    @Test fun the_open_menu_stays_across_polls() {
        val open = rows(null, listOf(movieAt(0)))[0]
        for (i in 1..60) assertTrue(RowMenu.stillThere(open, rows("Phone", listOf(movieAt(i)))))
        assertFalse(RowMenu.stillThere(open, rows("Phone", emptyList())))        // it ended
        assertFalse(RowMenu.stillThere(open, rows(null, listOf(movieAt(61, holder = "h-tv")))))   // it moved
        // the poll's redraw closes it only through stillThere; nothing rebuilds the dialog
        val redraw = body("playingLinesRedraw")
        assertTrue(redraw.contains("if (!com.safeiot.privyhub.streaming.RowMenu.stillThere(open, lines)) rowMenuClose()"))
        assertFalse(redraw.contains("rowMenuShow("))
    }

    @Test fun the_counters_count_real_changes_and_the_apps_own_focus_moves() {
        val c = MenuCounters.Counts()
        c.focusMoved(); c.focusMoved(); c.rowsRebuilt()
        val m = c.take()!!
        assertEquals(2L, m["focus_moved"]); assertEquals(1L, m["rows_rebuilt"])
        assertNull(c.take())
        for (k in m.keys) assertTrue(k, Regex("^[a-z][a-z0-9_]{0,31}$").matches(k))      // the hub's key rule
        val redraw = body("playingLinesRedraw")
        val counted = redraw.indexOf("MenuCounters.counts.rowsRebuilt()")
        assertTrue(counted > redraw.indexOf("if (plan.changed) {"))
        assertEquals(1, Regex("counts\\.rowsRebuilt\\(\\)").findAll(src).count())
        // every focus the rows' code moves is counted
        val apply = body("playingLinesApply")
        assertEquals(Regex("requestFocus\\(\\)").findAll(apply).count(), Regex("counts\\.focusMoved\\(\\)").findAll(apply).count())
    }

    @Test fun the_rows_are_never_made_again_at_a_poll() {
        val leaves = body("rowMenuCardLeaves")
        assertTrue(leaves.indexOf("RowsHold.cardAlreadyGone(") in 0 until leaves.indexOf("hideNowPlaying()"))
        assertFalse(src.lines().any { it.trim().startsWith("playingLinesKey = \"\"") })   // the compare never blanked
        val redraw = body("playingLinesRedraw")
        assertFalse(redraw.contains("removeAllViews()"))
        assertFalse(redraw.contains("TextView(this)"))
        // removeAllViews only where the rows that stay came in another order, and the same views go back
        val apply = body("playingLinesApply")
        assertTrue(apply.indexOf("removeAllViews()") > apply.indexOf("if (plan.reordered) {"))
        assertTrue(apply.contains("kept[rh.identity(line)]"))
        assertTrue(RowsHold.cardAlreadyGone(true, false))
        assertFalse(RowsHold.cardAlreadyGone(false, false))   // never hidden here yet: hidden once
        assertFalse(RowsHold.cardAlreadyGone(true, true))     // shown again: hidden again
    }

    @Test fun the_property_off_draws_no_rows() {
        assertTrue(PlayingLines.lines(false, true, "Phone", true, listOf(movieAt(0))).isEmpty())
        assertFalse(RowsHold.plan(emptyList(), emptyList(), null).changed)
    }
}
