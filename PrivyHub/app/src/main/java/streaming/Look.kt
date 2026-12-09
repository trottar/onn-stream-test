package com.safeiot.privyhub.streaming

/**
 * Queue DQ, B439-B447 (under `debug.privyhub.look`, on unless `0`): the look of docs/brand/design/APP_LOOK_RULES.md,
 * at the user's word of 12-08 ("Now that this seemless transfer is working, I think we can implement the logo and
 * redesign we discussed before"; on the concept picture: "Make sure game and movie are specified in banner").
 *
 * The look changes how things are drawn and nothing else: no control gains, loses or changes an action; the order of
 * every box's buttons is the code's as before; the stream's own screen with its picture stays pure black around it.
 * With the property `0` the app draws exactly as the build before this queue ([on] false: no theme, typeface,
 * drawable, layout or wordmark of the look is used anywhere). The launcher icon and the TV banner are the build's
 * (B439): the manifest cannot choose them at run time.
 *
 * This file holds the pure rules (the palette and its contrasts, the TV's margins and growth, the row's label, the
 * main action of a box), so the JVM tests can check them; [LookAndroid] applies them to the views.
 */
object Look {
    const val PROPERTY = "debug.privyhub.look"

    fun on(value: String?): Boolean = value?.trim() != "0"

    fun fromSystem(): Boolean = on(try {
        Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            .invoke(null, PROPERTY) as? String
    } catch (_: Throwable) {
        null
    })

    // ---- B440: the palette (rules section 2); res/values/look_colors.xml holds the same values ------------------
    const val BACKGROUND = 0xFF0B0B0F.toInt()
    const val SURFACE_1 = 0xFF1A1A20.toInt()
    const val SURFACE_2 = 0xFF26262E.toInt()
    const val TEXT_MAIN = 0xDEFFFFFF.toInt()        // white at 87 %
    const val TEXT_SECONDARY = 0x99FFFFFF.toInt()   // white at 60 %
    const val TEXT_DISABLED = 0x61FFFFFF.toInt()    // white at 38 %
    const val ACCENT = 0xFF00F0FF.toInt()           // the logo's cyan: focus, selected, the one main action
    const val ON_ACCENT = 0xFF0B0B0F.toInt()        // words on a cyan fill: never white
    const val OUTLINE = 0xFF7A7A85.toInt()          // an ordinary button's outline (3:1 or better)
    const val WARNING = 0xFFFF5252.toInt()          // as today
    const val CAUTION = 0xFFFFC107.toInt()          // as today
    const val WHITE = 0xFFFFFFFF.toInt()

    /** The colours the build before this queue used and what each becomes with the look (rules section 2). */
    val REPLACES = mapOf(
        0xFF00C2FF.toInt() to ACCENT,      // the old selected blue becomes the logo's cyan
        0xFF505050.toInt() to OUTLINE,     // the old outline (about 2.5:1) raised to 3:1 or better
        0xFF282828.toInt() to BACKGROUND,  // an ordinary button: an outline with its words on the background
        0xFF000000.toInt() to BACKGROUND,
        0xFF0E0E0E.toInt() to BACKGROUND,
        0xFF171717.toInt() to SURFACE_1,
    )

    /** A colour over a background (alpha composited), as drawn. */
    fun over(fg: Int, bg: Int): Int {
        val a = (fg ushr 24 and 0xFF) / 255.0
        fun ch(s: Int) = ((fg shr s and 0xFF) * a + (bg shr s and 0xFF) * (1 - a)).let { Math.round(it).toInt() }
        return (0xFF shl 24) or (ch(16) shl 16) or (ch(8) shl 8) or ch(0)
    }

    private fun lum(c: Int): Double {
        fun lin(v: Int): Double {
            val s = v / 255.0
            return if (s <= 0.03928) s / 12.92 else Math.pow((s + 0.055) / 1.055, 2.4)
        }
        return 0.2126 * lin(c shr 16 and 0xFF) + 0.7152 * lin(c shr 8 and 0xFF) + 0.0722 * lin(c and 0xFF)
    }

    /** WCAG contrast of [fg] drawn over [bg] (both ARGB; [bg] opaque). */
    fun contrast(fg: Int, bg: Int): Double {
        val a = lum(over(fg, bg))
        val b = lum(bg)
        return (maxOf(a, b) + 0.05) / (minOf(a, b) + 0.05)
    }

    /** Every text colour of the look on every surface it is drawn on (fg, bg, large?). Disabled text is exempt. */
    data class Pair(val name: String, val fg: Int, val bg: Int, val large: Boolean = false)

    val TEXT_PAIRS: List<Pair> = listOf(BACKGROUND, SURFACE_1, SURFACE_2).flatMap { bg ->
        listOf(Pair("main", TEXT_MAIN, bg), Pair("secondary", TEXT_SECONDARY, bg), Pair("accent words", ACCENT, bg),
            Pair("warning", WARNING, bg), Pair("caution", CAUTION, bg))
    } + listOf(Pair("words on cyan", ON_ACCENT, ACCENT))

    /** Every outline of a control and the focus outline, against what it stands on (and replaces). */
    val OUTLINE_PAIRS: List<Pair> = listOf(
        Pair("button outline on background", OUTLINE, BACKGROUND),
        Pair("button outline on surface 1", OUTLINE, SURFACE_1),
        Pair("label outline on surface 1", OUTLINE, SURFACE_1),
        Pair("focus outline on surface 2", ACCENT, SURFACE_2),
        Pair("focus outline against the background around it", ACCENT, BACKGROUND),
        Pair("focus outline against the surface it replaces", ACCENT, SURFACE_1),
        // the main action's focus ring: a light band outside the cyan fill, against the dark it is drawn on
        Pair("main action's focus ring on the background", TEXT_MAIN, BACKGROUND),
        Pair("main action's focus ring on surface 1", TEXT_MAIN, SURFACE_1),
        Pair("a focused selected tile's ring on surface 2", TEXT_MAIN, SURFACE_2),
    )

    // ---- B443: the TV's highlight and margins (rules section 3) --------------------------------------------------
    const val FOCUS_SCALE = 1.04f
    const val FOCUS_OUTLINE_DP = 3
    const val TV_CANVAS_W_DP = 960
    const val TV_CANVAS_H_DP = 540
    const val TV_SIDE_DP = 48
    const val TV_TOP_BOTTOM_DP = 27
    /** A full-width row's side margin on the TV: its 1.04 growth (2 % of ~830 dp a side) still inside the 48 dp. */
    const val TV_ROW_SIDE_DP = 66
    const val TV_GROW_ROOM_DP = 4   // the top row's end buttons inside the margin when grown (104 dp x 0.02 = 2.1)

    /** The TV's content padding with the look: the 5 % margin plus room for the highlight's growth to stay inside it. */
    fun tvPaddingDp(): IntArray = intArrayOf(TV_SIDE_DP, TV_TOP_BOTTOM_DP, TV_SIDE_DP, TV_TOP_BOTTOM_DP)

    /**
     * A tile's width on the TV with the look: the columns of today's grid fitted inside the margins (the build before
     * this queue drew 3 x 300 dp, which reaches the screen's edge at 960 dp). [innerPaddingDp] is the grid's own
     * padding at each side, [marginDp] each tile's margin at each side; room is kept for the growth at both edges.
     */
    fun tvTileWidthDp(screenWidthDp: Int, columns: Int, innerPaddingDp: Int, marginDp: Int): Int {
        val inside = screenWidthDp - 2 * TV_SIDE_DP - 2 * innerPaddingDp
        val per = inside / columns.coerceAtLeast(1) - 2 * marginDp
        val grow = Math.ceil(per * (FOCUS_SCALE - 1f) / 2.0).toInt()   // the grown tile still inside
        return (per - 2 * grow).coerceAtLeast(120)
    }

    /** Whether a view's box (in dp, on the TV canvas, grown by the focus) is inside the margins. */
    fun insideTvMargins(left: Float, top: Float, right: Float, bottom: Float, grows: Boolean = true): Boolean {
        val s = if (grows) FOCUS_SCALE else 1f
        val cx = (left + right) / 2f
        val cy = (top + bottom) / 2f
        val hw = (right - left) / 2f * s
        val hh = (bottom - top) / 2f * s
        return cx - hw >= TV_SIDE_DP - 0.01f && cx + hw <= TV_CANVAS_W_DP - TV_SIDE_DP + 0.01f &&
            cy - hh >= TV_TOP_BOTTOM_DP - 0.01f && cy + hh <= TV_CANVAS_H_DP - TV_TOP_BOTTOM_DP + 0.01f
    }

    // ---- B442: the wordmark where the plain title was ------------------------------------------------------------
    const val PLAIN_TITLE = "PrivyHub"

    /** The top screen's title is the plain word: the wordmark stands in its place (deeper screens keep their words). */
    fun wordmarkFor(title: CharSequence?): Boolean = title?.toString()?.trim() == PLAIN_TITLE

    // ---- B444: the row says what the thing is --------------------------------------------------------------------
    const val LABEL_GAME = "GAME"
    const val LABEL_MOVIE = "MOVIE"
    const val ACTION_TAIL = " · SWITCH HERE"

    fun label(kind: String): String = if (kind == PlayingLines.KIND_MOVIE) LABEL_MOVIE else LABEL_GAME

    /** A row's words split for drawing: the label, the words as the row has them, the action's words (or ""). */
    data class RowParts(val label: String, val main: String, val action: String)

    fun rowParts(kind: String, text: String): RowParts =
        if (text.endsWith(ACTION_TAIL)) RowParts(label(kind), text.removeSuffix(ACTION_TAIL), ACTION_TAIL.removePrefix(" · "))
        else RowParts(label(kind), text, "")

    /** One line when it fits; else the action's words go under the name (the label never cut and never wrapped). */
    fun actionUnder(labelPx: Float, mainPx: Float, actionPx: Float, gapPx: Float, availablePx: Float): Boolean =
        actionPx > 0f && labelPx + gapPx + mainPx + gapPx + actionPx > availablePx

    // ---- B440/B444: the one main (cyan) action of a box ----------------------------------------------------------
    enum class Box { ROW_MENU, GAME_LAUNCH, OTHER }

    /**
     * The index of the one cyan-filled button in a box's buttons (in their order), or -1 for none. The row's menu:
     * Switch here (it is first, and first in the TV's focus). A game's launch box: its first way to play. Every other
     * box: none (its buttons are outlines; no one of them is the box's main action by the rules' test).
     */
    fun mainIndex(box: Box, labels: List<String>): Int = when (box) {
        Box.ROW_MENU -> labels.indexOf(RowMenu.Item.SWITCH_HERE.label)
        Box.GAME_LAUNCH -> if (labels.isEmpty()) -1 else 0
        Box.OTHER -> -1
    }

    // ---- B446: the between-screens ------------------------------------------------------------------------------
    /** The small mark stands on a between-screen's words while they show; it goes with them when the picture is there. */
    fun markOn(lookOn: Boolean, overlayShown: Boolean): Boolean = lookOn && overlayShown
}
