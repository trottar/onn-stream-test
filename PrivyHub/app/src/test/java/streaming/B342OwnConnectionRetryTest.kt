package com.safeiot.privyhub.streaming

import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/** B342 (queue CW): the app's own connection, failed at its start, comes back by itself in the same process. */
class B342OwnConnectionRetryTest {

    @After fun reset() { OverlayRuntime.resetForTest(); OverlayRuntime.libraryFactory = { ReflectiveOverlayLibrary() } }

    /** A node that times out while the network is "off" and comes up once a new start sees the network "on". */
    private class NetLib : OverlayLibrary {
        var networkUp = false
        var startedOnNetwork = false
        val calls = mutableListOf<String>()
        override fun prepare(filesDir: String): String = "$filesDir/overlay"
        override fun setInterfaces(json: String): Int = 1
        override fun setDefaultRoute(ifName: String, gateway: String) {}
        override fun overlayAddress(): String = ""
        override fun start(stateDir: String, controlUrl: String, nodeName: String, hubName: String) {
            calls += "start"; startedOnNetwork = networkUp
        }
        // the node keeps the network it was started on (nothing tells it of a change before it is up)
        override fun waitUp(timeoutMs: Long): String? { calls += "waitUp"; return if (startedOnNetwork) null else "timeout" }
        override fun signInLink(): String = ""
        override fun signInQr(px: Int): ByteArray? = null
        override fun status(): String = "{}"
        override fun forwardIn(port: Int) {}
        override fun forwardTcpOut(hubPort: Int, localPort: Int): Int = localPort
        override fun forwardUdpOut(hubPort: Int, localPort: Int): Int = localPort
        override fun stop() { calls += "stop" }
    }

    private val dir = File(System.getProperty("java.io.tmpdir"), "b342-overlay-test")

    @Test fun aFailedStartLeavesNothingBehindAndTheNextTryStartsANewNode() {
        val lib = NetLib()
        OverlayRuntime.libraryFactory = { lib }
        assertEquals("timeout", (OverlayRuntime.bringUp(dir, "privyhub", "", 10) as OverlayRuntime.Outcome.Failed).why)
        assertEquals(listOf("start", "waitUp", "stop"), lib.calls)     // the failed start stopped
        assertEquals(1, OverlayRuntime.failedStartsDropped)
        assertFalse(OverlayRuntime.active)
        lib.networkUp = true                                         // the network back, the same process
        assertTrue(OverlayRuntime.bringUp(dir, "privyhub", "", 10) is OverlayRuntime.Outcome.Ready)
        assertEquals(2, lib.calls.count { it == "start" })            // a new start, not the old node's wait
        assertTrue(OverlayRuntime.active)
        assertEquals(1, OverlayRuntime.libraryLoads)
    }

    @Test fun theOldWayWouldHaveFailedAgain() {
        // without the stop, the second try reused the node started on no network: the sitting's second timeout
        val lib = NetLib()
        lib.start("", "", "", ""); lib.networkUp = true
        assertEquals("timeout", lib.waitUp(10))
    }

    @Test fun aNodeThatWasUpIsKeptThroughAMissedWait() {
        val lib = NetLib(); lib.networkUp = true
        OverlayRuntime.libraryFactory = { lib }
        assertTrue(OverlayRuntime.bringUp(dir, "privyhub", "", 10) is OverlayRuntime.Outcome.Ready)
        lib.startedOnNetwork = false                                  // the network dropped under a running node
        assertEquals("timeout", (OverlayRuntime.bringUp(dir, "privyhub", "", 10) as OverlayRuntime.Outcome.Failed).why)
        assertFalse(lib.calls.contains("stop"))                       // B329 rides it out; nothing torn down
        assertEquals(0, OverlayRuntime.failedStartsDropped)
    }

    @Test fun theTimersWaitGrowsAndIsCapped() {
        assertEquals(listOf(5_000L, 10_000L, 20_000L, 40_000L, 60_000L, 60_000L, 60_000L),
            (1..7).map { OverlayRetry.waitAfter(it) })
        assertEquals(60_000L, OverlayRetry.waitAfter(1000))
        assertTrue((1..100).all { OverlayRetry.waitAfter(it) >= OverlayRetry.FIRST_WAIT_MS })   // never a busy loop
    }

    @Test fun triesOnlyWhileFailingWithTheSettingOnAndTheMenuInFront() {
        val r = OverlayRetry()
        assertFalse(r.shouldTry(true, true, false))                  // nothing failed: nothing to retry
        assertEquals(5_000L, r.onFailed())
        assertTrue(r.shouldTry(true, true, false))
        assertFalse(r.shouldTry(false, true, false))                 // the setting off
        assertFalse(r.shouldTry(true, false, false))                 // not in front
        assertFalse(r.shouldTry(true, true, true))                   // a try running
        assertEquals(10_000L, r.onFailed())
        r.onUp()
        assertFalse(r.failing)
        assertEquals(5_000L, r.onFailed())                            // a new failing spell starts at the first wait
    }

    @Test fun aNetworkChangeTriesASecondLater() {
        val r = OverlayRetry()
        assertNull(r.onNetChange(inFront = true, tryRunning = false))            // not failing
        r.onFailed()
        assertEquals(1_000L, r.onNetChange(inFront = true, tryRunning = false))
        assertNull(r.onNetChange(inFront = false, tryRunning = false))           // not in front
        assertNull(r.onNetChange(inFront = true, tryRunning = true))             // heard during a try …
        assertEquals(1_000L, r.onFailed())                                        // … the next try a second after it
        assertEquals(20_000L, r.onFailed())                                       // then the timer again (3rd failure)
    }

    @Test fun aChangeDuringTheFirstTryIsNotLost() {
        val r = OverlayRetry()
        assertNull(r.onNetChange(inFront = true, tryRunning = true))
        assertEquals(1_000L, r.onFailed())
    }

    @Test fun anUnreachableMenuOnARunningConnectionIsReadAgain() {
        val r = OverlayRetry()
        assertNull(r.onNetChange(inFront = true, tryRunning = false))
        assertEquals(5_000L, r.onStatusUnreachable())                          // the drop: the menu said unreachable
        assertTrue(r.wanted); assertFalse(r.failing)                            // a status read, not a new start
        assertTrue(r.shouldTry(true, true, false))
        assertEquals(1_000L, r.onNetChange(inFront = true, tryRunning = false))  // the network back: a read a second later
        assertEquals(10_000L, r.onStatusUnreachable())
        r.onStatusOk()
        assertFalse(r.wanted)
        assertNull(r.onNetChange(inFront = true, tryRunning = false))
        assertFalse(r.shouldTry(true, true, false))
    }

    @Test fun theStatusReadIsWiredInTheSource() {
        val src = File("src/main/java/MainActivity.kt").readText()
        assertTrue(src.contains("castApply(castMenu.onUnreachable())   // B340\n\n                        overlayStatusUnreachable()"))
        assertTrue(src.contains("overlayStatusOk()   // B342"))
        val tick = src.substring(src.indexOf("private val overlayRetryTick = Runnable {"))
        assertTrue(tick.substring(0, 600).contains("refreshGameSessionBanner()"))
        val un = src.substring(src.indexOf("private fun overlayStatusUnreachable()"))
        assertTrue(un.substring(0, 300).contains("!com.safeiot.privyhub.streaming.OverlayRuntime.active) return"))
    }

    @Test fun onlyAFailedInAppStartIsAFailure() {
        assertTrue(OverlayRetry.isFailure("overlay_timeout"))
        assertTrue(OverlayRetry.isFailure("overlay_loopback_host"))
        assertFalse(OverlayRetry.isFailure("lan_answers"))
        assertFalse(OverlayRetry.isFailure("lan_silent"))
    }

    @Test fun theMenuIsWiredInTheSource() {
        val src = File("src/main/java/MainActivity.kt").readText()
        // every way back: a network change (B329's callback), a resume, REFRESH, the timer
        assertTrue(src.contains("OverlayNetWatch.listener = { kind -> runOnUiThread { overlayNetChanged(kind) } }"))
        assertTrue(src.contains("if (overlayRetry.failing) refreshOverlayPath(\"refresh\")"))
        assertTrue(src.contains("if (overlayInFront) overlayRetryHandler.postDelayed(overlayRetryTick, wait)"))
        assertTrue(src.contains("if (overlayRetry.shouldTry(overlayInApp, overlayInFront, overlayGateRunning)) {"))
        assertTrue(src.contains("if (overlayRetry.failing) refreshOverlayPath(overlayRetryWhy)"))
        // nothing while the menu is not in front
        val pause = src.substring(src.indexOf("override fun onPause()"))
        assertTrue(pause.substring(0, 600).contains("overlayRetryHandler.removeCallbacks(overlayRetryTick)"))
        assertTrue(pause.substring(0, 600).contains("OverlayNetWatch.listener = null"))
    }

    @Test fun theLineIsShownOnceAndGoesWhenUp() {
        val src = File("src/main/java/streaming/OverlayInApp.kt").readText()
        val line = src.substring(src.indexOf("fun failedLine("))
        assertTrue(line.substring(0, 200).contains("if (lineShown) return"))
        assertTrue(src.contains("if (code == null) connectionUp()   // B342: the failure line goes by itself"))
        assertFalse(OverlayGate.lineShown)
        OverlayGate.connectionUp()                                   // no line on the screen: nothing to dismiss
        assertFalse(OverlayGate.lineShown)
    }
}
