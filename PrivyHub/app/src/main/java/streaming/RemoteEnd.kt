package com.safeiot.privyhub.streaming

/**
 * B431 / B432 (queue DO, under `debug.privyhub.movie_move`, the property that draws the rows and their menu).
 *
 * - **A game ended from another device's row** (B431): the stream screen's own `cast-status` read says `re=1` (this
 *   build is told and closes). The hub's "ended" notice ("Game ended from <name>", and "Saved to slot N") closes the
 *   screen at once, as queue DD's close on a notice (no "Reconnecting", no link recovery, no desync: the flag is set
 *   before anything else), and the read that carried it is followed at once by `ack=<request>`, which lets the hub
 *   end the stream. The device that asked shows the hub's "Ended on <name>" in place of "Game ended".
 * - **The END box's Save, then End, from a row**: the End says `saved=N`, so the playing device is told the slot.
 * - **A row's Load on a playing game** (B432): the hub's "said" notice ("Loaded slot N from <name>") is shown once on
 *   the playing device's stream screen; it closes nothing.
 *
 * Off (`debug.privyhub.movie_move=0`): the read, the End's call and the words are the app before queue DO.
 */
object RemoteEnd {
    /** The screen's read: `re=1` only when offered (an older hub reads nothing new in it). */
    fun statusPath(on: Boolean): String = Cast.STATUS_PATH + (if (on) "?re=1" else "")

    /** The acknowledgement: this screen has the notice and is closing. */
    fun ackPath(request: String): String = Cast.STATUS_PATH + "?re=1&ack=" + MovieMove.enc(request)

    /** An "ended" notice with its request is acknowledged (a "moved" one, or none: nothing sent). */
    fun acks(on: Boolean, n: Cast.Notice): Boolean = on && n.kind == "ended" && !n.request.isNullOrBlank()

    /** A "said" notice newer than this screen is shown once on it; it never closes the screen. */
    fun saysOnStream(on: Boolean, n: Cast.Notice, streamOpenMs: Long): Boolean =
        on && n.kind == "said" && n.text.isNotBlank() && Cast.noticeIsNew(n, streamOpenMs)

    /** The row's End: `&saved=N` after the END box's Save, only on a row's call ([rowQuery] not empty). */
    fun savedSuffix(rowQuery: String, savedSlot: Int?): String =
        if (rowQuery.isNotEmpty() && savedSlot != null && savedSlot > 0) "&saved=$savedSlot" else ""

    /** The words the device that asked shows after the End: the hub's, else today's [fallback]. */
    fun askerWords(on: Boolean, endedText: String, fallback: String): String =
        if (on && endedText.isNotBlank()) endedText else fallback

    /** What the playing screen does with a notice its read carried (the table in the record). */
    enum class Step { NOTHING, CLOSE_AND_ACK, CLOSE, SAY }

    fun step(on: Boolean, n: Cast.Notice, streamOpenMs: Long, closing: Boolean): Step = when {
        Cast.closesStream(n) && Cast.noticeIsNew(n, streamOpenMs) ->
            if (closing) Step.NOTHING else if (acks(on, n)) Step.CLOSE_AND_ACK else Step.CLOSE
        saysOnStream(on, n, streamOpenMs) -> Step.SAY
        else -> Step.NOTHING
    }
}
