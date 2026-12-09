package com.safeiot.privyhub.streaming

/**
 * B417-B419 (queue DI, under `debug.privyhub.movie_move`, the property that already draws a movie's line): a movie
 * moves exactly like a game, a game and a movie at once, and the TV's top not crammed.
 *
 * - **One line a thing playing on another device**, a game's and each movie's, in the same words ("Playing on <name> ·
 *   SWITCH HERE"), each on its own full-width row under the top row (the TV's arrows: one focus stop a row; touch: a
 *   tap), and each press acts on the thing its line names only: a game's line asks for the game's switch, a movie's
 *   line asks for that movie by its holder ([Press]). Before: a movie's line was the one-line status text (two movies
 *   cut to one), and Switch here pulled the newest movie whichever line was pressed.
 * - **STOP is one press for a movie playing here**, also while a game plays on another device. The sitting's cause
 *   (12-08, 06:32:24.7 and 06:32:36.9): STOP on a playing movie opened the game's End Game dialog (its button the
 *   game's Switch here) whenever the app still held a game as running elsewhere, and a device playing a movie had
 *   stopped reading the game's state (its menu listener stops while a video plays), so the game that had ended 18 and
 *   30 s before was still "running" there; the hub answered `no_game`. The title tap of a playing movie went the same
 *   way ([titleTapIsGames]).
 * - **The listener keeps running while a movie plays here** ([listenerTreatsAsPlaying] false), so the device playing a
 *   movie still sees the other things' lines, and a game's line never outlives the game by more than one read. The
 *   poll still says `menu=0` then (the hub sends a menu-only pickup to it never).
 *
 * `debug.privyhub.movie_move=0`, or a hub whose status lacks `cast.movie`: every answer here is the app before queue DI
 * (no rows; STOP and the title as before; the listener off while a video plays).
 */
object PlayingLines {
    const val KIND_GAME = "game"
    const val KIND_MOVIE = "movie"

    /** One thing playing on another device. [holder] the hub's id for the device holding it (a movie's; a game: ""). */
    data class Line(val kind: String, val name: String, val holder: String, val switchHere: Boolean,
                    /** B448 (queue DR): the game's or the movie's own name, "" = not known (the words as before). */
                    val thing: String = "") {
        val text: String get() = if (thing.isBlank()) words(name, switchHere) else RowName.words(thing, name, switchHere)
        /** What makes two draws the same (a redraw with nothing changed keeps the TV's focus where it is). */
        val key: String get() = if (thing.isBlank()) "$kind|$holder|$name|$switchHere" else "$kind|$holder|$name|$switchHere|$thing"
    }

    /** The game's words and the movie's, the same: "Playing on <name> · SWITCH HERE" (no Switch here: the first part). */
    fun words(name: String, switchHere: Boolean): String {
        val who = name.ifBlank { "another device" }
        return if (switchHere) "Playing on $who · SWITCH HERE" else "Playing on $who"
    }

    /**
     * The rows, in order: the game's first (there is one game), then each movie as the hub names them. [offered] the
     * property on and the hub's `cast.movie`; off: none (the app before queue DI draws its own). The game's line only
     * while a game is owned by another device and not moving away from here ([gameElsewhere], the same test that
     * draws the game's "Playing on" today); a movie's line for each other device's movie the hub's poll names.
     */
    fun lines(offered: Boolean, gameElsewhere: Boolean, gameOwnerName: String?, gameSwitch: Boolean,
              movies: List<MovieMove.Playing>, gameThing: String = "",
              movieThing: (MovieMove.Playing) -> String = { "" }): List<Line> {
        if (!offered) return emptyList()
        val out = mutableListOf<Line>()
        if (gameElsewhere) out.add(Line(KIND_GAME, gameOwnerName.orEmpty().ifBlank { "another device" }, "", gameSwitch,
            gameThing))
        movies.forEach { m -> out.add(Line(KIND_MOVIE, m.name, m.holder, m.switchHere, movieThing(m))) }
        return out
    }

    /** The game's line is drawn while the game is another device's: the switch on, a game active, owned elsewhere, and
     *  this device's own game not going away (then the tap only says where it is going, as the game's bar does). */
    fun gameElsewhere(switchOn: Boolean, gameActive: Boolean, ownedHere: Boolean?, movingAwayTo: String?): Boolean =
        switchOn && gameActive && ownedHere == false && movingAwayTo == null

    sealed class Press {
        /** The game's Switch here (the hub's `cast-switch`), as the game's own bar asks it. */
        object GameSwitch : Press()
        /** That movie's Switch here (the hub's `movie-switch` naming its holder). */
        data class MovieSwitch(val holder: String) : Press()
        object Nothing : Press()
    }

    fun press(line: Line): Press = when {
        !line.switchHere -> Press.Nothing
        line.kind == KIND_GAME -> Press.GameSwitch
        line.kind == KIND_MOVIE -> Press.MovieSwitch(line.holder)
        else -> Press.Nothing
    }

    /** The movie Switch here's form body: the line's holder (none: the hub picks the newest, as before). */
    fun movieSwitchForm(holder: String): String = if (holder.isBlank()) "" else "holder=${MovieMove.enc(holder)}"

    /** STOP with a movie playing here stops the movie, one press, whatever the game's state (property on). Off: the
     *  game's End dialog whenever a game is held active, as before. */
    fun stopStopsMovie(propertyOn: Boolean, moviePlayingHere: Boolean): Boolean = propertyOn && moviePlayingHere

    /** The now-playing title's tap asks the game's Switch here only when the bar shows the game (no movie playing
     *  here); property off: as before (any tap while a game is held active). */
    fun titleTapIsGames(propertyOn: Boolean, gameActive: Boolean, moviePlayingHere: Boolean): Boolean =
        gameActive && !(propertyOn && moviePlayingHere)

    /** What the menu's listener is told when a video starts here: offered, it keeps running (the other things' lines
     *  and the game's state stay fresh); else "playing", as before (it stops). */
    fun listenerTreatsAsPlaying(offered: Boolean): Boolean = !offered

    // ---- B419: the rows' layout --------------------------------------------------------------------------------

    /** B419 drew the label over the small picture on a handheld beside the row; B427 (queue DK): with the row shown,
     *  the row is the one place that says it and the one place to press, on every device class, so the label is not
     *  drawn over the small picture on any ([isTv] kept for the callers; it no longer changes the answer). */
    @Suppress("UNUSED_PARAMETER")
    fun gameLabelOverPicture(isTv: Boolean, rowsShown: Boolean): Boolean = !rowsShown

    /** B427: the small picture's box while the game plays on another device and its row is shown: not drawn when
     *  there is no picture in it (it was a large dark box holding the row's words again); back when the picture is. */
    fun previewBoxShown(gameElsewhere: Boolean, rowsShown: Boolean, hasPicture: Boolean): Boolean =
        !(gameElsewhere && rowsShown && !hasPicture)

    /** The rows: shown when there is a line and the player is not full screen. */
    fun rowsShown(lines: List<Line>, fullscreen: Boolean): Boolean = lines.isNotEmpty() && !fullscreen

    const val ROW_TEXT_SP = 16f
    const val ROW_PAD_H_DP = 22
    const val ROW_PAD_V_DP = 8
    const val ROW_GAP_DP = 4

    /** How many text lines a row needs for [text] at [charsPerLine] (the row wraps; a name is never cut). */
    fun rowLinesNeeded(text: String, charsPerLine: Int): Int {
        if (charsPerLine <= 0) return 1
        var lines = 1
        var used = 0
        for (word in text.split(' ')) {
            val w = word.length
            val need = if (used == 0) w else used + 1 + w
            if (need <= charsPerLine) {
                used = need
            } else {
                if (used > 0) lines += 1      // the word starts a new line (a line's first word never adds one)
                used = w
                while (used > charsPerLine) { lines += 1; used -= charsPerLine }
            }
        }
        return lines
    }

    /** Characters a row holds at a screen width in dp (the row's side padding taken off), for [ROW_TEXT_SP] text at an
     *  average glyph of 0.55 em: an estimate for the layout test, the device's own measure is the real one. */
    fun charsPerRow(screenWidthDp: Int, sidePaddingDp: Int): Int =
        ((screenWidthDp - 2 * ROW_PAD_H_DP - sidePaddingDp) / (ROW_TEXT_SP * 0.55f)).toInt().coerceAtLeast(1)
}
