package com.safeiot.privyhub.streaming

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * G6-PHONE1: the phone's upright menu in one column, its top bar fitting the width, clear of the system bars; only
 * behind the handheld choice. The phone 384 x 853 dp (Android 15), the tablet 800 x 1333 dp (Android 13), the TV 960 dp.
 */
class G6Phone1Test {

    private val phone = 384
    private val tablet = 800

    // the widest of three bold sans faces measured on the hub (fontTools, advance widths): "SETTINGS" is 4.746 em in
    // Noto Sans Bold and 5.000 em in Liberation Sans Bold (Arial's metrics); Roboto's is between. DejaVu (5.518) is not
    // an Android face. Above this bound the text shrinks (auto-size) rather than cut off.
    private val settingsEm = 5.0f

    @Test fun oneColumnOnThePhoneTwoOnTheTablet() {
        assertEquals(648, HandheldGeometry.CATALOG_TWO_COLUMN_DP)
        assertEquals(1, HandheldGeometry.catalogColumns(handheld = true, touchscreen = true, widthDp = phone, tvGuideList = false))
        assertEquals(2, HandheldGeometry.catalogColumns(handheld = true, touchscreen = true, widthDp = tablet, tvGuideList = false))
        // the phone on its side (853 dp) fits two 300-dp cards
        assertEquals(2, HandheldGeometry.catalogColumns(handheld = true, touchscreen = true, widthDp = 853, tvGuideList = false))
        assertEquals(1, HandheldGeometry.catalogColumns(handheld = true, touchscreen = true, widthDp = 647, tvGuideList = false))
        assertEquals(2, HandheldGeometry.catalogColumns(handheld = true, touchscreen = true, widthDp = 648, tvGuideList = false))
    }

    @Test fun withoutTheHandheldChoiceTodaysColumns() {
        for (w in listOf(phone, tablet, 960, 1333)) {
            assertEquals(3, HandheldGeometry.catalogColumns(handheld = false, touchscreen = true, widthDp = w, tvGuideList = false))
            assertEquals(3, HandheldGeometry.catalogColumns(handheld = false, touchscreen = false, widthDp = w, tvGuideList = false))
            assertEquals(3, HandheldGeometry.catalogColumns(handheld = true, touchscreen = false, widthDp = w, tvGuideList = false))
            assertEquals(1, HandheldGeometry.catalogColumns(handheld = false, touchscreen = false, widthDp = w, tvGuideList = true))
        }
    }

    @Test fun oneCardFitsTheScreenLessTheMargins() {
        val card = HandheldGeometry.catalogCardWidthDp(1, phone)
        assertEquals(phone - 36, card)                      // 348 dp
        assertTrue(card + 2 * HandheldGeometry.CATALOG_SIDE_DP <= phone)
        // two and three columns keep their 300 dp, and two of them fit from 648 dp
        assertEquals(300, HandheldGeometry.catalogCardWidthDp(2, tablet))
        assertEquals(300, HandheldGeometry.catalogCardWidthDp(3, 960))
        assertTrue(2 * (300 + 12) + 24 <= HandheldGeometry.CATALOG_TWO_COLUMN_DP)
    }

    @Test fun theTopBarsButtonsFitThePhone() {
        assertTrue(HandheldGeometry.compactTopBar(handheld = true, touchscreen = true, widthDp = phone))
        assertFalse(HandheldGeometry.compactTopBar(handheld = true, touchscreen = true, widthDp = tablet))
        assertFalse(HandheldGeometry.compactTopBar(handheld = false, touchscreen = true, widthDp = phone))
        assertFalse(HandheldGeometry.compactTopBar(handheld = false, touchscreen = false, widthDp = 960))
        // BACK, REFRESH, SETTINGS and STOP (always shown) share 384 dp: 80.5 dp each, 72.5 dp for text
        val each = HandheldGeometry.topBarButtonWidthDp(phone, 4)
        assertEquals(80.5f, each, 0.01f)
        assertTrue(4 * each + 3 * HandheldGeometry.TOP_BAR_GAP_DP + 2 * HandheldGeometry.TOP_BAR_PADDING_DP <= phone + 0.01f)
        // SETTINGS at its own 14 sp fits whole on one line: no shrinking needed at 384 dp
        assertTrue(settingsEm * 14f <= HandheldGeometry.topBarTextRoomDp(phone, 4))
        // the auto-size floor is under the 14 sp, so a wider face or a larger font scale shrinks rather than cuts
        assertTrue(HandheldGeometry.TOP_BAR_MIN_TEXT_SP < 14)
        // today's fixed widths overflowed the phone: 32 + 104 + 112 + 122 + 104 + 30 = 504 dp > 384
        assertTrue(32 + 104 + 112 + 122 + 104 + 30 > phone)
    }

    @Test fun insetsOnlyOnTheHandheldScreen() {
        assertTrue(HandheldGeometry.menuTakesSystemBarInsets(handheld = true, touchscreen = true))
        assertFalse(HandheldGeometry.menuTakesSystemBarInsets(handheld = false, touchscreen = true))
        assertFalse(HandheldGeometry.menuTakesSystemBarInsets(handheld = true, touchscreen = false))
        assertFalse(HandheldGeometry.menuTakesSystemBarInsets(handheld = false, touchscreen = false))
        val fit = File("src/main/java/streaming/HandheldMenuFit.kt").readText()
        assertTrue(fit.contains("if (!insetsOn) {\n                v.setPadding(rootPad[0], rootPad[1], rootPad[2], rootPad[3])\n                insets"))
        assertTrue(fit.contains("WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout()"))
    }

    @Test fun theTvMenuIsUnchanged() {
        // the TV's columns: 3, the guide list 1
        assertEquals(3, HandheldGeometry.catalogColumns(handheld = false, touchscreen = false, widthDp = 960, tvGuideList = false))
        // its top bar's widths and gaps as in the layout (16 dp padding; 104 / 112 / 122 / 104 dp; 10 dp gaps)
        val xml = File("src/main/res/layout/activity_main.xml").readText()
        val bar = xml.substringAfter("android:id=\"@+id/top_control_bar\"").substringBefore("</LinearLayout>")
        assertTrue(bar.contains("android:paddingStart=\"16dp\"") && bar.contains("android:paddingEnd=\"16dp\""))
        for (w in listOf("104dp", "112dp", "122dp")) assertTrue(w, bar.contains("android:layout_width=\"$w\""))
        assertEquals(2, Regex("android:layout_width=\"104dp\"").findAll(bar).count())
        assertEquals(3, Regex("android:layout_marginEnd=\"10dp\"").findAll(bar).count())
        assertFalse(xml.contains("fitsSystemWindows"))
        // MainActivity: the fit is made only with the handheld choice; the card's width is today's 300 dp otherwise
        val main = File("src/main/java/MainActivity.kt").readText()
        assertTrue(main.contains("val handheld = useHandheldGameScreen()\n        if (!handheld && handheldMenuFit == null) return"))
        assertTrue(main.contains("} else if (sourceGrid.columnCount == 1 && useHandheldGameScreen()) {"))
        assertTrue(main.contains("        } else {\n            layoutParams.width =\n                dp(300)\n        }"))
        // no insets listener anywhere else in the menu
        assertEquals(1, Regex("setOnApplyWindowInsetsListener").findAll(fit()).count())
        assertFalse(main.contains("setOnApplyWindowInsetsListener"))
        // the handheld choice needs a touchscreen (the onn has none)
        assertTrue(main.contains("private fun useHandheldGameScreen(): Boolean =\n        hasTouchscreen() &&"))
    }

    private fun fit() = File("src/main/java/streaming/HandheldMenuFit.kt").readText()
}
