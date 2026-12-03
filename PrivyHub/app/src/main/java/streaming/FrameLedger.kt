package com.safeiot.privyhub.streaming

/**
 * B301 (queue CN): every frame between received and shown, named, so the report adds up.
 *
 * The onn's 12-03 report showed 4,407 of 5,033 frames and named only 83 + 59 of the rest under `decoder`; the other
 * ~480 were the pacer's catch-up drops, reported under `frame_pace` and never summed with the decoder's. The ledger
 * puts every place a frame can end in one block, in the order a frame passes them:
 *
 *   received = queue_overflow_drops + queue_rejected + input_too_big + waiting_before_codec + in_codec
 *            + stale_output_drops + pacer_dropped + pacer_waiting + release_failed + rendered + unaccounted
 *
 * `unaccounted` is what is left; 0 when every counter holds. A decoder rebuilt mid-stream (the surface's reattach)
 * starts its own counts; B321: the report's ledger sums the stream's decoders ([across]).
 *
 * Plain numbers only (the JVM tests have no org.json); the activity copies [terms] into the report.
 */
object FrameLedger {
    const val SCHEMA = "privyhub_frame_ledger_v1"

    data class Counts(
        /** Frames handed to the decoder's queue (accepted + rejected). */
        val received: Long,
        /** Taken out of a full queue to make room (the decoder's `queue_overflow_drops`). */
        val queueOverflowDrops: Long,
        /** Refused by a full queue even after one was taken out. */
        val queueRejected: Long,
        /** Larger than the codec's input buffer; fed as an empty buffer. */
        val inputTooBig: Long,
        /** In the queue, or held by the feed loop, when the report was taken. */
        val waitingBeforeCodec: Long,
        /** Fed to the codec and not yet out of it (at the end: frames the codec held or swallowed). */
        val inCodec: Long,
        /** Out of the codec too late to show (the decoder's `stale_output_drops`). */
        val staleOutputDrops: Long,
        /** Dropped by the pacer to catch up (`frame_pace.dropped_to_catch_up`); 0 with the pacer off. */
        val pacerDropped: Long,
        /** Waiting in the pacer for a refresh when the report was taken; 0 with the pacer off. */
        val pacerWaiting: Long,
        /** Released by the pacer but the codec's release threw (not shown). */
        val releaseFailed: Long,
        /** Shown (the decoder's `rendered_frames`). */
        val rendered: Long
    )

    fun unaccounted(c: Counts): Long =
        c.received - (c.queueOverflowDrops + c.queueRejected + c.inputTooBig + c.waitingBeforeCodec + c.inCodec +
            c.staleOutputDrops + c.pacerDropped + c.pacerWaiting + c.releaseFailed + c.rendered)

    /** B321 (queue CQ): a closed decoder's own terms (the pacer is the stream's, counted once from the newest). */
    fun decoderOnly(c: Counts): Counts = c.copy(pacerDropped = 0L, pacerWaiting = 0L)

    fun add(a: Counts?, b: Counts): Counts = if (a == null) b else Counts(
        a.received + b.received, a.queueOverflowDrops + b.queueOverflowDrops, a.queueRejected + b.queueRejected,
        a.inputTooBig + b.inputTooBig, a.waitingBeforeCodec + b.waitingBeforeCodec, a.inCodec + b.inCodec,
        a.staleOutputDrops + b.staleOutputDrops, a.pacerDropped + b.pacerDropped, a.pacerWaiting + b.pacerWaiting,
        a.releaseFailed + b.releaseFailed, a.rendered + b.rendered
    )

    /**
     * B321: the stream's ledger over all its decoders (12-03: Home and back rebuilt the decoder and the ledger read
     * `unaccounted` -778: the pacer's stream-wide count against the last decoder's). [closed] = the closed decoders'
     * [decoderOnly] terms summed (a frame waiting or in the codec at a close stays under those terms); [current] the
     * live decoder's, or null; the pacer's terms from [current], else [lastPacer] (the newest closed decoder's).
     */
    fun across(closed: Counts?, current: Counts?, lastPacer: Pair<Long, Long>): Counts? {
        if (closed == null && current == null) return null
        val pacer = current?.let { it.pacerDropped to it.pacerWaiting } ?: lastPacer
        val sum = if (current == null) closed!! else add(closed, decoderOnly(current))
        return sum.copy(pacerDropped = pacer.first, pacerWaiting = pacer.second)
    }

    /** The report's `frame_ledger` keys, in a frame's order; `unaccounted` last. */
    fun terms(c: Counts): LinkedHashMap<String, Any> =
        linkedMapOf(
            "schema" to SCHEMA,
            "received" to c.received,
            "queue_overflow_drops" to c.queueOverflowDrops,
            "queue_rejected" to c.queueRejected,
            "input_too_big" to c.inputTooBig,
            "waiting_before_codec" to c.waitingBeforeCodec,
            "in_codec" to c.inCodec,
            "stale_output_drops" to c.staleOutputDrops,
            "pacer_dropped" to c.pacerDropped,
            "pacer_waiting" to c.pacerWaiting,
            "release_failed" to c.releaseFailed,
            "rendered" to c.rendered,
            "unaccounted" to unaccounted(c)
        )
}
