package com.safeiot.privyhub.streaming

import android.util.TypedValue
import android.view.View
import android.widget.LinearLayout
import android.widget.TextView
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.widget.TextViewCompat

/**
 * G6-PHONE1: the main menu on the handheld screen. Made only once the handheld choice is on (never on the TV, which
 * has no touchscreen); it keeps every view's own values and puts them back when the choice is turned off.
 *  - [insets]: the root takes the system bars' insets (and a cutout's) as padding, so nothing is drawn under the
 *    status bar or the gesture bar on Android 15; off, the root's own padding and the insets passed on unchanged.
 *  - [compact]: the top bar's buttons share its width equally (the same gaps), text one line, shrinking from its own
 *    size only as far as needed (not below [HandheldGeometry.TOP_BAR_MIN_TEXT_SP]); the title is hidden.
 */
class HandheldMenuFit(
    private val root: View,
    private val title: View,
    private val buttons: List<TextView>,
) {
    private class Saved(
        val lp: LinearLayout.LayoutParams,
        val textPx: Float,
        val padStart: Int,
        val padEnd: Int,
        val minWidth: Int,
        val minimumWidth: Int,
        val maxLines: Int,
    )

    private val saved = buttons.map {
        Saved(
            LinearLayout.LayoutParams(it.layoutParams as LinearLayout.LayoutParams),
            it.textSize, it.paddingStart, it.paddingEnd, it.minWidth, it.minimumWidth, it.maxLines
        )
    }
    private val titleVisibility = title.visibility
    private val rootPad = intArrayOf(root.paddingLeft, root.paddingTop, root.paddingRight, root.paddingBottom)
    private var insetsOn = false
    private var compactOn = false

    init {
        ViewCompat.setOnApplyWindowInsetsListener(root) { v, insets ->
            if (!insetsOn) {
                v.setPadding(rootPad[0], rootPad[1], rootPad[2], rootPad[3])
                insets
            } else {
                val bars = insets.getInsets(
                    WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout()
                )
                v.setPadding(rootPad[0] + bars.left, rootPad[1] + bars.top, rootPad[2] + bars.right, rootPad[3] + bars.bottom)
                WindowInsetsCompat.CONSUMED
            }
        }
    }

    fun apply(insets: Boolean, compact: Boolean) {
        if (insetsOn != insets) {
            insetsOn = insets
            ViewCompat.requestApplyInsets(root)
        }
        if (compactOn == compact) return
        compactOn = compact
        title.visibility = if (compact) View.GONE else titleVisibility
        val dm = root.resources.displayMetrics
        val pad = TypedValue.applyDimension(
            TypedValue.COMPLEX_UNIT_DIP, HandheldGeometry.TOP_BAR_BUTTON_PAD_DP.toFloat(), dm
        ).toInt()
        val minPx = TypedValue.applyDimension(
            TypedValue.COMPLEX_UNIT_SP, HandheldGeometry.TOP_BAR_MIN_TEXT_SP.toFloat(), dm
        ).toInt()
        buttons.forEachIndexed { i, b ->
            val s = saved[i]
            if (compact) {
                b.layoutParams = LinearLayout.LayoutParams(0, s.lp.height, 1f).also {
                    it.marginStart = s.lp.marginStart
                    it.marginEnd = s.lp.marginEnd
                }
                b.minWidth = 0
                b.minimumWidth = 0
                b.setPaddingRelative(pad, b.paddingTop, pad, b.paddingBottom)
                b.maxLines = 1
                val maxPx = s.textPx.toInt()
                if (maxPx > minPx) {
                    TextViewCompat.setAutoSizeTextTypeUniformWithConfiguration(
                        b, minPx, maxPx, 1, TypedValue.COMPLEX_UNIT_PX
                    )
                }
            } else {
                TextViewCompat.setAutoSizeTextTypeWithDefaults(b, TextViewCompat.AUTO_SIZE_TEXT_TYPE_NONE)
                b.setTextSize(TypedValue.COMPLEX_UNIT_PX, s.textPx)
                b.layoutParams = LinearLayout.LayoutParams(s.lp)
                b.minWidth = s.minWidth
                b.minimumWidth = s.minimumWidth
                b.setPaddingRelative(s.padStart, b.paddingTop, s.padEnd, b.paddingBottom)
                b.maxLines = if (s.maxLines < 0) Int.MAX_VALUE else s.maxLines   // -1: none was set
            }
        }
    }
}
