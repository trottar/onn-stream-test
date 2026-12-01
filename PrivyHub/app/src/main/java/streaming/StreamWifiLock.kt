package com.safeiot.privyhub.streaming

import android.content.Context
import android.net.wifi.WifiManager
import android.os.Build

/**
 * B5: a Wi-Fi lock for the stream, behind the system property
 * `debug.privyhub.wifi_lock=<low_latency|high_perf>` (CL-B7P's convention; a
 * reboot clears it). Absent = today: no WifiManager call, no lock object.
 *
 * `low_latency` = WIFI_MODE_FULL_LOW_LATENCY (API 29+; active only while
 * connected, screen on, app in the foreground — the platform's own terms),
 * else WIFI_MODE_FULL_HIGH_PERF; `high_perf` = WIFI_MODE_FULL_HIGH_PERF (the
 * host's API-37 docs: deprecated, now replaced by the low-latency lock).
 * Needs WAKE_LOCK, already declared. One non-reference-counted lock per
 * activity: acquire is idempotent, one release frees it, so sessions never
 * stack. No call may fail or delay a stream.
 *
 * B277: `both` = the high-performance and the low-latency locks held together (as Moonlight holds them), one
 * composite handle over the two platform locks ([BothLocks]); below API 29 the high-performance lock alone.
 * Absent and the other values exactly as before.
 */
object StreamWifiLockFlag {
    const val PROPERTY = "debug.privyhub.wifi_lock"
    const val TAG = "PrivyHubStreamWifi"

    enum class Mode(val wire: String) { LOW_LATENCY("low_latency"), HIGH_PERF("high_perf"), BOTH("both") }

    fun parse(value: String?): Mode? =
        when (value?.trim()?.lowercase()) {
            "low_latency" -> Mode.LOW_LATENCY
            "high_perf" -> Mode.HIGH_PERF
            "both" -> Mode.BOTH
            else -> null
        }

    /** The property, read through reflection; any failure is off. */
    fun fromSystem(): Mode? =
        try {
            val get = Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            parse(get.invoke(null, PROPERTY) as? String)
        } catch (_: Throwable) {
            null
        }

    @Suppress("DEPRECATION")
    fun lockType(mode: Mode, sdkInt: Int): Int =
        if (mode == Mode.LOW_LATENCY && sdkInt >= 29) WifiManager.WIFI_MODE_FULL_LOW_LATENCY
        else WifiManager.WIFI_MODE_FULL_HIGH_PERF

    /** B277: every platform lock the mode holds: one for `low_latency` / `high_perf` (as [lockType]); for `both`
     *  the high-performance lock and, from API 29, the low-latency lock. */
    @Suppress("DEPRECATION")
    fun lockTypes(mode: Mode, sdkInt: Int): List<Int> =
        if (mode == Mode.BOTH) {
            if (sdkInt >= 29) listOf(WifiManager.WIFI_MODE_FULL_HIGH_PERF, WifiManager.WIFI_MODE_FULL_LOW_LATENCY)
            else listOf(WifiManager.WIFI_MODE_FULL_HIGH_PERF)
        } else listOf(lockType(mode, sdkInt))
}

/** B277: several platform locks behind one handle: each set, acquired and released in turn. [isHeld] = any part
 *  held, so a release always frees what was taken; [allHeld] = every part held (what the report says). A failing
 *  call on one still reaches the others, then the first failure is thrown (the caller already catches). */
class BothLocks(private val parts: List<WifiLockHandle>) : WifiLockHandle {
    private fun each(call: (WifiLockHandle) -> Unit) {
        var first: Throwable? = null
        for (p in parts) {
            try { call(p) } catch (t: Throwable) { if (first == null) first = t }
        }
        first?.let { throw it }
    }

    override fun setReferenceCounted(counted: Boolean) = each { it.setReferenceCounted(counted) }
    override fun acquire() = each { if (!it.isHeld()) it.acquire() }
    override fun release() = each { if (it.isHeld()) it.release() }
    override fun isHeld(): Boolean = parts.any { it.isHeld() }
    fun allHeld(): Boolean = parts.isNotEmpty() && parts.all { it.isHeld() }
}

/** The platform lock's three calls, so the JVM tests can use a fake. */
interface WifiLockHandle {
    fun setReferenceCounted(counted: Boolean)
    fun acquire()
    fun release()
    fun isHeld(): Boolean
}

class StreamWifiLock(val mode: StreamWifiLockFlag.Mode, private val create: () -> WifiLockHandle?) {
    private var handle: WifiLockHandle? = null

    /** Whether the platform reported the lock held at the first acquire (null before it). */
    @Volatile var heldAtFirstAcquire: Boolean? = null
        private set

    val held: Boolean
        get() = try { handle?.let { fullyHeld(it) } == true } catch (_: Throwable) { false }

    /** B277: both of `both`'s locks; any other handle as before. */
    private fun fullyHeld(h: WifiLockHandle): Boolean = (h as? BothLocks)?.allHeld() ?: h.isHeld()

    @Synchronized
    fun acquire() {
        try {
            val h = handle ?: create()?.also {
                it.setReferenceCounted(false)
                handle = it
            } ?: return
            if (!fullyHeld(h)) h.acquire()
            if (heldAtFirstAcquire == null) heldAtFirstAcquire = fullyHeld(h)
        } catch (_: Throwable) {
            if (heldAtFirstAcquire == null) heldAtFirstAcquire = false
        }
    }

    @Synchronized
    fun release() {
        try {
            val h = handle ?: return
            if (h.isHeld()) h.release()
        } catch (_: Throwable) {
        }
    }

    companion object {
        /** The activity's lock, or null (the property absent = today). */
        fun fromSystem(context: Context): StreamWifiLock? {
            val mode = StreamWifiLockFlag.fromSystem() ?: return null
            val app = context.applicationContext
            return StreamWifiLock(mode) {
                val manager = app.getSystemService(Context.WIFI_SERVICE) as? WifiManager ?: return@StreamWifiLock null
                fun platform(type: Int): WifiLockHandle {
                    val lock = manager.createWifiLock(type, StreamWifiLockFlag.TAG)
                    return object : WifiLockHandle {
                        override fun setReferenceCounted(counted: Boolean) = lock.setReferenceCounted(counted)
                        override fun acquire() = lock.acquire()
                        override fun release() = lock.release()
                        override fun isHeld(): Boolean = lock.isHeld
                    }
                }
                if (mode == StreamWifiLockFlag.Mode.BOTH)   // B277: the two locks together
                    BothLocks(StreamWifiLockFlag.lockTypes(mode, Build.VERSION.SDK_INT).map { platform(it) })
                else platform(StreamWifiLockFlag.lockType(mode, Build.VERSION.SDK_INT))
            }
        }
    }
}
