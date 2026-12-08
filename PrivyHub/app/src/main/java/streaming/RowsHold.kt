package com.safeiot.privyhub.streaming

/**
 * B430 (queue DN, under `debug.privyhub.movie_move`, the property that draws the rows): the rows hold still.
 *
 * The cause (the queue DM build, 12-08 19:58Z-20:00Z): the rows' own compare was steady (kind, holder, name, Switch
 * here), but queue DM's B429 ran "the card leaves" at every call of the game's banner, and the banner is asked for at
 * every poll while a game is active; each run blanked the rows' compare and rebuilt them all, once a second, while a
 * game played on another device. A row made again loses the TV's focus (the glow, then the focus on another button)
 * and a press that began on the old view. Nothing in the hub's answer changed: the app's own state did it.
 *
 * Right: a row is identified by what it names ([identity]: its kind and the holder) and shows only its words; the rows
 * change only when the set of rows or a row's words change, and then in place ([plan]): a row's text set, a row added
 * or taken away, the rows that stay never removed and made again. The focus: a focused row that stays keeps it; a
 * focused row that goes gives it to the next row, else the row before, else the top row's STOP ([Focus]).
 */
object RowsHold {
    /** What a row names: its kind and the holder (a game has one, holder ""). Its words are not part of it. */
    fun identity(line: PlayingLines.Line): String = "${line.kind}|${line.holder}"

    sealed class Focus {
        /** The app moves no focus (the focused row stays, or no row held it). */
        object Stay : Focus()
        /** The focused row went: the focus to this row (by identity). */
        data class ToRow(val identity: String) : Focus()
        /** The focused row went and no row is left: the top row's STOP. */
        object ToStop : Focus()
    }

    data class Plan(
        /** Identities of the rows taken away. */
        val removed: List<String>,
        /** Rows added, with the index each takes in the new list. */
        val added: List<Pair<Int, PlayingLines.Line>>,
        /** Rows that stay and whose words changed (their text set in place). */
        val retexted: List<PlayingLines.Line>,
        /** The rows that stay came in another order: only then are they laid out again (the focus kept on its row). */
        val reordered: Boolean,
        val focus: Focus,
    ) {
        /** A real change: the set of rows or a row's words (what `rows_rebuilt` now counts). */
        val changed: Boolean get() = removed.isNotEmpty() || added.isNotEmpty() || retexted.isNotEmpty() || reordered
    }

    /**
     * From the rows drawn ([old]) to the rows the poll names ([new]); [focused] the identity of the row holding the
     * focus (null: none does). The same rows with the same words: nothing at all, whatever else the poll carried.
     */
    fun plan(old: List<PlayingLines.Line>, new: List<PlayingLines.Line>, focused: String?): Plan {
        val oldIds = old.map { identity(it) }
        val newIds = new.map { identity(it) }
        val newSet = newIds.toSet()
        val oldById = old.associateBy { identity(it) }
        val removed = oldIds.filter { it !in newSet }
        val added = new.withIndex().filter { identity(it.value) !in oldById }.map { it.index to it.value }
        val retexted = new.filter { n -> oldById[identity(n)]?.let { it.text != n.text } == true }
        val reordered = oldIds.filter { it in newSet } != newIds.filter { it in oldById }
        val focus = when {
            focused == null || focused in newSet || focused !in oldIds -> Focus.Stay
            else -> {
                val at = oldIds.indexOf(focused)
                val after = oldIds.drop(at + 1).firstOrNull { it in newSet }
                val before = oldIds.take(at).lastOrNull { it in newSet }
                when {
                    after != null -> Focus.ToRow(after)
                    before != null -> Focus.ToRow(before)
                    newIds.isNotEmpty() -> Focus.ToRow(newIds.first())
                    else -> Focus.ToStop
                }
            }
        }
        return Plan(removed, added, retexted, reordered, focus)
    }

    /** The card's "leaves" asked again with the card already taken away here and not drawn: nothing to do (the
     *  queue DM build blanked the rows' compare here at every poll). */
    fun cardAlreadyGone(hidHere: Boolean, barVisible: Boolean): Boolean = hidHere && !barVisible

    /** The row a press is delivered to when it is released: the row as it is now (by identity), not as it was drawn;
     *  null when the row went (the press then does nothing). */
    fun pressTarget(pressed: String, now: List<PlayingLines.Line>): PlayingLines.Line? =
        now.firstOrNull { identity(it) == pressed }
}
