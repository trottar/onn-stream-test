package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/** B343 (queue CW): a start's first poll, failed, is tried again at once; then each second as before (B340). */
class B343FirstPollTest {

    private fun running(): Cast.MenuListener {
        val l = Cast.MenuListener()
        l.onResume()
        assertEquals(Cast.Act.START, l.onStatus(hubHasCast = true, paired = true))
        return l
    }

    @Test fun aFailedFirstPollIsTriedAgainAtOnce() {
        val l = running()
        assertEquals(Cast.Act.START, l.onPollFailed())             // at once (the tick posted now)
        assertTrue(l.running)
        assertEquals(Cast.Act.NONE, l.onPollFailed())              // then the next second's, as before
        assertEquals(Cast.Act.READ_STATUS, l.onPollFailed())       // three missed: stopped, one status read (B340)
    }

    @Test fun aLaterMissIsTheNextSecondsAsBefore() {
        val l = running()
        l.onPollOk()
        assertEquals(Cast.Act.NONE, l.onPollFailed())
    }

    @Test fun eachStartHasItsOwnFirstPoll() {
        val l = running()
        l.onPollOk()
        l.onPause(); l.onResume()                                   // a new start
        assertEquals(0, l.pollsOk)
        assertEquals(Cast.Act.START, l.onPollFailed())
    }

    @Test fun theFirstPollIsSaidInTheAppsLog() {
        val src = File("src/main/java/MainActivity.kt").readText()
        assertTrue(src.contains("if (castMenu.pollsOk == 0 && !castFirstPollSaid) castSayFirstPoll()   // B343"))
        assertTrue(src.contains("\"cast first poll ok ms_since_process_start="))
        assertTrue(src.contains("castPollInFlight = false   // B343: free before the UI's turn"))
    }
}
