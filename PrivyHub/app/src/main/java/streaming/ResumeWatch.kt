package com.safeiot.privyhub.streaming

/**
 * B307 (queue CO): Home and back never leaves a frozen picture. The user, 12-03: "the app froze a bit returning from
 * a home press. A back then resume fixed it". On every return to a stream that is still running (the activity
 * resumed after a pause, the session kept by the surface hold or never lost), the watch reads the frames shown:
 *  - they advance by [pickFrames] within [boundMs] -> picked up (nothing done; counted);
 *  - none by [keyframeAtMs] -> one keyframe request to the hub (honoured only where the hub's loss guard is on); until
 *    it picks up, a decoder that shows nothing gives way to the hub's next parameter sets (the activity);
 *  - none by [boundMs] -> the stream is ended the clean way, as Back ends it (the paused frame, the resume prompt), with
 *    the code [CODE] on the screen, in the log and in the report.
 * Pure and driven by the caller's clock, so the JVM tests run it on a made-up one.
 */
class ResumeWatch(
    val keyframeAtMs: Long = 1_500L,
    // 15 s: the hub's own recovery after a long stall (the handover about 5 s after the stall, then an encoder restart
    // of 4.8-8.0 s in the emulator, 12-03) sends its keyframe up to about 13 s after the stall
    val boundMs: Long = 15_000L,
    val pickFrames: Long = 10L,
    /** B330: after the pick-up the watch stays up until the picture has run this long with no gap of [gapMs]
     *  (0 = before B330: the watch stands down at the pick-up). A picture that stops inside it goes the same way
     *  as no picture: a keyframe asked, a decoder reset within the limits, then the code with RESUME. */
    val runMs: Long = 0L,
    val gapMs: Long = 1_000L
) {
    companion object {
        const val CODE = "resume_no_picture"
        const val TICK_MS = 250L
        /** B319 (queue CQ): the words on the screen at the bound; the menu shows them until dismissed. */
        const val MESSAGE = "Could not bring the game back. Code: $CODE"
        /** B319: a decoder built after a return gives way only once it has had this long and shown nothing. */
        const val GIVE_WAY_AFTER_MS = 1_500L
        /** B319: and at most this many times a return (12-03: 60 resets, one at every parameter set). */
        const val MAX_GIVE_WAY = 3

        @Volatile private var pendingNotice: String? = null

        /** B323: the codes in a row (a return's, then each start after the code that ended with it); a picture or a
         *  start from the menu clears it. At [SOFTWARE_AFTER_CODES] the next RESUME builds the software decoder. */
        @Volatile var codesInARow = 0
        const val SOFTWARE_AFTER_CODES = 2

        /** B323: the decoder a start uses: the software one only for a RESUME after two codes in a row. */
        fun softwareFor(afterCode: Boolean, codes: Int): Boolean = afterCode && codes >= SOFTWARE_AFTER_CODES

        /** B319: the stream screen leaves [MESSAGE] for the menu. */
        fun leaveNotice(text: String = MESSAGE) { pendingNotice = text }

        /** B319: the menu takes it once (null = nothing to show). */
        fun takeNotice(): String? { val t = pendingNotice; pendingNotice = null; return t }
    }

    enum class Action { NONE, ASK_KEYFRAME, PICKED_UP, END,
        /** B330: the picture stopped inside the run: watched again as no picture. */ STOPPED,
        /** B330: the picture ran [runMs] with no gap: the watch stands down. */ HELD }

    private var armedAtMs = -1L
    private var baseFrames = 0L
    private var asked = false

    var returns = 0L; private set
    var pickedUp = 0L; private set
    var keyframesAsked = 0L; private set
    var ended = 0L; private set
    var lastPickMs = -1L; private set
    /** B323: starts asked by RESUME after the code, each watched as a return (counted in [returns] too). */
    var afterCodeStarts = 0L
    @Volatile var decoderResets = 0L; private set

    @Volatile private var armedFlag = false
    /** Read from the receive thread too. */
    val armed: Boolean get() = armedFlag

    /** A return to the running stream at [nowMs], the frames shown so far [renderedNow]. */
    fun onReturn(nowMs: Long, renderedNow: Long) {
        armedAtMs = nowMs
        armedFlag = true
        baseFrames = renderedNow
        asked = false
        giveWays = 0
        running = false; stopped = false
        returns++
    }

    // B330: the run after the pick-up, and a picture that stopped (in the run, or in ordinary play)
    private var running = false
    private var runStartMs = -1L
    private var lastAdvanceMs = -1L
    private var lastFrames = 0L
    private var stopped = false
    private var stoppedAtMs = -1L
    private var stoppedFrames = 0L
    var held = 0L; private set
    var stoppedInRun = 0L; private set
    var stuckInPlay = 0L; private set
    /** B330: true while the picture is running out its bound (picked up, not yet held). */
    val inRun: Boolean get() = armedFlag && running

    private fun enterStopped(atMs: Long, renderedNow: Long) {
        giveWayAfterMs = GIVE_WAY_AFTER_MS   // B373: only a join's stall ask shortens it, after this
        running = false
        stopped = true; stoppedAtMs = atMs; stoppedFrames = renderedNow
        armedAtMs = atMs; armedFlag = true
        baseFrames = renderedNow
        asked = false
    }

    /**
     * B330: in ordinary play, frames arriving and none shown since [stoppedAtMs] (the play watch): watched as a
     * return whose picture stopped (no new return counted; the decoder may give way though it showed frames).
     */
    fun onStuckInPlay(nowMs: Long, stoppedAt: Long, renderedNow: Long) {
        if (armedFlag) return
        giveWays = 0
        stuckInPlay++
        enterStopped(minOf(stoppedAt, nowMs), renderedNow)
    }

    /**
     * B373 (queue DC): a join's picture stopped after its first frame and the keyframe was asked at once (the caller
     * sent it): watched as [onStuckInPlay], but the decoder that showed it may give way at the hub's very next
     * parameter sets (no 1.5-s wait) and the watch asks nothing more itself. False = the watch was already up (its own
     * rules stand). Before queue DC this case waited for the play watch's 2 s and then the 1.5 s.
     */
    fun onJoinStall(nowMs: Long, stoppedAt: Long, renderedNow: Long, everyAsk: Boolean = false): Boolean {
        // B379 (queue DD, [everyAsk]): the watch still up (the 5-s run after the first ask's picture, or a stop whose
        // frame count is stale) no longer refuses: the stop is taken again from this stall, so the decoder may give way
        // at the next parameter sets. What stops a rebuild loop stands: [MAX_GIVE_WAY] give-ways an ask, and the join's
        // own [Cast.STALL_ASKS_MAX] asks (so 6 rebuilds at most), each ask's bound ending in one fresh start a switch.
        if (armedFlag && !everyAsk) return false
        giveWays = 0
        joinStalls++
        enterStopped(minOf(stoppedAt, nowMs), renderedNow)
        giveWayAfterMs = 0L
        asked = true
        return true
    }

    var joinStalls = 0L; private set
    /** The give-way wait of the stop being watched: [GIVE_WAY_AFTER_MS], or 0 after a join's stall ask (B373). */
    private var giveWayAfterMs = GIVE_WAY_AFTER_MS

    private var giveWays = 0

    /**
     * B319: may the decoder built at [builtAtMs], which has shown [rendered] frames, give way to the hub's next
     * parameter sets at [nowMs]? Only while the watch is armed, only a decoder that has shown nothing for
     * [GIVE_WAY_AFTER_MS], and at most [MAX_GIVE_WAY] times a return. A yes is counted as a decoder reset.
     */
    @Synchronized
    fun mayGiveWay(nowMs: Long, builtAtMs: Long, rendered: Long): Boolean {
        if (!armedFlag || running) return false
        // B330: a picture that stopped: the decoder that showed it gives way once it has shown nothing more for
        // the same 1.5 s (before B330 only a decoder that had shown nothing at all)
        val stuckSince = stopped && rendered <= stoppedFrames && nowMs - stoppedAtMs >= giveWayAfterMs
        if (!stuckSince) {
            if (rendered > 0L) return false
            if (builtAtMs < 0L || nowMs - builtAtMs < GIVE_WAY_AFTER_MS) return false
        }
        if (giveWays >= MAX_GIVE_WAY) return false
        giveWays++
        decoderResets++
        return true
    }

    /** A new decoder from [renderedNow] (its count starts again): the frames are counted from there. */
    fun rebase(renderedNow: Long) {
        baseFrames = renderedNow
        if (stopped) stoppedFrames = renderedNow
        if (running) lastFrames = renderedNow
    }

    /** The stream ended or the activity left again: nothing more to watch. */
    fun disarm() {
        armedAtMs = -1L
        armedFlag = false
        running = false; stopped = false
    }

    fun tick(nowMs: Long, renderedNow: Long): Action {
        if (running) {   // B330: the picture runs out its bound, or it stopped
            if (renderedNow != lastFrames) { lastFrames = renderedNow; lastAdvanceMs = nowMs }
            if (nowMs - lastAdvanceMs >= gapMs) {
                stoppedInRun++
                enterStopped(lastAdvanceMs, renderedNow)
                return Action.STOPPED
            }
            if (nowMs - runStartMs >= runMs) {
                running = false; armedAtMs = -1L; armedFlag = false
                held++
                return Action.HELD
            }
            return Action.NONE
        }
        if (armedAtMs < 0L) return Action.NONE
        val waited = nowMs - armedAtMs
        if (renderedNow - baseFrames >= pickFrames) {
            pickedUp++
            lastPickMs = waited
            stopped = false
            if (runMs > 0L) {   // B330: stay up until the picture has run
                running = true; runStartMs = nowMs; lastAdvanceMs = nowMs; lastFrames = renderedNow
            } else {
                armedAtMs = -1L; armedFlag = false
            }
            return Action.PICKED_UP
        }
        if (waited >= boundMs) {
            armedAtMs = -1L; armedFlag = false
            ended++
            return Action.END
        }
        if (!asked && waited >= keyframeAtMs) {
            asked = true
            keyframesAsked++
            return Action.ASK_KEYFRAME
        }
        return Action.NONE
    }

    /** Returns where the keyframe kept while away was shown at once (the activity counts it). */
    var keptShown = 0L

    /** The report's `resume_watch` object as plain numbers. */
    fun reportFields(): LinkedHashMap<String, Long> = linkedMapOf(
        "returns" to returns, "picked_up" to pickedUp, "keyframes_asked" to keyframesAsked, "ended" to ended,
        "last_pick_ms" to lastPickMs, "kept_keyframe_shown" to keptShown, "decoder_resets" to decoderResets
    ).also {
        if (ended > 0L) it["code"] = 1L
        if (afterCodeStarts > 0L) it["after_code_starts"] = afterCodeStarts   // B323 (no key before the first)
        if (runMs > 0L) { it["held"] = held; it["stopped_in_run"] = stoppedInRun; it["stuck_in_play"] = stuckInPlay }   // B330
    }   // B319: the code was shown (the report's resume_watch.code = 1)
}

/**
 * B307: what the hub sends while the screen is away. The hub restarts its encoder during a long stall and sends the
 * parameter sets and one keyframe once; with no surface there is no decoder, so they were dropped and the picture
 * never came back (12-03: 3 of 5 Home-and-back in the emulator). Kept here: the last parameter sets, the last
 * keyframe and at most [MAX_AFTER] frames after it (the decoder's input queue holds 4); more after it, or none, and
 * nothing is kept (the watch asks for a keyframe and, at its bound, ends the stream the clean way).
 */
class AwayKeyframe {
    companion object {
        const val MAX_AFTER = 3

        /** An Annex B access unit holding an IDR slice (NAL type 5). */
        fun hasIdr(au: ByteArray): Boolean {
            var i = 0
            while (i + 3 < au.size) {
                if (au[i] == 0.toByte() && au[i + 1] == 0.toByte() &&
                    (au[i + 2] == 1.toByte() || (au[i + 2] == 0.toByte() && au[i + 3] == 1.toByte()))) {
                    val h = if (au[i + 2] == 1.toByte()) i + 3 else i + 4
                    if (h < au.size && (au[h].toInt() and 0x1f) == 5) return true
                    i = h
                } else {
                    i++
                }
            }
            return false
        }
    }

    var sps: ByteArray? = null; private set
    var pps: ByteArray? = null; private set
    private var idr: Pair<ByteArray, Long>? = null
    private val after = ArrayList<Pair<ByteArray, Long>>()
    private var overflowed = false

    fun onParameterSets(s: ByteArray, p: ByteArray) { sps = s; pps = p }

    fun onAccessUnit(au: ByteArray, ptsUs: Long) {
        if (hasIdr(au)) {
            idr = au to ptsUs; after.clear(); overflowed = false
        } else if (idr != null && !overflowed) {
            if (after.size < MAX_AFTER) after += au to ptsUs else overflowed = true
        }
    }

    /** The frames to feed a new decoder, the keyframe first; null when nothing whole is kept. Clears what it held. */
    fun take(): List<Pair<ByteArray, Long>>? {
        val k = idr
        val out = if (k != null && !overflowed && sps != null && pps != null) listOf(k) + after else null
        clear()
        return out
    }

    fun clear() { idr = null; after.clear(); overflowed = false }
}

/**
 * B330 (queue CS): in ordinary play, frames arriving and none shown (the decoder's queued count rising, its shown
 * count still) for [stuckMs] is the same fault as a return with no picture: the activity hands it to the
 * [ResumeWatch] (a keyframe asked, the decoder reset within the limits, then the code with RESUME), so a stuck
 * decoder is never the user's to notice first. Before B330 nothing in the app answered it: the hub's own stall
 * pause and encoder restarts came, and a decoder that had stopped showing stayed as it was. Pure; the caller's clock.
 */
class PlayWatch(val stuckMs: Long = 2_000L, val minArrived: Long = 10L) {
    private var lastShown = -1L
    private var lastShownAtMs = -1L
    private var queuedAtShown = 0L
    var stuck = 0L; private set
    /** When the picture last advanced (for the watch's own clock). */
    val stillSinceMs: Long get() = lastShownAtMs

    /** One reading; true = stuck now (the caller arms the watch). [busy] = the resume watch is already up. */
    fun tick(nowMs: Long, queued: Long, shown: Long, busy: Boolean): Boolean {
        if (busy || shown != lastShown || lastShownAtMs < 0L || queued < queuedAtShown) {
            lastShown = shown; lastShownAtMs = nowMs; queuedAtShown = queued
            return false
        }
        if (nowMs - lastShownAtMs >= stuckMs && queued - queuedAtShown >= minArrived) {
            stuck++
            return true
        }
        return false
    }

    /** After the watch took it: the next reading starts again. */
    fun reset() { lastShown = -1L; lastShownAtMs = -1L; queuedAtShown = 0L }
}

/** B330: `debug.privyhub.decoder=software` (absent = today): every start on the software decoder. For the proof. */
object DecoderChoice {
    const val PROPERTY = "debug.privyhub.decoder"
    fun parse(value: String?): Boolean = value?.trim() == "software"
    fun fromSystem(): Boolean =
        try {
            val get = Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            parse(get.invoke(null, PROPERTY) as? String)
        } catch (_: Throwable) {
            false
        }
}
