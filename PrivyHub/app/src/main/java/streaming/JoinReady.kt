package com.safeiot.privyhub.streaming

/**
 * B433 (queue DP, under `debug.privyhub.join_first_picture`, on unless `0`): on a switch's or a move's join the device
 * says ready at its first clean picture. The game was running smoothly on another device a moment ago; the join's
 * clean-tick gate (B357 three, B363 two) asked for consecutive ticks with no dropped frame, an empty decoder queue and
 * a small output gap, and on the TV box's slower decoder those failed tick after tick for about 4 s after its picture
 * was already on screen (the sitting of 2026-12-08, 22:51:59Z: first video output 1,183 ms, ready about 5,200 ms).
 * "Clean" here is the gate's own wait list, all met: the host's metadata, the receiver, the decoder, a key frame
 * (not waiting for an IDR), the host's audio and controller up, and a frame rendered by this stream's decoder.
 * A fresh start and a link recovery keep their clean ticks. What only the TV box can show: the milliseconds.
 */
object JoinReady {
    const val PROPERTY = "debug.privyhub.join_first_picture"

    fun on(value: String?): Boolean = value?.trim() != "0"

    fun fromSystem(): Boolean = on(try {
        Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            .invoke(null, PROPERTY) as? String
    } catch (_: Throwable) {
        null
    })

    /**
     * Release now, without the clean ticks: the property on, a join's stream (not a fresh start), not a link
     * recovery, nothing on the gate's wait list, and this stream's decoder has rendered a frame.
     */
    fun releaseAtPicture(on: Boolean, join: Boolean, recovery: Boolean, waiting: Boolean, renderedFrames: Long): Boolean =
        on && join && !recovery && !waiting && renderedFrames > 0L
}
