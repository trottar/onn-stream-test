package com.safeiot.privyhub.streaming

/**
 * B434 (queue DP, in the movie's report under `debug.privyhub.movie_report`): the player's own stages from the movie's
 * start to its first picture, so the next read can say where a slow start's seconds go. On 12-08 the TV box's start
 * took 6.6 s to its picture with 4.3 s of no read between the file's head and its next read; the hub's rows could not
 * say what the box was doing (its kept index was used: only 760 bytes of the index's place came from the hub, and a
 * read from memory is not one the report saw). Each stage is ms after the report's start; -1 = not reached.
 *
 * - `opens`: each read the player opened before its picture (at most [MAX_OPENS]): when, where in the file (`head`
 *   under 1 MB, `far` from [MovieIndex.MIN_FAR_BYTES], `mid` between), and whether the kept index served it (`mem`);
 * - `tracks_ms`: the file's index parsed (the player knows its tracks);
 * - `decoder_ms` / `decoder_init_ms`: the video decoder made, and the player's own measure of its making;
 * - `picture_ms`: the first picture.
 * Numbers and short words only: never a place's bytes beyond its class, never a name.
 */
class MovieStart(private val startedAtMs: Long) {
    companion object {
        const val MAX_OPENS = 12
        const val HEAD_BELOW = 1L * 1024 * 1024

        fun kindOf(position: Long): String = when {
            position < HEAD_BELOW -> "head"
            position >= MovieIndex.MIN_FAR_BYTES -> "far"
            else -> "mid"
        }
    }

    data class Open(val ms: Long, val kind: String, val mem: Boolean)

    private val opens = ArrayList<Open>()
    private var tracksMs = -1L
    private var decoderMs = -1L
    private var decoderInitMs = -1L
    private var pictureMs = -1L

    private fun at(nowMs: Long) = (nowMs - startedAtMs).coerceAtLeast(0L)

    @Synchronized fun open(nowMs: Long, position: Long, fromMemory: Boolean) {
        if (pictureMs >= 0L || opens.size >= MAX_OPENS) return
        opens.add(Open(at(nowMs), kindOf(position), fromMemory))
    }

    @Synchronized fun tracks(nowMs: Long) { if (tracksMs < 0L) tracksMs = at(nowMs) }

    @Synchronized fun decoderMade(nowMs: Long, initMs: Long) {
        if (decoderMs >= 0L) return
        decoderMs = at(nowMs); decoderInitMs = initMs
    }

    @Synchronized fun picture(nowMs: Long) { if (pictureMs < 0L) pictureMs = at(nowMs) }

    @Synchronized fun opensList(): List<Open> = opens.toList()

    /** The block's terms, in order (the JSON is built by the caller). */
    @Synchronized fun terms(): List<Pair<String, Any>> = listOf(
        "opens" to opens.map { linkedMapOf<String, Any>("ms" to it.ms, "kind" to it.kind, "mem" to it.mem) },
        "tracks_ms" to tracksMs, "decoder_ms" to decoderMs, "decoder_init_ms" to decoderInitMs, "picture_ms" to pictureMs,
    )
}
