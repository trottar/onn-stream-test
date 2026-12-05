package com.safeiot.privyhub.streaming

/**
 * B342 (queue CW): the app's own connection, failed at a start, is tried again by itself while the menu is in front —
 * at each network change Android reports (B329's callback), at a resume, at REFRESH, and on a slow timer whose wait
 * grows and is capped. Nothing runs when the setting is off or the menu is not in front (the caller asks [shouldTry]
 * and removes its timer at a pause). The "Private network not started" line is [OverlayGate]'s: once per failing
 * spell, gone by itself when the connection comes up. Pure state: the menu holds one, every call on the main thread.
 */
class OverlayRetry {
    companion object {
        /** The timer's first wait after a failed try, doubled at each failed try after it. */
        const val FIRST_WAIT_MS = 5_000L
        /** The timer's longest wait. */
        const val MAX_WAIT_MS = 60_000L
        /** A network change (several callbacks come together): one try this long after the last one. */
        const val NET_SETTLE_MS = 1_000L

        /** The timer's wait after [failures] failed tries in a row (1 = the first failure): 5, 10, 20, 40, 60, 60 … s. */
        fun waitAfter(failures: Int): Long {
            if (failures <= 0) return FIRST_WAIT_MS
            var w = FIRST_WAIT_MS
            repeat(minOf(failures - 1, 10)) { w = minOf(w * 2, MAX_WAIT_MS) }
            return minOf(w, MAX_WAIT_MS)
        }

        /** A gate's result is a failed in-app start (its why is `overlay_<code>`), not a path chosen on purpose. */
        fun isFailure(why: String): Boolean = why.startsWith("overlay_")
    }

    /** Failed tries in a row since the connection was last up (0 = not failing: no retry wanted). */
    var failures = 0
        private set

    /** A network change came while a try was running: the next try follows a second after that one, if it fails. */
    var netChangedDuringTry = false
        private set

    val failing: Boolean get() = failures > 0

    /**
     * The connection was up but the menu's status read said "Companion unreachable" (the network dropped under the
     * menu; the emulator 12-05: the node came back and nothing read the status again until REFRESH). Reads in a row
     * that ended so; 0 = the menu's last read answered.
     */
    var statusMisses = 0
        private set

    /** Something to recover: a failed start (a new try) or an unreachable menu on a running connection (a status read). */
    val wanted: Boolean get() = failing || statusMisses > 0

    /** The menu's status read ended "unreachable". Returns the timer's wait before the next read (the same steps). */
    fun onStatusUnreachable(): Long { statusMisses++; return waitAfter(statusMisses) }

    /** The menu's status read answered: nothing to read again. */
    fun onStatusOk() { statusMisses = 0 }

    /** Whether a try may start now: the setting on, the menu in front, none running, and a failure to recover from. */
    fun shouldTry(settingOn: Boolean, inFront: Boolean, tryRunning: Boolean): Boolean =
        settingOn && inFront && !tryRunning && wanted

    /** A try ended in a failure. Returns the timer's wait before the next try. */
    fun onFailed(): Long {
        failures++
        if (netChangedDuringTry) { netChangedDuringTry = false; return NET_SETTLE_MS }
        return waitAfter(failures)
    }

    /** The connection came up (or another path was chosen on purpose): no retry wanted. */
    fun onUp() {
        failures = 0; netChangedDuringTry = false; statusMisses = 0
    }

    /**
     * Android said the network changed. Returns the wait before a try (null = no try: not failing, or the menu not in
     * front, or a try is running — then the next follows a second after it, if it fails).
     */
    fun onNetChange(inFront: Boolean, tryRunning: Boolean): Long? {
        if (!inFront) return null
        if (tryRunning) { netChangedDuringTry = true; return null }   // the first try too: its network is old
        return if (wanted) NET_SETTLE_MS else null
    }
}
