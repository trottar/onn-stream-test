package com.safeiot.privyhub.streaming

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** B326 (queue CR): `debug.privyhub.pad_unbuffered=1` -- the pad's motion unbuffered; absent = today. */
class B326PadUnbufferedTest {
    private val act = File("src/main/java/streaming/NativeStreamActivity.kt").readText()

    @Test fun only_one_is_on() {
        assertTrue(PadUnbuffered.parse("1"))
        assertTrue(PadUnbuffered.parse(" 1 "))
        assertFalse(PadUnbuffered.parse(null))
        assertFalse(PadUnbuffered.parse(""))
        assertFalse(PadUnbuffered.parse("true"))
    }

    @Test fun off_asks_nothing() {
        assertFalse(PadUnbuffered.apply(false))
        assertFalse(PadUnbuffered.apply(true))   // no view (and the JVM's SDK_INT is 0: never asked below API 30)
    }

    @Test fun the_sources_are_the_pads() {
        assertEquals(android.view.InputDevice.SOURCE_CLASS_JOYSTICK or android.view.InputDevice.SOURCE_CLASS_BUTTON,
            PadUnbuffered.SOURCES)
    }

    @Test fun the_wiring() {
        assertTrue(act.contains("if (padUnbuffered) padUnbufferedAsked = PadUnbuffered.apply(true, window.decorView, surfaceView)"))
        assertTrue(act.contains("private val padUnbuffered: Boolean by lazy { PadUnbuffered.fromSystem() }"))
        assertTrue(act.contains("if (padUnbuffered) root.put(\"pad_unbuffered\", padUnbufferedAsked)"))
        // the property's name
        assertEquals("debug.privyhub.pad_unbuffered", PadUnbuffered.PROPERTY)
    }
}
