package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * B244: the loss guard's default by device class. `debug.privyhub.loss_guard` not set: off on "tv" (no object, as
 * the onn's builds since 2026-10-29 ran), B27's on for "handheld" (and a class not known), byte for byte today's.
 * Set: it decides on either device as [LossGuardFlag.parse] always has.
 */
class B244GuardDefaultTest {
    private val notSet = listOf(null, "", " ", "\n")
    private val set = listOf("0", " 0 ", "1", "count", " count ", "junk", "2")

    /** B10's parse, the one the onn's builds since 10-29 carry (B27 left out of their tree): absent = no guard. */
    private fun b10Parse(value: String?): LossGuardMode? =
        when (value?.trim()) {
            "1" -> LossGuardMode.GUARD
            "count" -> LossGuardMode.COUNT
            else -> null
        }

    @Test
    fun tvNotSetIsOffAsThePinnedBuild() {
        for (v in notSet) {
            val c = LossGuardFlag.choose(v, "tv")
            assertNull("[$v]", c.mode)
            assertEquals(b10Parse(v), c.mode)                           // the pinned build's absent: no object
            assertEquals("default: tv", c.why)
        }
    }

    @Test
    fun handheldIsByteForByteToday() {
        // today the activity built the guard from LossGuardFlag.fromSystem() = parse(property), whatever the device
        for (v in notSet + set) {
            val c = LossGuardFlag.choose(v, "handheld")
            assertEquals("[$v]", LossGuardFlag.parse(v), c.mode)
            assertEquals(if (v.isNullOrBlank()) "default: handheld" else "property", c.why)
        }
        assertEquals(LossGuardMode.GUARD, LossGuardFlag.choose(null, "handheld").mode)
        // a class not known keeps today's default too
        for (v in notSet + set) assertEquals("[$v]", LossGuardFlag.parse(v), LossGuardFlag.choose(v, null).mode)
        assertEquals("default: class not known", LossGuardFlag.choose(null, null).why)
    }

    @Test
    fun thePropertyDecidesOnEitherDevice() {
        for (cls in listOf("tv", "handheld", null)) {
            assertNull(LossGuardFlag.choose("0", cls).mode)
            assertEquals(LossGuardMode.GUARD, LossGuardFlag.choose("1", cls).mode)
            assertEquals(LossGuardMode.COUNT, LossGuardFlag.choose("count", cls).mode)
            for (v in set) assertEquals("property", LossGuardFlag.choose(v, cls).why)
        }
    }

    @Test
    fun offTheDeviceTheReadFailsAsNotSet() {
        assertNull(LossGuardFlag.chooseFromSystem("tv").mode)
        assertEquals("default: tv", LossGuardFlag.chooseFromSystem("tv").why)
        assertEquals(LossGuardMode.GUARD, LossGuardFlag.chooseFromSystem("handheld").mode)
        assertEquals(LossGuardFlag.fromSystem(), LossGuardFlag.chooseFromSystem("handheld").mode)
    }

    @Test
    fun noGuardObjectMeansNoB29PathRuns() {
        // every use of the guard in the TV screen goes through `lossGuard?.` (null = none of B10 / B27 / B29 runs:
        // no receiver hold, no keyframe tick or request, the stall monitor's holdingAge -1 as before B29), and the
        // object is made only from the choice
        val act = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        // never dereferenced without `?.` (no `lossGuard.`, no `lossGuard!!`)
        assertTrue(Regex("\\blossGuard(\\.|!!)").findAll(act).toList().isEmpty())
        assertTrue(Regex("\\blossGuard\\?\\.").findAll(act).count() >= 4)
        assertTrue(act.contains("private val lossGuard: LossGuard? by lazy { lossGuardChoice.mode?.let { LossGuard(it) } }"))
        assertTrue(act.contains("LossGuardFlag.chooseFromSystem(identityDeviceClass)"))
        assertTrue(act.contains("holdingAgeMs = lossGuard?.holdingAgeMs() ?: -1L"))
        assertTrue(act.contains("lossGuard?.let { g -> controllerSender?.keyframeTick = { g.tick() } }"))
        assertTrue(act.contains("receiver?.lossGuard = lossGuard"))
        assertTrue(act.contains("root.put(\"loss_guard_why\", lossGuardChoice.why)"))
        assertTrue(act.contains("if (lossGuard == null) root.put(\"loss_guard_mode\", \"off\")"))
    }
}
