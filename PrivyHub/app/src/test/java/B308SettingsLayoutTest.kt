package com.safeiot.privyhub

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/** B308 (queue CO): the settings window fits the TV: the rows scroll, the buttons stay on screen. */
class B308SettingsLayoutTest {

    @Test fun the_rows_leave_room_for_title_message_and_buttons() {
        // the onn: 1080 px at its density (2.0); the emulator at the TV's size at 213 dpi; the tablet 2000 px at 2.0
        for ((h, d) in listOf(1080 to 2.0f, 1080 to 1.33125f, 1080 to 1.5f, 2000 to 2.0f, 720 to 1.33125f)) {
            val rows = SettingsLayout.maxRowsHeightPx(h, d)
            assertTrue("$h@$d", rows + (SettingsLayout.RESERVED_DP * d).toInt() <= h)
            assertTrue("$h@$d", rows >= (SettingsLayout.MIN_ROWS_DP * d).toInt())
        }
        // a screen too small for the reserve keeps the floor (it scrolls more)
        assertEquals((SettingsLayout.MIN_ROWS_DP * 2f).toInt(), SettingsLayout.maxRowsHeightPx(300, 2f))
        assertEquals(SettingsLayout.maxRowsHeightPx(1080, 1f), SettingsLayout.maxRowsHeightPx(1080, 0f))
    }

    @Test fun the_dialog_scrolls_hides_the_keyboard_and_chains_the_rows() {
        val main = File("src/main/java/MainActivity.kt").readText()
        assertTrue(Regex("\\.setView\\(\\s*(//[^\\n]*\\n\\s*)?settingsScroll\\(container\\)").containsMatchIn(main))
        assertTrue(main.contains("SOFT_INPUT_STATE_ALWAYS_HIDDEN"))
        assertTrue(main.contains("setSoftInputMode(SETTINGS_SOFT_INPUT)"))
        val fn = main.substringAfter("private fun settingsScroll(").substringBefore("\n    }")
        assertTrue(fn.contains("SettingsLayout.chainFocus("))
        assertTrue(fn.contains("SettingsLayout.BoundedScrollView("))
        assertTrue(fn.contains("SettingsLayout.maxRowsHeightPx("))
        // the last row's down reaches the window's buttons
        val lay = File("src/main/java/SettingsLayout.kt").readText()
        assertTrue(lay.contains("f[i].nextFocusDownId = if (i + 1 < f.size) f[i + 1].id else BUTTONS_BELOW_ID"))
        assertTrue(lay.contains("const val BUTTONS_BELOW_ID = android.R.id.button2"))
        assertTrue(lay.contains("v.rootView.findViewById<View>(BUTTONS_BELOW_ID)?.requestFocus()"))
        assertTrue(main.contains(".setNegativeButton("))
    }
}
