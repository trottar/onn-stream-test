package com.safeiot.privyhub.streaming

import org.json.JSONObject

/**
 * B429 (queue DM, under `debug.privyhub.movie_move`, the property that draws the rows; `0` = the app before queue DF's
 * movie moves): the NOW PLAYING card only on the device that is playing, and the row's menu.
 *
 * The user's words (12-08, 19:14Z, a picture of the phone while its game played on the tablet): "there is still the
 * now playing banner. This should only be on the active device (movie or game)." Then, told that SAVE, LOAD and END
 * would be out of reach: "remove it still but when small banner is hit (any device) it opens a menu to select switch,
 * save, end"; "Then also remove the move to on hitting end. We combined here"; "Movie should have restart also, and
 * load for game of course".
 *
 * - **The card** ([card]): a game's card only while this device holds the game (the hub's owner word says this
 *   device, and it is not moving away); a movie's card only while this device's own player plays it. Every other
 *   device shows the thing's row and nothing else.
 * - **The row's menu** ([items]): a press on a row opens a box named for it. A game's: Switch here, Save, Load, End,
 *   Cancel. A movie's: Switch here, Restart, Stop, Cancel. The TV's focus starts on the first (Switch here), so OK then
 *   OK still switches. The box closes by itself when its row goes or changes ([stillThere]).
 * - **The calls**: a game's Save, Load and End are today's calls with `row=1` ([gameRowQuery]), which the hub (under
 *   PRIVYHUB_MOVIE_MOVE) lets reach the game where it plays; a movie's Restart and Stop are the hub's `movie-remote`
 *   ([remoteForm]), told to the device playing it on its next beat, which does them as its own RESTART and STOP do.
 * - **Move to gone** ([endBoxHasMoveTo], [stopOpensBox]): the END box is its question, Don't Save and Save; STOP on a
 *   playing movie stops at once. A thing is moved from the device it is going to: its row, then Switch here.
 *
 * Off (the property `0`, or a hub without `cast.movie`): every answer here is the app before this queue.
 */
object RowMenu {
    const val REMOTE_PATH = "/plugins/games/movie-remote"
    const val DO_STOP = "stop"
    const val DO_RESTART = "restart"

    enum class Item(val label: String) {
        SWITCH_HERE("Switch here"), SAVE("Save"), LOAD("Load"), END("End"), RESTART("Restart"), STOP("Stop"),
        CANCEL("Cancel")
    }

    /** The box's buttons, in order (a row with no Switch here — the hub says this device cannot take it — has none). */
    fun items(kind: String, switchHere: Boolean): List<Item> = when (kind) {
        PlayingLines.KIND_GAME -> listOfNotNull(Item.SWITCH_HERE.takeIf { switchHere }, Item.SAVE, Item.LOAD, Item.END,
            Item.CANCEL)
        PlayingLines.KIND_MOVIE -> listOfNotNull(Item.SWITCH_HERE.takeIf { switchHere }, Item.RESTART, Item.STOP,
            Item.CANCEL)
        else -> listOf(Item.CANCEL)
    }

    /** The box's name: what the row names ("The game on TV" / "The movie on Tablet"). */
    fun title(line: PlayingLines.Line): String {
        val who = line.name.ifBlank { "another device" }
        return if (line.kind == PlayingLines.KIND_MOVIE) "The movie on $who" else "The game on $who"
    }

    /** Where the TV's focus starts: the first button (Switch here when there is one). */
    fun firstFocus(items: List<Item>): Int = 0

    sealed class Action {
        object GameSwitch : Action()
        object GameSave : Action()
        object GameLoad : Action()
        object GameEnd : Action()
        data class MovieSwitch(val holder: String) : Action()
        data class MovieRemote(val holder: String, val what: String) : Action()
        object Close : Action()
    }

    /** What each button asks: the game's are today's calls (Switch here = the row's old press); the movie's by holder. */
    fun action(line: PlayingLines.Line, item: Item): Action = when {
        item == Item.CANCEL -> Action.Close
        line.kind == PlayingLines.KIND_GAME -> when (item) {
            Item.SWITCH_HERE -> Action.GameSwitch
            Item.SAVE -> Action.GameSave
            Item.LOAD -> Action.GameLoad
            Item.END -> Action.GameEnd
            else -> Action.Close
        }
        line.kind == PlayingLines.KIND_MOVIE -> when (item) {
            Item.SWITCH_HERE -> Action.MovieSwitch(line.holder)
            Item.RESTART -> Action.MovieRemote(line.holder, DO_RESTART)
            Item.STOP -> Action.MovieRemote(line.holder, DO_STOP)
            else -> Action.Close
        }
        else -> Action.Close
    }

    /** A row is pressed whenever the rows are offered (its menu holds Save and End even with no Switch here). */
    fun rowPressable(offered: Boolean, line: PlayingLines.Line): Boolean = if (offered) true else line.switchHere

    /** The box stays open only while its row is still drawn, naming the same device (a move or an end closes it). */
    fun stillThere(open: PlayingLines.Line, lines: List<PlayingLines.Line>): Boolean =
        lines.any { it.kind == open.kind && it.holder == open.holder && it.name == open.name }

    /** `row=1` on a game's Save, Load and Stop from a device that does not hold the game (offered only). */
    fun gameRowQuery(offered: Boolean, ownedHere: Boolean?): String = if (offered && ownedHere == false) "&row=1" else ""

    fun remoteForm(holder: String, what: String): String = "holder=${MovieMove.enc(holder)}&do=${MovieMove.enc(what)}"

    /** The poll says `rm=1` (this build does a row's Stop and Restart) only when offered. */
    fun pollSuffix(offered: Boolean): String = if (offered) "&rm=1" else ""

    /** A row's Stop or Restart for the movie playing here, as a beat or a poll hands it (else null). */
    data class Remote(val what: String, val text: String, val request: String) {
        val key: String get() = "remote:$request"
    }

    fun remoteFrom(o: JSONObject?): Remote? =
        o?.let { remoteOf(it.optString("kind"), it.optString("do"), it.optString("text"), it.optString("request")) }

    /** The rule of [remoteFrom], apart from the JSON (only the kind `remote` with a Stop or a Restart). */
    fun remoteOf(kind: String, what: String, text: String, request: String): Remote? =
        if (kind != "remote" || (what != DO_STOP && what != DO_RESTART)) null else Remote(what, text, request)

    /** A game call's answer that was refused (`ok` false): the hub's words to show, never "Saved" or "Game ended"
     *  (before, the app read no `ok` on SAVE, LOAD and END). Off: null, as before. */
    fun refusedWords(offered: Boolean, ok: Boolean, text: String): String? =
        if (!offered || ok) null else text.ifBlank { "The hub said no. Nothing was changed." }

    // ---- the card -------------------------------------------------------------------------------------------------

    enum class Card { GAME, MOVIE, NONE }

    /** "Playing here", for a game: the game held by this device. Off: the card whenever a game is active, as before.
     *  The hub's owner word unknown (null) keeps the card (nothing says it is elsewhere). */
    fun gameCardShown(offered: Boolean, gameActive: Boolean, switchOn: Boolean, ownedHere: Boolean?,
                      movingAwayTo: String?): Boolean = when {
        !gameActive -> false
        !offered || !switchOn -> true
        ownedHere == false -> false
        movingAwayTo != null -> false
        else -> true
    }

    /** The one card a device draws: its own movie's (its player), else its own game's, else none. */
    fun card(moviePlayingHere: Boolean, gameCardShown: Boolean): Card = when {
        moviePlayingHere -> Card.MOVIE
        gameCardShown -> Card.GAME
        else -> Card.NONE
    }

    /** The END box's Move to: only with the rows not offered (the app before this queue). */
    fun endBoxHasMoveTo(offered: Boolean): Boolean = !offered

    /** The movie's STOP box (queue DJ): never drawn when offered; STOP stops at once, one press. */
    fun stopOpensBox(offered: Boolean, before: Boolean): Boolean = !offered && before
}
