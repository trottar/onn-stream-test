package com.safeiot.privyhub.streaming

/**
 * B407 (queue DH): the automatic save's offer never strands. `debug.privyhub.offer_fresh` (on unless `0`; `0` = the
 * app exactly as before queue DH):
 *  - the "Could not bring the game back" words end in Try again / Start Fresh / Not now (before: RESUME / OK);
 *  - after such words, a tap on the game's card is a clean start watched as Try again's (B323's RESUME), so it rejoins
 *    the hub's paused game (12-07: the tap opened nothing);
 *  - a game with an automatic save waiting shows Start Fresh beside Resume where it is launched (before: the offer at
 *    once, whose Not now only went back to the list). Resume opens the offer itself, its words and choices unchanged;
 *    Start Fresh asks once, then launches with no save loaded and nothing discarded (slots 1-3 never touched).
 * Pure; the menu (MainActivity) draws what these say.
 */
object OfferFresh {
    const val PROPERTY = "debug.privyhub.offer_fresh"

    fun parse(value: String?): Boolean = value?.trim() != "0"

    fun fromSystem(): Boolean =
        try {
            val get = Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            parse(get.invoke(null, PROPERTY) as? String)
        } catch (_: Throwable) {
            true
        }

    const val TRY_AGAIN = "Try again"
    const val START_FRESH = "Start Fresh"
    const val NOT_NOW = "Not now"
    const val RESUME = "Resume"
    const val CANCEL = "Cancel"

    /** The failed resume's words' buttons, in positive / neutral / negative order. Off: today's RESUME / OK. */
    fun noticeButtons(on: Boolean): List<String> = if (on) listOf(TRY_AGAIN, START_FRESH, NOT_NOW) else listOf("RESUME", "OK")

    /** A tap on the game's card: after a failed resume (a code, the game still on the hub) it is Try again's start. */
    fun tapIsTryAgain(on: Boolean, codesInARow: Int, gameActive: Boolean): Boolean = on && gameActive && codesInARow > 0

    enum class Launch { LAUNCH_MODE, OFFER, CHOOSE }

    /** Launch on Companion. No automatic save waiting: today's start dialog. One waiting: off = the offer at once
     *  (today); on = Resume (the offer) beside Start Fresh. */
    fun onLaunch(on: Boolean, recoveryHere: Boolean): Launch = when {
        !recoveryHere -> Launch.LAUNCH_MODE
        on -> Launch.CHOOSE
        else -> Launch.OFFER
    }

    /** The launch place's buttons when an automatic save waits (positive / negative / neutral). */
    val CHOOSE_BUTTONS = listOf(RESUME, START_FRESH, CANCEL)

    const val CHOOSE_WORDS = "An automatic save is waiting for this game."

    /** Start Fresh beside Resume: asked once. The automatic save is left where it is (Resume still offers it, until
     *  another lost stream replaces it); slots 1-3 are never touched. */
    const val FRESH_ASK_WORDS = "Start from the game's beginning? The automatic save is left behind: it stays on the " +
        "hub until another lost stream replaces it. Your saves in slots 1-3 are not touched."

    /** Start Fresh after a failed resume: the game the automatic save brought back ends without saving first. */
    const val FRESH_AFTER_CODE_ASK_WORDS = "Start from the game's beginning? The game on the hub ends without saving. " +
        "Your saves in slots 1-3 are not touched."

    /** What Start Fresh does at the hub: a plain launch, no save loaded, no recovery action (nothing discarded). */
    data class FreshLaunch(val loadSaveAfterLaunch: Boolean, val discardRecovery: Boolean, val endLiveFirst: Boolean)

    fun freshLaunch(afterCode: Boolean): FreshLaunch =
        FreshLaunch(loadSaveAfterLaunch = false, discardRecovery = false, endLiveFirst = afterCode)
}

/**
 * B408 (queue DH): the menu comes back by itself. `debug.privyhub.menu_redraw` (on unless `0`; `0` = as before).
 * The cause (12-07 proof 2): the app's first read of the hub's catalog came while its own connection was still coming
 * up and failed; the menu drew an empty catalog (no tiles), and when the hub answered a second later only the status
 * line was mended ("Connected"), never the tiles. The refusal's words then showed over a menu that was already blank.
 * Now: the hub answering again (a status read, or the own connection up) reads the catalog again when the menu shows
 * the empty one at its top; and a notice's OK over the menu draws the menu again (the catalog read again when empty).
 */
object MenuRedraw {
    const val PROPERTY = "debug.privyhub.menu_redraw"

    fun parse(value: String?): Boolean = value?.trim() != "0"

    fun fromSystem(): Boolean =
        try {
            val get = Class.forName("android.os.SystemProperties").getMethod("get", String::class.java)
            parse(get.invoke(null, PROPERTY) as? String)
        } catch (_: Throwable) {
            true
        }

    /** At most one catalog read again this often (a hub whose status answers and catalog fails is not hammered). */
    const val RELOAD_MIN_MS = 3_000L

    enum class Action { NONE, LOAD_CATALOG, REDRAW }

    private fun emptyTop(rootEmpty: Boolean, atTop: Boolean): Boolean = rootEmpty && atTop

    /** The hub answered (a status read ok, or the own connection up). */
    fun onHubAnswered(on: Boolean, rootEmpty: Boolean, atTop: Boolean, sinceLastLoadMs: Long): Action =
        if (on && emptyTop(rootEmpty, atTop) && sinceLastLoadMs >= RELOAD_MIN_MS) Action.LOAD_CATALOG else Action.NONE

    /** A notice over the menu was closed (its OK, or Back). */
    fun afterNotice(on: Boolean, rootEmpty: Boolean, atTop: Boolean, sinceLastLoadMs: Long): Action = when {
        !on -> Action.NONE
        emptyTop(rootEmpty, atTop) -> if (sinceLastLoadMs >= RELOAD_MIN_MS) Action.LOAD_CATALOG else Action.NONE
        else -> Action.REDRAW
    }
}
