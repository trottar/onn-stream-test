package com.safeiot.privyhub.streaming

import android.os.Build
import android.view.InputDevice
import android.view.View

/**
 * B326 (queue CR): `debug.privyhub.pad_unbuffered=1` -- the pad's motion (sticks, and a d-pad that reports as a hat)
 * reaches the app as it comes, not held to the next screen frame. Absent (or anything but `1`) = today.
 *
 * Why (the review table since build F, the tablet): on PS1 a press waits about 7 ms to be sent and 3 ms of it to reach
 * the app; on PS2 23 and 18. The app's pad path has no PS2 mode (the same sender, tick, hold, join and pad class); what
 * differs is the pad's motion: every PS1 stream had 0 joystick motion events, every PS2 stream hundreds to thousands
 * (the one PS2 stream with 0: 12.7 and 7.4 ms). Android batches a window's motion events to its next frame unless the
 * window asks for them unbuffered; a press stamped with the newest event (PressTiming.noteEvent) then carries that
 * frame's wait. For a game pad that batching buys nothing (the sender sends on its own 8 ms loop, B249 sooner).
 * Android 11 (API 30) and later only; earlier = today.
 */
object PadUnbuffered {
    const val PROPERTY = "debug.privyhub.pad_unbuffered"
    const val SOURCES = InputDevice.SOURCE_CLASS_JOYSTICK or InputDevice.SOURCE_CLASS_BUTTON

    fun parse(value: String?): Boolean = value?.trim() == "1"

    fun fromSystem(): Boolean =
        try {
            val get = Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            parse(get.invoke(null, PROPERTY) as? String)
        } catch (_: Throwable) {
            false
        }

    /** Ask for the pad's events unbuffered on [views] (the window's root first). True when asked. */
    fun apply(on: Boolean, vararg views: View?): Boolean {
        if (!on || Build.VERSION.SDK_INT < Build.VERSION_CODES.R) return false
        var asked = false
        for (v in views) {
            if (v == null) continue
            try { v.requestUnbufferedDispatch(SOURCES); asked = true } catch (_: Throwable) {}
        }
        return asked
    }
}
