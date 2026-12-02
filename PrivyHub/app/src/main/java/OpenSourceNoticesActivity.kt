package com.safeiot.privyhub

import android.app.Activity
import android.os.Bundle
import android.widget.ScrollView
import android.widget.TextView

/** B288: the open-source licences screen, from the app's settings: the texts B287 gathered (assets/open_source_notices.txt). */
class OpenSourceNoticesActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val text = try {
            assets.open("open_source_notices.txt").bufferedReader().use { it.readText() }
        } catch (_: Exception) {
            "The licence texts are not in this build."
        }
        val view = TextView(this).apply {
            this.text = text
            textSize = 13f
            setPadding(48, 32, 48, 32)
            isFocusable = true   // a TV remote scrolls it
        }
        setContentView(ScrollView(this).apply { addView(view) })
    }
}
