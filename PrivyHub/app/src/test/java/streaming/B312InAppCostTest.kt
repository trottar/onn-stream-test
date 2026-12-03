package com.safeiot.privyhub.streaming

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** B312 (queue CO): each candidate behind its own property; absent = tonight's build. */
class B312InAppCostTest {

    @Test fun absent_or_wrong_values_are_tonights_build() {
        for (v in listOf(null, "", " ", "abc", "0", "-3", "5000")) {
            assertNull(v, InAppCost.parseGogc(v))
            assertEquals(v, 4, InAppCost.parseInputQueue(v))
            assertNull(v, InAppCost.parsePriority(v))
        }
        for (v in listOf(null, "0", "9", "two")) assertNull(InAppCost.parseGomaxprocs(v))
        assertEquals(InAppCost.INPUT_QUEUE_TONIGHT, 4)
    }

    @Test fun set_values_are_read() {
        assertEquals("200", InAppCost.parseGogc(" 200 "))
        assertEquals("off", InAppCost.parseGogc("OFF"))
        assertEquals("2", InAppCost.parseGomaxprocs("2"))
        assertEquals(8, InAppCost.parseInputQueue("8"))
        assertEquals(-4, InAppCost.parsePriority("display"))
        assertEquals(-8, InAppCost.parsePriority("urgent_display"))
        assertEquals(-16, InAppCost.parsePriority("audio"))
        assertEquals(-19, InAppCost.parsePriority("urgent_audio"))
    }

    @Test fun the_values_match_android_and_the_wiring_is_in_place() {
        // android.os.Process: THREAD_PRIORITY_DISPLAY -4, URGENT_DISPLAY -8, AUDIO -16, URGENT_AUDIO -19
        val src = File("src/main/java/streaming/InAppCost.kt").readText()
        assertTrue(src.contains("\"display\" to -4, \"urgent_display\" to -8, \"audio\" to -16, \"urgent_audio\" to -19"))
        val dec = File("src/main/java/streaming/AvcLowLatencyDecoder.kt").readText()
        assertTrue(dec.contains("InAppCost.inputQueue()"))
        assertTrue(dec.substringAfter("private fun decoderLoop() {").trimStart().startsWith("InAppCost.applyPriority(InAppCost.feedPriority())"))
        val rx = File("src/main/java/streaming/RtpH264Receiver.kt").readText()
        assertTrue(rx.substringAfter("private fun receiveLoop() {").trimStart().startsWith("InAppCost.applyPriority(InAppCost.recvPriority())"))
        val ov = File("src/main/java/streaming/OverlayInApp.kt").readText()
        val lib = ov.substringAfter("class ReflectiveOverlayLibrary")
        assertTrue(lib.indexOf("InAppCost.applyGoEnv()") in 0 until lib.indexOf("private val node"))
        for (p in listOf(InAppCost.GOGC, InAppCost.GOMAXPROCS, InAppCost.RECV_PRIORITY, InAppCost.FEED_PRIORITY, InAppCost.INPUT_QUEUE))
            assertTrue(p, p in BuildIdentity.DEBUG_PROPERTIES)
    }
}
