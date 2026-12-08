package com.safeiot.privyhub.streaming

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/** Queue DI, B421: the connection in use said one way by the health beat, a game's report and a movie's report
 *  (ConnWord.of). Made-up facts; the 12-08 sitting's TV box is [tvBoxOn1208]. */
class B421ConnWordTest {
    private fun facts(
        mode: Int = 1, why: String = "setting", ownActive: Boolean = false, ownConn: String = "",
        carrying: Boolean = false, fallbackWhy: String? = "", gatePath: String? = null, gateWhy: String? = null,
        vpnUp: Boolean = false, viaOverlayHost: Boolean = false,
    ) = ConnWord.Facts(mode, why, ownActive, ownConn, carrying, fallbackWhy, gatePath, gateWhy, vpnUp, viaOverlayHost)

    @Test
    fun setting_own_and_own_running() {
        val d = ConnWord.of(facts(ownActive = true, ownConn = "direct", gatePath = "overlay_in_app", gateWhy = "lan_silent", vpnUp = true))
        assertEquals(ConnWord.Said("in_app", "setting", "own_direct", "direct"), d)
        assertEquals("in_app_direct", d.startWord)
        val r = ConnWord.of(facts(ownActive = true, ownConn = "relayed", gatePath = "overlay_in_app", gateWhy = "lan_silent"))
        assertEquals("in_app_relayed", r.startWord); assertEquals("setting", r.decidedBy)
        val n = ConnWord.of(facts(ownActive = true, ownConn = "none", gatePath = "overlay_in_app"))
        assertEquals("in_app_no_peer", n.startWord)
        // the property, when it decided, is said as the property
        assertEquals("property", ConnWord.of(facts(why = "property", ownActive = true, ownConn = "direct")).decidedBy)
    }

    @Test
    fun tvBoxOn1208_setting_own_own_not_running_tailscale_app_up_is_the_fallback_with_why() {
        // the beat said in_app / setting, the game overlay_system / lan_answered_through_vpn, the movie in_app_not_running
        val d = ConnWord.of(facts(gatePath = "overlay_system", gateWhy = "lan_answered_through_vpn", vpnUp = true))
        assertEquals(ConnWord.Said("tailscale_app", "fallback", "lan_answered_through_vpn", "not_running"), d)
        assertEquals("tailscale_app", d.startWord)     // the movie's conn_at_start, as the beat's in_use
        // no start chosen yet (a beat before the menu's gate), the Tailscale app up: still its fallback, and why
        assertEquals(ConnWord.Said("tailscale_app", "fallback", "own_not_started", "not_running"),
                     ConnWord.of(facts(vpnUp = true)))
        // B395's fallback carrying: said with the trouble that moved it
        assertEquals(ConnWord.Said("tailscale_app", "fallback", "own_no_peer", "no_peer"),
                     ConnWord.of(facts(ownActive = true, ownConn = "none", carrying = true, fallbackWhy = "no_peer", vpnUp = true)))
        // its own connection's start failed: the start's code is the why
        assertEquals(ConnWord.Said("home_network", "fallback", "own_timeout", "not_running"),
                     ConnWord.of(facts(gatePath = "direct", gateWhy = "overlay_timeout")))
        assertEquals(ConnWord.Said("home_network", "fallback", "lan_answered", "not_running"),
                     ConnWord.of(facts(gatePath = "direct", gateWhy = "lan_answered")))
    }

    @Test
    fun setting_system_the_own_connection_off() {
        assertEquals(ConnWord.Said("home_network", "setting", "own_off", "not_running"),
                     ConnWord.of(facts(mode = 0, why = "off", vpnUp = true)))
        assertEquals(ConnWord.Said("tailscale_app", "setting", "own_off", "not_running"),
                     ConnWord.of(facts(mode = 0, why = "off", viaOverlayHost = true, vpnUp = true)))
    }

    @Test
    fun nothing_up() {
        assertEquals(ConnWord.Said("none", "setting", "own_not_started", "not_running"), ConnWord.of(facts()))
        // a start chosen for its own connection whose node is gone since: not its start's why
        assertEquals(ConnWord.Said("none", "setting", "own_not_started", "not_running"),
                     ConnWord.of(facts(gatePath = "overlay_in_app", gateWhy = "lan_silent")))
        assertEquals(ConnWord.Said("none", "setting", "own_loopback_host", "not_running"),
                     ConnWord.of(facts(gatePath = "none", gateWhy = "overlay_loopback_host")))
    }

    @Test
    fun every_why_is_a_word_the_hub_keeps() {
        val token = Regex("^[a-z0-9_]{1,24}$")   // device_diag.scrub's token
        for (w in listOf("lan_answered_through_vpn", "overlay_control_unreachable", "overlay_forwarder_sign_in_refused",
                         "host_is_overlay", "lan_answered", "overlay_sign_in_not_done")) {
            assertTrue(w, token.matches(ConnWord.whyWord(w)))
        }
        assertEquals("lan_answered_through_vpn", ConnWord.whyWord("lan_answered_through_vpn"))
        assertEquals("own_control_unreachable", ConnWord.whyWord("overlay_control_unreachable"))
        val all = listOf(facts(), facts(vpnUp = true), facts(mode = 0), facts(ownActive = true, ownConn = "relayed"),
                         facts(carrying = true, fallbackWhy = "calls_failing"), facts(gatePath = "direct", gateWhy = "overlay_control_unreachable"))
        for (f in all) { val s = ConnWord.of(f); for (w in listOf(s.word, s.decidedBy, s.why, s.startWord)) assertTrue(w, token.matches(w)) }
    }

    @Test
    fun the_fallbacks_why_kept_while_it_carries_and_cleared_back() {
        val c = ConnFallback.Chooser()
        assertEquals("", c.carryingWhy)
        c.look(0L, ConnFallback.Look.NO_PEER, false)
        assertEquals(ConnFallback.Act.PROBE_FALLBACK, c.look(ConnFallback.TROUBLE_MS, ConnFallback.Look.NO_PEER, false))
        c.probed(ConnFallback.TROUBLE_MS + 10L, true)
        assertEquals("no_peer", c.carryingWhy)
        c.look(10_000L, ConnFallback.Look.OK, true)
        c.look(10_000L + ConnFallback.STEADY_MS, ConnFallback.Look.OK, true)
        assertEquals(false, c.carrying); assertEquals("", c.carryingWhy)
    }

    @Test
    fun all_three_reports_take_it_from_the_one_function() {
        val health = File("src/main/java/streaming/DeviceHealthAndroid.kt").readText()
        val movie = File("src/main/java/streaming/MovieReportAndroid.kt").readText()
        val game = File("src/main/java/streaming/NativeStreamActivity.kt").readText()
        assertTrue(health.contains("ConnWord.now(app,"))
        assertTrue(movie.contains("ConnWord.now(activity, host())"))
        assertTrue(game.contains("overlayConnSaid = try { ConnWord.now(this, host) }"))
        assertTrue(!health.contains("connInUse(") && !movie.contains("\"in_app_not_running\""))
        val gate = File("src/main/java/streaming/OverlayInApp.kt").readText()
        assertEquals(3, Regex("lastChoice = ").findAll(gate).count())   // every end of a gate's choice
    }
}
