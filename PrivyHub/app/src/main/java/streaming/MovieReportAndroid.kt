package com.safeiot.privyhub.streaming

import android.app.Activity
import android.os.Handler
import android.os.HandlerThread
import android.os.Process
import androidx.annotation.OptIn
import androidx.media3.common.PlaybackException
import androidx.media3.common.Player
import androidx.media3.common.util.UnstableApi
import androidx.media3.datasource.DataSource
import androidx.media3.datasource.DataSpec
import androidx.media3.datasource.HttpDataSource
import androidx.media3.datasource.TransferListener
import androidx.media3.exoplayer.ExoPlayer
import org.json.JSONObject

/**
 * B392 (queue DF): the player's side of [MovieReport]: one [Session] per movie (not live TV), its listeners on the
 * player and on the movie's HTTP reads, and a sender on its own thread (every 30 s and at the end). Nothing is sent to a
 * hub whose status does not say `diag.movie_report: 1` (read once, off the main thread, at the movie's start).
 */
@OptIn(UnstableApi::class)
object MovieReportAndroid {
    private val bg: Handler by lazy {
        Handler(HandlerThread("PrivyHub-MovieReport", Process.THREAD_PRIORITY_BACKGROUND).also { it.start() }.looper)
    }

    fun propertyOn(): Boolean = MovieReport.on(try {
        Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            .invoke(null, MovieReport.PROPERTY) as? String
    } catch (_: Throwable) { null })

    class Session(
        private val activity: Activity,
        url: String,
        private val host: () -> String,
        private val player: () -> ExoPlayer?,
        private val retryByApp: () -> Boolean,
    ) {
        val movie = MovieReport.movieHash(url)
        private val saidAtStart = connSaid()   // B421: the same words as the health beat and a game's report
        private val record = MovieReport.Record(System.currentTimeMillis(), saidAtStart?.startWord ?: "unknown",
                                                saidAtStart?.decidedBy.orEmpty(), saidAtStart?.why.orEmpty())
        @Volatile private var hubOn: Boolean? = null
        @Volatile private var hubAskedAt = -1L      // B410: the last read of the hub's word (a failed one is asked again)
        @Volatile private var ended = false
        @Volatile private var positionMs = 0L
        private var fallbackCursor = ConnFallback.chooser.changesSince(Int.MAX_VALUE).second
        @Volatile var userRetry = false
        // B434 (queue DP): the player's own stages to its first picture
        val start = MovieStart(record.startedAtMs)

        private fun connSaid(): ConnWord.Said? = try { ConnWord.now(activity, host()) } catch (_: Throwable) { null }

        private fun connWord(): String = connSaid()?.startWord ?: "unknown"

        /** B428 (queue DL): the bytes read so far, said on a moved movie's start beats. */
        fun bytesRead(): Long = record.bytesRead()

        /** The reads' listener, set on the movie's HTTP data source factory. */
        val transfers = object : TransferListener {
            override fun onTransferInitializing(source: DataSource, dataSpec: DataSpec, isNetwork: Boolean) {}
            override fun onTransferStart(source: DataSource, dataSpec: DataSpec, isNetwork: Boolean) {
                if (isNetwork) record.readOpened(System.currentTimeMillis(), dataSpec.position, dataSpec.length)
                if (isNetwork) start.open(System.currentTimeMillis(), dataSpec.position, false)   // B434
            }
            override fun onBytesTransferred(source: DataSource, dataSpec: DataSpec, isNetwork: Boolean, bytes: Int) {
                if (isNetwork) record.readBytes(System.currentTimeMillis(), bytes.toLong())
            }
            override fun onTransferEnd(source: DataSource, dataSpec: DataSpec, isNetwork: Boolean) {
                if (isNetwork) record.readClosed(System.currentTimeMillis())
            }
        }

        /** The player's listener (main thread): first picture, re-buffers, errors. */
        val listener = object : Player.Listener {
            override fun onRenderedFirstFrame() {
                record.firstPicture(System.currentTimeMillis())
                start.picture(System.currentTimeMillis())   // B434
            }
            override fun onTracksChanged(tracks: androidx.media3.common.Tracks) {
                if (!tracks.isEmpty) start.tracks(System.currentTimeMillis())   // B434: the index parsed
            }
            override fun onPlaybackStateChanged(state: Int) {
                val now = System.currentTimeMillis()
                positionMs = player()?.currentPosition ?: positionMs
                noteWaiting(player(), state)      // B399
                when (state) {
                    Player.STATE_BUFFERING -> record.buffering(now, positionMs)
                    Player.STATE_READY -> record.ready(now)
                    Player.STATE_ENDED -> end()
                }
            }
            override fun onPlayerError(error: PlaybackException) {
                val http = (error.cause as? HttpDataSource.InvalidResponseCodeException)?.responseCode
                val by = when { userRetry -> "user"; retryByApp() -> "app"; else -> "none" }
                userRetry = false
                record.error(System.currentTimeMillis(), MovieReport.causeOf(error.cause ?: error, http), error.errorCode,
                    by, connWord(), player()?.currentPosition ?: positionMs)
                bg.post { send(false) }      // an error's record at once: the last 30 s are on the hub if it dies
            }
        }

        /** B399: buffering, or ready with under 3 s ahead = waiting for data; idle or ended = not reading at all. Main
         *  thread (the player's own). */
        private fun noteWaiting(p: ExoPlayer?, state: Int) {
            when (state) {
                Player.STATE_BUFFERING -> record.playerState(true, -1L)
                Player.STATE_READY -> record.playerState(false, p?.totalBufferedDuration ?: -1L)
                else -> record.playerState(false, -1L)
            }
        }

        /** B434: the video decoder's making (the player's analytics; added beside [listener]). */
        val analytics = object : androidx.media3.exoplayer.analytics.AnalyticsListener {
            override fun onVideoDecoderInitialized(eventTime: androidx.media3.exoplayer.analytics.AnalyticsListener.EventTime,
                                                   decoderName: String, initializedTimestampMs: Long,
                                                   initializationDurationMs: Long) {
                start.decoderMade(System.currentTimeMillis(), initializationDurationMs)
            }
        }

        fun start() {
            MovieIndex.onHit = { pos -> start.open(System.currentTimeMillis(), pos, true) }   // B434
            DeviceHealthAndroid.noteScreen("movie")
            bg.post { askHub() }
            bg.postDelayed(tick, 1_000L)
        }

        private val tick: Runnable = object : Runnable {
            override fun run() {
                if (ended) return
                val now = System.currentTimeMillis()
                ConnFallbackAndroid.noteRead(record.readStalled(now))      // B395: a stalled read is its trouble too
                activity.runOnUiThread {
                    val p = player()
                    positionMs = p?.currentPosition ?: positionMs
                    if (p != null) noteWaiting(p, p.playbackState)      // B399: its buffer ahead, once a second
                }
                if (record.sendDue(now) && now - record.startedAtMs >= MovieReport.SEND_MS) send(false)
                bg.postDelayed(this, 1_000L)
            }
        }

        /** The movie's end (finished, stopped, or the player released): the last record. */
        fun end() {
            if (ended) return
            ended = true
            MovieIndex.onHit = null   // B434: this movie's stages end with it
            ConnFallbackAndroid.noteRead(false)
            DeviceHealthAndroid.noteScreen("menu")
            bg.post { send(true) }
        }

        private fun startJson(): JSONObject {
            val o = JSONObject()
            for ((k, v) in start.terms()) {
                if (v is List<*>) {
                    val a = org.json.JSONArray()
                    for (m in v) if (m is Map<*, *>) a.put(JSONObject().also { j -> m.forEach { (mk, mv) -> j.put(mk.toString(), mv) } })
                    o.put(k, a)
                } else o.put(k, v)
            }
            return o
        }

        /** The hub's word on movie reports (its own thread). B410: a read that failed leaves it unknown (null), asked
         *  again at the next send, so a movie started while the hub was slow to answer is reported like any other. */
        private fun askHub() {
            hubAskedAt = System.currentTimeMillis()
            hubOn = MovieReport.hubOnAfterRead(DeviceHealthAndroid.getJsonOrNull("http://${host()}:8765/status", activity))
        }

        private fun send(final: Boolean) {
            if (MovieReport.askHubAgain(hubOn, System.currentTimeMillis(), hubAskedAt, final)) askHub()   // B410
            if (hubOn != true) return
            val (changes, cursor) = ConnFallback.chooser.changesSince(fallbackCursor)
            fallbackCursor = cursor
            val body = record.body(System.currentTimeMillis(), positionMs, final, DeviceHealthAndroid.block(),
                ConnFallback.changesJson(changes))
            body.put("movie", movie)
            try { body.optJSONObject("record")?.put("start", startJson()) } catch (_: Throwable) {}   // B434
            body.put("device_class", BuildIdentity.deviceClassOf(activity.packageManager) ?: JSONObject.NULL)
            DeviceHealthAndroid.postOrFalse("http://${host()}:8765/diagnostics/movie-report", body, activity)
        }
    }
}
