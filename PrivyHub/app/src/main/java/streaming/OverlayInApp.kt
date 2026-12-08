package com.safeiot.privyhub.streaming

import android.app.Activity
import android.app.AlertDialog
import android.graphics.BitmapFactory
import android.os.Handler
import android.os.Looper
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import android.util.Log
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
    /** B299: the TV's line when the in-app node starts a stream through a relay (it may become direct later). */
    const val RELAYED_LINE = "Connected through a relay, not directly: the picture may lag until a direct path is found."
    const val NODE_NAME = "privyhub-app"
    const val STATE_DIR = "overlay"   // files/overlay: private, kept out of backups (res/xml rules)

    const val CONTROL_PORT = 8765
    const val MEDIA_PORT = 8000
    const val VIDEO_PORT = 48100
    const val AUDIO_PORT = 48101
    const val INPUT_PORT = 48102

    /**
     * B320 (queue CQ), the emulator's proof only: the hub's control port the in-app node dials, so a test companion on
     * its own port can be reached; absent or not a port = [CONTROL_PORT], today. Never set on the onn.
     */
    const val TEST_CONTROL_PORT_PROPERTY = "debug.privyhub.test_control_port"

    fun testControlPort(value: String? = prop(TEST_CONTROL_PORT_PROPERTY)): Int =
        value?.trim()?.toIntOrNull()?.takeIf { it in 1024..65535 } ?: CONTROL_PORT

    data class Choice(val path: String, val why: String, val dialHost: String)

    fun parse(value: String?): Boolean = mode(value) != 0

    /**
     * 0 = absent (today); 1 = the in-app node when the hub's local address is silent; 2 = for measuring (B292): the
     * in-app node whenever the stored host is local, even while the Tailscale app is up or the hub answers locally.
     */
    fun mode(value: String?): Int = when (value?.trim()) { "1" -> 1; "2" -> 2; else -> 0 }

    fun modeFromSystem(): Int = mode(prop(PROPERTY))

    /**
     * B303 (queue CN): the settings' "Use PrivyHub's own connection", beside the Hub host, stored with the app's
     * settings (so a restart of the TV keeps it, where it clears the property); off by default.
     */
    const val PREF_OWN_CONNECTION = "overlay_own_connection"
    const val SETTING_LABEL = "Use PrivyHub's own connection"
    const val WHY_PROPERTY = "property"
    const val WHY_SETTING = "setting"
    const val WHY_OFF = "off"

    /** B303: the mode used (0 off, 1, 2) and what decided it: [WHY_PROPERTY], [WHY_SETTING] or [WHY_OFF]. */
    data class ModeChoice(val mode: Int, val why: String)

    /**
     * B303: the property, when set (anything but empty), still decides, exactly as [mode] reads it (for sittings:
     * `2` to measure, `0` to force today's path). Not set: the setting on = value `1`'s behaviour; off = today (F's:
     * the library never loaded).
     */
    fun decide(property: String?, settingOn: Boolean): ModeChoice {
        if (!property?.trim().isNullOrEmpty()) return ModeChoice(mode(property), WHY_PROPERTY)
        return if (settingOn) ModeChoice(1, WHY_SETTING) else ModeChoice(0, WHY_OFF)
    }

    fun settingOn(context: android.content.Context): Boolean =
        context.getSharedPreferences(com.safeiot.privyhub.identity.PrivyHubIdentity.SETTINGS_PREFS, android.content.Context.MODE_PRIVATE)
            .getBoolean(PREF_OWN_CONNECTION, false)

    fun setSetting(context: android.content.Context, on: Boolean) {
        context.getSharedPreferences(com.safeiot.privyhub.identity.PrivyHubIdentity.SETTINGS_PREFS, android.content.Context.MODE_PRIVATE)
            .edit().putBoolean(PREF_OWN_CONNECTION, on).apply()
    }

    /** B303: [decide] on the property and the stored setting. */
    fun decideFor(context: android.content.Context): ModeChoice = decide(prop(PROPERTY), settingOn(context))

    fun enabledFor(context: android.content.Context): Boolean = decideFor(context).mode != 0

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
    fun choose(storedHost: String, vpnUp: Boolean = false, measure: Boolean = false,
               lanAnswers: (String) -> Boolean): Choice {
        val h = storedHost.trim()
        if (isOverlayHost(h)) return Choice("overlay_system", "host_is_overlay", h)
        if (!isLocalHost(h)) return Choice("direct", "host_not_local", h)
        if (measure) return Choice("overlay_in_app", "measure", LOOPBACK)   // B292: value 2, no probe
        if (lanAnswers(h)) return if (vpnUp) Choice("overlay_system", "lan_answered_through_vpn", h)
                                  else Choice("direct", "lan_answered", h)
        return Choice("overlay_in_app", "lan_silent", LOOPBACK)
    }

    /**
     * B292: the device's interfaces as the library's JSON (Java's NetworkInterface, as the overlay's Android client
     * sends them), so the node never asks the kernel over netlink. "" when they cannot be read.
     */
    fun interfacesJson(): String =
        try {
            val out = org.json.JSONArray()
            for (nif in java.util.Collections.list(java.net.NetworkInterface.getNetworkInterfaces())) {
                try {
                    val addrs = org.json.JSONArray()
                    for (ia in nif.interfaceAddresses) {
                        val host = ia.address?.hostAddress ?: continue
                        addrs.put(org.json.JSONObject().put("ip", host).put("prefixLen", ia.networkPrefixLength.toInt()))
                    }
                    out.put(org.json.JSONObject().put("name", nif.name).put("index", nif.index).put("mtu", nif.mtu)
                        .put("up", nif.isUp).put("broadcast", nif.supportsMulticast()).put("loopback", nif.isLoopback)
                        .put("pointToPoint", nif.isPointToPoint).put("multicast", nif.supportsMulticast())
                        .put("addrs", addrs))
                } catch (_: Exception) {
                }
            }
            out.toString()
        } catch (_: Throwable) {
            ""
        }

    /** B299: one network as the route choice sees it (pure, for the test). */
    data class NetFacts(val active: Boolean, val vpn: Boolean, val internet: Boolean, val ifName: String, val gateway: String)

    /**
     * B299: the network whose route the node takes as its default: never a VPN (the Tailscale app's tunnel has no
     * gateway: with it active the node had no home router on the onn — no port mapping, and the fallback reads that
     * SELinux denies), the active one first, then any with the Internet and a gateway.
     */
    fun pickDefaultRoute(nets: List<NetFacts>): Pair<String, String> {
        val real = nets.filter { !it.vpn && it.ifName.isNotEmpty() }
        val pick = real.firstOrNull { it.active && it.gateway.isNotEmpty() }
            ?: real.firstOrNull { it.internet && it.gateway.isNotEmpty() }
            ?: real.firstOrNull { it.active } ?: real.firstOrNull { it.internet }
        return if (pick == null) Pair("", "") else Pair(pick.ifName, pick.gateway)
    }

    /** B292 / B299: the default route's interface and gateway from Android's LinkProperties ("" when not known). */
    @Suppress("DEPRECATION")
    fun defaultRoute(context: android.content.Context): Pair<String, String> =
        try {
            val cm = context.getSystemService(android.content.Context.CONNECTIVITY_SERVICE) as android.net.ConnectivityManager
            val active = cm.activeNetwork
            val facts = cm.allNetworks.mapNotNull { net ->
                val lp = cm.getLinkProperties(net) ?: return@mapNotNull null
                val caps = cm.getNetworkCapabilities(net)
                val gw = lp.routes.firstOrNull { it.isDefaultRoute && it.gateway != null && !it.gateway!!.isAnyLocalAddress }
                    ?.gateway?.hostAddress.orEmpty()
                NetFacts(net == active, caps?.hasTransport(android.net.NetworkCapabilities.TRANSPORT_VPN) == true,
                         caps?.hasCapability(android.net.NetworkCapabilities.NET_CAPABILITY_INTERNET) == true,
                         lp.interfaceName.orEmpty(), gw)
            }
            pickDefaultRoute(facts)
        } catch (_: Throwable) {
            Pair("", "")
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
    /** B297: the loopback forms a caller can hold (the menu's dial host while the node is up). */
    /** B309 (queue CO): the in-app path's words wherever the app shows its host. */
    const val OWN_CONNECTION_WORDS = "PrivyHub's own connection"

    /**
     * B321 (queue CQ): the menu's line after "Connected" names the way in, in a word, and nothing else (the user,
     * 12-03: "just privyhub or tailscale is enough"): the app's own connection, the Tailscale app, or straight over
     * the Wi-Fi. Never an address or a name. [hubName] is no longer shown (kept for the callers).
     */
    fun shownHost(dialHost: String, @Suppress("UNUSED_PARAMETER") hubName: String): String = when {
        isLoopbackHost(dialHost) -> WAY_OWN
        isOverlayHost(dialHost) -> WAY_TAILSCALE
        else -> WAY_WIFI
    }

    const val WAY_OWN = "PrivyHub"
    const val WAY_TAILSCALE = "Tailscale"
    const val WAY_WIFI = "Wi-Fi"

    fun isLoopbackHost(h: String): Boolean {
        val x = h.trim().lowercase().removePrefix("[").removeSuffix("]")
        return x == "localhost" || x == "::1" || (isIpv4(x) && x.startsWith("127."))
    }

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
    /** B292: the node's folders under the app's files; returns its state folder. */
    fun prepare(filesDir: String): String
    /** B292: the device's interfaces (JSON); returns how many. */
    fun setInterfaces(json: String): Int
    fun setDefaultRoute(ifName: String, gateway: String)
    /** B297: the node's own overlay IPv4 once running ("" before): the media endpoint the app declares. */
    fun overlayAddress(): String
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
    /** B329: the network changed: the interfaces (JSON, "" = keep), the default route; the node looks again at once.
     *  Returns how many changes have been told; -1 when the library has no such call (an older library). */
    fun networkChanged(json: String, ifName: String, gateway: String): Int = -1
    /** B329: while a stream is up, the node pings the hub at the overlay's own layer every [everyMs]. */
    fun holdPath(on: Boolean, everyMs: Int): Boolean = false
}

/** gomobile's binding (`hub.privy.privyoverlay`), by reflection: the class, and so the native library, loads on first use only. */
class ReflectiveOverlayLibrary : OverlayLibrary {
    init { InAppCost.applyGoEnv() }   // B312: before the library loads (absent properties: nothing set)
    private val node: Any = Class.forName("hub.privy.privyoverlay.Privyoverlay").getMethod("newNode").invoke(null)!!
    private val cls = node.javaClass

    private fun call(name: String, vararg args: Any?): Any? =
        try {
            cls.methods.first { it.name == name && it.parameterTypes.size == args.size }.invoke(node, *args)
        } catch (e: java.lang.reflect.InvocationTargetException) {
            throw (e.targetException ?: e)
        }

    private fun callStatic(name: String, vararg args: Any?): Any? =
        try {
            Class.forName("hub.privy.privyoverlay.Privyoverlay").methods
                .first { it.name == name && it.parameterTypes.size == args.size }.invoke(null, *args)
        } catch (e: java.lang.reflect.InvocationTargetException) {
            throw (e.targetException ?: e)
        }

    override fun prepare(filesDir: String): String = callStatic("prepare", filesDir) as String
    override fun setInterfaces(json: String): Int = (callStatic("setInterfaces", json) as Long).toInt()
    override fun setDefaultRoute(ifName: String, gateway: String) { callStatic("setDefaultRoute", ifName, gateway) }

    override fun start(stateDir: String, controlUrl: String, nodeName: String, hubName: String) {
        call("start", stateDir, controlUrl, nodeName, hubName)
    }

    override fun overlayAddress(): String = (call("overlayAddress") as? String).orEmpty()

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
    override fun networkChanged(json: String, ifName: String, gateway: String): Int =
        (call("networkChanged", json, ifName, gateway) as Long).toInt()
    override fun holdPath(on: Boolean, everyMs: Int): Boolean = call("holdPath", on, everyMs.toLong()) as Boolean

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

    /** B297: the node's own overlay address while the in-app path is active; null otherwise (never logged). */
    fun ownAddress(): String? =
        if (!active) null else try { lib?.overlayAddress()?.takeIf { OverlayInApp.isIpv4(it) } } catch (_: Throwable) { null }

    /** B297: the stored host the running node was brought up for (the menu's real host, never loopback). */
    @Volatile var upFor: String? = null

    /** Another path was chosen: loopback no more, and the in-app node stopped (it is off, not idle). */
    @Synchronized
    fun setDirect() {
        active = false
        upFor = null
        OverlayNetWatch.stop()   // B329
        if (started) {
            try { Log.i(TAG, "node stopped (another path chosen)") } catch (_: RuntimeException) {}   // JVM tests: no Log
            try { lib?.stop() } catch (_: Throwable) {}
            started = false
            forwarding = false
        }
    }

    /** The log tag for the overlay's reason codes and states (never an address, a link or a name). */
    const val TAG = "PrivyHubOverlay"

    /** B292: the last failure's code, for the next report; cleared once a report carries it. */
    @Volatile var lastFailure: String? = null

    fun takeLastFailure(): String? { val f = lastFailure; lastFailure = null; return f }

    fun kindOf(message: String?): String {
        val m = message.orEmpty()
        Regex("\\[([a-z_]+)\\]").find(m)?.let { return it.groupValues[1] }   // the library's own code
        return when {
            m.contains("sign-in needed") -> "sign_in_needed"
            m.contains("sign-in refused") -> "sign_in_refused"
            m.contains("hub node not found") -> "hub_not_found"
            m.contains("not up in time") -> "timeout"
            m.contains("already started") -> "already_started"
            else -> "error"
        }
    }

    /** What the device says about its network, given to the library before each start (B292). */
    class Platform(val interfacesJson: () -> String, val defaultRoute: () -> Pair<String, String>)

    /** Blocking (a worker thread): the node up, the hub found, the forwarders running. */
    @Synchronized
    fun bringUp(filesDir: File, hubName: String, controlUrl: String, waitMs: Long,
                platform: Platform = Platform({ "" }, { Pair("", "") })): Outcome {
        if (hubName.isBlank()) return Outcome.Failed("no_hub_name")
        val l = try {
            lib ?: libraryFactory().also { lib = it; libraryLoads++ }
        } catch (_: Throwable) {
            return Outcome.Failed("library_missing")
        }
        if (!started) {
            try {
                val stateDir = l.prepare(filesDir.absolutePath)
                val n = l.setInterfaces(platform.interfacesJson())
                if (n == 0) return Outcome.Failed("no_interfaces")
                val (ifName, gw) = platform.defaultRoute()
                l.setDefaultRoute(ifName, gw)
                l.start(stateDir, controlUrl, OverlayInApp.NODE_NAME, hubName)
                started = true
                lastFacts = facts(platform)
            } catch (e: Throwable) {
                if (kindOf(e.message) != "already_started") return Outcome.Failed(kindOf(e.message))
                started = true
            }
        }
        when (val kind = l.waitUp(waitMs)) {
            null -> {}
            "sign_in_needed" -> {
                // B293: a sign-in with no code to show is a code of its own, never an empty sign-in screen
                val qr = l.signInQr(512) ?: return Outcome.Failed(dropFailedStart(l, "no_sign_in_code"))
                return Outcome.NeedsSignIn(qr, l.signInLink())
            }
            else -> return Outcome.Failed(dropFailedStart(l, kind))
        }
        if (!forwarding) {
            try {
                l.forwardIn(OverlayInApp.VIDEO_PORT)
                l.forwardIn(OverlayInApp.AUDIO_PORT)
                l.forwardTcpOut(OverlayInApp.CONTROL_PORT, OverlayInApp.testControlPort())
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

    /** B342: starts that never came up, stopped so the next try starts a new node (counted for the tests and the log). */
    @Volatile var failedStartsDropped = 0
        private set

    /**
     * B342: a start that never came up leaves nothing behind. Before, the node stayed "started": the next try skipped
     * the start and waited on the node given the network of the failed start (its interfaces and route, say none),
     * which nothing told of a change (B329's watch starts at "ready"), so it timed out again with the network up and
     * only a new process connected. A node that was up ([active]) is kept: a missed wait there is B329's to ride out.
     */
    private fun dropFailedStart(l: OverlayLibrary, code: String): String {
        if (active || !started) return code
        try { l.stop() } catch (_: Throwable) {}
        started = false
        forwarding = false
        failedStartsDropped++
        try { Log.i(TAG, "start dropped code=$code n=$failedStartsDropped") } catch (_: RuntimeException) {}   // JVM tests: no Log
        return code
    }

    // B329: the network's changes told to the node (log line and count each; no address in either)
    @Volatile var netChangesTold = 0
        private set
    @Volatile var netChangesSame = 0
        private set
    private val netKinds = java.util.TreeMap<String, Int>()
    @Volatile private var lastFacts: String? = null
    private fun facts(p: Platform): String = p.interfacesJson() + "|" + p.defaultRoute().let { it.first + "|" + it.second }

    /**
     * B329: Android said the network changed ([kind]: available, lost, link, caps). While the node runs it is told
     * at once: the interfaces and the default route again, and its monitor wakes (as the overlay's own Android
     * client does). A capabilities or link-properties call that changes nothing the node is told is counted, not
     * told (the signal's strength alone fires them). Returns true when told.
     */
    @Synchronized
    fun netChanged(kind: String, platform: Platform): Boolean {
        val l = lib ?: return false
        if (!started) return false
        val f = facts(platform)
        if ((kind == "caps" || kind == "link") && f == lastFacts) { netChangesSame++; return false }
        lastFacts = f
        val (ifName, gw) = platform.defaultRoute()
        val told = try { l.networkChanged(platform.interfacesJson(), ifName, gw) >= 0 } catch (_: Throwable) { false }
        netChangesTold++
        netKinds[kind] = (netKinds[kind] ?: 0) + 1
        try {
            Log.i(TAG, "net change kind=$kind n=$netChangesTold route=${ifName.isNotEmpty()} gateway=${gw.isNotEmpty()} told=$told")
        } catch (_: RuntimeException) {}   // JVM tests: no Log
        return told
    }

    /** B329: the kinds told so far, e.g. "available:2,lost:2" (for the report). */
    @Synchronized
    fun netKindsLine(): String = netKinds.entries.joinToString(",") { "${it.key}:${it.value}" }

    /** B329: the path held awake while a stream is up (the node's own pings to the hub). */
    @Volatile var pathHeld = false
        private set
    const val HOLD_EVERY_MS = 2000

    @Synchronized
    fun holdPath(on: Boolean): Boolean {
        val l = lib ?: return false
        if (on && !(started && active)) return false
        pathHeld = try { l.holdPath(on, HOLD_EVERY_MS) } catch (_: Throwable) { false }
        try { Log.i(TAG, "net hold path=${if (on) "on" else "off"} held=$pathHeld") } catch (_: RuntimeException) {}
        return pathHeld
    }

    /** B329: one number from the node's status JSON ("" or absent = -1). */
    fun statusNumber(key: String): Long {
        val s = try { lib?.status() } catch (_: Throwable) { null } ?: return -1
        return Regex("\"" + Regex.escape(key) + "\":(\\d+)").find(s)?.groupValues?.get(1)?.toLongOrNull() ?: -1
    }

    /** `direct` / `relayed` / `none` from the node's status, for the report; "" when no node. */
    fun conn(): String {
        val s = lib?.status() ?: return ""
        return Regex("\"conn\":\"([a-z]+)\"").find(s)?.groupValues?.get(1).orEmpty()
    }

    /** Tests only. */
    @Synchronized
    fun resetForTest() {
        lib = null; started = false; forwarding = false; active = false; libraryLoads = 0; lastFailure = null; upFor = null
        failedStartsDropped = 0
        netChangesTold = 0; netChangesSame = 0; synchronized(this) { netKinds.clear() }; lastFacts = null; pathHeld = false
    }
}

/**
 * The path at a start, with the sign-in shown on the TV when the node needs one: the node's own link as a QR code
 * and as short text, approved from a phone; nothing typed on the TV; no credential sent to the hub. [done] runs on
 * the UI thread with the choice (a failed in-app start falls back to today's host, its why said).
 */
object OverlayGate {
    /**
     * B297: the host a gate decides for. A caller may hold the menu's loopback (the menu's calls go to the forwarders
     * while the node is up); the gate then decides for the host the node was brought up for. Loopback with no node
     * known is a code, never a path: deciding "direct" for loopback stopped the node under the stream screen on
     * 12-02 (no start call, the forwarders refused). Returns (host, null) or (null, code).
     */
    fun resolveStored(asked: String, upFor: String?): Pair<String?, String?> {
        val a = asked.trim()
        if (!OverlayInApp.isLoopbackHost(a)) return Pair(a, null)
        val known = upFor?.trim().orEmpty()
        return if (known.isNotEmpty() && !OverlayInApp.isLoopbackHost(known)) Pair(known, null) else Pair(null, "loopback_host")
    }

    /** True while the sign-in's code is on the screen (a stream screen's bound waits for the user then). */
    @Volatile var signInShowing = false

    /** B421: the last path chosen (at its done), for the reports' connection word (ConnWord); null = none yet. */
    @Volatile var lastChoice: OverlayInApp.Choice? = null

    private const val WAIT_MS = 8000L
    private const val SLOW_CONTROL_WAIT_MS = 20_000L
    private const val SIGN_IN_WAIT_MS = 5L * 60L * 1000L

    fun ensure(activity: Activity, askedHost: String, done: (OverlayInApp.Choice) -> Unit) {
        val ui = Handler(Looper.getMainLooper())
        Thread({
            val (resolved, bad) = resolveStored(askedHost, OverlayRuntime.upFor)
            if (resolved == null) {
                val code = bad ?: "loopback_host"
                Log.w(OverlayRuntime.TAG, "start failed code=$code")
                OverlayRuntime.lastFailure = code
                lastChoice = OverlayInApp.Choice("none", "overlay_$code", askedHost)   // B421
                ui.post {
                    if (!activity.isFinishing) failedLine(activity, code)
                    done(OverlayInApp.Choice("none", "overlay_$code", askedHost))
                }
                return@Thread
            }
            val storedHost: String = resolved
            val measure = OverlayInApp.decideFor(activity).mode == 2   // B303: the property, else the setting (1)
            val first = OverlayInApp.choose(storedHost, OverlayInApp.vpnUp(activity), measure) { OverlayInApp.lanProbe(it) }
            if (first.path != "overlay_in_app") {
                Log.i(OverlayRuntime.TAG, "start path=${first.path} why=${first.why}")   // B297: every decision said
                val wasActive = OverlayRuntime.active
                OverlayRuntime.setDirect()
                if (wasActive) com.safeiot.privyhub.identity.PrivyHubIdentity.pathChanged()
                lastChoice = first   // B421
                ui.post { done(first) }
                return@Thread
            }
            val files = activity.filesDir
            val hub = OverlayInApp.hubNameFromSystem(storedHost)
            val url = OverlayInApp.controlUrlFromSystem()
            val platform = OverlayRuntime.Platform({ OverlayInApp.interfacesJson() }, { OverlayInApp.defaultRoute(activity) })
            Log.i(OverlayRuntime.TAG, "start path=overlay_in_app why=${first.why}")
            OverlayInApp.defaultRoute(activity).let { (i, g) ->   // B299: what the node is told (no address)
                Log.i(OverlayRuntime.TAG, "route given=${i.isNotEmpty()} gateway=${g.isNotEmpty()}")
            }
            var outcome = OverlayRuntime.bringUp(files, hub, url, WAIT_MS, platform)
            // a slow first answer from the sign-in server: one longer wait before the code is final
            if (outcome is OverlayRuntime.Outcome.Failed && outcome.why == "control_unreachable")
                outcome = OverlayRuntime.bringUp(files, hub, url, SLOW_CONTROL_WAIT_MS, platform)
            var dialog: AlertDialog? = null
            val deadline = System.currentTimeMillis() + SIGN_IN_WAIT_MS
            var said = false
            while (outcome is OverlayRuntime.Outcome.NeedsSignIn && System.currentTimeMillis() < deadline) {
                signInShowing = true
                val o = outcome
                if (!said) { Log.i(OverlayRuntime.TAG, "state=sign_in_needed code_shown=${o.qrPng != null}"); said = true }
                if (dialog == null) ui.post { if (!activity.isFinishing && dialog == null) dialog = signInDialog(activity, o).also { it.show() } }
                outcome = OverlayRuntime.bringUp(files, hub, url, 2000L, platform)
            }
            signInShowing = false
            val code = when (outcome) {
                is OverlayRuntime.Outcome.Ready -> null
                is OverlayRuntime.Outcome.NeedsSignIn -> "sign_in_not_done"
                is OverlayRuntime.Outcome.Failed -> outcome.why
            }
            val result = if (code == null) first else OverlayInApp.Choice("direct", "overlay_$code", storedHost)
            lastChoice = result   // B421
            if (code == null) {
                // B297: a newly active node is a new path: the hub's session is set up again on it
                if (OverlayRuntime.upFor == null) com.safeiot.privyhub.identity.PrivyHubIdentity.pathChanged()
                OverlayRuntime.upFor = storedHost
                Log.i(OverlayRuntime.TAG, "state=ready conn=${OverlayRuntime.conn()}")
                OverlayNetWatch.start(activity.applicationContext)   // B329: every network change told at once
            }
            else {
                // B292: never silent: the code in the log, on the TV, and in the next report
                Log.w(OverlayRuntime.TAG, "start failed code=$code")
                OverlayRuntime.lastFailure = code
            }
            ui.post {
                dialog?.dismiss()
                if (code == null) connectionUp()   // B342: the failure line goes by itself
                if (code != null && !activity.isFinishing) failedLine(activity, code)
                done(result)
            }
        }, "overlay-gate").start()
    }

    /** B342: the failure line was shown in this failing spell (not again until the connection is up); main thread. */
    @Volatile var lineShown = false
        private set
    private var lineOnScreen: AlertDialog? = null

    /** B342: the connection is up: the next failure may say so again, and a line still on the screen goes. */
    fun connectionUp() {
        lineShown = false
        val d = lineOnScreen ?: return
        lineOnScreen = null
        try { if (d.isShowing) d.dismiss() } catch (_: Throwable) {}   // its screen may be gone
        try { Log.i(OverlayRuntime.TAG, "start failed line dismissed (connected)") } catch (_: RuntimeException) {}
    }

    /** The plain line on the TV when the private network could not start: a short code, no address, no link.
     *  B342: once per failing spell, not at every retry (the retries' codes are in the log). */
    fun failedLine(activity: Activity, code: String) {
        if (lineShown) return
        lineShown = true
        lineOnScreen = AlertDialog.Builder(activity)
            .setTitle("Private network not started")
            .setMessage("PrivyHub could not start its own connection to the hub. Code: $code")
            .setPositiveButton("OK", null)
            .show()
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

/**
 * B297: why a stream screen's start call failed under the overlay property, as a short code (no address). On 12-02 the
 * start call was refused on loopback (the forwarders stopped under it) and the screen said only the raw message.
 */
object StreamStartCode {
    const val GATE_TIMEOUT = "gate_timeout"

    fun of(error: Throwable): String {
        var e: Throwable? = error
        var depth = 0
        while (e != null && depth < 5) {
            when (e) {
                is java.net.ConnectException -> return "start_not_sent"        // nothing listening: never left the TV
                is java.net.SocketTimeoutException -> return "start_no_answer"
                is java.net.UnknownHostException -> return "start_no_name"
                is org.json.JSONException -> return "start_bad_answer"
                is IllegalStateException -> return "start_refused"            // the hub answered: not active
                is java.io.IOException -> return "start_cut_off"
            }
            e = e.cause; depth++
        }
        return "start_failed"
    }

    /** B298: the start gate gave up (Stability timeout). The decoder took frames and showed none = its own stall
     *  (two of eight emulator streams, the network clean); else the phase it waited in, or "not_stable". */
    fun ofStall(queued: Long, rendered: Long, phase: String): String = when {
        queued > 0L && rendered == 0L -> "decoder_no_output"
        phase.isNotBlank() && !phase.startsWith("Stability") ->
            "stuck_" + phase.lowercase().replace(Regex("[^a-z0-9]+"), "_").trim('_')
        else -> "not_stable"
    }
}

/**
 * B329: Android's own network callback (lost, available, link properties, capabilities), as the overlay's Android
 * client registers it (INTERNET + NOT_VPN), each told to the running node at once on one worker thread.
 * On while the in-app node runs; off when another path is chosen.
 */
object OverlayNetWatch {
    @Volatile private var cb: android.net.ConnectivityManager.NetworkCallback? = null
    @Volatile private var ctx: android.content.Context? = null
    private val worker = java.util.concurrent.Executors.newSingleThreadExecutor { r -> Thread(r, "overlay-net") }

    val running: Boolean get() = cb != null

    /** B342: the menu in front while its own connection is failing: told each change's kind (the watch's thread). */
    @Volatile var listener: ((String) -> Unit)? = null

    @Synchronized
    fun start(context: android.content.Context) {
        if (cb != null) return
        val app = context.applicationContext ?: context
        val platform = OverlayRuntime.Platform({ OverlayInApp.interfacesJson() }, { OverlayInApp.defaultRoute(app) })
        fun tell(kind: String) {
            worker.execute { OverlayRuntime.netChanged(kind, platform) }
            if (kind != "caps") listener?.invoke(kind)   // B342: caps alone fire with the signal's strength
        }
        val c = object : android.net.ConnectivityManager.NetworkCallback() {
            override fun onAvailable(network: android.net.Network) { tell("available") }
            override fun onLost(network: android.net.Network) { tell("lost") }
            override fun onLinkPropertiesChanged(network: android.net.Network, lp: android.net.LinkProperties) { tell("link") }
            override fun onCapabilitiesChanged(network: android.net.Network, nc: android.net.NetworkCapabilities) { tell("caps") }
        }
        try {
            val cm = app.getSystemService(android.content.Context.CONNECTIVITY_SERVICE) as android.net.ConnectivityManager
            val req = android.net.NetworkRequest.Builder()
                .addCapability(android.net.NetworkCapabilities.NET_CAPABILITY_INTERNET)
                .addCapability(android.net.NetworkCapabilities.NET_CAPABILITY_NOT_VPN)
                .build()
            cm.registerNetworkCallback(req, c)
            cb = c; ctx = app
            Log.i(OverlayRuntime.TAG, "net watch on")
        } catch (e: Throwable) {
            Log.w(OverlayRuntime.TAG, "net watch failed code=${e.javaClass.simpleName}")
        }
    }

    @Synchronized
    fun stop() {
        val c = cb ?: return
        try {
            (ctx?.getSystemService(android.content.Context.CONNECTIVITY_SERVICE) as? android.net.ConnectivityManager)
                ?.unregisterNetworkCallback(c)
        } catch (_: Throwable) {}
        cb = null; ctx = null
        try { Log.i(OverlayRuntime.TAG, "net watch off") } catch (_: RuntimeException) {}
    }
}
