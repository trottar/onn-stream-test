package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.net.DatagramPacket
import java.net.DatagramSocket
import java.net.InetAddress
import java.net.SocketTimeoutException
import java.nio.ByteBuffer
import java.nio.ByteOrder

/**
 * B234 (client): debug.privyhub.press_timing=1. Absent: the sender's packets are today's PHI1 (flags 0, the time
 * field the send time), nothing reads the socket. On: the stamp rides in those two fields, 36 bytes still; the hub's
 * PHF1 tag (companion/press_timing.py's layout) is read off the controller socket; press -> shown and its stages.
 */
class B234PressTimingTest {

    private class Pkt(val len: Int, val flags: Int, val seq: Int, val timeUs: Long, val player: Int)

    private fun parse(b: ByteArray, n: Int): Pkt {
        val bb = ByteBuffer.wrap(b, 0, n).order(ByteOrder.LITTLE_ENDIAN)
        return Pkt(n, bb.getShort(6).toInt() and 0xFFFF, bb.getInt(8), bb.getLong(12), bb.get(5).toInt())
    }

    private fun collect(sock: DatagramSocket, ms: Long): List<Pair<Pkt, java.net.SocketAddress>> {
        val out = ArrayList<Pair<Pkt, java.net.SocketAddress>>()
        val until = System.currentTimeMillis() + ms
        val buf = ByteArray(64)
        while (System.currentTimeMillis() < until) {
            val p = DatagramPacket(buf, buf.size)
            try { sock.receive(p) } catch (_: SocketTimeoutException) { continue }
            out.add(Pair(parse(p.data, p.length), p.socketAddress))
        }
        return out
    }

    private fun tag(ts: Long, seq: Int, flags: Int, recv: Long, apply: Long, cap: Long, fwd: Long, sent: Long): ByteArray =
        ByteBuffer.allocate(PressTiming.TAG_SIZE).order(ByteOrder.LITTLE_ENDIAN).apply {
            put(byteArrayOf('P'.code.toByte(), 'H'.code.toByte(), 'F'.code.toByte(), '1'.code.toByte()))
            put(1.toByte()); put(0.toByte()); putShort(0)
            putInt(ts.toInt()); putShort(seq.toShort()); putShort(flags.toShort())
            putLong(recv); putLong(apply); putLong(cap); putLong(fwd); putLong(sent)
        }.array()

    @Test
    fun absentPacketsAreTodays() {
        DatagramSocket(0, InetAddress.getLoopbackAddress()).use { sock ->
            sock.soTimeout = 50
            val sender = NativeControllerSender(InetAddress.getLoopbackAddress().hostAddress!!, sock.localPort)
            sender.start()
            try {
                val got = collect(sock, 200)
                assertTrue(got.size > 20)
                val nowUs = System.nanoTime() / 1000L
                for ((p, _) in got) {
                    assertEquals(36, p.len)
                    assertEquals(0, p.flags)
                    assertTrue(nowUs - p.timeUs in 0..400_000)   // the send time, as today
                }
            } finally { sender.stop() }
        }
    }

    @Test
    fun stampRidesInTodaysFieldsAndTagsAreRead() {
        DatagramSocket(0, InetAddress.getLoopbackAddress()).use { hub ->
            hub.soTimeout = 50
            val pt = PressTiming()
            val sender = NativeControllerSender(InetAddress.getLoopbackAddress().hostAddress!!, hub.localPort)
            sender.pressTiming = pt
            sender.start()
            try {
                collect(hub, 60)
                pt.noteEvent(123_456L, true)                       // an event at uptime 123.456 s
                val got = collect(hub, 150)
                val stamped = got.filter { it.first.flags != 0 }
                assertTrue(stamped.isNotEmpty())
                for ((p, _) in stamped) {
                    assertEquals(36, p.len)
                    assertEquals(PressTiming.STAMP_BIT or 1, p.flags)
                    assertEquals(123_456_000L, p.timeUs)
                }
                // the hub's tag back to the packets' source: read by the sender's socket
                hub.send(DatagramPacket(tag(9000, 1, 1, 1, 2, 3, 4, 5).let { it }, PressTiming.TAG_SIZE, stamped.last().second))
                val until = System.currentTimeMillis() + 500
                while (pt.tagsSeen() == 0L && System.currentTimeMillis() < until) Thread.sleep(10)
                assertEquals(1L, pt.tagsSeen())
            } finally { sender.stop() }
        }
    }

    @Test
    fun decodeTagLayout() {
        val t = PressTiming.decodeTag(tag(0xFFFF_FFFFL, 0x7FFF, 1, 10, 20, 30, 40, 50))!!
        assertEquals(0xFFFF_FFFFL, t.rtpTs)
        assertEquals(0x7FFF, t.seq)
        assertEquals(listOf(10L, 20L, 30L, 40L, 50L), listOf(t.recvUs, t.applyUs, t.capUs, t.fwdUs, t.sentUs))
        assertNull(PressTiming.decodeTag(ByteArray(55)))
        assertNull(PressTiming.decodeTag(tag(1, 1, 0, 0, 0, 0, 0, 0).also { it[2] = 'X'.code.toByte() }))
    }

    @Test
    fun pressToShownAndStagesAddUp() {
        // the client's clock (us); the hub's clock is the client's minus 5 s (off = +5 s)
        var now = 1_000_004_000L
        val pt = PressTiming { now }
        pt.noteEvent(1_000_000L, true)                   // event at 1,000,000,000 us
        assertEquals(Pair(PressTiming.STAMP_BIT or 1, 1_000_000_000L), pt.stamp())   // sent 4 ms later
        val off = 5_000_000L
        val recvHub = 1_000_004_000L + 10_000 - off      // 10 ms up
        val applyHub = recvHub + 1_000
        val capHub = applyHub + 8_000
        val fwdHub = capHub + 12_000
        val rxClient = fwdHub + off + 10_000             // 10 ms down
        val shown = rxClient + 15_000
        pt.onAccessUnit(9000, rxClient)
        pt.onRendered(rxClient, shown)                   // rendered before the tag arrived: resolved on the tag
        pt.onTag(tag(9000, 1, PressTiming.CAPTURE_KNOWN, recvHub, applyHub, capHub, fwdHub, fwdHub + 1), PressTiming.TAG_SIZE)
        assertEquals(listOf(shown - 1_000_000_000L), pt.pressToShownUs())
        fun one(k: String) = pt.stageUs(k).single()
        assertEquals(4_000L, one("send_wait"))
        assertEquals(10_000L, one("uplink"))
        assertEquals(1_000L, one("hub_apply"))
        assertEquals(8_000L, one("apply_to_capture"))
        assertEquals(12_000L, one("capture_to_forward"))
        assertEquals(10_000L, one("downlink"))
        assertEquals(15_000L, one("rx_to_shown"))
        assertEquals(off, one("offset"))
        val sum = listOf("send_wait", "uplink", "hub_apply", "apply_to_capture", "capture_to_forward", "downlink",
                         "rx_to_shown").sumOf { one(it) }
        assertEquals(pt.pressToShownUs().single(), sum)
    }

    @Test
    fun noInputNoStamp() {
        val pt = PressTiming { 0L }
        assertEquals(Pair(0, 0L), pt.stamp())            // nothing pressed yet: today's zero flags (time unused)
        assertTrue(!PressTiming.parse(null) && !PressTiming.parse("0") && PressTiming.parse("1"))
    }
}
