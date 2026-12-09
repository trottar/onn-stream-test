package com.safeiot.privyhub.streaming

/**
 * B449 (queue DS, under `debug.privyhub.tiles_even`, on unless `0`, and only with `debug.privyhub.look` on): the tiles
 * line up. The user's word of 12-09 on seeing the look on the TV box: "There is also misalignment with tiles where they
 * are not staggered".
 *
 * - Every tile of a screen is the same height and every tile of a row shares its top: the grid's rows are aligned at
 *   their top (the build before drew them on GridLayout's default, the first line's baseline, so a name on two lines
 *   moved its tile down and made its row taller), and each tile's height is the screen's tallest need.
 * - The height holds two lines of the name, plus the tile's second line where one exists (Resume, Recently failed).
 * - Every tile's words start at the same left inset and sit centred top to bottom; a name past two lines is cut at its
 *   end with an ellipsis (the second line, when there is one, is never the part cut).
 * - A tile that opens a list keeps the words "  >" in its text (what a screen reader and any code read is unchanged);
 *   they are drawn as nothing, and the arrow is drawn at the tile's right edge in the secondary colour.
 *
 * How things are drawn and nothing else: no tile gains, loses or changes an action, none is added, removed or
 * reordered, the column counts stay. This file holds the pure rules, so the JVM tests can check them; [LookAndroid]
 * applies them to the views.
 */
object TilesEven {
    const val PROPERTY = "debug.privyhub.tiles_even"

    fun on(value: String?): Boolean = value?.trim() != "0"

    fun fromSystem(): Boolean = on(try {
        Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            .invoke(null, PROPERTY) as? String
    } catch (_: Throwable) {
        null
    })

    /** Drawn only with the look on and this item on. */
    fun active(lookOn: Boolean, itemOn: Boolean): Boolean = lookOn && itemOn

    /** What the tile builder puts after a list's name (kept in the text; drawn as the arrow at the right edge). */
    const val ARROW_SUFFIX = "  >"
    const val NAME_LINES = 2
    const val ELLIPSIS = "…"

    /** A tile that opens a list: a category, whose text carries [ARROW_SUFFIX]. No other tile has the arrow. */
    fun opensList(nodeType: String, text: String): Boolean = nodeType == "category" && text.endsWith(ARROW_SUFFIX)

    /** A tile's words split for drawing: the name (without the suffix), whether the suffix is there, the second line. */
    data class Parts(val name: String, val arrow: Boolean, val second: String?)

    fun parts(nodeType: String, text: String): Parts {
        val nl = text.indexOf('\n')
        val first = if (nl < 0) text else text.substring(0, nl)
        val second = if (nl < 0) null else text.substring(nl + 1)
        val arrow = second == null && opensList(nodeType, text)
        return Parts(if (arrow) first.removeSuffix(ARROW_SUFFIX) else first, arrow, second)
    }

    /**
     * [name] whole when it takes [lines] lines or fewer by [linesOf]; else the longest start of it that, with the
     * ellipsis, still does (cut at its end only; never to nothing: one letter at least).
     */
    fun cut(name: String, lines: Int, linesOf: (String) -> Int): String {
        if (name.isEmpty() || linesOf(name) <= lines) return name
        var lo = 1
        var hi = name.length - 1
        var best = 1
        while (lo <= hi) {
            val mid = (lo + hi) / 2
            if (linesOf(name.take(mid).trimEnd() + ELLIPSIS) <= lines) {
                best = mid
                lo = mid + 1
            } else {
                hi = mid - 1
            }
        }
        return name.take(best).trimEnd().ifEmpty { name.take(1) } + ELLIPSIS
    }

    /** A tile's height: today's for its kind, or more if two name lines and its second lines need more. */
    fun tileHeightPx(todayPx: Int, textPx: Int, padTopBottomPx: Int): Int = maxOf(todayPx, textPx + padTopBottomPx)

    /**
     * The height of [lines] lines as Android lays them out with the font's padding (a TextView's default): every line
     * ascent to descent, the first line's room above up to the font's top, the last line's below down to its bottom.
     */
    fun textHeightPx(lines: Int, top: Int, ascent: Int, descent: Int, bottom: Int): Int =
        lines * (descent - ascent) + (ascent - top) + (bottom - descent)

    /** Every tile of a screen at the screen's tallest need. */
    fun screenHeightPx(heights: List<Int>): Int = heights.maxOrNull() ?: 0

    /** The top of each tile in a grid of [columns] (each tile [heightPx] tall with [marginPx] all round). */
    fun tops(count: Int, columns: Int, heightPx: Int, marginPx: Int): List<Int> =
        (0 until count).map { (it / columns.coerceAtLeast(1)) * (heightPx + 2 * marginPx) + marginPx }

    /** A focused tile grown by [scale] stays inside the gap to its neighbours (each tile's margin on each side). */
    fun growthKeepsClear(sizePx: Int, marginPx: Int, scale: Float = Look.FOCUS_SCALE): Boolean =
        sizePx * (scale - 1f) / 2f < marginPx
}
