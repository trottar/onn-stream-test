package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * B340 (queue CV): the menu's listener starts whenever the hub answers with `cast` and the menu is in front, stops
 * when the menu leaves, never runs twice, and adds no call on a timer while the hub is unreachable or without casts.
 *
 * [Menu] plays the activity's part over a hand-driven clock: [MainActivity]'s castApply (START posts the tick at once,
 * the tick polls each [Cast.POLL_MS]; READ_STATUS is the banner's status read), and the menu's own status read as
 * today (350 ms after a resume, two retries 350 ms apart, then "Companion unreachable").
 */
class B340MenuListenerTest {
    private class Hub {
        var up = false
        var cast = false
    }

    private class Menu(val hub: Hub) {
        val l = Cast.MenuListener()
        var now = 0L
        val statusReads = mutableListOf<Long>()
        val polls = mutableListOf<Long>()
        val pending = sortedMapOf<Long, MutableList<() -> Unit>>()
        var tickAt: Long? = null
        var firstPollAt: Long? = null

        fun at(t: Long, f: () -> Unit) { pending.getOrPut(t) { mutableListOf() }.add(f) }

        fun apply(a: Cast.Act) {
            when (a) {
                Cast.Act.START -> { tickAt = now }
                Cast.Act.STOP -> tickAt = null
                Cast.Act.READ_STATUS -> { tickAt = null; readStatus(0) }
                Cast.Act.NONE -> Unit
            }
        }

        fun readStatus(retry: Int) {
            statusReads += now
            if (hub.up) apply(l.onStatus(hub.cast, paired = true))
            else if (retry < 2) at(now + 350) { readStatus(retry + 1) }
            else apply(l.onUnreachable())
        }

        fun resume() { apply(l.onResume()); at(now + 350) { readStatus(0) } }   // onResume, the banner 350 ms after
        fun pause() = apply(l.onPause())

        /** Runs the clock to [until], the tick's polls included. */
        fun run(until: Long) {
            while (true) {
                val nextJob = pending.keys.firstOrNull()
                val nextTick = tickAt
                val next = listOfNotNull(nextJob, nextTick).minOrNull() ?: break
                if (next > until) break
                now = next
                if (nextTick != null && next == nextTick && (nextJob == null || nextTick <= nextJob)) {
                    tickAt = null
                    if (l.running) {
                        polls += now
                        if (firstPollAt == null) firstPollAt = now
                        apply(if (hub.up && hub.cast) l.onPollOk() else l.onPollFailed())
                        if (l.running && tickAt == null) tickAt = now + Cast.POLL_MS
                    }
                } else {
                    pending.remove(next)!!.forEach { it() }
                }
            }
            now = until
        }

        fun pollsBetween(a: Long, b: Long) = polls.count { it in a..b }
    }

    private fun upWithCast() = Hub().apply { up = true; cast = true }

    @Test
    fun anOrdinaryStartListensAtTheFirstStatus() {
        val m = Menu(upWithCast())
        m.resume()
        m.run(3_000)
        assertTrue(m.l.running)
        assertEquals(350L, m.firstPollAt)                      // the first status read that carries cast
        assertEquals(1, m.l.starts)
    }

    @Test
    fun startedWithTheHubUnreachableThenREFRESH() {
        val hub = Hub()
        val m = Menu(hub)
        m.resume()
        m.run(60_000)
        assertFalse(m.l.running)
        assertEquals(listOf(350L, 700L, 1050L), m.statusReads)  // today's three tries, then nothing on a timer
        assertTrue(m.polls.isEmpty())
        hub.up = true; hub.cast = true
        m.run(120_000)
        assertTrue(m.polls.isEmpty())                          // the hub back: nothing calls until something happens
        m.apply(m.l.onRefresh())                               // REFRESH
        assertTrue(m.l.running)
        m.run(120_000 + 2_000)
        assertEquals(120_000L, m.firstPollAt)
        assertEquals(1, m.l.starts)
    }

    @Test
    fun startedWithTheHubUnreachableThenTheConnectionComesUp() {
        val hub = Hub()
        val m = Menu(hub)
        m.resume()
        m.run(10_000)
        hub.up = true; hub.cast = true
        m.apply(m.l.onConnectionUp())
        m.run(12_000)
        assertTrue(m.l.running)
        assertEquals(10_000L, m.firstPollAt)
    }

    @Test
    fun theConnectionUpWhileListeningReadsNothing() {
        val m = Menu(upWithCast())
        m.resume()
        m.run(2_000)
        val reads = m.statusReads.size
        assertEquals(Cast.Act.NONE, m.l.onConnectionUp())
        assertEquals(reads, m.statusReads.size)
    }

    @Test
    fun theHubRestartsWithTheFlagNewlyOn() {
        val hub = Hub().apply { up = true; cast = false }
        val m = Menu(hub)
        m.resume()
        m.run(30_000)
        assertFalse(m.l.running)
        assertEquals(1, m.statusReads.size)                   // without cast: one read, no poll, no timer
        assertTrue(m.polls.isEmpty())
        hub.cast = true                                        // the restart with the flag on
        m.pause(); m.run(40_000); m.resume()                   // the next status read (here a return from Home)
        m.run(42_000)
        assertTrue(m.l.running)
        assertTrue(m.firstPollAt!! - 40_350 <= 2_000)
    }

    @Test
    fun theHubRestartsUnderARunningListener() {
        val hub = upWithCast()
        val m = Menu(hub)
        m.resume()
        m.run(5_000)
        hub.up = false                                         // the restart: polls miss
        m.run(5_000 + 3 * Cast.POLL_MS + 10)
        assertFalse(m.l.running)                               // three missed: stopped, the status read once
        m.run(9_000)                                           // its two retries miss too: "Companion unreachable"
        hub.up = true                                          // back, the flag still on
        m.run(20_000)
        assertFalse(m.l.running)                               // unreachable when it read: today's find, nothing else
        m.apply(m.l.onRefresh())
        m.run(21_000)
        assertTrue(m.l.running)
        assertEquals(2, m.l.starts)
    }

    @Test
    fun aRestartThatIsBackBeforeTheReadStartsAgainAtOnce() {
        val hub = upWithCast()
        val m = Menu(hub)
        m.resume()
        m.run(5_000)
        hub.up = false
        m.run(6_400)                                           // two misses
        hub.up = true
        m.run(9_000)
        assertTrue(m.l.running)
        assertEquals(1, m.l.starts)                            // a miss under three changes nothing
    }

    @Test
    fun theHubRestartsWithTheFlagOff() {
        val hub = upWithCast()
        val m = Menu(hub)
        m.resume()
        m.run(5_000)
        hub.cast = false                                       // the cast calls now refused
        m.run(30_000)
        assertFalse(m.l.running)
        val after = m.polls.last()
        assertTrue(m.pollsBetween(after + 1, 30_000) == 0)
        assertEquals(2, m.statusReads.size)                    // the start's, and the one read after three misses
    }

    @Test
    fun returnsFromHomeAStreamLiveTvAndAVideo() {
        val m = Menu(upWithCast())
        m.resume()
        m.run(2_000)
        // Home and a stream (another activity): onPause, then onResume
        for (t in listOf(10_000L, 20_000L)) {
            m.pause()
            assertFalse(m.l.running)
            m.run(t)
            assertEquals(0, m.pollsBetween(t - 7_000, t))
            m.resume()                                          // the hub's last word was cast: at once
            assertTrue(m.l.running)
            m.run(t + 100)
            assertEquals(t, m.firstPollAt.let { m.polls.first { it >= t } })
        }
        // live TV, then a video, in the activity itself
        for (t in listOf(30_000L, 40_000L)) {
            m.run(t - 5_000)
            m.apply(m.l.onPlaying(true))
            assertFalse(m.l.running)
            m.run(t)
            assertEquals(0, m.pollsBetween(t - 4_999, t))
            m.apply(m.l.onPlaying(false))
            assertTrue(m.l.running)
            m.run(t + 100)
            assertEquals(1, m.pollsBetween(t, t + 100))
        }
        assertEquals(5, m.l.starts)
    }

    @Test
    fun aReturnWhileTheHubWasUnreachableReadsOnlyAsToday() {
        val hub = Hub()
        val m = Menu(hub)
        m.resume(); m.run(5_000)
        m.apply(m.l.onPlaying(true)); m.apply(m.l.onPlaying(false))
        assertEquals(3, m.statusReads.size)                    // a video's end adds no read
        hub.up = true; hub.cast = true
        m.pause(); m.run(10_000); m.resume(); m.run(12_000)    // a return from Home: today's read, then listening
        assertTrue(m.l.running)
        assertTrue(m.firstPollAt!! - 10_350 <= 2_000)
    }

    @Test
    fun itNeverRunsTwice() {
        val m = Menu(upWithCast())
        m.resume()
        m.run(2_000)
        repeat(5) { assertEquals(Cast.Act.NONE, m.l.onStatus(hubHasCast = true, paired = true)) }
        assertEquals(Cast.Act.NONE, m.l.onResume())
        assertEquals(Cast.Act.NONE, m.l.onPlaying(false))
        assertEquals(1, m.l.starts)
        m.run(10_000)
        assertEquals(m.polls.size, m.polls.toSet().size)        // one poll per tick, never two at once
        assertEquals(1, m.polls.zipWithNext { a, b -> b - a }.toSet().size)
    }

    @Test
    fun itStopsWhenTheMenuLeavesAndStaysStopped() {
        val m = Menu(upWithCast())
        m.resume(); m.run(2_000)
        assertEquals(Cast.Act.STOP, m.l.onPause())
        assertEquals(Cast.Act.NONE, m.l.onPause())
        assertEquals(Cast.Act.NONE, m.l.onStatus(hubHasCast = true, paired = true))   // a late read: not started
        assertFalse(m.l.running)
        assertEquals(Cast.Act.NONE, m.l.onRefresh())            // off its menu: no read
        assertEquals(Cast.Act.NONE, m.l.onConnectionUp())
    }

    @Test
    fun withoutCastOrUnpairedNothingRuns() {
        val m = Menu(Hub().apply { up = true; cast = false })
        m.resume(); m.run(60_000)
        assertTrue(m.polls.isEmpty())
        assertEquals(1, m.statusReads.size)
        assertEquals(Cast.Act.NONE, m.l.onStatus(hubHasCast = true, paired = false))  // an unpaired device
        assertFalse(m.l.running)
        assertEquals(Cast.Act.NONE, m.l.onPollFailed())         // no poll is running: nothing
    }
}
