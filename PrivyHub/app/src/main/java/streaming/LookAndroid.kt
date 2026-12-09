package com.safeiot.privyhub.streaming

import android.animation.AnimatorInflater
import android.app.Activity
import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RectF
import android.graphics.Typeface
import android.text.SpannableStringBuilder
import android.text.Spanned
import android.text.TextPaint
import android.text.style.ForegroundColorSpan
import android.text.style.MetricAffectingSpan
import android.text.style.ReplacementSpan
import android.view.View
import android.view.ViewGroup
import android.view.ViewTreeObserver
import android.widget.Button
import android.widget.TextView
import androidx.core.content.res.ResourcesCompat
import com.safeiot.privyhub.R

/**
 * Queue DQ (under `debug.privyhub.look`, on unless `0`): [Look]'s rules applied to the views. Every entry here returns
 * what the build before this queue used when the look is off, and touches nothing ([on] false): no theme set, no
 * listener added, no view restyled. Nothing here sets a click, key or focus listener or moves the focus: the look
 * draws, the code's controls act as before.
 */
object LookAndroid {
    /** Read once a process (the same answer for every screen of the run). */
    val on: Boolean by lazy { Look.fromSystem() }

    // ---- B440: dark always ---------------------------------------------------------------------------------------
    /** Before the activity's super.onCreate: the look's one dark theme (the look off: the manifest's, as before). */
    fun applyTheme(activity: Activity) {
        if (on) activity.setTheme(if (gradient) R.style.Theme_PrivyHub_Look_Gradient else R.style.Theme_PrivyHub_Look)
    }

    /** B449 (queue DS): the tiles line up (only with the look on; `debug.privyhub.tiles_even` 0 = queue DR's tiles). */
    val tilesEven: Boolean by lazy { TilesEven.active(on, TilesEven.fromSystem()) }

    /** B451 (queue DT): no arrow on any tile (only with the even tiles; `debug.privyhub.tiles_plain` 0 = queue DS's arrow). */
    val tilesPlain: Boolean by lazy { TilesPlain.active(tilesEven, TilesPlain.fromSystem()) }

    /** B450 (queue DS): the raised surfaces' gradient (only with the look on; `debug.privyhub.look_gradient` 0 = flat). */
    val gradient: Boolean by lazy { LookGradient.active(on, LookGradient.fromSystem()) }

    fun buttonBackground(): Int = if (on) R.drawable.look_button_background else R.drawable.mode_button_background
    fun buttonText(): Int = if (on) R.color.look_button_text else R.color.mode_button_text
    fun tileBackground(): Int = if (on) (if (gradient) R.drawable.look_tile_background_g else R.drawable.look_tile_background) else R.drawable.mode_button_background
    fun rowBackground(): Int = if (on) (if (gradient) R.drawable.look_row_background_g else R.drawable.look_row_background) else R.drawable.mode_button_background
    /** B444's NOW PLAYING card (called only with the look on); B450: its gradient. */
    fun cardBackground(): Int = if (gradient) R.drawable.look_card_background_g else R.drawable.look_card_background

    // ---- B450 (queue DS): the background's lift, the picture frame and the sheet (nothing with the item 0) -----------
    /** The menu's root: the background with its one faint lift in the top-left corner (the item 0: the flat colour). */
    fun liftOn(root: View) {
        if (gradient) root.setBackgroundResource(R.drawable.look_screen_lift) else root.setBackgroundColor(Look.BACKGROUND)
    }

    /** The movie's full screen: the lift goes, the flat background stays (it comes back on leaving the full screen). */
    fun liftFor(root: View, fullscreen: Boolean) {
        if (!gradient) return
        if (fullscreen) root.setBackgroundColor(Look.BACKGROUND) else root.setBackgroundResource(R.drawable.look_screen_lift)
    }

    /** The NOW PLAYING card's picture frame where no picture is drawn (the item 0: as before, not called). */
    fun frameOn(frame: View) {
        if (gradient) frame.setBackgroundResource(R.drawable.look_frame_background_g)
    }

    /** The handhelds' sheet: its surface (not its buttons) in the gradient, the sheet's own top corners kept. */
    fun sheetOn(sheet: View?) {
        if (!gradient || sheet == null) return
        sheet.backgroundTintList = null
        sheet.setBackgroundResource(R.drawable.look_sheet_background_g)
    }

    // ---- B441: the app's own typeface ----------------------------------------------------------------------------
    enum class Weight { REGULAR, SEMIBOLD, BOLD }

    private val faces = HashMap<Weight, Typeface>()

    fun typeface(ctx: Context, w: Weight): Typeface? = faces[w] ?: try {
        ResourcesCompat.getFont(ctx, when (w) {
            Weight.REGULAR -> R.font.inter_regular
            Weight.SEMIBOLD -> R.font.inter_semibold
            Weight.BOLD -> R.font.inter_bold
        })?.also { faces[w] = it }
    } catch (_: Throwable) {
        null
    }

    private fun isInter(t: Typeface?): Boolean = t != null && faces.values.any { it === t }

    /** A text's weight: a button's words semibold; bold where the text is bold today; else regular (no thin weights). */
    fun weightFor(v: TextView): Weight = when {
        v.typeface?.isBold == true -> if (v is Button) Weight.SEMIBOLD else Weight.BOLD
        v is Button -> Weight.SEMIBOLD
        else -> Weight.REGULAR
    }

    // ---- the walk: every text in Inter, every focusable button with the TV's growth -------------------------------
    /**
     * Every TextView under [root] in Inter (a text set back to the system face later, e.g. by setTypeface(null, BOLD),
     * is put back in Inter at the next layout); every focusable Button and row grows a little when focused (B443).
     * Only drawing: no text, listener, focusability or order is changed.
     */
    fun styleTree(root: View) {
        if (!on) return
        if (root is TextView) {
            if (!isInter(root.typeface)) {
                val w = weightFor(root)
                typeface(root.context, w)?.let { root.typeface = it }
            }
            if (root.isFocusable && root.getTag(R.id.look_grow) == null &&
                (root is Button || root.getTag(R.id.look_row) != null)) {
                root.setTag(R.id.look_grow, true)
                try {
                    root.stateListAnimator = AnimatorInflater.loadStateListAnimator(root.context, R.animator.look_focus_grow)
                } catch (_: Throwable) {
                }
            }
        }
        if (root is ViewGroup) for (i in 0 until root.childCount) styleTree(root.getChildAt(i))
    }

    /** The walk after every layout of [root] (the look off: nothing is added). */
    fun keepStyled(root: View) {
        if (!on) return
        styleTree(root)
        root.viewTreeObserver.addOnGlobalLayoutListener(ViewTreeObserver.OnGlobalLayoutListener { styleTree(root) })
    }

    // ---- B444: the row's words: the label, the name in semibold, the action's words in cyan -----------------------
    /** The GAME / MOVIE label: small capitals in a thin outline, drawn as one piece (never cut, never wrapped). */
    class LabelSpan(private val sizePx: Float, private val face: Typeface?, private val padPx: Float) : ReplacementSpan() {
        override fun getSize(paint: Paint, text: CharSequence, start: Int, end: Int, fm: Paint.FontMetricsInt?): Int {
            val p = TextPaint(paint).apply { textSize = sizePx; face?.let { typeface = it }; letterSpacing = 0.08f }
            return (p.measureText(text, start, end) + 2 * padPx).toInt()
        }

        override fun draw(c: Canvas, text: CharSequence, start: Int, end: Int, x: Float, top: Int, y: Int, bottom: Int,
                          paint: Paint) {
            val p = TextPaint(paint).apply { textSize = sizePx; face?.let { typeface = it }; letterSpacing = 0.08f }
            val w = p.measureText(text, start, end)
            val fm = p.fontMetrics
            val h = fm.descent - fm.ascent
            val cy = (top + bottom) / 2f
            val box = RectF(x, cy - h / 2f - padPx / 2f, x + w + 2 * padPx, cy + h / 2f + padPx / 2f)
            val stroke = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                style = Paint.Style.STROKE; strokeWidth = padPx / 4f; color = Look.OUTLINE
            }
            c.drawRoundRect(box, padPx / 1.5f, padPx / 1.5f, stroke)
            p.color = Look.TEXT_MAIN
            c.drawText(text, start, end, x + padPx, cy - (fm.ascent + fm.descent) / 2f, p)
        }
    }

    private class FaceSpan(private val face: Typeface) : MetricAffectingSpan() {
        override fun updateDrawState(tp: TextPaint) { tp.typeface = face }
        override fun updateMeasureState(tp: TextPaint) { tp.typeface = face }
    }

    /**
     * A row's words in the look: "GAME  Playing on <name> · SWITCH HERE", the name semibold, the action in cyan; when
     * the line would not fit [availablePx], the action's words go under the name (the label stays whole on line one).
     */
    fun rowText(view: TextView, kind: String, text: String, name: String, availablePx: Float): CharSequence {
        val parts = Look.rowParts(kind, text)
        val d = view.resources.displayMetrics.density
        val semi = typeface(view.context, Weight.SEMIBOLD)
        val labelSize = view.textSize * 0.62f
        val pad = 6f * d
        val label = LabelSpan(labelSize, semi, pad)
        val paint = TextPaint(view.paint)
        val labelPx = label.getSize(paint, parts.label, 0, parts.label.length, null).toFloat()
        val mainPx = paint.measureText(parts.main)
        val actionPx = if (parts.action.isEmpty()) 0f else paint.measureText(" · " + parts.action)
        val under = Look.actionUnder(labelPx, mainPx, actionPx, paint.measureText("  "), availablePx)
        val sb = SpannableStringBuilder()
        sb.append(parts.label, label, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
        sb.append("  ")
        val mainAt = sb.length
        sb.append(parts.main)
        if (semi != null && name.isNotBlank()) {
            val at = parts.main.lastIndexOf(name)
            if (at >= 0) sb.setSpan(FaceSpan(semi), mainAt + at, mainAt + at + name.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
        }
        if (parts.action.isNotEmpty()) {
            sb.append(if (under) "\n" else " · ")
            val at = sb.length
            sb.append(parts.action)
            sb.setSpan(ForegroundColorSpan(Look.ACCENT), at, sb.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
            semi?.let { sb.setSpan(FaceSpan(it), at, sb.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE) }
        }
        return sb
    }

    /**
     * B448 (queue DR): a row whose game or movie has its name ([PlayingLines.Line.thing] not blank). The look on:
     * "GAME  <name> · on <device>" with SWITCH HERE at the right in cyan, the name semibold; the look `0`: the same
     * words without the label in the old drawing. One line: only the name is shortened, at its end; when even
     * [RowName.MIN_NAME_CHARS] letters of it cannot share the line, SWITCH HERE goes under. Null: no room for even one
     * letter of the name (the caller draws today's words).
     */
    fun rowTextNamed(view: TextView, line: PlayingLines.Line, availablePx: Float, lookOn: Boolean): CharSequence? {
        val paint = TextPaint(view.paint)
        val semi = if (lookOn) typeface(view.context, Weight.SEMIBOLD) else null
        val namePaint = TextPaint(paint).apply { semi?.let { typeface = it } }
        val device = RowName.devicePart(line.name)
        val action = if (line.switchHere) Look.ACTION_TAIL.removePrefix(" · ") else ""
        val actionPx = if (action.isEmpty()) 0f else paint.measureText(" · ") + namePaint.measureText(action)
        var labelSpan: LabelSpan? = null
        val label = Look.label(line.kind)
        val labelPx = if (lookOn) {
            val d = view.resources.displayMetrics.density
            LabelSpan(view.textSize * 0.62f, semi, 6f * d).also { labelSpan = it }
                .getSize(paint, label, 0, label.length, null).toFloat() + paint.measureText("  ")
        } else 0f
        val fit = RowName.fit(line.thing, { namePaint.measureText(it) }, labelPx, paint.measureText(device), actionPx,
            availablePx)
        if (fit.name.isEmpty()) return null
        val sb = SpannableStringBuilder()
        labelSpan?.let { sb.append(label, it, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE); sb.append("  ") }
        val nameAt = sb.length
        sb.append(fit.name)
        semi?.let { sb.setSpan(FaceSpan(it), nameAt, sb.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE) }
        sb.append(device)
        if (action.isNotEmpty()) {
            sb.append(if (fit.actionUnder) "\n" else " · ")
            val at = sb.length
            sb.append(action)
            if (lookOn) {
                sb.setSpan(ForegroundColorSpan(Look.ACCENT), at, sb.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
                semi?.let { sb.setSpan(FaceSpan(it), at, sb.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE) }
            }
        }
        return sb
    }

    /** A tile's words: the first line (the name) semibold, any line under it in the secondary text colour. */
    fun tileText(ctx: Context, text: CharSequence): CharSequence {
        val s = text.toString()
        val nl = s.indexOf('\n')
        val sb = SpannableStringBuilder(s)
        typeface(ctx, Weight.SEMIBOLD)?.let { sb.setSpan(FaceSpan(it), 0, if (nl < 0) s.length else nl, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE) }
        if (nl >= 0) sb.setSpan(ForegroundColorSpan(Look.TEXT_SECONDARY), nl + 1, s.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
        return sb
    }

    // ---- B449 (queue DS): the tiles line up -----------------------------------------------------------------------
    /** The words "  >" of a list's tile drawn as nothing (they stay in the text; the arrow is drawn at the right edge). */
    private class Unseen : ReplacementSpan() {
        override fun getSize(paint: Paint, text: CharSequence, start: Int, end: Int, fm: Paint.FontMetricsInt?): Int = 0
        override fun draw(c: Canvas, text: CharSequence, start: Int, end: Int, x: Float, top: Int, y: Int, bottom: Int,
                          paint: Paint) = Unit
    }

    /**
     * What a tile shows (the text itself is never changed): the name semibold and cut at two lines, the list's "  >"
     * drawn as nothing, the second line in the secondary colour; a list's name in capitals as before (the build's
     * capitals dropped spans on Android 7-8, so the capitals are made here). [reserveLeftPx]: the art's room, kept
     * before the art has arrived. A name that had to be cut: the tile's description is the words it had, so a screen
     * reader hears them whole as before.
     */
    private class TileShown(private val nodeType: String, private val caps: Boolean, private val reserveLeftPx: Int) :
        android.text.method.TransformationMethod {
        override fun getTransformation(source: CharSequence?, view: View?): CharSequence? {
            if (source == null || view !is TextView) return source
            val locale = view.resources.configuration.locales[0]
            val raw = source.toString()
            val heard = if (caps) raw.uppercase(locale) else raw
            val p = TilesEven.parts(nodeType, heard)
            val semi = typeface(view.context, Weight.SEMIBOLD)
            val paint = TextPaint(view.paint).apply { semi?.let { typeface = it } }
            val lpW = view.layoutParams?.width ?: 0
            val box = (if (lpW > 0) lpW else view.width) - view.paddingLeft - view.paddingRight -
                maxOf(reserveLeftPx, view.compoundPaddingLeft - view.paddingLeft) - (view.compoundPaddingRight - view.paddingRight)
            val name = if (box <= 0) p.name else TilesEven.cut(p.name, TilesEven.NAME_LINES) { s ->
                android.text.StaticLayout.Builder.obtain(s, 0, s.length, paint, box).setIncludePad(true).build().lineCount
            }
            view.contentDescription = if (name != p.name) heard else null
            val sb = SpannableStringBuilder(name)
            semi?.let { sb.setSpan(FaceSpan(it), 0, sb.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE) }
            if (p.arrow) {
                val at = sb.length
                sb.append(TilesEven.ARROW_SUFFIX)
                sb.setSpan(Unseen(), at, sb.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
            }
            if (p.second != null) {
                sb.append('\n')
                val at = sb.length
                sb.append(p.second)
                sb.setSpan(ForegroundColorSpan(Look.TEXT_SECONDARY), at, sb.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
            }
            return sb
        }

        override fun onFocusChanged(view: View?, sourceText: CharSequence?, focused: Boolean, direction: Int,
                                    previouslyFocusedRect: android.graphics.Rect?) = Unit
    }

    /** B451 (queue DT): the list's "  >" drawn as nothing on a page the even tiles leave as it was; every letter kept. */
    private class ArrowUnseen(private val caps: Boolean) : android.text.method.TransformationMethod {
        override fun getTransformation(source: CharSequence?, view: View?): CharSequence? {
            if (source == null || view !is TextView) return source
            val raw = source.toString()
            val sb = SpannableStringBuilder(if (caps) raw.uppercase(view.resources.configuration.locales[0]) else raw)
            if (sb.endsWith(TilesEven.ARROW_SUFFIX)) {
                typeface(view.context, Weight.SEMIBOLD)?.let { sb.setSpan(FaceSpan(it), 0, sb.length - TilesEven.ARROW_SUFFIX.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE) }
                sb.setSpan(Unseen(), sb.length - TilesEven.ARROW_SUFFIX.length, sb.length, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE)
            }
            return sb
        }

        override fun onFocusChanged(view: View?, sourceText: CharSequence?, focused: Boolean, direction: Int,
                                    previouslyFocusedRect: android.graphics.Rect?) = Unit
    }

    /**
     * B451 (queue DT): on Live's channel result lists (which queue DS's even tiles leave as they were) a list's tile
     * draws its name without the "  >"; its height, centring, lines and everything else as before. Only with
     * [tilesPlain]; the text is untouched.
     */
    fun tilePlainLeftAsWas(button: Button, nodeType: String, leftAsWas: Boolean) {
        if (!tilesPlain || !leftAsWas || !TilesEven.opensList(nodeType, button.text.toString())) return
        val caps = nodeType == "category"   // the tile builder's capitals: a list's name only
        button.isAllCaps = false
        button.transformationMethod = ArrowUnseen(caps)
    }

    /**
     * B449: a tile drawn even (called only with [tilesEven]): its words from the same left inset and centred top to
     * bottom, the name on two lines at most, the arrow at the right edge for a list, its row aligned at the top and its
     * height the two lines' need (the screen's tallest is set on every tile by the caller). The text, the listener,
     * the focusability and the order are untouched.
     */
    fun tileEven(button: Button, nodeType: String, secondLines: Int, artReservePx: Int, lp: android.widget.GridLayout.LayoutParams) {
        if (!tilesEven) return
        val caps = nodeType == "category"   // the tile builder's capitals: a list's name only
        button.isAllCaps = false
        button.gravity = android.view.Gravity.START or android.view.Gravity.CENTER_VERTICAL
        button.maxLines = TilesEven.NAME_LINES + secondLines
        button.ellipsize = android.text.TextUtils.TruncateAt.END
        button.breakStrategy = android.text.Layout.BREAK_STRATEGY_SIMPLE
        button.hyphenationFrequency = android.text.Layout.HYPHENATION_FREQUENCY_NONE
        if (TilesPlain.arrowDrawn(tilesPlain, TilesEven.opensList(nodeType, button.text.toString()))) {   // B451 (queue DT)
            val arrow = androidx.core.content.ContextCompat.getDrawable(button.context, R.drawable.look_tile_arrow)
            button.setCompoundDrawablesWithIntrinsicBounds(null, null, arrow, null)
            button.compoundDrawablePadding = dp(button.context, 12)
        }
        val paint = TextPaint(button.paint).apply { typeface(button.context, Weight.SEMIBOLD)?.let { typeface = it } }
        val fm = paint.fontMetricsInt
        val text = TilesEven.textHeightPx(TilesEven.NAME_LINES + secondLines, fm.top, fm.ascent, fm.descent, fm.bottom)
        lp.height = TilesEven.tileHeightPx(lp.height, text, button.paddingTop + button.paddingBottom)
        lp.rowSpec = android.widget.GridLayout.spec(android.widget.GridLayout.UNDEFINED, android.widget.GridLayout.TOP)
        button.layoutParams = lp
        button.transformationMethod = TileShown(nodeType, caps, artReservePx)
    }

    /** B446: a between-screen's view: the small icon mark, still, above its own words, in Inter (the look off: nothing). */
    fun stageMark(v: TextView) {
        if (!on) return
        typeface(v.context, Weight.REGULAR)?.let { v.typeface = it }
        val d = try { androidx.core.content.ContextCompat.getDrawable(v.context, R.drawable.privyhub_icon)?.mutate() } catch (_: Throwable) { null }
        if (d != null) {
            val h = dp(v.context, 56)
            d.setBounds(0, 0, h * d.intrinsicWidth / d.intrinsicHeight.coerceAtLeast(1), h)
            v.setCompoundDrawables(null, d, null, null)
            v.compoundDrawablePadding = dp(v.context, 18)
        }
    }

    fun dp(ctx: Context, v: Int): Int = (v * ctx.resources.displayMetrics.density + 0.5f).toInt()
}
