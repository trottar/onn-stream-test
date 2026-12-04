package com.safeiot.privyhub.streaming

import android.util.TypedValue
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.LinearLayout
import android.widget.TextView
import androidx.core.widget.TextViewCompat

/**
 * G6-PHONE2: the menu's paused/resume bar stacked on the handheld screen when its row does not fit the width.
 * The same views are rearranged, nothing duplicated:
 *  - the title column, then the status text, full width;
 *  - the preview (its RESUME PLAYING label inside it) 4:3, centred;
 *  - SAVE · LOAD · (DISC) · END in one row sharing the width.
 * Made only on the handheld screen (never on the TV). [restore] puts every view's own values and places back;
 * B73's plan is restored before a stack and applies again after it.
 */
class HandheldPausedStack(
    private val bar: LinearLayout,
    private val title: View,
    private val status: TextView,
    private val preview: View,
    private val buttons: List<TextView>,
    private val disc: TextView,
) {
    private class SavedButton(
        val index: Int,
        val lp: LinearLayout.LayoutParams,
        val textPx: Float,
        val padStart: Int,
        val padEnd: Int,
        val minWidth: Int,
        val minimumWidth: Int,
        val maxLines: Int,
    )

    private var stacked = false
    private var row: LinearLayout? = null
    private var savedOrientation = 0
    private var savedBarHeight = 0
    private var savedTitle: LinearLayout.LayoutParams? = null
    private var savedStatus: LinearLayout.LayoutParams? = null
    private var savedPreview: LinearLayout.LayoutParams? = null
    private var savedButtons: List<SavedButton> = emptyList()
    private var savedDiscText: CharSequence? = null

    private fun px(unit: Int, value: Float): Int =
        TypedValue.applyDimension(unit, value, bar.resources.displayMetrics).toInt()

    fun apply(previewWidthDp: Int, previewHeightDp: Int, discLabel: String) {
        if (stacked) {
            disc.text = discLabel
            return
        }
        savedOrientation = bar.orientation
        savedBarHeight = bar.layoutParams.height
        savedTitle = LinearLayout.LayoutParams(title.layoutParams as LinearLayout.LayoutParams)
        savedStatus = LinearLayout.LayoutParams(status.layoutParams as LinearLayout.LayoutParams)
        savedPreview = LinearLayout.LayoutParams(preview.layoutParams as LinearLayout.LayoutParams)
        savedButtons = buttons.map {
            SavedButton(
                bar.indexOfChild(it), LinearLayout.LayoutParams(it.layoutParams as LinearLayout.LayoutParams),
                it.textSize, it.paddingStart, it.paddingEnd, it.minWidth, it.minimumWidth, it.maxLines
            )
        }
        savedDiscText = disc.text

        val dp = TypedValue.COMPLEX_UNIT_DIP
        val gap = px(dp, PausedBar.STACK_GAP_DP.toFloat())
        bar.orientation = LinearLayout.VERTICAL
        bar.layoutParams = bar.layoutParams.apply { height = ViewGroup.LayoutParams.WRAP_CONTENT }
        title.layoutParams = LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
        status.layoutParams = LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
        preview.layoutParams = LinearLayout.LayoutParams(
            px(dp, previewWidthDp.toFloat()), px(dp, previewHeightDp.toFloat())
        ).also {
            it.gravity = Gravity.CENTER_HORIZONTAL
            it.topMargin = gap
        }

        val r = LinearLayout(bar.context).apply { orientation = LinearLayout.HORIZONTAL }
        val pad = px(dp, HandheldGeometry.TOP_BAR_BUTTON_PAD_DP.toFloat())
        val minPx = px(TypedValue.COMPLEX_UNIT_SP, HandheldGeometry.TOP_BAR_MIN_TEXT_SP.toFloat())
        buttons.forEachIndexed { i, b ->
            val s = savedButtons[i]
            bar.removeView(b)
            r.addView(b, LinearLayout.LayoutParams(0, s.lp.height, 1f).also { it.marginStart = s.lp.marginStart })
            b.minWidth = 0
            b.minimumWidth = 0
            b.setPaddingRelative(pad, b.paddingTop, pad, b.paddingBottom)
            b.maxLines = 1
            val maxPx = s.textPx.toInt()
            if (maxPx > minPx) {
                TextViewCompat.setAutoSizeTextTypeUniformWithConfiguration(b, minPx, maxPx, 1, TypedValue.COMPLEX_UNIT_PX)
            }
        }
        disc.text = discLabel
        bar.addView(r, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT).also {
            it.topMargin = gap
        })
        row = r
        stacked = true
    }

    fun restore() {
        if (!stacked) return
        val r = row ?: return
        bar.removeView(r)
        // back to their places in index order (each saved index was taken with the earlier ones in place)
        buttons.indices.sortedBy { savedButtons[it].index }.forEach { i ->
            val b = buttons[i]
            val s = savedButtons[i]
            r.removeView(b)
            TextViewCompat.setAutoSizeTextTypeWithDefaults(b, TextViewCompat.AUTO_SIZE_TEXT_TYPE_NONE)
            b.setTextSize(TypedValue.COMPLEX_UNIT_PX, s.textPx)
            b.minWidth = s.minWidth
            b.minimumWidth = s.minimumWidth
            b.setPaddingRelative(s.padStart, b.paddingTop, s.padEnd, b.paddingBottom)
            b.maxLines = if (s.maxLines < 0) Int.MAX_VALUE else s.maxLines   // -1: none was set
            bar.addView(b, s.index.coerceAtMost(bar.childCount), LinearLayout.LayoutParams(s.lp))
        }
        disc.text = savedDiscText
        title.layoutParams = LinearLayout.LayoutParams(savedTitle!!)
        status.layoutParams = LinearLayout.LayoutParams(savedStatus!!)
        preview.layoutParams = LinearLayout.LayoutParams(savedPreview!!)
        bar.layoutParams = bar.layoutParams.apply { height = savedBarHeight }
        bar.orientation = savedOrientation
        row = null
        stacked = false
    }
}
