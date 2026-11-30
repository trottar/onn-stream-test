package com.safeiot.privyhub.streaming

import org.json.JSONObject
import java.net.URLEncoder
import java.util.Locale

/**
 * B247: the display's active mode (width x height @ refresh rate) in every session report and heartbeat, and whether
 * it changed during the session -- so 60 against 59.94, or a 1080p60 mode, is read from the record, not guessed.
 * Noted at the stream's start and at each heartbeat (every 2 s); never on the decoder's path.
 */
class DisplayModeLog {
    companion object {
        fun format(width: Int, height: Int, refreshHz: Float): String =
            String.format(Locale.ROOT, "%dx%d@%.3f", width, height, refreshHz)
    }

    private val lock = Any()
    private var first: String? = null
    private var last: String? = null
    private var lastW = 0
    private var lastH = 0
    private var lastHz = 0f
    private val seen = LinkedHashSet<String>()

    /** A reading of the active mode (none when the display could not be read: nothing noted). */
    fun note(width: Int, height: Int, refreshHz: Float) {
        if (width <= 0 || height <= 0 || refreshHz.isNaN() || refreshHz <= 0f) return
        val m = format(width, height, refreshHz)
        synchronized(lock) {
            if (first == null) first = m
            last = m
            lastW = width; lastH = height; lastHz = refreshHz
            if (seen.size < 16) seen.add(m)
        }
    }

    fun changed(): Boolean = synchronized(lock) { seen.size > 1 }
    internal fun modesSeen(): List<String> = synchronized(lock) { seen.toList() }

    /** The heartbeat's field: the mode now ("" when never read). */
    fun heartbeatQuery(): String =
        synchronized(lock) { last?.let { "&display_mode=" + URLEncoder.encode(it, "UTF-8") } ?: "" }

    /** The report's `display_mode` object, or null when the display was never read. */
    fun report(): JSONObject? =
        synchronized(lock) {
            val f = first ?: return null
            JSONObject().apply {
                put("width", lastW)
                put("height", lastH)
                put("refresh_hz", lastHz.toDouble())
                put("first", f)
                put("last", last)
                put("changed", seen.size > 1)
                put("modes_seen", org.json.JSONArray(seen.toList()))
            }
        }
}
