package com.safeiot.privyhub.streaming

import org.json.JSONObject
import java.nio.ByteBuffer
import java.nio.ByteOrder

/**
 * B234: a press timed end to end, the client's half, behind the system property
 * `debug.privyhub.press_timing=1`. Absent (or anything but `1`) = today: no object, so every controller packet is
 * byte for byte today's (flags 0, the send time), nothing is read from the controller socket, no hook runs and the
 * session report has no `press_timing` key.
 *
 * The wire (the hub's half is companion/press_timing.py):
 * - the stamp, inside today's 36-byte PHI1 packet: flags = 0x8000 | the input sequence (15 bits, one more per batch
 *   of new input events between two sends), the u64 time field = the newest input event's monotonic time in us
 *   (Android's event time; uptimeMillis and System.nanoTime are the same CLOCK_MONOTONIC). A hub that does not
 *   know the stamp never read either field.
 * - the frame tag "PHF1", 56 bytes, hub -> the controller socket, sent only to a client that stamps.
 *
 * Measured per stamped press (a button or d-pad going down) on the client's clock alone: press -> shown (the event
 * time to the decoder's release of the first frame whose tag covers it). Split by stage with the hub's times and a
 * clock offset (NTP-style from the stamp going up and the tag coming down, assumed symmetric; the control echo's
 * round trip is recorded beside it as the bound): send wait, uplink, the hub's apply, apply -> capture,
 * capture -> forward (encode + send), downlink, receive -> shown.
 *
 * B261: on by default on both device classes ([MeasureDefault], [fromChoice]); the property `0` turns it off. A hub
 * without PRIVYHUB_PRESS_TIMING=1 (and every older hub) never reads the two fields and sends no tag.
 */
class PressTiming(private val clockUs: () -> Long = { System.nanoTime() / 1000L }) {
    companion object {
        const val PROPERTY = "debug.privyhub.press_timing"
        const val STAMP_BIT = 0x8000
        const val SEQ_MASK = 0x7FFF
        const val TAG_SIZE = 56
        const val CAPTURE_KNOWN = 0x1
        const val CAP = 4096

        fun parse(value: String?): Boolean = value?.trim() == "1"

        /** The property, read through reflection; a failed read is absent (off). */
        fun fromSystem(): PressTiming? =
            try {
                val get = Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
                if (parse(get.invoke(null, PROPERTY) as? String)) PressTiming() else null
            } catch (_: Throwable) {
                null
            }

        /** B261: on by default on both classes ([MeasureDefault]); `debug.privyhub.press_timing=0` off (null). */
        fun fromChoice(choice: MeasureDefault.Choice): PressTiming? = if (choice.on) PressTiming() else null

        data class Tag(val rtpTs: Long, val seq: Int, val flags: Int, val recvUs: Long, val applyUs: Long,
                       val capUs: Long, val fwdUs: Long, val sentUs: Long)

        fun decodeTag(data: ByteArray, length: Int = data.size): Tag? {
            if (length != TAG_SIZE) return null
            val b = ByteBuffer.wrap(data, 0, length).order(ByteOrder.LITTLE_ENDIAN)
            if (b.get() != 'P'.code.toByte() || b.get() != 'H'.code.toByte() || b.get() != 'F'.code.toByte() ||
                b.get() != '1'.code.toByte()) return null
            if (b.get().toInt() != 1) return null
            b.get(); b.getShort()
            val ts = b.getInt().toLong() and 0xFFFF_FFFFL
            val seq = b.getShort().toInt() and SEQ_MASK
            val flags = b.getShort().toInt() and 0xFFFF
            return Tag(ts, seq, flags, b.getLong(), b.getLong(), b.getLong(), b.getLong(), b.getLong())
        }

        private fun pct(v: List<Long>, q: Double): Long? {
            if (v.isEmpty()) return null
            val s = v.sorted()
            return s[((s.size - 1) * q).toInt()]
        }
    }

    // B249: handlerUs = when the app's handler saw the newest event (send_wait = dispatch + loop_wait)
    private data class Press(val evUs: Long, val press: Boolean, var sendUs: Long = 0L, val handlerUs: Long = 0L)

    private val lock = Any()
    private var seq = 0
    private var pendingEventUs = 0L
    private var pendingHandlerUs = 0L
    private var pendingPress = false
    private var pending = false
    private var lastStampFlags = 0
    private var lastStampTimeUs = 0L
    private val presses = LinkedHashMap<Int, Press>()
    private val rxToRtp = LinkedHashMap<Long, Long>()          // receive us (the decoder's pts) -> RTP timestamp
    private val shownByRtp = LinkedHashMap<Long, Long>()       // RTP timestamp -> shown us
    private val rxByRtp = LinkedHashMap<Long, Long>()          // RTP timestamp -> receive us
    private val tags = LinkedHashMap<Long, Tag>()
    private var lastCovered = -1
    @Volatile var controlRoundTripMs: Long? = null

    private val pressToShown = ArrayList<Long>()
    private val stages = LinkedHashMap<String, ArrayList<Long>>().apply {
        for (k in listOf("send_wait", "dispatch", "loop_wait", "uplink", "hub_apply", "apply_to_capture", "capture_to_forward", "apply_to_forward",
                         "downlink", "rx_to_shown", "offset")) put(k, ArrayList())
    }
    private var tagsSeen = 0L
    private var capturesKnown = 0L
    private var stampedPackets = 0L

    /** An input event (the handlers' lock); `press` = a button or d-pad newly down. */
    fun noteEvent(eventTimeMs: Long, press: Boolean) {
        synchronized(lock) {
            if (eventTimeMs * 1000L >= pendingEventUs) pendingHandlerUs = clockUs()   // B249: the newest event's handler time
            pendingEventUs = maxOf(pendingEventUs, eventTimeMs * 1000L)
            pendingPress = pendingPress || press
            pending = true
        }
    }

    /** Once per send loop: (flags, time) for every packet of this loop. A new sequence if input arrived since. */
    fun stamp(): Pair<Int, Long> {
        synchronized(lock) {
            if (pending) {
                seq = (seq + 1) and SEQ_MASK
                presses[seq] = Press(pendingEventUs, pendingPress, clockUs(), pendingHandlerUs)
                while (presses.size > CAP) presses.remove(presses.keys.first())
                lastStampFlags = STAMP_BIT or seq
                lastStampTimeUs = pendingEventUs
                pending = false
                pendingPress = false
            }
            if (lastStampFlags != 0) stampedPackets += 1
            return Pair(lastStampFlags, lastStampTimeUs)
        }
    }

    fun onTag(data: ByteArray, length: Int) {
        val tag = decodeTag(data, length) ?: return
        synchronized(lock) {
            tagsSeen += 1
            tags[tag.rtpTs] = tag
            while (tags.size > 512) tags.remove(tags.keys.first())
            shownByRtp[tag.rtpTs]?.let { resolve(tag.rtpTs, it) }
        }
    }

    /** The receiver: an access unit complete (its RTP timestamp, its receive time = the decoder's pts). */
    fun onAccessUnit(rtpTs: Long, rxUs: Long) {
        synchronized(lock) {
            rxToRtp[rxUs] = rtpTs
            rxByRtp[rtpTs] = rxUs
            while (rxToRtp.size > 512) rxToRtp.remove(rxToRtp.keys.first())
            while (rxByRtp.size > 512) rxByRtp.remove(rxByRtp.keys.first())
        }
    }

    /** The decoder: the frame with this pts released to the screen at shownUs. */
    fun onRendered(ptsUs: Long, shownUs: Long) {
        synchronized(lock) {
            val ts = rxToRtp.remove(ptsUs) ?: return
            shownByRtp[ts] = shownUs
            while (shownByRtp.size > 512) shownByRtp.remove(shownByRtp.keys.first())
            if (tags.containsKey(ts)) resolve(ts, shownUs)
        }
    }

    private fun add(list: ArrayList<Long>, v: Long) {
        if (list.size < CAP) list.add(v)
    }

    private fun resolve(ts: Long, shownUs: Long) {
        val tag = tags.remove(ts) ?: return
        shownByRtp.remove(ts)
        if (tag.flags and CAPTURE_KNOWN != 0) capturesKnown += 1
        // every stamped sequence this frame newly covers: (lastCovered, tag.seq]
        var s = if (lastCovered < 0) tag.seq else (lastCovered + 1) and SEQ_MASK
        var guard = 0
        while (guard++ < 256) {
            val p = presses[s]
            if (p != null && p.press) add(pressToShown, shownUs - p.evUs)
            if (s == tag.seq) break
            s = (s + 1) and SEQ_MASK
        }
        lastCovered = tag.seq
        val p = presses[tag.seq] ?: return
        val rxUs = rxByRtp[ts] ?: return
        // client = hub + off; a = recv - send = up - off; b = rx - fwd = down + off; off = (b - a) / 2
        val a = tag.recvUs - p.sendUs
        val b = rxUs - tag.fwdUs
        val off = (b - a) / 2
        add(stages.getValue("offset"), off)
        add(stages.getValue("send_wait"), p.sendUs - p.evUs)
        // B249: send_wait's two parts -- the event's own time to the handler (Android's input dispatch, and a
        // d-pad's motion batched to the next frame), and the handler to the send loop's next turn
        if (p.handlerUs > 0L) {
            add(stages.getValue("dispatch"), p.handlerUs - p.evUs)
            add(stages.getValue("loop_wait"), p.sendUs - p.handlerUs)
        }
        add(stages.getValue("uplink"), tag.recvUs + off - p.sendUs)
        if (tag.applyUs > 0) add(stages.getValue("hub_apply"), tag.applyUs - tag.recvUs)
        if (tag.flags and CAPTURE_KNOWN != 0 && tag.applyUs > 0) {
            add(stages.getValue("apply_to_capture"), tag.capUs - tag.applyUs)
            add(stages.getValue("capture_to_forward"), tag.fwdUs - tag.capUs)
        }
        if (tag.applyUs > 0) add(stages.getValue("apply_to_forward"), tag.fwdUs - tag.applyUs)
        add(stages.getValue("downlink"), rxUs - (tag.fwdUs + off))
        add(stages.getValue("rx_to_shown"), shownUs - rxUs)
    }

    // for the JVM tests (no org.json there)
    internal fun pressToShownUs(): List<Long> = synchronized(lock) { pressToShown.toList() }
    internal fun stageUs(name: String): List<Long> = synchronized(lock) { stages[name]?.toList() ?: emptyList() }
    internal fun tagsSeen(): Long = synchronized(lock) { tagsSeen }

    /** The session report's `press_timing` object (ms). */
    fun report(): JSONObject =
        synchronized(lock) {
            JSONObject().apply {
                put("schema", "privyhub_press_timing_v1")
                put("presses", pressToShown.size)
                put("stamped_packets", stampedPackets)
                put("tags", tagsSeen)
                put("tags_capture_known", capturesKnown)
                pct(pressToShown, 0.5)?.let { put("press_to_shown_p50_ms", it / 1000.0) }
                pct(pressToShown, 0.95)?.let { put("press_to_shown_p95_ms", it / 1000.0) }
                val med = JSONObject()
                for ((k, v) in stages) pct(v, 0.5)?.let { med.put(k, it / 1000.0) }
                put("stage_p50_ms", med)
                controlRoundTripMs?.let { put("control_round_trip_ms", it) }
                put("offset_note", "client = hub + offset; offset NTP-style from stamp up / tag down, +- half the round trip")
            }
        }
}
