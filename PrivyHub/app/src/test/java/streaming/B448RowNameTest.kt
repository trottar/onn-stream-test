package com.safeiot.privyhub.streaming

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Queue DR, B448 (under `debug.privyhub.row_name`, on unless `0`): the row of another device's game or movie names the
 * thing, and so does its menu's title. The name comes from the app alone: the game's from the status answer it already
 * reads, a movie's from its own catalog matched to the hub's hash. Pure rules and the source's wiring; what a screen
 * shows, the measure on a real screen and the focus as drawn: only the devices show. Names are made up.
 */
class B448RowNameTest {
    private val src = File("src/main/java/MainActivity.kt").readText()
    private val G = PlayingLines.KIND_GAME
    private val MV = PlayingLines.KIND_MOVIE
    private val GAME_NAME = "Zorbo Quest Nine"
    private val MOVIE_NAME = "The Lantern Orchard"
    private val MOVIE_PATH = "/Films/lantern_orchard_rip.mkv"
    private val OTHER_NAME = "Pebble Harbour"
    private val OTHER_PATH = "/Films/pebble%20harbour.mp4"

    private fun playing(name: String, holder: String, path: String) =
        MovieMove.Playing(name, "phone", MovieMove.playOnHash("vod", path), true, "Playing on $name", holder)

    private val catalog = RowName.movieIndex(listOf(MOVIE_PATH to MOVIE_NAME, OTHER_PATH to OTHER_NAME))

    private fun lines(gameThing: String, movies: List<MovieMove.Playing>, index: Map<String, String>, on: Boolean = true) =
        PlayingLines.lines(true, true, "Phone", true, movies, RowName.gameName(on, gameThing),
            { m -> RowName.movieName(on, index, m.movie) })

    // ---- the name shows, a game and a movie, both at once ------------------------------------------------------

    @Test fun a_game_row_and_a_movie_row_each_carry_their_own_name() {
        val ls = lines(GAME_NAME, listOf(playing("Tablet", "dev-t", MOVIE_PATH), playing("TV", "dev-tv", OTHER_PATH)), catalog)
        assertEquals(3, ls.size)
        assertEquals("$GAME_NAME · on Phone · SWITCH HERE", ls[0].text)
        assertEquals("$MOVIE_NAME · on Tablet · SWITCH HERE", ls[1].text)
        assertEquals("$OTHER_NAME · on TV · SWITCH HERE", ls[2].text)
        // the look's split: the label before, SWITCH HERE at the right, the words between
        val parts = Look.rowParts(ls[1].kind, ls[1].text)
        assertEquals("MOVIE", parts.label)
        assertEquals("$MOVIE_NAME · on Tablet", parts.main)
        assertEquals("SWITCH HERE", parts.action)
        assertEquals("GAME", Look.rowParts(ls[0].kind, ls[0].text).label)
    }

    @Test fun the_movie_name_is_the_lists_name_by_the_hubs_hash_of_its_path() {
        // the beat's `movie` is MovieReport.movieHash of the playing URL; the catalog's path hashes the same
        val url = "http://hub:8090$MOVIE_PATH"
        assertEquals(MovieReport.movieHash(url), MovieMove.playOnHash("vod", MOVIE_PATH))
        assertEquals(MOVIE_NAME, RowName.movieName(true, catalog, MovieReport.movieHash(url)))
        // an encoded path: the hash of the decoded one on both sides
        assertEquals(OTHER_NAME, RowName.movieName(true, catalog, MovieReport.movieHash("http://hub:8090$OTHER_PATH")))
    }

    @Test fun the_menus_title_is_two_lines_with_the_name() {
        val g = PlayingLines.Line(G, "Phone", "", true, GAME_NAME)
        val m = PlayingLines.Line(MV, "Tablet", "dev-t", true, MOVIE_NAME)
        assertEquals("THE GAME ON PHONE" to GAME_NAME, RowName.titleLines(g))
        assertEquals("THE MOVIE ON TABLET" to MOVIE_NAME, RowName.titleLines(m))
        assertTrue(src.contains("maxLines = 2\n                ellipsize = android.text.TextUtils.TruncateAt.END"))
    }

    @Test fun a_screen_reader_hears_the_kind_the_name_the_device_and_the_action() {
        assertEquals("Game, $GAME_NAME, playing on Phone, switch here",
            RowName.spoken(PlayingLines.Line(G, "Phone", "", true, GAME_NAME)))
        assertEquals("Movie, $MOVIE_NAME, playing on Tablet, switch here",
            RowName.spoken(PlayingLines.Line(MV, "Tablet", "dev-t", true, MOVIE_NAME)))
        assertNull(RowName.spoken(PlayingLines.Line(G, "Phone", "", true)))
    }

    // ---- not known: today's words exactly ---------------------------------------------------------------------

    @Test fun a_name_not_known_is_todays_words_exactly() {
        val dq = PlayingLines.lines(true, true, "Phone", true, listOf(playing("Tablet", "dev-t", MOVIE_PATH)))
        for (bad in listOf("", "   ", "null", "NULL", "\n")) {
            val ls = lines(bad, listOf(playing("Tablet", "dev-t", "/Films/not_in_the_list.mkv")), catalog)
            assertEquals(dq, ls)
            assertEquals(dq.map { it.text }, ls.map { it.text })
            assertEquals(dq.map { it.key }, ls.map { it.key })
            ls.forEach { assertNull(RowName.titleLines(it)); assertNull(RowName.spoken(it)) }
        }
        assertEquals("Playing on Phone · SWITCH HERE", dq[0].text)
        assertEquals("", RowName.gameName(true, null))
        assertEquals("", RowName.movieName(true, catalog, null))
        assertEquals("", RowName.movieName(true, catalog, ""))
        assertEquals("", RowName.movieName(true, emptyMap(), MovieMove.playOnHash("vod", MOVIE_PATH)))   // list not loaded
        // a name with no room for even one letter: today's words (the caller's fallback)
        assertTrue(src.contains("val line = if (words == null && named.thing.isNotBlank()) named.copy(thing = \"\") else named"))
    }

    @Test fun never_an_id_a_file_name_or_a_stray_separator() {
        val ls = lines(GAME_NAME, listOf(playing("", "dev-t", MOVIE_PATH)), catalog)
        assertEquals("$MOVIE_NAME · on another device · SWITCH HERE", ls[1].text)
        for (l in ls) {
            assertFalse(l.text.contains("dev-t"))
            assertFalse(l.text.contains(".mkv"))
            assertFalse(l.text.contains(MovieMove.playOnHash("vod", MOVIE_PATH)))
            assertFalse(l.text.contains("·  ·") || l.text.startsWith(" ·") || l.text.contains("null"))
        }
        val noSwitch = PlayingLines.Line(MV, "Tablet", "dev-t", false, MOVIE_NAME)
        assertEquals("$MOVIE_NAME · on Tablet", noSwitch.text)
    }

    // ---- long names ---------------------------------------------------------------------------------------------

    private val tenPx: (String) -> Float = { it.length * 10f }

    @Test fun a_long_name_is_shortened_at_its_end_the_rest_whole() {
        val long = "An Exceedingly Long Made Up Title Of A Game That Goes On And On"
        val label = 60f; val device = tenPx(" · on Phone"); val action = tenPx(" · SWITCH HERE")
        val f = RowName.fit(long, tenPx, label, device, action, 600f)
        assertFalse(f.actionUnder)
        assertTrue(f.name.endsWith(RowName.ELLIPSIS))
        assertTrue(long.startsWith(f.name.removeSuffix(RowName.ELLIPSIS)))
        assertTrue(label + tenPx(f.name) + device + action <= 600f)
        assertTrue(f.name.removeSuffix(RowName.ELLIPSIS).length >= RowName.MIN_NAME_CHARS)
        // a short name: whole, one line
        assertEquals(RowName.Fit(GAME_NAME, false), RowName.fit(GAME_NAME, tenPx, label, device, action, 600f))
    }

    @Test fun at_the_narrowest_phone_switch_here_goes_under_not_the_label_or_the_device() {
        val long = "An Exceedingly Long Made Up Title Of A Game"
        val label = 60f; val device = tenPx(" · on Phone"); val action = tenPx(" · SWITCH HERE")
        // room for fewer than twelve letters beside the action: the action under, the name fitted to line one
        val avail = label + device + action + 80f
        val f = RowName.fit(long, tenPx, label, device, action, avail)
        assertTrue(f.actionUnder)
        assertTrue(label + tenPx(f.name) + device <= avail)
        assertTrue(f.name.removeSuffix(RowName.ELLIPSIS).length > 8)
        // the drawing keeps the label and the device whole: only the name is passed through fit
        val draw = File("src/main/java/streaming/LookAndroid.kt").readText()
        assertTrue(draw.contains("val fit = RowName.fit(line.thing,"))
        assertTrue(draw.contains("sb.append(device)"))
        assertTrue(draw.contains("sb.append(if (fit.actionUnder) \"\\n\" else \" · \")"))
    }

    @Test fun shorten_never_cuts_the_front_and_gives_nothing_when_nothing_fits() {
        assertEquals("Zorbo" + RowName.ELLIPSIS, RowName.shorten("Zorbo Quest", tenPx, 60f))
        assertEquals("", RowName.shorten("Zorbo Quest", tenPx, 15f))
        assertEquals("Zorbo Quest", RowName.shorten("Zorbo Quest", tenPx, 110f))
    }

    // ---- the row is not rebuilt when the name arrives ----------------------------------------------------------

    @Test fun the_name_arriving_changes_only_the_rows_words() {
        val before = lines(GAME_NAME, listOf(playing("Tablet", "dev-t", MOVIE_PATH)), emptyMap()).map { it.copy() }
        val beforeNoGame = PlayingLines.lines(true, true, "Phone", true, listOf(playing("Tablet", "dev-t", MOVIE_PATH)))
        val after = lines(GAME_NAME, listOf(playing("Tablet", "dev-t", MOVIE_PATH)), catalog)
        val focused = RowsHold.identity(beforeNoGame[1])
        val plan = RowsHold.plan(beforeNoGame, after, focused)
        assertTrue(plan.removed.isEmpty())
        assertTrue(plan.added.isEmpty())
        assertFalse(plan.reordered)
        assertEquals(RowsHold.Focus.Stay, plan.focus)
        assertEquals(after, plan.retexted)
        assertEquals(beforeNoGame.map { RowsHold.identity(it) }, after.map { RowsHold.identity(it) })
        // the movie's name only: the game row untouched, the movie row retexted in place
        val plan2 = RowsHold.plan(before, after, focused)
        assertEquals(listOf(after[1]), plan2.retexted)
        assertTrue(plan2.added.isEmpty() && plan2.removed.isEmpty() && !plan2.reordered)
        // nothing changed: nothing at all
        assertFalse(RowsHold.plan(after, lines(GAME_NAME, listOf(playing("Tablet", "dev-t", MOVIE_PATH)), catalog), focused).changed)
        // the open menu stays open when the name arrives (it is matched by kind, holder and device)
        assertTrue(RowMenu.stillThere(beforeNoGame[1], after))
    }

    // ---- the property at 0, and the look at 0 ---------------------------------------------------------------------

    @Test fun row_name_0_is_queue_DQs_row_and_title() {
        assertFalse(RowName.on("0"))
        assertFalse(RowName.on(" 0 "))
        assertTrue(RowName.on(null))
        assertTrue(RowName.on(""))
        assertTrue(RowName.on("1"))
        val dq = PlayingLines.lines(true, true, "Phone", true, listOf(playing("Tablet", "dev-t", MOVIE_PATH)))
        val off = lines(GAME_NAME, listOf(playing("Tablet", "dev-t", MOVIE_PATH)), catalog, on = false)
        assertEquals(dq, off)
        off.forEach { assertNull(RowName.titleLines(it)) }
        assertEquals("The game on Phone", RowMenu.title(off[0]))
        // the wiring: off, no name is read and no index is made
        assertTrue(src.contains("if (!rowNameOn) return emptyMap()"))
        assertTrue(src.contains("RowName.gameName(rowNameOn,"))
        assertTrue(src.contains("RowName.movieName(rowNameOn, movieNames, m.movie)"))
        // the title: today's call when no name
        assertTrue(src.contains("else b.setTitle(com.safeiot.privyhub.streaming.RowMenu.title(line)) }"))
        assertTrue(src.contains("if (named != null) box.addView(rowNameTitleView(this, named, true)) else"))
        assertTrue(BuildIdentity.DEBUG_PROPERTIES.contains(RowName.PROPERTY))
    }

    @Test fun the_look_0_with_row_name_on_draws_no_label() {
        // the words themselves carry no label (the label is the look's drawn span only)
        val l = PlayingLines.Line(G, "Phone", "", true, GAME_NAME)
        assertEquals("$GAME_NAME · on Phone · SWITCH HERE", l.text)
        assertFalse(l.text.contains("GAME"))
        val draw = File("src/main/java/streaming/LookAndroid.kt").readText()
        assertTrue(draw.contains("val labelPx = if (lookOn) {"))
        assertTrue(draw.contains("val semi = if (lookOn) typeface(view.context, Weight.SEMIBOLD) else null"))
        // the row's words are drawn with the look's flag as it is, on or 0
        assertTrue(src.contains("named, lookRowWidthPx(), com.safeiot.privyhub.streaming.LookAndroid.on)"))
        // with no label the fit still keeps the device and the action whole
        val f = RowName.fit("Short", tenPx, 0f, tenPx(" · on Phone"), tenPx(" · SWITCH HERE"), 400f)
        assertEquals(RowName.Fit("Short", false), f)
    }

    // ---- no request differs, no name written anywhere -------------------------------------------------------------

    @Test fun no_request_carries_a_name_and_no_new_call() {
        val l = PlayingLines.Line(MV, "Tablet", "dev-t", true, MOVIE_NAME)
        val forms = listOf(
            PlayingLines.movieSwitchForm(l.holder),
            RowMenu.remoteForm(l.holder, RowMenu.DO_STOP),
            RowMenu.pollSuffix(true),
            RowMenu.gameRowQuery(true, false),
            MovieMove.beatCall("http://hub:8090$MOVIE_PATH", MovieMove.playOnHash("vod", MOVIE_PATH), 1000L, "playing").toString(),
        )
        for (f in forms) { assertFalse(f, f.contains("Lantern")); assertFalse(f, f.contains("Orchard")) }
        assertEquals(PlayingLines.press(PlayingLines.Line(MV, "Tablet", "dev-t", true)), PlayingLines.press(l))
        assertEquals(RowMenu.items(MV, true), RowMenu.items(l.kind, l.switchHere))
        assertEquals(RowMenu.action(PlayingLines.Line(MV, "Tablet", "dev-t", true), RowMenu.Item.SWITCH_HERE),
            RowMenu.action(l, RowMenu.Item.SWITCH_HERE))
        // the new code makes no call and writes no log line
        for (f in listOf("src/main/java/streaming/RowName.kt")) {
            val s = File(f).readText()
            for (bad in listOf("Log.", "http", "println", "Socket")) assertFalse("$f $bad", s.contains(bad))
        }
        val block = src.substring(src.indexOf("// ---- B448 (queue DR"), src.indexOf("private fun rowNameTitleView("))
        for (bad in listOf("Log.", "httpGet", "httpPost", "execute")) assertFalse(bad, block.contains(bad))
    }

    @Test fun a_name_is_in_no_log_line_beat_report_or_health_file() {
        // every use of the names in the app's code: the row's words, what is heard and the title -- nothing else
        val main = File("src/main/java")
        val uses = main.walkTopDown().filter { it.extension == "kt" }.flatMap { f ->
            f.readLines().withIndex().filter { (_, l) -> l.contains("rowNameGame") || l.contains(".thing") ||
                l.contains("RowName.") || l.contains("movieNames") }.map { f.name to it.value }
        }.toList()
        assertTrue(uses.isNotEmpty())
        for ((file, line) in uses) {
            assertTrue("$file: $line", file in setOf("MainActivity.kt", "PlayingLines.kt", "LookAndroid.kt", "RowName.kt"))
            for (bad in listOf("Log.", "report", "beat", "health", "putExtra", "form =", "http"))
                assertFalse("$file: $line", line.contains(bad, ignoreCase = bad.first().isLowerCase()))
        }
        for (f in listOf("DeviceHealth.kt", "MovieReport.kt", "MovieMove.kt", "Cast.kt", "RowsHold.kt", "MenuCounters.kt"))
            File(main, "streaming/$f").takeIf { it.exists() }?.readText()?.let { assertFalse(f, it.contains("thing") && it.contains("RowName")) }
    }
}
