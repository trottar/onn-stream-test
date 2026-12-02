package com.safeiot.privyhub.streaming

import android.app.Activity
import android.app.AlertDialog
import android.graphics.BitmapFactory
import android.os.Handler
import android.os.Looper
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import java.io.File
import java.net.InetSocketAddress
import java.net.Socket

/**
 * B288: the overlay built into the app (design APP_OVERLAY_DESIGN.md §2, §5), only with
 * `debug.privyhub.overlay_in_app=1`. Absent = today byte for byte: the library is never loaded, no forwarder
 * runs, no report key is written, and every host is the stored one.
 *
 * At each start the path is chosen and said in the report (`path`, `path_why`):
 *  - the stored host is an overlay address or name → `overlay_system` (the system's overlay app carries it, as today);
 *  - the stored host is not a local name or address → `direct` (today);
 *  - the hub's control port answers on the local network within [PROBE_MS] → `direct` (today);
 *  - else → `overlay_in_app`: the in-app node, and every call dials 127.0.0.1 (the node's loopback forwarders).
 *
 * Nothing here logs an address, the sign-in link or the node's state.
 */
object OverlayInApp {
    const val PROPERTY = "debug.privyhub.overlay_in_app"
    /** The hub's node name on the overlay; empty = the stored host when it is a name. */
    const val HUB_NAME_PROPERTY = "debug.privyhub.overlay_hub"
    /** The coordination server; empty = the hosted one (design: `overlay_control_url`). */
    const val CONTROL_URL_PROPERTY = "debug.privyhub.overlay_control_url"
    const val PROBE_MS = 300
    const val LOOPBACK = "127.0.0.1"
    const val NODE_NAME = "privyhub-app"
    const val STATE_DIR = "overlay"   // files/overlay: private, kept out of backups (res/xml rules)

    const val CONTROL_PORT = 8765
    const val MEDIA_PORT = 8000
    const val VIDEO_PORT = 48100
    const val AUDIO_PORT = 48101
    const val INPUT_PORT = 48102

    data class Choice(val path: String, val why: String, val dialHost: String)

    fun parse(value: String?): Boolean = value?.trim() == "1"

    private fun prop(name: String): String? =
        try {
            val get = Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            get.invoke(null, name) as? String
        } catch (_: Throwable) {
            null
        }

    fun enabledFromSystem(): Boolean = parse(prop(PROPERTY))

    fun hubNameFromSystem(storedHost: String): String = hubName(prop(HUB_NAME_PROPERTY), storedHost)

    fun controlUrlFromSystem(): String = prop(CONTROL_URL_PROPERTY)?.trim().orEmpty()

    /** The hub's node name: the property, else the stored host when it is a name (not an address); "" = none. */
    fun hubName(property: String?, storedHost: String): String {
        val p = property?.trim().orEmpty()
        if (p.isNotEmpty()) return p
        val h = storedHost.trim()
        if (h.isEmpty() || isIpv4(h) || h.contains(':')) return ""
        return h.substringBefore('.')
    }

    /**
     * The path for one start. Pure: [lanAnswers] is the ~300 ms probe of the hub's control port; [vpnUp] whether a
     * VPN (the system's overlay app) carries the device's traffic now: a local host that answers through it is the
     * system app's path (its routes to the hub's network), not the direct one.
     */
    fun choose(storedHost: String, vpnUp: Boolean = false, lanAnswers: (String) -> Boolean): Choice {
        val h = storedHost.trim()
        if (isOverlayHost(h)) return Choice("overlay_system", "host_is_overlay", h)
        if (!isLocalHost(h)) return Choice("direct", "host_not_local", h)
        if (lanAnswers(h)) return if (vpnUp) Choice("overlay_system", "lan_answered_through_vpn", h)
                                  else Choice("direct", "lan_answered", h)
        return Choice("overlay_in_app", "lan_silent", LOOPBACK)
    }

    /** True when a VPN transport is up (the system's overlay app); false when it cannot be read. */
    fun vpnUp(context: android.content.Context): Boolean =
        try {
            val cm = context.getSystemService(android.content.Context.CONNECTIVITY_SERVICE) as android.net.ConnectivityManager
            cm.allNetworks.any { n ->
                cm.getNetworkCapabilities(n)?.hasTransport(android.net.NetworkCapabilities.TRANSPORT_VPN) == true
            }
        } catch (_: Throwable) {
            false
        }

    fun isIpv4(h: String): Boolean {
        val parts = h.split('.')
        return parts.size == 4 && parts.all { p -> p.toIntOrNull()?.let { it in 0..255 } == true && p.isNotEmpty() }
    }

    /** An overlay address (100.64.0.0/10, fd7a:115c:a1e0::/48) or an overlay name (*.ts.net). */
    fun isOverlayHost(h: String): Boolean {
        val x = h.trim().lowercase().removePrefix("[").removeSuffix("]")
        if (x.endsWith(".ts.net") || x.endsWith(".ts.net.")) return true
        if (x.startsWith("fd7a:115c:a1e0:")) return true
        return isIpv4(x) && com.safeiot.privyhub.identity.SessionProtocol.isOverlayIpv4(x)
    }

    /** A local name or address: private / link-local IPv4, a one-label name, or .local / .lan / .home.arpa / .internal. */
    fun isLocalHost(h: String): Boolean {
        val x = h.trim().lowercase().removeSuffix(".")
        if (x.isEmpty()) return false
        if (isIpv4(x)) {
            val o = x.split('.').map { it.toInt() }
            return o[0] == 10 || (o[0] == 172 && o[1] in 16..31) || (o[0] == 192 && o[1] == 168) ||
                (o[0] == 169 && o[1] == 254)
        }
        if (x.contains(':')) return x.startsWith("fe80:") || x.startsWith("fc") || x.startsWith("fd")
        if (!x.contains('.')) return true
        return listOf(".local", ".lan", ".home.arpa", ".internal").any { x.endsWith(it) }
    }

    /** The ~300 ms probe: the hub's control port accepts a TCP connection on the local network. */
    fun lanProbe(host: String, port: Int = CONTROL_PORT, timeoutMs: Int = PROBE_MS): Boolean =
        try {
            Socket().use { it.connect(InetSocketAddress(host, port), timeoutMs); true }
        } catch (_: Exception) {
            false
        }
}

/** The library seen from Kotlin; the real one is reached by reflection so that, with the property absent, it is never loaded. */
interface OverlayLibrary {
    fun start(stateDir: String, controlUrl: String, nodeName: String, hubName: String)
    /** null = up and the hub found; else the error's kind (`sign_in_needed`, `sign_in_refused`, `hub_not_found`, `timeout`, `error`). */
    fun waitUp(timeoutMs: Long): String?
    fun signInLink(): String
    fun signInQr(px: Int): ByteArray?
    fun status(): String
    fun forwardIn(port: Int)
    fun forwardTcpOut(hubPort: Int, localPort: Int): Int
    fun forwardUdpOut(hubPort: Int, localPort: Int): Int
    fun stop()
}

/** gomobile's binding (`hub.privy.privyoverlay`), by reflection: the class, and so the native library, loads on first use only. */
class ReflectiveOverlayLibrary : OverlayLibrary {
    private val node: Any = Class.forName("hub.privy.privyoverlay.Privyoverlay").getMethod("newNode").invoke(null)!!
    private val cls = node.javaClass

    private fun call(name: String, vararg args: Any?): Any? =
        try {
            cls.methods.first { it.name == name && it.parameterTypes.size == args.size }.invoke(node, *args)
        } catch (e: java.lang.reflect.InvocationTargetException) {
            throw (e.targetException ?: e)
        }

    override fun start(stateDir: String, controlUrl: String, nodeName: String, hubName: String) {
        call("start", stateDir, controlUrl, nodeName, hubName)
    }

    override fun waitUp(timeoutMs: Long): String? =
        try {
            call("waitUp", timeoutMs); null
        } catch (e: Throwable) {
            OverlayRuntime.kindOf(e.message)
        }

    override fun signInLink(): String = call("signInLink") as? String ?: ""
    override fun signInQr(px: Int): ByteArray? = call("signInQR", px.toLong()) as? ByteArray
    override fun status(): String = call("status") as? String ?: "{}"
    override fun forwardIn(port: Int) { call("forwardIn", port.toLong()) }
    override fun forwardTcpOut(hubPort: Int, localPort: Int): Int = (call("forwardTCPOut", hubPort.toLong(), localPort.toLong()) as Long).toInt()
    override fun forwardUdpOut(hubPort: Int, localPort: Int): Int = (call("forwardUDPOut", hubPort.toLong(), localPort.toLong()) as Long).toInt()
    override fun stop() { call("stop") }

    companion object {
        /** True when the library is in this APK; the class is looked up without being initialised (no native load). */
        fun present(loader: ClassLoader?): Boolean =
            try {
                Class.forName("hub.privy.privyoverlay.Privyoverlay", false, loader); true
            } catch (_: Throwable) {
                false
            }
    }
}

/** The one node per process, and whether the app's calls go to loopback now. */
object OverlayRuntime {
    sealed class Outcome {
        object Ready : Outcome()
        class NeedsSignIn(val qrPng: ByteArray?, val shortText: String) : Outcome()
        class Failed(val why: String) : Outcome()
    }

    /** Tests swap this; counted so a test can show the library was never made. */
    @Volatile var libraryFactory: () -> OverlayLibrary = { ReflectiveOverlayLibrary() }
    @Volatile var libraryLoads = 0
        private set

    @Volatile private var lib: OverlayLibrary? = null
    @Volatile private var started = false
    @Volatile private var forwarding = false
    /** True while the in-app path is chosen and its forwarders run: the app dials 127.0.0.1. */
    @Volatile var active = false
        private set

    /** The host the app's calls go to: the stored host, or loopback while the in-app path is active. */
    fun hostFor(storedHost: String, enabled: Boolean): String =
        if (enabled && active) OverlayInApp.LOOPBACK else storedHost

    /** Another path was chosen: loopback no more, and the in-app node stopped (it is off, not idle). */
    @Synchronized
    fun setDirect() {
        active = false
        if (started) {
            try { lib?.stop() } catch (_: Throwable) {}
            started = false
            forwarding = false
        }
    }

    fun kindOf(message: String?): String {
        val m = message.orEmpty()
        return when {
            m.contains("sign-in needed") -> "sign_in_needed"
            m.contains("sign-in refused") -> "sign_in_refused"
            m.contains("hub node not found") -> "hub_not_found"
            m.contains("not up in time") -> "timeout"
            m.contains("already started") -> "already_started"
            else -> "error"
        }
    }

    /** Blocking (a worker thread): the node up, the hub found, the forwarders running. */
    @Synchronized
    fun bringUp(stateDir: File, hubName: String, controlUrl: String, waitMs: Long): Outcome {
        if (hubName.isBlank()) return Outcome.Failed("no_hub_name")
        val l = try {
            lib ?: libraryFactory().also { lib = it; libraryLoads++ }
        } catch (_: Throwable) {
            return Outcome.Failed("library_missing")
        }
        if (!started) {
            try {
                stateDir.mkdirs()
                l.start(stateDir.absolutePath, controlUrl, OverlayInApp.NODE_NAME, hubName)
                started = true
            } catch (e: Throwable) {
                if (kindOf(e.message) != "already_started") return Outcome.Failed("start_" + kindOf(e.message))
                started = true
            }
        }
        when (val kind = l.waitUp(waitMs)) {
            null -> {}
            "sign_in_needed" -> return Outcome.NeedsSignIn(l.signInQr(512), l.signInLink())
            else -> return Outcome.Failed(kind)
        }
        if (!forwarding) {
            try {
                l.forwardIn(OverlayInApp.VIDEO_PORT)
                l.forwardIn(OverlayInApp.AUDIO_PORT)
                l.forwardTcpOut(OverlayInApp.CONTROL_PORT, OverlayInApp.CONTROL_PORT)
                l.forwardTcpOut(OverlayInApp.MEDIA_PORT, OverlayInApp.MEDIA_PORT)
                l.forwardUdpOut(OverlayInApp.INPUT_PORT, OverlayInApp.INPUT_PORT)
                forwarding = true
            } catch (e: Throwable) {
                try { l.stop() } catch (_: Throwable) {}
                started = false
                return Outcome.Failed("forwarder_" + kindOf(e.message))
            }
        }
        active = true
        return Outcome.Ready
    }

    /** `direct` / `relayed` / `none` from the node's status, for the report; "" when no node. */
    fun conn(): String {
        val s = lib?.status() ?: return ""
        return Regex("\"conn\":\"([a-z]+)\"").find(s)?.groupValues?.get(1).orEmpty()
    }

    /** Tests only. */
    @Synchronized
    fun resetForTest() {
        lib = null; started = false; forwarding = false; active = false; libraryLoads = 0
    }
}

/**
 * The path at a start, with the sign-in shown on the TV when the node needs one: the node's own link as a QR code
 * and as short text, approved from a phone; nothing typed on the TV; no credential sent to the hub. [done] runs on
 * the UI thread with the choice (a failed in-app start falls back to today's host, its why said).
 */
object OverlayGate {
    private const val WAIT_MS = 8000L
    private const val SIGN_IN_WAIT_MS = 5L * 60L * 1000L

    fun ensure(activity: Activity, storedHost: String, done: (OverlayInApp.Choice) -> Unit) {
        val ui = Handler(Looper.getMainLooper())
        Thread({
            val first = OverlayInApp.choose(storedHost, OverlayInApp.vpnUp(activity)) { OverlayInApp.lanProbe(it) }
            if (first.path != "overlay_in_app") {
                OverlayRuntime.setDirect()
                ui.post { done(first) }
                return@Thread
            }
            val dir = File(activity.filesDir, OverlayInApp.STATE_DIR)
            val hub = OverlayInApp.hubNameFromSystem(storedHost)
            val url = OverlayInApp.controlUrlFromSystem()
            var outcome = OverlayRuntime.bringUp(dir, hub, url, WAIT_MS)
            var dialog: AlertDialog? = null
            val deadline = System.currentTimeMillis() + SIGN_IN_WAIT_MS
            while (outcome is OverlayRuntime.Outcome.NeedsSignIn && System.currentTimeMillis() < deadline) {
                val o = outcome
                if (dialog == null) ui.post { if (!activity.isFinishing) dialog = signInDialog(activity, o).also { it.show() } }
                outcome = OverlayRuntime.bringUp(dir, hub, url, 2000L)
            }
            val result = when (outcome) {
                is OverlayRuntime.Outcome.Ready -> first
                is OverlayRuntime.Outcome.NeedsSignIn -> OverlayInApp.Choice("direct", "overlay_sign_in_not_done", storedHost)
                is OverlayRuntime.Outcome.Failed -> OverlayInApp.Choice("direct", "overlay_" + outcome.why, storedHost)
            }
            ui.post {
                dialog?.dismiss()
                done(result)
            }
        }, "overlay-gate").start()
    }

    private fun signInDialog(activity: Activity, o: OverlayRuntime.Outcome.NeedsSignIn): AlertDialog {
        val box = LinearLayout(activity).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(48, 24, 48, 24)
        }
        o.qrPng?.let { png ->
            BitmapFactory.decodeByteArray(png, 0, png.size)?.let { bmp ->
                box.addView(ImageView(activity).apply { setImageBitmap(bmp); adjustViewBounds = true })
            }
        }
        box.addView(TextView(activity).apply {
            text = "Scan this with your phone and approve it there. Nothing to type here.\n\n" + o.shortText
            textSize = 16f
        })
        return AlertDialog.Builder(activity)
            .setTitle("Sign this TV in to your private network")
            .setView(box)
            .setCancelable(false)
            .create()
    }
}
