package com.safeiot.privyhub.streaming

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Queue DS (B449 under `debug.privyhub.tiles_even`, B450 under `debug.privyhub.look_gradient`, each on unless `0` and
 * only with `debug.privyhub.look` on): the tiles line up, and the raised surfaces carry a soft gradient.
 *
 * What a JVM test can show: the rules' arithmetic (heights, row tops, the cut of a long name, the arrow's tiles, the
 * contrasts against both ends of every gradient), the drawables' stops, and that with each item `0` the code is build
 * 307ff5b8's. What only the devices show: the grid as Android lays it out, the gradient's look and any banding.
 * The names in these tests are made up.
 */
class B449B450TilesGradientTest {
    private val main = File("src/main/java/MainActivity.kt").readText()
    private val la = File("src/main/java/streaming/LookAndroid.kt").readText()
    private val res = File("src/main/res")
    private val before = "307ff5b8"

    private fun git(vararg args: String): String {
        val p = ProcessBuilder(listOf("git") + args).redirectErrorStream(true).start()
        val out = p.inputStream.bufferedReader().readText()
        assertEquals("git ${args.joinToString(" ")}", 0, p.waitFor())
        return out
    }

    private fun old(path: String) = git("show", "$before:PrivyHub/app/$path")

    private fun body(src: String, fn: String, kind: String = "private fun"): String {
        val at = src.indexOf("$kind $fn(")
        assertTrue("no $fn", at >= 0)
        val ends = listOf("\n    private fun ", "\n    // ---- ", "\n    /**", "\n    fun ", "\n    private class ")
            .map { src.indexOf(it, at + 10) }.filter { it >= 0 }
        return src.substring(at, ends.minOrNull() ?: src.length)
    }

    /** Greedy word wrap at [perLine] letters: a stand-in for Android's simple line breaking (what the tile asks). */
    private fun wrap(s: String, perLine: Int): List<String> {
        val lines = ArrayList<String>()
        var cur = ""
        for (w in s.split(' ')) {
            val next = if (cur.isEmpty()) w else "$cur $w"
            if (next.length <= perLine || cur.isEmpty()) cur = next else { lines.add(cur); cur = w }
        }
        if (cur.isNotEmpty()) lines.add(cur)
        return lines
    }

    // ---- B449: the tiles line up --------------------------------------------------------------------------------

    @Test fun b449_every_tile_one_height_and_every_row_one_top() {
        // Inter-like metrics at 18 sp on a 2x screen (top -44, ascent -35, descent 9, bottom 11): two lines = 99 px
        val two = TilesEven.textHeightPx(2, -44, -35, 9, 11)
        assertEquals(2 * 44 + 9 + 2, two)
        val pad = 16
        // a screen of nine tiles, one name long enough to wrap: two lines fit in today's 78 dp (156 px), so all 156
        val needs = List(9) { TilesEven.tileHeightPx(156, two, pad) }
        val h = TilesEven.screenHeightPx(needs)
        assertTrue(needs.all { it == h })
        assertEquals(156, h)
        val tops = TilesEven.tops(9, 3, h, 6)
        for (r in 0 until 3) assertEquals(1, tops.subList(r * 3, r * 3 + 3).toSet().size)
        assertEquals(listOf(6, 6, 6, 174, 174, 174, 342, 342, 342), tops)
        // a screen that mixes heights (a game with art 118, one without 78, a Resume tile 90): all at the tallest
        assertEquals(118, TilesEven.screenHeightPx(listOf(78, 118, 90)))
        // a large font: the need grows past today's and the screen follows it (a Resume tile: three lines)
        val big = TilesEven.textHeightPx(3, -88, -70, 18, 22)
        assertEquals(3 * 88 + 18 + 4 + 16, TilesEven.tileHeightPx(180, big, 16))
        assertEquals(156, TilesEven.tileHeightPx(156, 80, 16))
        // the grid: the rows aligned at their top (GridLayout's default was the first line's baseline), and the
        // screen's height set on every tile after the loop
        val te = body(la, "tileEven", "fun")
        assertTrue(te.contains("GridLayout.spec(android.widget.GridLayout.UNDEFINED, android.widget.GridLayout.TOP)"))
        val rows = body(main, "lookTilesEvenRows")
        assertTrue(rows.contains("TilesEven.screenHeightPx"))
        val render = body(main, "renderCurrentPage")
        assertTrue(render.indexOf("lookTilesEvenRows(tvGuideListPage)") > render.indexOf("sourceGrid.addView("))
    }

    @Test fun b449_a_long_name_on_two_lines_whole_its_count_with_it() {
        val name = "CONTINUE PLAYING (61)"
        val lines = { s: String -> wrap(s, 18).size }
        assertEquals(listOf("CONTINUE PLAYING", "(61)"), wrap(name, 18))   // the count wraps with the name, whole
        assertEquals(name, TilesEven.cut(name, 2, lines))
        assertEquals(TilesEven.NAME_LINES, 2)
    }

    @Test fun b449_a_longer_name_is_cut_at_its_end_only() {
        val name = "A Made Up Movie With A Very Long Name Indeed Part Two"
        val lines = { s: String -> wrap(s, 18).size }
        val cut = TilesEven.cut(name, 2, lines)
        assertTrue(cut, cut.endsWith(TilesEven.ELLIPSIS))
        assertTrue(cut, name.startsWith(cut.removeSuffix(TilesEven.ELLIPSIS)))
        assertTrue(lines(cut) <= 2)
        // the longest start that fits: one letter more would not
        val kept = cut.removeSuffix(TilesEven.ELLIPSIS).length
        assertTrue(lines(name.take(kept + 1).trimEnd() + TilesEven.ELLIPSIS) > 2 || name.take(kept + 1).trimEnd().length == kept)
        // never to nothing
        assertEquals("A" + TilesEven.ELLIPSIS, TilesEven.cut("AAAA BBBB", 1) { 5 })
    }

    @Test fun b449_one_left_inset_and_the_arrow_only_on_a_list() {
        val te = body(la, "tileEven", "fun")
        // every tile: from the left, centred top to bottom (a list's tile was centred); the padding untouched
        assertTrue(te.contains("button.gravity = android.view.Gravity.START or android.view.Gravity.CENTER_VERTICAL"))
        assertFalse(te.contains("setPadding"))
        assertTrue(main.contains("button.setPadding(\n            dp(18),"))
        // the arrow: drawn at the right edge, only for a tile that opens a list
        // queue DT (B451) wraps the test: with tiles_plain 0 it is this one (TilesPlain.arrowDrawn(false, x) == x)
        assertTrue(te.contains("if (TilesPlain.arrowDrawn(tilesPlain, TilesEven.opensList(nodeType, button.text.toString())))"))
        assertTrue(te.contains("setCompoundDrawablesWithIntrinsicBounds(null, null, arrow, null)"))
        assertTrue(TilesEven.opensList("category", "GAMES" + TilesEven.ARROW_SUFFIX))
        assertFalse(TilesEven.opensList("game", "Game Session"))
        assertFalse(TilesEven.opensList("source", "A Made Up Movie"))
        assertFalse(TilesEven.opensList("category", "No arrow here"))
        // the suffix is what the builder writes today
        assertTrue(main.contains("\"\${node.name}  >\""))
        assertEquals("  >", TilesEven.ARROW_SUFFIX)
        // the arrow in the secondary text colour
        val arrow = File(res, "drawable/look_tile_arrow.xml").readText()
        assertTrue(arrow.contains("@color/look_text_secondary"))
    }

    @Test fun b449_what_a_screen_reader_hears_is_todays() {
        // the tile's text is never set: only how it is shown (a transformation keeps every letter, the "  >" drawn
        // as nothing); a cut name gives the tile a description with the words it had
        val te = body(la, "tileEven", "fun")
        assertFalse(Regex("button\\.text\\s*=").containsMatchIn(te))
        assertFalse(te.contains("setText("))
        assertFalse(te.contains("contentDescription ="))
        for (t in listOf("GAMES" + TilesEven.ARROW_SUFFIX, "A Made Up Movie\nResume 12:34", "Made Up Channel\nRecently failed",
                "Game Session")) {
            val p = TilesEven.parts(if (t.endsWith(">")) "category" else "source", t)
            val again = p.name + (if (p.arrow) TilesEven.ARROW_SUFFIX else "") + (p.second?.let { "\n$it" } ?: "")
            assertEquals(t, again)
        }
        val shown = la.substring(la.indexOf("private class TileShown"), la.indexOf("fun tileEven("))
        assertTrue(shown.contains("view.contentDescription = if (name != p.name) heard else null"))
        assertTrue(shown.contains("sb.append(TilesEven.ARROW_SUFFIX)"))
        // the list's capitals as the build made them (the tile's own locale)
        assertTrue(shown.contains("raw.uppercase(locale)"))
    }

    @Test fun b449_the_order_and_count_of_tiles_are_todays_and_the_growth_keeps_clear() {
        val render = body(main, "renderCurrentPage")
        val was = body(old("src/main/java/MainActivity.kt"), "renderCurrentPage")
        assertEquals(was, render.replace(
            "\n        lookTilesEvenRows(tvGuideListPage)   // B449 (queue DS): every tile of the screen at one height (look and tiles_even on)\n", ""))
        // a grown TV tile (1.04) stays inside the 6-dp margins to its neighbours, across and down
        val w = Look.tvTileWidthDp(960, 3, 0, 6)
        assertTrue(TilesEven.growthKeepsClear(w, 6 * 2))
        assertTrue(TilesEven.growthKeepsClear(118, 6))
    }

    @Test fun b449_tiles_even_0_is_307ff5b8s_tiles() {
        val now = body(main, "createSourceButton")
        val was = body(old("src/main/java/MainActivity.kt"), "createSourceButton")
        assertEquals(was, now.replace("\n        // B449 (queue DS): the tiles line up (returns at once unless the look and tiles_even are on)\n" +
            "        lookTileEven(button, node, isTvGuideListPage, layoutParams)\n", ""))
        assertTrue(body(main, "lookTileEven").contains("if (!la.tilesEven || guideListPage) return"))
        assertTrue(body(main, "lookTilesEvenRows").contains("if (!com.safeiot.privyhub.streaming.LookAndroid.tilesEven || guideListPage) return"))
        assertTrue(body(la, "tileEven", "fun").contains("if (!tilesEven) return"))
        assertTrue(la.contains("val tilesEven: Boolean by lazy { TilesEven.active(on, TilesEven.fromSystem()) }"))
        assertTrue(TilesEven.on(null))
        assertTrue(TilesEven.on("1"))
        assertFalse(TilesEven.on("0"))
        assertFalse(TilesEven.on(" 0 "))
    }

    @Test fun b449_b450_look_0_draws_neither() {
        assertFalse(TilesEven.active(false, true))
        assertFalse(LookGradient.active(false, true))
        assertTrue(TilesEven.active(true, true))
        assertTrue(LookGradient.active(true, true))
        assertTrue(la.contains("val gradient: Boolean by lazy { LookGradient.active(on, LookGradient.fromSystem()) }"))
        // both properties listed
        assertTrue(BuildIdentity.DEBUG_PROPERTIES.contains(TilesEven.PROPERTY))
        assertTrue(BuildIdentity.DEBUG_PROPERTIES.contains(LookGradient.PROPERTY))
        assertEquals("debug.privyhub.tiles_even", TilesEven.PROPERTY)
        assertEquals("debug.privyhub.look_gradient", LookGradient.PROPERTY)
    }

    // ---- B450: the gradient --------------------------------------------------------------------------------------

    @Test fun b450_text_4_5_to_1_against_both_ends_of_every_gradient() {
        val surfaces = mapOf("surface" to LookGradient.SURFACE.all, "focused" to LookGradient.FOCUSED.all,
            "background" to LookGradient.BACKGROUND_ENDS)
        for ((name, stops) in surfaces) for (bg in stops) {
            for ((t, fg) in listOf("main" to Look.TEXT_MAIN, "secondary" to Look.TEXT_SECONDARY, "accent words" to Look.ACCENT)) {
                val c = Look.contrast(fg, bg)
                assertTrue("$t on $name ${Integer.toHexString(bg)}: $c", c >= 4.5)
            }
        }
    }

    @Test fun b450_outlines_3_to_1_against_the_lightest_stop_they_sit_on() {
        // the focus outline: on the focused tile's lightest corner, beside a resting tile's, on the lift
        for (bg in listOf(LookGradient.FOCUSED.start, LookGradient.SURFACE.start, LookGradient.LIFT))
            assertTrue(Integer.toHexString(bg), Look.contrast(Look.ACCENT, bg) >= 3.0)
        // the buttons' outline: on a box's lightest corner, on the lift, on the background
        for (bg in listOf(LookGradient.SURFACE.start, LookGradient.LIFT, Look.BACKGROUND))
            assertTrue(Integer.toHexString(bg) + " " + Look.contrast(Look.OUTLINE, bg), Look.contrast(Look.OUTLINE, bg) >= 3.0)
        // the main action's light ring and a focused selected tile's ring on the lightest stops
        for (bg in listOf(LookGradient.FOCUSED.start, LookGradient.SURFACE.start))
            assertTrue(Look.contrast(Look.TEXT_MAIN, bg) >= 3.0)
    }

    @Test fun b450_no_white_on_cyan_and_the_cyan_stays_flat() {
        for (f in listOf("look_tile_background_g", "look_row_background_g")) {
            val x = File(res, "drawable/$f.xml").readText()
            // the selected states: the flat cyan fill (words on it: look_on_accent, as before)
            assertEquals(2, Regex("<solid android:color=\"@color/look_accent\" />").findAll(x).count())
            assertFalse(x.contains("#FFFFFFFF"))
        }
        val added = la.substring(la.indexOf("// ---- B450 (queue DS)"), la.indexOf("// ---- B441")) +
            body(main, "lookTileEven") + body(main, "lookTilesEvenRows")
        assertFalse(added.contains("Color.WHITE"))
        assertFalse(added.contains("0xFFFFFFFF"))
        assertTrue(File(res, "color/look_button_text.xml").readText().contains("@color/look_on_accent"))
    }

    @Test fun b450_the_stops_are_the_queues() {
        assertEquals(LookGradient.Stops(0xFF30303B.toInt(), 0xFF1D1D24.toInt(), 0xFF131318.toInt()), LookGradient.SURFACE)
        assertEquals(LookGradient.Stops(0xFF3B3B48.toInt(), 0xFF26262E.toInt(), 0xFF1A1A20.toInt()), LookGradient.FOCUSED)
        assertEquals(0xFF16161D.toInt(), LookGradient.LIFT)
        val xml = File(res, "values/look_colors.xml").readText()
        fun hex(n: String) = Regex("name=\"$n\">#([0-9A-F]{8})<").find(xml)!!.groupValues[1].toLong(16).toInt()
        assertEquals(LookGradient.SURFACE, LookGradient.Stops(hex("look_grad_start"), hex("look_grad_center"), hex("look_grad_end")))
        assertEquals(LookGradient.FOCUSED,
            LookGradient.Stops(hex("look_grad_focus_start"), hex("look_grad_focus_center"), hex("look_grad_focus_end")))
        assertEquals(LookGradient.LIFT, hex("look_lift"))
        // every gradient surface: angle 315 (top-left corner to bottom-right corner), the three stops, dithered
        val g = "android:angle=\"315\" android:startColor=\"@color/look_grad_start\" android:centerColor=\"@color/look_grad_center\" android:endColor=\"@color/look_grad_end\""
        val fg = "android:angle=\"315\" android:startColor=\"@color/look_grad_focus_start\" android:centerColor=\"@color/look_grad_focus_center\" android:endColor=\"@color/look_grad_focus_end\""
        for (f in listOf("look_tile_background_g", "look_row_background_g")) {
            val x = File(res, "drawable/$f.xml").readText()
            assertEquals(f, 1, x.split(g).size - 1)
            assertEquals(f, 2, x.split(fg).size - 1)   // focused and pressed
            assertFalse(f, x.contains("look_surface_2\" />"))
        }
        for (f in listOf("look_card_background_g", "look_dialog_window_g", "look_sheet_background_g", "look_frame_background_g")) {
            val x = File(res, "drawable/$f.xml").readText()
            assertTrue(f, x.contains(g))
            assertTrue(f, x.contains("android:dither=\"true\""))
        }
        for (f in res.listFiles()!!.filter { it.name.startsWith("drawable") }.flatMap { it.listFiles()!!.toList() }
            .filter { it.name.endsWith("_g.xml") || it.name == "look_screen_lift.xml" }) {
            val x = f.readText()
            assertEquals(f.path, x.split("<shape").size - 1, x.split("<shape android:dither=\"true\"").size - 1 +
                x.split("<shape xmlns:android=\"http://schemas.android.com/apk/res/android\" android:dither=\"true\"").size - 1)
        }
        // the lift: from the corner, gone by ~60 % across (a radial fraction is of the shorter side)
        val up = File(res, "drawable/look_screen_lift.xml").readText()
        val land = File(res, "drawable-land/look_screen_lift.xml").readText()
        assertTrue(up.contains("android:gradientRadius=\"60%\"") && up.contains("android:centerX=\"0\" android:centerY=\"0\""))
        assertTrue(land.contains("android:gradientRadius=\"107%\""))
        assertEquals(LookGradient.LIFT_REACH.toDouble(), 1.07 * 540 / 960, 0.01)
        for (x in listOf(up, land)) assertTrue(x.contains("android:startColor=\"@color/look_lift\" android:endColor=\"@color/look_background\""))
    }

    @Test fun b450_look_gradient_0_is_307ff5b8s_flat_surfaces() {
        // every picker returns queue DR's drawable when the item is 0
        assertTrue(la.contains("fun tileBackground(): Int = if (on) (if (gradient) R.drawable.look_tile_background_g else R.drawable.look_tile_background) else R.drawable.mode_button_background"))
        assertTrue(la.contains("fun rowBackground(): Int = if (on) (if (gradient) R.drawable.look_row_background_g else R.drawable.look_row_background) else R.drawable.mode_button_background"))
        assertTrue(la.contains("fun cardBackground(): Int = if (gradient) R.drawable.look_card_background_g else R.drawable.look_card_background"))
        assertTrue(la.contains("activity.setTheme(if (gradient) R.style.Theme_PrivyHub_Look_Gradient else R.style.Theme_PrivyHub_Look)"))
        assertTrue(la.contains("if (gradient) root.setBackgroundResource(R.drawable.look_screen_lift) else root.setBackgroundColor(Look.BACKGROUND)"))
        for (f in listOf("liftFor", "frameOn", "sheetOn")) {
            val b = body(la, f, "fun")
            assertTrue(f, b.contains("if (!gradient") || b.contains("if (gradient)"))
        }
        // lookInstall: 307ff5b8's, with the item 0's lines in place of the new ones
        val now = body(main, "lookInstall")
        val was = body(old("src/main/java/MainActivity.kt"), "lookInstall")
        assertEquals(was, now
            .replace("        la.liftOn(root)   // B450 (queue DS): with look_gradient, the background's faint lift in the top-left corner\n" +
                "        if (la.gradient) topControlBar.background = null else topControlBar.setBackgroundColor(lk.BACKGROUND)",
                "        root.setBackgroundColor(lk.BACKGROUND)\n        topControlBar.setBackgroundColor(lk.BACKGROUND)")
            .replace("        nowPlayingBar.setBackgroundResource(la.cardBackground())\n" +
                "        la.frameOn(previewPlayerHost)   // B450 (queue DS): the picture frame where no picture is drawn\n" +
                "        la.frameOn(gameSessionPreview)",
                "        nowPlayingBar.setBackgroundResource(R.drawable.look_card_background)"))
        // the fullscreen switch and the row's menu: 307ff5b8's with the one added call each
        val fs = body(main, "setFullscreenMode")
        assertEquals(body(old("src/main/java/MainActivity.kt"), "setFullscreenMode"), fs.replace(
            "\n        // B450 (queue DS): the background's lift not behind the movie's full screen (look_gradient on; else nothing)\n" +
                "        com.safeiot.privyhub.streaming.LookAndroid.liftFor(findViewById<ViewGroup>(android.R.id.content).getChildAt(0), fullscreen)\n", ""))
        val menu = body(main, "lookRowMenuShow")
        assertEquals(body(old("src/main/java/MainActivity.kt"), "lookRowMenuShow"), menu.replace(
            "\n            la.sheetOn((dialog as? com.google.android.material.bottomsheet.BottomSheetDialog)\n" +
                "                ?.findViewById(com.google.android.material.R.id.design_bottom_sheet))   // B450 (queue DS)", ""))
        assertTrue(LookGradient.on(null))
        assertFalse(LookGradient.on("0"))
    }

    @Test fun b450_and_b449_are_independent() {
        // each item reads only its own flag: the tiles' code never asks the gradient, the gradient's never the tiles'
        val tiles = body(la, "tileEven", "fun") + la.substring(la.indexOf("private class TileShown"), la.indexOf("fun tileEven(")) +
            body(main, "lookTileEven") + body(main, "lookTilesEvenRows")
        assertFalse(tiles.contains("gradient"))
        val grad = la.substring(la.indexOf("// ---- B450 (queue DS)"), la.indexOf("// ---- B441")) +
            la.lines().filter { it.contains("gradient") }.joinToString("\n")
        assertFalse(grad.contains("tilesEven") || grad.contains("TilesEven"))
        // the tile's background picker (B450) is set before and apart from the tile's drawing (B449)
        val build = body(main, "createSourceButton")
        assertTrue(build.indexOf("LookAndroid.tileBackground()") < build.indexOf("lookTileEven("))
    }

    @Test fun b450_drawables_only() {
        val grad = la.substring(la.indexOf("// ---- B450 (queue DS)"), la.indexOf("// ---- B441"))
        for (s in listOf("onDraw", "Bitmap", "Shader", "Canvas", "View(")) assertFalse(s, grad.contains(s))
        val te = body(la, "tileEven", "fun")
        for (s in listOf("Bitmap", "View(", "addView")) assertFalse(s, te.contains(s))
        // the game's own screens never take the look's theme (their activity sets none): no lift, no gradient there
        assertFalse(File("src/main/java/streaming/NativeStreamActivity.kt").readText().contains("applyTheme"))
    }
}
