package com.safeiot.privyhub.streaming

import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/** B329: every network change told to the in-app node at once; the path held awake while a stream is up. */
class B329NetChangeTest {

    @After fun reset() { OverlayRuntime.resetForTest(); OverlayRuntime.libraryFactory = { ReflectiveOverlayLibrary() } }

    private class Lib(val old: Boolean = false) : OverlayLibrary {
        val told = mutableListOf<String>()
        val holds = mutableListOf<Boolean>()
        var pings = 7
        override fun prepare(filesDir: String): String = "$filesDir/overlay"
        override fun setInterfaces(json: String): Int = 2
        override fun setDefaultRoute(ifName: String, gateway: String) {}
        override fun overlayAddress(): String = ""
        override fun start(stateDir: String, controlUrl: String, nodeName: String, hubName: String) {}
        override fun waitUp(timeoutMs: Long): String? = null
        override fun signInLink(): String = ""
        override fun signInQr(px: Int): ByteArray? = null
        override fun status(): String = "{\"up\":true,\"conn\":\"direct\",\"path_pings\":$pings,\"path_ping_fails\":1}"
        override fun forwardIn(port: Int) {}
        override fun forwardTcpOut(hubPort: Int, localPort: Int): Int = localPort
        override fun forwardUdpOut(hubPort: Int, localPort: Int): Int = localPort
        override fun stop() {}
        override fun networkChanged(json: String, ifName: String, gateway: String): Int {
            if (old) return -1
            told += "$ifName|${gateway.isNotEmpty()}|${json.length}"; return told.size
        }
        override fun holdPath(on: Boolean, everyMs: Int): Boolean { holds += on; return on && !old }
    }

    private val dir = File(System.getProperty("java.io.tmpdir"), "b329-overlay-test")
    private var ifaces = "[{\"name\":\"wlan0\"}]"
    private var route = Pair("wlan0", "gw")
    private val platform = OverlayRuntime.Platform({ ifaces }, { route })

    private fun up(lib: Lib) {
        OverlayRuntime.libraryFactory = { lib }
        assertTrue(OverlayRuntime.bringUp(dir, "privyhub", "", 100, platform) is OverlayRuntime.Outcome.Ready)
    }

    @Test fun beforeTheNodeRunsNothingIsTold() {
        assertFalse(OverlayRuntime.netChanged("lost", platform))
        assertEquals(0, OverlayRuntime.netChangesTold)
    }

    @Test fun lostAndAvailableAreToldAtOnceEvenWhenTheFactsLookTheSame() {
        val lib = Lib(); up(lib)
        route = Pair("", "")
        assertTrue(OverlayRuntime.netChanged("lost", platform))
        route = Pair("wlan0", "gw")
        assertTrue(OverlayRuntime.netChanged("available", platform))
        assertTrue(OverlayRuntime.netChanged("available", platform))
        assertEquals(listOf("|false|18", "wlan0|true|18", "wlan0|true|18"), lib.told)
        assertEquals(3, OverlayRuntime.netChangesTold)
        assertEquals("available:2,lost:1", OverlayRuntime.netKindsLine())
    }

    @Test fun capabilitiesThatChangeNothingAreCountedNotTold() {
        val lib = Lib(); up(lib)
        assertFalse(OverlayRuntime.netChanged("caps", platform))   // same facts as at the start
        assertFalse(OverlayRuntime.netChanged("link", platform))
        assertEquals(2, OverlayRuntime.netChangesSame)
        ifaces = "[{\"name\":\"wlan0\",\"addrs\":[1]}]"              // a new address
        assertTrue(OverlayRuntime.netChanged("link", platform))
        route = Pair("eth0", "gw")                                   // another network became the default
        assertTrue(OverlayRuntime.netChanged("caps", platform))
        assertEquals(2, lib.told.size)
        assertEquals(2, OverlayRuntime.netChangesTold)
    }

    @Test fun anOlderLibraryIsCountedAndSaidNotTold() {
        val lib = Lib(old = true); up(lib)
        assertFalse(OverlayRuntime.netChanged("lost", platform))
        assertEquals(1, OverlayRuntime.netChangesTold)
    }

    @Test fun thePathIsHeldOnlyWhileTheInAppPathIsActive() {
        val lib = Lib()
        OverlayRuntime.libraryFactory = { lib }
        assertFalse(OverlayRuntime.holdPath(true))                  // no node: nothing asked
        up(lib)
        assertTrue(OverlayRuntime.holdPath(true))
        assertTrue(OverlayRuntime.pathHeld)
        assertEquals(7L, OverlayRuntime.statusNumber("path_pings"))
        assertEquals(1L, OverlayRuntime.statusNumber("path_ping_fails"))
        assertEquals(-1L, OverlayRuntime.statusNumber("net_changes"))
        assertFalse(OverlayRuntime.holdPath(false))
        assertEquals(listOf(true, false), lib.holds)
        OverlayRuntime.setDirect()
        assertFalse(OverlayRuntime.holdPath(true))
    }

    @Test fun theWatchRegistersAndTheStreamReportsWithNoAddress() {
        val src = File("src/main/java/streaming/OverlayInApp.kt").readText()
        val watch = src.substringAfter("object OverlayNetWatch")
        for (cb in listOf("onAvailable", "onLost", "onLinkPropertiesChanged", "onCapabilitiesChanged"))
            assertTrue(cb, watch.contains("override fun $cb"))
        assertTrue(watch.contains("NET_CAPABILITY_NOT_VPN") && watch.contains("registerNetworkCallback"))
        assertTrue(src.contains("OverlayNetWatch.start(activity.applicationContext)"))
        assertTrue(src.substringAfter("fun setDirect()").substringBefore("}\n").contains("OverlayNetWatch.stop()"))
        val line = src.substringAfter("\"net change kind=").substringBefore("\")")
        assertFalse("no address, gateway or interface name in the line", Regex("\\$(ifName|gw|json)\\b|\\$\\{(ifName|gw|json)\\}").containsMatchIn(line))
        val nsa = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        for (k in listOf("overlay_net_changes", "overlay_net_kinds", "overlay_path_held", "overlay_path_pings", "overlay_path_ping_fails"))
            assertTrue(k, nsa.contains("\"$k\""))
        assertTrue(nsa.contains("OverlayRuntime.holdPath(true)") && nsa.contains("OverlayRuntime.holdPath(false)"))
    }
}
