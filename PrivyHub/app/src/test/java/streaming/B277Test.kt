package com.safeiot.privyhub.streaming

import android.net.wifi.WifiManager
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * B277: the video socket's drops per heartbeat (parsed from /proc/net/udp by port and uid; `unreadable` when the
 * platform denies the read, never a made-up zero) and `debug.privyhub.wifi_lock=both` (the two platform locks held
 * together behind one handle; the other values as before).
 */
class B277Test {
    // Made-up rows in /proc/net/udp's layout: port 48100 = 0xBBE4; uid 10123 is the app, 10999 another app.
    private val udp = """
        |  sl  local_address rem_address   st tx_queue rx_queue tr tm->when retrnsmt   uid  timeout inode ref pointer drops
        |  1: 00000000:BBE4 00000000:0000 07 00000000:00000000 00:00000000 00000000 10123        0 1 2 0000000000000000 7
        |  2: 00000000:BBE5 00000000:0000 07 00000000:00000000 00:00000000 00000000 10123        0 1 2 0000000000000000 50
        |  3: 00000000:BBE4 00000000:0000 07 00000000:00000000 00:00000000 00000000 10999        0 1 2 0000000000000000 90
        |  bad line
        """.trimMargin()

    @Test
    fun parsesByPortAndUid() {
        assertEquals(7L, SocketDrops.parse(udp, 48100, 10123))
        assertNull(SocketDrops.parse(udp, 48100, 10124))
        assertNull(SocketDrops.parse("header only", 48100, 10123))
    }

    @Test
    fun deltaPerHeartbeatAndBothFamiliesSummed() {
        var v4 = udp
        val files = mutableMapOf<String, String?>()
        val d = SocketDrops(48100, 10123) { path -> if (path.endsWith("udp")) v4 else files[path] }
        assertEquals("&rx_sock_drops=0", d.heartbeatQuery())             // the first window: no earlier count
        v4 = v4.replace(" 7\n", " 19\n")
        assertEquals("&rx_sock_drops=12", d.heartbeatQuery())
        files["/proc/net/udp6"] = udp.replace(" 7\n", " 5\n")              // a v6 row of the same socket adds
        assertEquals("&rx_sock_drops=5", d.heartbeatQuery())
        assertEquals("&rx_sock_drops=0", d.heartbeatQuery())
    }

    @Test
    fun deniedReadIsUnreadableNeverZero() {
        val d = SocketDrops(48100, 10123) { null }
        assertEquals("&rx_sock_drops=unreadable", d.heartbeatQuery())
        assertNull(d.total())
        val gone = SocketDrops(48100, 10123) { "header only\n" }        // readable, but no such socket
        assertEquals("&rx_sock_drops=unreadable", gone.heartbeatQuery())
    }

    private class Fake(val failAcquire: Boolean = false) : WifiLockHandle {
        var counted: Boolean? = null
        var acquires = 0
        var releases = 0
        var heldNow = false
        override fun setReferenceCounted(counted: Boolean) { this.counted = counted }
        override fun acquire() { if (failAcquire) throw SecurityException("no"); acquires++; heldNow = true }
        override fun release() { releases++; heldNow = false }
        override fun isHeld(): Boolean = heldNow
    }

    @Test
    fun bothParsesAndOtherValuesUnchanged() {
        assertEquals(StreamWifiLockFlag.Mode.BOTH, StreamWifiLockFlag.parse("both"))
        assertEquals(StreamWifiLockFlag.Mode.BOTH, StreamWifiLockFlag.parse(" BOTH "))
        assertEquals(StreamWifiLockFlag.Mode.LOW_LATENCY, StreamWifiLockFlag.parse("low_latency"))
        assertEquals(StreamWifiLockFlag.Mode.HIGH_PERF, StreamWifiLockFlag.parse("high_perf"))
        assertNull(StreamWifiLockFlag.parse("both,low_latency"))
        assertEquals("both", StreamWifiLockFlag.Mode.BOTH.wire)
    }

    @Suppress("DEPRECATION")
    @Test
    fun lockTypesPerMode() {
        val hp = WifiManager.WIFI_MODE_FULL_HIGH_PERF
        val ll = WifiManager.WIFI_MODE_FULL_LOW_LATENCY
        assertEquals(listOf(hp, ll), StreamWifiLockFlag.lockTypes(StreamWifiLockFlag.Mode.BOTH, 29))
        assertEquals(listOf(hp), StreamWifiLockFlag.lockTypes(StreamWifiLockFlag.Mode.BOTH, 28))
        assertEquals(listOf(ll), StreamWifiLockFlag.lockTypes(StreamWifiLockFlag.Mode.LOW_LATENCY, 34))
        assertEquals(listOf(hp), StreamWifiLockFlag.lockTypes(StreamWifiLockFlag.Mode.HIGH_PERF, 34))
    }

    @Test
    fun bothLocksHeldTogetherOnceAndReleasedOnce() {
        val a = Fake()
        val b = Fake()
        val lock = StreamWifiLock(StreamWifiLockFlag.Mode.BOTH) { BothLocks(listOf(a, b)) }
        lock.acquire()
        lock.acquire()
        assertEquals(listOf(false, false), listOf(a.counted, b.counted))
        assertEquals(listOf(1, 1), listOf(a.acquires, b.acquires))
        assertTrue(lock.held)
        assertEquals(true, lock.heldAtFirstAcquire)
        lock.release()
        lock.release()
        assertEquals(listOf(1, 1), listOf(a.releases, b.releases))
        assertFalse(lock.held)
    }

    @Test
    fun oneFailingLockNeitherEscapesNorStopsTheOther() {
        val bad = Fake(failAcquire = true)
        val good = Fake()
        val lock = StreamWifiLock(StreamWifiLockFlag.Mode.BOTH) { BothLocks(listOf(bad, good)) }
        lock.acquire()                                                   // no exception escapes
        assertEquals(1, good.acquires)                                   // the other still taken
        assertFalse(lock.held)                                           // not both: not held
        assertEquals(false, lock.heldAtFirstAcquire)
        lock.release()
        assertEquals(1, good.releases)
    }
}
