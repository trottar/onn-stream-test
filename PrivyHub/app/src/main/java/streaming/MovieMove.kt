package com.safeiot.privyhub.streaming

import org.json.JSONObject

/**
 * B394 (queue DF), the app's half: a movie moves between devices like a game — Play on <name>, Move to <name>, Switch
 * here — in the same words. `debug.privyhub.movie_move=0` = today's app; on a hub whose status does not carry
 * `cast.movie` (its line off) nothing here is visible or sent (the poll does not say `mm=1`, no beat, no button).
 *
 * Pure rules (the hub's answers read, the place, the stages, the words), on the caller's clock; the Android part is
 * MainActivity's `movieMove…` block.
 */
object MovieMove {
    const val PROPERTY = "debug.privyhub.movie_move"
    /** The playing movie's light call (the hub's `beat_s`, else this). */
    const val BEAT_MS = 2_000L
    /** The budget from the press to the movie playing on the second device (written down per stage, not enforced). */
    const val BUDGET_MS = 3_000L
    /** The second device starts this much before the first's place (the hub already took its own lead off: this is
     *  only for a place the app works out itself, a give-back's RESUME). B409 (queue DH): the second device's lead of
     *  one second is the hub's alone (`movie_move.LEAD_MS`): a pickup's `pos_ms` ([pickupFrom] through [openAt]) and a
     *  Switch here's answer (MainActivity's `movieMoveSwitchHere`) are opened as they come, never led twice; a RESUME
     *  takes the hub's place as it comes too ([resumeAt]). */
    const val LEAD_MS = 500L

    fun on(value: String?): Boolean = value?.trim() != "0"

    /** The property, read once by the caller (off the JVM tests: unreadable = on). */
    fun fromSystem(): Boolean = on(try {
        Class.forName("android.os.SystemProperties").getMethod("get", String::class.java).invoke(null, PROPERTY) as? String
    } catch (_: Throwable) { null })

    /** Offered: the property on and the hub's status carries `cast.movie` (its line on). */
    fun offered(propertyOn: Boolean, castField: JSONObject?): Boolean = propertyOn && castField?.has("movie") == true

    fun beatMs(castField: JSONObject?): Long =
        castField?.optJSONObject("movie")?.optDouble("beat_s", 0.0)?.takeIf { it > 0.0 }?.let { (it * 1000).toLong() }
            ?: BEAT_MS

    /** The poll says `mm=1` only when offered (an older hub is never sent anything new). */
    fun pollSuffix(offered: Boolean): String = if (offered) "&mm=1" else ""

    fun enc(s: String): String = java.net.URLEncoder.encode(s, "UTF-8")

    /** B398: a movie call. The path names the action only; its fields (the source, the hash, the place) go in a
     *  form body, so the hub's access row never carries anything that names a movie. */
    data class Call(val path: String, val form: String)

    fun beatCall(src: String, movie: String, posMs: Long, state: String, start: Start? = null): Call =
        Call(BEAT_PATH, "src=${enc(src)}&movie=${enc(movie)}&pos=${posMs.coerceAtLeast(0L)}&state=${enc(state)}" +
            (start?.let { "&req=${enc(it.request)}&start=${enc(it.word)}&read=${it.read}" } ?: ""))

    /**
     * B428 (queue DL): what a second device says on its beat while a moved movie starts there — the request, its word
     * (opened: the player made, nothing read; reading: the file's head and index being read; buffering: the index
     * known, the place being read for the first frame; picture; failed) and the bytes read so far. The hub gives the
     * movie back only when these stop coming (or say failed), never while they come, up to its ceiling.
     */
    data class Start(val request: String, val word: String, val read: Long)

    fun startWord(picture: Boolean, failed: Boolean, indexKnown: Boolean, bytesRead: Long): String = when {
        failed -> "failed"
        picture -> "picture"
        indexKnown -> "buffering"
        bytesRead > 0L -> "reading"
        else -> "opened"
    }

    /** B428: how long a moved movie's start may wait on its player (beyond the hub's ceiling of 16 s). */
    const val AWAIT_MS = 20_000L

    /** B428: a request still waiting answers only for the start it was made for: the same source, made by
     *  movieMoveStartAt within [AWAIT_MS] (a movie opened later by hand never answers a stale request). */
    fun awaitingHolds(awaitSrc: String, awaitAtMs: Long, src: String, nowMs: Long): Boolean =
        awaitSrc.isNotEmpty() && awaitSrc == src && nowMs - awaitAtMs in 0L..AWAIT_MS

    /** B428: the hub's answer to a started call or a beat, when it had already given the movie back: the words this
     *  device stops itself with ("Given back to <the first device>"); null = play on. */
    fun givenBackFrom(reply: JSONObject?): String? {
        if (reply == null) return null
        val n = reply.optJSONObject("notice")
        return givenBack(reply.optBoolean("given_back", false), n?.optString("kind"), n?.optString("text"),
            reply.optString("text"))
    }

    fun givenBack(flag: Boolean, noticeKind: String?, noticeText: String?, text: String?): String? =
        if (flag || noticeKind == "given_back") (noticeText ?: "").ifBlank { text ?: "" }.ifBlank { "Given back" }
        else null

    fun moveCall(target: String, kind: String, src: String, movie: String, posMs: Long): Call =
        Call(MOVE_PATH, "target=${enc(target)}&kind=${enc(kind)}&src=${enc(src)}&movie=${enc(movie)}" +
            "&pos=${posMs.coerceAtLeast(0L)}")

    /** B428: `gb=1` says this build stops itself when the hub answers that it had already given the movie back. */
    fun startedCall(request: String, ok: Boolean): Call =
        Call(STARTED_PATH, "request=${enc(request)}&answer=${if (ok) "started" else "failed"}&gb=1")

    /** B400: a movie's hash before it plays here (a long-press Play on): the range rows' hash of its catalog path,
     *  the same as [MovieReport.movieHash] gives for its URL once it plays; "" when it is not a movie file. */
    fun playOnHash(playbackType: String?, playbackPath: String?): String =
        if (playbackType == "vod" && !playbackPath.isNullOrBlank())
            MovieReport.movieHash("http://hub" + (if (playbackPath.startsWith("/")) "" else "/") + playbackPath)
        else ""

    const val BEAT_PATH = "/plugins/games/movie-beat"
    const val MOVE_PATH = "/plugins/games/movie-move"
    const val STARTED_PATH = "/plugins/games/movie-started"
    const val SWITCH_PATH = "/plugins/games/movie-switch"
    const val TARGETS_PATH = "/plugins/games/movie-targets"

    /** Another device's movie, as the menu's poll names it. */
    data class Playing(val name: String, val cls: String, val movie: String, val switchHere: Boolean, val text: String,
                       /** B417 (queue DI): the hub's id for the device holding it, named by its line's Switch here
                        *  ("" from a hub before queue DI: the hub then pulls the newest, as before). */
                       val holder: String = "")

    fun playingFrom(reply: JSONObject?): List<Playing> {
        val arr = reply?.optJSONArray("movies") ?: return emptyList()
        return (0 until arr.length()).mapNotNull { i ->
            arr.optJSONObject(i)?.let {
                val name = it.optString("name").ifBlank { "another device" }
                Playing(name, it.optString("class"), it.optString("movie"), it.optBoolean("switch_here", false),
                    it.optString("text").ifBlank { "Playing on $name" }, it.optString("id"))
            }
        }
    }

    /** The menu's bar for the other devices' movies: one row each, "Playing on <name>" with SWITCH HERE (two movies:
     *  two rows, newest first as the hub sends them by name). Empty = no bar. */
    fun barRows(list: List<Playing>): List<String> = list.map { if (it.switchHere) "${it.text} · SWITCH HERE" else it.text }

    /** A pickup of a movie sent or moved here. */
    data class Pickup(val request: String, val kind: String, val src: String, val movie: String, val posMs: Long,
                      val fromName: String, val text: String, val file: VodFile? = null)

    fun pickupFrom(reply: JSONObject?): Pickup? = reply?.optJSONObject("movie_pickup")?.let {
        Pickup(it.optString("request"), it.optString("kind"), it.optString("src"), it.optString("movie"),
            openAt(it.optLong("pos_ms", 0L)), it.optString("from_name"), it.optString("text"), vodFileFrom(it))
    }?.takeIf { it.request.isNotEmpty() && it.src.isNotEmpty() }

    /** B402: a movie file's place on the hub's media server, as a pickup or a Switch here answer hands it (the hub's
     *  `playback`: type vod, port, path), or as the menu's catalog already has it. */
    data class VodFile(val port: Int, val path: String)

    fun vodFileFrom(o: JSONObject?): VodFile? = o?.optJSONObject("playback")?.let { vodFile(it.optString("type"),
        it.optInt("port", 0), it.optString("path")) }

    fun vodFile(type: String?, port: Int, path: String?): VodFile? =
        if (type == "vod" && port in 1..65535 && !path.isNullOrBlank() && !path.contains("://"))
            VodFile(port, if (path.startsWith("/")) path else "/$path") else null

    /** B402: where a moved movie opens. A movie file whose place is known (the hub's answer first, else the menu's
     *  catalog) opens at once at its place — the hub's `/sources/<id>/start` is sent beside it, not waited for (it was
     *  465 ms of the proof's 3,154). Null: today's order (the start call first, then the player). */
    fun openAtOnce(host: String, answer: VodFile?, catalog: VodFile?): String? {
        if (host.isBlank()) return null
        val f = answer ?: catalog ?: return null
        return "http://$host:${f.port}${f.path}"
    }

    /** B402: the budget of a Switch here, from the press, per stage (written down, not enforced; only devices show
     *  the times). The proof's emulator: told 20, start 485 (the start call), picture 3,154 — the player's open, the
     *  file's head (217 ms), its tail (623 ms), a pause of 677 ms, the tail again (314 ms), the read at the place and
     *  the first picture (about 820 ms). An ordinary start at 0 took 1.94 s by the same reads. */
    val SWITCH_BUDGET_MS: List<Pair<String, Long>> = listOf(
        "told" to 100L,            // the hub's answer (the press is told; the holder is told at its next beat)
        "start" to 150L,           // the player given the file at its place (no start call waited for)
        "open_head_tail" to 1_700L, // the player's own reads of the file's head and tail (its index) and their parse
        "place_and_picture" to 1_050L, // the read at the place and the first picture
    )

    /** The give-back (or a "moved" read at a beat). */
    data class Notice(val kind: String, val text: String, val request: String, val resume: Boolean, val src: String,
                      val posMs: Long)

    fun noticeFrom(o: JSONObject?): Notice? = o?.let {
        Notice(it.optString("kind"), it.optString("text"), it.optString("request"), it.optBoolean("resume", false),
            it.optString("src"), it.optLong("pos_ms", -1L))
    }?.takeIf { it.kind.isNotEmpty() }

    /** What a beat's answer asks of the playing device: nothing, or stop now with "Moved to <name>" — or, B428, with
     *  "Given back to <name>" when this device's start came after the hub gave the movie back. */
    fun stopsOnBeat(n: Notice?): Boolean = n?.kind == "moved" || n?.kind == "given_back"

    /** B409: where the second device opens a moved movie: the hub's place as it comes (the lead already taken there,
     *  once); a place below 0 is the start. */
    fun openAt(hubPosMs: Long): Long = hubPosMs.coerceAtLeast(0L)

    /** Where a RESUME after a give-back starts: the hub's place, else the app's own place at the press. */
    fun resumeAt(hubPosMs: Long, ownPosAtPressMs: Long): Long =
        if (hubPosMs >= 0L) hubPosMs else (ownPosAtPressMs - LEAD_MS).coerceAtLeast(0L)

    /** The stages of one move, written down as for a game: told (the hub's answer), the second device's start (its
     *  player prepared at the place), its first picture; each in ms from the press. */
    class Stages(val pressAtMs: Long) {
        var toldMs = -1L; private set
        var startMs = -1L; private set
        var pictureMs = -1L; private set
        fun told(nowMs: Long) { if (toldMs < 0L) toldMs = nowMs - pressAtMs }
        fun started(nowMs: Long) { if (startMs < 0L) startMs = nowMs - pressAtMs }
        fun picture(nowMs: Long) { if (pictureMs < 0L) pictureMs = nowMs - pressAtMs }
        fun withinBudget(): Boolean = pictureMs in 0L..BUDGET_MS
        fun line(): String = "movie move stages told_ms=$toldMs start_ms=$startMs picture_ms=$pictureMs " +
            "budget_ms=$BUDGET_MS within=${withinBudget()}"
    }

    /** The setting's words: with movies offered, "Let other devices start games and movies here" (the setting itself
     *  is the same one). */
    fun settingWords(offered: Boolean, today: String): String =
        if (offered) today.replace("start games here", "start games and movies here") else today
}
