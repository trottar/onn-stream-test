package com.safeiot.privyhub

import android.content.Context
import android.view.View
import android.view.ViewGroup
import android.widget.ScrollView

/**
 * B308 (queue CO): the settings window on a TV. On the onn (1920x1080) Cancel and Save sat below the screen: the
 * window's custom panel took every pixel the rows asked for and left the buttons none. The rows now sit in a scroll
 * view whose height is bounded by [maxRowsHeightPx], so the title, the message and the buttons always fit; every row
 * is chained for the D-pad ([chainFocus]); the keyboard opens only when a field is chosen (MainActivity).
 */
object SettingsLayout {
    /** dp kept for the window's title, message, buttons and margins around the rows. */
    const val RESERVED_DP = 230
    /** The rows' height never goes under this (a tiny screen scrolls a little more). */
    const val MIN_ROWS_DP = 96

    /** The rows' maximum height in px for a screen [screenHeightPx] high at [density] px per dp. */
    fun maxRowsHeightPx(screenHeightPx: Int, density: Float): Int {
        val d = if (density > 0f) density else 1f
        val reserved = (RESERVED_DP * d).toInt()
        val floor = (MIN_ROWS_DP * d).toInt()
        return maxOf(floor, screenHeightPx - reserved)
    }

    /** A scroll view no taller than [maxPx]. */
    class BoundedScrollView(context: Context, private val maxPx: Int) : ScrollView(context) {
        override fun onMeasure(widthMeasureSpec: Int, heightMeasureSpec: Int) {
            val mode = MeasureSpec.getMode(heightMeasureSpec)
            val size = MeasureSpec.getSize(heightMeasureSpec)
            val bound = if (mode == MeasureSpec.UNSPECIFIED) maxPx else minOf(maxPx, size)
            super.onMeasure(widthMeasureSpec, MeasureSpec.makeMeasureSpec(bound, MeasureSpec.AT_MOST))
        }
    }

    /** The window's Cancel (AlertDialog's negative button), below the last row. */
    const val BUTTONS_BELOW_ID = android.R.id.button2

    /**
     * The rows' order for the D-pad: each focusable row's down is the next, its up the one before; the last row's down
     * is the window's Cancel (at 1080 px and 320 dpi, and at 720 px, down from the last row stayed in the rows).
     */
    fun chainFocus(rows: ViewGroup) {
        val f = (0 until rows.childCount).map { rows.getChildAt(it) }.filter { it.isFocusable && it.visibility == View.VISIBLE }
        for (v in f) if (v.id == View.NO_ID) v.id = View.generateViewId()
        for (i in f.indices) {
            f[i].nextFocusDownId = if (i + 1 < f.size) f[i + 1].id else BUTTONS_BELOW_ID
            if (i > 0) f[i].nextFocusUpId = f[i - 1].id
        }
        // a scroll view whose rows overflow keeps a down press for scrolling: the last row moves on by itself
        f.lastOrNull()?.setOnKeyListener { v, keyCode, event ->
            if (keyCode != android.view.KeyEvent.KEYCODE_DPAD_DOWN || event.action != android.view.KeyEvent.ACTION_DOWN) {
                false
            } else {
                v.rootView.findViewById<View>(BUTTONS_BELOW_ID)?.requestFocus() ?: false
            }
        }
    }
}
