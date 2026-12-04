package com.safeiot.privyhub.streaming

/**
 * B334: the hub's refusal in the app's own words. The 12-04 sitting showed the user a raw body on the menu's LOAD:
 * `HTTP 503: {"ok": false, "error": "The game is still starting; play a moment, then load again"}`. A message is
 * shown as plain words only: a hub body's `error` text when it is already words, a starting game's one line, or the
 * app's own line for a hub that did not say -- never a status code, a JSON body or a stack.
 */
object HubWords {
    const val STILL_STARTING = "The game is still starting. Try again in a moment."
    const val HUB_BUSY = "The hub is busy. Try again in a moment."
    const val HUB_PROBLEM = "The hub couldn't do that. Try again."
    const val TRY_AGAIN = "Try again"

    private val HTTP = Regex("^HTTP (\\d{3}): ?(.*)$", RegexOption.DOT_MATCHES_ALL)
    private val ERROR = Regex("\"error\"\\s*:\\s*\"((?:[^\"\\\\]|\\\\.)*)\"")
    private val STARTING = listOf("still starting", "did not answer pine", "not ready in")
    private val RAW = listOf("{", "}", "Traceback", "Exception", "Errno", "HTTP/1.")

    /** The words for an error message (an exception's message, or the hub's text). */
    fun plain(message: String?): String {
        val m = (message ?: "").trim()
        val hit = HTTP.matchEntire(m)
        val inner = if (hit != null) errorField(hit.groupValues[2]) ?: "" else m
        val code = hit?.groupValues?.get(1)?.toIntOrNull()
        return words(inner, code)
    }

    /** True when this failure is worth the app's "Try again" (a game still starting, a busy hub). */
    fun retryable(message: String?): Boolean {
        val w = plain(message)
        return w == STILL_STARTING || w == HUB_BUSY
    }

    /** The `error` string of a hub body, unescaped; null when the body has none. */
    fun errorField(body: String): String? {
        val g = ERROR.find(body)?.groupValues?.get(1) ?: return null
        val out = StringBuilder()
        var i = 0
        while (i < g.length) {
            val c = g[i]
            if (c == '\\' && i + 1 < g.length) {
                when (val n = g[i + 1]) {
                    'n' -> out.append(' ')
                    't' -> out.append(' ')
                    'u' -> if (i + 5 < g.length) {
                        g.substring(i + 2, i + 6).toIntOrNull(16)?.let { out.append(it.toChar()) }
                        i += 4
                    }
                    else -> out.append(n)
                }
                i += 2
            } else {
                out.append(c)
                i += 1
            }
        }
        return out.toString().trim()
    }

    private fun words(inner: String, code: Int?): String {
        val low = inner.lowercase()
        return when {
            STARTING.any { low.contains(it) } -> STILL_STARTING
            inner.isBlank() -> if (code == 502 || code == 503) HUB_BUSY else HUB_PROBLEM
            RAW.any { inner.contains(it) } -> HUB_PROBLEM
            else -> inner
        }
    }
}
