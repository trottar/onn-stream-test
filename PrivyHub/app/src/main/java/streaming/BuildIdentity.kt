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
        "debug.privyhub.ask_give_way",   // B379: every ask of a join lets the decoder give way (0 = queue DC's ask)
        "debug.privyhub.cheat_picker",
        "debug.privyhub.device_health",   // B391: the health block and its beat (0 = none; B404: the watchdog has its own)
        "debug.privyhub.disc_change",
        "debug.privyhub.disc_safe",
        "debug.privyhub.fall_back_after_ask",   // B388: no fall-back sooner than 1.0 s after a join's last ask (0 = queue DE's)
        "debug.privyhub.feed_priority",
        "debug.privyhub.frame_pace",
        "debug.privyhub.inapp_gogc",
        "debug.privyhub.inapp_gomaxprocs",
        "debug.privyhub.input_queue",
        "debug.privyhub.join_look_ms",   // B380: a warm join looked at every 100 ms (250 or 0 = the gate's 250-ms tick)
        "debug.privyhub.join_first_picture",   // B433: a join says ready at its first picture, the clean ticks after it (0 = the join's gate)
        "debug.privyhub.join_gate",   // B357: a join's ready gate at three clean ticks (0 = six, as a fresh start)
        "debug.privyhub.link_notice",
        "debug.privyhub.row_name",   // B448 (queue DR): the row of another device's game or movie and its menu's title name the thing itself (0 = queue DQ's words)
        "debug.privyhub.tiles_even",   // B449 (queue DS): with the look, every tile of a screen one height, its row's top shared, words from one left inset, a list's arrow at the right edge (0 = queue DR's tiles)
        "debug.privyhub.tiles_plain",   // B451 (queue DT): with the even tiles, no arrow and no "  >" on any tile, the arrow's width back to the name (0 = queue DS's arrow)
        "debug.privyhub.look_gradient",   // B450 (queue DS): with the look, the raised surfaces lit from the top left, the background's faint lift in its corner (0 = flat, as queue DR)
        "debug.privyhub.look",   // B439-B447 (queue DQ): the look -- dark always, the palette, Inter, the wordmark, the TV's highlight, the rows, boxes, lists and between-screens restyled (0 = drawn as before; the icon and banner are the build's)
        "debug.privyhub.link_report",
        "debug.privyhub.loss_guard",
        "debug.privyhub.main_watchdog",   // B404: the main-thread watchdog and its log line (0 = none), apart from device_health
        "debug.privyhub.mapping_picture",
        "debug.privyhub.conn_fallback",   // B395: the Tailscale app as the own connection's fallback (0 = none; B399: unset on the TV class = none, 1 = on)
        "debug.privyhub.decoder",   // B330: the software decoder at every start (debug only)
        "debug.privyhub.movie_move",   // B394: a movie moves between devices like a game (0 = none); B417-B419: the lines' rows, STOP one press; B423: Move to inside STOP's box; B428: start words on the beat, a late picture stops itself, the index kept and read ahead; B429: the card only where it plays, the row's menu, no Move to in END or STOP; B430: the rows hold still; B431: a game ended from another row closes where it plays (the read says re=1, the end acknowledged); B432: a row's Load said on the playing screen (0 = as before)
        "debug.privyhub.movie_report",   // B392: a movie's own record to the hub (0 = none)
        "debug.privyhub.move_fast",   // B424: the TV box's decoder warmed once while it is a target (0 = none)
        "debug.privyhub.class_names",   // B425: a default device name shown as TV / Tablet / Phone, the form on the poll (0 = as before)
        "debug.privyhub.switch_quiet",   // B437: told its game moved, a stream screen sends nothing more for it (0 = as before)
        "debug.privyhub.tap_lane",   // B426: the menu's 1-s reads on their own thread, apart from the presses' requests (0 = one thread)
        "debug.privyhub.n64_card_top",
        "debug.privyhub.hand_notice",   // B383: a close on a notice hands the notice to the menu's first frame (0 = none)
        "debug.privyhub.not_owner_notice",   // B384: a not_owner in a move reads as the notice (0 = queue DD's words)
        "debug.privyhub.one_rebuild",   // B385: a decoder rebuild after its release, one an output or 300 ms (0 = queue DD's)
        "debug.privyhub.notice_close",   // B378: the close on a notice with no transition, its stop off the main thread (0 = as before)
        "debug.privyhub.offer_fresh",   // B407: a failed resume ends in Try again / Start Fresh / Not now; Start Fresh beside Resume (0 = as before)
        "debug.privyhub.menu_redraw",   // B408: the menu read and drawn again after the hub answers and after a notice (0 = as before)
        "debug.privyhub.opus_decode",
        "debug.privyhub.overlay_control_url",
        "debug.privyhub.overlay_hub",
        "debug.privyhub.overlay_in_app",
        "debug.privyhub.pad_keeps_surface",   // B420: a pad arriving, leaving or re-pairing keeps the game's screen (0 = re-created as before)
        "debug.privyhub.pad_slots",
        "debug.privyhub.pad_unbuffered",   // B326: the pad unbuffered (debug only)
        "debug.privyhub.owner_poll",   // B375: the menu polls every 250 ms while its game may move (0 = the 1-s poll)
        "debug.privyhub.paused_bar_fit",
        "debug.privyhub.player_prompt",
        "debug.privyhub.pointer_hide",
        "debug.privyhub.press_timing",
        "debug.privyhub.ps2_patches",
        "debug.privyhub.quiet_read",   // B365: the stream reads the cast status at 250 ms of quiet (0 = the 1-s watch only)
        "debug.privyhub.rebuild_not_yet",   // B388: a rebuilt decoder with no frame is "not yet" for 300 ms (0 = queue DE's)
        "debug.privyhub.recv_priority",
        "debug.privyhub.restart_guard",
        "debug.privyhub.send_on_event",
        "debug.privyhub.shown_pace",
        "debug.privyhub.stall_ask",   // B373: a join's stall after its first frame asks a keyframe at once (0 = B370's 2.5 s)
        "debug.privyhub.stall_signal",
        "debug.privyhub.start_gate_rearm",
        "debug.privyhub.surface_hold",
        "debug.privyhub.test_control_port",   // B320: the emulator's proof only
        "debug.privyhub.vod_retry",
        "debug.privyhub.warm_fall_back",   // B370: a warm join with no picture starts fresh (0 = no fall-back)
        "debug.privyhub.warm_gate",   // B363: a warm join's ready gate at two clean ticks (0 = three, the join's)
        "debug.privyhub.warm_tick_ms",   // B369: a warm join's gate tick, 250 ms (500 or 0 = the 500-ms tick)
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

    /**
     * B306 (queue CO): the installed APK's own sha256, so the hub can check its pin without adb (the onn on its own
     * connection). Hashed once, on the first caller's thread, from the app's own file; null until done or unreadable.
     */
    @Volatile
    var apkSha256: String? = null
        private set
    @Volatile
    private var apkHashStarted = false

    fun hashApkInBackground(context: android.content.Context) {
        if (apkHashStarted) return
        apkHashStarted = true
        val path = context.applicationInfo?.sourceDir ?: return
        Thread({ apkSha256 = sha256OfFile(java.io.File(path)) }, "privyhub-apk-hash").apply { isDaemon = true; start() }
    }

    /** The file's sha256 as 64 lower-case hex digits; null if it cannot be read. */
    fun sha256OfFile(f: java.io.File): String? =
        try {
            val md = java.security.MessageDigest.getInstance("SHA-256")
            f.inputStream().use { ins ->
                val buf = ByteArray(1 shl 16)
                while (true) {
                    val n = ins.read(buf)
                    if (n < 0) break
                    md.update(buf, 0, n)
                }
            }
            md.digest().joinToString("") { "%02x".format(it) }
        } catch (_: Throwable) {
            null
        }

    /** The heartbeat's identity fields, URL-encoded ("+dirty" travels as %2B); a field with no value is left out. */
    fun heartbeatQuery(appVersion: String?, deviceClass: String?, screen: String?,
                       apkSha256: String? = null): String {
        val sb = StringBuilder()
        fun add(k: String, v: String?) {
            if (!v.isNullOrEmpty()) sb.append('&').append(k).append('=').append(URLEncoder.encode(v, "UTF-8"))
        }
        add("app_version", appVersion)
        add("device_class", deviceClass)
        add("screen", screen)
        add("apk_sha256", apkSha256)   // B306
        return sb.toString()
    }
}
