package com.safeiot.privyhub.streaming

import android.content.pm.PackageManager
import com.safeiot.privyhub.BuildConfig
import java.net.URLEncoder

/**
 * B238: which build and which device, in every session report and heartbeat, so the hub's session table can tell
 * the onn from the tablet and one build from another. Nothing here changes what either screen does.
 *
 * - `app_version`: the build's versionName, the commit's short hash and "+dirty" when the tree was not clean
 *   (app/build.gradle.kts; "unknown" when git was not there). versionCode is the commit count.
 * - `device_class`: "tv" when the device has the leanback feature, "handheld" when it has a touchscreen without it,
 *   none otherwise (the key is then left out, never guessed). A class only: never a serial or a model string.
 * - `screen`: the game screen in use, "tv" (NativeStreamActivity) or "handheld" (HandheldStreamActivity).
 * - `debug_properties`: which `debug.privyhub.*` properties are set, by name; the value beside it only when it is a
 *   short plain token (a flag, a mode, a count), else "set". Every property the app reads is listed in
 *   [DEBUG_PROPERTIES]; a JVM test checks the list against the source.
 */
object BuildIdentity {
    const val TV = "tv"
    const val HANDHELD = "handheld"

    /** Every `debug.privyhub.*` property the app reads (B238Test checks this against every literal in the source). */
    val DEBUG_PROPERTIES = listOf(
        "debug.privyhub.cheat_picker",
        "debug.privyhub.disc_change",
        "debug.privyhub.disc_safe",
        "debug.privyhub.frame_pace",
        "debug.privyhub.link_notice",
        "debug.privyhub.link_report",
        "debug.privyhub.loss_guard",
        "debug.privyhub.mapping_picture",
        "debug.privyhub.n64_card_top",
        "debug.privyhub.opus_decode",
        "debug.privyhub.overlay_control_url",
        "debug.privyhub.overlay_hub",
        "debug.privyhub.overlay_in_app",
        "debug.privyhub.pad_slots",
        "debug.privyhub.paused_bar_fit",
        "debug.privyhub.player_prompt",
        "debug.privyhub.pointer_hide",
        "debug.privyhub.press_timing",
        "debug.privyhub.ps2_patches",
        "debug.privyhub.restart_guard",
        "debug.privyhub.send_on_event",
        "debug.privyhub.shown_pace",
        "debug.privyhub.stall_signal",
        "debug.privyhub.start_gate_rearm",
        "debug.privyhub.surface_hold",
        "debug.privyhub.vod_retry",
        "debug.privyhub.wifi_lock",
    )

    // B288: a node name or a server address is never written; the report says only "set"
    private val VALUE_HIDDEN = setOf("debug.privyhub.overlay_control_url", "debug.privyhub.overlay_hub")
    private val PLAIN = Regex("^[A-Za-z0-9_.-]{1,24}$")

    val appVersion: String get() = BuildConfig.VERSION_NAME
    val appVersionCode: Int get() = BuildConfig.VERSION_CODE

    fun deviceClass(leanback: Boolean, touchscreen: Boolean): String? =
        when {
            leanback -> TV
            touchscreen -> HANDHELD
            else -> null
        }

    /** The device's class from its features; a failed read is none. */
    fun deviceClassOf(pm: PackageManager?): String? =
        try {
            if (pm == null) null else deviceClass(
                pm.hasSystemFeature(PackageManager.FEATURE_LEANBACK),
                pm.hasSystemFeature(PackageManager.FEATURE_TOUCHSCREEN)
            )
        } catch (_: Throwable) {
            null
        }

    /** The properties set (non-empty), in [DEBUG_PROPERTIES] order: name -> the value if plain, else "set". */
    fun debugPropertiesSet(get: (String) -> String?): LinkedHashMap<String, String> {
        val out = LinkedHashMap<String, String>()
        for (name in DEBUG_PROPERTIES) {
            val v = try { get(name)?.trim() } catch (_: Throwable) { null }
            if (v.isNullOrEmpty()) continue
            out[name] = if (PLAIN.matches(v) && name !in VALUE_HIDDEN) v else "set"
        }
        return out
    }

    fun debugPropertiesFromSystem(): LinkedHashMap<String, String> =
        try {
            val get = Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            debugPropertiesSet { get.invoke(null, it) as? String }
        } catch (_: Throwable) {
            LinkedHashMap()
        }

    /** The heartbeat's identity fields, URL-encoded ("+dirty" travels as %2B); a field with no value is left out. */
    fun heartbeatQuery(appVersion: String?, deviceClass: String?, screen: String?): String {
        val sb = StringBuilder()
        fun add(k: String, v: String?) {
            if (!v.isNullOrEmpty()) sb.append('&').append(k).append('=').append(URLEncoder.encode(v, "UTF-8"))
        }
        add("app_version", appVersion)
        add("device_class", deviceClass)
        add("screen", screen)
        return sb.toString()
    }
}
