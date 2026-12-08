package com.safeiot.privyhub.streaming

/**
 * B420 (12-08, the first sitting on real devices): a pad arriving, leaving or re-pairing never takes the game's screen
 * away. Behind `debug.privyhub.pad_keeps_surface`, **on unless `0`** (absent / empty / junk = on).
 *
 * A pad (or its keyboard part) coming or going changes the device's `keyboard`, `keyboardHidden` or `navigation`
 * configuration. With no `android:configChanges` for those, Android destroys and re-creates the stream activity: the
 * surface goes, the decoder goes, and the restart guard hands the session to a new instance (a fresh start in the
 * middle of play). The manifest now declares the three for the two stream activities, so Android calls
 * `onConfigurationChanged` instead, and this rule decides there: on = keep everything (no rebuild); `0` = the activity
 * re-created as before (`recreate()`, the same relaunch Android did itself). A manifest attribute cannot sit behind a
 * runtime property; this is how `0` stays the app as before.
 *
 * A surface lost for any other reason keeps B32's path ([SurfaceHold]): the decoder closed with its surface, one
 * decoder built on the surface that comes back, at the hub's next parameter sets / key frame (or the key frame kept
 * while away, B307), as a fresh start.
 */
object PadKeepsSurface {
    const val PROPERTY = "debug.privyhub.pad_keeps_surface"

    // android.content.pm.ActivityInfo.CONFIG_* (inlined values, so the JVM tests need no framework)
    const val CONFIG_KEYBOARD = 0x0010
    const val CONFIG_KEYBOARD_HIDDEN = 0x0020
    const val CONFIG_NAVIGATION = 0x0040

    /** The changes a pad arriving, leaving or re-pairing makes; the manifest's configChanges on the stream screens. */
    const val PAD_CONFIG = CONFIG_KEYBOARD or CONFIG_KEYBOARD_HIDDEN or CONFIG_NAVIGATION

    enum class Action {
        /** Not a pad's change: nothing (as before: the default onConfigurationChanged). */
        NONE,
        /** A pad's change, the property on: the activity, its surface and its decoder stay. */
        KEEP,
        /** A pad's change, the property `0`: re-created as Android did before the manifest declared it. */
        RECREATE,
    }

    /** On unless the value is `0` (absent / empty / junk = on). */
    fun parse(value: String?): Boolean = value?.trim() != "0"

    /** The property, read through reflection; a failed read is absent, so on. */
    fun fromSystem(): Boolean =
        try {
            val get = Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            parse(get.invoke(null, PROPERTY) as? String)
        } catch (_: Throwable) {
            parse(null)
        }

    /** `onConfigurationChanged`: [diff] = the last configuration's `diff(new)` (ActivityInfo.CONFIG_* bits). */
    fun onConfigChange(on: Boolean, diff: Int): Action = when {
        diff and PAD_CONFIG == 0 -> Action.NONE
        on -> Action.KEEP
        else -> Action.RECREATE
    }
}
