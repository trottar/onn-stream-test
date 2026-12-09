package com.safeiot.privyhub.streaming

/**
 * B451 (queue DT, under `debug.privyhub.tiles_plain`, on unless `0`, and only with `debug.privyhub.look` and
 * `debug.privyhub.tiles_even` on): a tile draws its name and nothing after it -- no arrow and no "  >" -- whether or
 * not it opens a list. The user's word of 12-09: "We also don't need the > the buttons explained enough".
 *
 * Queue DS already keeps a list's "  >" in the tile's text and draws it as nothing (what a screen reader and any code
 * read is unchanged); this item only stops drawing the arrow in its place, so the arrow's width goes back to the name.
 * The title's " > " between a screen's parts ("PrivyHub > Games") is not a tile and is not touched.
 */
object TilesPlain {
    const val PROPERTY = "debug.privyhub.tiles_plain"

    fun on(value: String?): Boolean = value?.trim() != "0"

    fun fromSystem(): Boolean = on(try {
        Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            .invoke(null, PROPERTY) as? String
    } catch (_: Throwable) {
        null
    })

    /** Drawn only with the even tiles (which need the look) and this item on. */
    fun active(tilesEvenOn: Boolean, itemOn: Boolean): Boolean = tilesEvenOn && itemOn

    /** Whether a tile draws the arrow at its right edge: a list's tile, unless this item is on. */
    fun arrowDrawn(plain: Boolean, opensList: Boolean): Boolean = opensList && !plain
}
