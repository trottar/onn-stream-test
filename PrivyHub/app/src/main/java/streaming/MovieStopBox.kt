package com.safeiot.privyhub.streaming

/**
 * B423 (queue DJ, under `debug.privyhub.movie_move`): a movie's Move to lives inside its STOP box, exactly as a game's
 * lives inside its END box (the user, 12-08: "That move to should work just like games" — "Inside the STOP box"; the
 * separate Move to button beside STOP was what crammed the TV's top). The button beside STOP (B403) is gone.
 *
 * **The game's END box** (MainActivity `showGameEndDialogWith`), copied:
 * - title "End Game", a one-line question ("Save a state before ending?");
 * - the right place (positive) **Save**, the middle (negative) **Don't Save** — its ending choices;
 * - the left, third place (neutral) **Move to**, named by [Cast.moveToLabel]: one TV "Move to TV", one other device
 *   "Move to <name>", several "Move to…", whose press opens "Choose a device" (a list, Cancel) — one button for the
 *   targets, never one button each;
 * - Back closes it, nothing done; the app sets no first focus (Android's own);
 * - in flight the status line says "Moving to <name>…", then the hub's words ("Moved to <name>"); a refusal or a
 *   give-back is the hub's words (a give-back with RESUME).
 *
 * **The movie's box**, its twin with "movie" for "game" and Stop for the game's two ending choices: title "Stop Movie",
 * "Stop the movie here?"; the right place **Stop** (stops at once), the middle **Cancel**, the left **Move to** in the
 * game's words (the same function). On the TV the focus starts on **Stop**, so STOP then OK still stops.
 *
 * **Where a movie differs from a game:** with no device that can take the movie, STOP stops at once, no box. A game's
 * box has two ending choices (Save, Don't Save) and is needed with no target at all; a movie's would hold only Stop and
 * Cancel, a press for nothing.
 *
 * Pure rules; MainActivity draws the box and reads the targets ([lookMs]) while a movie plays.
 */
object MovieStopBox {
    const val TITLE = "Stop Movie"
    const val QUESTION = "Stop the movie here?"
    const val STOP = "Stop"
    const val CANCEL = "Cancel"

    enum class StopPress { STOP_NOW, OPEN_BOX, AS_BEFORE }

    /**
     * STOP pressed. [propertyOn] `debug.privyhub.movie_move`; [offered] the hub offers movie moves; [moviePlayingHere] a
     * movie plays on this device (its beat running); [targets] the devices that can take it now (the hub's
     * movie-targets, last read). Off or no movie here: [StopPress.AS_BEFORE] (the caller's STOP as before queue DJ).
     */
    fun onStop(propertyOn: Boolean, offered: Boolean, moviePlayingHere: Boolean, targets: List<Cast.Target>): StopPress =
        when {
            !propertyOn || !moviePlayingHere -> StopPress.AS_BEFORE
            offered && targets.isNotEmpty() -> StopPress.OPEN_BOX
            else -> StopPress.STOP_NOW
        }

    /** The box's places, as Android's dialog puts them left to right: neutral, negative, positive (the game's too). */
    enum class Place { NEUTRAL, NEGATIVE, POSITIVE }

    data class Button(val place: Place, val label: String)

    /** The box's buttons, left to right (null: no box). */
    fun buttons(targets: List<Cast.Target>): List<Button>? {
        val move = Cast.moveToLabel(targets)
        if (targets.isEmpty()) return null
        return listOf(Button(Place.NEUTRAL, move), Button(Place.NEGATIVE, CANCEL), Button(Place.POSITIVE, STOP))
    }

    /** The game's END box, left to right, for the test that it is unchanged (with the switch and targets). */
    fun gameButtons(targets: List<Cast.Target>): List<Button> =
        listOf(Button(Place.NEUTRAL, Cast.moveToLabel(targets)), Button(Place.NEGATIVE, "Don't Save"),
            Button(Place.POSITIVE, "Save"))

    /** The first focus: on the TV, Stop (STOP then OK still stops); on touch, none set (a tap is where it lands). */
    fun firstFocus(isTv: Boolean): Place? = if (isTv) Place.POSITIVE else null

    sealed class Press {
        object StopNow : Press()
        object Cancel : Press()
        /** One target: the move at once (today's movie move). */
        data class MoveTo(val target: Cast.Target) : Press()
        /** Several: the game's "Choose a device" list first. */
        data class Choose(val targets: List<Cast.Target>) : Press()
    }

    fun press(place: Place, targets: List<Cast.Target>): Press = when (place) {
        Place.POSITIVE -> Press.StopNow
        Place.NEGATIVE -> Press.Cancel
        Place.NEUTRAL -> when (targets.size) {
            0 -> Press.Cancel
            1 -> Press.MoveTo(targets[0])
            else -> Press.Choose(targets)
        }
    }

    /** The box closes by itself when its movie ends here or is pulled away by another device's Switch here. */
    fun closesOn(movieStillHere: Boolean): Boolean = !movieStillHere

    /** What the open box does when the targets are read again: the Move to's new label, or null = its button goes
     *  (no target left: Stop and Cancel stay, the box is still a choice the user opened). */
    fun moveLabelAfter(targets: List<Cast.Target>): String? = if (targets.isEmpty()) null else Cast.moveToLabel(targets)

    /** The targets are read every second while the box is open (a leaving target loses its button at the next
     *  read), else every [MovieStopControls.TARGETS_LOOK_MS] while a movie plays. */
    const val BOX_LOOK_MS = 1_000L
    fun lookMs(boxOpen: Boolean): Long = if (boxOpen) BOX_LOOK_MS else MovieStopControls.TARGETS_LOOK_MS
}
