package com.safeiot.privyhub.streaming

import android.content.pm.ActivityInfo
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * B420: a pad arriving, leaving or re-pairing never takes the game's screen away (`debug.privyhub.pad_keeps_surface`,
 * on unless `0`); a surface lost for any other reason is B32's one rebuild on the surface that comes back.
 */
class B420PadKeepsSurfaceTest {

    private val keyboard = ActivityInfo.CONFIG_KEYBOARD
    private val keyboardHidden = ActivityInfo.CONFIG_KEYBOARD_HIDDEN
    private val navigation = ActivityInfo.CONFIG_NAVIGATION

    @Test
    fun onUnlessZero() {
        assertTrue(PadKeepsSurface.parse(null))
        assertTrue(PadKeepsSurface.parse(""))
        assertTrue(PadKeepsSurface.parse("   "))
        assertTrue(PadKeepsSurface.parse("junk"))
        assertTrue(PadKeepsSurface.parse("1"))
        assertTrue(PadKeepsSurface.parse("off"))   // only "0" turns it off
        assertTrue(PadKeepsSurface.parse("00"))
        assertFalse(PadKeepsSurface.parse("0"))
        assertFalse(PadKeepsSurface.parse(" 0 "))
        // on the JVM there is no android.os.SystemProperties: absent, so on
        assertTrue(PadKeepsSurface.fromSystem())
    }

    @Test
    fun theBitsAreAndroids() {
        assertEquals(keyboard, PadKeepsSurface.CONFIG_KEYBOARD)
        assertEquals(keyboardHidden, PadKeepsSurface.CONFIG_KEYBOARD_HIDDEN)
        assertEquals(navigation, PadKeepsSurface.CONFIG_NAVIGATION)
        assertEquals(keyboard or keyboardHidden or navigation, PadKeepsSurface.PAD_CONFIG)
    }

    /** The stream screen as the activity runs it: a pad's change goes through the rule, a surface loss through B32. */
    private class Screen(val on: Boolean) {
        val hold = SurfaceHold(12_000L)
        var surface: String? = "s1"
        var decoders = 0
        var recreated = 0
        var sessionsStarted = 0

        init { start() }

        fun start() { sessionsStarted++; decoders++; hold.onDecoderBuilt() }

        fun configChange(diff: Int) {
            when (PadKeepsSurface.onConfigChange(on, diff)) {
                PadKeepsSurface.Action.NONE, PadKeepsSurface.Action.KEEP -> Unit
                PadKeepsSurface.Action.RECREATE -> {
                    // as before: the activity destroyed (its surface and decoder go), a new instance starts again
                    recreated++; surface = "s2"; start()
                }
            }
        }
    }

    @Test
    fun aPadArrivingLeavingOrRePairingKeepsTheSurface() {
        val s = Screen(on = true)
        s.hold.onDevice("added", SurfaceHold.SOURCE_GAMEPAD)
        s.configChange(navigation)                       // a pad with a d-pad arrives
        s.configChange(keyboard or keyboardHidden)       // its keyboard part arrives
        s.configChange(navigation or keyboard)           // it leaves
        s.configChange(keyboard or keyboardHidden or navigation)   // it re-pairs
        assertEquals("s1", s.surface)
        assertEquals(0, s.recreated)
        assertEquals(1, s.sessionsStarted)
        assertEquals(1, s.decoders)
        assertEquals(0L, s.hold.losses)
        assertFalse(s.hold.holding)
        assertEquals(1L, s.hold.reportFields()["decoders_built"])
        for (d in listOf(navigation, keyboard, keyboardHidden, keyboard or keyboardHidden or navigation)) {
            assertEquals(PadKeepsSurface.Action.KEEP, PadKeepsSurface.onConfigChange(true, d))
        }
    }

    @Test
    fun zeroIsTheOldRecreation() {
        val s = Screen(on = false)
        s.configChange(navigation)
        assertEquals(1, s.recreated)
        assertEquals(2, s.sessionsStarted)
        for (d in listOf(navigation, keyboard, keyboardHidden, keyboard or ActivityInfo.CONFIG_SCREEN_SIZE)) {
            assertEquals(PadKeepsSurface.Action.RECREATE, PadKeepsSurface.onConfigChange(false, d))
        }
    }

    @Test
    fun otherChangesAreNotAPads() {
        // a change the manifest does not declare never reaches onConfigurationChanged as a pad's; delivered ones
        // (e.g. the window's bounds) are left to the default, on and off
        for (on in listOf(true, false)) {
            for (d in listOf(0, ActivityInfo.CONFIG_ORIENTATION, ActivityInfo.CONFIG_SCREEN_SIZE,
                    ActivityInfo.CONFIG_UI_MODE, 0x20000000 /* window configuration */)) {
                assertEquals(PadKeepsSurface.Action.NONE, PadKeepsSurface.onConfigChange(on, d))
            }
        }
    }

    @Test
    fun aRealSurfaceLossIsOneRebuildFromTheFirstFrame() {
        var now = 1_000L
        val h = SurfaceHold(12_000L) { now }
        h.onDecoderBuilt()                         // the start's decoder
        now += 3_000L
        h.onDevice("changed", SurfaceHold.SOURCE_KEYBOARD)   // the 12-08 row: a keyboard-class change, then the loss
        now += 750L
        h.onSurfaceLost(20L, true)                 // the decoder closed with its surface
        h.onDecoderClosed(268L)
        assertTrue(h.holding)
        now += 9_095L
        assertTrue(h.onSurfaceBack())              // the same session continues: no new start
        // the held age reaches the stall signal until the rebuilt decoder shows its first frame
        assertEquals(20L + 9_095L, h.stallAgeMs(now, 0L))
        h.onDecoderBuilt()                         // one decoder, built at the hub's next parameter sets / key frame
        now += 158L
        assertNull(h.stallAgeMs(now, 1L))          // the first frame: the real age again
        val f = h.reportFields()
        assertEquals(1L, f["losses"])
        assertEquals(1L, f["held"])
        assertEquals(0L, f["restarted"])
        assertEquals(2L, f["decoders_built"])
        val row = java.net.URLDecoder.decode(h.query().removePrefix("&surface_lost="), "UTF-8")
        assertTrue(row, row.contains("\"reason\":\"input_device\""))
        assertTrue(row, row.contains("\"outcome\":\"held\""))
        assertTrue(row, row.contains("\"away_ms\":9095"))
        assertTrue(row, row.contains("\"first_frame_ms\":158"))
    }

    @Test
    fun theStreamScreensDeclareThePadsChanges() {
        val manifest = File("src/main/AndroidManifest.xml").readText()
        for (name in listOf(".streaming.NativeStreamActivity", ".streaming.HandheldStreamActivity")) {
            val start = manifest.indexOf("android:name=\"$name\"")
            assertTrue(name, start > 0)
            val element = manifest.substring(manifest.lastIndexOf("<activity", start), manifest.indexOf(">", start))
            val m = Regex("android:configChanges=\"([^\"]*)\"").find(element)
            val declared = m?.groupValues?.get(1)?.split("|")?.toSet().orEmpty()
            assertEquals(name, setOf("keyboard", "keyboardHidden", "navigation"), declared)
        }
        // the activity hands the change to the rule, and re-creates only on its word
        val src = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        assertTrue(src.contains("override fun onConfigurationChanged("))
        assertTrue(src.contains("PadKeepsSurface.onConfigChange(padKeepsSurface, diff)"))
        assertTrue(src.contains("PadKeepsSurface.Action.RECREATE -> {"))
    }
}
