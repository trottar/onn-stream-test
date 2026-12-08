package com.safeiot.privyhub.streaming

import org.json.JSONArray
import org.json.JSONObject
import java.security.MessageDigest

/**
 * B392 (queue DF): a movie's own record, kept while it plays and sent every [SEND_MS] and at its end, so a movie that
 * dies leaves its last 30 s on the hub (`POST /diagnostics/movie-report` → `logs/movie_sessions.jsonl`, only to a hub
 * whose status says `diag.movie_report: 1`). `debug.privyhub.movie_report=0` = today's app.
 *
 * - its start: the press to the first picture; which connection carried it;
 * - every stall or re-buffer: when, how long, at which position;
 * - every player error and retry: the cause as the player gives it ([causeOf]: a read that timed out, a reset, a
 *   refused connection, an HTTP code), whether the retry was the app's own or the user's press, and the connection's
 *   state then;
 * - the reads: a reopen a little behind what was already read (the player's retry after a stalled read), a read with no
 *   byte for [READ_GAP_MS] or more while the player waited for data (B399: not while its buffer is full), a bounded read that took [SLOW_READ_MS] or more (12-06: a 5-MB tail read of 17 s);
 * - at each send: the position, the bytes read, and the health block (B391).
 *
 * A movie is named only by [movieHash] (the hub's own range-row hash of the media path); never its name or path.
 * Pure, thread-safe, on the caller's clock (epoch ms); the player's listeners call it from their own threads.
 */
object MovieReport {
    const val PROPERTY = "debug.privyhub.movie_report"
    const val SEND_MS = 30_000L
    const val READ_GAP_MS = 2_000L
    const val SLOW_READ_MS = 5_000L
    const val LIST_MAX = 40
    /** B399 (queue DG): the player is "waiting for data" while it buffers or has less than this ahead. Only then is a
     *  read with no byte trouble: a player with 15-30 s buffered simply stops reading (12-06: 15-36 s gaps, healthy). */
    const val WAITING_AHEAD_MS = 3_000L

    /** B399: waiting for data — buffering, or a known buffer ahead under [WAITING_AHEAD_MS] (-1 = not known). */
    fun waitingForData(buffering: Boolean, bufferedAheadMs: Long): Boolean =
        buffering || (bufferedAheadMs in 0L until WAITING_AHEAD_MS)

    fun on(value: String?): Boolean = value?.trim() != "0"

    /** B410 (queue DH): the hub's word on movie reports from a read of its status: null when the read failed (no
     *  answer in its time: the proof's two RESUMEs started while the hub's status took 5 s, so their whole movies were
     *  taken as "off" and never reported). A failed read is asked again ([askHubAgain]), never "off" for the movie. */
    fun hubOnAfterRead(statusJson: JSONObject?): Boolean? =
        hubWord(statusJson != null, statusJson != null && DeviceHealth.hubSays(statusJson, "movie_report"))

    /** B410: the rule of [hubOnAfterRead]: a read that failed is not known (null); a read that answered, what it said. */
    fun hubWord(readAnswered: Boolean, says: Boolean): Boolean? = if (readAnswered) says else null

    /** B410: ask the hub again while its word is not known: at most once per [SEND_MS], and always for the [final]
     *  record (a movie moved on after 25 s is reported too). */
    fun askHubAgain(hubOn: Boolean?, nowMs: Long, lastAskMs: Long, final: Boolean = false): Boolean =
        hubOn == null && (final || lastAskMs < 0L || nowMs - lastAskMs >= SEND_MS)

    /** B414 (queue DH): a reopen behind before the first picture with no error yet is the start's own (the player
     *  reading the file's index at its end and coming back), marked `own: start`; any other is trouble as before. */
    fun reopenIsTheStarts(firstPictureMs: Long, errors: Int): Boolean = firstPictureMs < 0L && errors == 0

    /** The hub's range-row id for a media URL: 12 hex of sha256("privyhub-vod:" + the URL's decoded path), the query
     *  (the media token) dropped first — the same as `vod_log.opaque_id`. */
    fun movieHash(url: String): String {
        val noScheme = url.substringAfter("://", url)
        val path = "/" + noScheme.substringAfter('/', "").substringBefore('?').substringBefore('#')
        val decoded = try { java.net.URLDecoder.decode(path.replace("+", "%2B"), "UTF-8") } catch (_: Exception) { path }
        val d = MessageDigest.getInstance("SHA-256").digest(("privyhub-vod:$decoded").toByteArray(Charsets.UTF_8))
        return d.joinToString("") { "%02x".format(it) }.substring(0, 12)
    }

    /** The cause in the report's words, from the error the player gives (the exception chain) and its HTTP code. */
    fun causeOf(t: Throwable?, httpCode: Int? = null): String {
        if (httpCode != null && httpCode > 0) return "http_$httpCode"
        var e = t
        var depth = 0
        while (e != null && depth < 8) {
            val n = e.javaClass.simpleName
            val m = (e.message ?: "").lowercase()
            when {
                n == "SocketTimeoutException" || m.contains("timed out") || m.contains("timeout") -> return "read_timeout"
                n == "ConnectException" || m.contains("refused") -> return "refused"
                m.contains("reset") || m.contains("broken pipe") || n == "SocketException" -> return "reset"
                n == "InvalidResponseCodeException" -> {
                    val code = try { e.javaClass.getField("responseCode").getInt(e) } catch (_: Throwable) { -1 }
                    if (code > 0) return "http_$code"
                }
                n == "UnknownHostException" -> return "no_host"
            }
            e = e.cause; depth++
        }
        return "other"
    }

    class Record(val startedAtMs: Long, val conn: String, val connBy: String = "", val connWhy: String = "") {
        private var firstPictureMs = -1L
        // plain maps (the JSON is built only at a send: the rules stay testable off the device)
        private val stalls = ArrayList<Map<String, Any>>()
        private var stallStart = -1L
        private var stallPos = -1L
        private val errors = ArrayList<Map<String, Any>>()
        private val reads = ArrayList<Map<String, Any>>()
        private var bytes = 0L
        private var readEnd = -1L              // the furthest byte delivered so far (to tell a reopen behind it)
        private var openAt = -1L
        private var openPos = 0L
        private var openLen = -1L
        private var openBytes = 0L
        private var lastByteAt = -1L
        private var gapNoted = false
        // B399: the player's own word on waiting for data (true until it says otherwise: a start waits for its data),
        // and whether it waited at any time since the last byte (a gap counts only then).
        private var waiting = true
        private var waitedSinceByte = true
        private var seq = 0
        private var dropped = 0
        var lastSentAt = -1L; private set

        private fun add(list: ArrayList<Map<String, Any>>, o: Map<String, Any>) {
            list.add(o); if (list.size > LIST_MAX) { list.removeAt(0); dropped++ }
        }

        /** B399: the player's state now (its listener and the sender's tick): buffering, and its buffer ahead in ms. */
        @Synchronized fun playerState(buffering: Boolean, bufferedAheadMs: Long) {
            waiting = waitingForData(buffering, bufferedAheadMs)
            if (waiting) waitedSinceByte = true
        }

        @Synchronized fun waiting(): Boolean = waiting

        @Synchronized fun firstPicture(nowMs: Long) { if (firstPictureMs < 0L) firstPictureMs = nowMs - startedAtMs }
        @Synchronized fun firstPictureMs(): Long = firstPictureMs
        @Synchronized fun stallList(): List<Map<String, Any>> = stalls.toList()
        @Synchronized fun errorList(): List<Map<String, Any>> = errors.toList()
        @Synchronized fun readList(): List<Map<String, Any>> = reads.toList()
        @Synchronized fun bytesRead(): Long = bytes

        /** The player went to buffering after it had played (a re-buffer), at [posMs]. */
        @Synchronized fun buffering(nowMs: Long, posMs: Long) {
            if (firstPictureMs < 0L || stallStart >= 0L) return
            stallStart = nowMs; stallPos = posMs
        }

        @Synchronized fun ready(nowMs: Long) {
            if (stallStart < 0L) return
            add(stalls, linkedMapOf("at_ms" to stallStart, "ms" to nowMs - stallStart, "pos_ms" to stallPos))
            stallStart = -1L
        }

        /** A player error: [retryBy] "app" (the app retries by itself), "user" (Retry pressed) or "none"; [connNow] the
         *  connection's state at that moment (a token). */
        @Synchronized fun error(nowMs: Long, cause: String, code: Int, retryBy: String, connNow: String, posMs: Long) {
            add(errors, linkedMapOf("at_ms" to nowMs, "cause" to (DeviceHealth.token(cause) ?: "other"), "code" to code,
                "retry_by" to (DeviceHealth.token(retryBy) ?: "none"), "conn" to (DeviceHealth.token(connNow) ?: "unknown"),
                "pos_ms" to posMs))
        }

        /** A read (one HTTP transfer) opened at byte [position], [length] -1 when open-ended. */
        @Synchronized fun readOpened(nowMs: Long, position: Long, length: Long) {
            if (readEnd >= 0L && position < readEnd) {
                val row = linkedMapOf<String, Any>("at_ms" to nowMs, "kind" to "reopen_behind", "behind_bytes" to readEnd - position)
                if (reopenIsTheStarts(firstPictureMs, errors.size)) row["own"] = "start"   // B414
                add(reads, row)
            }
            openAt = nowMs; openPos = position; openLen = length; openBytes = 0L; lastByteAt = nowMs; gapNoted = false
            waitedSinceByte = waiting
        }

        @Synchronized fun readBytes(nowMs: Long, n: Long) {
            if (openAt < 0L) return
            if (lastByteAt >= 0L && nowMs - lastByteAt >= READ_GAP_MS && !gapNoted && waitedSinceByte) {   // B399
                add(reads, linkedMapOf("at_ms" to lastByteAt, "kind" to "read_gap", "ms" to nowMs - lastByteAt))
            }
            gapNoted = false
            waitedSinceByte = waiting
            openBytes += n; bytes += n; lastByteAt = nowMs
            readEnd = maxOf(readEnd, openPos + openBytes)
        }

        /** A read still open with no byte for [READ_GAP_MS] (looked at by the sender's tick): true = stalled now.
         *  B399: only while the player is waiting for data; a full buffer's pause in reading is not a stall. */
        @Synchronized fun readStalled(nowMs: Long): Boolean =
            waiting && openAt >= 0L && lastByteAt >= 0L && nowMs - lastByteAt >= READ_GAP_MS

        @Synchronized fun readClosed(nowMs: Long) {
            if (openAt < 0L) return
            if (openLen > 0L && nowMs - openAt >= SLOW_READ_MS) {
                add(reads, linkedMapOf("at_ms" to openAt, "kind" to "slow_read", "ms" to nowMs - openAt, "bytes" to openBytes))
            }
            openAt = -1L
        }

        private fun arr(list: List<Map<String, Any>>): JSONArray {
            val a = JSONArray()
            for (m in list) { val o = JSONObject(); for ((k, v) in m) o.put(k, v); a.put(o) }
            return a
        }

        /** The body to send: [final] at the movie's end. [health] the B391 block (null when off). */
        @Synchronized fun body(nowMs: Long, positionMs: Long, final: Boolean, health: JSONObject?, fallback: JSONArray?): JSONObject {
            lastSentAt = nowMs
            val r = JSONObject()
            r.put("started_at_ms", startedAtMs); r.put("first_picture_ms", firstPictureMs); r.put("conn_at_start", conn)
            if (connBy.isNotEmpty()) r.put("conn_decided_by", connBy)   // B421: who decided, and why (ConnWord)
            if (connWhy.isNotEmpty()) r.put("conn_why", connWhy)
            r.put("position_ms", positionMs); r.put("bytes_read", bytes)
            r.put("stalls", arr(stalls)); r.put("errors", arr(errors)); r.put("reads", arr(reads))
            if (stallStart >= 0L) r.put("stall_open_ms", nowMs - stallStart)
            r.put("dropped", dropped)
            if (fallback != null) r.put("fallback_changes", fallback)
            if (health != null) r.put("health", health)
            return JSONObject().put("seq", seq++).put("final", final).put("record", r)
        }

        @Synchronized fun sendDue(nowMs: Long): Boolean = lastSentAt < 0L || nowMs - lastSentAt >= SEND_MS
    }
}
