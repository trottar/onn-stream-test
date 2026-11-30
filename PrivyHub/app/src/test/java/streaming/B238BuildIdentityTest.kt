package com.safeiot.privyhub.streaming

import com.safeiot.privyhub.BuildConfig
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * B238 (client): the build names itself, the device says its class, a touch press is noted for press timing, the
 * debug properties are named. Nothing here changes either screen.
 */
class B238BuildIdentityTest {

    private fun git(vararg args: String): String {
        val p = ProcessBuilder(listOf("git") + args).redirectErrorStream(true).start()
        val out = p.inputStream.bufferedReader().readText().trim()
        p.waitFor()
        return out
    }

    @Test
    fun versionIsTheCommit() {
        // the build's versionName = the short hash (8), "+dirty" when `git status --porcelain` showed anything at
        // the build; versionCode = the commit count. The tree is read again here: the same commit.
        val hash = git("rev-parse", "--short=8", "HEAD")
        val name = BuildConfig.VERSION_NAME
        assertTrue(name, name == hash || name == "$hash+dirty")
        if (git("status", "--porcelain").isNotEmpty()) assertEquals("$hash+dirty", name)
        assertEquals(git("rev-list", "--count", "HEAD").toInt(), BuildConfig.VERSION_CODE)
        assertEquals(name, BuildIdentity.appVersion)
        assertTrue(Regex("^[0-9a-f]{8}(\\+dirty)?$").matches(name))
    }

    @Test
    fun deviceClassByFeature() {
        assertEquals("tv", BuildIdentity.deviceClass(leanback = true, touchscreen = false))
        assertEquals("tv", BuildIdentity.deviceClass(leanback = true, touchscreen = true))
        assertEquals("handheld", BuildIdentity.deviceClass(leanback = false, touchscreen = true))
        assertNull(BuildIdentity.deviceClass(leanback = false, touchscreen = false))
        assertNull(BuildIdentity.deviceClassOf(null))
    }

    @Test
    fun heartbeatQueryEncodesAndLeavesOutEmpty() {
        assertEquals("&app_version=0123abcd%2Bdirty&device_class=handheld&screen=handheld",
                     BuildIdentity.heartbeatQuery("0123abcd+dirty", "handheld", "handheld"))
        assertEquals("&app_version=0123abcd&screen=tv", BuildIdentity.heartbeatQuery("0123abcd", null, "tv"))
        assertEquals("", BuildIdentity.heartbeatQuery(null, "", null))
    }

    @Test
    fun debugPropertiesNamedValuesOnlyWhenPlain() {
        val props = mapOf("debug.privyhub.press_timing" to "1", "debug.privyhub.wifi_lock" to "low_latency",
                          "debug.privyhub.stall_signal" to " ", "debug.privyhub.loss_guard" to "a value / with spaces",
                          "debug.privyhub.not_read_by_the_app" to "1")
        val got = BuildIdentity.debugPropertiesSet { props[it] }
        assertEquals(linkedMapOf("debug.privyhub.loss_guard" to "set", "debug.privyhub.press_timing" to "1",
                                 "debug.privyhub.wifi_lock" to "low_latency"), got)
        assertTrue(BuildIdentity.debugPropertiesSet { null }.isEmpty())
        assertTrue(BuildIdentity.debugPropertiesSet { throw IllegalStateException() }.isEmpty())
        // on the JVM there is no android.os.SystemProperties: none set, nothing thrown
        assertTrue(BuildIdentity.debugPropertiesFromSystem().isEmpty())
    }

    @Test
    fun debugPropertyListMatchesTheSource() {
        val re = Regex("\"(debug\\.privyhub\\.[a-z0-9_]+)\"")
        val src = File("src/main/java").walkTopDown().filter { it.isFile && it.name.endsWith(".kt") && it.name != "BuildIdentity.kt" }
        val read = src.flatMap { f -> re.findAll(f.readText()).map { it.groupValues[1] } }.toSortedSet()
        assertTrue(read.size >= 20)
        assertEquals(read.toList(), BuildIdentity.DEBUG_PROPERTIES.sorted())
    }

    @Test
    fun touchPressNotedOnlyWithPressTiming() {
        // absent: a written state is today's (nothing else to note: the sender has no press timing)
        val today = NativeControllerSender(java.net.InetAddress.getLoopbackAddress().hostAddress!!, 9)
        assertNull(today.pressTiming)
        assertTrue(today.writePlayerState(0, TouchPadState.XUSB_A, 0, 0, 0, 0, 0, 0, 1_000L))
        // on: a change is an event at the touch's own time; the same state written again is not
        val s = NativeControllerSender(java.net.InetAddress.getLoopbackAddress().hostAddress!!, 9)
        val pt = PressTiming { 5_000_000L }
        s.pressTiming = pt
        assertEquals(Pair(0, 0L), pt.stamp())
        assertTrue(s.writePlayerState(0, TouchPadState.XUSB_A, 0, 0, 0, 0, 0, 0, 1_000L))
        assertEquals(Pair(PressTiming.STAMP_BIT or 1, 1_000_000L), pt.stamp())
        assertTrue(s.writePlayerState(0, TouchPadState.XUSB_A, 0, 0, 0, 0, 0, 0, 1_100L))   // unchanged: no event
        assertEquals(Pair(PressTiming.STAMP_BIT or 1, 1_000_000L), pt.stamp())
        assertTrue(s.writePlayerState(0, 0, 0, 0, 0, 0, 0, 0, 1_200L))                       // released: an event
        assertEquals(Pair(PressTiming.STAMP_BIT or 2, 1_200_000L), pt.stamp())
        assertTrue(s.writePlayerState(0, 0, 100, 0, 0, 0, 0, 0))                             // a stick, no time given
        val (flags, timeUs) = pt.stamp()
        assertEquals(PressTiming.STAMP_BIT or 3, flags)
        assertTrue(timeUs > 0L)
        assertFalse(s.writePlayerState(4, TouchPadState.XUSB_A, 0, 0, 0, 0, 0, 0, 1_300L))   // outside 0..3: nothing
        assertEquals(PressTiming.STAMP_BIT or 3, pt.stamp().first)
    }

    @Test
    fun touchPressIsAPressOnlyWhenAButtonGoesDown() {
        // a press (a button newly down) is what press -> shown measures; the stamp alone cannot show it, so the
        // press list is read through the tag path: a tag covering each sequence, then the frame shown
        val s = NativeControllerSender(java.net.InetAddress.getLoopbackAddress().hostAddress!!, 9)
        val pt = PressTiming { 2_000_000L }
        s.pressTiming = pt
        s.writePlayerState(0, TouchPadState.XUSB_A, 0, 0, 0, 0, 0, 0, 1_000L)   // seq 1: a press
        pt.stamp()
        s.writePlayerState(0, 0, 0, 0, 0, 0, 0, 0, 1_010L)                      // seq 2: a release, not a press
        pt.stamp()
        for ((seq, ts) in listOf(1 to 90_000L, 2 to 93_000L)) {
            pt.onAccessUnit(ts, 3_000_000L + seq)
            pt.onTag(java.nio.ByteBuffer.allocate(PressTiming.TAG_SIZE).order(java.nio.ByteOrder.LITTLE_ENDIAN).apply {
                put(byteArrayOf('P'.code.toByte(), 'H'.code.toByte(), 'F'.code.toByte(), '1'.code.toByte()))
                put(1.toByte()); put(0.toByte()); putShort(0)
                putInt(ts.toInt()); putShort(seq.toShort()); putShort(0)
                putLong(1); putLong(2); putLong(3); putLong(4); putLong(5)
            }.array(), PressTiming.TAG_SIZE)
            pt.onRendered(3_000_000L + seq, 3_050_000L)
        }
        assertEquals(listOf(3_050_000L - 1_000_000L), pt.pressToShownUs())
    }
}
