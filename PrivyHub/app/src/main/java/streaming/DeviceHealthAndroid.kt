package com.safeiot.privyhub.streaming

import android.app.Activity
import android.app.ActivityManager
import android.app.Application
import android.content.Context
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.HandlerThread
import android.os.Looper
import android.os.Process
import android.os.StatFs
import android.os.SystemClock
import android.view.FrameMetrics
import android.view.Window
import com.safeiot.privyhub.identity.PrivyHubIdentity
import org.json.JSONObject
import java.io.File
import java.net.HttpURLConnection
import java.net.URL

/**
 * B391 (queue DF): the health block gathered on its own thread (never the main thread, never more than once in
 * [DeviceHealth.MIN_GAP_MS], nothing that needs a permission the app does not have), the main-thread watchdog, the
 * frame listener, and the beat once a minute while any of the app's screens is in front. Installed once from the menu's
 * onCreate when `debug.privyhub.device_health` is not `0`; nothing runs while the app is in the background.
 *
 * B404 (queue DG): the watchdog and its log line ([DeviceHealth.WATCHDOG_TAG], once a minute while in front) are installed
 * when `debug.privyhub.main_watchdog` is not `0`, whatever device_health says (device_health=0 stops only the gathering
 * and the sending); the beat keeps its minute while a movie plays (even with no screen counted started), and reads the
 * hub's word at most every 10 minutes instead of before every beat.
 *
 * What a device refuses is said, not guessed: `load_refused` where /proc/loadavg cannot be read, `temps` empty where the
 * thermal zones are refused, `own_exits_low_memory` null below Android 11 (the app sees only its own exits: whether
 * the system closed *other* apps is not visible to it).
 */
object DeviceHealthAndroid {
    @Volatile private var installed = false
    @Volatile private var watchdogOn = false              // B404
    private val dogLine = DeviceHealth.StallCounter()     // B404: the watchdog's own counts for its log line
    @Volatile private var dogLineAt = -1L
    private val hubWord = DeviceHealth.HubWord()          // B404
    private lateinit var app: Application
    private lateinit var hostOf: () -> String
    private lateinit var thread: HandlerThread
    private lateinit var bg: Handler
    private val main = Handler(Looper.getMainLooper())
    private val stalls = DeviceHealth.StallCounter()
    private val frames = DeviceHealth.FrameCounter()
    private val gate = DeviceHealth.Gate()
    @Volatile private var started = 0
    @Volatile private var lastBlock: JSONObject? = null
    @Volatile private var lastBeatAt = -1L
    @Volatile private var lastCpuMs = -1L
    @Volatile private var lastWallMs = -1L
    @Volatile private var thermal: ThermalSampler? = null
    @Volatile private var screen: String = "menu"
    @Volatile private var pingOut = false
    private val frameListeners = HashMap<Activity, Window.OnFrameMetricsAvailableListener>()

    fun propertyOn(): Boolean = DeviceHealth.on(systemProperty(DeviceHealth.PROPERTY))

    private fun systemProperty(name: String): String? = try {
        Class.forName("android.os.SystemProperties").getMethod("get", String::class.java).invoke(null, name) as? String
    } catch (_: Throwable) { null }

    /** Once per process, from the menu; [host] gives the hub's host as the menu dials it. */
    @Synchronized fun install(application: Application, host: () -> String) {
        if (installed || watchdogOn) return
        val health = propertyOn()
        val dog = DeviceHealth.watchdogOn(systemProperty(DeviceHealth.WATCHDOG_PROPERTY))   // B404
        if (!health && !dog) return
        installed = health
        watchdogOn = dog
        app = application
        hostOf = host
        thread = HandlerThread("PrivyHub-Health", Process.THREAD_PRIORITY_BACKGROUND).also { it.start() }
        bg = Handler(thread.looper)
        application.registerActivityLifecycleCallbacks(object : Application.ActivityLifecycleCallbacks {
            override fun onActivityStarted(a: Activity) {
                started++
                screen = if (a is NativeStreamActivity) "game" else "menu"
                if (installed) addFrames(a)
                if (started == 1) {
                    bg.removeCallbacksAndMessages(null)
                    if (watchdogOn) { dogLineAt = SystemClock.uptimeMillis(); bg.post(ping) }
                    if (installed) { bg.postDelayed(beat, 5_000L); bg.post(connPoll) }
                }
            }
            override fun onActivityStopped(a: Activity) {
                started = (started - 1).coerceAtLeast(0)
                if (installed) removeFrames(a)
                if (started == 0) {
                    bg.removeCallbacksAndMessages(null)
                    // B404: a movie or a game still playing (the screen asleep over it): the beat keeps its minute
                    if (installed && DeviceHealth.beatKeeps(false, screen)) bg.postDelayed(beat, DeviceHealth.BEAT_MS)
                }
            }
            override fun onActivityCreated(a: Activity, b: Bundle?) {}
            override fun onActivityResumed(a: Activity) {}
            override fun onActivityPaused(a: Activity) {}
            override fun onActivitySaveInstanceState(a: Activity, b: Bundle) {}
            override fun onActivityDestroyed(a: Activity) {}
        })
    }

    fun installed(): Boolean = installed

    /** A movie is in front of the menu (B392 says so): the beat's `screen`. */
    fun noteScreen(s: String) { screen = DeviceHealth.token(s) ?: screen }

    // ---- the watchdog: a ping posted to the main thread, its delay noted when it runs --------------------------------

    private val ping: Runnable = object : Runnable {
        override fun run() {
            if (started == 0) return
            if (!pingOut) {
                pingOut = true
                val at = SystemClock.uptimeMillis()
                main.post {
                    val d = SystemClock.uptimeMillis() - at
                    if (installed) stalls.note(d)
                    dogLine.note(d)
                    pingOut = false
                }
            }
            val now = SystemClock.uptimeMillis()                    // B404: the watchdog's line, once a minute
            if (dogLineAt >= 0L && now - dogLineAt >= DeviceHealth.WATCHDOG_LINE_MS) {
                dogLineAt = now
                android.util.Log.i(DeviceHealth.WATCHDOG_TAG, dogLine.takeLine())
            }
            bg.postDelayed(this, DeviceHealth.PING_MS)
        }
    }

    // ---- frames: FrameMetrics (only frames the app drew; no vsync is asked for) ------------------------------------

    private fun addFrames(a: Activity) {
        if (Build.VERSION.SDK_INT < 24 || frameListeners.containsKey(a)) return
        val frameNs = (1_000_000_000L / (a.windowManager?.defaultDisplay?.refreshRate?.takeIf { it > 1f } ?: 60f)).toLong()
        val l = Window.OnFrameMetricsAvailableListener { _, m, _ ->
            frames.note(m.getMetric(FrameMetrics.TOTAL_DURATION), frameNs)
        }
        try { a.window.addOnFrameMetricsAvailableListener(l, bg); frameListeners[a] = l } catch (_: Throwable) {}
    }

    private fun removeFrames(a: Activity) {
        val l = frameListeners.remove(a) ?: return
        if (Build.VERSION.SDK_INT >= 24) try { a.window.removeOnFrameMetricsAvailableListener(l) } catch (_: Throwable) {}
    }

    // ---- the built-in connection's state, every 5 s while in front --------------------------------------------------

    private val connPoll: Runnable = object : Runnable {
        override fun run() {
            if (started == 0) return
            try {
                connNote()
            } catch (_: Throwable) {}
            bg.postDelayed(this, 5_000L)
        }
    }

    // ---- the block ----------------------------------------------------------------------------------------------------

    /** The block for a report: gathered now on the caller's (background) thread, or the last one inside 10 s. Never
     *  call on the main thread. Null when not installed. */
    fun block(reader: String = DeviceHealth.READER_MOVIE): JSONObject? {
        if (!installed) return null
        val now = SystemClock.elapsedRealtime()
        val b = if (!gate.mayGather(now)) lastBlock else (try { gather(now) } catch (_: Throwable) { null }).also { lastBlock = it }
        return b?.let { withConn(it, reader, true) }
    }

    /** B436: the block with this reader's own connection: its changes since its own last take (a copy; the kept
     *  block is never changed). Off the main thread the live reading is noted first, so the list ends where `own` is. */
    private fun withConn(b: JSONObject, reader: String, live: Boolean): JSONObject {
        val o = try { JSONObject(b.toString()) } catch (_: Throwable) { return b }
        try { o.put("connection", connBlock(reader, live)) } catch (_: Throwable) {}
        return o
    }

    private fun connNote() {
        if (OverlayInApp.enabledFor(app)) {
            val c = OverlayRuntime.conn()
            DeviceHealth.connLog.note(System.currentTimeMillis(),
                when (c) { "direct" -> "direct"; "relayed" -> "relayed"; "" -> "not_running"; else -> "no_peer" })
        }
    }

    // the connection in use, who decided, and its changes since this reader's last take (B436: and the networks)
    private fun connBlock(reader: String, live: Boolean): JSONObject {
        if (!live) return DeviceHealth.connLog.take(reader)   // the main thread: the changes only, no binder call
        try { connNote() } catch (_: Throwable) {}
        val said = ConnWord.now(app, try { hostOf() } catch (_: Throwable) { "" })   // B421: as a game and a movie say it
        val c = DeviceHealth.connLog.take(reader)
        c.put("in_use", said.word); c.put("decided_by", said.decidedBy); c.put("why", said.why); c.put("own", said.own)
        c.put("fallback", ConnFallback.reportJson())
        netFactsNow()?.let { c.put("net", it) }
        return c
    }

    /** B436: another VPN app beside the in-app connection, and the wifi and the mobile network both up. */
    private fun netFactsNow(): JSONObject? = try {
        val cm = app.getSystemService(Context.CONNECTIVITY_SERVICE) as android.net.ConnectivityManager
        @Suppress("DEPRECATION")
        val nets = cm.allNetworks.mapNotNull { n ->
            val caps = cm.getNetworkCapabilities(n) ?: return@mapNotNull null
            val vpn = caps.hasTransport(android.net.NetworkCapabilities.TRANSPORT_VPN)
            val cg = vpn && (cm.getLinkProperties(n)?.linkAddresses?.any { DeviceHealth.isCgnat(it.address?.address) } == true)
            DeviceHealth.Net(vpn, caps.hasTransport(android.net.NetworkCapabilities.TRANSPORT_WIFI),
                caps.hasTransport(android.net.NetworkCapabilities.TRANSPORT_CELLULAR), cg)
        }
        DeviceHealth.netFactsJson(DeviceHealth.netFacts(nets))
    } catch (_: Throwable) {
        null
    }

    /** For a report that may be written on the main thread: there, the last block (never gathered on it; a fresh one
     *  is asked for on the health thread); elsewhere [block]. Null when not installed or none yet. */
    fun blockForReport(reader: String = DeviceHealth.READER_GAME): JSONObject? {
        if (!installed) return null
        if (Looper.myLooper() == Looper.getMainLooper()) {
            bg.post { block("warm") }
            return lastBlock?.let { withConn(it, reader, false) }
        }
        return block(reader)
    }

    private fun gather(nowMs: Long): JSONObject {
        val o = JSONObject()
        // memory
        val am = app.getSystemService(Context.ACTIVITY_SERVICE) as ActivityManager
        val mi = ActivityManager.MemoryInfo().also { am.getMemoryInfo(it) }
        val mem = JSONObject()
        mem.put("total_mb", mi.totalMem / 1_048_576L); mem.put("avail_mb", mi.availMem / 1_048_576L)
        mem.put("low", mi.lowMemory); mem.put("threshold_mb", mi.threshold / 1_048_576L)
        DeviceHealth.rssMb(readText("/proc/self/statm"))?.let { mem.put("app_rss_mb", it) }
        val rt = Runtime.getRuntime()
        mem.put("app_heap_mb", (rt.totalMemory() - rt.freeMemory()) / 1_048_576L)
        if (Build.VERSION.SDK_INT >= 30) {
            val exits = try { am.getHistoricalProcessExitReasons(app.packageName, 0, 5) } catch (_: Throwable) { emptyList() }
            mem.put("own_exits_low_memory", exits.count { it.reason == android.app.ApplicationExitInfo.REASON_LOW_MEMORY })
        } else mem.put("own_exits_low_memory", JSONObject.NULL)
        o.put("memory", mem)
        // processor
        val cpu = JSONObject()
        val cpuMs = Process.getElapsedCpuTime()
        if (lastCpuMs >= 0L) cpu.put("app_pct_one_core", DeviceHealth.cpuPercent(cpuMs - lastCpuMs, nowMs - lastWallMs))
        if (lastCpuMs >= 0L) cpu.put("window_s", (nowMs - lastWallMs) / 1000L)   // B435: how long the share covers
        val tasks = readTasks()                                                     // B435: who took it
        val top = threadCpu.take(tasks, if (lastWallMs >= 0L) nowMs - lastWallMs else 0L)
        if (top.isNotEmpty()) cpu.put("threads_top", org.json.JSONArray(top.map { (n, pct) ->
            JSONObject().put("thread", n).put("pct", pct) }))
        if (screen == "menu") o.put("stream_threads_left", tasks.values.count { DeviceHealth.isStreamThread(it.first) })
        lastCpuMs = cpuMs; lastWallMs = nowMs
        val load = DeviceHealth.parseLoad(readText("/proc/loadavg"))
        if (load != null) cpu.put("load_1m", load) else cpu.put("load_refused", true)
        o.put("cpu", cpu)
        // the main thread and frames
        o.put("main_thread", stalls.take())
        o.put("frames", frames.take())
        // B426 (queue DK): the menu's minute — draws, rebuilds, polls and the slowest press's wait (none counted: none)
        MenuCounters.takeJson()?.let { o.put("menu", it) }
        // heat
        val heat = JSONObject()
        val ts = thermal ?: ThermalSampler(app).also { thermal = it }
        ts.sample(System.nanoTime())
        heat.put("status", ts.statusNow())
        ts.headroomNow().takeIf { !it.isNaN() }?.let { heat.put("headroom", it) }
        heat.put("temps_c", org.json.JSONArray(ts.zonesNow().values.take(8).map { Math.round(it * 10.0) / 10.0 }))
        o.put("heat", heat)
        // storage and uptime
        try { o.put("storage_free_mb", StatFs(app.filesDir.path).availableBytes / 1_048_576L) } catch (_: Throwable) {}
        o.put("device_up_s", SystemClock.elapsedRealtime() / 1000L)
        if (Build.VERSION.SDK_INT >= 24) o.put("app_up_s", (SystemClock.elapsedRealtime() - Process.getStartElapsedRealtime()) / 1000L)
        // B436: the connection is each reader's own (withConn), put on the copy it is given
        return o
    }

    private fun readText(path: String): String? = try { File(path).readText() } catch (_: Throwable) { null }

    // B435: every thread of the app's process, its name and its ticks (none readable: empty)
    private val threadCpu = DeviceHealth.ThreadCpu()

    private fun readTasks(): Map<Int, Pair<String, Long>> {
        val out = HashMap<Int, Pair<String, Long>>()
        val dirs = try { File("/proc/self/task").listFiles() } catch (_: Throwable) { null } ?: return out
        for (d in dirs) {
            val tid = d.name.toIntOrNull() ?: continue
            DeviceHealth.parseTaskStat(readText(d.path + "/stat"))?.let { out[tid] = it }
        }
        return out
    }

    // ---- the beat -------------------------------------------------------------------------------------------------------

    private val beat: Runnable = object : Runnable {
        override fun run() {
            if (!DeviceHealth.beatKeeps(started > 0, screen)) return      // B404: a movie or game keeps it going
            val at = SystemClock.elapsedRealtime()
            try { beatOnce(at) } catch (_: Throwable) {}
            bg.postDelayed(this, DeviceHealth.nextBeatDelayMs(at, SystemClock.elapsedRealtime()))
        }
    }

    private fun beatOnce(now: Long) {
        val host = hostOf()
        if (hubWord.readDue(now)) {                                          // B404: not before every beat
            val status = getJsonOrNull("http://$host:8765/status")
            hubWord.noteRead(now, status?.let { DeviceHealth.hubSays(it, "device_health") })
        }
        if (!DeviceHealth.beatNow(propertyOn(), hubWord.on(), DeviceHealth.beatKeeps(started > 0, screen),
                if (lastBeatAt < 0L) -1L else now - lastBeatAt)) return
        lastBeatAt = now
        val block = block(DeviceHealth.READER_BEAT) ?: return
        val body = JSONObject()
        body.put("device_class", BuildIdentity.deviceClassOf(app.packageManager) ?: JSONObject.NULL)
        body.put("why", "beat"); body.put("screen", screen); body.put("health", block)
        if (!postOrFalse("http://$host:8765/diagnostics/device-health", body)) hubWord.sendFailed()
    }

    /** One GET of the hub's JSON with the app's identity header (any background thread); null on any failure. */
    fun getJsonOrNull(url: String, context: Context = app): JSONObject? = try {
        val c = (URL(url).openConnection() as HttpURLConnection).apply { connectTimeout = 2_000; readTimeout = 3_000 }
        PrivyHubIdentity.decorate(context, c, url)
        val text = c.inputStream.bufferedReader().use { it.readText() }
        c.disconnect()
        JSONObject(text)
    } catch (_: Throwable) { null }

    /** One POST of a row to the hub (any background thread); false on any failure (a diagnostic never disturbs). */
    fun postOrFalse(url: String, body: JSONObject, context: Context = app): Boolean = try {
        val bytes = body.toString().toByteArray(Charsets.UTF_8)
        val c = (URL(url).openConnection() as HttpURLConnection).apply {
            requestMethod = "POST"; connectTimeout = 2_000; readTimeout = 3_000; doOutput = true
            setRequestProperty("Content-Type", "application/json"); setFixedLengthStreamingMode(bytes.size)
        }
        PrivyHubIdentity.decorate(context, c, url)
        c.outputStream.use { it.write(bytes) }
        val ok = c.responseCode in 200..299
        c.disconnect()
        ok
    } catch (_: Throwable) { false }
}
