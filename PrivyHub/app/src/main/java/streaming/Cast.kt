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
        /** B356: the hub's `switch: 1` on a Switch here's own move (PRIVYHUB_SWITCH_INFLIGHT); false = a move's. */
        val switch: Boolean = false,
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

    // ---- B351 (queue CY): the menu follows the owner; no stream opened on a game another device owns ------------------

    /**
     * The owner word: the games status's `cast.owned_here` / `cast.owner_name` (the hub already sends them; nothing new
     * asked of it). With the switch, while the menu's listener runs, the menu reads it every [OWNER_READ_MS] (the
     * listener's own one-second tick, every second tick — a timed post, never a busy loop) and at once on a poll's
     * notice that changes the owner ([noticeChangesOwner]). The bar is redrawn only when [OwnerWord.key] changed.
     */
    const val OWNER_READ_MS = 2_000L

    data class OwnerWord(val active: Boolean, val paused: Boolean, val ownedHere: Boolean?, val ownerName: String,
                         val gameId: String) {
        /** What the bar shows depends on these only. */
        val key: String get() = "$active|$paused|$ownedHere|$ownerName|$gameId"
    }

    /** The games status's own words (`active`, `paused`, `game.id`, `cast.owned_here`, `cast.owner_name`). */
    fun ownerWord(active: Boolean, paused: Boolean, castHere: Boolean?, ownerName: String?, gameId: String?): OwnerWord =
        OwnerWord(active, paused, if (active) castHere else null, if (active) ownerName.orEmpty() else "",
            if (active) gameId.orEmpty() else "")

    /** The owner read is due: only with the switch, the listener running, and [OWNER_READ_MS] since the last read. */
    fun ownerReadDue(switchOn: Boolean, running: Boolean, sinceLastMs: Long): Boolean =
        switchOn && running && sinceLastMs >= OWNER_READ_MS

    /** A poll's notice that says the owner changed: read the owner word at once (not at the next 2-s read). */
    fun noticeChangesOwner(n: Notice): Boolean = n.kind in setOf("moved", "ended", "move_failed")

    /**
     * During a switch away the hub keeps this device as the owner until the other device's picture is up (2-9 s), so
     * the owner word alone would show RESUME PLAYING here meanwhile. The poll's "Moved to <name>" notice is this
     * device's word that it is going: for up to [MOVE_AWAY_HOLD_MS] (the hub's 45-s move bound and a margin) the bar
     * shows "Playing on <name>" / SWITCH HERE; a "move_failed" notice, or this device's own join, ends it at once.
     */
    const val MOVE_AWAY_HOLD_MS = 50_000L

    /** "Moved to <name>" → the name; any other notice → null. */
    fun movedToName(n: Notice): String? =
        if (n.kind == "moved" && n.text.startsWith("Moved to ")) n.text.removePrefix("Moved to ").trim().ifEmpty { null }
        else null

    /** The owner word as the bar shows it: a fresh switch away counts as owned elsewhere until the hub says so too. */
    fun shownWord(word: OwnerWord, movedTo: String?, movedAgoMs: Long): OwnerWord =
        if (movedTo != null && movedAgoMs in 0 until MOVE_AWAY_HOLD_MS && word.active && word.ownedHere == true)
            word.copy(ownedHere = false, ownerName = movedTo)
        else word

    /** The hold is over: the hub's word caught up (owned elsewhere), the game ended, or the bound passed. */
    fun moveAwayOver(word: OwnerWord, movedAgoMs: Long): Boolean =
        !word.active || word.ownedHere == false || movedAgoMs >= MOVE_AWAY_HOLD_MS

    /** The bar is redrawn when the owner word changed (the first read always). */
    fun barChanged(last: String?, now: OwnerWord): Boolean = last != now.key

    /** B340's REFRESH read must not stop a running listener's tick (before: the tick was removed and never posted
     *  again while `running` stayed true, so the menu stopped polling after a REFRESH). */
    fun readStatusRemovesTick(running: Boolean): Boolean = !running

    /** What a press on RESUME PLAYING (and every other way into the stream) does after the owner is read again. */
    enum class Entry { OPEN, SWITCH_HERE, GONE }

    /** Nobody owns it or this device does: OPEN (today's); another device: SWITCH_HERE (asked, never opened); no game:
     *  GONE (the bar is cleared). Without the switch: OPEN, always (today's app). */
    fun entryAfterRead(switchOn: Boolean, word: OwnerWord): Entry = when {
        !switchOn -> Entry.OPEN
        !word.active -> Entry.GONE
        word.ownedHere == false -> Entry.SWITCH_HERE
        else -> Entry.OPEN
    }

    /** The hub's refusal of a stream start on a game another device owns (B332's stream guard): its words begin
     *  "This game is playing on <name>." — the owner's name, else null (another refusal, or none). */
    fun ownerRefusalName(message: String?): String? {
        val m = message?.trim().orEmpty()
        val head = "This game is playing on "
        if (!m.startsWith(head)) return null
        val end = m.indexOf(". ", head.length).let { if (it < 0) m.lastIndexOf('.') else it }
        if (end <= head.length) return null
        return m.substring(head.length, end).trim().ifEmpty { null }
    }

    /** The stream screen the hub refused closes itself inside about two seconds, with the app's own words. */
    const val REFUSED_CLOSE_MS = 1_200L

    fun refusedStreamWords(ownerName: String): String =
        "This game is playing on $ownerName, so it can't open here. Choose $SWITCH_HERE on the menu to play it here."

    // ---- B352 (queue CY): one press, one join; a taken port is never a crash ---------------------------------------

    /**
     * One join per switch. The cause of the double join (12-05 case 10(b)): the hub opens the switch's move to this
     * device already picked up, so the menu's next poll hands this device its own switch back as a "move" pickup; Switch
     * here launched the join from the switch's answer and the pickup launched it again (53 ms apart). The menu bar's
     * own SWITCH HERE never doubled only because a REFRESH had stopped the poll ([readStatusRemovesTick]). Now the
     * switch's answer marks its move as this device's own ([begin] with its id) and the pickup of the same id is
     * dropped; a second press while one switch is out is dropped; and while one join is starting (until the stream
     * screen has opened and the menu is back, or [JOIN_HOLD_MS]) any other launch of a join is dropped.
     */
    const val JOIN_HOLD_MS = 20_000L

    /** The stream that cannot start answers its join "failed" only when the hub's `cast.switch` says `fail_fast`
     *  (PRIVYHUB_SWITCH_FAIL_FAST=1): on a hub without it the answer would close the move early and its 45-s bound would
     *  never tell the first device; there the bound gives the game back, as today. */
    fun failFastOffered(switchOn: Boolean, failFast: Int): Boolean = switchOn && failFast == 1

    class JoinGuard {
        var pressOut = false; private set
        private var joinId: String? = null
        private var joinAtMs = 0L
        private val done = LinkedHashSet<String>()
        var dropped = 0; private set

        /** Switch here pressed: false = one already out, or its join still starting (the press is dropped). */
        fun press(nowMs: Long): Boolean {
            if (pressOut || (joinId != null && nowMs - joinAtMs < JOIN_HOLD_MS)) { dropped += 1; return false }
            pressOut = true
            return true
        }

        /** The switch's answer came (ok or not): the button can be pressed again once its join is over. */
        fun answered() { pressOut = false }

        /** A join (a switch's answer or a move's pickup) asks to launch: true = go; false = dropped (already joined,
         *  or another join still starting). */
        fun begin(id: String, nowMs: Long): Boolean {
            if (id.isNotEmpty() && id in done) { dropped += 1; return false }
            val busy = joinId != null && nowMs - joinAtMs < JOIN_HOLD_MS
            if (busy) { dropped += 1; return false }
            joinId = id
            joinAtMs = nowMs
            if (id.isNotEmpty()) {
                done.add(id)
                while (done.size > 16) done.remove(done.first())
            }
            return true
        }

        /** The stream screen opened and the menu is back (or the join failed): the next join may start. */
        fun settled() { joinId = null; pressOut = false }

        val joining: Boolean get() = joinId != null
    }

    /**
     * Two stream screens must never open for one start (the second's receivers bind ports the first holds): an open
     * while one is opening (asked, the menu not yet back in front) is dropped.
     */
    const val OPEN_HOLD_MS = 5_000L

    class StreamOpenGuard {
        private var openedAtMs = -1L
        val opening: Boolean get() = openedAtMs >= 0
        var dropped = 0; private set
        /** true = open it; false = one is already opening (inside [OPEN_HOLD_MS], the menu not back yet): dropped. */
        fun open(nowMs: Long): Boolean {
            if (openedAtMs >= 0 && nowMs - openedAtMs < OPEN_HOLD_MS) { dropped += 1; return false }
            openedAtMs = nowMs
            return true
        }
        /** The menu is in front again (the stream screen closed, or never came). */
        fun menuBack() { openedAtMs = -1L }
    }

    // ---- B356 (queue CZ): a switch in flight; shown only when the hub's `cast.switch` says `inflight` --------------

    /** The hub has PRIVYHUB_SWITCH_INFLIGHT (its `cast.switch.inflight` = 1). */
    fun inflightOffered(switchOn: Boolean, inflight: Int): Boolean = switchOn && inflight == 1

    /** With the in-flight hub the owner word is read every listener tick (one second), not every second tick. */
    fun ownerReadMs(inflight: Boolean): Long = if (inflight) POLL_MS else OWNER_READ_MS

    fun ownerReadDue(switchOn: Boolean, running: Boolean, sinceLastMs: Long, inflight: Boolean): Boolean =
        switchOn && running && sinceLastMs >= ownerReadMs(inflight)

    /** The status's moving word (`cast.switch.moving.here`): "away" = this device's game is going to [toName] —
     *  the bar shows "Playing on <name>" / SWITCH HERE at once, whatever the owner word still says. */
    fun shownWithMoving(word: OwnerWord, here: String?, toName: String?): OwnerWord =
        if (here == "away" && word.active) word.copy(ownedHere = false, ownerName = toName?.ifBlank { null } ?: "another device")
        else word

    /** A notice that changes the owner redraws the bar from it at once (no read first): the proof's 4.7 / 5.5 s. */
    fun redrawOnNotice(switchOn: Boolean, n: Notice): Boolean = switchOn && noticeChangesOwner(n)

    /** A pickup is joined unless it is a switch's own move that this run of the app did not press for (a restarted
     *  app's first poll handing it back: the proof's second join). A move's or a cast's pickup: as before. */
    fun pickupJoins(p: Pickup, pressedThisRun: Set<String>): Boolean =
        !(p.kind == "move" && p.switch && p.request !in pressedThisRun)

    /** The hub's answer to a stream report from a device that no longer owns the game (`ignored: not_owner`). */
    fun notOwnerAnswer(ignored: String?): Boolean = ignored == "not_owner"

    /** The words a stream screen closes with at the first not_owner answer (a start, a heartbeat or a ready). */
    fun notOwnerWords(ownerName: String?): String =
        refusedStreamWords(if (ownerName.isNullOrBlank()) "another device" else ownerName)

    // ---- B357 (queue CZ): a faster switch -----------------------------------------------------------------------------

    /** The hub's switch answer carries the join (PRIVYHUB_SWITCH_ONE_CALL; `cast.switch.one_call` = 1). */
    fun oneCallOffered(switchOn: Boolean, oneCall: Int): Boolean = switchOn && oneCall == 1

    /** The join's answer is taken from the switch's own answer only when the hub says one_call and sent a join. */
    fun usesJoinInAnswer(oneCall: Boolean, hasJoin: Boolean): Boolean = oneCall && hasJoin

    /** The ready gate on a join: the game was running smoothly a moment ago, so three clean ticks (the recovery's own
     *  count, the same checks); a fresh start keeps six. `debug.privyhub.join_gate=0` turns it off (six on a join). */
    const val JOIN_GATE_PROPERTY = "debug.privyhub.join_gate"
    const val READY_TICKS_FRESH = 6
    const val READY_TICKS_JOIN = 3

    fun joinGateOn(property: String?): Boolean = property?.trim() != "0"

    fun readyCleanTicks(recovery: Boolean, join: Boolean, gateOn: Boolean): Int = when {
        recovery -> READY_TICKS_JOIN            // the recovery's own count, as today
        join && gateOn -> READY_TICKS_JOIN
        else -> READY_TICKS_FRESH
    }

    fun joinGateFromSystem(): Boolean =
        try {
            val get = Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            joinGateOn(get.invoke(null, JOIN_GATE_PROPERTY) as? String)
        } catch (_: Throwable) {
            true
        }

    // ---- B359 (queue DA): what kept the in-flight line out; shown only when the hub says `inflight` ------------------

    /** The bar as drawn: the label's words, whether the label is on screen, whether the paused picture is. */
    data class BarDrawn(val label: String, val labelShown: Boolean, val pictureShown: Boolean)

    /**
     * The bar's drawn state. Today the label is hidden whenever a paused picture exists — and a game being switched is
     * paused until the other device resumes it, so "Playing on <name>" / SWITCH HERE stayed hidden 4.4-4.7 s (the fast
     * proof's 1/3). With the in-flight hub, a game owned elsewhere shows the label at once, over the picture (the
     * label's own dim backing). Without it: today's drawing, unchanged.
     */
    fun barDrawn(switchOn: Boolean, inflight: Boolean, ownedHere: Boolean?, ownerName: String?, paused: Boolean,
                 hasPausedFrame: Boolean): BarDrawn {
        val elsewhere = showsSwitchHere(switchOn, true, ownedHere)
        val label = when {
            elsewhere -> playingOnLine(ownerName) + "\n" + SWITCH_HERE.uppercase()
            paused -> "RESUME\nPLAYING"
            else -> "GAME\nRUNNING"
        }
        val shown = if (inflight && elsewhere) true else !hasPausedFrame
        return BarDrawn(label, shown, hasPausedFrame)
    }

    /** What a tap on the bar (the picture, its label, the title) does. */
    enum class Tap { OPEN, SWITCH_HERE, MOVING_AWAY }

    /** The status's moving word "away" (this device's game is going to another): the tap only says so — never a
     *  Switch here (the hub would refuse it) and never a stream (the fast proof's 5: a 1.3-s stream screen). */
    fun tapAction(switchOn: Boolean, inflight: Boolean, ownedHere: Boolean?, movingAwayTo: String?): Tap = when {
        inflight && movingAwayTo != null -> Tap.MOVING_AWAY
        showsSwitchHere(switchOn, true, ownedHere) -> Tap.SWITCH_HERE
        else -> Tap.OPEN
    }

    fun movingAwayWords(toName: String?): String =
        "It's moving to ${if (toName.isNullOrBlank()) "another device" else toName}."

    /** The status's moving word for this device: the other's name when this device's game is going away, else null. */
    fun movingAwayTo(inflight: Boolean, here: String?, toName: String?): String? =
        if (inflight && here == "away") (toName?.ifBlank { null } ?: "another device") else null

    /** What the app does with Switch here's refusal. With the in-flight hub a refusal never opens a stream: "moving"
     *  shows the hub's words; "owned_here" re-reads the owner and redraws the bar (the user taps again). Without it:
     *  today's (B351: "owned_here" opens the stream). */
    enum class Refusal { OPEN_STREAM, REDRAW, SAY }

    fun onSwitchRefused(inflight: Boolean, refused: String?): Refusal = when {
        refused == "owned_here" && !inflight -> Refusal.OPEN_STREAM
        refused == "owned_here" || refused == "no_game" -> Refusal.REDRAW
        else -> Refusal.SAY
    }

    // ---- B363 (queue DA): the gate on a warm join; only when the hub's answer to this stream's start says warm -------

    /** On a warm join (the hub's PRIVYHUB_SWITCH_WARM: the stream re-aimed, never stopped; the game was on screen a
     *  moment ago) the game resumes at the first decoded frame plus two clean ticks. `debug.privyhub.warm_gate=0` puts
     *  it back to the join's three; a fresh start keeps six; a join that fell back to a fresh start keeps three. */
    const val WARM_GATE_PROPERTY = "debug.privyhub.warm_gate"
    const val READY_TICKS_WARM = 2

    fun warmGateOn(property: String?): Boolean = property?.trim() != "0"

    /** The hub's answer to this stream's start: `warm: true` (a key only a hub with the warm line sends). */
    fun startWasWarm(answerWarm: Boolean?): Boolean = answerWarm == true

    fun readyCleanTicks(recovery: Boolean, join: Boolean, gateOn: Boolean, warm: Boolean, warmGateOn: Boolean): Int =
        when {
            recovery -> READY_TICKS_JOIN
            join && gateOn && warm && warmGateOn -> READY_TICKS_WARM
            else -> readyCleanTicks(recovery, join, gateOn)
        }

    fun warmGateFromSystem(): Boolean =
        try {
            val get = Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            warmGateOn(get.invoke(null, WARM_GATE_PROPERTY) as? String)
        } catch (_: Throwable) {
            true
        }
}
