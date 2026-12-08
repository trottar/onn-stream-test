package com.safeiot.privyhub.streaming

/**
 * B437 (queue DP, under `debug.privyhub.switch_quiet`, on unless `0`): once a stream screen is told its game has
 * moved to another device (the "moved" notice, or a not_owner read as it), it sends nothing more for that game: no
 * stop, no heartbeat, no ready, no stall datagram and no bye. The hub refused all of them anyway (`not_owner`), and on
 * 12-08 the phone's stop came 13.2 s and a heartbeat 23.5 s after its game had gone. Its own clean-up (the decoder,
 * the sockets, the pads) is local and unchanged. The session's report to the hub's diagnostics is still sent: it is
 * the record of the session, not a call on the game. An "ended" notice (B431) is not this: its acknowledgement stays.
 */
object SwitchQuiet {
    const val PROPERTY = "debug.privyhub.switch_quiet"

    fun on(value: String?): Boolean = value?.trim() != "0"

    fun fromSystem(): Boolean = on(try {
        Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            .invoke(null, PROPERTY) as? String
    } catch (_: Throwable) {
        null
    })

    /** A notice that makes the screen quiet: only "moved", and only with the property on. */
    fun silences(on: Boolean, noticeKind: String?): Boolean = on && noticeKind == "moved"

    enum class Call { STOP, HEARTBEAT, READY, STALL, BYE, REPORT }

    /** What a quiet screen may still send: only its own report. */
    fun mayCall(quiet: Boolean, call: Call): Boolean = !quiet || call == Call.REPORT
}
