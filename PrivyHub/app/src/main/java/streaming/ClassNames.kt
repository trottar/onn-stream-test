package com.safeiot.privyhub.streaming

/**
 * B425 (queue DK, under `debug.privyhub.class_names`, on unless `0`): a device whose name is still the app's default
 * (the pairing box's pre-filled name) is shown to a person by its class word — "TV", "Tablet", "Phone"; a name the
 * user gave is shown as given.
 *
 * - The app sends its own form on its poll (`&form=phone|tablet|tv`) so the hub, under `PRIVYHUB_CLASS_NAMES`, can
 *   name a defaulted handheld as a phone or a tablet, and number two of a word by pairing order ("TV 2"); the hub's
 *   words (notices, refusals, the owner's name) are shown as the hub sends them.
 * - Here, a target the hub still names by the default (a hub without the line) is shown by its class: a TV as "TV",
 *   a handheld as "Phone or tablet" (the hub's class says only handheld).
 * - Where a person can name a device today: only the pairing box ("Name for this device"), at pairing.
 */
object ClassNames {
    const val PROPERTY = "debug.privyhub.class_names"
    const val APP_DEFAULT = "PrivyHub client"

    fun on(value: String?): Boolean = value?.trim() != "0"

    fun fromSystem(): Boolean = on(try {
        Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            .invoke(null, PROPERTY) as? String
    } catch (_: Throwable) {
        null
    })

    fun isDefault(name: String?): Boolean {
        val folded = (name ?: "").trim().split(Regex("\\s+")).filter { it.isNotEmpty() }.joinToString(" ").lowercase()
        return folded.isEmpty() || folded == APP_DEFAULT.lowercase()
    }

    /** This device's own form: a TV, else a tablet from 600 dp at its smallest width, else a phone. */
    fun ownForm(isTv: Boolean, smallestWidthDp: Int): String = when {
        isTv -> "tv"
        smallestWidthDp >= 600 -> "tablet"
        else -> "phone"
    }

    fun word(cls: String?, form: String? = null): String = when (form) {
        "tv" -> "TV"
        "tablet" -> "Tablet"
        "phone" -> "Phone"
        else -> if (cls == Cast.TV) "TV" else "Phone or tablet"
    }

    fun shown(on: Boolean, name: String?, cls: String?, form: String? = null): String =
        if (on && isDefault(name)) word(cls, form) else (name ?: "")

    fun target(on: Boolean, t: Cast.Target): Cast.Target =
        if (on && isDefault(t.name)) t.copy(name = word(t.cls)) else t

    /** The poll's extra: this device's form, only with the property. */
    fun pollSuffix(on: Boolean, form: String): String = if (on) "&form=$form" else ""
}
