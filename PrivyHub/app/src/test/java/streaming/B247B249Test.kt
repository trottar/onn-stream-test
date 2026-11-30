package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import java.net.DatagramPacket
import java.net.DatagramSocket
import java.net.InetAddress
import java.net.SocketTimeoutException
import java.nio.ByteBuffer
import java.nio.ByteOrder

/**
 * B247: the display's active mode in every report and heartbeat, and whether it changed.
 * B249: send_wait split into dispatch and loop_wait (inside press timing); debug.privyhub.send_on_event=1 sends a
 * new input at once (absent = today's loop).
 */
class B247B249Test {

    @Test
    fun displayModeNotedChangedAndSent() {
        val d = DisplayModeLog()
        assertEquals("", d.heartbeatQuery())                          // never read: no field
        d.note(1920, 1080, 59.9402f)
        d.note(1920, 1080, 59.9402f)
        assertFalse(d.changed())
        assertEquals("&display_mode=1920x1080%40" + "59.940", d.heartbeatQuery())
        d.note(1280, 720, 60f)
        assertTrue(d.changed())
        assertEquals(listOf("1920x1080@59.940", "1280x720@60.000"), d.modesSeen())
        d.note(0, 0, 60f); d.note(1920, 1080, Float.NaN)              // unreadable: nothing noted
        assertEquals(2, d.modesSeen().size)
        // the hub's check (companion/games/native_stream_heartbeat.py _DISPLAY_RE) takes this shape
        assertTrue(Regex("^\\d{3,5}x\\d{3,5}@\\d{1,3}(?:\\.\\d{1,3})?$").matches("1920x1080@59.940"))
    }

    @Test
    fun displayModeWiredIntoReportAndHeartbeat() {
        val act = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        assertTrue(act.contains("displayModeLog.report()?.let { root.put(\"display_mode\", it) }"))
        assertTrue(act.contains("displayModeLog.heartbeatQuery() +"))
        assertEquals(3, Regex("\\n\\s*noteDisplayMode\\(\\)").findAll(act).count())   // start, each heartbeat, report
    }

    private fun tag(ts: Long, seq: Int, recv: Long, fwd: Long): ByteArray =
        ByteBuffer.allocate(PressTiming.TAG_SIZE).order(ByteOrder.LITTLE_ENDIAN).apply {
            put(byteArrayOf('P'.code.toByte(), 'H'.code.toByte(), 'F'.code.toByte(), '1'.code.toByte()))
            put(1.toByte()); put(0.toByte()); putShort(0)
            putInt(ts.toInt()); putShort(seq.toShort()); putShort(0)
            putLong(recv); putLong(recv + 1000); putLong(0); putLong(fwd); putLong(fwd + 100)
        }.array()

    @Test
    fun sendWaitSplitsIntoDispatchAndLoopWait() {
        var now = 0L
        val pt = PressTiming { now }
        now = 1_010_000L                                              // the handler sees it 10 ms after the event
        pt.noteEvent(1_000L, true)
        now = 1_014_000L                                              // the loop's next turn, 4 ms later
        pt.stamp()
        pt.onAccessUnit(90_000L, 1_050_000L)
        pt.onTag(tag(90_000L, 1, 1_020_000L, 1_040_000L), PressTiming.TAG_SIZE)
        pt.onRendered(1_050_000L, 1_062_000L)
        assertEquals(listOf(14_000L), pt.stageUs("send_wait"))
        assertEquals(listOf(10_000L), pt.stageUs("dispatch"))
        assertEquals(listOf(4_000L), pt.stageUs("loop_wait"))
    }

    @Test
    fun sendOnEventParseAndWiring() {
        assertTrue(SendOnEvent.parse("1") && SendOnEvent.parse(" 1 "))
        assertFalse(SendOnEvent.parse(null) || SendOnEvent.parse("") || SendOnEvent.parse("0"))
        assertFalse(SendOnEvent.fromSystem())                           // no SystemProperties on the JVM: today
        val src = File("src/main/java/streaming/NativeControllerSender.kt").readText()
        assertTrue(src.contains("if (sendOnEvent) {"))
        assertTrue(src.contains("Thread.sleep(8)"))                     // the absent path, as today
        assertEquals(3, Regex("wakeSender\\(\\)   // B249").findAll(src).count())   // key, motion, touch
    }

    private fun delaysMs(on: Boolean): List<Double> {
        val out = ArrayList<Double>()
        DatagramSocket(0, InetAddress.getLoopbackAddress()).use { sock ->
            sock.soTimeout = 30
            val sender = NativeControllerSender(InetAddress.getLoopbackAddress().hostAddress!!, sock.localPort)
            sender.sendOnEvent = on
            sender.start()
            try {
                val buf = ByteArray(64)
                var buttons = 0
                repeat(40) { i ->
                    Thread.sleep(3L + (i * 7L) % 11L)                   // land anywhere in the loop's 8 ms
                    buttons = if (buttons == 0) TouchPadState.XUSB_A else 0
                    val t0 = System.nanoTime()
                    sender.writePlayerState(0, buttons, 0, 0, 0, 0, 0, 0)
                    val until = t0 + 50_000_000L
                    while (System.nanoTime() < until) {
                        val p = DatagramPacket(buf, buf.size)
                        try { sock.receive(p) } catch (_: SocketTimeoutException) { continue }
                        val bb = ByteBuffer.wrap(p.data, 0, p.length).order(ByteOrder.LITTLE_ENDIAN)
                        if (p.length == 36 && bb.get(5).toInt() == 0 && bb.getInt(20) == buttons) {
                            out.add((System.nanoTime() - t0) / 1e6)
                            break
                        }
                    }
                }
            } finally {
                sender.stop()
            }
        }
        return out.sorted()
    }

    @Test
    fun sendOnEventSendsAtOnceAndAbsentKeepsTheLoop() {
        val on = delaysMs(true)
        val off = delaysMs(false)
        assertTrue("on $on", on.size >= 35)
        assertTrue("off $off", off.size >= 35)
        val onMed = on[on.size / 2]
        val offMed = off[off.size / 2]
        assertTrue("on median $onMed ms", onMed < 2.0)
        assertTrue("on $onMed against off $offMed", onMed < offMed)
    }
}
