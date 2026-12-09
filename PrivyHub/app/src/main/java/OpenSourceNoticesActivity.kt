package com.safeiot.privyhub

import android.app.Activity
import android.os.Bundle
import android.widget.ScrollView
import android.widget.TextView

/** B288: the open-source licences screen, from the app's settings: the texts B287 gathered (assets/open_source_notices.txt). */
class OpenSourceNoticesActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        com.safeiot.privyhub.streaming.LookAndroid.applyTheme(this)   // B440 (queue DQ): dark always (0: as before)
        super.onCreate(savedInstanceState)
        val text = try {
            assets.open("open_source_notices.txt").bufferedReader().use { it.readText() }
        } catch (_: Exception) {
            "The licence texts are not in this build."
        }
        // B439 (queue DQ): the app's own typeface, Inter (SIL Open Font License 1.1), ships with its licence text
        val inter = try {
            assets.open("inter_license_ofl.txt").bufferedReader().use { it.readText() }
        } catch (_: Exception) {
            ""
        }
        val view = TextView(this).apply {
            this.text = if (inter.isEmpty()) text else text + "\n\n" + INTER_HEAD + inter
            textSize = 13f
            setPadding(48, 32, 48, 32)
            isFocusable = true   // a TV remote scrolls it
        }
        setContentView(ScrollView(this).apply { addView(view) })
        com.safeiot.privyhub.streaming.LookAndroid.keepStyled(view)   // B441: Inter (0: nothing)
    }

    companion object {
        /** B439: the heading the typeface's licence stands under on this screen. */
        const val INTER_HEAD = "========================================================================\n" +
            "Inter (the app's typeface) — SIL Open Font License 1.1\n" +
            "========================================================================\n"
    }
}
