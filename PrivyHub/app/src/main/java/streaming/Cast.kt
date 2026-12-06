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

    // ---- B365 (queue DB): the first device's stream closes on the notice inside 1.0 s ---------------------------------

    /** The picture quiet this long (a warm switch stopped this device's packets) → the cast status read at once. */
    const val QUIET_READ_MS = 250L
    /** How often the quiet is checked (a timed post on the main looper, never a busy loop). */
    const val QUIET_CHECK_MS = 100L

    /** `debug.privyhub.quiet_read=0` = no quiet read (the 1-s watch only, as before queue DB). */
    const val QUIET_READ_PROPERTY = "debug.privyhub.quiet_read"

    fun propertyOn(value: String?): Boolean = value?.trim() != "0"

    private fun systemProperty(name: String): String? =
        try {
            Class.forName("android.os.SystemProperties").getMethod("get", String::class.java).invoke(null, name) as? String
        } catch (_: Throwable) {
            null
        }

    fun quietReadFromSystem(): Boolean = propertyOn(systemProperty(QUIET_READ_PROPERTY))

    /** One read a quiet spell, only on a switch-capable hub's watched stream; no picture yet (-1) is not quiet. */
    fun quietReadDue(on: Boolean, outputAgeMs: Long, readThisSpell: Boolean): Boolean =
        on && outputAgeMs >= QUIET_READ_MS && !readThisSpell

    // ---- B369 (queue DB): picture → resumed on a warm join ---------------------------------------------------------

    const val WARM_TICK_PROPERTY = "debug.privyhub.warm_tick_ms"
    const val WARM_TICK_MS = 250L
    const val UI_TICK_MS = 500L

    /** The warm join's gate tick: 250 ms; the property's value (100-500 ms) else; 500 (or `0`) puts it back. */
    fun warmTickMs(property: String?): Long {
        val v = property?.trim().orEmpty()
        if (v.isEmpty()) return WARM_TICK_MS
        if (v == "0") return UI_TICK_MS
        val n = v.toLongOrNull() ?: return WARM_TICK_MS
        return n.coerceIn(100L, UI_TICK_MS)
    }

    /** The gate on its own faster tick: only a warm join's (the hub said `warm`), not in a recovery; a fresh start never. */
    fun fastGateOn(warm: Boolean, joinGate: Boolean, recovery: Boolean, tickMs: Long): Boolean =
        warm && joinGate && !recovery && tickMs < UI_TICK_MS

    /** When a gate of `ticks` clean ticks at `tickMs` can release, from the first frame: a baseline tick, then the clean
     *  ticks, the first frame landing anywhere inside a tick (ms, from..until). */
    fun releaseWindowMs(ticks: Int, tickMs: Long): Pair<Long, Long> = Pair(ticks * tickMs, (ticks + 1) * tickMs)

    fun warmTickFromSystem(): Long =
        try {
            val get = Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            warmTickMs(get.invoke(null, WARM_TICK_PROPERTY) as? String)
        } catch (_: Throwable) {
            WARM_TICK_MS
        }

    // ---- B370 (queue DB): a warm join with no picture falls back inside the same switch -------------------------------

    /** No released game this long after a warm start's answer, and the picture quiet (none, or stopped): a fresh start. */
    const val WARM_PICTURE_BOUND_MS = 2_500L
    /** The fresh start's own bound; past it, the join has failed: the game goes back to the first device at once. */
    const val FRESH_PICTURE_BOUND_MS = 6_000L
    const val PICTURE_QUIET_MS = 500L

    enum class NoPicture { WAIT, FRESH_START, GIVE_BACK }

    /**
     * One look, on the gate's tick, at a join's stream that has not resumed yet. `warm` = this stream was re-aimed (the
     * hub said so); `fellBack` = this is the fresh start of a warm join that had no picture (once per switch).
     * A picture that is flowing is never cut (the gate's own timeout handles a picture that is only unsteady).
     */
    fun noPicture(warm: Boolean, fellBack: Boolean, released: Boolean, sinceAnswerMs: Long, outputAgeMs: Long): NoPicture {
        if (released || sinceAnswerMs < 0L) return NoPicture.WAIT
        val quiet = outputAgeMs < 0L || outputAgeMs >= PICTURE_QUIET_MS
        if (!quiet) return NoPicture.WAIT
        return when {
            fellBack && sinceAnswerMs >= FRESH_PICTURE_BOUND_MS -> NoPicture.GIVE_BACK
            warm && !fellBack && sinceAnswerMs >= WARM_PICTURE_BOUND_MS -> NoPicture.FRESH_START
            else -> NoPicture.WAIT
        }
    }

    /** `debug.privyhub.warm_fall_back=0` = no fall-back (a warm join with no picture waits for the hub's 45-s bound). */
    const val WARM_FALL_BACK_PROPERTY = "debug.privyhub.warm_fall_back"

    fun warmFallBackFromSystem(): Boolean = propertyOn(systemProperty(WARM_FALL_BACK_PROPERTY))

    /** The switches (by move id) whose warm join already fell back to a fresh start: never twice. Process-wide. */
    private val fellBackMoves = java.util.Collections.synchronizedSet(HashSet<String>())

    fun markFellBack(move: String): Boolean = move.isNotEmpty() && fellBackMoves.add(move)

    fun fellBack(move: String): Boolean = move.isNotEmpty() && fellBackMoves.contains(move)

    const val NO_PICTURE_WORDS = "The game didn't show here, so it went back to the other device."

    // ---- B373 / B374 (queue DC): a stall after the first frame is a keyframe ask; no bound after the resume ----------

    /** After a join's first frame, the picture quiet this long: the keyframe asked at once and the decoder let give way
     *  at the hub's next parameter sets (before: the play watch's 2 s, then the resume watch's 1.5 s: about 2.8 s). */
    const val STALL_QUIET_MS = 500L
    /** After the ask, a new frame inside this bound, else the fall-back. The running encoder takes no runtime keyframe
     *  (`keyframe_request.py` NO_RUNTIME_IDR), so what follows the ask is the next natural IDR, at most 250 ms away
     *  (GOP 15 at 60 fps), with its in-band parameter sets, on which the decoder gives way; the emulator's fresh decoder
     *  gave its first output 360-550 ms after its keyframe (12-05). 250 + 550 = 800, rounded up to the gate's 250-ms
     *  tick: 1,000 ms. */
    const val STALL_ASK_BOUND_MS = 1_000L
    /** Asks a join gets; then a quiet picture falls back as before B373 (a flapping picture never holds a switch). */
    const val STALL_ASKS_MAX = 2
    /** `debug.privyhub.stall_ask=0` = no ask: a warm join's stall falls back at B370's 2.5 s, as before queue DC. */
    const val STALL_ASK_PROPERTY = "debug.privyhub.stall_ask"

    fun stallAskFromSystem(): Boolean = propertyOn(systemProperty(STALL_ASK_PROPERTY))

    enum class JoinLook { WAIT, ASK_KEYFRAME, FRESH_START, GIVE_BACK }

    /**
     * One join's watch, looked at on the gate's tick until the game is resumed here. Pure, on the caller's clock.
     * - B374: once the ready is sent and answered ([onResumed]), every fall-back and give-back bound is cancelled for
     *   good: a later stall (the link recovery re-enters the gate and reads "not released") never gives back a game the
     *   hub has already moved here (12-05 21:29:30Z). A ready in flight holds every bound too.
     * - B373 (with [stallAsk], a warm join or its fresh start): after the first frame, a quiet of [STALL_QUIET_MS] asks
     *   for a keyframe at once; a warm join falls back to a fresh start only if no frame follows the ask inside
     *   [STALL_ASK_BOUND_MS]; the fresh start of a fallen-back join keeps its own 6-s give-back. A join with no first
     *   frame at all keeps B370's fall-back. Without [stallAsk]: B370's [noPicture], unchanged.
     */
    class JoinWatch(val stallAsk: Boolean, val rebuildNotYet: Boolean = false, val fallBackAfterAsk: Boolean = false) {
        var resumed = false; private set
        var asks = 0; private set
        private var askAtMs = -1L
        /** B388: the join's last ask, never cleared by a frame (the fall-back is held [STALL_ASK_BOUND_MS] past it). */
        private var lastAskAtMs = -1L

        /** The ready sent and answered `released`: no bound of this join fires from here. */
        fun onResumed() { resumed = true; askAtMs = -1L }

        /**
         * [rebuildNotYetMs] (B388): how long ago the current decoder was built by a give-way (or 0 while the give-way's
         * rebuild is still waiting), and only while it has shown no frame; -1 = not a rebuilt decoder, or it has shown
         * one. With [rebuildNotYet], such a decoder is "not yet" (no ask, no fall-back judged) until its first frame or
         * [REBUILD_SPACING_MS]. With [fallBackAfterAsk], no fall-back sooner than [STALL_ASK_BOUND_MS] after the last ask.
         */
        fun look(nowMs: Long, warm: Boolean, fellBack: Boolean, released: Boolean, readyInFlight: Boolean,
                 sinceAnswerMs: Long, outputAgeMs: Long, hadFirstFrame: Boolean, rebuildNotYetMs: Long = -1L): JoinLook {
            val out = lookRaw(nowMs, warm, fellBack, released, readyInFlight, sinceAnswerMs, outputAgeMs, hadFirstFrame,
                rebuildNotYetMs)
            if (out == JoinLook.ASK_KEYFRAME) lastAskAtMs = nowMs
            if (fallBackAfterAsk && (out == JoinLook.FRESH_START || out == JoinLook.GIVE_BACK) &&
                lastAskAtMs >= 0L && nowMs - lastAskAtMs < STALL_ASK_BOUND_MS) return JoinLook.WAIT
            return out
        }

        private fun lookRaw(nowMs: Long, warm: Boolean, fellBack: Boolean, released: Boolean, readyInFlight: Boolean,
                            sinceAnswerMs: Long, outputAgeMs: Long, hadFirstFrame: Boolean,
                            rebuildNotYetMs: Long): JoinLook {
            if (resumed || released || readyInFlight || sinceAnswerMs < 0L) return JoinLook.WAIT
            if (rebuildNotYet && rebuildNotYetMs in 0L until REBUILD_SPACING_MS) return JoinLook.WAIT   // B388
            if (stallAsk && (warm || fellBack) && hadFirstFrame) {
                // no output since the decoder gave way (-1) counts as quiet once there was a first frame
                val quiet = outputAgeMs < 0L || outputAgeMs >= STALL_QUIET_MS
                if (askAtMs >= 0L) {
                    val sinceAsk = nowMs - askAtMs
                    if (outputAgeMs in 0L until sinceAsk) { askAtMs = -1L; return JoinLook.WAIT }   // a frame followed
                    if (sinceAsk < STALL_ASK_BOUND_MS) return JoinLook.WAIT
                    askAtMs = -1L
                    if (warm && !fellBack) return JoinLook.FRESH_START                            // none followed
                } else if (quiet && asks < STALL_ASKS_MAX) {
                    askAtMs = nowMs
                    asks++
                    return JoinLook.ASK_KEYFRAME
                }
                // (otherwise the picture is not quiet, and B370's rule below waits too: no 2.5-s fall-back while it flows)
            }
            return when (noPicture(warm, fellBack, false, sinceAnswerMs, outputAgeMs)) {
                NoPicture.WAIT -> JoinLook.WAIT
                NoPicture.FRESH_START -> JoinLook.FRESH_START
                NoPicture.GIVE_BACK -> JoinLook.GIVE_BACK
            }
        }
    }

    // ---- B375 (queue DC): the bar inside 1.0 s, from the menu and from the stream -------------------------------------

    /** The menu's poll while this device may be told its game moved (the notice rides on the poll). */
    const val OWNER_POLL_MS = 250L
    /** `debug.privyhub.owner_poll=0` = the 1-s poll always, as before queue DC. */
    const val OWNER_POLL_PROPERTY = "debug.privyhub.owner_poll"

    fun ownerPollFromSystem(): Boolean = propertyOn(systemProperty(OWNER_POLL_PROPERTY))

    /** Every 250 ms on a hub with the switch in flight while this device owns the running game or its game is going
     *  away (the 12-05 proof: the bar at 1.01-1.02 s, one 1-s poll after the notice); else the 1-s poll. */
    fun menuPollMs(on: Boolean, inflight: Boolean, ownedHere: Boolean?, movingAwayTo: String?): Long =
        if (on && inflight && (ownedHere == true || movingAwayTo != null)) OWNER_POLL_MS else POLL_MS

    /** Once the stream has read a notice that closes it, its desync check stops: no "Reconnecting…" over the close, no
     *  desync sent for a game that moved (the 12-05 proof: drawn at 1.22 s while the screen closed). */
    fun desyncCheckOn(closingOnNotice: Boolean): Boolean = !closingOnNotice

    // ---- B378 (queue DD): the stream screen closes at once on a notice ------------------------------------------------

    /** Why the stream screen closes. Only [NOTICE] (a "moved" or "ended" notice read by the screen's own watch) is
     *  changed by B378; a close the person asked for (Back, END), a refusal's close and the watch's code are not. */
    enum class CloseWhy { NOTICE, PERSON, REFUSED, CODE, OTHER }

    /** `debug.privyhub.notice_close=0` = the close on a notice as before queue DD: the window's close transition, and
     *  the stream's pipeline stopped on the main thread when its surface goes. */
    const val NOTICE_CLOSE_PROPERTY = "debug.privyhub.notice_close"

    fun noticeCloseFromSystem(): Boolean = propertyOn(systemProperty(NOTICE_CLOSE_PROPERTY))

    /** The close finishes with no window transition: the menu's first frame (with the bar) is the next thing drawn
     *  (12-05 proof 3: the transition ran 1.13 s once, the bar seen only as it ended, 1.28 s). */
    fun closeWithoutTransition(on: Boolean, why: CloseWhy): Boolean = on && why == CloseWhy.NOTICE

    /** The pipeline's stop (the threads' joins, up to 4.5 s together, and the codec's release) leaves the main thread
     *  when the surface goes on such a close, so the menu's bar redraw (posted to the same thread) is not held. */
    fun stopOffMainThread(on: Boolean, finishing: Boolean, closingOnNotice: Boolean): Boolean =
        on && finishing && closingOnNotice

    // ---- B379 (queue DD): every ask of a join lets the decoder give way ----------------------------------------------

    /** `debug.privyhub.ask_give_way=0` = queue DC's ask: a second ask while the resume watch is still up (its 5-s run
     *  after the first ask's picture) is sent with the decoder not let give way. */
    const val ASK_GIVE_WAY_PROPERTY = "debug.privyhub.ask_give_way"

    fun askGiveWayFromSystem(): Boolean = propertyOn(systemProperty(ASK_GIVE_WAY_PROPERTY))

    // ---- B383 (queue DE): the bar on the menu's first frame after a close on a notice --------------------------------

    /** `debug.privyhub.hand_notice=0` = nothing handed: the menu's bar waits for its own status read, as queue DD. */
    const val HAND_NOTICE_PROPERTY = "debug.privyhub.hand_notice"

    fun handNoticeFromSystem(): Boolean = propertyOn(systemProperty(HAND_NOTICE_PROPERTY))

    /** A handed notice older than this is not drawn (the menu came back for some other reason, much later). */
    const val HANDED_NOTICE_MAX_MS = 5_000L

    /** Handed over only on a close on a notice ("moved" / "ended"); no other close hands anything. */
    fun handsNotice(on: Boolean, closingOnNotice: Boolean, n: Notice): Boolean =
        on && closingOnNotice && closesStream(n)

    @Volatile private var handed: Pair<Notice, Long>? = null

    /** The stream screen, just before its close on a notice. */
    fun handNotice(n: Notice, nowMs: Long) { handed = n to nowMs }

    /** The menu, in onResume (before its first frame): the notice once, or null (none, or older than the bound). */
    fun takeHandedNotice(nowMs: Long): Notice? {
        val h = handed ?: return null
        handed = null
        return if (nowMs - h.second in 0..HANDED_NOTICE_MAX_MS) h.first else null
    }

    enum class HandedBar { MOVED, ENDED, NONE }

    /** How the menu's first frame draws the bar from a handed notice: "Moved to <name>" holds it elsewhere (the B351
     *  hold); "ended" takes it down; anything else draws nothing from it. The next status read confirms either. */
    fun handedBar(switchOn: Boolean, n: Notice): HandedBar = when {
        !switchOn -> HandedBar.NONE
        movedToName(n) != null -> HandedBar.MOVED
        n.kind == "ended" -> HandedBar.ENDED
        else -> HandedBar.NONE
    }

    // ---- B384 (queue DE): the right words on a switch away --------------------------------------------------------

    /** `debug.privyhub.not_owner_notice=0` = a not_owner answer closes with "can't open here" at once, as queue DD. */
    const val NOT_OWNER_NOTICE_PROPERTY = "debug.privyhub.not_owner_notice"

    fun notOwnerNoticeFromSystem(): Boolean = propertyOn(systemProperty(NOT_OWNER_NOTICE_PROPERTY))

    enum class NotOwnerRead { PLAIN, NOTICE, READ_FIRST, CLOSING }

    /**
     * B384: what a stream screen does with a `not_owner` answer. [moving]: the answer says the game is moving (a
     * `moving` word; tonight's hub logs it but does not send it); [closingOnNotice]: a "moved"/"ended" notice is
     * already closing the screen; [noticeReadable]: the screen reads the hub's notices (it has a host and the cast
     * watch). CLOSING = nothing more (the notice's words stand); NOTICE = "Moved to <name>" and the close on a notice;
     * READ_FIRST = the notice read now, and the plain words only if it finds no notice that closes the screen.
     */
    fun notOwnerRead(on: Boolean, moving: Boolean, closingOnNotice: Boolean, noticeReadable: Boolean): NotOwnerRead =
        when {
            !on -> NotOwnerRead.PLAIN
            closingOnNotice -> NotOwnerRead.CLOSING
            moving -> NotOwnerRead.NOTICE
            noticeReadable -> NotOwnerRead.READ_FIRST
            else -> NotOwnerRead.PLAIN
        }

    /** An answer's `moving` word (the raw value): 1, "1" or true. Absent (tonight's hub) = false. */
    fun answerSaysMoving(raw: Any?): Boolean = raw == 1 || raw == true || raw == "1" || raw == "true"

    /** B384: the words of a move read from a not_owner answer (the same words as the hub's notice). */
    fun movedWords(ownerName: String?): String =
        "Moved to " + (if (ownerName.isNullOrBlank()) "another device" else ownerName.trim())

    // ---- B385 (queue DE): one decoder rebuild at a time ------------------------------------------------------------

    /** `debug.privyhub.one_rebuild=0` = queue DD's give-way: each parameter set after an ask may rebuild at once. */
    const val ONE_REBUILD_PROPERTY = "debug.privyhub.one_rebuild"

    fun oneRebuildFromSystem(): Boolean = propertyOn(systemProperty(ONE_REBUILD_PROPERTY))

    /**
     * B385: the most a rebuilt decoder is given for its first output before the next parameter sets may rebuild it
     * again. An ask's bound is [STALL_ASK_BOUND_MS] (1 s) and it may rebuild [ResumeWatch.MAX_GIVE_WAY] (3) times, so
     * three rebuilds at this spacing still fit inside it (0.9 s); a hardware decoder fed parameter sets and a keyframe
     * gives its first output well inside it. Why three came inside 0.1 s: the receiver calls back at every SPS and
     * every PPS (two calls a keyframe), and after a join's ask the give-way wait is 0 and the new decoder was judged on
     * the old decoder's frame count until the watch's next 250-ms tick, so each call rebuilt until the cap of 3.
     */
    const val REBUILD_SPACING_MS = 300L

    enum class Rebuild { GO, WAIT_RELEASE, WAIT_OUTPUT }

    /**
     * B385: may a give-way rebuild begin now? [replacedReleased]: the decoder an earlier rebuild replaced has finished
     * its own release (true if none); [sinceGiveWayBuildMs]: how long ago the current decoder was built by a give-way
     * (-1 = it was not); [renderedSinceBuild]: its frames shown. Off = queue DD's rule (always [Rebuild.GO]).
     */
    fun rebuildNow(on: Boolean, replacedReleased: Boolean, sinceGiveWayBuildMs: Long, renderedSinceBuild: Long): Rebuild {
        if (!on) return Rebuild.GO
        if (!replacedReleased) return Rebuild.WAIT_RELEASE
        if (sinceGiveWayBuildMs in 0 until REBUILD_SPACING_MS && renderedSinceBuild == 0L) return Rebuild.WAIT_OUTPUT
        return Rebuild.GO
    }

    // ---- B388 (queue DF): proof 6's two fix-ups of a warm join's asks -----------------------------------------------

    /** `debug.privyhub.rebuild_not_yet=0` = queue DE's look: a rebuilt decoder with no frame yet reads as quiet at once
     *  (proof 6: the join's second ask spent 0.34-0.75 s after the first, inside the rebuild's own 300 ms). */
    const val REBUILD_NOT_YET_PROPERTY = "debug.privyhub.rebuild_not_yet"

    fun rebuildNotYetFromSystem(): Boolean = propertyOn(systemProperty(REBUILD_NOT_YET_PROPERTY))

    /** `debug.privyhub.fall_back_after_ask=0` = queue DE's: the 2.5-s fall-back may run at once after a frame followed
     *  the join's last ask (proof 6: 0.47 s and 0.99 s after the second ask). */
    const val FALL_BACK_AFTER_ASK_PROPERTY = "debug.privyhub.fall_back_after_ask"

    fun fallBackAfterAskFromSystem(): Boolean = propertyOn(systemProperty(FALL_BACK_AFTER_ASK_PROPERTY))

    /** B388: the rebuilt decoder's "not yet" age for [JoinWatch.look]: the ms since a give-way began while it still
     *  waits to rebuild ([giveWayWaitingSinceMs], -1 = not waiting), else the ms since a give-way build while that
     *  decoder has shown nothing, else -1. Counted from the give-way, so a release that never comes holds nothing
     *  past [REBUILD_SPACING_MS]. */
    fun rebuildNotYetMs(nowMs: Long, giveWayWaitingSinceMs: Long, giveWayBuiltAtMs: Long, renderedSinceBuild: Long): Long =
        when {
            giveWayWaitingSinceMs >= 0L -> (nowMs - giveWayWaitingSinceMs).coerceAtLeast(0L)
            giveWayBuiltAtMs >= 0L && renderedSinceBuild == 0L -> (nowMs - giveWayBuiltAtMs).coerceAtLeast(0L)
            else -> -1L
        }

    // ---- B380 (queue DD): the join's look every 100 ms --------------------------------------------------------------

    /** While a warm join waits for its picture to move, it is looked at this often (the quiet read's own check), so the
     *  ask comes at 0.5-0.6 s of quiet (on the gate's 250-ms tick: 509-751 ms, 12-05 proof 3). */
    const val JOIN_LOOK_MS = 100L
    /** `debug.privyhub.join_look_ms`: 100 (absent); the value, 50-250 ms; `250` or `0` = tonight's (the gate's tick). */
    const val JOIN_LOOK_PROPERTY = "debug.privyhub.join_look_ms"

    fun joinLookMs(property: String?): Long {
        val v = property?.trim().orEmpty()
        if (v.isEmpty()) return JOIN_LOOK_MS
        if (v == "0") return WARM_TICK_MS
        val n = v.toLongOrNull() ?: return JOIN_LOOK_MS
        return n.coerceIn(50L, WARM_TICK_MS)
    }

    fun joinLookFromSystem(): Long = joinLookMs(systemProperty(JOIN_LOOK_PROPERTY))

    /** The look on its own tick only when it is faster than the gate's (else the gate's tick looks, as tonight). */
    fun joinLookOwnTick(lookMs: Long, gateTickMs: Long): Boolean = lookMs < gateTickMs

    /** When the ask comes, in ms of quiet, for a picture that stopped [phaseMs] after a look, looked at every [tickMs]:
     *  the first look at or past [STALL_QUIET_MS]. For the tests and the record (100 → 500-599; 250 → 500-749). */
    fun askAtQuietMs(tickMs: Long, phaseMs: Long): Long {
        var t = tickMs - phaseMs
        while (t < STALL_QUIET_MS) t += tickMs
        return t
    }
}
