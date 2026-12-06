package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Queue DE, the app's half: B385 one decoder rebuild at a time; B383 the bar on the menu's first frame after a close
 * on a notice; B384 the right words on a switch away. Pure rules on a made-up clock. What a device's codecs and its
 * media server do, and whether the menu's first frame shows the bar, are not JVM questions: only a device run shows them.
 */
class B383SwitchBarAndRebuildsTest {

    // ---- B385 -----------------------------------------------------------------------------------------------------------

    /** A decoder as the build path sees it: when built, frames shown, and whether its own release has finished. */
    private class Dec(val builtAt: Long, val byGiveWay: Boolean) { var rendered = 0L; var released = false }

    /**
     * NativeStreamActivity.buildHeldDecoder's order, step for step: the replaced decoder's release, then
     * [Cast.rebuildNow], then the watch's give-way, then (on) the rebase at once and the build only after the release.
     */
    private class Path(val on: Boolean, val releaseAtClose: Boolean = true) {
        val w = ResumeWatch(runMs = 5_000L, gapMs = 1_000L)
        var dec: Dec? = Dec(0L, false).also { it.rendered = 50L }
        var replaced: Dec? = null
        val builds = mutableListOf<Long>()
        val closedAliveAtBuild = mutableListOf<Boolean>()

        fun params(now: Long) {
            var gaveWay = false
            replaced?.let { if (it.released) { replaced = null; gaveWay = true } }
            val d0 = dec
            val wait = Cast.rebuildNow(on, replaced == null,
                if (d0 != null && d0.byGiveWay) now - d0.builtAt else -1L, d0?.rendered ?: 0L)
            if (wait != Cast.Rebuild.GO && (d0 != null || wait == Cast.Rebuild.WAIT_RELEASE)) return
            if (d0 != null) {
                if (!w.mayGiveWay(now, d0.builtAt, d0.rendered)) return
                dec = null; d0.released = releaseAtClose; gaveWay = true
                if (on) {
                    w.rebase(0L)
                    if (!d0.released) { replaced = d0; return }
                }
                closedAliveAtBuild += !d0.released
            }
            dec = Dec(now, gaveWay); builds += now
        }
    }

    @Test
    fun aBurstOfParameterSetsAfterAnAskMakesOneRebuild() {
        // proof 5: three rebuilds inside about 0.1 s at each ask (SPS and PPS each call back; the wait after an ask is 0)
        val on = Path(on = true)
        assertTrue(on.w.onJoinStall(1_000L, 900L, 50L, everyAsk = true))
        for (t in 1_010L..1_100L step 15L) on.params(t)   // SPS, PPS, SPS, PPS... inside 0.1 s
        assertEquals("one rebuild for the burst", listOf(1_010L), on.builds)

        val off = Path(on = false)
        assertTrue(off.w.onJoinStall(1_000L, 900L, 50L, everyAsk = true))
        for (t in 1_010L..1_100L step 15L) off.params(t)
        assertEquals("off: queue DD's burst of three", 3, off.builds.size)
        assertTrue(off.builds.last() - off.builds.first() < 100L)
    }

    @Test
    fun theNextRebuildOfAnAskWaitsForTheBoundWhenNoOutputCame() {
        val p = Path(on = true)
        p.w.onJoinStall(1_000L, 900L, 50L, everyAsk = true)
        for (t in 1_010L..2_000L step 16L) p.params(t)   // a keyframe's parameter sets ~60 a second, no output at all
        assertEquals(ResumeWatch.MAX_GIVE_WAY, p.builds.size)   // the loop bound stays: 3 an ask
        p.builds.zipWithNext().forEach { (a, b) -> assertTrue("spaced ${b - a}", b - a >= Cast.REBUILD_SPACING_MS) }
        assertTrue("three fit inside the ask's bound", p.builds.last() - 1_000L <= Cast.STALL_ASK_BOUND_MS)
    }

    @Test
    fun aRebuiltDecoderThatShowsAFrameIsNotRebuiltAgain() {
        val p = Path(on = true)
        p.w.onJoinStall(1_000L, 900L, 50L, everyAsk = true)
        p.params(1_010L)
        p.dec!!.rendered = 1L   // its first output (fewer than the old decoder's 50: the stale count used to rebuild it)
        for (t in 1_020L..1_900L step 16L) p.params(t)
        assertEquals(listOf(1_010L), p.builds)
    }

    @Test
    fun aRebuildWaitsWhileTheDecoderItReplacesIsStillAlive() {
        val p = Path(on = true, releaseAtClose = false)   // its release has not finished when close() returns
        p.w.onJoinStall(1_000L, 900L, 50L, everyAsk = true)
        p.params(1_010L)
        assertNull("given way, nothing built while the old one is alive", p.dec)
        val held = p.replaced!!
        for (t in 1_020L..1_400L step 16L) p.params(t)
        assertTrue("still nothing built", p.builds.isEmpty())
        held.released = true
        p.params(1_420L)
        assertEquals("built at the next parameter sets after the release", listOf(1_420L), p.builds)
        assertFalse(p.closedAliveAtBuild.any { it })
        assertTrue("the deferred build is the give-way's: the next waits", p.dec!!.byGiveWay)
        p.params(1_440L)
        assertEquals(listOf(1_420L), p.builds)

        val off = Path(on = false, releaseAtClose = false)
        off.w.onJoinStall(1_000L, 900L, 50L, everyAsk = true)
        off.params(1_010L)
        assertEquals("off: built beside the live one, as queue DD", listOf(true), off.closedAliveAtBuild)
    }

    @Test
    fun theRuleItself() {
        assertEquals(Cast.Rebuild.GO, Cast.rebuildNow(false, false, 0L, 0L))
        assertEquals(Cast.Rebuild.WAIT_RELEASE, Cast.rebuildNow(true, false, -1L, 0L))
        assertEquals(Cast.Rebuild.WAIT_OUTPUT, Cast.rebuildNow(true, true, 0L, 0L))
        assertEquals(Cast.Rebuild.WAIT_OUTPUT, Cast.rebuildNow(true, true, Cast.REBUILD_SPACING_MS - 1, 0L))
        assertEquals(Cast.Rebuild.GO, Cast.rebuildNow(true, true, Cast.REBUILD_SPACING_MS, 0L))
        assertEquals("a first output ends the wait", Cast.Rebuild.GO, Cast.rebuildNow(true, true, 10L, 1L))
        assertEquals("not built by a give-way: no wait", Cast.Rebuild.GO, Cast.rebuildNow(true, true, -1L, 0L))
        assertEquals("debug.privyhub.one_rebuild", Cast.ONE_REBUILD_PROPERTY)
        assertTrue(BuildIdentity.DEBUG_PROPERTIES.contains(Cast.ONE_REBUILD_PROPERTY))
    }

    // ---- B383 -----------------------------------------------------------------------------------------------------------

    private fun n(kind: String, text: String = "Moved to the TV") = Cast.Notice(kind, text, "r1", false, 0.2)

    @Test
    fun onlyACloseOnANoticeHandsTheNotice() {
        assertTrue(Cast.handsNotice(true, true, n("moved")))
        assertTrue(Cast.handsNotice(true, true, n("ended", "Ended on the TV")))
        assertFalse("off: nothing handed", Cast.handsNotice(false, true, n("moved")))
        assertFalse("not a close on a notice", Cast.handsNotice(true, false, n("moved")))
        for (k in listOf("move_failed", "started", "", "cast")) assertFalse(k, Cast.handsNotice(true, true, n(k)))
    }

    @Test
    fun theMenuTakesTheHandedNoticeOnceAndOnlyFresh() {
        Cast.takeHandedNotice(0L)   // nothing left from another test
        Cast.handNotice(n("moved"), 1_000L)
        assertEquals(n("moved"), Cast.takeHandedNotice(1_090L))   // proof 5: the menu's first frame 0.09-0.43 s after
        assertNull("once", Cast.takeHandedNotice(1_100L))
        Cast.handNotice(n("moved"), 1_000L)
        assertNull("too old: the menu came back for something else", Cast.takeHandedNotice(1_000L + Cast.HANDED_NOTICE_MAX_MS + 1))
        assertNull(Cast.takeHandedNotice(9_000L))
    }

    @Test
    fun theBarFromTheHandedNotice() {
        assertEquals(Cast.HandedBar.MOVED, Cast.handedBar(true, n("moved")))
        assertEquals("the hold's name", "the TV", Cast.movedToName(n("moved")))
        assertEquals(Cast.HandedBar.ENDED, Cast.handedBar(true, n("ended", "Ended on the TV")))
        assertEquals(Cast.HandedBar.NONE, Cast.handedBar(true, n("move_failed", "The TV couldn't start it.")))
        assertEquals("without the switch: as before", Cast.HandedBar.NONE, Cast.handedBar(false, n("moved")))
        // the hold the bar draws: owned here by the last read, shown elsewhere until the hub says so too
        val here = Cast.ownerWord(true, false, true, "", "g1")
        assertEquals(false, Cast.shownWord(here, "the TV", 90L).ownedHere)
        assertEquals("the TV", Cast.shownWord(here, "the TV", 90L).ownerName)
        assertEquals("a key the poll's read of the same notice matches", Cast.noticeKey(n("moved")),
            Cast.noticeKey(Cast.Notice("moved", "Moved to the TV", "r1", false, 1.4)))
        assertEquals(listOf(true, true), listOf("debug.privyhub.hand_notice", "debug.privyhub.not_owner_notice")
            .map { BuildIdentity.DEBUG_PROPERTIES.contains(it) })
    }

    // ---- B384 -----------------------------------------------------------------------------------------------------------

    @Test
    fun aNotOwnerInAMoveIsReadAsTheNotice() {
        assertEquals(Cast.NotOwnerRead.NOTICE, Cast.notOwnerRead(true, moving = true, closingOnNotice = false, noticeReadable = true))
        assertEquals(Cast.NotOwnerRead.NOTICE, Cast.notOwnerRead(true, moving = true, closingOnNotice = false, noticeReadable = false))
        assertEquals("Moved to the TV", Cast.movedWords("the TV"))
        assertEquals("Moved to another device", Cast.movedWords(""))
        assertTrue(Cast.closesStream(Cast.Notice("moved", Cast.movedWords("the TV"), null, false, 0.0)))
        for (raw in listOf<Any?>(1, true, "1", "true")) assertTrue("$raw", Cast.answerSaysMoving(raw))
        for (raw in listOf<Any?>(null, 0, false, "", "0")) assertFalse("$raw", Cast.answerSaysMoving(raw))
    }

    @Test
    fun aNotOwnerWhileTheMovedNoticeIsReadKeepsTheNoticeWords() {
        // proof 5: the heartbeat's not_owner came in the moment of the move (tonight's hub sends no moving word)
        assertEquals(Cast.NotOwnerRead.CLOSING, Cast.notOwnerRead(true, moving = false, closingOnNotice = true, noticeReadable = true))
        assertEquals("the notice read first", Cast.NotOwnerRead.READ_FIRST,
            Cast.notOwnerRead(true, moving = false, closingOnNotice = false, noticeReadable = true))
    }

    @Test
    fun aPlainNotOwnerKeepsItsWords() {
        assertEquals("no notice to read", Cast.NotOwnerRead.PLAIN,
            Cast.notOwnerRead(true, moving = false, closingOnNotice = false, noticeReadable = false))
        for (m in listOf(true, false)) for (c in listOf(true, false)) for (r in listOf(true, false)) {
            assertEquals("off: queue DD's words at once", Cast.NotOwnerRead.PLAIN, Cast.notOwnerRead(false, m, c, r))
        }
        assertTrue(Cast.notOwnerWords("the TV").contains("so it can't open here"))
    }
}
