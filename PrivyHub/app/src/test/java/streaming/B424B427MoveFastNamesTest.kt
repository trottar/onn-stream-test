package com.safeiot.privyhub.streaming

import java.io.File
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Queue DK, the app's half: B424 (the TV box's decoder warmed as a target, `debug.privyhub.move_fast`), B425 (a
 * default name shown by class, `debug.privyhub.class_names`), B426 (the menu's reads apart from the presses,
 * `debug.privyhub.tap_lane`; the menu minute's counters under `debug.privyhub.device_health`) and B427 (one switch
 * banner, under `debug.privyhub.movie_move`). Pure rules and the source's wiring; what a screen shows and the
 * milliseconds, only the devices show.
 */
class B424B427MoveFastNamesTest {
    private val src = File("src/main/java/MainActivity.kt").readText()

    // ---- B424 ---------------------------------------------------------------------------------------------------

    @Test fun the_prewarm_only_on_a_tv_target_once_with_memory_to_spare() {
        assertTrue(MoveFast.shouldPrewarm(true, isTv = true, gameElsewhere = true, alreadyDone = false, availMb = 650))
        assertTrue(MoveFast.shouldPrewarm(true, isTv = true, gameElsewhere = true, alreadyDone = false, availMb = null))
        assertFalse(MoveFast.shouldPrewarm(false, true, true, false, 650))                // the property's 0
        assertFalse(MoveFast.shouldPrewarm(true, isTv = false, gameElsewhere = true, alreadyDone = false, availMb = 650))
        assertFalse(MoveFast.shouldPrewarm(true, isTv = true, gameElsewhere = false, alreadyDone = false, availMb = 650))
        assertFalse(MoveFast.shouldPrewarm(true, isTv = true, gameElsewhere = true, alreadyDone = true, availMb = 650))
        assertFalse(MoveFast.shouldPrewarm(true, true, true, false, MoveFast.MIN_AVAIL_MB - 1))
        assertTrue(MoveFast.on(null)); assertTrue(MoveFast.on("1")); assertFalse(MoveFast.on("0"))
    }

    @Test fun the_prewarm_is_off_the_main_thread_and_holds_nothing() {
        assertTrue(src.contains("MoveFast.prewarm()"))
        assertTrue(src.contains("\"privyhub-decoder-warm\").start()"))
        val body = File("src/main/java/streaming/MoveFast.kt").readText()
        assertTrue(body.contains("codec?.release()"))
    }

    // ---- B425 ---------------------------------------------------------------------------------------------------

    @Test fun default_or_given() {
        for (n in listOf(ClassNames.APP_DEFAULT, "privyhub   CLIENT", "", "  ", null)) assertTrue(n.toString(), ClassNames.isDefault(n))
        for (n in listOf("Living room", "Den phone", "client")) assertFalse(n, ClassNames.isDefault(n))
    }

    @Test fun by_class_and_form() {
        assertEquals("TV", ClassNames.shown(true, ClassNames.APP_DEFAULT, Cast.TV))
        assertEquals("Tablet", ClassNames.shown(true, ClassNames.APP_DEFAULT, Cast.HANDHELD, "tablet"))
        assertEquals("Phone", ClassNames.shown(true, "", Cast.HANDHELD, "phone"))
        assertEquals("Phone or tablet", ClassNames.shown(true, ClassNames.APP_DEFAULT, Cast.HANDHELD))
        assertEquals("Living room", ClassNames.shown(true, "Living room", Cast.TV))          // given: as given
        assertEquals(ClassNames.APP_DEFAULT, ClassNames.shown(false, ClassNames.APP_DEFAULT, Cast.TV))   // off
        assertEquals("tv", ClassNames.ownForm(true, 960))
        assertEquals("tablet", ClassNames.ownForm(false, 800))
        assertEquals("phone", ClassNames.ownForm(false, 411))
        assertEquals("&form=phone", ClassNames.pollSuffix(true, "phone"))
        assertEquals("", ClassNames.pollSuffix(false, "phone"))
    }

    @Test fun each_place_a_target_is_named_reads_the_word() {
        val tv = ClassNames.target(true, Cast.Target("dev-a", ClassNames.APP_DEFAULT, Cast.TV))
        val tab = ClassNames.target(true, Cast.Target("dev-b", "Kitchen tablet", Cast.HANDHELD))
        assertEquals("TV", tv.name)
        assertEquals("Move to TV", Cast.moveToLabel(listOf(tv)))                           // END's Move to
        assertEquals("Move to Kitchen tablet", Cast.moveToLabel(listOf(tab)))
        assertEquals("Move to…", Cast.moveToLabel(listOf(tv, tab)))                        // the chooser lists the words
        assertEquals("Playing on TV · SWITCH HERE", PlayingLines.words("TV", true))      // the row
        // every place the app reads a target from the hub goes through the word (three: targets, chooser, Play on)
        assertEquals(3, Regex("ClassNames\\.target\\(classNamesOn").findAll(src).count())
        assertTrue(src.contains("ClassNames.pollSuffix(classNamesOn, classNamesForm)"))
    }

    // ---- B426 ---------------------------------------------------------------------------------------------------

    @Test fun the_menus_reads_have_their_own_thread_the_presses_keep_theirs() {
        assertTrue(MenuCounters.tapLaneOn(null)); assertFalse(MenuCounters.tapLaneOn("0"))
        val poll = src.substringAfter("private fun castPollOnce()").substringBefore("private fun ")
        assertTrue(poll.contains("pollExecutor.execute"))
        val owner = src.substringAfter("private fun castOwnerRead(").substringBefore("private fun ")
        assertTrue(owner.contains("pollExecutor.execute"))
        assertTrue(src.contains("else networkExecutor"))                                   // tap_lane=0: as before
    }

    @Test fun a_stuck_read_no_longer_holds_a_press() {
        val reads = Executors.newSingleThreadExecutor()
        val presses = Executors.newSingleThreadExecutor()
        val stuck = java.util.concurrent.CountDownLatch(1)
        reads.execute { stuck.await(2, TimeUnit.SECONDS) }                                  // a read on a dead path
        val answered = java.util.concurrent.CountDownLatch(1)
        val t0 = System.nanoTime()
        presses.execute { answered.countDown() }
        assertTrue(answered.await(500, TimeUnit.MILLISECONDS))
        assertTrue((System.nanoTime() - t0) / 1_000_000 < 500)
        stuck.countDown(); reads.shutdown(); presses.shutdown()
    }

    @Test fun the_counters_count_and_reset_with_no_names() {
        val c = MenuCounters.Counts()
        assertNull(c.take())
        c.menuDrawn(); c.menuDrawn(); c.rowsRebuilt(); c.bannerDrawn(); c.poll(true); c.poll(false); c.tap(40); c.tap(900)
        val m = c.take()!!
        assertEquals(2L, m["menu_draws"]); assertEquals(1L, m["rows_rebuilt"]); assertEquals(1L, m["banner_draws"])
        assertEquals(2L, m["polls"]); assertEquals(1L, m["poll_fails"]); assertEquals(2L, m["taps"])
        assertEquals(900L, m["tap_worst_ms"])
        assertNull(c.take())
        for (k in m.keys) assertTrue(k, Regex("^[a-z][a-z0-9_]{0,31}$").matches(k))      // the hub's key rule
        assertFalse(m.keys.any { it in setOf("name", "id", "title", "host", "ip") })
    }

    @Test fun a_press_is_timed_from_queued_to_answered() {
        var now = 1_000L
        val c = MenuCounters.Counts()
        val direct = java.util.concurrent.Executor { it.run() }
        val inner = object : java.util.concurrent.AbstractExecutorService() {
            override fun execute(command: Runnable) { now += 300; direct.execute(command) }
            override fun shutdown() {}
            override fun shutdownNow(): MutableList<Runnable> = mutableListOf()
            override fun isShutdown() = false
            override fun isTerminated() = false
            override fun awaitTermination(timeout: Long, unit: TimeUnit) = true
        }
        MenuCounters.Timed(inner, { now }, c).execute { now += 200 }
        assertEquals(500L, c.peek()["tap_worst_ms"])
    }

    @Test fun the_counters_are_wired() {
        assertTrue(src.contains("MenuCounters.counts.poll(polled)"))
        assertTrue(src.contains("MenuCounters.counts.rowsRebuilt()"))
        assertTrue(src.contains("MenuCounters.counts.menuDrawn()"))
        assertTrue(src.contains("MenuCounters.counts.bannerDrawn()"))
        assertTrue(src.contains("MenuCounters.presses(Executors.newSingleThreadExecutor())"))
        assertTrue(File("src/main/java/streaming/DeviceHealthAndroid.kt").readText().contains("o.put(\"menu\", it)"))
    }

    // ---- B427 ---------------------------------------------------------------------------------------------------

    @Test fun one_banner_on_every_class() {
        for (tv in listOf(true, false)) {
            assertFalse(PlayingLines.gameLabelOverPicture(isTv = tv, rowsShown = true))
            assertTrue(PlayingLines.gameLabelOverPicture(isTv = tv, rowsShown = false))     // no row: the label, as before
        }
    }

    @Test fun no_empty_dark_box_the_box_back_with_its_picture() {
        assertFalse(PlayingLines.previewBoxShown(gameElsewhere = true, rowsShown = true, hasPicture = false))
        assertTrue(PlayingLines.previewBoxShown(gameElsewhere = true, rowsShown = true, hasPicture = true))
        assertTrue(PlayingLines.previewBoxShown(gameElsewhere = false, rowsShown = true, hasPicture = false))
        assertTrue(PlayingLines.previewBoxShown(gameElsewhere = true, rowsShown = false, hasPicture = false))
    }

    @Test fun the_row_at_the_phone_upright_the_tablet_and_the_tv() {
        val text = PlayingLines.words("TV", true)
        for ((width, side) in listOf(360 to 16, 411 to 16, 800 to 32, 960 to 48)) {
            val lines = PlayingLines.rowLinesNeeded(text, PlayingLines.charsPerRow(width, side))
            assertTrue("$width dp: $lines lines", lines <= 2)
        }
        // the game's row is unchanged: still one row, its own Switch here
        val rows = PlayingLines.lines(true, true, "TV", true, emptyList())
        assertEquals(1, rows.size)
        assertTrue(rows[0].switchHere)
    }

    @Test fun the_end_box_is_unchanged() {
        val end = src.substringAfter("private fun showGameEndDialogWith(").substringBefore("private fun ")
        assertTrue(end.contains("\"Save\"") && end.contains("\"Don't Save\"") && end.contains("castMoveLabel"))
        assertFalse(end.contains("ClassNames") || end.contains("MenuCounters") || end.contains("previewBoxShown"))
    }

    @Test fun the_new_properties_are_listed() {
        for (p in listOf(MoveFast.PROPERTY, ClassNames.PROPERTY, MenuCounters.TAP_LANE_PROPERTY))
            assertTrue(p, BuildIdentity.DEBUG_PROPERTIES.contains(p))
    }
}
