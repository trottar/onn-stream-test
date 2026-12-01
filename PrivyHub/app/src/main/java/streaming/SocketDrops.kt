package com.safeiot.privyhub.streaming

import java.io.File

/**
 * B277: the app's video receive socket's drops (the kernel's count of datagrams it refused because the socket's
 * buffer was full), one number per heartbeat window. Zero in a loss burst = the loss was on the air; rising = the
 * app's own socket, which a back-out does reset (B271's one more field).
 *
 * Read from `/proc/net/udp` and `/proc/net/udp6`: the rows whose local port is the video port and whose uid is the
 * app's, their `drops` column summed. A platform that denies the read (an app targeting API 29+ usually cannot read
 * `/proc/net`) gives `unreadable` instead of a number, never a made-up zero; the hub's onn sampler (B246) reads the
 * same counter over adb every 15 s.
 *
 * Inside shown pace (B243 / B261: on by default, `debug.privyhub.shown_pace=0` off), as B262's arrival histograms;
 * shown pace off = today: no key. An older hub drops the unknown key.
 */
class SocketDrops(
    private val port: Int,
    private val uid: Int,
    private val read: (String) -> String? = { path -> try { File(path).readText() } catch (_: Throwable) { null } },
) {
    companion object {
        val FILES = listOf("/proc/net/udp", "/proc/net/udp6")

        /** The summed drops of the rows with local port [port] and uid [uid]; null if no such row. */
        fun parse(text: String, port: Int, uid: Int): Long? {
            var total: Long? = null
            for (line in text.lineSequence().drop(1)) {
                val f = line.trim().split(Regex("\\s+"))
                if (f.size < 13) continue
                val local = f[1]
                val colon = local.lastIndexOf(':')
                if (colon < 0) continue
                val p = local.substring(colon + 1).toIntOrNull(16) ?: continue
                val u = f[7].toIntOrNull() ?: continue
                val drops = f[12].toLongOrNull() ?: continue
                if (p == port && u == uid) total = (total ?: 0L) + drops
            }
            return total
        }
    }

    private var last: Long? = null

    /** The session's count so far, or null if the platform denies the read or the socket is not there. */
    fun total(): Long? {
        var sum: Long? = null
        for (path in FILES) {
            val text = read(path) ?: continue
            parse(text, port, uid)?.let { sum = (sum ?: 0L) + it }
        }
        return sum
    }

    /** `&rx_sock_drops=<drops since the last heartbeat>` or `&rx_sock_drops=unreadable`. */
    @Synchronized
    fun heartbeatQuery(): String {
        val now = total() ?: return "&rx_sock_drops=unreadable"
        val delta = (now - (last ?: now)).coerceAtLeast(0L)
        last = now
        return "&rx_sock_drops=$delta"
    }
}
