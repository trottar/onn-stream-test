package com.safeiot.privyhub.streaming

import java.io.File
import java.nio.file.Files
import java.security.MessageDigest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** B306 the app's own hash in the heartbeat; B309 the menu never names a loopback; B310 late frames per heartbeat. */
class B306B309B310Test {

    @Test fun b306_the_hash_is_the_file_sha256_and_rides_the_heartbeat() {
        val f = Files.createTempFile("b306_", ".apk").toFile()
        try {
            f.writeBytes(ByteArray(300_000) { (it % 251).toByte() })
            val want = MessageDigest.getInstance("SHA-256").digest(f.readBytes()).joinToString("") { "%02x".format(it) }
            assertEquals(want, BuildIdentity.sha256OfFile(f))
            val q = BuildIdentity.heartbeatQuery("v1", "tv", "1920x1080", want)
            assertTrue(q.contains("apk_sha256=$want"))
            assertFalse(BuildIdentity.heartbeatQuery("v1", "tv", "1920x1080").contains("apk_sha256"))
        } finally { f.delete() }
        assertNull(BuildIdentity.sha256OfFile(File(f.path + ".absent")))
    }

    @Test fun b306_the_activity_hashes_and_sends_it() {
        val act = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        assertTrue(act.contains("BuildIdentity.hashApkInBackground(this)"))
        assertTrue(act.contains("BuildIdentity.apkSha256)"))
    }

    @Test fun b309_a_loopback_dial_shows_the_hub_and_own_connection() {
        assertEquals("hub-a, through PrivyHub's own connection", OverlayInApp.shownHost("127.0.0.1", "hub-a"))
        assertEquals("the hub, through PrivyHub's own connection", OverlayInApp.shownHost("localhost", " "))
        assertEquals("hub-a.local", OverlayInApp.shownHost("hub-a.local", "hub-a"))
        val main = File("src/main/java/MainActivity.kt").readText()
        assertFalse(main.contains("\"Connected: \$host\""))
        assertEquals(3, Regex("\"Connected: \\$\\{shownHost\\(host\\)\\}\"").findAll(main).count())
    }

    @Test fun b310_late_and_overflow_frames_ride_each_heartbeat() {
        val act = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        assertTrue(act.contains("\"&stale_output_drops=\${dec.staleOutputDrops}\""))
        assertTrue(act.contains("\"&queue_overflow_drops=\${dec.queueOverflowDrops}\""))
    }
}
