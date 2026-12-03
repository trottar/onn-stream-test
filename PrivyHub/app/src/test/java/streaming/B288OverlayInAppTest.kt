package com.safeiot.privyhub.streaming

import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import java.net.ServerSocket

/** B288: the overlay built into the app, behind debug.privyhub.overlay_in_app=1 (absent = today). */
class B288OverlayInAppTest {

    @After fun reset() { OverlayRuntime.resetForTest(); OverlayRuntime.libraryFactory = { ReflectiveOverlayLibrary() } }

    @Test fun propertyParse() {
        assertFalse(OverlayInApp.parse(null))
        assertFalse(OverlayInApp.parse(""))
        assertFalse(OverlayInApp.parse("0"))
        assertFalse(OverlayInApp.parse("true"))
        assertTrue(OverlayInApp.parse("1"))
        assertTrue(OverlayInApp.parse(" 1 "))
        // on the JVM there is no android.os.SystemProperties: absent, nothing thrown
        assertFalse(OverlayInApp.enabledFromSystem())
    }

    @Test fun pathChoice() {
        var probes = 0
        val answers = { _: String -> probes++; true }
        val silent = { _: String -> probes++; false }
        assertEquals(OverlayInApp.Choice("overlay_system", "host_is_overlay", "100.101.1.2"), OverlayInApp.choose("100.101.1.2", lanAnswers = silent))
        assertEquals("overlay_system", OverlayInApp.choose("hub.example-tailnet.ts.net", lanAnswers = silent).path)
        assertEquals("overlay_system", OverlayInApp.choose("[fd7a:115c:a1e0::5]", lanAnswers = silent).path)
        assertEquals(OverlayInApp.Choice("direct", "host_not_local", "hub.example.com"), OverlayInApp.choose("hub.example.com", lanAnswers = silent))
        assertEquals(0, probes)   // no probe unless the host is local
        assertEquals(OverlayInApp.Choice("direct", "lan_answered", "192.168.4.10"), OverlayInApp.choose("192.168.4.10", lanAnswers = answers))
        assertEquals(OverlayInApp.Choice("overlay_in_app", "lan_silent", "127.0.0.1"), OverlayInApp.choose("192.168.4.10", lanAnswers = silent))
        assertEquals("overlay_in_app", OverlayInApp.choose("privyhub", lanAnswers = silent).path)
        assertEquals("overlay_in_app", OverlayInApp.choose("privyhub.local", lanAnswers = silent).path)
        assertEquals("overlay_in_app", OverlayInApp.choose("10.0.0.2", lanAnswers = silent).path)
        assertEquals("direct", OverlayInApp.choose("8.8.8.8", lanAnswers = silent).path)
        assertEquals(5, probes)
        // the system's overlay app up and carrying the hub's local address: its path, not the direct one
        assertEquals(OverlayInApp.Choice("overlay_system", "lan_answered_through_vpn", "192.168.4.10"),
                     OverlayInApp.choose("192.168.4.10", vpnUp = true, lanAnswers = answers))
        assertEquals("overlay_in_app", OverlayInApp.choose("192.168.4.10", vpnUp = true, lanAnswers = silent).path)
    }

    @Test fun localAndOverlayHosts() {
        for (h in listOf("10.1.2.3", "172.16.0.1", "172.31.255.1", "192.168.1.1", "169.254.1.1", "privyhub", "hub.lan", "hub.home.arpa"))
            assertTrue(h, OverlayInApp.isLocalHost(h))
        for (h in listOf("", "172.32.0.1", "100.64.0.1", "8.8.8.8", "example.com", "hub.ts.net"))
            assertFalse(h, OverlayInApp.isLocalHost(h))
        assertTrue(OverlayInApp.isOverlayHost("100.64.0.1"))
        assertTrue(OverlayInApp.isOverlayHost("100.127.255.254"))
        assertFalse(OverlayInApp.isOverlayHost("100.128.0.1"))
        assertFalse(OverlayInApp.isOverlayHost("192.168.1.1"))
    }

    @Test fun hubName() {
        assertEquals("myhub", OverlayInApp.hubName(" myhub ", "192.168.1.5"))
        assertEquals("privyhub", OverlayInApp.hubName(null, "privyhub"))
        assertEquals("privyhub", OverlayInApp.hubName("", "privyhub.local"))
        assertEquals("", OverlayInApp.hubName(null, "192.168.1.5"))
        assertEquals("", OverlayInApp.hubName(null, ""))
    }

    @Test fun lanProbe() {
        ServerSocket(0, 1, java.net.InetAddress.getByName("127.0.0.1")).use { s ->
            assertTrue(OverlayInApp.lanProbe("127.0.0.1", s.localPort, 300))
        }
        val closed = ServerSocket(0).use { it.localPort }
        val t0 = System.nanoTime()
        assertFalse(OverlayInApp.lanProbe("127.0.0.1", closed, 300))
        assertTrue((System.nanoTime() - t0) / 1_000_000 < 1000)
    }

    private class FakeLib(var wait: String? = null, var ifaces: Int = 2) : OverlayLibrary {
        val calls = mutableListOf<String>()
        val platform = mutableListOf<String>()
        var startedWith: List<String> = emptyList()
        override fun prepare(filesDir: String): String { platform += "prepare"; return "$filesDir/overlay" }
        override fun setInterfaces(json: String): Int { platform += "interfaces:${json.length}"; return ifaces }
        override fun setDefaultRoute(ifName: String, gateway: String) { platform += "route:$ifName" }
        var own = "100.101.7.8"
        override fun overlayAddress(): String = own
        override fun start(stateDir: String, controlUrl: String, nodeName: String, hubName: String) {
            calls += "start"; startedWith = listOf(controlUrl, nodeName, hubName)
        }
        override fun waitUp(timeoutMs: Long): String? { calls += "waitUp"; return wait }
        override fun signInLink(): String = if (wait == "sign_in_needed") "https://login.example/a/1" else ""
        override fun signInQr(px: Int): ByteArray? = if (wait == "sign_in_needed") byteArrayOf(1, 2) else null
        override fun status(): String = "{\"up\":true,\"conn\":\"direct\"}"
        override fun forwardIn(port: Int) { calls += "in:$port" }
        override fun forwardTcpOut(hubPort: Int, localPort: Int): Int { calls += "tcp:$hubPort>$localPort"; return localPort }
        override fun forwardUdpOut(hubPort: Int, localPort: Int): Int { calls += "udp:$hubPort>$localPort"; return localPort }
        override fun stop() { calls += "stop" }
    }

    private val dir = File(System.getProperty("java.io.tmpdir"), "b288-overlay-test")

    @Test fun bringUpReadyMakesTheForwarders() {
        val lib = FakeLib()
        OverlayRuntime.libraryFactory = { lib }
        assertEquals("192.168.1.5", OverlayRuntime.hostFor("192.168.1.5", true))
        val out = OverlayRuntime.bringUp(dir, "privyhub", "", 100)
        assertTrue(out is OverlayRuntime.Outcome.Ready)
        assertEquals(listOf("start", "waitUp", "in:48100", "in:48101", "tcp:8765>8765", "tcp:8000>8000", "udp:48102>48102"), lib.calls)
        assertEquals(listOf("", "privyhub-app", "privyhub"), lib.startedWith)
        assertEquals("127.0.0.1", OverlayRuntime.hostFor("192.168.1.5", true))
        assertEquals("192.168.1.5", OverlayRuntime.hostFor("192.168.1.5", false))   // the property absent: never loopback
        assertEquals("direct", OverlayRuntime.conn())
        // a second start reuses the node and its forwarders
        assertTrue(OverlayRuntime.bringUp(dir, "privyhub", "", 100) is OverlayRuntime.Outcome.Ready)
        assertEquals(1, OverlayRuntime.libraryLoads)
        assertEquals(1, lib.calls.count { it == "start" })
        assertEquals(1, lib.calls.count { it == "in:48100" })
        OverlayRuntime.setDirect()
        assertEquals("192.168.1.5", OverlayRuntime.hostFor("192.168.1.5", true))
        assertEquals("stop", lib.calls.last())          // another path chosen: the node is off
        // the next in-app start starts it again, with its forwarders
        assertTrue(OverlayRuntime.bringUp(dir, "privyhub", "", 100) is OverlayRuntime.Outcome.Ready)
        assertEquals(2, lib.calls.count { it == "start" })
        assertEquals(2, lib.calls.count { it == "in:48100" })
        assertEquals(1, OverlayRuntime.libraryLoads)
    }

    @Test fun signInNeededShowsTheCodeAndMakesNoForwarder() {
        val lib = FakeLib(wait = "sign_in_needed")
        OverlayRuntime.libraryFactory = { lib }
        val out = OverlayRuntime.bringUp(dir, "privyhub", "", 100)
        assertTrue(out is OverlayRuntime.Outcome.NeedsSignIn)
        assertEquals(2, (out as OverlayRuntime.Outcome.NeedsSignIn).qrPng!!.size)
        assertFalse(lib.calls.any { it.startsWith("in:") || it.startsWith("tcp:") || it.startsWith("udp:") })
        assertFalse(OverlayRuntime.active)
        lib.wait = null   // approved from the phone
        assertTrue(OverlayRuntime.bringUp(dir, "privyhub", "", 100) is OverlayRuntime.Outcome.Ready)
        assertTrue(OverlayRuntime.active)
    }

    @Test fun failuresFallBackWithAWhy() {
        val lib = FakeLib(wait = "sign_in_refused")
        OverlayRuntime.libraryFactory = { lib }
        val out = OverlayRuntime.bringUp(dir, "privyhub", "", 100)
        assertEquals("sign_in_refused", (out as OverlayRuntime.Outcome.Failed).why)
        assertFalse(OverlayRuntime.active)
        OverlayRuntime.resetForTest()
        OverlayRuntime.libraryFactory = { throw ClassNotFoundException("hub.privy.privyoverlay.Privyoverlay") }
        assertEquals("library_missing", (OverlayRuntime.bringUp(dir, "privyhub", "", 100) as OverlayRuntime.Outcome.Failed).why)
    }

    @Test fun noHubNameNeverLoadsTheLibrary() {
        var made = 0
        OverlayRuntime.libraryFactory = { made++; FakeLib() }
        assertEquals("no_hub_name", (OverlayRuntime.bringUp(dir, "", "", 100) as OverlayRuntime.Outcome.Failed).why)
        assertEquals(0, made)
        assertEquals(0, OverlayRuntime.libraryLoads)
    }

    @Test fun errorKinds() {
        assertEquals("sign_in_needed", OverlayRuntime.kindOf("overlay: sign-in needed"))
        assertEquals("hub_not_found", OverlayRuntime.kindOf("overlay: hub node not found"))
        assertEquals("timeout", OverlayRuntime.kindOf("overlay: not up in time"))
        assertEquals("error", OverlayRuntime.kindOf(null))
    }

    // ---- B292 ----

    @Test fun propertyValues() {
        assertEquals(0, OverlayInApp.mode(null)); assertEquals(0, OverlayInApp.mode("")); assertEquals(0, OverlayInApp.mode("0"))
        assertEquals(1, OverlayInApp.mode("1")); assertEquals(2, OverlayInApp.mode(" 2 ")); assertEquals(0, OverlayInApp.mode("3"))
        assertTrue(OverlayInApp.parse("2")); assertFalse(OverlayInApp.parse(null))
    }

    @Test fun measuringUsesTheInAppNodeEvenWithTheTailscaleAppUp() {
        var probes = 0
        val answers: (String) -> Boolean = { probes++; true }
        assertEquals(OverlayInApp.Choice("overlay_in_app", "measure", "127.0.0.1"),
                     OverlayInApp.choose("privyhub", vpnUp = true, measure = true, lanAnswers = answers))
        assertEquals("overlay_in_app", OverlayInApp.choose("192.168.4.10", vpnUp = false, measure = true, lanAnswers = answers).path)
        assertEquals(0, probes)                           // no probe: the comparison's path is fixed
        // an overlay or public host is still what it is
        assertEquals("overlay_system", OverlayInApp.choose("100.101.1.2", measure = true, lanAnswers = answers).path)
        assertEquals("direct", OverlayInApp.choose("hub.example.com", measure = true, lanAnswers = answers).path)
        // value 1 as before: the Tailscale app up and the hub answering = the Tailscale app's path
        assertEquals("overlay_system", OverlayInApp.choose("privyhub", vpnUp = true, measure = false, lanAnswers = answers).path)
    }

    @Test fun thePlatformIsGivenBeforeTheStart() {
        val lib = FakeLib()
        OverlayRuntime.libraryFactory = { lib }
        val p = OverlayRuntime.Platform({ "[{\"name\":\"wlan0\"}]" }, { Pair("wlan0", "") })
        assertTrue(OverlayRuntime.bringUp(dir, "privyhub", "", 100, p) is OverlayRuntime.Outcome.Ready)
        assertEquals(listOf("prepare", "interfaces:18", "route:wlan0"), lib.platform)
        assertEquals("start", lib.calls.first())
    }

    @Test fun noInterfacesIsACodeNotASilence() {
        val lib = FakeLib(ifaces = 0)
        OverlayRuntime.libraryFactory = { lib }
        assertEquals("no_interfaces", (OverlayRuntime.bringUp(dir, "privyhub", "", 100) as OverlayRuntime.Outcome.Failed).why)
        assertFalse(lib.calls.contains("start"))
    }

    @Test fun theLibrarysCodeIsKept() {
        assertEquals("netlink_denied", OverlayRuntime.kindOf("overlay: start failed [netlink_denied]"))
        assertEquals("state_dir", OverlayRuntime.kindOf("overlay: start failed [state_dir]"))
        assertEquals("no_interfaces", OverlayRuntime.kindOf("overlay: start failed [no_interfaces]"))
        val lib = object : OverlayLibrary by FakeLib() {
            override fun start(stateDir: String, controlUrl: String, nodeName: String, hubName: String) {
                throw IllegalStateException("overlay: start failed [netlink_denied]")
            }
        }
        OverlayRuntime.libraryFactory = { lib }
        assertEquals("netlink_denied", (OverlayRuntime.bringUp(dir, "privyhub", "", 100) as OverlayRuntime.Outcome.Failed).why)
    }

    @Test fun aSignInWithNoCodeIsACode() {
        assertEquals("control_unreachable",
                     OverlayRuntime.kindOf("overlay: no sign-in code from the coordination server [control_unreachable]"))
        val lib = object : OverlayLibrary by FakeLib(wait = "sign_in_needed") {
            override fun signInQr(px: Int): ByteArray? = null
        }
        OverlayRuntime.libraryFactory = { lib }
        assertEquals("no_sign_in_code", (OverlayRuntime.bringUp(dir, "privyhub", "", 100) as OverlayRuntime.Outcome.Failed).why)
    }

    @Test fun theLastFailureGoesToOneReport() {
        OverlayRuntime.lastFailure = "netlink_denied"
        assertEquals("netlink_denied", OverlayRuntime.takeLastFailure())
        assertEquals(null, OverlayRuntime.takeLastFailure())
    }

    /** Never silent: every way the gate ends but Ready has a code, and the code goes to the log, the TV and the report. */
    @Test fun aFailedStartIsNeverSilentInTheSource() {
        val src = File("src/main/java/streaming/OverlayInApp.kt").readText()
        val i = src.indexOf("fun ensure(")
        val gate = src.substring(i, src.indexOf("fun failedLine(", i))
        assertTrue(gate.contains("is OverlayRuntime.Outcome.NeedsSignIn -> \"sign_in_not_done\""))
        assertTrue(gate.contains("is OverlayRuntime.Outcome.Failed -> outcome.why"))
        assertTrue(gate.contains("Log.w(OverlayRuntime.TAG, \"start failed code=\$code\")"))
        assertTrue(gate.contains("OverlayRuntime.lastFailure = code"))
        assertTrue(gate.contains("if (code != null && !activity.isFinishing) failedLine(activity, code)"))
        assertFalse(gate.contains("signInLink"))          // never the link in a log line
        val nsa = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        assertTrue(nsa.contains("OverlayRuntime.takeLastFailure()?.let { root.put(\"overlay_fail\", it) }"))
    }

    // ---- B297 ----

    @Test fun theStreamScreensLoopbackIsTheMenusHost() {
        assertEquals(Pair("privyhub", null), OverlayGate.resolveStored("127.0.0.1", "privyhub"))
        assertEquals(Pair("privyhub", null), OverlayGate.resolveStored("localhost", "privyhub"))
        assertEquals(Pair(null, "loopback_host"), OverlayGate.resolveStored("127.0.0.1", null))
        assertEquals(Pair(null, "loopback_host"), OverlayGate.resolveStored("127.0.0.1", "127.0.0.1"))
        assertEquals(Pair("192.168.4.10", null), OverlayGate.resolveStored(" 192.168.4.10 ", "privyhub"))
        // 12-02: deciding for loopback itself chose "direct" and stopped the node under the stream screen
        assertEquals("direct", OverlayInApp.choose("127.0.0.1", measure = true, lanAnswers = { true }).path)
    }

    @Test fun ownAddressOnlyWhileActive() {
        val lib = FakeLib()
        OverlayRuntime.libraryFactory = { lib }
        assertEquals(null, OverlayRuntime.ownAddress())
        assertTrue(OverlayRuntime.bringUp(dir, "privyhub", "", 100) is OverlayRuntime.Outcome.Ready)
        assertEquals("100.101.7.8", OverlayRuntime.ownAddress())
        lib.own = ""
        assertEquals(null, OverlayRuntime.ownAddress())
        lib.own = "100.101.7.8"
        OverlayRuntime.setDirect()
        assertEquals(null, OverlayRuntime.ownAddress())
        assertEquals(null, OverlayRuntime.upFor)
    }

    @Test fun startCallCodes() {
        assertEquals("start_not_sent", StreamStartCode.of(java.net.ConnectException("Failed to connect")))
        assertEquals("start_no_answer", StreamStartCode.of(java.net.SocketTimeoutException()))
        assertEquals("start_cut_off", StreamStartCode.of(java.io.IOException("unexpected end of stream")))
        assertEquals("start_refused", StreamStartCode.of(IllegalStateException("Native stream did not remain active")))
        assertEquals("start_bad_answer", StreamStartCode.of(org.json.JSONException("x")))
        assertEquals("start_not_sent", StreamStartCode.of(RuntimeException(java.net.ConnectException())))
        assertEquals("start_failed", StreamStartCode.of(RuntimeException("?")))
    }

    /** B298: the start gate's give-up is a code: the decoder's own stall, the phase it waited in, or not stable. */
    @Test fun stallCodes() {
        assertEquals("decoder_no_output", StreamStartCode.ofStall(3928, 0, "Stabilizing"))
        assertEquals("stuck_starting_encoder", StreamStartCode.ofStall(0, 0, "Starting encoder"))
        assertEquals("stuck_synchronizing_video", StreamStartCode.ofStall(0, 0, "Synchronizing video"))
        assertEquals("not_stable", StreamStartCode.ofStall(500, 120, ""))
        assertEquals("not_stable", StreamStartCode.ofStall(500, 120, "Stability timeout — game remains paused"))
        val nsa = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        val i = nsa.indexOf("StreamStartCode.ofStall(")
        assertTrue(i > 0 && nsa.indexOf("\"Stability timeout — game remains paused\"", i) in i..i + 600)
    }

    /** The stream screen: a bound, a code for a start not sent, the stored host from the menu, never silent. */
    @Test fun theStreamScreenIsNeverSilentInTheSource() {
        val nsa = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        assertTrue(nsa.contains("uiHandler.postDelayed(gateBound, GATE_BOUND_MS)"))
        assertTrue(nsa.contains("val code = StreamStartCode.GATE_TIMEOUT"))
        assertTrue(nsa.contains("val startCode = if (overlayChoice != null) StreamStartCode.of(error) else null"))
        assertTrue(nsa.contains("Log.w(OverlayRuntime.TAG, \"stream start failed code=\$startCode\")"))
        assertTrue(nsa.contains("Log.i(OverlayRuntime.TAG, \"stream start path=\${choice.path} why=\${choice.why}\" +"))
        assertTrue(nsa.contains("if (choice.path == \"none\") {"))
        val main = File("src/main/java/MainActivity.kt").readText()
        assertTrue(main.contains("if (overlayInApp) PrivyHubIdentity.effectiveHost(this, getStoredCompanionHost()) else getCompanionHost()"))
        val gate = File("src/main/java/streaming/OverlayInApp.kt").readText()
        assertTrue(gate.contains("val (resolved, bad) = resolveStored(askedHost, OverlayRuntime.upFor)"))
        val id = File("src/main/java/identity/AndroidIdentity.kt").readText()
        assertEquals(2, Regex("OverlayRuntime\\.ownAddress\\(\\) \\?: try").findAll(id).count())
    }

    // ---- B299 ----

    @Test fun theDefaultRouteIsNeverTheTailscaleAppsTunnel() {
        val tun = OverlayInApp.NetFacts(active = true, vpn = true, internet = true, ifName = "tun0", gateway = "")
        val wifi = OverlayInApp.NetFacts(active = false, vpn = false, internet = true, ifName = "wlan0", gateway = "192.168.4.1")
        // the onn on 12-02/03: the Tailscale app's tunnel active, no gateway: now the Wi-Fi's route
        assertEquals(Pair("wlan0", "192.168.4.1"), OverlayInApp.pickDefaultRoute(listOf(tun, wifi)))
        assertEquals(Pair("wlan0", "192.168.4.1"), OverlayInApp.pickDefaultRoute(listOf(wifi.copy(active = true))))
        assertEquals(Pair("", ""), OverlayInApp.pickDefaultRoute(listOf(tun)))
        assertEquals(Pair("eth0", ""), OverlayInApp.pickDefaultRoute(listOf(tun,
            OverlayInApp.NetFacts(active = false, vpn = false, internet = true, ifName = "eth0", gateway = ""))))
        val eth = OverlayInApp.NetFacts(active = true, vpn = false, internet = true, ifName = "eth0", gateway = "10.0.0.1")
        assertEquals(Pair("eth0", "10.0.0.1"), OverlayInApp.pickDefaultRoute(listOf(wifi, eth)))   // the active first
    }

    @Test fun relayedIsSaidInTheSource() {
        val nsa = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        assertTrue(nsa.contains("if (overlayConnAtStart == \"relayed\") {"))
        assertTrue(nsa.contains("OverlayInApp.RELAYED_LINE"))
        assertTrue(nsa.contains("overlayConnAtStart?.let { root.put(\"overlay_conn_start\", it) }"))
    }

    @Test fun theLibraryIsNotInTheJvmBuild() {
        // the property absent and no library given to the build: nothing to load, and looking does not load it
        assertFalse(ReflectiveOverlayLibrary.present(javaClass.classLoader))
    }

    @Test fun hubNameAndServerNeverPrinted() {
        val got = BuildIdentity.debugPropertiesSet {
            when (it) {
                "debug.privyhub.overlay_in_app" -> "1"
                "debug.privyhub.overlay_hub" -> "myhub"
                "debug.privyhub.overlay_control_url" -> "https://ctl.example"
                else -> null
            }
        }
        assertEquals(linkedMapOf("debug.privyhub.overlay_control_url" to "set", "debug.privyhub.overlay_hub" to "set",
                                 "debug.privyhub.overlay_in_app" to "1"), got)
    }

    /** The property absent: the stream's start, its report and the menus' host are today's (the source's guards). */
    @Test fun absentIsTodayInTheSource() {
        val nsa = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        assertTrue(nsa.contains("if (overlayChoice == null && overlayInApp) {"))
        // B303: the property, else the stored setting (off by default: today)
        assertTrue(nsa.contains("private val overlayInApp: Boolean by lazy { overlayDecided.mode != 0 }"))
        // the report's keys only inside overlayChoice?.let (null unless the property is set)
        val i = nsa.indexOf("overlayChoice?.let { c ->")
        assertTrue(i > 0)
        val block = nsa.substring(i, nsa.indexOf("\n        }\n", i))
        for (k in listOf("\"path\"", "\"path_why\"", "\"overlay_conn\"")) assertTrue(k, block.contains(k))
        assertEquals(1, Regex("root\\.put\\(\"path\"").findAll(nsa).count())
        // OverlayGate / OverlayRuntime are reached only behind the property
        assertEquals(1, Regex("OverlayGate\\.ensure").findAll(nsa).count())
        val main = File("src/main/java/MainActivity.kt").readText()
        assertTrue(main.contains("return if (overlayInApp) com.safeiot.privyhub.streaming.OverlayRuntime.hostFor(host, true) else host"))
        assertTrue(main.contains("if (!overlayInApp || overlayGateRunning) return"))
        // the handheld screen inherits the same start (no override of its own)
        val hh = File("src/main/java/streaming/HandheldStreamActivity.kt").readText()
        assertFalse(hh.contains("Overlay"))
    }
}
