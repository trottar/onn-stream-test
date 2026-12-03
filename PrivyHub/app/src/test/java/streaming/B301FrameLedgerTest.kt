package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import kotlin.random.Random

/**
 * B301 (queue CN): shown + every named drop = received. The 12-03 onn report named 83 + 59 of 626 unshown frames;
 * the pacer's 481 were under `frame_pace`. The ledger names them all in one block.
 */
class B301FrameLedgerTest {
    private val panel = (1e9 / 59.94).toLong()

    private fun zero() = FrameLedger.Counts(0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)

    @Test
    fun nothingReceivedIsNothingUnaccounted() {
        assertEquals(0L, FrameLedger.unaccounted(zero()))
    }

    @Test
    fun theOnnReportOf1203AddsUpOnlyWithThePacersDrops() {
        // decoder: queued 5,033, overflow 83, stale 59, rendered 4,407, in flight 1 at the end;
        // frame_pace: in 4,891, released 4,409, dropped 481 (so 1 waiting; 2 released and not counted rendered)
        val withoutPacer = FrameLedger.Counts(5033, 83, 0, 0, 0, 1, 59, 0, 0, 0, 4407)
        assertEquals(483L, FrameLedger.unaccounted(withoutPacer))      // the report's "~480 not counted"
        val full = withoutPacer.copy(pacerDropped = 481, pacerWaiting = 1, releaseFailed = 2)
        assertEquals(-1L, FrameLedger.unaccounted(full))   // the old report's leftovers were not read at one instant
        assertTrue(Math.abs(FrameLedger.unaccounted(full)) <= 1)
    }

    @Test
    fun aPacedStreamWithBurstsAddsUpExactly() {
        // frames out of the codec in clumps (the onn's), into the pacer on the panel's beat; the ledger's sum exact
        val rnd = Random(301)
        val fp = FramePace<Int>(1, panel)
        var received = 0L; var overflow = 0L; var stale = 0L; var rendered = 0L
        var t = 0L; var id = 0
        repeat(3_000) {
            val come = when (rnd.nextInt(10)) { 0 -> 0; 1 -> 3; 2 -> 2; else -> 1 }
            repeat(come) {
                received += 1
                when (rnd.nextInt(100)) {
                    0 -> overflow += 1
                    1 -> stale += 1
                    else -> fp.offer(id++, t)
                }
            }
            t += panel
            val d = fp.onBeat(t)
            if (d.release != null) rendered += 1
        }
        val c = FrameLedger.Counts(
            received = received, queueOverflowDrops = overflow, queueRejected = 0, inputTooBig = 0,
            waitingBeforeCodec = 0, inCodec = 0, staleOutputDrops = stale,
            pacerDropped = fp.droppedTotal(), pacerWaiting = fp.waitingCount().toLong(), releaseFailed = 0,
            rendered = rendered
        )
        assertTrue("the pacer dropped some", c.pacerDropped > 0)
        assertEquals(0L, FrameLedger.unaccounted(c))
    }

    @Test
    fun theTermsAreInAFramesOrderWithUnaccountedLast() {
        val keys = FrameLedger.terms(zero()).keys.toList()
        assertEquals(
            listOf("schema", "received", "queue_overflow_drops", "queue_rejected", "input_too_big",
                "waiting_before_codec", "in_codec", "stale_output_drops", "pacer_dropped", "pacer_waiting",
                "release_failed", "rendered", "unaccounted"),
            keys
        )
    }

    @Test
    fun theDecoderCountsEveryPlaceAndTheReportCarriesTheLedger() {
        val dec = File("src/main/java/streaming/AvcLowLatencyDecoder.kt").readText()
        assertTrue(dec.contains("queueRejected.incrementAndGet()   // B301"))
        assertTrue(dec.contains("inputTooBig.incrementAndGet()   // B301"))
        assertTrue(dec.contains("releaseFailed.incrementAndGet()   // B301"))
        assertTrue(dec.contains("pacerDropped = fp?.droppedTotal() ?: 0L"))
        val act = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        // B321: the ledger summed over the stream's decoders
        assertTrue(act.contains("root.put(\"frame_ledger\", JSONObject(FrameLedger.terms(c)"))
    }
}
