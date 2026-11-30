package com.safeiot.privyhub.streaming

/**
 * B249: `debug.privyhub.send_on_event=1` -- the controller sender sends a new input at once (the loop woken from its
 * 8 ms sleep) instead of at the loop's next turn. Absent (or anything but `1`) = today: the loop's Thread.sleep(8).
 */
object SendOnEvent {
    const val PROPERTY = "debug.privyhub.send_on_event"

    fun parse(value: String?): Boolean = value?.trim() == "1"

    fun fromSystem(): Boolean =
        try {
            val get = Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            parse(get.invoke(null, PROPERTY) as? String)
        } catch (_: Throwable) {
            false
        }
}
