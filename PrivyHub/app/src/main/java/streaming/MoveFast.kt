package com.safeiot.privyhub.streaming

/**
 * B424 (queue DK, under `debug.privyhub.move_fast`, on unless `0`): the TV box's own seconds on the first stream of its
 * app's life. While it sits on its menu as a target (another device's game playing), once per app process, its
 * video decoder is made, configured, started, stopped and released on a background thread: the codec's service and
 * component loaded and the decoder's classes ready before a Move to or a Switch here sends it a stream. Nothing is
 * held afterwards (a decoder held on the 1.9 GB box costs its buffers for a stream that may never come), and it is
 * skipped when the box reports less than [MIN_AVAIL_MB] available. What it saves, only the TV box can show.
 */
object MoveFast {
    const val PROPERTY = "debug.privyhub.move_fast"
    const val MIN_AVAIL_MB = 300L
    const val MIME = "video/avc"

    fun on(value: String?): Boolean = value?.trim() != "0"

    fun fromSystem(): Boolean = on(try {
        Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            .invoke(null, PROPERTY) as? String
    } catch (_: Throwable) {
        null
    })

    fun shouldPrewarm(on: Boolean, isTv: Boolean, gameElsewhere: Boolean, alreadyDone: Boolean,
                      availMb: Long?): Boolean =
        on && isTv && gameElsewhere && !alreadyDone && (availMb == null || availMb >= MIN_AVAIL_MB)

    /** The warm-up itself (Android only): ms taken, or -1 when it failed (nothing held either way). */
    fun prewarm(width: Int = 1280, height: Int = 720): Long {
        val t0 = System.nanoTime()
        var codec: android.media.MediaCodec? = null
        return try {
            val format = android.media.MediaFormat.createVideoFormat(MIME, width, height)
            codec = android.media.MediaCodec.createDecoderByType(MIME)
            codec.configure(format, null, null, 0)
            codec.start()
            codec.stop()
            (System.nanoTime() - t0) / 1_000_000
        } catch (_: Throwable) {
            -1L
        } finally {
            try { codec?.release() } catch (_: Throwable) {}
        }
    }
}
