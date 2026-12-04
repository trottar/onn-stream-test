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
    val pickFrames: Long = 10L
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

    enum class Action { NONE, ASK_KEYFRAME, PICKED_UP, END }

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
        returns++
    }

    private var giveWays = 0

    /**
     * B319: may the decoder built at [builtAtMs], which has shown [rendered] frames, give way to the hub's next
     * parameter sets at [nowMs]? Only while the watch is armed, only a decoder that has shown nothing for
     * [GIVE_WAY_AFTER_MS], and at most [MAX_GIVE_WAY] times a return. A yes is counted as a decoder reset.
     */
    @Synchronized
    fun mayGiveWay(nowMs: Long, builtAtMs: Long, rendered: Long): Boolean {
        if (!armedFlag || rendered > 0L) return false
        if (builtAtMs < 0L || nowMs - builtAtMs < GIVE_WAY_AFTER_MS) return false
        if (giveWays >= MAX_GIVE_WAY) return false
        giveWays++
        decoderResets++
        return true
    }

    /** A new decoder from [renderedNow] (its count starts again): the frames are counted from there. */
    fun rebase(renderedNow: Long) {
        baseFrames = renderedNow
    }

    /** The stream ended or the activity left again: nothing more to watch. */
    fun disarm() {
        armedAtMs = -1L
        armedFlag = false
    }

    fun tick(nowMs: Long, renderedNow: Long): Action {
        if (armedAtMs < 0L) return Action.NONE
        val waited = nowMs - armedAtMs
        if (renderedNow - baseFrames >= pickFrames) {
            armedAtMs = -1L; armedFlag = false
            pickedUp++
            lastPickMs = waited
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
