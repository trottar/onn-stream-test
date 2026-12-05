package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * B346: switch between any devices, the app's words and states ([Cast]). Shown only when the hub's status says
 * `cast.switch`; an older hub sees today's app and is never sent `sw=1`.
 */
class B346SwitchTest {
    private val tv = Cast.Target("dev-tv", "Living room", Cast.TV)
    private val tv2 = Cast.Target("dev-tv2", "Bedroom", Cast.TV)
    private val tab = Cast.Target("dev-tab", "Tablet", Cast.HANDHELD)
    private val phone = Cast.Target("dev-phone", "Phone", Cast.HANDHELD)

    @Test
    fun shownOnlyWhenTheHubHasTheSwitch() {
        assertFalse(Cast.switchOffered(castOffered = true, hubHasSwitch = false))   // tonight's hub: today's app
        assertFalse(Cast.switchOffered(castOffered = false, hubHasSwitch = true))   // not paired
        assertTrue(Cast.switchOffered(castOffered = true, hubHasSwitch = true))
    }

    @Test
    fun theOlderHubIsNeverSentSw() {
        assertEquals(Cast.pollPath("handheld", true, false), Cast.pollPath("handheld", true, false, switchOn = false))
        assertEquals(Cast.pollPath("handheld", true, false) + "&sw=1",
            Cast.pollPath("handheld", true, false, switchOn = true))
    }

    @Test
    fun theStreamWatchReadsEverySecondWithTheSwitch() {
        assertEquals(Cast.STREAM_WATCH_MS, Cast.streamWatchMs(false))
        assertEquals(1_000L, Cast.streamWatchMs(true))
    }

    @Test
    fun switchHereOnlyForAnotherDevicesGame() {
        assertTrue(Cast.showsSwitchHere(switchOn = true, active = true, ownedHere = false))
        assertFalse(Cast.showsSwitchHere(switchOn = true, active = true, ownedHere = true))
        assertFalse(Cast.showsSwitchHere(switchOn = true, active = true, ownedHere = null))   // nobody owns it
        assertFalse(Cast.showsSwitchHere(switchOn = true, active = false, ownedHere = false))
        assertFalse(Cast.showsSwitchHere(switchOn = false, active = true, ownedHere = false)) // today's app
        assertEquals("Playing on Phone", Cast.playingOnLine("Phone"))
        assertEquals("Playing on another device", Cast.playingOnLine(""))
    }

    @Test
    fun labelsNameAnyClass() {
        assertEquals("Play on TV", Cast.playOnLabel(listOf(tv)))
        assertEquals("Play on Tablet", Cast.playOnLabel(listOf(tab)))
        assertEquals("Play on…", Cast.playOnLabel(listOf(tv, tv2)))
        assertEquals("Play on…", Cast.playOnLabel(listOf(tab, phone)))
        assertEquals("Play on…", Cast.playOnLabel(emptyList()))          // always there; pressed, it says why
        assertEquals("Move to TV", Cast.moveToLabel(listOf(tv)))
        assertEquals("Move to Phone", Cast.moveToLabel(listOf(phone)))
        assertEquals("Move to…", Cast.moveToLabel(listOf(tv, phone)))
        assertEquals("Move to…", Cast.moveToLabel(emptyList()))
    }

    @Test
    fun nobodyCanTakeItSaysWhyForEachDevice() {
        val unable = listOf(
            Cast.Unable("a", "Living room", Cast.TV, "not_open", "Living room — open PrivyHub on it"),
            Cast.Unable("b", "Tablet", Cast.HANDHELD, "setting_off",
                "Tablet — Let other devices start games here is off"),
            Cast.Unable("c", "Phone", Cast.HANDHELD, "needs_update", "Phone — its PrivyHub needs updating"),
        )
        assertEquals(
            "No device can take this game now.\n" +
                "Living room — open PrivyHub on it\n" +
                "Tablet — Let other devices start games here is off\n" +
                "Phone — its PrivyHub needs updating",
            Cast.nobodyWords(unable),
        )
        assertEquals("No other device is paired with the hub.", Cast.nobodyWords(emptyList()))
    }

    @Test
    fun refusedWordsAreTheHubsOrPlain() {
        assertEquals("from the hub", Cast.refusedWords("from the hub", "Phone"))
        assertEquals("This game is playing on Phone. Choose Switch here to play it on this device.",
            Cast.refusedWords(null, "Phone"))
    }
}
