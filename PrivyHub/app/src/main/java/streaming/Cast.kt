package com.safeiot.privyhub.streaming

import java.net.URLEncoder

/**
 * B333: Play on TV and Move a running game, the app's side. Shown only when the hub's games status carries `cast`
 * (`PRIVYHUB_CAST=1` on the hub) and this device is paired; an older hub, or the flag absent: nothing here runs and
 * the app is today's. The hub's side is `companion/cast.py` (B332).
 *
 * - The menu's listener: while PrivyHub's menu is in front, one `cast-poll` a second ([POLL_MS], a timed post on the
 *   main looper, never a busy loop). It tells the hub this device's class, that it is on its menu, and whether it
 *   takes casts; the hub answers with a pickup (a cast or a move to this device) and this device's last notice.
 *   Today's menu asks the hub's status once per refresh (the banner's 350 ms after a resume, and on each action);
 *   nothing polls it on a timer.
 * - The stream's watch: while a stream is in front, one `cast-status` every [STREAM_WATCH_MS]; a notice newer than
 *   the stream ("Moved to …", "… started another game") closes it with those words.
 * - The setting "Let other devices start games here", stored on the device: default on for a TV, off for a handheld.
 */
object Cast {
    const val POLL_MS = 1_000L
    const val STREAM_WATCH_MS = 2_000L
    const val RESULT_POLL_MS = 1_000L
    /** The handheld's wait for a cast's answer: the hub's own bounds (15 s to pick up, 90 s to answer) and a margin. */
    const val RESULT_WAIT_MS = 110_000L
    const val SETTING_KEY = "cast_take_games"
    const val SETTING_LABEL = "Let other devices start games here"
    const val PLAY_ON_TV = "Play on TV"
    const val TV = "tv"
    const val HANDHELD = "handheld"

    data class Target(val id: String, val name: String, val cls: String)

    data class Pickup(
        val request: String,
        val kind: String,
        val gameId: String,
        val title: String,
        val fromName: String,
        val cancelS: Int,
        val text: String,
    )

    data class Notice(val kind: String, val text: String, val request: String?, val resume: Boolean, val ageS: Double)

    /** The setting's default by the device's class: a TV takes casts, a handheld does not (nor an unknown class). */
    fun takesDefault(deviceClass: String?): Boolean = deviceClass == TV

    fun takes(stored: Boolean?, deviceClass: String?): Boolean = stored ?: takesDefault(deviceClass)

    /** The cast controls show only when the hub said it has casts and this device is paired with it. */
    fun offered(hubHasCast: Boolean, paired: Boolean): Boolean = hubHasCast && paired

    /** The menu's listener runs only with the controls offered and the menu in front (no stream, the app resumed). */
    fun listenerRuns(offered: Boolean, menuInFront: Boolean): Boolean = offered && menuInFront

    /** B340: three missed polls in a row = the hub is gone (a restart, the link down): the listener stops and the menu's
     *  own status read (today's: one read and two retries 350 ms apart) finds out whether casts came back. */
    const val POLL_FAILS = 3

    /** What the activity does after a [MenuListener] event. */
    enum class Act { NONE, START, STOP, READ_STATUS }

    /**
     * B340 (queue CV): the menu's listener, every start and stop in one place. Before, the listener started only from
     * a games-status read, and the menu reads that only at a resume (350 ms after, two retries 350 ms apart) and after
     * a game action: an app started while the hub could not be reached ("Companion unreachable") read it three times in
     * about a second, never again, and was not listed until a force-stop. Now:
     * - every status read says what it found ([onStatus] / [onUnreachable]); one that carries `cast` with the menu in
     *   front starts the listener at once (its first poll posted now);
     * - REFRESH and the app's own connection coming up ask for a status read ([onRefresh], [onConnectionUp]);
     * - the menu in front = the activity resumed with no live TV or video playing in it ([onResume] / [onPause],
     *   [onPlaying]); leaving it stops the listener, coming back starts it when the hub's last word was `cast`;
     * - [POLL_FAILS] missed polls stop it and ask for one status read (a hub restarted with the flag on, or off);
     * - it never runs twice: START only from stopped, STOP only from running.
     * With the hub unreachable or without `cast` nothing runs and no call is added on a timer: the menu finds the hub
     * again as today (a resume, an action), plus REFRESH and the connection coming up, each one read.
     */
    class MenuListener {
        var resumed = false; private set
        var playing = false; private set
        var offered = false; private set
        var running = false; private set
        var starts = 0; private set
        private var fails = 0
        /** B343: polls answered since this start (0 = the first not yet answered). */
        var pollsOk = 0; private set

        val menuInFront: Boolean get() = resumed && !playing

        private fun settle(): Act {
            val want = listenerRuns(offered, menuInFront)
            return when {
                want && !running -> { running = true; starts += 1; fails = 0; pollsOk = 0; Act.START }
                !want && running -> { running = false; Act.STOP }
                else -> Act.NONE
            }
        }

        fun onResume(): Act { resumed = true; return settle() }
        fun onPause(): Act { resumed = false; return settle() }
        fun onPlaying(now: Boolean): Act { playing = now; return settle() }

        /** A games-status read answered: `cast` there (and this device paired) or not. */
        fun onStatus(hubHasCast: Boolean, paired: Boolean): Act { offered = offered(hubHasCast, paired); return settle() }

        /** The menu's status read gave up (today's "Companion unreachable"). */
        fun onUnreachable(): Act { offered = false; return settle() }

        fun onRefresh(): Act = if (menuInFront) Act.READ_STATUS else Act.NONE
        fun onConnectionUp(): Act = if (menuInFront && !running) Act.READ_STATUS else Act.NONE

        fun onPollOk(): Act { fails = 0; pollsOk += 1; return Act.NONE }

        fun onPollFailed(): Act {
            if (!running) return Act.NONE
            fails += 1
            // B343: a start's first poll failed (its session set up under it, say): tried again at once, then each second
            if (pollsOk == 0 && fails == 1) return Act.START
            if (fails < POLL_FAILS) return Act.NONE
            offered = false
            settle()
            return Act.READ_STATUS      // the STOP is implied: the activity removes its tick before the read
        }
    }

    private fun enc(v: String): String = URLEncoder.encode(v, "UTF-8")

    fun pollPath(deviceClass: String?, onMenu: Boolean, takes: Boolean): String =
        "/plugins/games/cast-poll?class=${enc(deviceClass ?: "unknown")}&menu=${if (onMenu) 1 else 0}" +
            "&takes=${if (takes) 1 else 0}"

    fun targetsPath(cls: String?): String =
        "/plugins/games/cast-targets" + (if (cls.isNullOrEmpty()) "" else "?class=${enc(cls)}")

    fun requestPath(gameId: String, target: String, takeOver: Boolean): String =
        "/plugins/games/cast-request?id=${enc(gameId)}&target=${enc(target)}" + (if (takeOver) "&take_over=1" else "")

    fun answerPath(request: String, answer: String, text: String = ""): String =
        "/plugins/games/cast-answer?request=${enc(request)}&answer=${enc(answer)}" +
            (if (text.isEmpty()) "" else "&text=${enc(text.take(120))}")

    fun resultPath(request: String): String = "/plugins/games/cast-result?request=${enc(request)}"

    fun movePath(target: String): String = "/plugins/games/cast-move?target=${enc(target)}"

    const val STATUS_PATH = "/plugins/games/cast-status"

    /** The launch's extra query: a picked-up cast's id, or the ownership question's "take it over". */
    fun launchSuffix(castRequest: String?, takeOver: Boolean): String =
        (if (castRequest.isNullOrEmpty()) "" else "&cast=${enc(castRequest)}") + (if (takeOver) "&take_over=1" else "")

    /** Where a game can go from this device: a handheld moves to a TV; a TV to a handheld. */
    fun moveClass(myClass: String?): String? = when (myClass) {
        HANDHELD -> TV
        TV -> HANDHELD
        else -> null
    }

    /** "Move to TV" from a handheld with one TV; "Move to <name>" from a TV; "Move to…" with several. */
    fun moveLabel(myClass: String?, targets: List<Target>): String? = when {
        targets.isEmpty() -> null
        targets.size > 1 -> "Move to…"
        myClass == HANDHELD -> "Move to TV"
        else -> "Move to ${targets[0].name}"
    }

    fun isFinal(state: String): Boolean = state !in setOf("pending", "picked")

    /** The words for a cast's state; the hub's own text when it sent one. */
    fun resultWords(state: String, text: String?, targetName: String): String {
        if (!text.isNullOrBlank()) return text
        return when (state) {
            "pending" -> "Sent to $targetName. Waiting for it…"
            "picked" -> "$targetName is starting it…"
            "started" -> "Started on $targetName."
            "cancelled" -> "Cancelled on $targetName."
            "timed_out" -> "$targetName didn't answer in time."
            "refused" -> "$targetName couldn't take it."
            else -> "$targetName couldn't start it."
        }
    }

    /** The TV's "Starting <game> — sent from <name>" line with the seconds left to cancel. */
    fun startingLine(p: Pickup, secondsLeft: Int): String =
        p.text + (if (secondsLeft > 0) "\nStarting in $secondsLeft… (Cancel to stop it)" else "")

    /** A notice is the stream's own when it arrived after the stream screen opened. */
    fun noticeIsNew(n: Notice, streamOpenMs: Long): Boolean = n.ageS * 1000.0 < streamOpenMs.toDouble()

    /** The stream screen closes on these: the game went to another device, or another device ended it. */
    fun closesStream(n: Notice): Boolean = n.kind == "moved" || n.kind == "ended"

    /** A notice is shown on the menu once: its kind, request and words. */
    fun noticeKey(n: Notice): String = "${n.kind}|${n.request ?: ""}|${n.text}"

    // ---- B346 (queue CX): switch between any devices; shown only when the hub's status says `cast.switch` ----------

    const val SWITCH_HERE = "Switch here"
    const val SWITCH_PATH = "/plugins/games/cast-switch"
    const val TARGETS_ALL_PATH = "/plugins/games/cast-targets?all=1"
    /** With the switch, the stream's watch reads every second: the device that loses a game is told inside about one. */
    const val STREAM_WATCH_SWITCH_MS = 1_000L

    /** A device the hub knows that cannot take a game now, and why in the hub's words. */
    data class Unable(val id: String, val name: String, val cls: String, val reason: String, val text: String)

    /** The hub's status carries `cast.switch` (PRIVYHUB_SWITCH=1 there): the new side shows; else today's app. */
    fun switchOffered(castOffered: Boolean, hubHasSwitch: Boolean): Boolean = castOffered && hubHasSwitch

    /** The poll says `sw=1` only when the hub has the switch (an older hub is never sent anything new). */
    fun pollPath(deviceClass: String?, onMenu: Boolean, takes: Boolean, switchOn: Boolean): String =
        pollPath(deviceClass, onMenu, takes) + (if (switchOn) "&sw=1" else "")

    fun streamWatchMs(switchOn: Boolean): Long = if (switchOn) STREAM_WATCH_SWITCH_MS else STREAM_WATCH_MS

    /** The menu's line, in the place it shows a running game, when another device owns it. */
    fun playingOnLine(ownerName: String?): String =
        "Playing on ${if (ownerName.isNullOrBlank()) "another device" else ownerName}"

    /** With the switch: a game owned by another device shows Switch here where it shows Resume / Launch today. */
    fun showsSwitchHere(switchOn: Boolean, active: Boolean, ownedHere: Boolean?): Boolean =
        switchOn && active && ownedHere == false

    private fun oneLabel(verb: String, targets: List<Target>): String = when {
        targets.size == 1 && targets[0].cls == TV -> "$verb TV"
        targets.size == 1 -> "$verb ${targets[0].name}"
        else -> "$verb…"
    }

    /** With the switch the button is always there: one TV "Play on TV", one other "Play on <name>", else "Play on…". */
    fun playOnLabel(targets: List<Target>): String = oneLabel("Play on", targets)

    /** END's third button with the switch: "Move to TV", "Move to <name>" or "Move to…", always there. */
    fun moveToLabel(targets: List<Target>): String = oneLabel("Move to", targets)

    /** Pressed with nothing able to take a game: why, one line per paired device the hub knows. */
    fun nobodyWords(unable: List<Unable>): String =
        if (unable.isEmpty()) "No other device is paired with the hub."
        else "No device can take this game now.\n" + unable.joinToString("\n") { it.text }

    /** A refused call's words (the hub's own when it sent them). */
    fun refusedWords(text: String?, ownerName: String?): String =
        if (!text.isNullOrBlank()) text
        else "This game is playing on ${if (ownerName.isNullOrBlank()) "another device" else ownerName}. " +
            "Choose $SWITCH_HERE to play it on this device."
}
