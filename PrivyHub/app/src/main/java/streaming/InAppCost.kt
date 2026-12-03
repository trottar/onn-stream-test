package com.safeiot.privyhub.streaming

import android.util.Log

/**
 * B312 (queue CO): the in-app connection's cost on the onn (Part I against Part S on 12-03: press to shown p50 86.5
 * against 73.6 ms, late frames 11.8 against 5.1 a minute, PrivyHub's CPU 170.9 against 118.1 % of a core). B302's
 * candidates, each behind its own debug property; **absent = tonight's build** (nothing set, nothing changed):
 *  - [GOGC] / [GOMAXPROCS]: the node's garbage collection and core count, as the Go runtime's own environment
 *    variables, set before the node's library loads (the first use of the node). Whether the runtime reads them in
 *    the app's process on the onn is for the sitting to see (ONN_INAPP_COST_TASK.md); a library-side setting needs a
 *    library rebuild and is not made here.
 *  - [RECV_PRIORITY] / [FEED_PRIORITY]: the video receive thread's and the decoder feed thread's priority.
 *  - [INPUT_QUEUE]: the decoder's input queue (tonight 4; B302's candidate 8).
 * The values used ride the report (`inapp_cost`) and the property list (`debug_properties`).
 */
object InAppCost {
    const val GOGC = "debug.privyhub.inapp_gogc"
    const val GOMAXPROCS = "debug.privyhub.inapp_gomaxprocs"
    const val RECV_PRIORITY = "debug.privyhub.recv_priority"
    const val FEED_PRIORITY = "debug.privyhub.feed_priority"
    const val INPUT_QUEUE = "debug.privyhub.input_queue"

    /** Tonight's input queue. */
    const val INPUT_QUEUE_TONIGHT = 4

    // android.os.Process's values, written out so the JVM tests need no Android
    private val PRIORITIES = linkedMapOf(
        "display" to -4, "urgent_display" to -8, "audio" to -16, "urgent_audio" to -19
    )

    /** GOGC: a percentage 25..1000, or "off". Anything else: absent. */
    fun parseGogc(v: String?): String? {
        val x = v?.trim()?.lowercase() ?: return null
        if (x == "off") return x
        return x.toIntOrNull()?.takeIf { it in 25..1000 }?.toString()
    }

    /** GOMAXPROCS: 1..8. Anything else: absent. */
    fun parseGomaxprocs(v: String?): String? = v?.trim()?.toIntOrNull()?.takeIf { it in 1..8 }?.toString()

    /** A thread priority by name (display, urgent_display, audio, urgent_audio). Anything else: absent (default). */
    fun parsePriority(v: String?): Int? = PRIORITIES[v?.trim()?.lowercase()]

    /** The decoder's input queue: 2..32; anything else: tonight's 4. */
    fun parseInputQueue(v: String?): Int = v?.trim()?.toIntOrNull()?.takeIf { it in 2..32 } ?: INPUT_QUEUE_TONIGHT

    private fun prop(name: String): String? =
        try {
            val get = Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            (get.invoke(null, name) as? String)?.takeIf { it.isNotBlank() }
        } catch (_: Throwable) {
            null
        }

    /** What this process set, for the report (empty = tonight's build). */
    val used: LinkedHashMap<String, String> = linkedMapOf()

    @Volatile private var goEnvDone = false

    /** Before the node's library loads: the Go runtime's two variables, only when their properties are set. */
    @Synchronized
    fun applyGoEnv() {
        if (goEnvDone) return
        goEnvDone = true
        for ((p, env, parse) in listOf(
            Triple(GOGC, "GOGC", ::parseGogc), Triple(GOMAXPROCS, "GOMAXPROCS", ::parseGomaxprocs)
        )) {
            val v = parse(prop(p)) ?: continue
            try {
                android.system.Os.setenv(env, v, true)
                used[env.lowercase()] = v
                Log.i(OverlayRuntime.TAG, "in-app cost: $env=$v before the node loads")
            } catch (_: Throwable) {
            }
        }
    }

    fun recvPriority(): Int? = parsePriority(prop(RECV_PRIORITY))?.also { used["recv_priority"] = it.toString() }
    fun feedPriority(): Int? = parsePriority(prop(FEED_PRIORITY))?.also { used["feed_priority"] = it.toString() }
    fun inputQueue(): Int = parseInputQueue(prop(INPUT_QUEUE)).also { if (it != INPUT_QUEUE_TONIGHT) used["input_queue"] = it.toString() }

    /** On the calling thread, only when a priority is given. */
    fun applyPriority(p: Int?) {
        if (p == null) return
        try { android.os.Process.setThreadPriority(p) } catch (_: Throwable) { }
    }
}
