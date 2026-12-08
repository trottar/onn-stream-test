package com.safeiot.privyhub.streaming

import android.net.Uri
import androidx.annotation.OptIn
import androidx.media3.common.C
import androidx.media3.common.util.UnstableApi
import androidx.media3.datasource.DataSource
import androidx.media3.datasource.DataSpec
import androidx.media3.datasource.TransferListener

/**
 * B428 (queue DL), part two: a movie file's index (the MP4's `moov`, at the file's far end: 8.3 MB on the movie of
 * record) is read once and kept on the device for that movie, under `debug.privyhub.movie_move` (0 = today's reads).
 *
 * Every start on record, on every device, read the file's head (about 1 MB, 0.1-0.6 s), then the whole index at the far
 * end (8.3 MB: 0.6-1.9 s; the TV box 1.35-1.57 s on its own connection), then the place. Kept here:
 * - **read once:** a read that starts at least [MIN_FAR_BYTES] into the file and runs to its end in at most
 *   [MAX_BYTES] is kept whole as it passes ([KeepingSource]); a later read inside it, for the same file (its path,
 *   whichever host or token), comes from memory;
 * - **read before:** while this device sits on its menu and another device plays a movie it could take (its line's
 *   SWITCH HERE), the app reads that movie's index ahead ([prefetch]): the head's first atoms say where the index
 *   begins ([indexPlace]), and the index is read and kept. No player, no decoder, nothing on screen.
 *
 * One movie is kept (the newest), in memory only: about 8 MB on a 1.9 GB box. The player still parses the index
 * itself (the TV box's 1.9-3.9 s after the read is that parse and what follows it: not taken out here).
 */
@OptIn(UnstableApi::class)
object MovieIndex {
    const val MAX_BYTES = 16L * 1024 * 1024
    const val MIN_FAR_BYTES = 64L * 1024 * 1024
    const val HEAD_BYTES = 64
    /** B434 (queue DP): the read ahead keeps this much before the index's place too. On 12-08 every player's read of
     *  the index (the tablet's, the phone's, the TV box's) began 760 bytes before the place the read ahead kept from,
     *  so each start opened one more read on the hub (the TV box: about 0.2 s) before the kept copy served the rest. */
    const val LEAD_BYTES = 64L * 1024

    class Entry(val key: String, val position: Long, val bytes: ByteArray) {
        val end: Long get() = position + bytes.size
    }

    @Volatile private var entry: Entry? = null
    /** B434: told of each read the kept index serves (its place), for the movie's report; null = nobody asks. */
    @Volatile var onHit: ((Long) -> Unit)? = null
    @Volatile var hits = 0; private set
    @Volatile var kept = 0; private set
    private val fetching = java.util.Collections.synchronizedSet(HashSet<String>())

    /** A file's key: its path alone (the host, a loopback or the hub, and any token's query left out). */
    fun key(uri: String): String {
        val afterScheme = uri.substringAfter("://", uri)
        val path = if (uri.contains("://")) "/" + afterScheme.substringAfter('/', "") else afterScheme
        return path.substringBefore('?').substringBefore('#')
    }

    /** Kept: a read far into the file whose length (to the file's end) is known and small. */
    fun keeps(position: Long, length: Long): Boolean = position >= MIN_FAR_BYTES && length in 1L..MAX_BYTES

    fun put(key: String, position: Long, bytes: ByteArray) {
        entry = Entry(key, position, bytes)
        kept++
    }

    fun has(key: String): Boolean = entry?.key == key

    /** The kept bytes for a read of [key] from [position] to the file's end (or [length] bytes), else null. */
    fun find(key: String, position: Long, length: Long): Entry? {
        val e = entry ?: return null
        if (e.key != key || position < e.position || position >= e.end) return null
        if (length != C.LENGTH_UNSET.toLong() && position + length > e.end) return null
        return e
    }

    fun clear() { entry = null; hits = 0; kept = 0; fetching.clear() }

    /**
     * Where the index begins, from the file's first atoms: `ftyp`, then any small atoms, then a large `mdat` (the
     * movie's samples) — the index follows it. Null when the head does not say so (an index at the front, a
     * fragmented file, a short head): nothing is read ahead.
     */
    fun indexPlace(head: ByteArray, fileLength: Long): Long? {
        var at = 0L
        while (at + 8 <= head.size) {
            val i = at.toInt()
            var size = u32(head, i)
            val type = String(head, i + 4, 4, Charsets.US_ASCII)
            if (size == 1L) {
                if (i + 16 > head.size) return null
                size = u64(head, i + 8)
            } else if (size == 0L) return null       // runs to the file's end: no index after it
            if (size < 8) return null
            if (type == "moov") return null          // the index at the front: nothing to read ahead
            if (type == "mdat") {
                val place = at + size
                val rest = fileLength - place
                return if (place >= MIN_FAR_BYTES && rest in 8L..MAX_BYTES) place else null
            }
            at += size
        }
        return null
    }

    /** B434: where the read ahead keeps from: [LEAD_BYTES] before the index's place, never nearer the front than
     *  [MIN_FAR_BYTES]. */
    fun keepFrom(place: Long): Long = maxOf(MIN_FAR_BYTES, place - LEAD_BYTES)

    private fun u32(b: ByteArray, i: Int): Long =
        ((b[i].toLong() and 0xff) shl 24) or ((b[i + 1].toLong() and 0xff) shl 16) or
            ((b[i + 2].toLong() and 0xff) shl 8) or (b[i + 3].toLong() and 0xff)

    private fun u64(b: ByteArray, i: Int): Long = (u32(b, i) shl 32) or u32(b, i + 4)

    /** The file's length from a ranged answer's `Content-Range: bytes 0-63/<length>`; -1 unknown. */
    fun lengthFrom(contentRange: String?): Long =
        contentRange?.substringAfterLast('/', "")?.trim()?.toLongOrNull() ?: -1L

    /**
     * Read the movie at [url] ahead: its head's atoms, then its index, kept. Off the caller's thread (its own), once
     * per file at a time; a failure leaves nothing kept and nothing said (the start then reads as today).
     */
    fun prefetch(url: String, sources: DataSource.Factory) {
        val k = key(url)
        if (k.isEmpty() || has(k) || !fetching.add(k)) return
        Thread(Runnable {
            try {
                val uri = Uri.parse(url)
                val head = ByteArray(HEAD_BYTES)
                var length = -1L
                var got = 0
                sources.createDataSource().let { s ->
                    try {
                        s.open(DataSpec.Builder().setUri(uri).setPosition(0).setLength(HEAD_BYTES.toLong()).build())
                        length = lengthFrom(s.responseHeaders.entries
                            .firstOrNull { it.key.equals("Content-Range", ignoreCase = true) }?.value?.firstOrNull())
                        while (got < HEAD_BYTES) {
                            val n = s.read(head, got, HEAD_BYTES - got)
                            if (n == C.RESULT_END_OF_INPUT) break
                            got += n
                        }
                    } finally { s.close() }
                }
                val place = (indexPlace(head.copyOf(got), length) ?: return@Runnable).let { keepFrom(it) }
                val want = (length - place).toInt()
                val buf = ByteArray(want)
                var have = 0
                sources.createDataSource().let { s ->
                    try {
                        s.open(DataSpec.Builder().setUri(uri).setPosition(place).build())
                        while (have < want) {
                            val n = s.read(buf, have, want - have)
                            if (n == C.RESULT_END_OF_INPUT) break
                            have += n
                        }
                    } finally { s.close() }
                }
                if (have == want) put(k, place, buf)
            } catch (_: Throwable) {
                // nothing kept: the start reads the index itself, as today
            } finally {
                fetching.remove(k)
            }
        }, "movie-index").apply { isDaemon = true; priority = Thread.MIN_PRIORITY }.start()
    }

    /** The movie's reads, with the index kept as it passes and served from memory when kept. */
    class Factory(private val upstream: DataSource.Factory) : DataSource.Factory {
        override fun createDataSource(): DataSource = KeepingSource(upstream.createDataSource())
    }

    class KeepingSource(private val upstream: DataSource) : DataSource {
        private var mem: Entry? = null
        private var memAt = 0L
        private var memLeft = 0L
        private var memUri: Uri? = null
        private var tee: java.io.ByteArrayOutputStream? = null
        private var teeKey = ""
        private var teeAt = 0L
        private var teeWant = 0L

        override fun addTransferListener(transferListener: TransferListener) = upstream.addTransferListener(transferListener)

        override fun open(dataSpec: DataSpec): Long {
            val k = key(dataSpec.uri.toString())
            val hit = find(k, dataSpec.position, dataSpec.length)
            if (hit != null) {
                mem = hit
                memAt = dataSpec.position
                memLeft = if (dataSpec.length != C.LENGTH_UNSET.toLong()) dataSpec.length else hit.end - dataSpec.position
                memUri = dataSpec.uri
                hits++
                try { onHit?.invoke(dataSpec.position) } catch (_: Throwable) {}   // B434
                return memLeft
            }
            val n = upstream.open(dataSpec)
            if (dataSpec.length == C.LENGTH_UNSET.toLong() && keeps(dataSpec.position, n) && !has(k)) {
                tee = java.io.ByteArrayOutputStream(n.toInt())
                teeKey = k
                teeAt = dataSpec.position
                teeWant = n
            }
            return n
        }

        override fun read(buffer: ByteArray, offset: Int, length: Int): Int {
            mem?.let { e ->
                if (memLeft <= 0L) return C.RESULT_END_OF_INPUT
                val n = minOf(length.toLong(), memLeft).toInt()
                System.arraycopy(e.bytes, (memAt - e.position).toInt(), buffer, offset, n)
                memAt += n
                memLeft -= n
                return n
            }
            val n = upstream.read(buffer, offset, length)
            val t = tee
            if (t != null && n > 0) {
                t.write(buffer, offset, n)
                if (t.size().toLong() == teeWant) { put(teeKey, teeAt, t.toByteArray()); tee = null }
            }
            return n
        }

        override fun getUri(): Uri? = if (mem != null) memUri else upstream.uri

        override fun getResponseHeaders(): Map<String, List<String>> =
            if (mem != null) emptyMap() else upstream.responseHeaders

        override fun close() {
            tee = null
            if (mem != null) { mem = null; memUri = null; return }
            upstream.close()
        }
    }
}
