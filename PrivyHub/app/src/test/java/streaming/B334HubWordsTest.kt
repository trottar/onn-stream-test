package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * B334: no raw hub body is shown. From the 12-04 sitting's rows: the Continue load refused with "PCSX2 did not answer
 * PINE", then the menu's LOAD showed `HTTP 503: {…"The game is still starting; play a moment, then load again"}`.
 */
class B334HubWordsTest {
    private val sitting503 =
        "HTTP 503: {\n  \"ok\": false,\n  \"error\": \"The game is still starting; play a moment, then load again\"\n}"
    private val sittingPine =
        "HTTP 503: {\n  \"ok\": false,\n  \"error\": \"PCSX2 did not answer PINE, so the state message cannot be sent\"\n}"

    @Test
    fun theSittingsTwoRefusalsAreOneLineAndARetry() {
        assertEquals(HubWords.STILL_STARTING, HubWords.plain(sitting503))
        assertEquals(HubWords.STILL_STARTING, HubWords.plain(sittingPine))
        assertTrue(HubWords.retryable(sitting503))
        assertTrue(HubWords.retryable(sittingPine))
        assertEquals("The game is still starting. Try again in a moment.", HubWords.plain(
            "HTTP 502: {\"ok\": false, \"error\": \"The game is still starting. Try again in a moment.\"}"))
    }

    @Test
    fun neverACodeOrABody() {
        for (raw in listOf(sitting503, sittingPine, "HTTP 503: ", "HTTP 500: <html>oops</html>",
                "HTTP 502: {\"ok\": false, \"error\": \"Traceback (most recent call last): ...\"}",
                "HTTP 400: {\"ok\": false}")) {
            val w = HubWords.plain(raw)
            assertFalse(raw, w.contains("HTTP"))
            assertFalse(raw, w.contains("{"))
            assertFalse(raw, w.contains("Traceback"))
        }
        assertEquals(HubWords.HUB_BUSY, HubWords.plain("HTTP 503: "))
        assertEquals(HubWords.HUB_PROBLEM, HubWords.plain("HTTP 400: {\"ok\": false}"))
    }

    @Test
    fun theHubsOwnWordsStay() {
        assertEquals("No save state exists in Slot 1",
            HubWords.plain("HTTP 502: {\"ok\": false, \"error\": \"No save state exists in Slot 1\"}"))
        assertEquals("Load State requires the game to be paused", HubWords.plain("Load State requires the game to be paused"))
        assertFalse(HubWords.retryable("HTTP 502: {\"ok\": false, \"error\": \"No save state exists in Slot 1\"}"))
        assertEquals("a \"quoted\" word", HubWords.errorField("{\"error\": \"a \\\"quoted\\\" word\"}"))
    }
}
