package com.safeiot.privyhub.streaming

/**
 * B450 (queue DS, under `debug.privyhub.look_gradient`, on unless `0`, and only with `debug.privyhub.look` on): the
 * raised surfaces carry a soft gradient, lit from the top left and falling off to the bottom right, as the picture of
 * 12-09 (docs/brand/design/privyhub-look-gradient.png) draws them. The user's word of 12-09: "Also originally when I
 * asked we had a sort of gradient feel".
 *
 * Drawables only (res/drawable/look_*_g.xml, look_screen_lift.xml): a GradientDrawable per surface, dithered; nothing
 * drawn per frame in code, no view and no bitmap per tile. What stays flat: the outline buttons, the cyan main action,
 * the cyan outline of the highlight, every text. This file holds the stops, so the JVM tests can check the contrasts
 * against both ends of every gradient.
 */
object LookGradient {
    const val PROPERTY = "debug.privyhub.look_gradient"

    fun on(value: String?): Boolean = value?.trim() != "0"

    fun fromSystem(): Boolean = on(try {
        Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            .invoke(null, PROPERTY) as? String
    } catch (_: Throwable) {
        null
    })

    /** Drawn only with the look on and this item on. */
    fun active(lookOn: Boolean, itemOn: Boolean): Boolean = lookOn && itemOn

    /** Three stops: the top-left corner, the middle, the bottom-right corner. */
    data class Stops(val start: Int, val center: Int, val end: Int) {
        val all: List<Int> get() = listOf(start, center, end)
    }

    /** Tiles, cards, the rows, the NOW PLAYING card and its frame, the boxes and the handhelds' sheet. */
    val SURFACE = Stops(0xFF30303B.toInt(), 0xFF1D1D24.toInt(), 0xFF131318.toInt())

    /** The focused (and pressed) tile or row: lighter, with its cyan outline and growth as before. */
    val FOCUSED = Stops(0xFF3B3B48.toInt(), 0xFF26262E.toInt(), 0xFF1A1A20.toInt())

    /** The background's one faint lift in the screen's top-left corner, gone to the background by ~60 % across. */
    const val LIFT = 0xFF16161D.toInt()
    const val LIFT_REACH = 0.60f

    /** The darkest and the lightest colour each kind of thing can sit on. */
    val SURFACE_ENDS = listOf(SURFACE.start, SURFACE.end)
    val FOCUSED_ENDS = listOf(FOCUSED.start, FOCUSED.end)
    val BACKGROUND_ENDS = listOf(LIFT, Look.BACKGROUND)
}
