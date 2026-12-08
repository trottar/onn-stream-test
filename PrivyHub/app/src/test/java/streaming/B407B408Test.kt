package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * B407 (queue DH): the automatic save's offer never strands (`debug.privyhub.offer_fresh`, on unless 0).
 * B408 (queue DH): the menu is read and drawn again by itself (`debug.privyhub.menu_redraw`, on unless 0).
 * The rules, each branch; and the menu's wiring read from the source (only a device shows the screens).
 */
class B407B408Test {

    private val main = File("src/main/java/MainActivity.kt").readText()

    // ---- B407 ----------------------------------------------------------------------------------------------------

    @Test
    fun offerFreshPropertyOnUnlessZero() {
        assertEquals("debug.privyhub.offer_fresh", OfferFresh.PROPERTY)
        assertTrue(OfferFresh.parse(null))
        assertTrue(OfferFresh.parse(""))
        assertTrue(OfferFresh.parse("1"))
        assertFalse(OfferFresh.parse("0"))
        assertFalse(OfferFresh.parse(" 0 "))
        assertTrue(OfferFresh.PROPERTY in BuildIdentity.DEBUG_PROPERTIES)
    }

    @Test
    fun failedResumeWordsEndInThreeChoices() {
        assertEquals(listOf("Try again", "Start Fresh", "Not now"), OfferFresh.noticeButtons(true))
        assertEquals(listOf("RESUME", "OK"), OfferFresh.noticeButtons(false))   // off: today's
        // the words themselves are unchanged
        assertEquals("Could not bring the game back. Code: resume_no_picture", ResumeWatch.MESSAGE)
    }

    @Test
    fun cardTapAfterTheCodeIsTryAgain() {
        assertTrue(OfferFresh.tapIsTryAgain(true, 1, true))
        assertTrue(OfferFresh.tapIsTryAgain(true, 2, true))
        assertFalse(OfferFresh.tapIsTryAgain(true, 0, true))    // no code: today's open
        assertFalse(OfferFresh.tapIsTryAgain(true, 1, false))   // no game on the hub
        assertFalse(OfferFresh.tapIsTryAgain(false, 2, true))   // off: today's open
    }

    @Test
    fun launchWithAnAutomaticSaveWaiting() {
        assertEquals(OfferFresh.Launch.CHOOSE, OfferFresh.onLaunch(true, true))
        assertEquals(OfferFresh.Launch.OFFER, OfferFresh.onLaunch(false, true))           // off: the offer at once
        assertEquals(OfferFresh.Launch.LAUNCH_MODE, OfferFresh.onLaunch(true, false))     // none waiting: today's
        assertEquals(OfferFresh.Launch.LAUNCH_MODE, OfferFresh.onLaunch(false, false))
        assertEquals(listOf("Resume", "Start Fresh", "Cancel"), OfferFresh.CHOOSE_BUTTONS)
    }

    @Test
    fun startFreshNeverLoadsNorDiscards() {
        val beside = OfferFresh.freshLaunch(afterCode = false)
        assertFalse(beside.loadSaveAfterLaunch)
        assertFalse(beside.discardRecovery)
        assertFalse(beside.endLiveFirst)
        val afterCode = OfferFresh.freshLaunch(afterCode = true)
        assertFalse(afterCode.loadSaveAfterLaunch)
        assertFalse(afterCode.discardRecovery)
        assertTrue(afterCode.endLiveFirst)
        assertTrue(OfferFresh.FRESH_ASK_WORDS.contains("slots 1-3 are not touched"))
        assertTrue(OfferFresh.FRESH_AFTER_CODE_ASK_WORDS.contains("slots 1-3 are not touched"))
    }

    @Test
    fun menuWiringForTheOffer() {
        // the notice: the new choices only with the property, today's dialog kept for 0
        assertTrue(main.contains("if (offerFreshOn) { offerFreshNotice(text); return@let }"))
        assertTrue(main.contains(".setPositiveButton(\"RESUME\") { _, _ -> if (gameSessionActive) openNativeGameStream(afterCode = true) }"))
        // the launch place, the card tap, the end before a fresh start
        assertTrue(main.contains("OfferFresh.onLaunch(offerFreshOn, recoveryHere)"))
        assertTrue(main.contains("OfferFresh.tapIsTryAgain(offerFreshOn,"))
        assertTrue(main.contains("stopGameOnCompanion(onEnded = launch)"))
        // the offer itself: its five choices and Not now unchanged
        assertTrue(main.contains("\"Resume from recovery save\",\n                \"Copy to slot 1\",\n                \"Copy to slot 2\",\n                \"Copy to slot 3\",\n                \"Discard\""))
        // Start Fresh never calls a recovery action
        val chooser = main.substringAfter("private fun offerFreshChooser(").substringBefore("\n    }\n")
        assertFalse(chooser.contains("recovery-discard"))
        assertFalse(chooser.contains("requestRecoveryAction"))
    }

    // ---- B408 ----------------------------------------------------------------------------------------------------

    @Test
    fun menuRedrawPropertyOnUnlessZero() {
        assertEquals("debug.privyhub.menu_redraw", MenuRedraw.PROPERTY)
        assertTrue(MenuRedraw.parse(null))
        assertTrue(MenuRedraw.parse("1"))
        assertFalse(MenuRedraw.parse("0"))
        assertTrue(MenuRedraw.PROPERTY in BuildIdentity.DEBUG_PROPERTIES)
    }

    @Test
    fun hubAnsweredReadsAnEmptyTopCatalogAgain() {
        val long = MenuRedraw.RELOAD_MIN_MS
        // 12-07 proof 2: the first read failed (no tiles), the hub answered a second later: read again
        assertEquals(MenuRedraw.Action.LOAD_CATALOG, MenuRedraw.onHubAnswered(true, true, true, long))
        assertEquals(MenuRedraw.Action.NONE, MenuRedraw.onHubAnswered(true, true, true, long - 1))   // not hammered
        assertEquals(MenuRedraw.Action.NONE, MenuRedraw.onHubAnswered(true, false, true, long))      // tiles there
        assertEquals(MenuRedraw.Action.NONE, MenuRedraw.onHubAnswered(true, true, false, long))      // not at the top
        assertEquals(MenuRedraw.Action.NONE, MenuRedraw.onHubAnswered(false, true, true, long))      // off: as before
    }

    @Test
    fun aNoticesOkDrawsTheMenuAgain() {
        val long = MenuRedraw.RELOAD_MIN_MS
        assertEquals(MenuRedraw.Action.LOAD_CATALOG, MenuRedraw.afterNotice(true, true, true, long))
        assertEquals(MenuRedraw.Action.NONE, MenuRedraw.afterNotice(true, true, true, 0L))
        assertEquals(MenuRedraw.Action.REDRAW, MenuRedraw.afterNotice(true, false, true, 0L))
        assertEquals(MenuRedraw.Action.REDRAW, MenuRedraw.afterNotice(true, true, false, 0L))
        assertEquals(MenuRedraw.Action.NONE, MenuRedraw.afterNotice(false, true, true, long))   // off: as before
        assertEquals(MenuRedraw.Action.NONE, MenuRedraw.afterNotice(false, false, true, long))
    }

    @Test
    fun menuWiringForTheRedraw() {
        // every castSay notice (the refusal's words among them) and the failed resume's words redraw on close
        val say = main.substringAfter("private fun castSay(text: String) {").substringBefore("\n    }\n")
        assertTrue(say.contains("setOnDismissListener { menuRedrawAfterNotice() }"))
        assertTrue(main.contains("menuRedrawOnHubAnswered(\"status\")"))
        assertTrue(main.contains("menuRedrawOnHubAnswered(\"connection_up\")"))
    }
}
