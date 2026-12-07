package com.safeiot.privyhub.streaming

/**
 * B403 (queue DG, under `debug.privyhub.movie_move`): STOP is one press again. With a movie playing, STOP stops it at
 * once, as before queue DF (B394 had made it ask "Move to… / Cancel / Stop" whenever a target existed). **Move to
 * <name>** has its own control beside STOP, shown only while a movie plays here, the hub offers movie moves, and at
 * least one device can take it; reachable with the remote's arrows (it sits next to STOP in the top bar). With no
 * target it is not shown. `debug.privyhub.movie_move=0`: neither (today's STOP, no Move control).
 *
 * Pure rules here; MainActivity draws the control and reads the targets every [TARGETS_LOOK_MS] while a movie plays.
 */
object MovieStopControls {
    /** The targets are read again this often while a movie plays (one small call to the hub). */
    const val TARGETS_LOOK_MS = 10_000L

    data class Controls(val stopAsks: Boolean, val moveShown: Boolean, val moveLabel: String?)

    /** What the top bar shows. [targetNames] the devices that can take the movie now (the hub's movie-targets). */
    fun controls(moviePlaying: Boolean, offered: Boolean, targetNames: List<String>): Controls {
        val label = if (moviePlaying && offered) moveLabel(targetNames) else null
        return Controls(stopAsks = false, moveShown = label != null, moveLabel = label)
    }

    /** "Move to <name>" for one target, "Move to…" for several (a list then), none for none. */
    fun moveLabel(targetNames: List<String>): String? = when (targetNames.size) {
        0 -> null
        1 -> "Move to ${targetNames[0]}"
        else -> "Move to…"
    }

    /** The press: with one target the move goes at once; with several the list is shown first. */
    fun pressGoesAtOnce(targetCount: Int): Boolean = targetCount == 1

    fun targetsLookDue(nowMs: Long, lastLookMs: Long): Boolean = lastLookMs < 0L || nowMs - lastLookMs >= TARGETS_LOOK_MS
}
