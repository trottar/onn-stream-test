package com.safeiot.privyhub.streaming

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Queue DT, B451 (under `debug.privyhub.tiles_plain`, on unless `0`, only with `debug.privyhub.look` and
 * `debug.privyhub.tiles_even` on): no arrow and no "  >" on any tile. What a JVM test can show: the arrow's one branch,
 * the drawn words, the name's width, and that the rest is queue DS's (commit 7ea48846) line for line. What only the
 * devices show: the tiles as drawn. The names here are made up.
 */
class B451NoArrowOnTilesTest {
    private val main = File("src/main/java/MainActivity.kt").readText()
    private val la = File("src/main/java/streaming/LookAndroid.kt").readText()
    private val ds = "7ea48846"

    private fun git(vararg args: String): String {
        val p = ProcessBuilder(listOf("git") + args).redirectErrorStream(true).start()
        val out = p.inputStream.bufferedReader().readText()
        assertEquals("git ${args.joinToString(" ")}", 0, p.waitFor())
        return out
    }

    private fun old(path: String) = git("show", "$ds:PrivyHub/app/$path")

    private fun body(src: String, fn: String, kind: String = "private fun"): String {
        val at = src.indexOf("$kind $fn(")
        assertTrue("no $fn", at >= 0)
        val ends = listOf("\n    private fun ", "\n    // ---- ", "\n    /**", "\n    fun ", "\n    private class ")
            .map { src.indexOf(it, at + 10) }.filter { it >= 0 }
        return src.substring(at, ends.minOrNull() ?: src.length)
    }

    private fun shown(src: String): String {
        val b451 = src.indexOf("    /** B451 (queue DT): the list's")
        return src.substring(src.indexOf("private class TileShown"), if (b451 >= 0) b451 else src.indexOf("    /**\n     * B449: a tile drawn even"))
    }

    private val callLine = "        la.tilePlainLeftAsWas(button, node.nodeType, guideListPage)   // B451 (queue DT): no \"  >\" there either (tiles_plain on)\n"
    private fun leftAsWasBlock(src: String) = src.substring(src.indexOf("    /** B451 (queue DT): the list's"), src.indexOf("    /**\n     * B449: a tile drawn even"))

    private val dsLine = "        if (TilesEven.opensList(nodeType, button.text.toString())) {"
    private val dtLine = "        if (TilesPlain.arrowDrawn(tilesPlain, TilesEven.opensList(nodeType, button.text.toString()))) {   // B451 (queue DT)"

    @Test fun no_tile_draws_an_arrow_list_or_item() {
        // with the item on: neither a list's tile nor an item's tile draws the arrow
        assertFalse(TilesPlain.arrowDrawn(true, true))
        assertFalse(TilesPlain.arrowDrawn(true, false))
        // the arrow is set in one place only, behind that test; nothing else in the tile's drawing sets a drawable
        val te = body(la, "tileEven", "fun")
        assertEquals(1, Regex("setCompoundDrawables").findAll(te).count())
        assertTrue(te.indexOf(dtLine) in 0 until te.indexOf("setCompoundDrawablesWithIntrinsicBounds"))
        assertFalse(shown(la).contains("setCompoundDrawables"))
    }

    @Test fun no_tiles_drawn_words_end_in_the_arrow() {
        for (t in listOf("GAMES" + TilesEven.ARROW_SUFFIX, "A MADE UP LIST (12)" + TilesEven.ARROW_SUFFIX)) {
            val p = TilesEven.parts("category", t)
            assertTrue(p.arrow)
            assertFalse(p.name, p.name.trimEnd().endsWith(">"))
        }
        assertFalse(TilesEven.parts("game", "Made Up Session").name.endsWith(">"))
        // the "  >" stays in what is shown only under the span that draws it as nothing
        val s = shown(la)
        assertTrue(s.contains("sb.append(TilesEven.ARROW_SUFFIX)\n                sb.setSpan(Unseen(), at, sb.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)"))
        assertEquals(1, Regex("ARROW_SUFFIX").findAll(s).count())
        assertTrue(la.contains("override fun getSize(paint: Paint, text: CharSequence, start: Int, end: Int, fm: Paint.FontMetricsInt?): Int = 0"))
    }

    @Test fun on_every_class_the_same_drawing() {
        // one tile code for every class: no class test in the tile's drawing; every page's tiles go through it
        val code = body(la, "tileEven", "fun") + shown(la) + body(main, "lookTileEven")
        for (w in listOf("lookIsTv", "castDeviceClass", "BuildIdentity.TV", "HANDHELD", "useHandheldGameScreen")) assertFalse(w, code.contains(w))
        assertTrue(body(main, "createSourceButton").contains("lookTileEven(button, node, isTvGuideListPage, layoutParams)"))
    }

    @Test fun the_name_has_the_whole_width_inside_the_insets() {
        // the name is measured on the width less the insets and less whatever drawable stands at the right: with no
        // arrow set, that is nothing (compoundPaddingRight == paddingRight)
        assertTrue(shown(la).contains("- (view.compoundPaddingRight - view.paddingRight)"))
        // and no drawable is set at the right when the item is on (the arrow's branch is the only one)
        assertFalse(TilesPlain.arrowDrawn(true, true))
    }

    @Test fun a_screen_reader_hears_todays_words() {
        // the text is never set by the tile's drawing, and what is shown is queue DS's transformation unchanged
        val te = body(la, "tileEven", "fun")
        assertFalse(Regex("button\\.text\\s*=").containsMatchIn(te))
        assertFalse(te.contains("contentDescription"))
        val was = old("src/main/java/streaming/LookAndroid.kt")
        assertEquals(shown(was), shown(la))
    }

    @Test fun the_order_and_count_of_tiles_and_the_titles_arrow_are_queue_dss() {
        val was = old("src/main/java/MainActivity.kt")
        for (f in listOf("renderCurrentPage", "createSourceButton", "buildBreadcrumb", "lookTilesEvenRows"))
            assertEquals(f, body(was, f), body(main, f))
        // the activity: queue DS's but for one call (Live's result lists, below)
        assertEquals(was, main.replace(callLine, ""))
        assertTrue(body(main, "buildBreadcrumb").contains("\"  >  \""))
    }

    @Test fun tiles_plain_0_is_queue_dss_tiles() {
        assertTrue(TilesPlain.arrowDrawn(false, true))
        assertFalse(TilesPlain.arrowDrawn(false, false))
        val was = old("src/main/java/streaming/LookAndroid.kt")
        assertEquals(body(was, "tileEven", "fun"), body(la, "tileEven", "fun").replace(dtLine, dsLine))
        // the rest of the file: queue DS's but for the item's declaration, its one branch and its Live block
        val back = la.replace(leftAsWasBlock(la), "").replace(dtLine, dsLine).replace(
            "\n    /** B451 (queue DT): no arrow on any tile (only with the even tiles; `debug.privyhub.tiles_plain` 0 = queue DS's arrow). */\n" +
                "    val tilesPlain: Boolean by lazy { TilesPlain.active(tilesEven, TilesPlain.fromSystem()) }\n", "")
        assertEquals(was, back)
        // Live's block returns at once with the item 0 (and so with tiles_even 0 or look 0)
        assertTrue(body(la, "tilePlainLeftAsWas", "fun").contains("if (!tilesPlain || !leftAsWas || !TilesEven.opensList(nodeType, button.text.toString())) return"))
        assertTrue(TilesPlain.on(null)); assertTrue(TilesPlain.on("1")); assertFalse(TilesPlain.on("0")); assertFalse(TilesPlain.on(" 0 "))
    }

    @Test fun tiles_even_0_or_look_0_no_change_from_this_item() {
        assertFalse(TilesPlain.active(false, true))
        assertFalse(TilesPlain.active(TilesEven.active(false, true), true))
        assertFalse(TilesPlain.active(TilesEven.active(true, false), true))
        assertTrue(TilesPlain.active(TilesEven.active(true, true), true))
        // the tile's drawing returns before the arrow's branch unless the even tiles are on
        val te = body(la, "tileEven", "fun")
        assertTrue(te.indexOf("if (!tilesEven) return") in 0 until te.indexOf(dtLine))
        assertTrue(BuildIdentity.DEBUG_PROPERTIES.contains(TilesPlain.PROPERTY))
        assertEquals("debug.privyhub.tiles_plain", TilesPlain.PROPERTY)
    }

    @Test fun lives_result_lists_lose_the_arrow_too_and_nothing_else() {
        // queue DS leaves these pages as they were; the item draws their list tiles' "  >" as nothing there too
        val lte = body(main, "lookTileEven")
        assertTrue(lte.indexOf("la.tilePlainLeftAsWas(button, node.nodeType, guideListPage)") in 0 until lte.indexOf("if (!la.tilesEven || guideListPage) return"))
        val f = body(la, "tilePlainLeftAsWas", "fun")
        // only the shown letters: no height, gravity, lines, padding, drawable, text or description is set
        for (w in listOf("height", "gravity", "maxLines", "setPadding", "setCompoundDrawables", "button.text =", "contentDescription"))
            assertFalse(w, f.contains(w))
        val block = leftAsWasBlock(la)
        // every letter kept (the list's capitals as the builder made them), the suffix under the zero-width span only
        assertTrue(block.contains("if (caps) raw.uppercase(view.resources.configuration.locales[0]) else raw"))
        assertTrue(block.contains("sb.setSpan(Unseen(), sb.length - TilesEven.ARROW_SUFFIX.length, sb.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)"))
        assertFalse(block.contains("append"))
        assertFalse(block.contains("setText"))
    }
}
