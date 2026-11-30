package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * B261: the user's choices made to stick -- frame pacing a default by device class (one refresh on "tv", off on
 * "handheld"), the property still deciding when set; shown pace and press timing measuring by default on both
 * classes, `0` turning either off. B262 (client): frames arriving (first and last packet) beside frames shown.
 */
class B261B262Test {
    private val ms = 1_000_000L

    @Test
    fun framePaceDefaultByDeviceClass() {
        assertEquals(FramePace.Companion.Choice(1, "default: tv"), FramePace.choose(null, BuildIdentity.TV))
        assertEquals(FramePace.Companion.Choice(1, "default: tv"), FramePace.choose("  ", BuildIdentity.TV))
        assertEquals(FramePace.Companion.Choice(null, "default: handheld"), FramePace.choose(null, BuildIdentity.HANDHELD))
        assertEquals(FramePace.Companion.Choice(null, "default: handheld"), FramePace.choose("", BuildIdentity.HANDHELD))
        assertEquals(FramePace.Companion.Choice(null, "default: class not known"), FramePace.choose(null, null))
        // the property set decides on either class, exactly as B252's parse
        assertEquals(FramePace.Companion.Choice(null, "property"), FramePace.choose("0", BuildIdentity.TV))
        assertEquals(FramePace.Companion.Choice(null, "property"), FramePace.choose("junk", BuildIdentity.TV))
        assertEquals(FramePace.Companion.Choice(2, "property"), FramePace.choose(" 2 ", BuildIdentity.HANDHELD))
        assertEquals(FramePace.Companion.Choice(1, "property"), FramePace.choose("1", BuildIdentity.HANDHELD))
        for (v in listOf("0", "1", "2", "3", "4", "5", "-1", "x")) {
            for (c in listOf(BuildIdentity.TV, BuildIdentity.HANDHELD, null)) assertEquals(FramePace.parse(v), FramePace.choose(v, c).target)
        }
        // off the device the read fails: "not set", so the class decides
        assertEquals(1, FramePace.chooseFromSystem(BuildIdentity.TV).target)
        assertNull(FramePace.chooseFromSystem(BuildIdentity.HANDHELD).target)
    }

    @Test
    fun measuringOnByDefaultZeroTurnsOff() {
        assertEquals(MeasureDefault.Choice(true, "default: on"), MeasureDefault.choose(null))
        assertEquals(MeasureDefault.Choice(true, "default: on"), MeasureDefault.choose(" "))
        assertEquals(MeasureDefault.Choice(false, "property"), MeasureDefault.choose("0"))
        assertEquals(MeasureDefault.Choice(false, "property"), MeasureDefault.choose(" 0 "))
        assertEquals(MeasureDefault.Choice(true, "property"), MeasureDefault.choose("1"))
        assertTrue(MeasureDefault.chooseFromSystem(ShownPace.PROPERTY).on)      // the JVM has no SystemProperties
        assertTrue(MeasureDefault.chooseFromSystem(PressTiming.PROPERTY).on)
        assertNull(ShownPace.fromChoice(MeasureDefault.choose("0")) { 60f })
        assertNotNull(ShownPace.fromChoice(MeasureDefault.choose(null)) { 60f })
        assertNull(PressTiming.fromChoice(MeasureDefault.choose("0")))
        assertNotNull(PressTiming.fromChoice(MeasureDefault.choose(null)))
    }

    @Test
    fun pressTimingWithAnOlderHubSendsNoTagAndBreaksNothing() {
        // an older hub (or one without PRIVYHUB_PRESS_TIMING=1) never sends PHF1: no press resolves, nothing throws
        var now = 1_000_000L
        val pt = PressTiming { now }
        pt.noteEvent(1_000L, true)
        val (flags, time) = pt.stamp()
        assertEquals(PressTiming.STAMP_BIT or 1, flags)
        assertEquals(1_000_000L, time)
        for (i in 0 until 600) {
            now += 16_667
            pt.onAccessUnit(i * 1500L, now)
            pt.onRendered(now, now + 5_000)
        }
        assertEquals(0L, pt.tagsSeen())
        assertTrue(pt.pressToShownUs().isEmpty())
        // the sender's packet is today's 36 bytes either way (the stamp lives in two fields an old hub never read)
        val sender = File("src/main/java/streaming/NativeControllerSender.kt").readText()
        assertTrue(sender.contains("ByteBuffer.allocate(36)"))
    }

    @Test
    fun theHandheldPicturePathIsTodaysAndTheDecoderIsUnchanged() {
        // the handheld's default is no pacer: the decoder's release branch is today's (framePace null)
        assertNull(FramePace.choose(null, BuildIdentity.HANDHELD).target)
        val dec = File("src/main/java/streaming/AvcLowLatencyDecoder.kt").readText()
        assertTrue(dec.contains("} else if (framePace != null && vsyncGrid != null) {"))
        val act = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        assertTrue(act.contains("FramePace.chooseFromSystem(identityDeviceClass)"))
        assertFalse(act.contains("FramePace.targetFromSystem()"))
        assertTrue(act.contains("root.put(\"frame_pace_why\", framePaceChoice.why)"))
        assertTrue(act.contains("root.put(\"shown_pace_why\", shownPaceChoice.why)"))
        assertTrue(act.contains("root.put(\"press_timing_why\", pressTimingChoice.why)"))
        assertEquals(1, Regex("it\\.onFrameArrival = \\{ first, t -> sp\\.onArrival\\(first, t\\) \\}").findAll(act).count())
    }

    @Test
    fun arrivalsFirstAndLastBesideShown() {
        val p = ShownPace(60f)
        var t = 1_000 * ms
        // 10 frames at 16.7 ms, then a 70 ms hole, then 3 frames 1 ms apart (a clump), then steady again
        val firsts = ArrayList<Long>()
        repeat(10) { firsts.add(t); t += 16_667_000L }
        t += 70 * ms - 16_667_000L
        repeat(3) { firsts.add(t); t += 1 * ms }
        t += 15 * ms
        repeat(5) { firsts.add(t); t += 16_667_000L }
        for (f in firsts) {
            p.onArrival(true, f)
            p.onArrival(false, f + 2 * ms)
        }
        // 17 gaps each: the hole is one 50-100 gap, the clump two <= 20
        val h = p.arrivalHistogram(true)
        assertEquals(17L, h.sum())
        assertEquals(1L, h[3])
        assertEquals(1L, p.arrivalOver25(true))
        assertEquals(h, p.arrivalHistogram(false))
        assertEquals(1L, p.arrivalOver25(false))
        // a pause over 2 s is not a gap
        p.onArrival(true, t + 3_000 * ms)
        assertEquals(17L, p.arrivalHistogram(true).sum())
        // shown counts its own over-25
        p.onShown(0L); p.onShown(40 * ms); p.onShown(56 * ms)
        assertEquals(1L, p.shownOver25Total())
    }

    @Test
    fun theHeartbeatKeepsTodaysFieldsFirstAndAddsTheArrivals() {
        val p = ShownPace(60f)
        p.onShown(0L); p.onShown(16 * ms); p.onShown(60 * ms)
        p.onArrival(true, 0L); p.onArrival(true, 30 * ms)
        p.onArrival(false, 1 * ms); p.onArrival(false, 10 * ms)
        val q = p.heartbeatQuery()
        assertTrue(q.startsWith("&shown_hist=1,0,1,0,0&shown_missed=2&"))
        assertTrue(q.contains("&shown_over25=1"))
        assertTrue(q.contains("&arr_first_hist=0,1,0,0,0&arr_first_over25=1"))
        assertTrue(q.contains("&arr_last_hist=1,0,0,0,0&arr_last_over25=0"))
        // the window is cleared
        assertTrue(p.heartbeatQuery().contains("&arr_first_hist=0,0,0,0,0&arr_first_over25=0"))
    }
}
