package com.safeiot.privyhub.streaming

import android.content.Context
import android.os.Handler
import android.os.HandlerThread
import android.os.Process
import android.os.SystemClock
import java.net.HttpURLConnection
import java.net.URL

/**
 * B395 (queue DF): the watcher behind [ConnFallback]: once a second, on its own thread, while "Use PrivyHub's own
 * connection" is on and `debug.privyhub.conn_fallback` is not `0`. It reads the built-in connection's state, the calls'
 * and the movie's read reports ([noteCall], [noteRead]), probes the Tailscale app's way once when the trouble passes
 * the bound, and moves the host [ConnFallback.hostFor] gives. Nothing here touches a running game stream (its next start
 * reads the host as any start does).
 */
object ConnFallbackAndroid {
    @Volatile private var installed = false
    private lateinit var ctx: Context
    private lateinit var storedHost: () -> String
    private lateinit var safePoint: () -> Boolean
    private lateinit var bg: Handler
    @Volatile private var lastCallOkAt = -1L
    @Volatile private var failedCalls = 0
    @Volatile private var readStalledSince = -1L

    /** B399 (queue DG): the property for this device's class (unset on the TV class: off). */
    fun propertyOn(context: Context): Boolean =
        ConnFallback.onFor(propertyValue(), try { BuildIdentity.deviceClassOf(context.packageManager) } catch (_: Throwable) { null })

    private fun propertyValue(): String? = try {
        Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            .invoke(null, ConnFallback.PROPERTY) as? String
    } catch (_: Throwable) { null }

    /** Once per process, from the menu. [host] the stored hub host; [safe] true between movies or at a player retry. */
    @Synchronized fun install(context: Context, host: () -> String, safe: () -> Boolean) {
        if (installed || !propertyOn(context)) return
        installed = true
        ConnFallback.propertyOnCached = true
        ctx = context.applicationContext
        storedHost = host
        safePoint = safe
        bg = Handler(HandlerThread("PrivyHub-ConnFallback", Process.THREAD_PRIORITY_BACKGROUND).also { it.start() }.looper)
        bg.post(tick)
    }

    /** A call to the hub through the app's own connection answered or failed (the menu's calls, a movie's opens). */
    fun noteCall(ok: Boolean) {
        if (!installed) return
        if (ok) { lastCallOkAt = SystemClock.elapsedRealtime(); failedCalls = 0 } else failedCalls++
    }

    /** A movie's read: stalled with no bytes (true) or flowing (false). */
    fun noteRead(stalled: Boolean) {
        if (!installed) return
        readStalledSince = if (stalled) (if (readStalledSince < 0L) SystemClock.elapsedRealtime() else readStalledSince) else -1L
    }

    private val tick: Runnable = object : Runnable {
        override fun run() {
            try { once() } catch (_: Throwable) {}
            bg.postDelayed(this, 1_000L)
        }
    }

    private fun once() {
        if (!OverlayInApp.enabledFor(ctx)) return               // the setting off: today's app, nothing chosen
        val now = SystemClock.elapsedRealtime()
        val conn = try { OverlayRuntime.conn() } catch (_: Throwable) { "" }
        val look = ConnFallback.lookOf(conn, if (readStalledSince >= 0L) now - readStalledSince else -1L, failedCalls)
        when (ConnFallback.chooser.look(now, look, safePoint())) {
            ConnFallback.Act.PROBE_FALLBACK -> {
                val host = ConnFallback.fallbackHostFor(storedHost(), OverlayInApp.hubNameFromSystem(storedHost()))
                val answered = probe(host)
                if (ConnFallback.chooser.probed(SystemClock.elapsedRealtime(), answered) == ConnFallback.Act.TO_FALLBACK) {
                    ConnFallback.fallbackHost = host
                }
            }
            ConnFallback.Act.TO_OWN -> ConnFallback.fallbackHost = null
            else -> Unit
        }
    }

    /** One status call by the Tailscale app's way (the system's network; the app's own node not used). */
    private fun probe(host: String): Boolean = try {
        if (host.isBlank()) false else {
            val c = (URL("http://$host:${OverlayInApp.CONTROL_PORT}/status").openConnection() as HttpURLConnection)
                .apply { connectTimeout = ConnFallback.PROBE_MS.toInt(); readTimeout = ConnFallback.PROBE_MS.toInt() }
            val ok = c.responseCode in 200..299
            c.disconnect()
            ok
        }
    } catch (_: Throwable) { false }
}
