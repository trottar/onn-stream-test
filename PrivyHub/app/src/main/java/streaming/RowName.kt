package com.safeiot.privyhub.streaming

/**
 * B448 (queue DR, under `debug.privyhub.row_name`, on unless `0`): the row of another device's game or movie names the
 * thing itself, and so does its menu's title (the user's word of 12-09: the label AND the name).
 *
 * - The row: "[GAME] <the game's name> · on <device>" with SWITCH HERE at the right, and "[MOVIE] <the movie's name> ·
 *   on <device>" the same way (the look at `0`: no label, the same words in the old drawing).
 * - The menu's title: the small line "THE GAME ON <DEVICE>" / "THE MOVIE ON <DEVICE>" and, under it, the name.
 * - **Where the name comes from: the app alone, no new call and no hub change.** The game's: the `game.title` of the
 *   status answer the app already reads at every poll (the same field the playing device's NOW PLAYING card shows).
 *   A movie's: the hub's poll names each other device's movie by its hash ([MovieReport.movieHash] of its path, the
 *   beat's `movie`); the app's own catalog (the `/sources` answer its top screen already loads, every movie folder in
 *   it) is turned into the same hashes ([MovieMove.playOnHash]) and the name is the list's name for that movie.
 * - **A name not known** (the catalog not loaded yet, not found, empty, "null"): the row and the title are queue DQ's
 *   words exactly. When it arrives, only the row's words change (its identity is its kind and holder: the same view,
 *   the focus where it was).
 * - A name is drawn on the screen and nowhere else: nothing here logs, and no request carries it.
 */
object RowName {
    const val PROPERTY = "debug.privyhub.row_name"

    fun on(value: String?): Boolean = value?.trim() != "0"

    fun fromSystem(): Boolean = on(try {
        Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            .invoke(null, PROPERTY) as? String
    } catch (_: Throwable) {
        null
    })

    /** The fewest letters of a shortened name kept on the row's one line before SWITCH HERE goes under. */
    const val MIN_NAME_CHARS = 12
    const val ELLIPSIS = "…"
    const val ANOTHER_DEVICE = "another device"

    /** A name as the app holds it, made safe: blank or "null" = not known (""), never drawn. */
    fun clean(raw: String?): String {
        val s = raw?.replace('\n', ' ')?.replace('\r', ' ')?.trim().orEmpty()
        return if (s.isEmpty() || s.equals("null", ignoreCase = true)) "" else s
    }

    /** The game's name from the status answer's `game` object ([title] is null when the field is absent or JSON null). */
    fun gameName(propertyOn: Boolean, title: String?): String = if (propertyOn) clean(title) else ""

    /**
     * The catalog's movies as hash -> name: [movies] each movie's path (its `playback.path`) and its name as the lists
     * show it. A path given twice under two names: the first kept (the lists' order).
     */
    fun movieIndex(movies: List<Pair<String, String>>): Map<String, String> {
        val out = LinkedHashMap<String, String>()
        for ((path, name) in movies) {
            val h = MovieMove.playOnHash("vod", path)
            val n = clean(name)
            if (h.isNotEmpty() && n.isNotEmpty() && h !in out) out[h] = n
        }
        return out
    }

    /** A movie's name from the index by the hub's hash of it ("" = not known). */
    fun movieName(propertyOn: Boolean, index: Map<String, String>, movieHash: String?): String =
        if (!propertyOn || movieHash.isNullOrBlank()) "" else clean(index[movieHash])

    /** The row's words: the name known, "<name> · on <device>" (and " · SWITCH HERE"); else queue DQ's words. */
    fun words(thing: String, device: String, switchHere: Boolean): String {
        if (thing.isBlank()) return PlayingLines.words(device, switchHere)
        val who = device.ifBlank { ANOTHER_DEVICE }
        return "$thing · on $who" + if (switchHere) Look.ACTION_TAIL else ""
    }

    /** The part after the name, as drawn: " · on <device>". */
    fun devicePart(device: String): String = " · on ${device.ifBlank { ANOTHER_DEVICE }}"

    /** The menu's title as two lines (the small line, the name), or null: the name not known (today's one line). */
    fun titleLines(line: PlayingLines.Line): Pair<String, String>? =
        if (line.thing.isBlank()) null else RowMenu.title(line).uppercase() to line.thing

    /** What a screen reader hears: "Game, <name>, playing on <device>, switch here" (null: the name not known). */
    fun spoken(line: PlayingLines.Line): String? {
        if (line.thing.isBlank()) return null
        val what = if (line.kind == PlayingLines.KIND_MOVIE) "Movie" else "Game"
        val who = line.name.ifBlank { ANOTHER_DEVICE }
        return "$what, ${line.thing}, playing on $who" + if (line.switchHere) ", switch here" else ""
    }

    /**
     * The longest start of [name] that fits [roomPx] with the ellipsis after it ([name] whole when it fits; "" when
     * not even one letter does). Cut at its end only.
     */
    fun shorten(name: String, measure: (String) -> Float, roomPx: Float): String {
        if (measure(name) <= roomPx) return name
        var lo = 0
        var hi = name.length - 1
        while (lo < hi) {
            val mid = (lo + hi + 1) / 2
            if (measure(name.substring(0, mid).trimEnd() + ELLIPSIS) <= roomPx) lo = mid else hi = mid - 1
        }
        return if (lo == 0) "" else name.substring(0, lo).trimEnd() + ELLIPSIS
    }

    /** How a row with a name is laid out: the name as drawn (maybe shortened) and whether SWITCH HERE goes under. */
    data class Fit(val name: String, val actionUnder: Boolean)

    /**
     * One line: the label, the name, " · on <device>" and the action. Only the name is shortened. When even a name
     * of [MIN_NAME_CHARS] letters (or the whole name, if shorter) cannot share the line with the rest, the action goes
     * under and the name is fitted to line one without it. [labelPx] includes the gap after the label (0 without the
     * label); [actionPx] includes its separator (0 when there is no action).
     */
    fun fit(name: String, measure: (String) -> Float, labelPx: Float, devicePx: Float, actionPx: Float,
            availablePx: Float): Fit {
        val fixed = labelPx + devicePx
        val oneLine = shorten(name, measure, availablePx - fixed - actionPx)
        val kept = oneLine.removeSuffix(ELLIPSIS).length
        if (actionPx <= 0f || (oneLine.isNotEmpty() && (oneLine == name || kept >= minOf(MIN_NAME_CHARS, name.length))))
            return Fit(oneLine.ifEmpty { shorten(name, measure, availablePx - fixed) }, false)
        return Fit(shorten(name, measure, availablePx - fixed), true)
    }
}
