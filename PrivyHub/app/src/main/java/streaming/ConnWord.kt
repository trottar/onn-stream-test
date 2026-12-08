package com.safeiot.privyhub.streaming

/**
 * B421 (queue DI): the connection in use, said one way by the health beat (B391, `debug.privyhub.device_health`), a
 * game's report (B288, under `debug.privyhub.overlay_in_app` / the setting) and a movie's report (B392,
 * `debug.privyhub.movie_report`). Before, each said its own thing: on 12-08 the TV box's beat said `in_app` /
 * `setting` (the setting alone), its game said `overlay_system` / `lan_answered_through_vpn` (the start's choice) and
 * its movie said `in_app_not_running`, while the Tailscale app carried all three.
 *
 * The words: [IN_APP] (PrivyHub's own connection carries), [TAILSCALE_APP], [HOME_NETWORK] (straight over the local
 * network) or [NONE]. Who decided: `property` / `setting` (what was asked is what carries) or [BY_FALLBACK] (the
 * app's own connection was asked for and something else carries), with why. Pure; the Android facts are gathered by
 * [factsNow]. Never an address or a name.
 */
object ConnWord {
    const val IN_APP = "in_app"
    const val TAILSCALE_APP = "tailscale_app"
    const val HOME_NETWORK = "home_network"
    const val NONE = "none"
    const val BY_FALLBACK = "fallback"

    /**
     * [inAppMode] 0 = the app's own connection off; [decidedWhy] "property" / "setting" / "off" (OverlayInApp.decide);
     * [ownActive] its node up with the calls on it; [ownConn] the node's word (direct, relayed, other); [fallbackCarrying]
     * B395's fallback carrying, [fallbackWhy] the trouble that moved it; [gatePath] / [gateWhy] the last path chosen
     * (OverlayGate; null = none chosen yet); [vpnUp] a system VPN (the Tailscale app) up; [viaOverlayHost] the stored
     * host is the hub's overlay address or name.
     */
    data class Facts(
        val inAppMode: Int,
        val decidedWhy: String,
        val ownActive: Boolean,
        val ownConn: String,
        val fallbackCarrying: Boolean,
        val fallbackWhy: String?,
        val gatePath: String?,
        val gateWhy: String?,
        val vpnUp: Boolean,
        val viaOverlayHost: Boolean,
    )

    /** [own] the app's own connection: direct, relayed, no_peer or not_running. */
    data class Said(val word: String, val decidedBy: String, val why: String, val own: String) {
        /** The movie's `conn_at_start`: `in_app_<own>` while its own connection carries, else the word. */
        val startWord: String get() = if (word == IN_APP) "in_app_$own" else word
    }

    fun ownState(active: Boolean, conn: String): String = when {
        !active -> "not_running"
        conn == "direct" || conn == "relayed" -> conn
        else -> "no_peer"
    }

    /** A start's why as a report word: its own connection's failed start (`overlay_<code>`) said `own_<code>`; at most
     *  24 characters (the hub keeps a health or movie word of up to 24, device_diag.scrub). */
    fun whyWord(gateWhy: String): String =
        (if (gateWhy.startsWith("overlay_")) "own_" + gateWhy.removePrefix("overlay_") else gateWhy).take(24)

    fun of(f: Facts): Said {
        val own = ownState(f.ownActive, f.ownConn)
        if (f.inAppMode == 0) {
            val w = if (f.viaOverlayHost) TAILSCALE_APP else HOME_NETWORK
            return Said(w, "setting", "own_off", own)
        }
        val asked = if (f.decidedWhy == "property") "property" else "setting"
        if (f.fallbackCarrying) return Said(TAILSCALE_APP, BY_FALLBACK, "own_" + (f.fallbackWhy?.ifEmpty { null } ?: "trouble"), own)
        if (f.ownActive) return Said(IN_APP, asked, "own_$own", own)
        // its own connection asked for and not running: what carries is the start's choice, else the system's VPN
        val why = f.gateWhy?.takeIf { it.isNotEmpty() && f.gatePath != "overlay_in_app" }?.let { whyWord(it) } ?: "own_not_started"
        return when {
            f.gatePath == "overlay_system" || f.viaOverlayHost -> Said(TAILSCALE_APP, BY_FALLBACK, why, own)
            f.gatePath == "direct" -> Said(HOME_NETWORK, BY_FALLBACK, why, own)
            f.vpnUp -> Said(TAILSCALE_APP, BY_FALLBACK, why, own)
            else -> Said(NONE, asked, why, own)
        }
    }

    /** The facts now (any thread; one connectivity read). [storedHost] the menu's stored host. */
    fun factsNow(context: android.content.Context, storedHost: String): Facts {
        val d = OverlayInApp.decideFor(context)
        val last = OverlayGate.lastChoice
        return Facts(
            inAppMode = d.mode, decidedWhy = d.why,
            ownActive = OverlayRuntime.active, ownConn = if (OverlayRuntime.active) OverlayRuntime.conn() else "",
            fallbackCarrying = ConnFallback.carrying(), fallbackWhy = ConnFallback.chooser.carryingWhy,
            gatePath = last?.path, gateWhy = last?.why,
            vpnUp = OverlayInApp.vpnUp(context),
            viaOverlayHost = OverlayInApp.isOverlayHost(storedHost),
        )
    }

    fun now(context: android.content.Context, storedHost: String): Said = of(factsNow(context, storedHost))
}
