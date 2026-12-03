package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * B303 (queue CN): "Use PrivyHub's own connection" in the app's settings, beside the Hub host, off by default and
 * stored with the settings. The property, when set, still decides; the report says which decided.
 */
class B303OwnConnectionSettingTest {
    @Test
    fun offAndNoPropertyIsFsBehaviour() {
        for (p in listOf(null, "", "  ")) {
            val c = OverlayInApp.decide(p, settingOn = false)
            assertEquals(0, c.mode)
            assertEquals(OverlayInApp.WHY_OFF, c.why)
        }
    }

    @Test
    fun theSettingOnIsValueOnesBehaviour() {
        val c = OverlayInApp.decide(null, settingOn = true)
        assertEquals(OverlayInApp.mode("1"), c.mode)
        assertEquals(OverlayInApp.WHY_SETTING, c.why)
        assertEquals(1, OverlayInApp.decide("", settingOn = true).mode)
    }

    @Test
    fun thePropertyWhenSetStillDecides() {
        for (on in listOf(false, true)) {
            assertEquals(OverlayInApp.ModeChoice(2, OverlayInApp.WHY_PROPERTY), OverlayInApp.decide("2", on))
            assertEquals(OverlayInApp.ModeChoice(1, OverlayInApp.WHY_PROPERTY), OverlayInApp.decide(" 1 ", on))
            // a sitting can force today's path with the setting on
            assertEquals(OverlayInApp.ModeChoice(0, OverlayInApp.WHY_PROPERTY), OverlayInApp.decide("0", on))
        }
    }

    @Test
    fun theSettingIsStoredWithTheHubHostOffByDefault() {
        val src = File("src/main/java/streaming/OverlayInApp.kt").readText()
        assertTrue(src.contains("const val PREF_OWN_CONNECTION = \"overlay_own_connection\""))
        assertTrue(src.contains(".getBoolean(PREF_OWN_CONNECTION, false)"))
        assertTrue(src.contains("PrivyHubIdentity.SETTINGS_PREFS"))   // the Hub host's own store
        assertEquals("Use PrivyHub's own connection", OverlayInApp.SETTING_LABEL)
    }

    @Test
    fun theDialogTheGateAndTheReportUseIt() {
        val main = File("src/main/java/MainActivity.kt").readText()
        val host = main.indexOf("hubHostInput,")
        val box = main.indexOf("ownConnectionCheckBox,")
        assertTrue("the box beside the Hub host", host > 0 && box > host && box - host < 900)
        assertTrue(main.contains("OverlayInApp.setSetting(this, ownConnectionCheckBox.isChecked)"))
        assertTrue(main.contains("private val overlayInApp: Boolean get() = com.safeiot.privyhub.streaming.OverlayInApp.enabledFor(this)"))
        val gate = File("src/main/java/streaming/OverlayInApp.kt").readText()
        assertTrue(gate.contains("val measure = OverlayInApp.decideFor(activity).mode == 2"))
        assertTrue(!Regex("enabledFromSystem\\(\\)|modeFromSystem\\(\\) ==").containsMatchIn(main))
        val nsa = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        assertTrue(nsa.contains("root.put(\"overlay_decided_by\", overlayDecided.why)"))
        assertTrue(!nsa.contains("OverlayInApp.enabledFromSystem()"))
    }
}
