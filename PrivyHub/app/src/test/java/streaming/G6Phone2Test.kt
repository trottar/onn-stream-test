package com.safeiot.privyhub.streaming

import java.awt.Font
import java.awt.font.FontRenderContext
import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * G6-PHONE2: the menu's paused/resume bar on the handheld screen stacks (status; the preview with RESUME PLAYING;
 * SAVE · LOAD · (DISC) · END sharing the width) when its row does not fit. The phone upright 384 dp, the tablet 800 dp.
 */
class G6Phone2Test {

    private val phone = 384
    private val tablet = 800

    private fun row(four: Boolean, w: Int) = PausedBar.layout(PausedBar.plan(true, four, w), w)

    private fun show(tag: String, spans: List<PausedBar.Span>) =
        println("G6-PHONE2 $tag: " + spans.joinToString(" ") { "${it.name} ${it.left}-${it.right}" })

    private fun showStack(tag: String, s: PausedBar.Stack) =
        println("G6-PHONE2 $tag: preview ${s.previewWidthDp}x${s.previewHeightDp}, button %.1f; ".format(s.buttonWidthDp) +
            s.spans.joinToString(" ") { "${it.name} %.1f-%.1f".format(it.left, it.right) })

    @Test fun thePhonesRowDoesNotFitAndTheStackIsChosen() {
        for (four in listOf(false, true)) {
            val spans = row(four, phone)
            show("row ${if (four) 4 else 3} buttons at $phone dp (before)", spans)
            assertTrue(spans.last().right > phone)
            assertTrue(spans.first { it.name == "SAVE" }.left > phone)          // the buttons start off the screen
            assertTrue(PausedBar.stacks(true, PausedBar.plan(true, four, phone), phone, 0))
        }
        // three buttons: status 24-304, preview 312-496, END ends at 840
        assertEquals(840, row(false, phone).last().right)
        assertEquals(312, row(false, phone).first { it.name == "preview" }.left)
    }

    @Test fun everyPartOfThePhonesStackIsOnScreen() {
        for (four in listOf(false, true)) {
            val s = PausedBar.stack(four, phone, 0)
            showStack("stack ${if (four) 4 else 3} buttons at $phone dp (after)", s)
            for (sp in s.spans) {
                assertTrue("$sp", sp.left >= 0f && sp.right <= phone + 0.01f)
            }
            assertEquals(if (four) 6 else 5, s.spans.size)
            // the preview 4:3, centred, no taller than the bound, no wider than the bar's inner width (340)
            assertEquals(200, s.previewWidthDp)
            assertEquals(150, s.previewHeightDp)
            assertEquals(s.previewWidthDp * 3, s.previewHeightDp * 4)
            val p = s.spans.first { it.name == "preview" }
            assertEquals(phone / 2f, (p.left + p.right) / 2f, 2.01f)
        }
        // four buttons share 340 dp: (340 - 4 x 8) / 4 = 77 dp each; three: (340 - 24) / 3 = 105.3
        assertEquals(77f, PausedBar.stack(true, phone, 0).buttonWidthDp, 0.01f)
        assertEquals(105.33f, PausedBar.stack(false, phone, 0).buttonWidthDp, 0.01f)
        // with side insets the stack narrows and stays inside
        val s = PausedBar.stack(true, phone, 48)
        assertTrue(s.spans.all { it.left >= 24f && it.right <= phone - 24 + 0.01f })
    }

    @Test fun theLabelsFitTheStackedButtons() {
        // the widest Android-plausible bold face on the hub (DejaVu Sans Bold) at the buttons' own 13 sp,
        // plus the compact 4-dp text padding each side: shrinking is not needed at 384 dp
        val f = File("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
        val base = if (f.isFile) Font.createFont(Font.TRUETYPE_FONT, f) else Font(Font.SANS_SERIF, Font.BOLD, 1)
        val font = base.deriveFont(Font.BOLD, 13f)
        val bw = PausedBar.stack(true, phone, 0).buttonWidthDp
        for (label in listOf("SAVE", "LOAD", PausedBar.FIT_DISC_LABEL, "END")) {
            val need = font.getStringBounds(label, FontRenderContext(null, true, true)).width + 2 * HandheldGeometry.TOP_BAR_BUTTON_PAD_DP
            println("G6-PHONE2 label \"$label\" needs %.1f dp of %.1f".format(need, bw))
            assertTrue("$label $need", need <= bw)
        }
        assertEquals("DISC", PausedBar.FIT_DISC_LABEL)
    }

    @Test fun theTabletIsWhateverTheModelSaysAndOnScreenEitherWay() {
        // three buttons: END ends at 840 > 800, so the tablet had the fault too and stacks
        val three = row(false, tablet)
        show("row 3 buttons at $tablet dp (before)", three)
        assertEquals(840, three.last().right)
        assertTrue(PausedBar.stacks(true, PausedBar.plan(true, false, tablet), tablet, 0))
        val s3 = PausedBar.stack(false, tablet, 0)
        showStack("stack 3 buttons at $tablet dp (after)", s3)
        assertTrue(s3.spans.all { it.left >= 0f && it.right <= tablet + 0.01f })
        // four buttons: B73's plan fits (END ends at 728), the row stays
        val four = row(true, tablet)
        show("row 4 buttons at $tablet dp (B73's plan; stays)", four)
        assertEquals(728, four.last().right)
        assertFalse(PausedBar.stacks(true, PausedBar.plan(true, true, tablet), tablet, 0))
        assertTrue(four.all { it.left >= 0 && it.right <= tablet })
    }

    @Test fun withoutTheHandheldChoiceTheBarIsTodaysAtEveryWidth() {
        for (w in listOf(320, 384, 600, 800, 960, 1280, 1920)) {
            for (four in listOf(false, true)) {
                for (fit in listOf(false, true)) {
                    assertFalse(PausedBar.stacks(false, PausedBar.plan(fit, four, w), w, 0))
                }
            }
        }
        // B73's plan unchanged: the onn's four buttons end at 880, three are today's
        assertEquals(PausedBar.TODAY, PausedBar.plan(true, false, 960))
        assertEquals(880, PausedBar.layout(PausedBar.plan(true, true, 960), 960).last().right)
        assertEquals(PausedBar.TODAY.copy(fourButtons = true), PausedBar.plan(false, true, 960))
    }

    @Test fun theHooksAndResumePlaying() {
        val main = File("src/main/java/MainActivity.kt").readText()
        // the stack is tried only with the handheld choice; otherwise B73's code runs as today
        assertTrue(main.contains("        if (!useHandheldGameScreen()) {\n            handheldPausedStack?.restore()\n            return false\n        }"))
        assertTrue(main.contains("        if (applyHandheldPausedStack(fourButtons)) {\n            return\n        }"))
        assertTrue(main.contains("        handheldPausedStack?.restore()\n\n        if (!pausedBarApplied) {"))
        // RESUME PLAYING is a child of the preview host, which the stack moves whole (it moves only the buttons)
        assertTrue(main.contains("previewPlayerHost.addView(\n            gameSessionPreviewLabel,"))
        val st = File("src/main/java/streaming/HandheldPausedStack.kt").readText()
        assertEquals(1, Regex("bar\\.removeView\\(b\\)").findAll(st).count())
        assertFalse(st.contains("preview.parent") || st.contains("removeView(preview"))
        // nothing duplicated: no new Button or TextView is made
        assertFalse(Regex("\\b(Button|TextView|ImageView|FrameLayout)\\(").containsMatchIn(st))
        // the TV's bar: the layout's now-playing row as before (116 dp, horizontal, 280 dp status, 184 x 104 preview)
        val xml = File("src/main/res/layout/activity_main.xml").readText()
        val bar = xml.substringAfter("android:id=\"@+id/now_playing_bar\"").substringBefore("<!-- Dynamic nested source page -->")
        assertTrue(bar.contains("android:layout_height=\"116dp\"") && bar.contains("android:orientation=\"horizontal\""))
        assertTrue(bar.contains("android:layout_width=\"280dp\"") && bar.contains("android:layout_width=\"184dp\""))
    }
}
