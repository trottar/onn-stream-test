package com.safeiot.privyhub.streaming

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Queue DQ, B439-B447 (under `debug.privyhub.look`, on unless `0`): the look. The rules' section 6 checks that a JVM
 * test can make -- the palette's contrasts, no white on cyan, the TV's margins by arithmetic, every button with words,
 * the banner and the manifest -- and, per item, that with the look `0` the app draws as the build before this queue
 * (the commit c3e5324f): every look call is behind the property, and the boxes' code is that commit's byte for byte.
 * What a screen looks like, the focus after an arrow press as drawn, and the timings: only the devices show.
 */
class B439B447LookTest {
    private val main = File("src/main/java/MainActivity.kt").readText()
    private val la = File("src/main/java/streaming/LookAndroid.kt").readText()
    private val res = File("src/main/res")
    private val before = "c3e5324f"

    private fun git(vararg args: String): String {
        val p = ProcessBuilder(listOf("git") + args).redirectErrorStream(true).start()
        val out = p.inputStream.bufferedReader().readText()
        assertEquals("git ${args.joinToString(" ")}", 0, p.waitFor())
        return out
    }

    private fun old(path: String) = git("show", "$before:PrivyHub/app/$path")

    private fun body(src: String, fn: String): String {
        val at = src.indexOf("private fun $fn(")
        assertTrue("no $fn", at >= 0)
        val ends = listOf("\n    private fun ", "\n    // ---- ").map { src.indexOf(it, at + 10) }.filter { it >= 0 }
        return src.substring(at, ends.minOrNull() ?: src.length)
    }

    // ---- section 6.1-6.3: the palette ------------------------------------------------------------------------------

    @Test fun every_text_colour_4_5_to_1_or_better() {
        for (p in Look.TEXT_PAIRS) {
            val c = Look.contrast(p.fg, p.bg)
            assertTrue("${p.name} on ${Integer.toHexString(p.bg)}: $c", c >= if (p.large) 3.0 else 4.5)
        }
        // the rules' own figures, as a check on the formula: main 14.75, secondary 7.26, cyan 13.95 on the background
        assertEquals(14.75, Look.contrast(Look.TEXT_MAIN, Look.BACKGROUND), 0.1)
        assertEquals(7.26, Look.contrast(Look.TEXT_SECONDARY, Look.BACKGROUND), 0.1)
        assertEquals(13.95, Look.contrast(Look.ACCENT, Look.BACKGROUND), 0.1)
    }

    @Test fun every_outline_and_the_focus_outline_3_to_1_or_better() {
        for (p in Look.OUTLINE_PAIRS) assertTrue(p.name, Look.contrast(p.fg, p.bg) >= 3.0)
        // the old outline was under the floor; the look's replaces it
        assertTrue(Look.contrast(0xFF505050.toInt(), Look.BACKGROUND) < 3.0)
        assertEquals(Look.OUTLINE, Look.REPLACES[0xFF505050.toInt()])
        assertEquals(Look.ACCENT, Look.REPLACES[0xFF00C2FF.toInt()])
    }

    @Test fun no_white_text_on_cyan_anywhere() {
        assertTrue(Look.contrast(Look.WHITE, Look.ACCENT) < 1.5)   // why: 1.41:1
        assertEquals(Look.BACKGROUND, Look.ON_ACCENT)
        val sel = File(res, "color/look_button_text.xml").readText()
        assertTrue(sel.contains("android:state_selected=\"true\" android:color=\"@color/look_on_accent\""))
        assertTrue(File(res, "color/look_main_text.xml").readText().contains("@color/look_on_accent"))
        // every cyan fill in the look's drawables is drawn with the near-black words: the main button's colour list,
        // the selected state's; no code of the look sets white words
        val look = main.substring(main.indexOf("private fun lookInstall("), main.indexOf("// ---- B429 (queue DM)"))
        for (s in listOf(look, la)) {
            assertFalse(s.contains("Color.WHITE"))
            assertFalse(s.contains("0xFFFFFFFF"))
        }
        assertTrue(body(main, "lookMainButton").contains("R.color.look_main_text"))
    }

    @Test fun the_palette_resources_are_the_rules_values() {
        val xml = File(res, "values/look_colors.xml").readText()
        fun hex(name: String) = Regex("name=\"$name\">#([0-9A-F]{8})<").find(xml)!!.groupValues[1].toLong(16).toInt()
        assertEquals(Look.BACKGROUND, hex("look_background"))
        assertEquals(Look.SURFACE_1, hex("look_surface_1"))
        assertEquals(Look.TEXT_MAIN, hex("look_text_main"))
        assertEquals(Look.TEXT_SECONDARY, hex("look_text_secondary"))
        assertEquals(Look.TEXT_DISABLED, hex("look_text_disabled"))
        assertEquals(Look.ACCENT, hex("look_accent"))
        assertEquals(Look.ON_ACCENT, hex("look_on_accent"))
        assertEquals(Look.OUTLINE, hex("look_outline"))
        // no lilac: the theme names every Material colour role from the palette, with no dynamic colour
        val theme = File(res, "values/look_themes.xml").readText()
        assertTrue(theme.contains("parent=\"Theme.Material3.Dark.NoActionBar\""))
        for (role in listOf("colorPrimary", "colorSecondary", "colorTertiary", "colorSurface", "colorPrimaryContainer"))
            assertTrue(role, theme.contains("<item name=\"$role\">@color/look_"))
        assertFalse(File("src/main").walkTopDown().filter { it.extension == "kt" }.any { it.readText().contains("DynamicColors") })
        assertTrue(theme.contains("android:statusBarColor\">@color/look_background"))
        assertTrue(theme.contains("android:navigationBarColor\">@color/look_background"))
    }

    // ---- section 6.4: the TV's margins ----------------------------------------------------------------------------

    @Test fun the_tv_tiles_and_top_row_inside_the_margins_when_grown() {
        // today's three columns, fitted: the grid padded by the side margin, each tile with 6 dp margins
        val w = Look.tvTileWidthDp(Look.TV_CANVAS_W_DP, 3, 0, 6)
        for (col in 0 until 3) {
            val left = Look.TV_SIDE_DP + col * (w + 12) + 6f
            assertTrue("column $col", Look.insideTvMargins(left, 100f, left + w, 178f))
        }
        // the build before this queue: 300-dp tiles reach past the margin (why the look fits them)
        assertFalse(Look.insideTvMargins(12f + 2 * 312 + 6f, 100f, 12f + 2 * 312 + 306f, 178f))
        // the top row: BACK at the left, REFRESH SETTINGS STOP at the right, 50 dp tall from 29 dp down
        val pad = (Look.TV_SIDE_DP + Look.TV_GROW_ROOM_DP).toFloat()
        val right = Look.TV_CANVAS_W_DP - pad
        assertTrue(Look.insideTvMargins(right - 104f, 29f, right, 79f))   // STOP
        assertTrue(Look.insideTvMargins(pad, 29f, pad + 104f, 79f))       // BACK
        // the rows: full width less their side margin, grown
        val row = Look.TV_ROW_SIDE_DP.toFloat()
        assertTrue(Look.insideTvMargins(row, 90f, Look.TV_CANVAS_W_DP - row, 140f))
        assertFalse(Look.insideTvMargins(Look.TV_SIDE_DP + 6f, 90f, Look.TV_CANVAS_W_DP - Look.TV_SIDE_DP - 6f, 140f))
        assertTrue(main.contains("dp(com.safeiot.privyhub.streaming.Look.TV_ROW_SIDE_DP) else gap * 4"))
        assertTrue(main.contains("topControlBar.setPadding(bar, tb, bar, topControlBar.paddingBottom)"))
    }

    @Test fun the_highlight_is_an_outline_and_a_growth_and_a_lighter_surface() {
        assertTrue(Look.FOCUS_SCALE in 1.03f..1.05f)
        assertTrue(Look.FOCUS_OUTLINE_DP >= 2)
        for (name in listOf("look_button_background", "look_tile_background", "look_row_background", "look_list_selector")) {
            val x = File(res, "drawable/$name.xml").readText()
            val focused = x.substringAfter("<item android:state_focused=\"true\">").substringBefore("</item>")
            assertTrue(name, focused.contains("android:width=\"3dp\" android:color=\"@color/look_accent\""))
            assertTrue(name, focused.contains("@color/look_surface_2"))
            assertTrue(name, x.indexOf("state_pressed") < x.indexOf("state_focused"))   // pressed shows first
        }
        val grow = File(res, "animator/look_focus_grow.xml").readText()
        assertTrue(grow.contains("android:valueTo=\"${Look.FOCUS_SCALE}\""))
    }

    // ---- section 6.5: the focus --------------------------------------------------------------------------------

    @Test fun the_look_never_moves_the_focus_by_itself_and_adds_no_key_handling() {
        // one focused view after every arrow press is the platform's, from the views the code makes: the look adds no
        // focusable view to a screen, no key listener, and asks for the focus only where the list's box did (its
        // first button when the row's menu opens)
        assertFalse(la.contains("requestFocus"))
        assertFalse(la.contains("setOnKeyListener"))
        assertFalse(la.contains("isFocusable ="))
        val look = main.substring(main.indexOf("private fun lookInstall("), main.indexOf("// ---- B429 (queue DM)"))
        assertEquals(1, Regex("requestFocus\\(").findAll(look).count())
        assertTrue(look.contains("if (tv) buttons.getOrNull(com.safeiot.privyhub.streaming.RowMenu.firstFocus(items))?.requestFocus()"))
        assertFalse(look.contains("setOnKeyListener"))
    }

    // ---- section 6.6: words on every button ------------------------------------------------------------------------

    @Test fun every_button_of_the_look_has_words() {
        for (item in RowMenu.Item.values()) assertTrue(item.label.isNotBlank())
        val box = body(main, "lookRowMenuShow")
        assertTrue(box.contains("text = item.label"))
        assertTrue(box.contains("text = com.safeiot.privyhub.streaming.RowMenu.Item.CANCEL.label"))
        for (s in listOf(main, la)) assertFalse(s.contains("ImageButton("))
    }

    // ---- section 6.7 / B439: the banner, the icon, the manifest ----------------------------------------------------

    @Test fun the_banner_is_320_by_180_and_the_manifest_names_it() {
        fun size(f: File): Pair<Int, Int> {
            val b = f.readBytes()
            fun i(o: Int) = (b[o].toInt() and 0xFF shl 24) or (b[o + 1].toInt() and 0xFF shl 16) or
                (b[o + 2].toInt() and 0xFF shl 8) or (b[o + 3].toInt() and 0xFF)
            return i(16) to i(20)
        }
        assertEquals(320 to 180, size(File(res, "drawable-xhdpi/banner.png")))
        assertEquals(480 to 270, size(File(res, "drawable-xxhdpi/banner.png")))
        assertEquals(640 to 360, size(File(res, "drawable-xxxhdpi/banner.png")))
        val m = File("src/main/AndroidManifest.xml").readText()
        assertTrue(m.contains("android:banner=\"@drawable/banner\""))
        // nothing else in the manifest changed
        assertEquals(old("src/main/AndroidManifest.xml"), m.replace("        android:banner=\"@drawable/banner\"\n", ""))
    }

    @Test fun the_adaptive_icon_layers_resolve() {
        for (name in listOf("ic_launcher", "ic_launcher_round")) {
            val x = File(res, "mipmap-anydpi-v26/$name.xml").readText()
            for (layer in listOf("background", "foreground", "monochrome")) {
                val d = Regex("<$layer android:drawable=\"@drawable/([a-z_]+)\"").find(x)!!.groupValues[1]
                assertTrue("$name $layer", File(res, "drawable/$d.xml").exists())
            }
        }
        val m = File("src/main/AndroidManifest.xml").readText()
        assertTrue(m.contains("android:icon=\"@mipmap/ic_launcher\"") && m.contains("android:roundIcon=\"@mipmap/ic_launcher_round\""))
        for (d in listOf("mdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi"))
            assertTrue(File(res, "mipmap-$d/ic_launcher.webp").exists() && File(res, "mipmap-$d/ic_launcher_round.webp").exists())
    }

    @Test fun the_vectors_inflate_on_the_lowest_android_and_the_licence_ships() {
        // minSdk 24: fillType (API 24) is the newest attribute the vectors use; no gradient, no aapt inline resource
        assertTrue(File("build.gradle.kts").readText().contains("minSdk = 24"))
        for (n in listOf("privyhub_wordmark", "privyhub_icon", "privyhub_mark", "ic_launcher_foreground",
                "ic_launcher_monochrome", "ic_launcher_background")) {
            val x = File(res, "drawable/$n.xml").readText()
            assertFalse(n, x.contains("<gradient") || x.contains("aapt:attr"))
            val attrs = Regex("android:([a-zA-Z]+)=").findAll(x).map { it.groupValues[1] }.toSet()
            assertTrue("$n $attrs", attrs.all { it in setOf("width", "height", "viewportWidth", "viewportHeight",
                "fillColor", "fillType", "pathData", "strokeColor", "strokeWidth", "name", "translateX", "translateY",
                "scaleX", "scaleY", "pivotX", "pivotY", "drawable", "color", "fillAlpha", "tint") })
        }
        assertTrue(File("src/main/assets/inter_license_ofl.txt").readText().contains("SIL OPEN FONT LICENSE"))
        assertTrue(File("src/main/java/OpenSourceNoticesActivity.kt").readText().contains("inter_license_ofl.txt"))
        for (f in listOf("inter_regular.otf", "inter_semibold.otf", "inter_bold.otf")) assertTrue(File(res, "font/$f").length() > 10_000)
    }

    // ---- section 6.8: the look off draws as before, one test an item ------------------------------------------------

    @Test fun property_reads_on_unless_0_and_is_listed() {
        assertTrue(Look.on(null)); assertTrue(Look.on("")); assertTrue(Look.on("1")); assertFalse(Look.on("0")); assertFalse(Look.on(" 0 "))
        assertTrue(BuildIdentity.DEBUG_PROPERTIES.contains(Look.PROPERTY))
        assertEquals("debug.privyhub.look", Look.PROPERTY)
    }

    @Test fun b440_off_the_theme_and_drawables_as_before() {
        // queue DS (B450) picks the gradient's theme or this one, both only with the look on
        assertTrue(la.contains("if (on) activity.setTheme(if (gradient) R.style.Theme_PrivyHub_Look_Gradient else R.style.Theme_PrivyHub_Look)"))
        assertTrue(la.contains("if (on) R.drawable.look_button_background else R.drawable.mode_button_background"))
        assertTrue(la.contains("if (on) R.color.look_button_text else R.color.mode_button_text"))
        assertTrue(la.contains("if (on) (if (gradient) R.drawable.look_tile_background_g else R.drawable.look_tile_background) else R.drawable.mode_button_background"))
        assertTrue(la.contains("if (on) (if (gradient) R.drawable.look_row_background_g else R.drawable.look_row_background) else R.drawable.mode_button_background"))
        // the old theme, colours, drawables and layout: untouched files
        for (f in listOf("values/themes.xml", "values-night/themes.xml", "values/colors.xml", "drawable/mode_button_background.xml",
                "color/mode_button_text.xml", "layout/activity_main.xml"))
            assertEquals(f, old("src/main/res/$f"), File(res, f).readText())
        assertTrue(main.indexOf("LookAndroid.applyTheme(this)") < main.indexOf("super.onCreate(savedInstanceState)"))
        assertTrue(body(main, "lookMainButton").contains("if (b == null || !com.safeiot.privyhub.streaming.LookAndroid.on) return"))
    }

    @Test fun b441_off_no_typeface_set() {
        assertTrue(la.contains("fun styleTree(root: View) {\n        if (!on) return"))
        assertTrue(la.contains("fun keepStyled(root: View) {\n        if (!on) return"))
        // with the look on, every text: the theme's family is Inter, and the walk sets Inter on any other face
        val theme = File(res, "values/look_themes.xml").readText()
        assertEquals(3, Regex("<item name=\"android:fontFamily\">@font/inter</item>").findAll(theme).count())
        assertTrue(la.contains("if (!isInter(root.typeface))"))
    }

    @Test fun b442_off_the_plain_title() {
        assertTrue(body(main, "lookInstall").contains("if (!la.on) return"))
        // the wordmark only from lookInstall (at once and on the title's change); nowhere else
        assertEquals(2, Regex("lookWordmarkShow\\(\\)").findAll(body(main, "lookInstall")).count())
        assertEquals(3, Regex("lookWordmarkShow\\(\\)").findAll(main).count())
        assertTrue(Look.wordmarkFor("PrivyHub")); assertFalse(Look.wordmarkFor("Games")); assertFalse(Look.wordmarkFor(null))
        val show = body(main, "lookWordmarkShow")
        assertTrue(show.contains("breadcrumbText.contentDescription = lk.PLAIN_TITLE"))   // a screen reader keeps the words
        assertFalse(show.contains("breadcrumbText.text ="))                                // the words never changed
        assertFalse(show.contains("visibility"))                                           // the compact top row's to decide
    }

    @Test fun b443_off_the_tiles_and_rows_as_before() {
        assertTrue(body(main, "lookTvMargins").contains("LookAndroid.on && lookIsTv()"))
        assertTrue(main.contains("        } else {\n            layoutParams.width =\n                dp(300)\n        }"))
        assertTrue(la.contains("if (root.isFocusable && root.getTag(R.id.look_grow) == null"))
    }

    @Test fun b444_the_rows_label_and_the_menus_actions() {
        val g = Look.rowParts(PlayingLines.KIND_GAME, PlayingLines.words("Tablet", true))
        assertEquals(Look.RowParts("GAME", "Playing on Tablet", "SWITCH HERE"), g)
        val m = Look.rowParts(PlayingLines.KIND_MOVIE, PlayingLines.words("TV", false))
        assertEquals(Look.RowParts("MOVIE", "Playing on TV", ""), m)
        // one line when it fits; the action under the name only when it cannot fit (the label never moves)
        assertFalse(Look.actionUnder(60f, 300f, 140f, 10f, 600f))
        assertTrue(Look.actionUnder(60f, 300f, 140f, 10f, 400f))
        assertFalse(Look.actionUnder(60f, 300f, 0f, 10f, 100f))
        // the row's words as before when off: the line's text set first, the label only behind the look
        val words = body(main, "playingLinesRowWords")
        assertTrue(words.indexOf("row.text = line.text") < words.indexOf("if (com.safeiot.privyhub.streaming.LookAndroid.on)"))
        // the menu: the same items in the same order, each press the same rowMenuDo; Switch here the one cyan fill
        val show = body(main, "rowMenuShow")
        assertTrue(show.contains("if (com.safeiot.privyhub.streaming.LookAndroid.on) { lookRowMenuShow(line, items); return }"))
        assertEquals(old("src/main/java/MainActivity.kt").let { body(it, "rowMenuShow") },
            show.replace("        if (com.safeiot.privyhub.streaming.LookAndroid.on) { lookRowMenuShow(line, items); return }   // B444 (queue DQ)\n", "")
                // B448 (queue DR): the title with the thing's name, only when it is known (B448RowNameTest); taken out
                .replace("        val named = com.safeiot.privyhub.streaming.RowName.titleLines(line)   // B448 (queue DR): null = as before\n", "")
                .replace("            .let { b -> if (named != null) b.setCustomTitle(rowNameTitleView(b.context, named, false))\n" +
                    "                else b.setTitle(com.safeiot.privyhub.streaming.RowMenu.title(line)) }\n",
                    "            .setTitle(com.safeiot.privyhub.streaming.RowMenu.title(line))\n"))
        val box = body(main, "lookRowMenuShow")
        assertTrue(box.contains("for ((i, item) in items.withIndex())"))
        assertTrue(box.contains("dialog.dismiss()\n                    rowMenuDo(line, item)"))
        assertTrue(box.contains("setOnClickListener { dialog.dismiss() }"))   // Cancel: closes, as before
        assertTrue(box.indexOf("for ((i, item)") < box.indexOf("val cancel = Button("))   // Cancel last
        assertEquals(0, Look.mainIndex(Look.Box.ROW_MENU, RowMenu.items(PlayingLines.KIND_GAME, true).map { it.label }))
        assertEquals(-1, Look.mainIndex(Look.Box.ROW_MENU, RowMenu.items(PlayingLines.KIND_GAME, false).map { it.label }))
        assertEquals(0, Look.mainIndex(Look.Box.ROW_MENU, RowMenu.items(PlayingLines.KIND_MOVIE, true).map { it.label }))
        assertEquals(-1, Look.mainIndex(Look.Box.OTHER, listOf("OK", "Cancel")))
        assertEquals(RowMenu.Action.GameSwitch, RowMenu.action(PlayingLines.Line(PlayingLines.KIND_GAME, "TV", "", true), RowMenu.Item.SWITCH_HERE))
    }

    @Test fun b444_the_other_boxes_are_the_code_before_byte_for_byte() {
        val was = old("src/main/java/MainActivity.kt")
        // the End box, the slot lists, the automatic save's offer, the refusal and notice boxes: restyled by the
        // look's dialog theme only; their code (words, order, each button's action and request) is unchanged
        for (fn in listOf("showGameEndDialog", "showGameEndDialogWith", "showGameSlotDialog", "showGameSlotDialogResolved",
                "rowMenuDo", "rowMenuRemote", "movieMoveOnNotice", "movieMoveSwitchHere", "playingLinesPress",
                "rowMenuClose"))
            assertEquals(fn, body(was, fn), body(main, fn))
        // the game's launch box: the same, with the first way to play (Start Fresh) drawn as the main action
        val launch = body(main, "showGameLaunchModeDialog")
        assertEquals(body(was, "showGameLaunchModeDialog"), launch.replace(
            "            .also { lookMainButton(it.getButton(android.content.DialogInterface.BUTTON_POSITIVE)) }   // B440: Start Fresh\n", ""))
        // the card's SAVE / LOAD / END: only their drawable and words' colour go through the look
        val card = body(main, "createGameSessionActionButton")
        assertEquals(body(was, "createGameSessionActionButton"), card
            .replace("com.safeiot.privyhub.streaming.LookAndroid.buttonText()", "R.color.mode_button_text")
            .replace("com.safeiot.privyhub.streaming.LookAndroid.buttonBackground()", "R.drawable.mode_button_background"))
    }

    @Test fun b445_off_the_tiles_words_and_drawable_as_before() {
        val tile = body(main, "createSourceButton")
        assertTrue(tile.contains("if (com.safeiot.privyhub.streaming.LookAndroid.on) {\n            button.text = com.safeiot.privyhub.streaming.LookAndroid.tileText(this, button.text)"))
        assertTrue(tile.contains("com.safeiot.privyhub.streaming.LookAndroid.tileBackground()"))
        // which tiles exist and their order: the page's code unchanged
        val was = old("src/main/java/MainActivity.kt")
        // queue DS (B449) adds one call after the loop, which returns at once unless the look and tiles_even are on
        assertEquals(body(was, "renderCurrentPage"), body(main, "renderCurrentPage").replace(
            "\n        lookTilesEvenRows(tvGuideListPage)   // B449 (queue DS): every tile of the screen at one height (look and tiles_even on)\n", ""))
        assertEquals(1, Regex("tileText\\(").findAll(main).count())
    }

    @Test fun b446_off_nothing_and_on_no_added_wait() {
        assertTrue(la.contains("fun stageMark(v: TextView) {\n        if (!on) return"))
        // the stream screen: the same code with one added call (the mark on the overlay's own view); no wait, no new
        // point at which anything is shown or hidden
        val was = old("src/main/java/streaming/NativeStreamActivity.kt")
        val now = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        val added = now.lines().filter { it !in was.lines().toSet() }.map { it.trim() }
        assertEquals(listOf("// B446 (queue DQ): the between-screen's words in Inter with the small icon mark above them, on the same view",
            "// (it goes when the overlay goes, at the same points; no call, wait or word changed; 0: as before)",
            "LookAndroid.stageMark(stabilizationOverlay)"), added)
        assertEquals(was.lines().size + 3, now.lines().size)
        val stage = la.substring(la.indexOf("fun stageMark("), la.indexOf("fun dp("))
        for (w in listOf("postDelayed", "sleep", "Handler", "visibility")) assertFalse(w, stage.contains(w))
        assertTrue(Look.markOn(true, true)); assertFalse(Look.markOn(false, true)); assertFalse(Look.markOn(true, false))
    }
}
