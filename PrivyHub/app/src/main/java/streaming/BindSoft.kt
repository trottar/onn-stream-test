package com.safeiot.privyhub.streaming

/**
 * B352 (queue CY): a socket the stream's receivers open (the video's, the audio's, the pad's) never ends the app.
 * 12-05 case 10(b): a second join's video receiver found its port in use and its bind threw on the receiver's own
 * thread (`BindException: bind failed: EADDRINUSE`, fatal). Now one retry after [RETRY_MS] (the first stream screen
 * closing frees it), then null: the receiver stops, says so through its `onBindFailed`, and the stream screen closes
 * itself with [WORDS], the menu back, the hub told the stream did not start.
 */
object BindSoft {
    const val RETRY_MS = 300L

    const val WORDS =
        "The game couldn't start on this device because its connection was still in use. " +
            "Choose it on the menu to try again."

    /** [make] once, and once more after [RETRY_MS] if the socket could not be opened; null = it still could not. */
    fun <T> open(make: () -> T, sleep: (Long) -> Unit = { Thread.sleep(it) }): T? {
        try {
            return make()
        } catch (_: java.net.SocketException) {
        }
        try {
            sleep(RETRY_MS)
        } catch (_: InterruptedException) {
            Thread.currentThread().interrupt()
            return null
        }
        return try {
            make()
        } catch (_: java.net.SocketException) {
            null
        }
    }
}
