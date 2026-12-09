package com.safeiot.privyhub

import android.content.Intent
import com.safeiot.privyhub.identity.PrivyHubIdentity
import com.safeiot.privyhub.identity.hubMediaDataSourceFactory
import com.safeiot.privyhub.vod.VodRetryAndroid
import com.safeiot.privyhub.vod.VodRetryController
import com.safeiot.privyhub.vod.VodRetryFlag
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.drawable.BitmapDrawable

import com.safeiot.privyhub.streaming.NativeStreamActivity
import com.safeiot.privyhub.streaming.HandheldStreamActivity
import com.safeiot.privyhub.streaming.GameStreamStatusUi
import com.safeiot.privyhub.streaming.DiscChange
import com.safeiot.privyhub.streaming.DiscSafe
import com.safeiot.privyhub.streaming.Cast
import com.safeiot.privyhub.streaming.PausedBar
import com.safeiot.privyhub.streaming.Ps2Patches
import com.safeiot.privyhub.diagnostics.DiagnosticsActivity

import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.text.InputType
import android.util.Log
import android.util.LruCache
import android.view.Gravity
import android.view.KeyEvent
import android.view.View
import android.view.ViewGroup
import android.widget.Button
import android.widget.CheckBox
import android.widget.EditText
import android.widget.GridLayout
import android.widget.ImageView
import android.widget.TextView
import android.widget.Toast

import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.activity.OnBackPressedCallback
import androidx.activity.result.ActivityResultLauncher
import androidx.activity.result.contract.ActivityResultContracts
import androidx.core.content.ContextCompat

import androidx.media3.common.AudioAttributes
import androidx.media3.common.C
import androidx.media3.common.MediaItem
import androidx.media3.common.PlaybackException
import androidx.media3.common.Player
import androidx.media3.common.util.UnstableApi
import androidx.media3.exoplayer.DefaultLoadControl
import androidx.media3.datasource.DefaultHttpDataSource
import androidx.media3.exoplayer.ExoPlayer
import androidx.media3.exoplayer.source.DefaultMediaSourceFactory
import androidx.media3.ui.PlayerView

import org.json.JSONArray
import org.json.JSONObject

import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder
import java.nio.charset.StandardCharsets
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors
import com.safeiot.privyhub.streaming.MovieStopBox.Place as MovieStopPlace


@UnstableApi
class MainActivity : AppCompatActivity() {

    private var player: ExoPlayer? = null

    // B35: the movie player's retry, only with debug.privyhub.vod_retry=1 and VOD (never live). null = today.
    private var vodRetry: VodRetryAndroid? = null

    private lateinit var playerView: PlayerView
    private lateinit var previewPlayerHost: ViewGroup
    private lateinit var fullscreenPlayerHost: ViewGroup

    private lateinit var topControlBar: View
    private lateinit var sourceScroll: View
    private lateinit var sourceGrid: GridLayout
    private lateinit var breadcrumbText: TextView
    private lateinit var statusText: TextView

    private lateinit var backButton: Button
    private lateinit var refreshButton: Button
    private lateinit var settingsButton: Button
    private lateinit var stopButton: Button

    private lateinit var nowPlayingBar: ViewGroup
    private lateinit var nowPlayingTitle: TextView
    private lateinit var nowPlayingProgress: TextView
    private lateinit var restartButton: Button
    private lateinit var gameSaveButton: Button
    private lateinit var gameLoadButton: Button
    private lateinit var gameEndButton: Button
    // B71: "Change disc" on a multi-disc session (debug.privyhub.disc_change=0 = today: never shown)
    private lateinit var gameDiscButton: Button
    private var gameSessionDiscs: DiscChange.State? = null
    private val discChangeOn: Boolean by lazy { DiscChange.fromSystem() }
    // B73: the four-button bar fits the TV (debug.privyhub.paused_bar_fit=0 = B71's bar); a one-disc bar is never touched
    private val pausedBarFitOn: Boolean by lazy { PausedBar.fromSystem() }
    // B74: the disc change made safe (debug.privyhub.disc_safe=0 = B71's flow)
    private val discSafeOn: Boolean by lazy { DiscSafe.fromSystem() }
    // B80: a PS2 title's PCSX2 patches in Extras (debug.privyhub.ps2_patches=0 = today's Extras)
    private val ps2PatchesOn: Boolean by lazy { Ps2Patches.fromSystem() }
    private var pausedBarSaved: IntArray? = null
    private var pausedBarSavedDiscText: CharSequence? = null
    private var pausedBarApplied = false
    private lateinit var gameSessionPreview: ImageView
    private lateinit var gameSessionPreviewLabel: TextView
    private var gameSessionPreviewBitmap: Bitmap? = null

    // PrivyHub A2/A3 patch 01: persistent paused game-session banner.
    // PrivyHub A3 patch 11v2: frozen gameplay banner frame.
    private var gameSessionActive = false

    private var recoveryPromptVisible = false
    private var gameSessionPaused = false
    private var gameSessionTitle: String? = null

    private var isFullscreen =
        false

    /*
     * A fullscreen TV channel change must be allowed to replace the
     * ExoPlayer without briefly exposing the catalog UI.
     */
    private var preserveFullscreenOnNextPlayback =
        false

    // B426 (queue DK): each press's request timed from queued to answered for the health beat (device_health only)
    private val networkExecutor: ExecutorService =
        com.safeiot.privyhub.streaming.MenuCounters.presses(Executors.newSingleThreadExecutor())

    // B426: the menu's 1-s reads on their own thread (debug.privyhub.tap_lane=0: the presses' one thread, as before)
    private val pollExecutor: ExecutorService by lazy {
        if (com.safeiot.privyhub.streaming.MenuCounters.tapLaneFromSystem()) Executors.newSingleThreadExecutor()
        else networkExecutor
    }

    /*
     * TV-state push/pull operations can wait on the Linux companion for
     * many seconds. Keep them serialized with each other without occupying
     * the general navigation/catalog executor.
     */
    private val tvStateSyncExecutor: ExecutorService =
        Executors.newSingleThreadExecutor()

    // PrivyHub Phase A6 box art: artwork loading is isolated from
    // companion control requests so a slow/missing cover can never
    // delay launch, Save/Load, or library navigation.
    private val gameArtworkExecutor: ExecutorService =
        Executors.newFixedThreadPool(2)

    private val gameArtworkCache =
        object : LruCache<String, Bitmap>(
            12 * 1024
        ) {

            override fun sizeOf(
                key: String,
                value: Bitmap
            ): Int {

                return maxOf(
                    1,
                    value.byteCount / 1024
                )
            }
        }

    private val navigationStack =
        mutableListOf<SourceNode>()

    private var rootNodes:
        List<SourceNode> =
        emptyList()

    private var activeSourceId:
        String? =
        null

    private var currentSourceId:
        String? =
        null

    private var currentSourceName:
        String? =
        null

    private var currentPlayback:
        PlaybackInfo? =
        null

    private val playbackUiHandler =
        Handler(
            Looper.getMainLooper()
        )

    private var playbackUiTicks =
        0

    private lateinit var tvRepository:
        TvRepository

    private lateinit var tvEpgRepository:
        TvEpgRepository

    private lateinit var tvStateSyncClient:
        TvStateSyncClient

    /*
     * Optional NFL Game Finder add-on. This remains outside the base
     * PrivyHub TV feature set.
     */
    private lateinit var nflRepository:
        NflRepository

    private val nflGameActions =
        mutableMapOf<String, NflGameAvailability>()

    private lateinit var tvBackupExportLauncher:
        ActivityResultLauncher<String>

    private lateinit var tvBackupImportLauncher:
        ActivityResultLauncher<Array<String>>

    private var tvPlaybackQueue:
        List<String> =
        emptyList()

    private var tvPlaybackQueueIndex =
        -1

    private val tvPageActions =
        mutableMapOf<String, TvPageRequest>()

    private val tvResultPages =
        mutableMapOf<String, TvPageRequest>()

    private var tvNodeSequence =
        0


    companion object {
        // B308: the settings window opens with the keyboard hidden (a field shows it when selected)
        const val SETTINGS_SOFT_INPUT =
            android.view.WindowManager.LayoutParams.SOFT_INPUT_STATE_ALWAYS_HIDDEN or
                android.view.WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE

        private const val TAG =
            "PrivyHub"

        private const val PREFS_NAME =
            "privyhub_settings"

        private const val PREF_COMPANION_HOST =
            "companion_host"

        // PrivyHub Phase A5: direct game-launch behavior.
        private const val PREF_GAME_AUTO_OPEN_AFTER_LAUNCH =
            "game_auto_open_after_launch"

        private const val PREF_TV_LANGUAGE =
            "tv_language"

        private const val PREF_TV_LANGUAGE_NAME =
            "tv_language_name"

        private const val PREF_TV_COUNTRY =
            "tv_country"

        private const val PREF_TV_COUNTRY_NAME =
            "tv_country_name"

        private const val TV_PAGE_SIZE =
            80

        private const val CONTROL_PORT =
            8765

        // D-BASE-R2: consecutive companion-unreachable poll failures
        // tolerated before the game-session banner is cleared. Two retries
        // 350 ms apart absorb an ordinary blip; beyond that the banner is
        // asserting a session nothing can confirm.
        private const val UNREACHABLE_RETRIES =
            2

        private const val UNREACHABLE_RETRY_DELAY_MS =
            350L

        private const val UNREACHABLE_STATUS_TEXT =
            "Companion unreachable"

        private const val DEFAULT_MEDIA_PORT =
            8000

        private const val CONTROL_CONNECT_TIMEOUT_MS =
            5_000

        /*
         * The companion owns live-source startup retries,
         * so a source-start request can legitimately take
         * roughly 45 seconds.
         */
        private const val CONTROL_READ_TIMEOUT_MS =
            60_000

        private const val CATALOG_READ_TIMEOUT_MS =
            10_000

        /*
         * A resume prompt is unnecessary for trivial
         * playback positions.
         */
        private const val MIN_RESUME_POSITION_MS =
            30_000L

        private const val CONTINUE_WATCHING_ID =
            "__continue_watching"

        /*
         * A public IPTV stream can fail transiently. Remember failures
         * locally on the onn for six hours so browsing can deprioritize
         * channels that just failed without burdening the companion.
         */
        private const val IPTV_FAILURE_TTL_MS =
            6L * 60L * 60L * 1_000L

        /*
         * Update the Now Playing display every second.
         */
        private const val PLAYBACK_UI_INTERVAL_MS =
            1_000L

        /*
         * Persist VOD progress every ten UI ticks
         * (approximately every ten seconds).
         */
        private const val PROGRESS_SAVE_EVERY_TICKS =
            10
    }


    data class PlaybackInfo(
        val type: String,
        val port: Int,
        val path: String,
        val url: String? = null,
        val referrer: String? = null,
        val userAgent: String? = null
    )


    data class SourceNode(
        val id: String,
        val name: String,
        val nodeType: String,
        val children: List<SourceNode> = emptyList(),
        val playback: PlaybackInfo? = null,
        val lazyPath: String? = null,
        val artworkPath: String? = null
    )


    data class PlaybackProgress(
        val positionMs: Long,
        val durationMs: Long,
        val updatedAtMs: Long,
        val completed: Boolean
    )


    data class TvPageRequest(
        val title: String,
        val mode: String,
        val value: String = "",
        val offset: Int = 0,
        val includeHidden: Boolean = false,
        val paginate: Boolean = true,
        val limit: Int = TV_PAGE_SIZE
    )


    private val playbackUiRunnable =
        object : Runnable {

            override fun run() {

                updateNowPlayingUi()

                playbackUiTicks++


                if (
                    playbackUiTicks >=
                    PROGRESS_SAVE_EVERY_TICKS
                ) {

                    playbackUiTicks =
                        0

                    saveCurrentProgress()
                }


                if (player != null) {

                    playbackUiHandler.postDelayed(
                        this,
                        PLAYBACK_UI_INTERVAL_MS
                    )
                }
            }
        }


    override fun onCreate(savedInstanceState: Bundle?) {
        // B440 (queue DQ): the look's one dark theme before any view exists (debug.privyhub.look=0: the manifest's)
        com.safeiot.privyhub.streaming.LookAndroid.applyTheme(this)
        super.onCreate(savedInstanceState)

        setContentView(
            R.layout.activity_main
        )

        // B391 (queue DF): the device's health, its watchdog and its beat (debug.privyhub.device_health=0: none)
        com.safeiot.privyhub.streaming.DeviceHealthAndroid.install(application) { getCompanionHost() }
        // B395 (queue DF): the Tailscale app as the own connection's fallback (debug.privyhub.conn_fallback=0: none)
        com.safeiot.privyhub.streaming.ConnFallbackAndroid.install(this,
            { PrivyHubIdentity.effectiveHost(this, getStoredCompanionHost()) },
            { player == null || movieSession == null || vodRetry?.retrying() == true })

        tvRepository =
            TvRepository(
                this
            )

        tvEpgRepository =
            TvEpgRepository(
                this
            )

        tvStateSyncClient =
            TvStateSyncClient(
                context = this,
                repository = tvRepository
            )

        tvRepository.setDurableStateChangedListener {
            scheduleTvStatePush()
        }

        nflRepository =
            NflRepository(
                context = this,
                tvRepository = tvRepository,
                epgRepository = tvEpgRepository
            )

        tvBackupExportLauncher =
            registerForActivityResult(
                ActivityResultContracts.CreateDocument(
                    "application/json"
                )
            ) { uri ->

                if (uri != null) {
                    exportTvBackupToUri(
                        uri
                    )
                }
            }

        tvBackupImportLauncher =
            registerForActivityResult(
                ActivityResultContracts.OpenDocument()
            ) { uri ->

                if (uri != null) {
                    importTvBackupFromUri(
                        uri
                    )
                }
            }


        playerView =
            findViewById(
                R.id.player_view
            )

        previewPlayerHost =
            findViewById(
                R.id.now_playing_preview_host
            )

        fullscreenPlayerHost =
            findViewById(
                R.id.fullscreen_player_host
            )

        topControlBar =
            findViewById(
                R.id.top_control_bar
            )

        sourceScroll =
            findViewById(
                R.id.source_scroll
            )

        sourceGrid =
            findViewById(
                R.id.source_grid
            )

        breadcrumbText =
            findViewById(
                R.id.breadcrumb_text
            )

        statusText =
            findViewById(
                R.id.status_text
            )

        backButton =
            findViewById(
                R.id.button_back
            )

        refreshButton =
            findViewById(
                R.id.button_refresh
            )

        settingsButton =
            findViewById(
                R.id.button_settings
            )

        stopButton =
            findViewById(
                R.id.button_stop
            )

        nowPlayingBar =
            findViewById(
                R.id.now_playing_bar
            )

        nowPlayingTitle =
            findViewById(
                R.id.now_playing_title
            )

        nowPlayingProgress =
            findViewById(
                R.id.now_playing_progress
            )

        restartButton =
            findViewById(
                R.id.button_restart
            )


        gameSessionPreview =
            ImageView(this).apply {
                scaleType =
                    ImageView.ScaleType.FIT_CENTER
                setBackgroundColor(
                    0xFF101010.toInt()
                )
                isClickable = true
                isFocusable = true
                visibility = View.GONE
            }

        gameSessionPreviewLabel =
            TextView(this).apply {
                text = "RESUME\nPLAYING"
                textSize = 15f
                gravity = Gravity.CENTER
                setTextColor(
                    0xFFFFFFFF.toInt()
                )
                setBackgroundColor(
                    0x66000000
                )
                isClickable = true
                isFocusable = true
                visibility = View.GONE
            }

        previewPlayerHost.addView(
            gameSessionPreview,
            ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
        )

        previewPlayerHost.addView(
            gameSessionPreviewLabel,
            ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
        )


        gameSaveButton =
            createGameSessionActionButton(
                "SAVE"
            )

        gameLoadButton =
            createGameSessionActionButton(
                "LOAD"
            )

        gameEndButton =
            createGameSessionActionButton(
                "END"
            )

        // B71: hidden unless the session has more than one disc
        gameDiscButton =
            createGameSessionActionButton(
                DiscChange.LABEL
            ).apply {
                layoutParams.width = dp(150)
            }

        nowPlayingBar.addView(
            gameSaveButton
        )

        nowPlayingBar.addView(
            gameLoadButton
        )

        nowPlayingBar.addView(
            gameDiscButton
        )

        nowPlayingBar.addView(
            gameEndButton
        )


        backButton.setOnClickListener {

            navigateBack()
        }


        refreshButton.setOnClickListener {

            castApply(castMenu.onRefresh())   // B340: REFRESH reads the hub's status too (the listener, if it has casts)

            if (overlayRetry.failing) refreshOverlayPath("refresh")   // B342: REFRESH tries a failed own connection again
            // (an unreachable menu on a running connection: REFRESH's own status read below is the try)

            if (isInTv()) {

                refreshTvCatalog(
                    force = true
                )

            } else {

                loadCatalog()
            }
        }


        settingsButton.setOnClickListener {

            showCompanionSettings()
        }


        stopButton.setOnClickListener {

            // B417 (queue DI): a movie playing here stops at once, one press, whatever the game's state elsewhere
            if (gameSessionActive && !com.safeiot.privyhub.streaming.PlayingLines.stopStopsMovie(movieMovePropertyOn,
                    player != null)) {
                showGameEndDialog()
            } else {   // B403: STOP stops at once; B423: a movie playing here with a target: its box (Move to inside)
                movieStopPressed()
            }
        }


        /*
         * The Now Playing video itself is the fullscreen affordance.
         * With the controller disabled in preview mode, DPAD_CENTER/OK
         * activates this click listener instead of opening controls.
         */
        playerView.useController =
            false

        playerView.setOnClickListener {

            if (
                !isFullscreen &&
                player != null
            ) {

                setFullscreenMode(
                    true
                )
            }
        }


        restartButton.setOnClickListener {

            restartCurrentVod()
        }


        gameSessionPreview.setOnClickListener {

            if (gameSessionActive) {
                // B346: another device's game, with the hub's switch: Switch here (else today's)
                castTapBar()   // B359: Switch here, the moving words, or today's open
            }
        }

        gameSessionPreviewLabel.setOnClickListener {

            if (gameSessionActive) {
                // B346: another device's game, with the hub's switch: Switch here (else today's)
                castTapBar()   // B359: Switch here, the moving words, or today's open
            }
        }


        nowPlayingTitle.setOnClickListener {

            // B417 (queue DI): a playing movie's title is never the game's Switch here
            if (com.safeiot.privyhub.streaming.PlayingLines.titleTapIsGames(movieMovePropertyOn, gameSessionActive,
                    player != null)) {
                // B346: another device's game, with the hub's switch: Switch here (else today's)
                castTapBar()   // B359: Switch here, the moving words, or today's open
            }
        }


        gameSaveButton.setOnClickListener {

            showGameSlotDialog(
                action = "save-state"
            )
        }


        gameLoadButton.setOnClickListener {

            showGameSlotDialog(
                action = "load-state"
            )
        }


        gameEndButton.setOnClickListener {

            showGameEndDialog()
        }


        gameDiscButton.setOnClickListener {

            // B74: the warning the first time on this onn, then the chooser (property off: B71's chooser at once)
            showDiscWarningThenChooser()
        }


        onBackPressedDispatcher.addCallback(
            this,
            object : OnBackPressedCallback(true) {

                override fun handleOnBackPressed() {

                    if (isFullscreen) {

                        setFullscreenMode(
                            false
                        )

                        return
                    }


                    if (
                        navigationStack.isNotEmpty()
                    ) {

                        navigateBack()

                        return
                    }


                    isEnabled =
                        false

                    onBackPressedDispatcher.onBackPressed()
                }
            }
        )


        hideNowPlaying()

        lookInstall()   // B439-B446 (queue DQ): the look drawn on the menu's own views (0: nothing done)


        val companionHost =
            getCompanionHost()


        if (companionHost.isBlank()) {

            statusText.text =
                "Set companion host"

            renderEmptyCatalog()

            showCompanionSettings()

        } else {

            loadCatalog()
        }
    }


    /*
     * ----------------------------------------------------------------
     * COMPANION SETTINGS
     * ----------------------------------------------------------------
     */


    // G3-S2: the identity's state for the settings screen: the pairing the
    // host returned and the last refusal's reason code. No address.
    private fun identityStatusText(): String {

        val identity =
            PrivyHubIdentity.get(this)

        val pairing =
            identity.currentPairing()

        val paired =
            if (pairing == null) {
                "not paired"
            } else {
                "paired as \"${pairing.displayName}\" " +
                    "(${pairing.deviceId}); permissions: " +
                    pairing.permissions.joinToString(", ")
            }

        val setting =
            if (identity.isEnabled) "on" else "off (today's requests)"

        val reason =
            identity.lastReason?.let {
                "\nLast refusal: $it"
            }.orEmpty()

        return "Identity v2: $setting; $paired$reason"
    }


    // G3-S2: pair once with the code the hub shows. The hub opens the window
    // itself (on the hub: POST /session/pairing/open on the companion's
    // loopback; see docs/REMOTE_TRUST.md); the code lives 2 minutes.
    private fun showIdentityPairingDialog(
        host: String
    ) {

        if (host.isBlank()) {
            Toast.makeText(
                this,
                "Set the companion host first",
                Toast.LENGTH_LONG
            ).show()
            return
        }

        val codeInput =
            EditText(this).apply {
                inputType =
                    InputType.TYPE_CLASS_NUMBER
                hint =
                    "6-digit code from the hub"
                setSingleLine(true)
            }

        val nameInput =
            EditText(this).apply {
                inputType =
                    InputType.TYPE_CLASS_TEXT
                hint =
                    "Name for this device"
                setSingleLine(true)
                setText(
                    PrivyHubIdentity.get(this@MainActivity)
                        .currentPairing()?.displayName
                        ?: "PrivyHub client"
                )
            }

        val box =
            androidx.appcompat.widget.LinearLayoutCompat(this).apply {
                orientation =
                    androidx.appcompat.widget.LinearLayoutCompat.VERTICAL
                val padding = dp(24)
                setPadding(padding, padding, padding, padding)
                addView(codeInput)
                addView(nameInput)
            }

        fun runPairing(newSecret: Boolean) {
            val code = codeInput.text.toString().trim()
            val name = nameInput.text.toString().trim()
            if (code.length != 6 || name.isEmpty()) {
                codeInput.error = "Enter the 6-digit code and a name"
                return
            }
            Thread {
                val message =
                    try {
                        when (
                            val result =
                                PrivyHubIdentity.get(this).pair(
                                    host,
                                    code,
                                    name,
                                    newSecret
                                )
                        ) {
                            is com.safeiot.privyhub.identity.IdentitySession.PairResult.Paired ->
                                "Paired as \"${result.pairing.displayName}\" " +
                                    "(${result.pairing.deviceId}). Permissions: " +
                                    result.pairing.permissions.joinToString(", ")
                            is com.safeiot.privyhub.identity.IdentitySession.PairResult.Refused ->
                                "Pairing refused (${result.status}): ${result.reason}"
                        }
                    } catch (exc: Exception) {
                        "Pairing failed: ${exc.javaClass.simpleName}"
                    }
                runOnUiThread {
                    AlertDialog.Builder(this)
                        .setTitle("PrivyHub pairing")
                        .setMessage(message)
                        .setPositiveButton("OK", null)
                        .show()
                }
            }.start()
        }

        val dialog =
            AlertDialog.Builder(this)
                .setTitle("Pair with the hub")
                .setMessage(
                    "On the hub, open the pairing window, then enter the " +
                        "code it shows within 2 minutes."
                )
                .setView(box)
                .setPositiveButton("Pair", null)
                .setNeutralButton("Re-pair (new key)", null)
                .setNegativeButton("Cancel", null)
                .create()

        dialog.setOnShowListener {
            dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener {
                runPairing(newSecret = false)
                dialog.dismiss()
            }
            dialog.getButton(AlertDialog.BUTTON_NEUTRAL).setOnClickListener {
                runPairing(newSecret = true)
                dialog.dismiss()
            }
        }

        dialog.show()
    }


    // G3-S3: the host every call goes to — the "Hub host" while identity_v2
    // is on and one is set; else the stored companion host (today).
    // B309: never a loopback address on the screen; the hub's name and "PrivyHub's own connection" instead
    private fun shownHost(host: String): String =
        com.safeiot.privyhub.streaming.OverlayInApp.shownHost(
            host,
            com.safeiot.privyhub.streaming.OverlayInApp.hubNameFromSystem(
                PrivyHubIdentity.effectiveHost(this, getStoredCompanionHost())
            )
        )

    private fun getCompanionHost(): String {

        val host = PrivyHubIdentity.effectiveHost(
            this,
            getStoredCompanionHost()
        )
        // B288: loopback only while the in-app overlay path is active (the property absent = today: never)
        // B395: the Tailscale app's way while the fallback carries (debug.privyhub.conn_fallback=0: never)
        if (overlayInApp && com.safeiot.privyhub.streaming.ConnFallback.carrying()) {
            return com.safeiot.privyhub.streaming.ConnFallback.hostFor(
                com.safeiot.privyhub.streaming.OverlayRuntime.hostFor(host, true))
        }
        return if (overlayInApp) com.safeiot.privyhub.streaming.OverlayRuntime.hostFor(host, true) else host
    }

    // B288: the overlay built into the app, only with debug.privyhub.overlay_in_app=1 (false = today)
    // B303: read at each use (the setting can change in the settings dialog): the property, else the setting
    private val overlayInApp: Boolean get() = com.safeiot.privyhub.streaming.OverlayInApp.enabledFor(this)
    private var overlayGateRunning = false

    // B342 (queue CW): a failed own connection tried again by itself while the menu is in front (main thread only)
    private val overlayRetry = com.safeiot.privyhub.streaming.OverlayRetry()
    private var overlayInFront = false
    private var overlayRetryWhy = "timer"
    private val overlayRetryHandler = android.os.Handler(android.os.Looper.getMainLooper())
    private val overlayRetryTick = Runnable {
        if (overlayRetry.shouldTry(overlayInApp, overlayInFront, overlayGateRunning)) {
            if (overlayRetry.failing) refreshOverlayPath(overlayRetryWhy)
            else {   // the connection is up; the menu's last read said unreachable: read the status again
                Log.i(com.safeiot.privyhub.streaming.OverlayRuntime.TAG, "retry status why=$overlayRetryWhy misses=${overlayRetry.statusMisses}")
                refreshGameSessionBanner()
            }
        }
    }

    /** B342: the menu's status read said unreachable while its own connection runs: read again by itself. */
    private fun overlayStatusUnreachable() {
        if (!overlayInApp || overlayRetry.failing || !com.safeiot.privyhub.streaming.OverlayRuntime.active) return
        val wait = overlayRetry.onStatusUnreachable()
        overlayRetryHandler.removeCallbacks(overlayRetryTick)
        overlayRetryWhy = "timer"
        if (overlayInFront) overlayRetryHandler.postDelayed(overlayRetryTick, wait)
        Log.i(com.safeiot.privyhub.streaming.OverlayRuntime.TAG, "retry status next_in_ms=$wait misses=${overlayRetry.statusMisses}")
    }

    /** B342: the menu's status read answered (main thread). */
    private fun overlayStatusOk() {
        if (overlayRetry.statusMisses == 0) return
        Log.i(com.safeiot.privyhub.streaming.OverlayRuntime.TAG, "retry status up after=${overlayRetry.statusMisses}")
        overlayRetry.onStatusOk()
        if (!overlayRetry.failing) overlayRetryHandler.removeCallbacks(overlayRetryTick)
    }

    /** B342: Android said the network changed (B329's callback): a failing connection is tried a second later. */
    private fun overlayNetChanged(kind: String) {
        val wait = overlayRetry.onNetChange(overlayInFront, overlayGateRunning) ?: return
        overlayRetryHandler.removeCallbacks(overlayRetryTick)
        overlayRetryWhy = "net_$kind"
        overlayRetryHandler.postDelayed(overlayRetryTick, wait)
    }

    // B288: the menus' path, chosen at each resume while the property is set; the stream chooses again at its start
    private fun refreshOverlayPath(why: String = "resume") {
        if (!overlayInApp || overlayGateRunning) return
        val stored = PrivyHubIdentity.effectiveHost(this, getStoredCompanionHost())
        if (stored.isBlank()) return
        overlayGateRunning = true
        overlayRetryHandler.removeCallbacks(overlayRetryTick)
        if (overlayRetry.failing)
            Log.i(com.safeiot.privyhub.streaming.OverlayRuntime.TAG, "retry try why=$why failures=${overlayRetry.failures}")
        com.safeiot.privyhub.streaming.OverlayGate.ensure(this, stored) { choice ->
            overlayGateRunning = false
            if (com.safeiot.privyhub.streaming.OverlayRetry.isFailure(choice.why)) {
                // B342: the next try by itself: at the next network change, resume or REFRESH, else the timer
                val wait = overlayRetry.onFailed()
                overlayRetryWhy = if (wait == com.safeiot.privyhub.streaming.OverlayRetry.NET_SETTLE_MS) "net_during_try" else "timer"
                if (overlayInFront) overlayRetryHandler.postDelayed(overlayRetryTick, wait)
                Log.i(com.safeiot.privyhub.streaming.OverlayRuntime.TAG,
                    "retry next_in_ms=$wait failures=${overlayRetry.failures} in_front=$overlayInFront")
            } else {
                if (overlayRetry.failing)
                    Log.i(com.safeiot.privyhub.streaming.OverlayRuntime.TAG, "retry up path=${choice.path} after=${overlayRetry.failures}")
                overlayRetry.onUp()
            }
            if (choice.path == "overlay_in_app") {
                if (castUpAtMs == 0L) castUpAtMs = android.os.SystemClock.uptimeMillis()   // B343: for the first poll's line
                refreshCurrentGameLibraryView()
            }
            if (choice.path != "none") menuRedrawOnHubAnswered("connection_up")   // B408
            if (choice.path != "none") castApply(castMenu.onConnectionUp())   // B340: the connection is up
        }
    }


    private fun getStoredCompanionHost(): String {

        return getSharedPreferences(
            PREFS_NAME,
            MODE_PRIVATE
        ).getString(
            PREF_COMPANION_HOST,
            ""
        ) ?: ""
    }


    private fun saveCompanionHost(
        host: String
    ) {

        getSharedPreferences(
            PREFS_NAME,
            MODE_PRIVATE
        )
            .edit()
            .putString(
                PREF_COMPANION_HOST,
                host
            )
            .apply()
    }


    // PrivyHub Phase A5: new game launches can enter the proven native
    // fullscreen path automatically. The preference defaults on, while
    // keeping the existing paused Game Session handoff available.
    private fun getGameAutoOpenAfterLaunch(): Boolean {

        return getSharedPreferences(
            PREFS_NAME,
            MODE_PRIVATE
        ).getBoolean(
            PREF_GAME_AUTO_OPEN_AFTER_LAUNCH,
            true
        )
    }


    private fun saveGameAutoOpenAfterLaunch(
        enabled: Boolean
    ) {

        getSharedPreferences(
            PREFS_NAME,
            MODE_PRIVATE
        )
            .edit()
            .putBoolean(
                PREF_GAME_AUTO_OPEN_AFTER_LAUNCH,
                enabled
            )
            .apply()
    }


    // G6-HM3: the game screen choice (design g6_hm1_2026-11-19 §8): "tv" (today's screen) unless chosen
    private fun hasTouchscreen(): Boolean =
        packageManager.hasSystemFeature(android.content.pm.PackageManager.FEATURE_TOUCHSCREEN)

    private fun useHandheldGameScreen(): Boolean =
        hasTouchscreen() &&
            getSharedPreferences("privyhub_game_screen", MODE_PRIVATE).getString("mode", "tv") == "handheld"

    // G6-PHONE1: the menu on the handheld screen (one column, the top bar fitting, clear of the system bars). Made
    // the first time the handheld choice is on; without it (the TV: no touchscreen) nothing here touches a view.
    private var handheldMenuFit: com.safeiot.privyhub.streaming.HandheldMenuFit? = null

    private fun applyHandheldMenuFit() {
        val handheld = useHandheldGameScreen()
        if (!handheld && handheldMenuFit == null) return
        val fit = handheldMenuFit
            ?: com.safeiot.privyhub.streaming.HandheldMenuFit(
                root = findViewById<ViewGroup>(android.R.id.content).getChildAt(0),
                title = breadcrumbText,
                buttons = listOf(backButton, refreshButton, settingsButton, stopButton)
            ).also { handheldMenuFit = it }
        val geo = com.safeiot.privyhub.streaming.HandheldGeometry
        fit.apply(
            insets = geo.menuTakesSystemBarInsets(handheld, touchscreen = true),
            compact = geo.compactTopBar(handheld, touchscreen = true, widthDp = resources.configuration.screenWidthDp)
        )
    }

    private fun saveHandheldGameScreen(handheld: Boolean) {
        getSharedPreferences("privyhub_game_screen", MODE_PRIVATE).edit()
            .putString("mode", if (handheld) "handheld" else "tv").apply()
    }

    /**
     * B308 (queue CO): the settings rows in a scroll view. The window gives its custom view the height left after the
     * title, the message and the buttons, so a scroll view keeps Save / Cancel / Diagnostics on the screen however
     * many rows (the onn at 1920x1080 and its density, the tablet); every row stays reachable by the D-pad (the scroll
     * view follows the focus).
     */
    private fun settingsScroll(rows: View): android.widget.ScrollView {
        val dm = resources.displayMetrics
        (rows as? ViewGroup)?.let { SettingsLayout.chainFocus(it) }
        return SettingsLayout.BoundedScrollView(this, SettingsLayout.maxRowsHeightPx(dm.heightPixels, dm.density)).apply {
            isFillViewport = false
            isFocusable = false                       // the rows take the focus, not the scroll view
            descendantFocusability = ViewGroup.FOCUS_AFTER_DESCENDANTS
            addView(rows, ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT))
        }
    }

    private fun showCompanionSettings() {

        val input =
            EditText(this)

        input.inputType =
            InputType.TYPE_CLASS_TEXT or
                InputType.TYPE_TEXT_VARIATION_URI

        input.setSingleLine(
            true
        )

        input.setText(
            getStoredCompanionHost()
        )

        input.hint =
            "192.168.x.x"


        val padding =
            dp(24)

        val container =
            androidx.appcompat.widget.LinearLayoutCompat(
                this
            )

        container.orientation =
            androidx.appcompat.widget.LinearLayoutCompat.VERTICAL

        container.setPadding(
            padding,
            padding,
            padding,
            padding
        )

        container.addView(
            input,
            ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT
            )
        )


        val gameAutoOpenCheckBox =
            CheckBox(this).apply {
                text =
                    "Open games automatically after launch"
                isChecked =
                    getGameAutoOpenAfterLaunch()
            }

        container.addView(
            gameAutoOpenCheckBox,
            ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT
            )
        )


        val gameAutoOpenHint =
            TextView(this).apply {
                text =
                    "Turn this off to keep newly launched games paused " +
                        "in PrivyHub until you open the Game Session."
                textSize =
                    13f
            }

        container.addView(
            gameAutoOpenHint,
            ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT
            )
        )


        // G3-S2: the paired identity (identity_v2), default off.
        val identityCheckBox =
            CheckBox(this).apply {
                text =
                    "Use paired identity (identity v2)"
                isChecked =
                    PrivyHubIdentity.isEnabled(
                        this@MainActivity
                    )
            }

        container.addView(
            identityCheckBox,
            ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT
            )
        )

        // G6-HM3: the game screen choice, only on a device with a touchscreen (off = the TV screen, as today)
        val handheldCheckBox =
            if (hasTouchscreen()) CheckBox(this).apply {
                text = "Handheld game screen (portrait, touch buttons)"
                isChecked = useHandheldGameScreen()
            }.also {
                container.addView(
                    it,
                    ViewGroup.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT,
                        ViewGroup.LayoutParams.WRAP_CONTENT
                    )
                )
            } else null

        // G3-S3: "Hub host" overrides the companion host while identity v2 is
        // on (the hub's tailnet name, off-site); empty = the companion host.
        val hubHostInput =
            EditText(this).apply {
                // B296: no suggestions (nothing left composing), the Done key, no full-screen editor
                inputType =
                    com.safeiot.privyhub.identity.HubHostField.INPUT_TYPE
                imeOptions =
                    com.safeiot.privyhub.identity.HubHostField.IME_OPTIONS
                setSingleLine(true)
                hint =
                    "Hub host (identity v2; empty = companion host)"
                setText(
                    PrivyHubIdentity.hubHost(
                        this@MainActivity
                    )
                )
            }

        container.addView(
            hubHostInput,
            ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT
            )
        )

        // B303: beside the Hub host, stored with the settings; off by default (the property, when set, still decides)
        val ownConnectionCheckBox =
            CheckBox(this).apply {
                text = com.safeiot.privyhub.streaming.OverlayInApp.SETTING_LABEL
                isChecked = com.safeiot.privyhub.streaming.OverlayInApp.settingOn(this@MainActivity)
            }
        container.addView(
            ownConnectionCheckBox,
            ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
        )

        // B333: shown only when the hub has casts; stored on this device (default: on for a TV, off for a handheld)
        val castCheckBox =
            if (castOffered) CheckBox(this).apply {
                text = com.safeiot.privyhub.streaming.MovieMove.settingWords(movieMoveOffered, Cast.SETTING_LABEL)   // B394
                isChecked = castTakes()
            } else null
        castCheckBox?.let {
            container.addView(
                it,
                ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            )
        }

        container.addView(
            TextView(this).apply {
                text =
                    identityStatusText()
                textSize =
                    13f
            },
            ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT
            )
        )

        // B288: the open-source licences, when the overlay library is in this APK (looked up, not loaded)
        if (com.safeiot.privyhub.streaming.ReflectiveOverlayLibrary.present(classLoader)) {
            container.addView(
                Button(this).apply {
                    text = "Open-source licences"
                    setOnClickListener {
                        startActivity(Intent(this@MainActivity, com.safeiot.privyhub.OpenSourceNoticesActivity::class.java))
                    }
                },
                ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            )
        }

        container.addView(
            Button(this).apply {
                text =
                    "Pair with hub…"
                setOnClickListener {
                    showIdentityPairingDialog(
                        normalizeHost(
                            input.text.toString()
                        )
                    )
                }
            },
            ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT
            )
        )


        val dialog =
            AlertDialog.Builder(this)
                .setTitle(
                    "PrivyHub Settings"
                )
                .setMessage(
                    "Set the companion host and game launch behavior."
                )
                .setView(
                    // B308 (queue CO): the rows scroll inside the window, so Save and Cancel stay on a TV's screen
                    settingsScroll(container)
                )
                .setPositiveButton(
                    "Save",
                    null
                )
                .setNegativeButton(
                    "Cancel",
                    null
                )
                .setNeutralButton(
                    "Diagnostics",
                    null
                )
                .create()


        // B296: the clear line was shown at a first Save (this dialog only)
        var hubHostClearAsked = false

        // B308: the keyboard only when a field is chosen, never by itself when the window opens
        dialog.window?.setSoftInputMode(SETTINGS_SOFT_INPUT)

        dialog.setOnShowListener {

            // B308: focus starts on the first row (no keyboard: the field shows it when selected)
            input.requestFocus()

            dialog.getButton(
                AlertDialog.BUTTON_POSITIVE
            ).setOnClickListener {

                val host =
                    normalizeHost(
                        input.text
                            .toString()
                    )


                if (host.isBlank()) {

                    input.error =
                        "Companion host is required"

                    return@setOnClickListener
                }


                if (
                    host.contains("/") ||
                    host.contains(" ")
                ) {

                    input.error =
                        "Enter only an IP address or hostname"

                    return@setOnClickListener
                }


                val hubHost =
                    normalizeHost(
                        hubHostInput.text
                            .toString()
                    )

                if (
                    hubHost.contains("/") ||
                    hubHost.contains(" ")
                ) {

                    hubHostInput.error =
                        "Enter only a hostname or IP address"

                    return@setOnClickListener
                }

                // B296: a set Hub host is never cleared by one press: the line first, then a second Save
                if (
                    com.safeiot.privyhub.identity.HubHostField.step(
                        PrivyHubIdentity.hubHost(this), hubHost, hubHostClearAsked
                    ) == com.safeiot.privyhub.identity.HubHostField.Step.CONFIRM_CLEAR
                ) {

                    hubHostClearAsked = true

                    hubHostInput.error =
                        com.safeiot.privyhub.identity.HubHostField.CONFIRM_LINE

                    hubHostInput.requestFocus()

                    return@setOnClickListener
                }


                saveCompanionHost(
                    host
                )

                saveGameAutoOpenAfterLaunch(
                    gameAutoOpenCheckBox.isChecked
                )

                PrivyHubIdentity.setEnabled(
                    this,
                    identityCheckBox.isChecked
                )

                PrivyHubIdentity.setHubHost(
                    this,
                    hubHost
                )

                // B303
                com.safeiot.privyhub.streaming.OverlayInApp.setSetting(this, ownConnectionCheckBox.isChecked)

                // B333 (absent unless the hub has casts)
                castCheckBox?.let {
                    getSharedPreferences(PREFS_NAME, MODE_PRIVATE).edit().putBoolean(Cast.SETTING_KEY, it.isChecked).apply()
                }

                // G6-HM3: the game screen choice (absent without a touchscreen: nothing saved)
                handheldCheckBox?.let { saveHandheldGameScreen(it.isChecked) }

                dialog.dismiss()


                releasePlayer()

                activeSourceId =
                    null

                navigationStack.clear()

                loadCatalog()
            }

            // PRIVYHUB_B1_DIAGNOSTICS_NAV_V1
            dialog.getButton(
                AlertDialog.BUTTON_NEUTRAL
            ).setOnClickListener {

                val host =
                    getCompanionHost()

                if (host.isBlank()) {

                    input.error =
                        "Save companion host first"

                } else {

                    startActivity(
                        Intent(
                            this,
                            DiagnosticsActivity::class.java
                        ).apply {
                            putExtra(
                                DiagnosticsActivity.EXTRA_COMPANION_HOST,
                                host
                            )
                        }
                    )
                }
            }
        }


        dialog.show()

        input.requestFocus()
    }


    private fun normalizeHost(
        raw: String
    ): String {

        var host =
            raw.trim()


        if (
            host.startsWith(
                "http://",
                ignoreCase = true
            )
        ) {

            host =
                host.substring(7)
        }


        if (
            host.startsWith(
                "https://",
                ignoreCase = true
            )
        ) {

            host =
                host.substring(8)
        }


        return host
            .trim()
            .trimEnd('/')
    }


    /*
     * ----------------------------------------------------------------
     * SOURCE CATALOG
     * ----------------------------------------------------------------
     */


    private fun loadCatalog() {

        val host =
            getCompanionHost()


        if (host.isBlank()) {

            statusText.text =
                "Set companion host"

            renderEmptyCatalog()

            return
        }


        statusText.text =
            "Loading sources..."


        networkExecutor.execute {

            try {

                val catalogJson =
                    httpGet(
                        "http://$host:$CONTROL_PORT/sources"
                    )


                val nodes =
                    parseCatalog(
                        catalogJson
                    )


                runOnUiThread {

                    rootNodes =
                        nodes

                    navigationStack.clear()

                    statusText.text =
                        "Connected: ${shownHost(host)}"

                    renderCurrentPage()
                }

            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "Failed to load source catalog",
                    error
                )


                runOnUiThread {

                    rootNodes =
                        emptyList()

                    navigationStack.clear()

                    statusText.text =
                        "Companion unavailable"

                    renderEmptyCatalog()
                }
            }
        }
    }


    private fun parseCatalog(
        jsonText: String
    ): List<SourceNode> {

        val root =
            JSONObject(
                jsonText
            )


        val rootArray =
            root.getJSONArray(
                "root"
            )


        return parseNodeArray(
            rootArray
        )
    }


    private fun parseLazyNodes(
        jsonText: String
    ): List<SourceNode> {

        val root =
            JSONObject(
                jsonText
            )


        return parseNodeArray(
            root.getJSONArray(
                "nodes"
            )
        )
    }


    private fun parseNodeArray(
        array: JSONArray
    ): List<SourceNode> {

        val result =
            mutableListOf<SourceNode>()


        for (
            index in 0 until array.length()
        ) {

            result.add(
                parseNode(
                    array.getJSONObject(
                        index
                    )
                )
            )
        }


        return result
    }


    private fun parseNode(
        json: JSONObject
    ): SourceNode {

        val id =
            json.getString(
                "id"
            )

        val name =
            json.optString(
                "name",
                id
            )

        val nodeType =
            json.getString(
                "node_type"
            )


        return when (
            nodeType
        ) {

            "category" -> {

                val childrenJson =
                    json.optJSONArray(
                        "children"
                    )

                val children =
                    if (childrenJson != null) {

                        parseNodeArray(
                            childrenJson
                        )

                    } else {

                        emptyList()
                    }

                val lazyPath =
                    json.optString(
                        "lazy_path",
                        ""
                    ).takeIf {
                        it.isNotBlank()
                    }


                SourceNode(
                    id = id,
                    name = name,
                    nodeType = nodeType,
                    children = children,
                    lazyPath = lazyPath
                )
            }


            "game" -> {

                SourceNode(
                    id = id,
                    name = name,
                    nodeType = nodeType,
                    lazyPath =
                        json.optString(
                            "lazy_path",
                            ""
                        ).takeIf {
                            it.isNotBlank()
                        },
                    artworkPath =
                        json.optString(
                            "artwork_path",
                            ""
                        ).takeIf {
                            it.isNotBlank()
                        }
                )
            }


            "source" -> {

                val playbackJson =
                    json.getJSONObject(
                        "playback"
                    )


                val playback =
                    PlaybackInfo(
                        type =
                            playbackJson.getString(
                                "type"
                            ),
                        port =
                            playbackJson.optInt(
                                "port",
                                DEFAULT_MEDIA_PORT
                            ),
                        path =
                            playbackJson.optString(
                                "path",
                                ""
                            ),
                        url =
                            playbackJson.optString(
                                "url",
                                ""
                            ).takeIf {
                                it.isNotBlank()
                            },
                        referrer =
                            playbackJson.optString(
                                "referrer",
                                ""
                            ).takeIf {
                                it.isNotBlank()
                            },
                        userAgent =
                            playbackJson.optString(
                                "user_agent",
                                ""
                            ).takeIf {
                                it.isNotBlank()
                            }
                    )


                SourceNode(
                    id = id,
                    name = name,
                    nodeType = nodeType,
                    playback = playback
                )
            }


            else -> {

                throw IllegalArgumentException(
                    "Unsupported node type: $nodeType"
                )
            }
        }
    }


    /*
     * ----------------------------------------------------------------
     * NESTED NAVIGATION
     * ----------------------------------------------------------------
     */


    private fun isCurrentTvResultPage(): Boolean {

        val currentId =
            navigationStack
                .lastOrNull()
                ?.id
                ?: return false

        return tvResultPages.containsKey(
            currentId
        )
    }


    private fun renderCurrentPage() {

        /*
         * Preserve the remote's focused item when the same page refreshes
         * (health result, favorite toggle, EPG update, etc.).
         */
        val previouslyFocusedId =
            currentFocus
                ?.tag
                as? String

        sourceGrid.removeAllViews()

        // G6-PHONE1: only with the handheld choice (returns at once otherwise)
        applyHandheldMenuFit()

        val tvGuideListPage =
            isCurrentTvResultPage()

        sourceGrid.columnCount =
            if (tvGuideListPage) {
                1
            } else {
                3
            }

        // G6-HM4: 2 columns upright, only behind the handheld choice (a touchscreen device; the onn never enters)
        if (!tvGuideListPage && useHandheldGameScreen()) {
            sourceGrid.columnCount =
                com.safeiot.privyhub.streaming.HandheldGeometry.catalogColumns(
                    handheld = true,
                    touchscreen = true,
                    widthDp = resources.configuration.screenWidthDp,
                    tvGuideList = false
                )
        }


        val currentNodes =
            if (
                navigationStack.isEmpty()
            ) {

                buildRootNodesForDisplay()

            } else {

                navigationStack
                    .last()
                    .children
            }

        val nodes =
            if (
                isTvUiPage() ||
                isGamesUiPage()
            ) {

                currentNodes

            } else {

                sortNodesForDisplay(
                    currentNodes
                )
            }


        breadcrumbText.text =
            buildBreadcrumb()


        backButton.isEnabled =
            navigationStack.isNotEmpty()


        if (nodes.isEmpty()) {

            if (isTvUiPage()) {

                backButton.isEnabled =
                    true

                statusText.text =
                    "No channels in this view"

            } else {

                renderEmptyCatalog()
            }

            return
        }


        var firstButton:
            Button? =
            null

        var restoreFocusButton:
            Button? =
            null


        for (node in nodes) {

            val button =
                createSourceButton(
                    node
                )


            if (firstButton == null) {

                firstButton =
                    button
            }

            if (
                previouslyFocusedId != null &&
                node.id == previouslyFocusedId
            ) {

                restoreFocusButton =
                    button
            }


            sourceGrid.addView(
                button
            )
        }

        lookTilesEvenRows(tvGuideListPage)   // B449 (queue DS): every tile of the screen at one height (look and tiles_even on)


        sourceGrid.post {

            (
                restoreFocusButton
                    ?: firstButton
            )?.requestFocus()
        }
    }


    private fun sortNodesForDisplay(
        nodes: List<SourceNode>
    ): List<SourceNode> {

        return nodes.sortedWith(
            compareBy<SourceNode> { node ->

                /*
                 * Continue Watching is a synthetic root category and
                 * remains pinned ahead of normal catalog entries.
                 */
                when {

                    node.id ==
                        CONTINUE_WATCHING_ID ->
                        0

                    node.nodeType ==
                        "category" ->
                        1

                    else ->
                        2
                }
            }.thenBy { node ->

                /*
                 * Recently failed direct IPTV channels sort after healthy
                 * channels. Categories and companion-backed sources are
                 * unaffected.
                 */
                if (
                    node.nodeType == "source" &&
                    node.playback?.url != null &&
                    isIptvRecentlyFailed(
                        node.id
                    )
                ) {

                    1

                } else {

                    0
                }
            }.thenBy { node ->

                node.name.lowercase()
            }
        )
    }


    private fun buildRootNodesForDisplay():
        List<SourceNode> {

        val continueWatching =
            collectContinueWatching(
                rootNodes
            )


        if (
            continueWatching.isEmpty()
        ) {

            return rootNodes
        }


        val continueCategory =
            SourceNode(
                id =
                    CONTINUE_WATCHING_ID,
                name =
                    "Continue Watching",
                nodeType =
                    "category",
                children =
                    continueWatching
            )


        return listOf(
            continueCategory
        ) + rootNodes
    }


    private fun iptvFailureKey(
        sourceId: String
    ): String {

        return "iptv.failure.$sourceId"
    }


    private fun markIptvFailed(
        sourceId: String
    ) {

        getSharedPreferences(
            PREFS_NAME,
            MODE_PRIVATE
        )
            .edit()
            .putLong(
                iptvFailureKey(
                    sourceId
                ),
                System.currentTimeMillis()
            )
            .apply()
    }


    private fun clearIptvFailure(
        sourceId: String
    ) {

        getSharedPreferences(
            PREFS_NAME,
            MODE_PRIVATE
        )
            .edit()
            .remove(
                iptvFailureKey(
                    sourceId
                )
            )
            .apply()
    }


    private fun isIptvRecentlyFailed(
        sourceId: String
    ): Boolean {

        val prefs =
            getSharedPreferences(
                PREFS_NAME,
                MODE_PRIVATE
            )

        val failedAt =
            prefs.getLong(
                iptvFailureKey(
                    sourceId
                ),
                0L
            )


        if (failedAt <= 0L) {

            return false
        }


        val ageMs =
            System.currentTimeMillis() -
                failedAt

        val recent =
            ageMs >= 0L &&
                ageMs <
                IPTV_FAILURE_TTL_MS


        if (!recent) {

            prefs.edit()
                .remove(
                    iptvFailureKey(
                        sourceId
                    )
                )
                .apply()
        }


        return recent
    }


    private fun collectContinueWatching(
        nodes: List<SourceNode>
    ): List<SourceNode> {

        val candidates =
            mutableListOf<
                Pair<
                    SourceNode,
                    PlaybackProgress
                >
            >()


        fun walk(
            currentNodes: List<SourceNode>
        ) {

            for (
                node in currentNodes
            ) {

                if (
                    node.nodeType ==
                    "category"
                ) {

                    walk(
                        node.children
                    )

                    continue
                }


                val playback =
                    node.playback
                        ?: continue


                if (
                    playback.type !=
                    "vod"
                ) {

                    continue
                }


                val progress =
                    loadProgress(
                        node.id
                    )
                        ?: continue


                if (
                    progress.completed ||
                    progress.positionMs <
                    MIN_RESUME_POSITION_MS
                ) {

                    continue
                }


                candidates.add(
                    node to progress
                )
            }
        }


        walk(
            nodes
        )


        return candidates
            .sortedByDescending {
                it.second.updatedAtMs
            }
            .map {
                it.first
            }
    }


    private fun renderEmptyCatalog() {

        sourceGrid.removeAllViews()

        breadcrumbText.text =
            "PrivyHub"

        backButton.isEnabled =
            false
    }


    private fun buildBreadcrumb(): String {

        if (
            navigationStack.isEmpty()
        ) {

            return "PrivyHub"
        }


        val names =
            mutableListOf(
                "PrivyHub"
            )


        names.addAll(
            navigationStack.map {
                it.name
            }
        )


        return names.joinToString(
            "  >  "
        )
    }


    private fun navigateBack() {

        if (
            navigationStack.isEmpty()
        ) {

            return
        }


        navigationStack.removeAt(
            navigationStack.lastIndex
        )


        renderCurrentPage()
    }


    private fun createSourceButton(
        node: SourceNode
    ): Button {

        val button =
            Button(this)


        val isContinueWatchingSource =
            node.nodeType ==
                "source" &&
                navigationStack
                    .lastOrNull()
                    ?.id ==
                    CONTINUE_WATCHING_ID

        val isRecentlyFailedIptv =
            node.nodeType ==
                "source" &&
                node.playback?.url != null &&
                isIptvRecentlyFailed(
                    node.id
                )

        val isTvGuideListPage =
            isCurrentTvResultPage()

        val isTvGuideRow =
            isTvGuideListPage &&
                node.nodeType == "source" &&
                tvRepository.isTvStreamId(
                    node.id
                )


        button.text =
            when {

                node.nodeType ==
                    "category" -> {

                    "${node.name}  >"
                }


                isContinueWatchingSource -> {

                    val progress =
                        loadProgress(
                            node.id
                        )


                    if (progress != null) {

                        "${node.name}\nResume ${formatTime(progress.positionMs)}"

                    } else {

                        node.name
                    }
                }


                isRecentlyFailedIptv -> {

                    "${node.name}\nRecently failed"
                }


                else -> {

                    node.name
                }
            }


        button.textSize =
            when {
                isTvGuideRow ->
                    16f

                isContinueWatchingSource ||
                    isRecentlyFailedIptv ->
                    16f

                else ->
                    18f
            }


        /*
         * Category labels remain visually distinct, while media titles keep
         * their natural capitalization.
         */
        button.isAllCaps =
            node.nodeType ==
                "category"


        button.maxLines =
            when {
                isTvGuideRow ->
                    4

                isContinueWatchingSource ->
                    2

                else ->
                    3
            }

        button.isFocusable =
            true

        button.tag =
            node.id

        if (isTvGuideRow) {
            button.contentDescription =
                "TV guide row"
        }

        /*
         * Categories remain centered navigation tiles. Media/channel titles
         * are easier to scan when aligned from a consistent left edge.
         */
        button.gravity =
            if (
                node.nodeType ==
                "category"
            ) {

                Gravity.CENTER

            } else {

                Gravity.START or
                    Gravity.CENTER_VERTICAL
            }

        button.setPadding(
            dp(18),
            if (isTvGuideRow) dp(8) else dp(4),
            dp(18),
            if (isTvGuideRow) dp(8) else dp(4)
        )


        button.setTextColor(
            ContextCompat.getColorStateList(
                this,
                com.safeiot.privyhub.streaming.LookAndroid.buttonText()
            )
        )


        button.setBackgroundResource(
            com.safeiot.privyhub.streaming.LookAndroid.tileBackground()
        )

        // B445 (queue DQ): a card's name semibold, any line under it in the secondary colour (0: as before)
        if (com.safeiot.privyhub.streaming.LookAndroid.on) {
            button.text = com.safeiot.privyhub.streaming.LookAndroid.tileText(this, button.text)
        }


        button.isSelected =
            node.nodeType == "source" &&
                node.id == activeSourceId


        val layoutParams =
            GridLayout.LayoutParams()


        if (isTvGuideListPage) {
            layoutParams.width =
                0
            layoutParams.columnSpec =
                GridLayout.spec(
                    0,
                    1,
                    1f
                )
        } else if (sourceGrid.columnCount == 1 && useHandheldGameScreen()) {
            // G6-PHONE1: one column on the handheld screen: the card takes the width less the list's padding and its
            // margins (and the root's insets padding at the sides), never wider than the screen
            val root = findViewById<ViewGroup>(android.R.id.content).getChildAt(0)
            layoutParams.width =
                (dp(
                    com.safeiot.privyhub.streaming.HandheldGeometry.catalogCardWidthDp(
                        1, resources.configuration.screenWidthDp
                    )
                ) - root.paddingLeft - root.paddingRight).coerceAtLeast(dp(120))
        } else if (lookTvMargins()) {
            // B443 (queue DQ): today's columns fitted inside the TV's 5 % margins (3 x 300 dp reached the edge)
            layoutParams.width =
                dp(com.safeiot.privyhub.streaming.Look.tvTileWidthDp(resources.configuration.screenWidthDp,
                    sourceGrid.columnCount, 0, 6))
        } else {
            layoutParams.width =
                dp(300)
        }

        layoutParams.height =
            dp(
                when {
                    isTvGuideRow ->
                        106

                    isTvGuideListPage &&
                        node.nodeType == "category" ->
                        58

                    node.nodeType == "game" &&
                        node.artworkPath != null ->
                        118

                    isContinueWatchingSource ->
                        90

                    else ->
                        78
                }
            )


        val margin =
            dp(6)


        layoutParams.setMargins(
            margin,
            margin,
            margin,
            margin
        )


        button.layoutParams =
            layoutParams

        // B449 (queue DS): the tiles line up (returns at once unless the look and tiles_even are on)
        lookTileEven(button, node, isTvGuideListPage, layoutParams)


        button.setOnClickListener {

            when (
                node.nodeType
            ) {

                "category" -> {

                    if (
                        handleTvCategoryClick(
                            node
                        )
                    ) {

                        return@setOnClickListener
                    }


                    if (node.lazyPath != null) {

                        loadLazyCategory(
                            node
                        )

                    } else {

                        navigationStack.add(
                            node
                        )

                        renderCurrentPage()
                    }
                }


                "game" -> {

                    if (
                        node.id ==
                        "games_session_status"
                    ) {
                        openGameSessionNode(
                            node
                        )
                    } else if (
                        node.id ==
                        "games_search"
                    ) {
                        showGameSearchDialog()
                    } else {
                        showGameDetails(
                            node
                        )
                    }
                }


                "source" -> {

                    if (
                        tvRepository.isTvStreamId(
                            node.id
                        )
                    ) {

                        prepareTvPlaybackContext(
                            node.id
                        )
                    }

                    startSource(
                        node
                    )
                }
            }
        }


        button.setOnLongClickListener {

            if (
                node.nodeType == "source" &&
                tvRepository.isTvStreamId(
                    node.id
                )
            ) {

                showTvChannelActions(
                    node
                )

                true

            } else if (node.nodeType == "source" && movieMoveOffered) {

                movieMovePlayOn(node)   // B394: Play on <name>

                true

            } else {

                false
            }
        }


        if (
            node.nodeType == "game" &&
            node.artworkPath != null
        ) {
            loadGameArtworkIntoButton(
                button,
                node
            )
        }


        return button
    }


    // PrivyHub Phase A6 box art: fetch local cover images through the
    // existing media server. Missing/invalid art is intentionally silent.
    private fun loadGameArtworkIntoButton(
        button: Button,
        node: SourceNode
    ) {

        val artworkPath =
            node.artworkPath
                ?: return

        val cached =
            gameArtworkCache.get(
                artworkPath
            )

        if (cached != null) {
            applyGameArtworkToButton(
                button,
                node.id,
                cached
            )
            return
        }

        val host =
            getCompanionHost()

        if (host.isBlank()) {
            return
        }

        gameArtworkExecutor.execute {

            var connection:
                HttpURLConnection? =
                null

            try {

                val url =
                    URL(
                        "http://$host:$DEFAULT_MEDIA_PORT$artworkPath"
                    )

                connection =
                    url.openConnection()
                        as HttpURLConnection

                connection.requestMethod =
                    "GET"

                connection.connectTimeout =
                    2_500

                connection.readTimeout =
                    5_000

                connection.useCaches =
                    true

                // G3-S3: the range server's token, only with identity_v2 on.
                PrivyHubIdentity.decorateMedia(
                    this,
                    connection,
                    url.toString(),
                    host
                )

                val status =
                    connection.responseCode

                if (
                    status !in
                    200..299
                ) {
                    return@execute
                }

                val decoded =
                    connection.inputStream.use {
                        stream ->

                        BitmapFactory.decodeStream(
                            stream
                        )
                    }
                        ?: return@execute

                val bitmap =
                    scaleGameArtwork(
                        decoded
                    )

                if (bitmap !== decoded) {
                    decoded.recycle()
                }

                gameArtworkCache.put(
                    artworkPath,
                    bitmap
                )

                runOnUiThread {
                    applyGameArtworkToButton(
                        button,
                        node.id,
                        bitmap
                    )
                }

            } catch (error: Exception) {

                Log.d(
                    TAG,
                    "Game box art unavailable: $artworkPath",
                    error
                )

            } finally {
                connection?.disconnect()
            }
        }
    }


    private fun scaleGameArtwork(
        source: Bitmap
    ): Bitmap {

        val maxWidth =
            dp(72)

        val maxHeight =
            dp(96)

        if (
            source.width <= maxWidth &&
            source.height <= maxHeight
        ) {
            return source
        }

        val scale =
            minOf(
                maxWidth.toFloat() /
                    source.width.toFloat(),
                maxHeight.toFloat() /
                    source.height.toFloat()
            )

        val width =
            maxOf(
                1,
                (
                    source.width *
                        scale
                ).toInt()
            )

        val height =
            maxOf(
                1,
                (
                    source.height *
                        scale
                ).toInt()
            )

        return Bitmap.createScaledBitmap(
            source,
            width,
            height,
            true
        )
    }


    private fun applyGameArtworkToButton(
        button: Button,
        expectedNodeId: String,
        bitmap: Bitmap
    ) {

        if (
            button.tag != expectedNodeId
        ) {
            return
        }

        val drawable =
            BitmapDrawable(
                resources,
                bitmap
            )

        drawable.setBounds(
            0,
            0,
            bitmap.width,
            bitmap.height
        )

        button.setCompoundDrawables(
            drawable,
            null,
            null,
            null
        )

        button.compoundDrawablePadding =
            dp(12)
    }

    private fun loadLazyCategory(
        node: SourceNode
    ) {

        val lazyPath =
            node.lazyPath
                ?: return

        val host =
            getCompanionHost()


        if (host.isBlank()) {

            showCompanionSettings()

            return
        }


        statusText.text =
            "Loading ${node.name}..."


        networkExecutor.execute {

            try {

                val response =
                    httpGet(
                        "http://$host:$CONTROL_PORT$lazyPath"
                    )

                val children =
                    parseLazyNodes(
                        response
                    )

                val loadedNode =
                    node.copy(
                        children = children,
                        // PrivyHub A6.1 polish: retain the authoritative
                        // backing path so this exact Games view can be
                        // refreshed after library-state mutations without
                        // discarding the navigation stack.
                        lazyPath = lazyPath
                    )


                runOnUiThread {

                    navigationStack.add(
                        loadedNode
                    )

                    statusText.text =
                        "Connected: ${shownHost(host)}"

                    renderCurrentPage()
                }

            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "Failed to load lazy category ${node.id}",
                    error
                )


                runOnUiThread {

                    statusText.text =
                        "Failed: ${node.name}"
                }
            }
        }
    }


    // PrivyHub A6.1 polish: refresh only the currently displayed
    // companion-backed Games category. This preserves the breadcrumb,
    // navigation stack, and focused item instead of falling back to the
    // global catalog Refresh action.
    private fun refreshCurrentGameLibraryView() {

        val currentNode =
            navigationStack.lastOrNull()
                ?: return

        val lazyPath =
            currentNode.lazyPath
                ?: return

        if (
            !lazyPath.startsWith(
                "/plugins/games/"
            )
        ) {
            return
        }

        val host =
            getCompanionHost()

        if (host.isBlank()) {
            return
        }

        val expectedNodeId =
            currentNode.id

        networkExecutor.execute {

            try {

                val response =
                    httpGet(
                        "http://$host:$CONTROL_PORT$lazyPath"
                    )

                val children =
                    parseLazyNodes(
                        response
                    )

                runOnUiThread {

                    val activeNode =
                        navigationStack.lastOrNull()

                    if (
                        activeNode == null ||
                        activeNode.id != expectedNodeId ||
                        activeNode.lazyPath != lazyPath
                    ) {
                        return@runOnUiThread
                    }

                    navigationStack[
                        navigationStack.lastIndex
                    ] =
                        activeNode.copy(
                            children = children,
                            lazyPath = lazyPath
                        )

                    renderCurrentPage()
                }

            } catch (error: Exception) {

                Log.d(
                    TAG,
                    "Games view auto-refresh failed",
                    error
                )
            }
        }
    }

    /*
     * ----------------------------------------------------------------
     * LOCAL TV CATALOG
     * ----------------------------------------------------------------
     */


    private fun getTvLanguageCode(): String {

        return getSharedPreferences(
            PREFS_NAME,
            MODE_PRIVATE
        ).getString(
            PREF_TV_LANGUAGE,
            TvRepository.ENGLISH
        ) ?: TvRepository.ENGLISH
    }


    private fun getTvLanguageName(): String {

        return getSharedPreferences(
            PREFS_NAME,
            MODE_PRIVATE
        ).getString(
            PREF_TV_LANGUAGE_NAME,
            "English"
        ) ?: "English"
    }


    private fun getTvCountryCode(): String {

        return getSharedPreferences(
            PREFS_NAME,
            MODE_PRIVATE
        ).getString(
            PREF_TV_COUNTRY,
            ""
        ) ?: ""
    }


    private fun getTvCountryName(): String {

        return getSharedPreferences(
            PREFS_NAME,
            MODE_PRIVATE
        ).getString(
            PREF_TV_COUNTRY_NAME,
            "All Countries"
        ) ?: "All Countries"
    }


    private fun saveTvLanguage(
        code: String,
        name: String
    ) {

        getSharedPreferences(
            PREFS_NAME,
            MODE_PRIVATE
        )
            .edit()
            .putString(
                PREF_TV_LANGUAGE,
                code
            )
            .putString(
                PREF_TV_LANGUAGE_NAME,
                name
            )
            .apply()

        scheduleTvStatePush()
    }


    private fun saveTvCountry(
        code: String,
        name: String
    ) {

        getSharedPreferences(
            PREFS_NAME,
            MODE_PRIVATE
        )
            .edit()
            .putString(
                PREF_TV_COUNTRY,
                code
            )
            .putString(
                PREF_TV_COUNTRY_NAME,
                name
            )
            .apply()

        scheduleTvStatePush()
    }


    private fun scheduleTvStatePush() {
        if (
            !::tvStateSyncClient
                .isInitialized
        ) {
            return
        }

        val host =
            getCompanionHost()
                .trim()

        if (
            host.isBlank()
        ) {
            return
        }

        tvStateSyncExecutor.execute {
            try {
                val result =
                    tvStateSyncClient.push(
                        host
                    )

                if (
                    result.conflict
                ) {
                    Log.w(
                        TAG,
                        "TV state push rejected by revision conflict"
                    )
                }

            } catch (
                error: Exception
            ) {
                /*
                 * TV state synchronization is fail-soft. Local TV use must
                 * continue even when Linux is temporarily unreachable.
                 */
                Log.d(
                    TAG,
                    "TV state push deferred",
                    error
                )
            }
        }
    }


    private fun synchronizeTvStateNow():
        TvStateSyncResult? {

        if (
            !::tvStateSyncClient
                .isInitialized
        ) {
            return null
        }

        val host =
            getCompanionHost()
                .trim()

        if (
            host.isBlank()
        ) {
            return null
        }

        return try {
            tvStateSyncClient.synchronize(
                host
            )

        } catch (
            error: Exception
        ) {
            /*
             * Linux authority is durable when reachable, but the onn remains
             * usable from its local cache when the companion is unavailable.
             */
            Log.d(
                TAG,
                "TV state synchronization unavailable",
                error
            )

            null
        }
    }


    private fun isTvUiPage(): Boolean {

        return navigationStack
            .lastOrNull()
            ?.id
            ?.startsWith(
                "__tv_"
            ) == true
    }


    private fun isGamesUiPage(): Boolean {

        return navigationStack.any {
            it.id == "games" ||
                it.id.startsWith(
                    "games_"
                )
        }
    }

    private fun isInTv(): Boolean {

        return navigationStack.any {
            it.id == "tv" ||
                it.id.startsWith(
                    "__tv_"
                )
        }
    }


    private fun nextTvNodeId(
        prefix: String
    ): String {

        tvNodeSequence++

        return "__tv_${prefix}_${tvNodeSequence}"
    }


    private fun buildTvHomeNode(): SourceNode {

        val children =
            mutableListOf<SourceNode>()

        children.add(
            SourceNode(
                id = "__tv_favorites",
                name = "Favorites",
                nodeType = "category"
            )
        )

        children.add(
            SourceNode(
                id = "__tv_favorite_groups",
                name = "Favorite Groups",
                nodeType = "category"
            )
        )

        children.add(
            SourceNode(
                id = "__tv_recent",
                name = "Recently Watched",
                nodeType = "category"
            )
        )

        children.add(
            SourceNode(
                id = "__tv_reliable",
                name = "Reliable Channels",
                nodeType = "category"
            )
        )

        if (tvRepository.previousStreamId() != null) {
            children.add(
                SourceNode(
                    id = "__tv_last_channel",
                    name = "Last Channel",
                    nodeType = "category"
                )
            )
        }

        children.add(
            SourceNode(
                id = "__tv_nfl",
                name = "NFL Games",
                nodeType = "category"
            )
        )

        children.add(
            SourceNode(
                id = "__tv_search",
                name = "Search",
                nodeType = "category"
            )
        )

        for (entry in TvRepository.CURATED_GROUPS) {
            children.add(
                SourceNode(
                    id = "__tv_curated_${entry.key}",
                    name = entry.value.first,
                    nodeType = "category"
                )
            )
        }

        children.add(
            SourceNode(
                id = "__tv_categories",
                name = "Browse Categories",
                nodeType = "category"
            )
        )

        children.add(
            SourceNode(
                id = "__tv_all",
                name = "Browse All",
                nodeType = "category"
            )
        )

        children.add(
            SourceNode(
                id = "__tv_hidden",
                name = "Hidden / Unavailable",
                nodeType = "category"
            )
        )

        children.add(
            SourceNode(
                id = "__tv_language",
                name = "Language: ${getTvLanguageName()}",
                nodeType = "category"
            )
        )

        children.add(
            SourceNode(
                id = "__tv_country",
                name = "Country: ${getTvCountryName()}",
                nodeType = "category"
            )
        )

        children.add(
            SourceNode(
                id = "__tv_settings",
                name = "TV Settings",
                nodeType = "category"
            )
        )

        return SourceNode(
            id = "__tv_home",
            name = "TV",
            nodeType = "category",
            children = children
        )
    }


    private fun scheduleTvEntryStateSync(
        d131EntryStartedMs: Long,
        initialResult: TvRefreshResult
    ) {

        tvStateSyncExecutor.execute {

            try {

                val d135SyncExecutorStartedMs =
                    android.os.SystemClock.elapsedRealtime()

                Log.i(
                    TAG,
                    "D135_TV_STATE session=$d131EntryStartedMs stage=executor_start " +
                        "total_ms=${d135SyncExecutorStartedMs - d131EntryStartedMs}"
                )

                val d131SyncStartedMs =
                    android.os.SystemClock.elapsedRealtime()

                val syncResult =
                    synchronizeTvStateNow()

                val d131SyncFinishedMs =
                    android.os.SystemClock.elapsedRealtime()

                Log.i(
                    TAG,
                    "D131_TV_ENTRY session=$d131EntryStartedMs stage=state_sync_complete " +
                        "elapsed_ms=${d131SyncFinishedMs - d131SyncStartedMs} " +
                        "total_ms=${d131SyncFinishedMs - d131EntryStartedMs} " +
                        "action=${syncResult?.action ?: "none"} " +
                        "local_changed=${syncResult?.localStateChanged ?: false}"
                )

                var reconciledResult =
                    initialResult

                if (
                    syncResult
                        ?.localStateChanged ==
                    true
                ) {
                    val d131PostSyncCatalogStartedMs =
                        android.os.SystemClock.elapsedRealtime()

                    reconciledResult =
                        tvRepository.ensureCatalog(
                            languageCode =
                                getTvLanguageCode(),
                            force =
                                false
                        )

                    val d131PostSyncCatalogFinishedMs =
                        android.os.SystemClock.elapsedRealtime()

                    Log.i(
                        TAG,
                        "D131_TV_ENTRY session=$d131EntryStartedMs stage=post_sync_catalog " +
                            "elapsed_ms=${d131PostSyncCatalogFinishedMs - d131PostSyncCatalogStartedMs} " +
                            "total_ms=${d131PostSyncCatalogFinishedMs - d131EntryStartedMs} " +
                            "cached=${reconciledResult.usedCachedData}"
                    )
                }

                val finalResult =
                    reconciledResult

                runOnUiThread {

                    val syncSuffix =
                        when (
                            syncResult
                                ?.action
                        ) {
                            "seeded" ->
                                " - state seeded"

                            "pulled" ->
                                " - state synced"

                            else ->
                                ""
                        }

                    when {
                        navigationStack
                            .lastOrNull()
                            ?.id ==
                            "__tv_home" -> {

                            navigationStack[
                                navigationStack.lastIndex
                            ] =
                                buildTvHomeNode()

                            statusText.text =
                                if (finalResult.usedCachedData) {
                                    "TV: ${getTvLanguageName()} - cached catalog$syncSuffix"
                                } else {
                                    "TV: ${getTvLanguageName()} - ${finalResult.channelCount} streams$syncSuffix"
                                }

                            renderCurrentPage()
                        }

                        syncResult
                            ?.localStateChanged ==
                            true &&
                            isCurrentTvResultPage() -> {

                            refreshCurrentTvResultPage()
                        }

                        isInTv() &&
                            syncResult != null -> {

                            statusText.text =
                                when (syncResult.action) {
                                    "seeded" ->
                                        "TV state seeded"
                                    "pulled" ->
                                        "TV state synced"
                                    else ->
                                        statusText.text
                                }
                        }
                    }

                    val d131ReconciledMs =
                        android.os.SystemClock.elapsedRealtime()

                    Log.i(
                        TAG,
                        "D131_TV_ENTRY session=$d131EntryStartedMs stage=sync_reconciled " +
                            "total_ms=${d131ReconciledMs - d131EntryStartedMs} " +
                            "action=${syncResult?.action ?: "none"} " +
                            "local_changed=${syncResult?.localStateChanged ?: false}"
                    )
                }

            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "TV state background reconciliation failed",
                    error
                )
            }
        }
    }


    private fun openTvHome(
        force: Boolean = false
    ) {

        val d131EntryStartedMs =
            android.os.SystemClock.elapsedRealtime()

        Log.i(
            TAG,
            "D131_TV_ENTRY session=$d131EntryStartedMs stage=entry_begin total_ms=0"
        )

        val languageCode =
            getTvLanguageCode()

        statusText.text =
            if (force) {
                "Refreshing TV catalog..."
            } else {
                "Loading TV catalog..."
            }


        networkExecutor.execute {

            try {

                val d131CatalogStartedMs =
                    android.os.SystemClock.elapsedRealtime()

                var result =
                    tvRepository.ensureCatalog(
                        languageCode = languageCode,
                        force = force
                    )

                val d131CatalogFinishedMs =
                    android.os.SystemClock.elapsedRealtime()

                Log.i(
                    TAG,
                    "D131_TV_ENTRY session=$d131EntryStartedMs stage=ensure_catalog " +
                        "elapsed_ms=${d131CatalogFinishedMs - d131CatalogStartedMs} " +
                        "total_ms=${d131CatalogFinishedMs - d131EntryStartedMs} " +
                        "cached=${result.usedCachedData}"
                )

                /*
                 * D-130 measured Linux TV-state synchronization at 24.214 s while
                 * the cached catalog check took 7 ms. Render the local TV home
                 * immediately, then preserve the same Linux-authority pull/import
                 * off the first-render critical path.
                 */
                val initialResult =
                    result

                runOnUiThread {

                    navigationStack.add(
                        buildTvHomeNode()
                    )

                    statusText.text =
                        if (initialResult.usedCachedData) {
                            "TV: ${getTvLanguageName()} - cached catalog - syncing state..."
                        } else {
                            "TV: ${getTvLanguageName()} - ${initialResult.channelCount} streams - syncing state..."
                        }

                    val d131UiStartedMs =
                        android.os.SystemClock.elapsedRealtime()

                    renderCurrentPage()

                    val d131UiFinishedMs =
                        android.os.SystemClock.elapsedRealtime()

                    Log.i(
                        TAG,
                        "D131_TV_ENTRY session=$d131EntryStartedMs stage=ui_ready " +
                            "elapsed_ms=${d131UiFinishedMs - d131UiStartedMs} " +
                            "total_ms=${d131UiFinishedMs - d131EntryStartedMs}"
                    )
                }

                /*
                 * Preserve D-126 warm-ahead at TV entry. This work no longer waits
                 * for the Linux state round trip before it can begin.
                 */
                val favoriteChannels =
                    tvRepository.queryChannels(
                        languageCode =
                            getTvLanguageCode(),
                        countryCode =
                            getTvCountryCode(),
                        mode =
                            TvRepository.MODE_FAVORITES,
                        limit =
                            TV_PAGE_SIZE,
                        offset =
                            0
                    )

                tvEpgRepository.prefetchCompanionGuides(
                    favoriteChannels
                        .filterNot {
                            it.guideIncorrect
                        }
                        .map {
                            it.channelId
                        }
                )

                tvEpgRepository.prefetchRejectedGuides(
                    favoriteChannels
                )

                scheduleTvEntryStateSync(
                    d131EntryStartedMs = d131EntryStartedMs,
                    initialResult = result
                )

            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "Failed to load local TV catalog",
                    error
                )

                if (
                    languageCode !=
                    TvRepository.ENGLISH
                ) {

                    try {

                        val fallback =
                            tvRepository.ensureCatalog(
                                languageCode =
                                    TvRepository.ENGLISH,
                                force = false
                            )

                        saveTvLanguage(
                            code = TvRepository.ENGLISH,
                            name = "English"
                        )

                        saveTvCountry(
                            code = "",
                            name = "All Countries"
                        )


                        runOnUiThread {

                            navigationStack.add(
                                buildTvHomeNode()
                            )

                            statusText.text =
                                "TV fallback: English - ${fallback.channelCount} streams"

                            renderCurrentPage()
                        }

                        return@execute

                    } catch (fallbackError: Exception) {

                        Log.e(
                            TAG,
                            "English TV fallback also failed",
                            fallbackError
                        )
                    }
                }


                runOnUiThread {

                    statusText.text =
                        "TV catalog unavailable"
                }
            }
        }
    }


    private fun refreshTvCatalog(
        force: Boolean
    ) {

        while (
            navigationStack
                .lastOrNull()
                ?.id
                ?.startsWith(
                    "__tv_"
                ) == true
        ) {

            navigationStack.removeAt(
                navigationStack.lastIndex
            )
        }

        openTvHome(
            force = force
        )
    }


    private fun handleTvCategoryClick(
        node: SourceNode
    ): Boolean {

        if (node.id == "tv") {
            openTvHome()
            return true
        }

        val registered =
            tvPageActions[node.id]

        if (registered != null) {
            openTvPage(registered)
            return true
        }

        when {
            node.id == "__tv_favorites" -> {
                openTvPage(
                    TvPageRequest(
                        title = "Favorites",
                        mode = TvRepository.MODE_FAVORITES,
                        paginate = true
                    )
                )
                return true
            }

            node.id == "__tv_favorite_groups" -> {
                openTvFavoriteGroups()
                return true
            }

            node.id == "__tv_recent" -> {
                openTvPage(
                    TvPageRequest(
                        title = "Recently Watched",
                        mode = TvRepository.MODE_RECENT,
                        paginate = false,
                        limit = 50
                    )
                )
                return true
            }

            node.id == "__tv_reliable" -> {
                openTvPage(
                    TvPageRequest(
                        title = "Reliable Channels",
                        mode = TvRepository.MODE_RELIABLE,
                        paginate = true
                    )
                )
                return true
            }

            node.id == "__tv_last_channel" -> {
                playPreviousTvChannel()
                return true
            }

            node.id == "__tv_nfl" -> {
                openNflHome()
                return true
            }

            node.id == "__nfl_live" -> {
                loadNflPage(
                    window = NflWindow.LIVE,
                    title = "NFL Live Now"
                )
                return true
            }

            node.id == "__nfl_today" -> {
                loadNflPage(
                    window = NflWindow.TODAY,
                    title = "NFL Today"
                )
                return true
            }

            node.id == "__nfl_week" -> {
                loadNflPage(
                    window = NflWindow.WEEK,
                    title = "NFL Next 8 Days"
                )
                return true
            }

            node.id == "__nfl_refresh" -> {
                nflRepository.clearCache()
                loadNflPage(
                    window = NflWindow.WEEK,
                    title = "NFL Next 8 Days"
                )
                return true
            }

            node.id.startsWith("__nfl_game_") -> {
                showNflGameDetails(
                    node.id
                )
                return true
            }

            node.id == "__tv_search" -> {
                showTvSearchDialog()
                return true
            }

            node.id == "__tv_categories" -> {
                openTvCategoryBrowser()
                return true
            }

            node.id == "__tv_all" -> {
                openTvPage(
                    TvPageRequest(
                        title = "Browse All",
                        mode = TvRepository.MODE_ALL,
                        includeHidden = true
                    )
                )
                return true
            }

            node.id == "__tv_hidden" -> {
                openTvPage(
                    TvPageRequest(
                        title = "Hidden / Unavailable",
                        mode = TvRepository.MODE_HIDDEN,
                        includeHidden = true
                    )
                )
                return true
            }

            node.id == "__tv_language" -> {
                showTvLanguageDialog()
                return true
            }

            node.id == "__tv_country" -> {
                showTvCountryDialog()
                return true
            }

            node.id == "__tv_settings" -> {
                showTvSettings()
                return true
            }

            node.id.startsWith("__tv_curated_") -> {
                val key = node.id.removePrefix("__tv_curated_")
                openTvPage(
                    TvPageRequest(
                        title = node.name,
                        mode = TvRepository.MODE_CURATED,
                        value = key
                    )
                )
                return true
            }
        }

        return node.id.startsWith("__tv_")
    }


    private fun openTvCategoryBrowser() {

        val languageCode =
            getTvLanguageCode()

        val countryCode =
            getTvCountryCode()

        statusText.text =
            "Loading TV categories..."


        networkExecutor.execute {

            try {

                val categories =
                    tvRepository.availableCategories(
                        languageCode = languageCode,
                        countryCode = countryCode
                    )


                runOnUiThread {

                    val children =
                        categories.map { category ->

                            registerTvPageAction(
                                name =
                                    categoryDisplayName(
                                        category
                                    ),
                                request =
                                    TvPageRequest(
                                        title =
                                            categoryDisplayName(
                                                category
                                            ),
                                        mode =
                                            TvRepository.MODE_CATEGORY,
                                        value =
                                            category
                                    )
                            )
                        }

                    navigationStack.add(
                        SourceNode(
                            id = nextTvNodeId(
                                "category_browser"
                            ),
                            name = "Browse Categories",
                            nodeType = "category",
                            children = children
                        )
                    )

                    statusText.text =
                        "TV categories"

                    renderCurrentPage()
                }

            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "Failed to load TV categories",
                    error
                )


                runOnUiThread {

                    statusText.text =
                        "Failed to load TV categories"
                }
            }
        }
    }


    private fun registerTvPageAction(
        name: String,
        request: TvPageRequest
    ): SourceNode {

        val id =
            nextTvNodeId(
                "action"
            )

        tvPageActions[
            id
        ] =
            request

        return SourceNode(
            id = id,
            name = name,
            nodeType = "category"
        )
    }


    private fun sameTvQuery(
        first: TvPageRequest,
        second: TvPageRequest
    ): Boolean {

        return first.title == second.title &&
            first.mode == second.mode &&
            first.value == second.value &&
            first.includeHidden == second.includeHidden &&
            first.paginate == second.paginate
    }


    private fun buildTvResultChildren(
        channels: List<TvChannel>,
        request: TvPageRequest,
        totalCount: Int
    ): List<SourceNode> {

        val children =
            channels.map {
                tvChannelToNode(
                    it
                )
            }.toMutableList()


        if (
            !request.paginate ||
            totalCount <= TV_PAGE_SIZE
        ) {

            return children
        }


        val pageCount =
            (
                totalCount +
                    TV_PAGE_SIZE -
                    1
            ) /
                TV_PAGE_SIZE

        val currentPage =
            (
                request.offset /
                    TV_PAGE_SIZE
            ) +
                1

        val lastOffset =
            (
                pageCount -
                    1
            ) *
                TV_PAGE_SIZE

        val previousOffset =
            (
                request.offset -
                    TV_PAGE_SIZE
            ).coerceAtLeast(
                0
            )

        val nextOffset =
            (
                request.offset +
                    TV_PAGE_SIZE
            ).coerceAtMost(
                lastOffset
            )


        children.add(
            registerTvPageAction(
                name = "First Page",
                request =
                    request.copy(
                        offset = 0,
                        limit = TV_PAGE_SIZE
                    )
            )
        )

        children.add(
            registerTvPageAction(
                name = "Previous Page",
                request =
                    request.copy(
                        offset = previousOffset,
                        limit = TV_PAGE_SIZE
                    )
            )
        )

        children.add(
            registerTvPageAction(
                name = "Next Page",
                request =
                    request.copy(
                        offset = nextOffset,
                        limit = TV_PAGE_SIZE
                    )
            )
        )

        children.add(
            registerTvPageAction(
                name = "Last Page",
                request =
                    request.copy(
                        offset = lastOffset,
                        limit = TV_PAGE_SIZE
                    )
            )
        )


        return children
    }


    private fun tvPageStatus(
        request: TvPageRequest,
        totalCount: Int,
        visibleCount: Int
    ): String {

        if (
            !request.paginate ||
            totalCount <= TV_PAGE_SIZE
        ) {

            return "$visibleCount channel${if (visibleCount == 1) "" else "s"}"
        }


        val pageCount =
            (
                totalCount +
                    TV_PAGE_SIZE -
                    1
            ) /
                TV_PAGE_SIZE

        val pageNumber =
            (
                request.offset /
                    TV_PAGE_SIZE
            ) +
                1

        val firstChannel =
            if (visibleCount == 0) {
                0
            } else {
                request.offset +
                    1
            }

        val lastChannel =
            request.offset +
                visibleCount


        return "Page $pageNumber of $pageCount  •  " +
            "Channels $firstChannel-$lastChannel of $totalCount"
    }


    private fun openTvPage(
        request: TvPageRequest
    ) {

        val d134PageStartedMs =
            android.os.SystemClock.elapsedRealtime()

        Log.i(
            TAG,
            "D134_TV_PAGE session=$d134PageStartedMs stage=page_begin " +
                "mode=${request.mode} total_ms=0"
        )

        val languageCode =
            getTvLanguageCode()

        val countryCode =
            getTvCountryCode()

        statusText.text =
            "Loading ${request.title}..."


        networkExecutor.execute {

            val d135ExecutorStartedMs =
                android.os.SystemClock.elapsedRealtime()

            Log.i(
                TAG,
                "D135_TV_PAGE session=$d134PageStartedMs stage=executor_start " +
                    "queue_wait_ms=${d135ExecutorStartedMs - d134PageStartedMs}"
            )

            try {

                val d134CountStartedMs =
                    android.os.SystemClock.elapsedRealtime()

                val count =
                    tvRepository.countChannels(
                        languageCode = languageCode,
                        countryCode = countryCode,
                        mode = request.mode,
                        value = request.value,
                        includeHidden = request.includeHidden
                    )

                val d134CountFinishedMs =
                    android.os.SystemClock.elapsedRealtime()

                Log.i(
                    TAG,
                    "D134_TV_PAGE session=$d134PageStartedMs stage=count " +
                        "elapsed_ms=${d134CountFinishedMs - d134CountStartedMs} " +
                        "total_ms=${d134CountFinishedMs - d134PageStartedMs} " +
                        "count=$count"
                )

                val pageCount =
                    if (
                        request.paginate &&
                        count > 0
                    ) {
                        (
                            count +
                                TV_PAGE_SIZE -
                                1
                        ) /
                            TV_PAGE_SIZE
                    } else {
                        1
                    }

                val lastOffset =
                    if (
                        request.paginate &&
                        pageCount > 1
                    ) {
                        (
                            pageCount -
                                1
                        ) *
                            TV_PAGE_SIZE
                    } else {
                        0
                    }

                val normalizedOffset =
                    if (request.paginate) {
                        (
                            request.offset /
                                TV_PAGE_SIZE
                        ) *
                            TV_PAGE_SIZE
                    } else {
                        request.offset
                    }.coerceIn(
                        0,
                        lastOffset.coerceAtLeast(
                            0
                        )
                    )

                val normalizedRequest =
                    request.copy(
                        offset = normalizedOffset,
                        limit =
                            if (request.paginate) {
                                TV_PAGE_SIZE
                            } else {
                                request.limit
                            }
                    )

                val d134QueryStartedMs =
                    android.os.SystemClock.elapsedRealtime()

                val channels =
                    tvRepository.queryChannels(
                        languageCode = languageCode,
                        countryCode = countryCode,
                        mode = normalizedRequest.mode,
                        value = normalizedRequest.value,
                        includeHidden = normalizedRequest.includeHidden,
                        limit = normalizedRequest.limit,
                        offset = normalizedRequest.offset
                    )

                val d134QueryFinishedMs =
                    android.os.SystemClock.elapsedRealtime()

                Log.i(
                    TAG,
                    "D134_TV_PAGE session=$d134PageStartedMs stage=query " +
                        "elapsed_ms=${d134QueryFinishedMs - d134QueryStartedMs} " +
                        "total_ms=${d134QueryFinishedMs - d134PageStartedMs} " +
                        "channels=${channels.size}"
                )

                val guideChannelIds =
                    channels
                        .filterNot {
                            it.guideIncorrect
                        }
                        .map {
                            it.channelId
                        }

                val d134PrefetchStartedMs =
                    android.os.SystemClock.elapsedRealtime()

                val d134PrefetchQueued =
                    tvEpgRepository.prefetchCompanionGuides(
                        guideChannelIds
                    )

                val d134PrefetchFinishedMs =
                    android.os.SystemClock.elapsedRealtime()

                Log.i(
                    TAG,
                    "D134_TV_PAGE session=$d134PageStartedMs stage=prefetch " +
                        "elapsed_ms=${d134PrefetchFinishedMs - d134PrefetchStartedMs} " +
                        "total_ms=${d134PrefetchFinishedMs - d134PageStartedMs} " +
                        "queued=$d134PrefetchQueued"
                )

                val d134RejectedStartedMs =
                    android.os.SystemClock.elapsedRealtime()

                val d134RejectedQueued =
                    tvEpgRepository.prefetchRejectedGuides(
                        channels
                    )

                val d134RejectedFinishedMs =
                    android.os.SystemClock.elapsedRealtime()

                Log.i(
                    TAG,
                    "D134_TV_PAGE session=$d134PageStartedMs stage=rejected_prefetch " +
                        "elapsed_ms=${d134RejectedFinishedMs - d134RejectedStartedMs} " +
                        "total_ms=${d134RejectedFinishedMs - d134PageStartedMs} " +
                        "queued=$d134RejectedQueued"
                )

                val d134HydrateStartedMs =
                    android.os.SystemClock.elapsedRealtime()

                val d134Hydrated =
                    tvEpgRepository.hydrateCompanionGuides(
                        guideChannelIds
                    )

                val d134HydrateFinishedMs =
                    android.os.SystemClock.elapsedRealtime()

                Log.i(
                    TAG,
                    "D134_TV_PAGE session=$d134PageStartedMs stage=hydrate " +
                        "elapsed_ms=${d134HydrateFinishedMs - d134HydrateStartedMs} " +
                        "total_ms=${d134HydrateFinishedMs - d134PageStartedMs} " +
                        "hydrated=$d134Hydrated"
                )


                runOnUiThread {

                    val d134UiStartedMs =
                        android.os.SystemClock.elapsedRealtime()

                    val currentNode =
                        navigationStack
                            .lastOrNull()

                    val currentRequest =
                        currentNode
                            ?.let {
                                tvResultPages[
                                    it.id
                                ]
                            }

                    val replaceCurrent =
                        currentRequest != null &&
                            sameTvQuery(
                                currentRequest,
                                normalizedRequest
                            )

                    val resultId =
                        nextTvNodeId(
                            "result"
                        )

                    tvResultPages[
                        resultId
                    ] =
                        normalizedRequest

                    val pageNumber =
                        if (normalizedRequest.paginate) {
                            (
                                normalizedRequest.offset /
                                    TV_PAGE_SIZE
                            ) +
                                1
                        } else {
                            1
                        }

                    val nodeName =
                        if (
                            normalizedRequest.paginate &&
                            count > TV_PAGE_SIZE
                        ) {
                            "${normalizedRequest.title}  •  Page $pageNumber"
                        } else {
                            normalizedRequest.title
                        }

                    val resultNode =
                        SourceNode(
                            id = resultId,
                            name = nodeName,
                            nodeType = "category",
                            children =
                                buildTvResultChildren(
                                    channels = channels,
                                    request = normalizedRequest,
                                    totalCount = count
                                )
                        )

                    if (
                        replaceCurrent &&
                        navigationStack.isNotEmpty()
                    ) {

                        currentNode?.let {
                            tvResultPages.remove(
                                it.id
                            )
                        }

                        navigationStack[
                            navigationStack.lastIndex
                        ] =
                            resultNode

                    } else {

                        navigationStack.add(
                            resultNode
                        )
                    }

                    statusText.text =
                        if (channels.isEmpty()) {
                            "No matching channels"
                        } else {
                            tvPageStatus(
                                request = normalizedRequest,
                                totalCount = count,
                                visibleCount = channels.size
                            )
                        }

                    renderCurrentPage()

                    val d134UiFinishedMs =
                        android.os.SystemClock.elapsedRealtime()

                    Log.i(
                        TAG,
                        "D134_TV_PAGE session=$d134PageStartedMs stage=ui_ready " +
                            "elapsed_ms=${d134UiFinishedMs - d134UiStartedMs} " +
                            "total_ms=${d134UiFinishedMs - d134PageStartedMs}"
                    )
                }


            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "Failed to query TV catalog",
                    error
                )


                runOnUiThread {

                    statusText.text =
                        "TV query failed"
                }
            }
        }
    }


    private fun tvGuideProgrammeSpan(
        programme: TvProgramme
    ): String =
        formatTvGuideTime(
            programme.startMs
        ) +
            " - " +
            formatTvGuideTime(
                programme.stopMs
            ) +
            "  " +
            programme.title


    private fun tvChannelToNode(
        channel: TvChannel
    ): SourceNode {

        val status =
            buildList {
                if (channel.guideIncorrect) {
                    add(
                        "Guide marked incorrect"
                    )
                }

                when {
                    channel.manualHidden ->
                        add("Hidden")

                    channel.autoHidden ->
                        add(
                            "Unavailable - ${channel.consecutiveFailures} failures"
                        )

                    channel.consecutiveFailures > 0 ->
                        add(
                            "Recent failures: ${channel.consecutiveFailures}"
                        )
                }
            }.joinToString("  •  ")

        val prefix =
            if (channel.favorite) {
                "★ "
            } else {
                ""
            }

        val guide =
            if (channel.guideIncorrect) {
                null
            } else {
                tvEpgRepository.getCachedGuide(
                    channel.channelId
                )
            }

        val currentProgramme =
            guide
                ?.current
                ?.takeIf {
                    it.title.isNotBlank()
                }

        val nextProgramme =
            guide
                ?.upcoming
                ?.firstOrNull()
                ?.takeIf {
                    it.title.isNotBlank()
                }

        val displayName =
            buildString {
                append(
                    "$prefix${channel.name}"
                )

                if (currentProgramme != null) {
                    append("\nNow: ")
                    append(
                        tvGuideProgrammeSpan(
                            currentProgramme
                        )
                    )
                } else if (nextProgramme != null) {
                    append("\nNo current listing")
                } else if (!channel.guideIncorrect) {
                    append("\nGuide data unavailable")
                }

                nextProgramme?.let { programme ->
                    append("\nNext: ")
                    append(
                        tvGuideProgrammeSpan(
                            programme
                        )
                    )
                }

                if (status.isNotBlank()) {
                    append("\n")
                    append(status)
                }
            }


        return SourceNode(
            id = channel.streamId,
            name = displayName,
            nodeType = "source",
            playback =
                PlaybackInfo(
                    type = "live",
                    port = 0,
                    path = "",
                    url = channel.url,
                    referrer = channel.referrer,
                    userAgent = channel.userAgent
                )
        )
    }


    private fun showTvSearchDialog() {

        val input =
            EditText(
                this
            )

        input.inputType =
            InputType.TYPE_CLASS_TEXT

        input.setSingleLine(
            true
        )

        input.hint =
            "Channel name"


        val dialog =
            AlertDialog.Builder(
                this
            )
                .setTitle(
                    "Search TV"
                )
                .setView(
                    input
                )
                .setPositiveButton(
                    "Search",
                    null
                )
                .setNegativeButton(
                    "Cancel",
                    null
                )
                .create()


        dialog.setOnShowListener {

            dialog.getButton(
                AlertDialog.BUTTON_POSITIVE
            ).setOnClickListener {

                val query =
                    input.text
                        .toString()
                        .trim()

                if (query.isBlank()) {

                    input.error =
                        "Enter a channel name"

                    return@setOnClickListener
                }

                dialog.dismiss()

                openTvPage(
                    TvPageRequest(
                        title = "Search: $query",
                        mode = TvRepository.MODE_SEARCH,
                        value = query,
                        includeHidden = true
                    )
                )
            }
        }


        dialog.show()

        input.requestFocus()
    }


    private fun showTvLanguageDialog() {

        statusText.text =
            "Loading languages..."


        networkExecutor.execute {

            val fetched =
                try {
                    tvRepository.fetchLanguageOptions()
                } catch (error: Exception) {
                    Log.w(
                        TAG,
                        "Unable to fetch IPTV language list",
                        error
                    )
                    emptyList()
                }


            runOnUiThread {

                val english =
                    TvLanguageOption(
                        code = TvRepository.ENGLISH,
                        name = "English"
                    )

                val all =
                    TvLanguageOption(
                        code = TvRepository.ALL_LANGUAGES,
                        name = "All Languages"
                    )

                val options =
                    listOf(
                        english,
                        all
                    ) +
                        fetched.filter {
                            it.code != TvRepository.ENGLISH
                        }

                val names =
                    options.map {
                        it.name
                    }.toTypedArray()


                AlertDialog.Builder(
                    this
                )
                    .setTitle(
                        "TV Language"
                    )
                    .setItems(
                        names
                    ) { _, which ->

                        val selected =
                            options[
                                which
                            ]

                        saveTvLanguage(
                            code = selected.code,
                            name = selected.name
                        )

                        saveTvCountry(
                            code = "",
                            name = "All Countries"
                        )

                        refreshTvCatalog(
                            force = false
                        )
                    }
                    .setNegativeButton(
                        "Cancel",
                        null
                    )
                    .show()

                statusText.text =
                    "Choose TV language"
            }
        }
    }


    private fun showTvCountryDialog() {

        val languageCode =
            getTvLanguageCode()

        statusText.text =
            "Loading countries..."


        networkExecutor.execute {

            try {

                val options =
                    tvRepository.availableCountries(
                        languageCode
                    )
                        .map { code ->
                            code to
                                tvRepository.countryDisplayName(
                                    code
                                )
                        }
                        .sortedBy {
                            it.second.lowercase()
                        }


                runOnUiThread {

                    val labels =
                        listOf(
                            "All Countries"
                        ) +
                            options.map {
                                "${it.second} (${it.first})"
                            }


                    AlertDialog.Builder(
                        this
                    )
                        .setTitle(
                            "TV Country"
                        )
                        .setItems(
                            labels.toTypedArray()
                        ) { _, which ->

                            if (which == 0) {

                                saveTvCountry(
                                    code = "",
                                    name = "All Countries"
                                )

                            } else {

                                val selected =
                                    options[
                                        which - 1
                                    ]

                                saveTvCountry(
                                    code = selected.first,
                                    name = selected.second
                                )
                            }

                            refreshTvCatalog(
                                force = false
                            )
                        }
                        .setNegativeButton(
                            "Cancel",
                            null
                        )
                        .show()

                    statusText.text =
                        "Choose TV country"
                }

            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "Failed to load TV countries",
                    error
                )


                runOnUiThread {

                    statusText.text =
                        "Failed to load countries"
                }
            }
        }
    }


    private fun openNflHome() {

        val children =
            listOf(
                SourceNode(
                    id = "__nfl_live",
                    name = "Live Now",
                    nodeType = "category"
                ),
                SourceNode(
                    id = "__nfl_today",
                    name = "Today",
                    nodeType = "category"
                ),
                SourceNode(
                    id = "__nfl_week",
                    name = "Next 8 Days",
                    nodeType = "category"
                ),
                SourceNode(
                    id = "__nfl_refresh",
                    name = "Refresh NFL Data",
                    nodeType = "category"
                )
            )

        navigationStack.add(
            SourceNode(
                id = "__nfl_home",
                name = "NFL Games",
                nodeType = "category",
                children = children
            )
        )

        renderCurrentPage()
    }


    private fun loadNflPage(
        window: NflWindow,
        title: String
    ) {

        statusText.text =
            "Loading $title..."

        networkExecutor.execute {

            try {

                val results =
                    nflRepository.load(
                        window = window,
                        languageCode = getTvLanguageCode()
                    )

                runOnUiThread {

                    if (
                        navigationStack
                            .lastOrNull()
                            ?.id !=
                            "__nfl_home"
                    ) {

                        return@runOnUiThread
                    }

                    nflGameActions.clear()

                    val children =
                        if (results.isEmpty()) {

                            listOf(
                                SourceNode(
                                    id = "__nfl_empty",
                                    name = "No NFL games in this window",
                                    nodeType = "category"
                                )
                            )

                        } else {

                            results.map { result ->

                                val id =
                                    "__nfl_game_${result.game.id}"

                                nflGameActions[
                                    id
                                ] =
                                    result

                                SourceNode(
                                    id = id,
                                    name = buildNflGameLabel(
                                        result
                                    ),
                                    nodeType = "category"
                                )
                            }
                        }

                    navigationStack.add(
                        SourceNode(
                            id = "__nfl_page_${window.name.lowercase()}",
                            name = title,
                            nodeType = "category",
                            children = children
                        )
                    )

                    statusText.text =
                        if (results.isEmpty()) {

                            "No NFL games in this window"

                        } else {

                            "${results.size} NFL game(s)"
                        }

                    renderCurrentPage()
                }

            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "NFL Game Finder failed",
                    error
                )

                runOnUiThread {

                    statusText.text =
                        "NFL data unavailable"

                    AlertDialog.Builder(this)
                        .setTitle(
                            "NFL Game Finder"
                        )
                        .setMessage(
                            error.message
                                ?: "Could not load NFL schedule data."
                        )
                        .setPositiveButton(
                            "OK",
                            null
                        )
                        .show()
                }
            }
        }
    }


    private fun buildNflGameLabel(
        result: NflGameAvailability
    ): String {

        val symbol =
            when (result.status) {

                NflAvailabilityStatus.AVAILABLE ->
                    "●"

                NflAvailabilityStatus.POSSIBLE ->
                    "◐"

                NflAvailabilityStatus.NO_STREAM ->
                    "○"
            }

        val status =
            when (result.status) {

                NflAvailabilityStatus.AVAILABLE ->
                    "AVAILABLE"

                NflAvailabilityStatus.POSSIBLE ->
                    "POSSIBLE"

                NflAvailabilityStatus.NO_STREAM ->
                    "NO STREAM"
            }

        val time =
            formatNflKickoff(
                result.game.startMs
            )

        val network =
            result.game.networks
                .firstOrNull()
                ?: "Unknown network"

        return "$symbol ${result.game.matchup}\n$time · $network\n$status"
    }


    private fun showNflGameDetails(
        nodeId: String
    ) {

        if (nodeId == "__nfl_empty") {

            return
        }

        val result =
            nflGameActions[
                nodeId
            ]
                ?: return

        val game =
            result.game

        val details =
            StringBuilder()

        details.append(
            formatNflKickoff(
                game.startMs
            )
        )

        details.append(
            "\nNetwork: "
        )

        details.append(
            game.networks
                .joinToString(
                    " / "
                )
                .ifBlank {
                    "Unknown"
                }
        )

        details.append(
            "\n\n"
        )

        details.append(
            result.reason
        )

        if (
            result.channel != null
        ) {

            details.append(
                "\n\nBest-ranked candidate:\n"
            )

            details.append(
                result.channel.name
            )
        }

        if (
            result.candidates.isNotEmpty()
        ) {

            details.append(
                "\n\nCandidate channels: ${result.candidates.size}"
            )
        }

        if (
            !result.coverageSummary.isNullOrBlank()
        ) {

            details.append(
                "\n\nMarket / coverage evidence:\n"
            )

            details.append(
                result.coverageSummary
            )
        }

        if (
            result.affiliateEvidence.isNotEmpty()
        ) {

            details.append(
                "\n\nEPG affiliate evidence:\n"
            )

            details.append(
                result.affiliateEvidence
                    .joinToString(
                        "\n"
                    ) {
                        "• $it"
                    }
            )
        }

        if (
            result.status ==
            NflAvailabilityStatus.NO_STREAM &&
            result.coverageSummary.isNullOrBlank() &&
            result.affiliateEvidence.isEmpty()
        ) {

            details.append(
                "\n\nNo market evidence is available yet. " +
                    "Regional CBS/FOX maps are usually published close to game day."
            )
        }

        val builder =
            AlertDialog.Builder(this)
                .setTitle(
                    game.matchup
                )
                .setMessage(
                    details.toString()
                )
                .setNegativeButton(
                    "Close",
                    null
                )

        if (
            result.candidates.isNotEmpty()
        ) {

            builder.setPositiveButton(
                "Channels (${result.candidates.size})"
            ) { _, _ ->

                showNflChannelCandidates(
                    result
                )
            }
        }

        builder.show()
    }


    private fun showNflChannelCandidates(
        result: NflGameAvailability
    ) {

        val candidates =
            result.candidates

        if (candidates.isEmpty()) {

            AlertDialog.Builder(this)
                .setTitle(
                    result.game.matchup
                )
                .setMessage(
                    "No matching PrivyHub channels were found."
                )
                .setPositiveButton(
                    "OK",
                    null
                )
                .show()

            return
        }

        val labels =
            candidates
                .map { candidate ->

                    val match =
                        if (
                            candidate.exactEpgMatch
                        ) {

                            "EXACT EPG"

                        } else {

                            "NETWORK MATCH"
                        }

                    val market =
                        candidate.channel.country
                            .ifBlank {
                                "market unknown"
                            }

                    "${candidate.channel.name}\n" +
                        "$match · ${candidate.statusLabel} · $market"
                }
                .toTypedArray()

        AlertDialog.Builder(this)
            .setTitle(
                "${result.game.matchup} — Channels"
            )
            .setItems(
                labels
            ) { _, which ->

                val candidate =
                    candidates[
                        which
                    ]

                /*
                 * Intentionally allow every candidate, including user-hidden,
                 * auto-hidden and previously failed channels. The label tells
                 * the user the risk; the chooser does not silently suppress it.
                 */
                playTvStreamById(
                    candidate.channel.streamId
                )
            }
            .setNegativeButton(
                "Cancel",
                null
            )
            .show()
    }


    private fun formatNflKickoff(
        startMs: Long
    ): String {

        val formatter =
            java.text.SimpleDateFormat(
                "EEE MMM d · h:mm a z",
                java.util.Locale.US
            ).apply {

                timeZone =
                    java.util.TimeZone.getTimeZone(
                        "America/New_York"
                    )
            }

        return formatter.format(
            java.util.Date(
                startMs
            )
        )
    }


    override fun dispatchKeyEvent(
        event: KeyEvent
    ): Boolean {

        if (
            event.action == KeyEvent.ACTION_DOWN &&
            event.repeatCount == 0 &&
            currentSourceId?.let {
                tvRepository.isTvStreamId(it)
            } == true
        ) {
            when (event.keyCode) {
                KeyEvent.KEYCODE_CHANNEL_UP -> {
                    surfTvChannel(1)
                    return true
                }

                KeyEvent.KEYCODE_CHANNEL_DOWN -> {
                    surfTvChannel(-1)
                    return true
                }

                KeyEvent.KEYCODE_MEDIA_PREVIOUS -> {
                    playPreviousTvChannel()
                    return true
                }

                KeyEvent.KEYCODE_DPAD_UP -> {
                    if (isFullscreen) {
                        surfTvChannel(1)
                        return true
                    }
                }

                KeyEvent.KEYCODE_DPAD_DOWN -> {
                    if (isFullscreen) {
                        surfTvChannel(-1)
                        return true
                    }
                }
            }
        }

        return super.dispatchKeyEvent(event)
    }


    private fun prepareTvPlaybackContext(
        streamId: String
    ) {
        val visibleIds =
            navigationStack
                .lastOrNull()
                ?.children
                ?.mapNotNull { child ->
                    if (
                        child.nodeType == "source" &&
                        tvRepository.isTvStreamId(child.id)
                    ) {
                        child.id
                    } else {
                        null
                    }
                }
                .orEmpty()

        tvPlaybackQueue =
            if (visibleIds.isEmpty()) {
                listOf(streamId)
            } else {
                visibleIds
            }

        tvPlaybackQueueIndex =
            tvPlaybackQueue.indexOf(streamId)
                .coerceAtLeast(0)
    }


    private fun playTvStreamById(
        streamId: String,
        preserveFullscreen: Boolean = false
    ) {
        val channel =
            tvRepository.getChannel(streamId)
                ?: return

        val keepFullscreen =
            preserveFullscreen &&
                isFullscreen

        prepareTvPlaybackContext(streamId)

        /*
         * Direct IPTV playback reaches playMedia() synchronously through
         * startSource() -> beginPlayback(). playMedia() consumes this flag
         * before releasing the old player.
         */
        preserveFullscreenOnNextPlayback =
            keepFullscreen

        startSource(
            tvChannelToNode(channel)
        )

        /*
         * Defensive reset in case a malformed direct source returns before
         * playMedia() consumes the flag.
         */
        preserveFullscreenOnNextPlayback =
            false
    }


    private fun surfTvChannel(
        direction: Int
    ) {
        val current =
            currentSourceId
                ?: tvRepository.currentStreamId()
                ?: return

        if (
            tvPlaybackQueue.isEmpty() ||
            !tvPlaybackQueue.contains(current)
        ) {
            prepareTvPlaybackContext(current)
        }

        if (tvPlaybackQueue.size <= 1) {
            statusText.text = "No adjacent channel in this page"
            return
        }

        val currentIndex =
            tvPlaybackQueue.indexOf(current)
                .coerceAtLeast(0)

        val nextIndex =
            (currentIndex + direction + tvPlaybackQueue.size) %
                tvPlaybackQueue.size

        tvPlaybackQueueIndex = nextIndex
        playTvStreamById(
            tvPlaybackQueue[nextIndex],
            preserveFullscreen =
                isFullscreen
        )
    }


    private fun playPreviousTvChannel() {
        val previous =
            tvRepository.previousStreamId()

        if (previous == null) {
            statusText.text = "No previous TV channel yet"
            return
        }

        playTvStreamById(
            previous,
            preserveFullscreen =
                isFullscreen
        )
    }


    private fun openTvFavoriteGroups() {
        val groups =
            tvRepository.favoriteGroups()

        val children =
            mutableListOf<SourceNode>()

        children.add(
            registerTvPageAction(
                name = "All Favorites",
                request = TvPageRequest(
                    title = "Favorites",
                    mode = TvRepository.MODE_FAVORITES
                )
            )
        )

        children.add(
            registerTvPageAction(
                name = "Ungrouped",
                request = TvPageRequest(
                    title = "Favorites - Ungrouped",
                    mode = TvRepository.MODE_FAVORITE_GROUP,
                    value = ""
                )
            )
        )

        for (group in groups) {
            children.add(
                registerTvPageAction(
                    name = group,
                    request = TvPageRequest(
                        title = "Favorites - $group",
                        mode = TvRepository.MODE_FAVORITE_GROUP,
                        value = group
                    )
                )
            )
        }

        navigationStack.add(
            SourceNode(
                id = nextTvNodeId("favorite_groups"),
                name = "Favorite Groups",
                nodeType = "category",
                children = children
            )
        )

        statusText.text =
            "${groups.size} favorite group${if (groups.size == 1) "" else "s"}"
        renderCurrentPage()
    }


    private fun showTvFavoriteOptions(
        streamId: String
    ) {
        val channel =
            tvRepository.getChannel(streamId)
                ?: return

        val actions =
            arrayOf(
                "Set Favorite Group",
                "Move Earlier",
                "Move Later"
            )

        AlertDialog.Builder(this)
            .setTitle(
                if (channel.favoriteGroup.isBlank()) {
                    "${channel.name} - Favorites"
                } else {
                    "${channel.name} - ${channel.favoriteGroup}"
                }
            )
            .setItems(actions) { _, which ->
                when (which) {
                    0 -> showTvFavoriteGroupDialog(streamId)
                    1 -> {
                        if (tvRepository.moveFavorite(streamId, -1)) {
                            statusText.text = "Favorite moved earlier"
                            refreshCurrentTvResultPage()
                        }
                    }
                    2 -> {
                        if (tvRepository.moveFavorite(streamId, 1)) {
                            statusText.text = "Favorite moved later"
                            refreshCurrentTvResultPage()
                        }
                    }
                }
            }
            .setNegativeButton("Cancel", null)
            .show()
    }


    private fun showTvFavoriteGroupDialog(
        streamId: String
    ) {
        val presets =
            listOf("News", "Sports", "Local", "Kids", "Other")

        val groups =
            (tvRepository.favoriteGroups() + presets)
                .distinct()
                .sortedBy { it.lowercase() }

        val labels =
            mutableListOf("Ungrouped")
                .apply {
                    addAll(groups)
                    add("Custom...")
                }

        AlertDialog.Builder(this)
            .setTitle("Favorite Group")
            .setItems(labels.toTypedArray()) { _, which ->
                when {
                    which == 0 -> {
                        tvRepository.setFavoriteGroup(streamId, "")
                        refreshCurrentTvResultPage()
                    }
                    which == labels.lastIndex -> {
                        showCustomFavoriteGroupDialog(streamId)
                    }
                    else -> {
                        tvRepository.setFavoriteGroup(
                            streamId,
                            labels[which]
                        )
                        refreshCurrentTvResultPage()
                    }
                }
            }
            .setNegativeButton("Cancel", null)
            .show()
    }


    private fun showCustomFavoriteGroupDialog(
        streamId: String
    ) {
        val input = EditText(this)
        input.inputType = InputType.TYPE_CLASS_TEXT
        input.hint = "Group name"

        AlertDialog.Builder(this)
            .setTitle("Custom Favorite Group")
            .setView(input)
            .setPositiveButton("Save") { _, _ ->
                val group = input.text.toString().trim()
                if (group.isNotBlank()) {
                    tvRepository.setFavoriteGroup(streamId, group)
                    refreshCurrentTvResultPage()
                }
            }
            .setNegativeButton("Cancel", null)
            .show()
    }


    private fun showTvChannelProfile(
        streamId: String
    ) {
        val channel =
            tvRepository.getChannel(streamId)
                ?: return

        val container =
            androidx.appcompat.widget.LinearLayoutCompat(this)
        container.orientation =
            androidx.appcompat.widget.LinearLayoutCompat.VERTICAL
        val padding = dp(20)
        container.setPadding(padding, padding, padding, padding)

        fun field(
            hint: String,
            value: String
        ): EditText {
            return EditText(this).apply {
                this.hint = hint
                setText(value)
                setSingleLine(true)
                container.addView(this)
            }
        }

        val name = field("Display name", channel.name)
        val category = field("Category", channel.category)
        val url = field("Stream URL", channel.url)
        val referrer = field("Referer (optional)", channel.referrer.orEmpty())
        val userAgent = field("User-Agent (optional)", channel.userAgent.orEmpty())
        val protect = CheckBox(this).apply {
            text = "Never auto-hide this channel"
            isChecked = channel.protectAutoHide
            container.addView(this)
        }

        AlertDialog.Builder(this)
            .setTitle("Channel Profile")
            .setView(container)
            .setPositiveButton("Save") { _, _ ->
                tvRepository.updateChannelProfile(
                    streamId = streamId,
                    name = name.text.toString(),
                    category = category.text.toString(),
                    url = url.text.toString(),
                    referrer = referrer.text.toString(),
                    userAgent = userAgent.text.toString(),
                    protectAutoHide = protect.isChecked
                )
                statusText.text = "Channel profile saved"
                refreshCurrentTvResultPage()
            }
            .setNeutralButton("Reset") { _, _ ->
                tvRepository.resetChannelProfile(streamId)
                statusText.text = "Channel profile reset"
                refreshCurrentTvResultPage()
            }
            .setNegativeButton("Cancel", null)
            .show()
    }


    private fun showTvSettings() {
        val actions =
            arrayOf(
                "Diagnostics",
                "Catalog / EPG Status",
                "Refresh Catalog",
                "Refresh Current Channel Guide",
                "TV Sources",
                "Export TV Backup",
                "Import TV Backup",
                "Invalidate Catalog Cache",
                "Clear EPG Cache",
                "Reset All Health History"
            )

        AlertDialog.Builder(this)
            .setTitle("TV Settings")
            .setItems(actions) { _, which ->
                when (which) {
                    0 -> showTvDiagnostics()
                    1 -> showTvCatalogStatus()
                    2 -> refreshTvCatalog(force = true)
                    3 -> {
                        val streamId = currentSourceId
                        if (
                            streamId != null &&
                            tvRepository.isTvStreamId(streamId)
                        ) {
                            refreshTvProgramGuide(streamId)
                        } else {
                            statusText.text = "No TV channel is currently selected"
                        }
                    }
                    4 -> showTvSourcesDialog()
                    5 -> tvBackupExportLauncher.launch("privyhub-tv-backup.json")
                    6 -> tvBackupImportLauncher.launch(
                        arrayOf("application/json", "text/plain")
                    )
                    7 -> {
                        tvRepository.invalidateCatalogCache()
                        statusText.text = "Catalog cache invalidated"
                    }
                    8 -> {
                        tvEpgRepository.clearCache()
                        statusText.text = "EPG cache cleared"
                        refreshCurrentTvResultPage()
                    }
                    9 -> {
                        tvRepository.resetAllHealth()
                        statusText.text = "TV health history reset"
                        refreshCurrentTvResultPage()
                    }
                }
            }
            .setNegativeButton("Close", null)
            .show()
    }


    private fun showTvSourcesDialog() {
        val providers = tvRepository.listProviders()
        val labels = mutableListOf("Add M3U URL...")
        labels.addAll(
            providers.map {
                val state = if (it.enabled) "On" else "Off"
                "${it.name}  •  $state"
            }
        )

        AlertDialog.Builder(this)
            .setTitle("TV Sources")
            .setItems(labels.toTypedArray()) { _, which ->
                if (which == 0) {
                    showAddTvProviderDialog()
                } else {
                    showTvProviderActions(
                        providers[which - 1]
                    )
                }
            }
            .setNegativeButton("Close", null)
            .show()
    }


    private fun showAddTvProviderDialog() {
        val container =
            androidx.appcompat.widget.LinearLayoutCompat(this)
        container.orientation =
            androidx.appcompat.widget.LinearLayoutCompat.VERTICAL
        val padding = dp(20)
        container.setPadding(padding, padding, padding, padding)

        val name = EditText(this).apply {
            hint = "Source name"
            setSingleLine(true)
            container.addView(this)
        }
        val url = EditText(this).apply {
            hint = "https://example/path/playlist.m3u"
            inputType =
                InputType.TYPE_CLASS_TEXT or
                    InputType.TYPE_TEXT_VARIATION_URI
            setSingleLine(true)
            container.addView(this)
        }

        val dialog =
            AlertDialog.Builder(this)
                .setTitle("Add M3U URL")
                .setMessage(
                    "This source will use the currently selected TV language (${getTvLanguageName()})."
                )
                .setView(container)
                .setPositiveButton("Add", null)
                .setNegativeButton("Cancel", null)
                .create()

        dialog.setOnShowListener {
            dialog.getButton(AlertDialog.BUTTON_POSITIVE)
                .setOnClickListener {
                    try {
                        tvRepository.addCustomProvider(
                            name = name.text.toString(),
                            url = url.text.toString(),
                            languageCode = getTvLanguageCode()
                        )
                        dialog.dismiss()
                        refreshTvCatalog(force = true)
                    } catch (error: Exception) {
                        url.error = error.message ?: "Invalid M3U source"
                    }
                }
        }
        dialog.show()
    }


    private fun showTvProviderActions(
        provider: TvProvider
    ) {
        if (provider.providerId == TvRepository.BUILTIN_PROVIDER_ID) {
            AlertDialog.Builder(this)
                .setTitle(provider.name)
                .setMessage("Built-in IPTV-org source. It remains enabled as the default provider.")
                .setPositiveButton("OK", null)
                .show()
            return
        }

        if (provider.builtin) {
            val action = if (provider.enabled) "Disable" else "Enable"
            AlertDialog.Builder(this)
                .setTitle(provider.name)
                .setMessage(
                    "Optional curated provider. Channels merge into the normal PrivyHub " +
                        "categories, search, favorites and health system."
                )
                .setPositiveButton(action) { _, _ ->
                    tvRepository.setProviderEnabled(provider.providerId, !provider.enabled)
                    refreshTvCatalog(force = true)
                }
                .setNegativeButton("Cancel", null)
                .show()
            return
        }

        val actions = arrayOf(if (provider.enabled) "Disable" else "Enable", "Remove")
        AlertDialog.Builder(this)
            .setTitle(provider.name)
            .setItems(actions) { _, which ->
                when (which) {
                    0 -> {
                        tvRepository.setProviderEnabled(provider.providerId, !provider.enabled)
                        refreshTvCatalog(force = true)
                    }
                    1 -> {
                        AlertDialog.Builder(this)
                            .setTitle("Remove ${provider.name}?")
                            .setMessage("The source can be added again later.")
                            .setPositiveButton("Remove") { _, _ ->
                                tvRepository.removeProvider(provider.providerId)
                                refreshTvCatalog(force = true)
                            }
                            .setNegativeButton("Cancel", null)
                            .show()
                    }
                }
            }
            .setNegativeButton("Cancel", null)
            .show()
    }


    private fun exportTvBackupToUri(
        uri: android.net.Uri
    ) {
        statusText.text = "Exporting TV backup..."

        networkExecutor.execute {
            try {
                val root = JSONObject()
                    .put("format", "privyhub-tv-backup")
                    .put("version", 1)
                    .put("language_code", getTvLanguageCode())
                    .put("language_name", getTvLanguageName())
                    .put("country_code", getTvCountryCode())
                    .put("country_name", getTvCountryName())
                    .put(
                        "tv",
                        JSONObject(
                            tvRepository.exportSettingsJson()
                        )
                    )

                val output =
                    contentResolver.openOutputStream(uri)
                        ?: throw IllegalStateException("Unable to open backup destination")

                output.bufferedWriter().use {
                    it.write(root.toString(2))
                }

                runOnUiThread {
                    statusText.text = "TV backup exported"
                }
            } catch (error: Exception) {
                Log.e(TAG, "TV backup export failed", error)
                runOnUiThread {
                    statusText.text = "TV backup export failed"
                }
            }
        }
    }


    private fun importTvBackupFromUri(
        uri: android.net.Uri
    ) {
        statusText.text = "Importing TV backup..."

        networkExecutor.execute {
            try {
                val input =
                    contentResolver.openInputStream(uri)
                        ?: throw IllegalStateException("Unable to open backup")

                val text =
                    input.bufferedReader().use {
                        it.readText()
                    }

                val root = JSONObject(text)
                if (root.optString("format") != "privyhub-tv-backup") {
                    throw IllegalArgumentException("Not a PrivyHub TV backup")
                }

                val languageCode =
                    root.optString(
                        "language_code",
                        TvRepository.ENGLISH
                    )
                val tvJson =
                    root.getJSONObject("tv")
                        .toString()

                /*
                 * First pass restores provider definitions. Refreshing then
                 * creates any custom-provider streams, and the second pass
                 * can restore their per-channel state as well.
                 */
                tvRepository.importSettingsJson(tvJson)
                tvRepository.ensureCatalog(
                    languageCode = languageCode,
                    force = true
                )
                tvRepository.importSettingsJson(tvJson)

                saveTvLanguage(
                    languageCode,
                    root.optString("language_name", "English")
                )
                saveTvCountry(
                    root.optString("country_code", ""),
                    root.optString("country_name", "All Countries")
                )

                runOnUiThread {
                    statusText.text = "TV backup imported"
                    refreshTvCatalog(force = false)
                }
            } catch (error: Exception) {
                Log.e(TAG, "TV backup import failed", error)
                runOnUiThread {
                    statusText.text = "TV backup import failed"
                }
            }
        }
    }


    private fun showTvCatalogStatus() {
        val catalog =
            tvRepository.catalogStats(
                getTvLanguageCode()
            )
        val epg =
            tvEpgRepository.stats()
        val sync =
            tvStateSyncClient.diagnostics()

        fun formattedTime(
            timestampMs: Long
        ): String {

            return if (
                timestampMs <= 0L
            ) {
                "Never"
            } else {
                java.text.DateFormat
                    .getDateTimeInstance()
                    .format(
                        java.util.Date(
                            timestampMs
                        )
                    )
            }
        }

        val refreshed =
            formattedTime(
                catalog.refreshedAtMs
            )

        val syncAction =
            when (
                sync.lastSuccessAction
            ) {
                "seeded" ->
                    "Seeded"

                "pulled" ->
                    "Pulled"

                "pushed" ->
                    "Pushed"

                "unchanged" ->
                    "Unchanged"

                else ->
                    sync.lastSuccessAction
                        .ifBlank {
                            "Unknown"
                        }
            }

        val lastSync =
            if (
                sync.lastSuccessAtMs <= 0L
            ) {
                "Never"
            } else {
                "$syncAction - " +
                    formattedTime(
                        sync.lastSuccessAtMs
                    )
            }

        val lastConflict =
            if (
                sync.lastConflictAtMs <= 0L
            ) {
                "Never"
            } else {
                formattedTime(
                    sync.lastConflictAtMs
                ) +
                    " (base " +
                    "${sync.lastConflictBaseRevision}, " +
                    "server " +
                    "${sync.lastConflictServerRevision})"
            }

        val message =
            buildString {
                append("Language: ${getTvLanguageName()}\n")
                append("Country: ${getTvCountryName()}\n")
                append("Streams: ${catalog.streams}\n")
                append("Favorites: ${catalog.favorites}\n")
                append("Reliable: ${catalog.reliable}\n")
                append("Hidden: ${catalog.hidden}\n")
                append("Enabled providers: ${catalog.providers}\n")
                append("Catalog refreshed: $refreshed\n")
                append("EPG mappings: ${epg.mappings}\n")
                append("Cached programmes: ${epg.programmes}\n")
                append("\nTV state revision: ${sync.serverRevision}\n")
                append("Last state sync: $lastSync\n")
                append(
                    "Last sync revision: " +
                        if (
                            sync.lastSuccessRevision > 0L
                        ) {
                            sync.lastSuccessRevision
                        } else {
                            "Never"
                        }
                )
                append("\nLast state conflict: $lastConflict")
            }

        AlertDialog.Builder(this)
            .setTitle("Catalog / EPG Status")
            .setMessage(message)
            .setPositiveButton("OK", null)
            .show()
    }


    private fun showTvDiagnostics() {
        val exo = player
        val runtime = Runtime.getRuntime()
        val usedMemory = runtime.totalMemory() - runtime.freeMemory()
        val bufferMs =
            if (exo == null) {
                0L
            } else {
                (exo.bufferedPosition - exo.currentPosition)
                    .coerceAtLeast(0L)
            }

        val state =
            when (exo?.playbackState) {
                Player.STATE_IDLE -> "Idle"
                Player.STATE_BUFFERING -> "Buffering"
                Player.STATE_READY -> "Ready"
                Player.STATE_ENDED -> "Ended"
                else -> "No player"
            }

        val videoSize = exo?.videoSize
        val resolution =
            if (
                videoSize != null &&
                videoSize.width > 0 &&
                videoSize.height > 0
            ) {
                "${videoSize.width}x${videoSize.height}"
            } else {
                "Unknown"
            }

        val channel =
            currentSourceId?.let {
                tvRepository.getChannel(it)
            }

        val catalog =
            tvRepository.catalogStats(
                getTvLanguageCode()
            )
        val epg = tvEpgRepository.stats()

        val streamType =
            currentPlayback?.url?.let { url ->
                when {
                    url.contains(".m3u8", ignoreCase = true) -> "HLS"
                    url.startsWith("https://") -> "HTTPS stream"
                    url.startsWith("http://") -> "HTTP stream"
                    else -> currentPlayback?.type ?: "Unknown"
                }
            } ?: currentPlayback?.type ?: "None"

        val message =
            buildString {
                append("Playback: $state\n")
                append("Stream: $streamType\n")
                append("Resolution: $resolution\n")
                append("Buffer: ${bufferMs / 1000.0} s\n")
                append("App heap used: ${usedMemory / (1024 * 1024)} MB\n")
                append("App heap max: ${runtime.maxMemory() / (1024 * 1024)} MB\n")
                append("Catalog streams: ${catalog.streams}\n")
                append("EPG programmes cached: ${epg.programmes}")

                if (channel != null) {
                    append("\n\nChannel: ${channel.name}")
                    append("\nProvider: ${channel.providerId}")
                    append("\nSuccesses: ${channel.successCount}")
                    append("\nFailures: ${channel.failureCount}")
                    append("\nConsecutive failures: ${channel.consecutiveFailures}")
                }
            }

        AlertDialog.Builder(this)
            .setTitle("TV Diagnostics")
            .setMessage(message)
            .setPositiveButton("OK", null)
            .show()
    }


    private fun showTvChannelActions(
        node: SourceNode
    ) {
        val channel =
            tvRepository.getChannel(node.id)
                ?: return

        val hidden =
            channel.manualHidden ||
                channel.autoHidden

        val actions =
            arrayOf(
                "Program Guide",
                if (channel.favorite) {
                    "Remove from Favorites"
                } else {
                    "Add to Favorites"
                },
                "Favorite Options",
                "Channel Profile",
                if (channel.guideIncorrect) {
                    "Retry Guide"
                } else {
                    "Mark Guide Incorrect"
                },
                if (hidden) {
                    "Unhide Channel"
                } else {
                    "Hide Channel"
                },
                "Reset Health History",
                "Channel Details"
            )

        AlertDialog.Builder(this)
            .setTitle(channel.name)
            .setItems(actions) { _, which ->
                when (which) {
                    0 -> showTvProgramGuide(channel.streamId)
                    1 -> {
                        val favorite =
                            tvRepository.toggleFavorite(channel.streamId)
                        statusText.text =
                            if (favorite) {
                                "Added to Favorites"
                            } else {
                                "Removed from Favorites"
                            }
                        refreshCurrentTvResultPage()
                    }
                    2 -> showTvFavoriteOptions(channel.streamId)
                    3 -> showTvChannelProfile(channel.streamId)
                    4 -> {
                        if (channel.guideIncorrect) {
                            retryTvProgramGuide(
                                channel.streamId
                            )
                        } else {
                            markTvGuideIncorrect(
                                channel.streamId
                            )
                        }
                    }
                    5 -> {
                        val hiddenNow =
                            tvRepository.toggleHidden(channel.streamId)
                        statusText.text =
                            if (hiddenNow) "Channel hidden" else "Channel restored"
                        refreshCurrentTvResultPage()
                    }
                    6 -> {
                        tvRepository.resetHealth(channel.streamId)
                        statusText.text = "Health history reset"
                        refreshCurrentTvResultPage()
                    }
                    7 -> showTvChannelDetails(channel.streamId)
                }
            }
            .setNegativeButton("Cancel", null)
            .show()
    }


    private fun formatTvGuideTime(
        timestampMs: Long
    ): String =
        android.text.format.DateFormat
            .getTimeFormat(this)
            .format(
                java.util.Date(timestampMs)
            )


    private fun showTvProgramGuide(
        streamId: String
    ) {

        val channel =
            tvRepository.getChannel(
                streamId
            ) ?: return

        if (channel.guideIncorrect) {
            AlertDialog.Builder(
                this
            )
                .setTitle(
                    "${channel.name} - Program Guide"
                )
                .setMessage(
                    "This guide is marked incorrect. The channel remains playable, " +
                        "but its programme data is not being presented as trusted."
                )
                .setPositiveButton(
                    "Retry"
                ) { _, _ ->
                    retryTvProgramGuide(
                        streamId
                    )
                }
                .setNeutralButton(
                    "Clear Mark"
                ) { _, _ ->
                    clearTvGuideIncorrect(
                        streamId
                    )
                }
                .setNegativeButton(
                    "Close",
                    null
                )
                .show()

            statusText.text =
                "Guide marked incorrect: ${channel.name}"
            return
        }

        statusText.text =
            "Loading guide for ${channel.name}..."


        networkExecutor.execute {

            val guide =
                tvEpgRepository.getGuide(
                    channel.channelId
                )


            runOnUiThread {

                val programmes =
                    buildList<TvProgramme> {

                        guide.current?.let {
                            add(
                                it
                            )
                        }

                        addAll(
                            guide.upcoming
                        )
                    }
                    .distinctBy {
                        it.startMs to
                            it.title
                    }
                    .take(
                        10
                    )

                val message =
                    if (programmes.isEmpty()) {

                        "No schedule is currently available for this channel."

                    } else {

                        buildString {

                            for (
                                programme in programmes
                            ) {

                                val current =
                                    guide.current
                                        ?.startMs ==
                                        programme.startMs

                                if (current) {
                                    append("NOW  ")
                                } else {
                                    append(
                                        formatTvGuideTime(
                                            programme.startMs
                                        )
                                    )
                                    append("  ")
                                }

                                append(
                                    programme.title
                                )

                                if (
                                    current &&
                                    programme.stopMs >
                                    programme.startMs
                                ) {
                                    append("  •  until ")
                                    append(
                                        formatTvGuideTime(
                                            programme.stopMs
                                        )
                                    )
                                }

                                append("\n")
                            }
                        }.trim()
                    }


                AlertDialog.Builder(
                    this
                )
                    .setTitle(
                        "${channel.name} - Program Guide"
                    )
                    .setMessage(
                        message
                    )
                    .setPositiveButton(
                        "OK",
                        null
                    )
                    .setNeutralButton(
                        "Refresh"
                    ) { _, _ ->

                        refreshTvProgramGuide(
                            streamId
                        )
                    }
                    .setNegativeButton(
                        "Mark Incorrect"
                    ) { _, _ ->
                        markTvGuideIncorrect(
                            streamId
                        )
                    }
                    .show()

                statusText.text =
                    if (programmes.isEmpty()) {
                        "No guide data: ${channel.name}"
                    } else {
                        "Guide loaded: ${channel.name}"
                    }

                refreshCurrentTvResultPage()
            }
        }
    }


    private fun markTvGuideIncorrect(
        streamId: String
    ) {
        val channel =
            tvRepository.getChannel(
                streamId
            ) ?: return

        val sourceKey =
            tvEpgRepository.currentGuideSourceKey(
                channel.channelId
            )

        if (
            tvRepository.markGuideIncorrect(
                streamId = streamId,
                rejectedSourceKey = sourceKey
            )
        ) {
            statusText.text =
                "Guide marked incorrect: ${channel.name}"
            refreshCurrentTvResultPage()
        }
    }


    private fun clearTvGuideIncorrect(
        streamId: String
    ) {
        val channel =
            tvRepository.getChannel(
                streamId
            ) ?: return

        if (
            tvRepository.clearGuideIncorrect(
                streamId
            )
        ) {
            statusText.text =
                "Guide mark cleared: ${channel.name}"
            refreshCurrentTvResultPage()
        }
    }


    private fun retryTvProgramGuide(
        streamId: String
    ) {
        val channel =
            tvRepository.getChannel(
                streamId
            ) ?: return

        if (!channel.guideIncorrect) {
            refreshTvProgramGuide(
                streamId
            )
            return
        }

        val rejectedSource =
            channel.rejectedGuideSourceKey

        statusText.text =
            "Rechecking guide for ${channel.name}..."

        networkExecutor.execute {
            val guide =
                tvEpgRepository.getGuide(
                    channelId = channel.channelId,
                    force = true
                )

            val hasProgrammes =
                guide.current != null ||
                    guide.upcoming.isNotEmpty()

            val refreshedSource =
                guide.sourceKey.orEmpty()

            runOnUiThread {
                if (!hasProgrammes) {
                    statusText.text =
                        "No replacement guide found: ${channel.name}"
                    showTvProgramGuide(
                        streamId
                    )
                    return@runOnUiThread
                }

                val recheckMessage =
                    if (
                        refreshedSource.isNotBlank() &&
                        refreshedSource != rejectedSource
                    ) {
                        "A different guide source is available. " +
                            "Accept the refreshed guide or keep the existing rejection."
                    } else {
                        "The refreshed guide still resolves to the source you marked incorrect. " +
                            "Keep it rejected, or explicitly accept the refreshed guide."
                    }

                AlertDialog.Builder(
                    this
                )
                    .setTitle(
                        "${channel.name} - Guide Recheck"
                    )
                    .setMessage(
                        recheckMessage
                    )
                    .setPositiveButton(
                        "Accept Refreshed"
                    ) { _, _ ->
                        tvRepository.clearGuideIncorrect(
                            streamId
                        )
                        statusText.text =
                            "Refreshed guide accepted: ${channel.name}"
                        refreshCurrentTvResultPage()
                        showTvProgramGuide(
                            streamId
                        )
                    }
                    .setNegativeButton(
                        "Keep Marked",
                        null
                    )
                    .show()

                statusText.text =
                    if (
                        refreshedSource.isNotBlank() &&
                        refreshedSource != rejectedSource
                    ) {
                        "Replacement guide awaiting acceptance: ${channel.name}"
                    } else {
                        "Rejected guide source unchanged: ${channel.name}"
                    }
            }
        }
    }


    private fun refreshTvProgramGuide(
        streamId: String
    ) {

        val channel =
            tvRepository.getChannel(
                streamId
            ) ?: return

        statusText.text =
            "Refreshing guide for ${channel.name}..."


        networkExecutor.execute {

            tvEpgRepository.getGuide(
                channelId = channel.channelId,
                force = true
            )


            runOnUiThread {

                statusText.text =
                    "Guide refreshed: ${channel.name}"

                showTvProgramGuide(
                    streamId
                )
            }
        }
    }


    private fun refreshTvEpgForStream(
        streamId: String
    ) {

        val channel =
            tvRepository.getChannel(
                streamId
            ) ?: return


        networkExecutor.execute {

            tvEpgRepository.getGuide(
                channel.channelId
            )


            runOnUiThread {

                refreshCurrentTvResultPage()
            }
        }
    }


    private fun showTvChannelDetails(
        streamId: String
    ) {

        val channel =
            tvRepository.getChannel(
                streamId
            ) ?: return

        val hiddenReason =
            when {
                channel.manualHidden ->
                    "Manually hidden"
                channel.autoHidden ->
                    "Auto-hidden after repeated failures"
                else ->
                    "Visible"
            }

        val country =
            if (channel.country.isBlank()) {
                "Unknown"
            } else {
                "${tvRepository.countryDisplayName(channel.country)} (${channel.country})"
            }

        val message =
            buildString {
                append("Category: ")
                append(
                    categoryDisplayName(
                        channel.category
                    )
                )
                append("\nCountry: ")
                append(country)
                append("\nQuality: ")
                append(
                    channel.quality ?: "Unknown"
                )
                append("\nSuccesses: ")
                append(
                    channel.successCount
                )
                append("\nFailures: ")
                append(
                    channel.failureCount
                )
                append("\nConsecutive failures: ")
                append(
                    channel.consecutiveFailures
                )
                append("\nState: ")
                append(hiddenReason)
                append("\nProvider: ")
                append(channel.providerId)
                append("\nFavorite group: ")
                append(channel.favoriteGroup.ifBlank { "Ungrouped" })
                append("\nAuto-hide protected: ")
                append(if (channel.protectAutoHide) "Yes" else "No")
                append("\nGuide marked incorrect: ")
                append(if (channel.guideIncorrect) "Yes" else "No")

                if (!channel.label.isNullOrBlank()) {
                    append("\nUpstream note: ")
                    append(
                        channel.label
                    )
                }
            }


        AlertDialog.Builder(
            this
        )
            .setTitle(
                channel.name
            )
            .setMessage(
                message
            )
            .setPositiveButton(
                "OK",
                null
            )
            .show()
    }


    private fun refreshCurrentTvResultPage() {

        val current =
            navigationStack
                .lastOrNull()
                ?: return

        val request =
            tvResultPages[
                current.id
            ] ?: return

        val languageCode =
            getTvLanguageCode()

        val countryCode =
            getTvCountryCode()

        val currentId =
            current.id


        networkExecutor.execute {

            val count =
                tvRepository.countChannels(
                    languageCode = languageCode,
                    countryCode = countryCode,
                    mode = request.mode,
                    value = request.value,
                    includeHidden = request.includeHidden
                )

            val channels =
                tvRepository.queryChannels(
                    languageCode = languageCode,
                    countryCode = countryCode,
                    mode = request.mode,
                    value = request.value,
                    includeHidden = request.includeHidden,
                    limit = request.limit,
                    offset = request.offset
                )


            runOnUiThread {

                if (
                    navigationStack
                        .lastOrNull()
                        ?.id != currentId
                ) {
                    return@runOnUiThread
                }

                navigationStack[
                    navigationStack.lastIndex
                ] =
                    current.copy(
                        children =
                            buildTvResultChildren(
                                channels = channels,
                                request = request,
                                totalCount = count
                            )
                    )

                statusText.text =
                    if (channels.isEmpty()) {
                        "No matching channels"
                    } else {
                        tvPageStatus(
                            request = request,
                            totalCount = count,
                            visibleCount = channels.size
                        )
                    }

                renderCurrentPage()
            }
        }
    }


    private fun categoryDisplayName(
        raw: String
    ): String {

        return raw
            .replace(
                "_",
                " "
            )
            .trim()
            .split(
                Regex("\\s+")
            )
            .filter {
                it.isNotBlank()
            }
            .joinToString(
                " "
            ) { word ->
                word.replaceFirstChar {
                    if (it.isLowerCase()) {
                        it.titlecase()
                    } else {
                        it.toString()
                    }
                }
            }
            .ifBlank {
                "Other"
            }
    }


    // PrivyHub A2/A3 patch 03: the Game Session / Resume Playing
    // catalog entry is itself a fullscreen affordance when a game is active.
    private fun openGameSessionNode(
        node: SourceNode
    ) {

        val host =
            getCompanionHost()

        if (host.isBlank()) {
            showCompanionSettings()
            return
        }

        statusText.text =
            "Opening game session..."

        networkExecutor.execute {

            try {
                val json =
                    JSONObject(
                        httpGet(
                            "http://$host:$CONTROL_PORT" +
                                "/plugins/games/status"
                        )
                    )

                val active =
                    json.optBoolean(
                        "active",
                        false
                    )

                val paused =
                    json.optBoolean(
                        "paused",
                        false
                    )

                val title =
                    json.optJSONObject(
                        "game"
                    )
                        ?.optString(
                            "title",
                            "Game"
                        )
                        ?: "Game"

                // B333: another device's game is asked about first (no `cast`: today)
                val castElsewhere =
                    json.optJSONObject("cast")?.let { !it.isNull("owned_here") && !it.optBoolean("owned_here") } == true
                val castGameId =
                    json.optJSONObject("game")?.optString("id", "").orEmpty()

                runOnUiThread {
                    if (active && castElsewhere && castGameId.isNotEmpty()) {
                        castAskSameTitle(castGameId, title, json.optJSONObject("cast")?.optString("owner_name", "").orEmpty())
                    } else if (active) {
                        showGameSessionBanner(
                            title,
                            paused,
                            discs = readDiscState(json)
                        )
                        openNativeGameStream()
                    } else {
                        showGameDetails(
                            node
                        )
                    }
                }

            } catch (error: Exception) {
                Log.e(
                    TAG,
                    "Failed to open game session",
                    error
                )
                runOnUiThread {
                    statusText.text =
                        "Game session unavailable"
                }
            }
        }
    }


    // PrivyHub Phase A6: companion-backed game search.
    private fun showGameSearchDialog() {

        val input =
            android.widget.EditText(
                this
            )

        input.hint =
            "Title or system"

        input.isSingleLine =
            true

        val dialog =
            AlertDialog.Builder(
                this
            )
                .setTitle(
                    "Search Games"
                )
                .setView(
                    input
                )
                .setPositiveButton(
                    "Search",
                    null
                )
                .setNegativeButton(
                    "Cancel",
                    null
                )
                .create()

        dialog.setOnShowListener {

            dialog
                .getButton(
                    AlertDialog.BUTTON_POSITIVE
                )
                .setOnClickListener {

                    val query =
                        input.text
                            ?.toString()
                            ?.trim()
                            .orEmpty()

                    if (query.isBlank()) {

                        input.error =
                            "Enter a title or system"

                        return@setOnClickListener
                    }

                    val encodedQuery =
                        URLEncoder.encode(
                            query,
                            StandardCharsets.UTF_8.name()
                        )

                    dialog.dismiss()

                    loadLazyCategory(
                        SourceNode(
                            id = "games_search_results",
                            name = "Search: $query",
                            nodeType = "category",
                            lazyPath =
                                "/plugins/games/games?view=search&q=$encodedQuery"
                        )
                    )
                }
        }

        dialog.show()
    }

    private fun showGameDetails(
        node: SourceNode
    ) {

        val detailPath =
            node.lazyPath
                ?: return

        val host =
            getCompanionHost()

        if (host.isBlank()) {

            showCompanionSettings()

            return
        }

        statusText.text =
            "Loading ${node.name}..."

        networkExecutor.execute {

            try {

                val response =
                    httpGet(
                        "http://$host:$CONTROL_PORT$detailPath"
                    )

                val json =
                    JSONObject(
                        response
                    )

                val kind =
                    json.optString(
                        "kind",
                        "game"
                    )

                val title =
                    json.optString(
                        "title",
                        node.name
                    )

                val message =
                    when (kind) {

                        "game_session" ->
                            buildGameSessionMessage(
                                json
                            )

                        "native_stream_host" ->
                            buildNativeStreamMessage(
                                json
                            )

                        else ->
                            buildGameCatalogMessage(
                                json
                            )
                    }

                // B333: Play on TV's TVs (a handheld with the hub's casts; else none and today's page) and whose game
                val castTargets =
                    if (kind != "game_session" && kind != "native_stream_host" && castOffered &&
                        (castSwitch || castDeviceClass == Cast.HANDHELD))
                        (if (castSwitch) castReadAll(host) else castReadTargets(host, Cast.TV)) else emptyList()
                val castShowPlayOn = castSwitch && kind != "game_session" && kind != "native_stream_host"
                val castOwnedElsewhere =
                    json.optJSONObject("cast")?.let { !it.isNull("owned_here") && !it.optBoolean("owned_here") } == true
                val castOwnerName =
                    json.optJSONObject("cast")?.optString("owner_name", "").orEmpty()

                runOnUiThread {

                    val builder =
                        AlertDialog.Builder(
                            this
                        )
                            .setTitle(
                                title
                            )
                            .setMessage(
                                message
                            )
                            .setNegativeButton(
                                "Close",
                                null
                            )

                    node.artworkPath
                        ?.let { artworkPath ->

                            gameArtworkCache.get(
                                artworkPath
                            )
                        }
                        ?.let { bitmap ->

                            builder.setIcon(
                                BitmapDrawable(
                                    resources,
                                    bitmap
                                )
                            )
                        }

                    when (kind) {

                        "game_session" -> {

                            val active =
                                json.optBoolean(
                                    "active",
                                    false
                                )

                            val paused =
                                json.optBoolean(
                                    "paused",
                                    false
                                )

                            statusText.text =
                                when {
                                    active && paused ->
                                        "Game paused - Resume Playing"

                                    active ->
                                        "Game running on companion"

                                    else ->
                                        "Games ready"
                                }

                            if (
                                active &&
                                paused
                            ) {

                                builder.setPositiveButton(
                                    "Resume Playing"
                                ) { _, _ ->

                                    openNativeGameStream()
                                }

                            }

                            if (active) {

                                val activeTitle =
                                    json.optJSONObject(
                                        "game"
                                    )
                                        ?.optString(
                                            "title",
                                            "Game"
                                        )
                                        ?: "Game"

                                showGameSessionBanner(
                                    activeTitle,
                                    paused,
                                    discs = readDiscState(json)
                                )
                            }
                        }

                        "native_stream_host" -> {

                            val active =
                                json.optBoolean(
                                    "active",
                                    false
                                )

                            val ready =
                                json.optBoolean(
                                    "ready",
                                    false
                                )

                            statusText.text =
                                when {
                                    active ->
                                        "Native stream running"

                                    ready ->
                                        "Native stream ready"

                                    else ->
                                        "Native stream setup required"
                                }

                            if (ready) {

                                builder.setPositiveButton(
                                    "Open Native Alpha"
                                ) { _, _ ->

                                    openNativeGameStream()
                                }
                            }

                            if (active) {

                                builder.setNeutralButton(
                                    "Stop Native Alpha"
                                ) { _, _ ->

                                    stopNativeGameStreamHost()
                                }
                            }
                        }

                        else -> {

                            val systemName =
                                json.optString(
                                    "system_name",
                                    "Game"
                                )

                            statusText.text =
                                "Games: $systemName"

                            // D-BASE-R3c2 tile states: a live session of
                            // this title -> Resume (no prompt, no load); no
                            // live session and a recovery save for it ->
                            // the recovery prompt before any launch;
                            // otherwise the normal launch. A live session
                            // of another title is ended by the companion.
                            val liveSession =
                                json.optJSONObject(
                                    "live_session"
                                )

                            val liveHere =
                                liveSession != null &&
                                    liveSession.optString(
                                        "game_id",
                                        ""
                                    ) == node.id

                            val recoveryHere =
                                !liveHere &&
                                    liveSession == null &&
                                    json.optBoolean(
                                        "recovery_available",
                                        false
                                    )

                            if (liveHere) {

                                builder.setPositiveButton(
                                    "Resume"
                                ) { _, _ ->

                                    gameSessionTitle =
                                        liveSession
                                            ?.optString(
                                                "title",
                                                title
                                            )
                                            ?: title
                                    // B333: another device is playing it: asked first (a move when taken)
                                    if (castOwnedElsewhere && castSwitch) {
                                        castSwitchHere()                     // B346: one press, no question
                                    } else if (castOwnedElsewhere) {
                                        castAskSameTitle(node.id, title, castOwnerName)
                                    } else {
                                        openNativeGameStream()
                                    }
                                }

                            } else {

                                builder.setPositiveButton(
                                    "Launch on Companion"
                                ) { _, _ ->

                                    // B407: an automatic save waiting: Resume (the offer) beside Start Fresh
                                    if (
                                        com.safeiot.privyhub.streaming.OfferFresh.onLaunch(offerFreshOn, recoveryHere) ==
                                        com.safeiot.privyhub.streaming.OfferFresh.Launch.CHOOSE
                                    ) {

                                        offerFreshChooser(node.id, title, json.optString("recovery_saved_at", ""))

                                    } else if (recoveryHere) {

                                        recoveryPromptVisible =
                                            true

                                        showRecoveryPrompt(
                                            gameId = node.id,
                                            savedAt =
                                                json.optString(
                                                    "recovery_saved_at",
                                                    ""
                                                ),
                                            title = title
                                        )

                                    } else {

                                        showGameLaunchModeDialog(
                                            node.id,
                                            title,
                                            // B74: a set's disc count ("Start on disc…"); 0 for every other game
                                            json.optInt("discs", 0),
                                            // B80: the PCSX2 patches the hub offers for a PS2 title (none: today)
                                            jsonStrings(json.optJSONObject("ps2_patches")?.optJSONArray("available")),
                                            jsonStrings(json.optJSONObject("ps2_patches")?.optJSONArray("on"))
                                        )
                                    }
                                }
                            }

                            // B333: "Play on TV" beside Launch in Close's place (Back still closes); no TV: today's
                            if (castShowPlayOn) {
                                // B346: always there with the switch; with nobody to take it, the reasons
                                builder.setNegativeButton(Cast.playOnLabel(castTargets)) { _, _ ->
                                    if (castTargets.isEmpty()) castSay(Cast.nobodyWords(castUnable))
                                    else castChooseThen(castTargets) { target -> castSend(node.id, title, target, false) }
                                }
                            } else if (castTargets.isNotEmpty()) {
                                builder.setNegativeButton(Cast.PLAY_ON_TV) { _, _ ->
                                    castChooseThen(castTargets) { target -> castSend(node.id, title, target, false) }
                                }
                            }

                            // PrivyHub Phase A6: library-state actions live
                            // behind one stable Options affordance so the
                            // launch button remains uncluttered.
                            builder.setNeutralButton(
                                "Options"
                            ) { _, _ ->

                                showGameLibraryOptionsDialog(
                                    node,
                                    title,
                                    json
                                )
                            }
                        }
                    }

                    builder.show()
                }

            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "Failed to load game details",
                    error
                )

                runOnUiThread {

                    statusText.text =
                        "Game details unavailable"
                }
            }
        }
    }




    // PrivyHub Phase A6: persistent library-state controls. Favorites
    // are owned by the companion so they survive Android reinstalls and can
    // be shared by future PrivyHub clients.
    private fun showGameLibraryOptionsDialog(
        node: SourceNode,
        title: String,
        detailJson: JSONObject
    ) {

        val favorite =
            detailJson.optBoolean(
                "favorite",
                false
            )

        val controllerSelectable =
            detailJson.optBoolean(
                "controller_profile_selectable",
                false
            )

        val controllerLabel =
            detailJson.optString(
                "controller_profile_label",
                "Controller"
            )

        // PRIVYHUB_PHASE_A_PS1_MULTITAP_ONOFF_UI
        val multitapSelectable =
            detailJson.optBoolean(
                "ps1_multitap_selectable",
                false
            )

        val multitapEnabled =
            detailJson.optBoolean(
                "ps1_multitap_enabled",
                false
            )

        val multitapLabel =
            detailJson.optString(
                "ps1_multitap_label",
                if (multitapEnabled) {
                    "On"
                } else {
                    "Off"
                }
            )

        val playerMode =
            detailJson.optString(
                "player_mode",
                "unknown"
            )
                .trim()
                .lowercase()

        val playerModeSource =
            detailJson.optString(
                "player_mode_source",
                "unknown"
            )
                .trim()
                .lowercase()

        val maxPlayers =
            detailJson.optInt(
                "max_players",
                0
            )

        val playerLabel =
            when (playerMode) {

                "single" ->
                    "Single Player"

                "multi" ->
                    if (maxPlayers > 1) {
                        "Multiplayer ($maxPlayers)"
                    } else {
                        "Multiplayer"
                    }

                else ->
                    "Unknown"
            }

        val playerSourceLabel =
            when (playerModeSource) {

                "manual" ->
                    "Override"

                "metadata" ->
                    "Metadata"

                else ->
                    ""
            }

        val playerOption =
            if (playerSourceLabel.isBlank()) {
                "Players: $playerLabel"
            } else {
                "Players: $playerLabel - $playerSourceLabel"
            }

        val cheatFileCount =
            detailJson.optInt(
                "cheat_file_count",
                0
            )

        val modFileCount =
            detailJson.optInt(
                "mod_file_count",
                0
            )

        val options =
            mutableListOf(
                if (favorite) {
                    "Remove from Favorites"
                } else {
                    "Add to Favorites"
                },
                playerOption
            )

        val userContentIndex =
            options.size

        options.add(
            "Cheats / Mods: $cheatFileCount / $modFileCount"
        )

        val inputProfileIndex =
            options.size

        options.add(
            "Input Profile"
        )


        val controllerIndex =
            if (controllerSelectable) {

                val index =
                    options.size

                options.add(
                    "Controller: $controllerLabel"
                )

                index

            } else {
                -1
            }

        val multitapIndex =
            if (multitapSelectable) {

                val index =
                    options.size

                options.add(
                    "Multitap: $multitapLabel"
                )

                index

            } else {
                -1
            }

        AlertDialog.Builder(this)
            .setTitle(
                "$title - Options"
            )
            .setItems(
                options.toTypedArray()
            ) { _, which ->

                when {

                    which == 0 -> {

                        toggleGameFavorite(
                            node,
                            title
                        )
                    }

                    which == 1 -> {

                        showGamePlayerModeDialog(
                            node,
                            title,
                            detailJson
                        )
                    }

                    which == userContentIndex -> {

                        showGameUserContentDialog(
                            title,
                            detailJson
                        )
                    }

                    which == inputProfileIndex -> {

                        showGameInputProfileDialog(
                            node.id,
                            title
                        )
                    }


                    controllerSelectable &&
                        which == controllerIndex -> {

                        showGameControllerProfileDialog(
                            node,
                            title,
                            detailJson
                        )
                    }

                    multitapSelectable &&
                        which == multitapIndex -> {

                        showGamePs1MultitapDialog(
                            node,
                            title,
                            detailJson
                        )
                    }
                }
            }
            .setNegativeButton(
                "Cancel",
                null
            )
            .show()
    }

    // PrivyHub Phase A7.1: user-supplied cheat/mod catalog only.
    // Nothing listed by this dialog is enabled or applied yet.
    private fun showGameUserContentDialog(
        title: String,
        detailJson: JSONObject
    ) {

        val cheatFiles =
            detailJson.optJSONArray(
                "cheat_files"
            )

        val modFiles =
            detailJson.optJSONArray(
                "mod_files"
            )

        val cheatCount =
            detailJson.optInt(
                "cheat_file_count",
                cheatFiles?.length()
                    ?: 0
            )

        val modCount =
            detailJson.optInt(
                "mod_file_count",
                modFiles?.length()
                    ?: 0
            )

        val message =
            StringBuilder()
                .append(
                    "Managed user content. Cheats and supported softpatch mods can be launched from Launch on Companion."
                )
                .append(
                    "\n\nCheat files ($cheatCount):"
                )

        if (
            cheatFiles == null ||
            cheatFiles.length() == 0
        ) {

            message.append(
                "\nNone found."
            )

        } else {

            val shown =
                minOf(
                    cheatFiles.length(),
                    20
                )

            for (index in 0 until shown) {

                val item =
                    cheatFiles.optJSONObject(
                        index
                    )

                val name =
                    item
                        ?.optString(
                            "name",
                            ""
                        )
                        ?.takeIf {
                            it.isNotBlank()
                        }
                        ?: "Unnamed cheat file"

                message
                    .append(
                        "\n- "
                    )
                    .append(
                        name
                    )
            }

            if (
                cheatFiles.length() > shown
            ) {

                message
                    .append(
                        "\n- ... "
                    )
                    .append(
                        cheatFiles.length() - shown
                    )
                    .append(
                        " more"
                    )
            }
        }

        message.append(
            "\n\nMod patches ($modCount):"
        )

        if (
            modFiles == null ||
            modFiles.length() == 0
        ) {

            message.append(
                "\nNone found."
            )

        } else {

            val shown =
                minOf(
                    modFiles.length(),
                    20
                )

            for (index in 0 until shown) {

                val item =
                    modFiles.optJSONObject(
                        index
                    )

                val name =
                    item
                        ?.optString(
                            "name",
                            ""
                        )
                        ?.takeIf {
                            it.isNotBlank()
                        }
                        ?: "Unnamed mod patch"

                message
                    .append(
                        "\n- "
                    )
                    .append(
                        name
                    )
            }

            if (
                modFiles.length() > shown
            ) {

                message
                    .append(
                        "\n- ... "
                    )
                    .append(
                        modFiles.length() - shown
                    )
                    .append(
                        " more"
                    )
            }
        }

        val managedHint =
            detailJson.optString(
                "user_content_managed_hint",
                ""
            )

        val sidecarHint =
            detailJson.optString(
                "user_content_sidecar_hint",
                ""
            )

        if (
            managedHint.isNotBlank() ||
            sidecarHint.isNotBlank()
        ) {

            message.append(
                "\n\nPrivyHub locations:"
            )

            if (managedHint.isNotBlank()) {

                message
                    .append(
                        "\nManaged: "
                    )
                    .append(
                        managedHint
                    )
            }

            if (sidecarHint.isNotBlank()) {

                message
                    .append(
                        "\nBeside game: "
                    )
                    .append(
                        sidecarHint
                    )
            }
        }

        AlertDialog.Builder(this)
            .setTitle(
                "$title - Cheats / Mods"
            )
            .setMessage(
                message.toString()
            )
            .setPositiveButton(
                "Close",
                null
            )
            .show()
    }

    private fun toggleGameFavorite(
        node: SourceNode,
        title: String
    ) {

        val host =
            getCompanionHost()

        if (host.isBlank()) {

            showCompanionSettings()

            return
        }

        statusText.text =
            "Updating $title..."

        val encodedId =
            URLEncoder.encode(
                node.id,
                StandardCharsets.UTF_8.name()
            )

        networkExecutor.execute {

            try {

                val response =
                    httpPost(
                        "http://$host:$CONTROL_PORT" +
                            "/plugins/games/favorite?id=$encodedId"
                    )

                val json =
                    JSONObject(
                        response
                    )

                val favorite =
                    json.optBoolean(
                        "favorite",
                        false
                    )

                runOnUiThread {

                    statusText.text =
                        if (favorite) {
                            "Added to Favorites: $title"
                        } else {
                            "Removed from Favorites: $title"
                        }

                    // Refresh the visible Games category immediately.
                    // Reopening this game's details later fetches fresh
                    // favorite/controller metadata from the companion.
                    refreshCurrentGameLibraryView()
                }

            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "Failed to update game favorite",
                    error
                )

                runOnUiThread {

                    statusText.text =
                        "Favorite update failed"

                    AlertDialog.Builder(
                        this
                    )
                        .setTitle(
                            "Favorite update failed"
                        )
                        .setMessage(
                            error.message
                                ?: "Unknown error"
                        )
                        .setPositiveButton(
                            "OK",
                            null
                        )
                        .show()
                }
            }
        }
    }


    private fun showGamePlayerModeDialog(
        node: SourceNode,
        title: String,
        detailJson: JSONObject
    ) {

        val currentMode =
            detailJson.optString(
                "player_mode",
                "unknown"
            )
                .trim()
                .lowercase()

        val currentSource =
            detailJson.optString(
                "player_mode_source",
                "unknown"
            )
                .trim()
                .lowercase()

        val automaticLabel =
            when (currentMode) {

                "single" ->
                    if (currentSource == "metadata") {
                        "Automatic (Single Player)"
                    } else {
                        "Automatic"
                    }

                "multi" ->
                    if (currentSource == "metadata") {
                        "Automatic (Multiplayer)"
                    } else {
                        "Automatic"
                    }

                else ->
                    "Automatic"
            }

        val labels =
            arrayOf(
                automaticLabel,
                "Single Player override",
                "Multiplayer override"
            )

        val modes =
            arrayOf(
                "unknown",
                "single",
                "multi"
            )

        val checkedIndex =
            if (currentSource == "manual") {

                modes.indexOf(
                    currentMode
                )
                    .takeIf {
                        it > 0
                    }
                    ?: 0

            } else {
                0
            }

        AlertDialog.Builder(this)
            .setTitle(
                "$title - Players"
            )
            .setSingleChoiceItems(
                labels,
                checkedIndex
            ) { dialog, which ->

                dialog.dismiss()

                updateGamePlayerMode(
                    node,
                    title,
                    modes[which],
                    when (which) {
                        0 -> "Automatic"
                        1 -> "Single Player override"
                        else -> "Multiplayer override"
                    }
                )
            }
            .setNegativeButton(
                "Cancel",
                null
            )
            .show()
    }

    private fun updateGamePlayerMode(
        node: SourceNode,
        title: String,
        mode: String,
        label: String
    ) {

        val host =
            getCompanionHost()

        if (host.isBlank()) {

            showCompanionSettings()

            return
        }

        val encodedId =
            URLEncoder.encode(
                node.id,
                StandardCharsets.UTF_8.name()
            )

        val encodedMode =
            URLEncoder.encode(
                mode,
                StandardCharsets.UTF_8.name()
            )

        statusText.text =
            "Updating $title..."

        networkExecutor.execute {

            try {

                httpPost(
                    "http://$host:$CONTROL_PORT" +
                        "/plugins/games/player-mode?id=$encodedId&mode=$encodedMode"
                )

                runOnUiThread {

                    statusText.text =
                        "Players: $label - $title"

                    refreshCurrentGameLibraryView()
                }

            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "Failed to update game player mode",
                    error
                )

                runOnUiThread {

                    statusText.text =
                        "Player classification update failed"

                    AlertDialog.Builder(
                        this
                    )
                        .setTitle(
                            "Player classification failed"
                        )
                        .setMessage(
                            error.message
                                ?: "Unknown error"
                        )
                        .setPositiveButton(
                            "OK",
                            null
                        )
                        .show()
                }
            }
        }
    }

    // PrivyHub Phase A PS1 controller selector
    private fun showGameControllerProfileDialog(
        node: SourceNode,
        title: String,
        json: JSONObject
    ) {

        val options =
            json.optJSONArray(
                "controller_profile_options"
            ) ?: return

        val profileIds =
            mutableListOf<String>()

        val profileLabels =
            mutableListOf<String>()

        for (
            index in
            0 until options.length()
        ) {

            val option =
                options.optJSONObject(
                    index
                ) ?: continue

            val profileId =
                option.optString(
                    "id",
                    ""
                ).trim()

            val label =
                option.optString(
                    "label",
                    profileId
                ).trim()

            if (
                profileId.isBlank() ||
                label.isBlank()
            ) {
                continue
            }

            profileIds.add(
                profileId
            )

            profileLabels.add(
                label
            )
        }

        if (profileIds.isEmpty()) {
            return
        }

        val currentProfile =
            json.optString(
                "controller_profile",
                ""
            )

        val checkedIndex =
            profileIds.indexOf(
                currentProfile
            ).let {
                if (it >= 0) {
                    it
                } else {
                    0
                }
            }

        AlertDialog.Builder(this)
            .setTitle(
                "$title Controller"
            )
            .setSingleChoiceItems(
                profileLabels.toTypedArray(),
                checkedIndex
            ) { dialog, which ->

                if (
                    which in
                    profileIds.indices
                ) {

                    val profile =
                        profileIds[
                            which
                        ]

                    dialog.dismiss()

                    setGameControllerProfile(
                        node,
                        title,
                        profile
                    )
                }
            }
            .setNegativeButton(
                "Cancel",
                null
            )
            .show()
    }


    private fun setGameControllerProfile(
        node: SourceNode,
        title: String,
        profile: String
    ) {

        val host =
            getCompanionHost()

        if (host.isBlank()) {

            showCompanionSettings()

            return
        }

        statusText.text =
            "Updating controller..."

        networkExecutor.execute {

            try {

                val gameId =
                    URLEncoder.encode(
                        node.id,
                        "UTF-8"
                    )

                val encodedProfile =
                    URLEncoder.encode(
                        profile,
                        "UTF-8"
                    )

                val response =
                    httpPost(
                        "http://$host:$CONTROL_PORT" +
                            "/plugins/games/controller-profile" +
                            "?id=$gameId&profile=$encodedProfile"
                    )

                val result =
                    JSONObject(
                        response
                    )

                val label =
                    result.optString(
                        "label",
                        profile
                    )

                runOnUiThread {

                    statusText.text =
                        "Controller: $label"

                    showGameDetails(
                        node
                    )
                }

            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "Failed to update game controller profile",
                    error
                )

                runOnUiThread {

                    statusText.text =
                        "Controller update failed"

                    AlertDialog.Builder(
                        this
                    )
                        .setTitle(
                            "$title Controller"
                        )
                        .setMessage(
                            error.message
                                ?: "Unknown error"
                        )
                        .setPositiveButton(
                            "OK",
                            null
                        )
                        .show()
                }
            }
        }
    }


    // PRIVYHUB_PHASE_A_PS1_MULTITAP_ONOFF_UI
    private fun showGamePs1MultitapDialog(
        node: SourceNode,
        title: String,
        json: JSONObject
    ) {

        val enabled =
            json.optBoolean(
                "ps1_multitap_enabled",
                false
            )

        val labels =
            arrayOf(
                "Off",
                "On"
            )

        val checkedIndex =
            if (enabled) {
                1
            } else {
                0
            }

        AlertDialog.Builder(this)
            .setTitle(
                "$title Multitap"
            )
            .setSingleChoiceItems(
                labels,
                checkedIndex
            ) { dialog, which ->

                dialog.dismiss()

                setGamePs1Multitap(
                    node,
                    title,
                    which == 1
                )
            }
            .setNegativeButton(
                "Cancel",
                null
            )
            .show()
    }


    private fun setGamePs1Multitap(
        node: SourceNode,
        title: String,
        enabled: Boolean
    ) {

        val host =
            getCompanionHost()

        if (host.isBlank()) {
            showCompanionSettings()
            return
        }

        statusText.text =
            "Updating multitap..."

        networkExecutor.execute {

            try {

                val gameId =
                    URLEncoder.encode(
                        node.id,
                        "UTF-8"
                    )

                val response =
                    httpPost(
                        "http://$host:$CONTROL_PORT" +
                            "/plugins/games/ps1-multitap" +
                            "?id=$gameId&enabled=$enabled"
                    )

                val result =
                    JSONObject(
                        response
                    )

                val active =
                    result.optBoolean(
                        "enabled",
                        enabled
                    )

                runOnUiThread {

                    statusText.text =
                        if (active) {
                            "Multitap: On"
                        } else {
                            "Multitap: Off"
                        }

                    showGameDetails(
                        node
                    )
                }

            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "Failed to update PS1 multitap",
                    error
                )

                runOnUiThread {

                    statusText.text =
                        "Multitap update failed"

                    AlertDialog.Builder(
                        this
                    )
                        .setTitle(
                            "$title Multitap"
                        )
                        .setMessage(
                            error.message
                                ?: "Unknown error"
                        )
                        .setPositiveButton(
                            "OK",
                            null
                        )
                        .show()
                }
            }
        }
    }


    private fun buildGameCatalogMessage(
        json: JSONObject
    ): String {

        val systemName =
            json.optString(
                "system_name",
                "Unknown"
            )

        val title =
            json.optString(
                "title",
                ""
            )

        val canonicalTitle =
            json.optString(
                "canonical_title",
                ""
            )

        val metadataAvailable =
            json.optBoolean(
                "metadata_available",
                false
            )

        val details =
            StringBuilder()
                .append(
                    "System: "
                )
                .append(
                    systemName
                )

        if (
            metadataAvailable &&
            canonicalTitle.isNotBlank() &&
            canonicalTitle != title
        ) {

            details
                .append(
                    "\nCatalog title: "
                )
                .append(
                    canonicalTitle
                )
        }

        if (metadataAvailable) {

            val region =
                json.optString(
                    "region",
                    ""
                )

            val releaseYear =
                json.optInt(
                    "release_year",
                    0
                )

            val genre =
                json.optString(
                    "genre",
                    ""
                )

            val developer =
                json.optString(
                    "developer",
                    ""
                )

            val publisher =
                json.optString(
                    "publisher",
                    ""
                )

            val provider =
                json.optString(
                    "metadata_provider",
                    ""
                )

            if (region.isNotBlank()) {

                details
                    .append(
                        "\nRegion: "
                    )
                    .append(
                        region
                    )
            }

            if (releaseYear > 0) {

                details
                    .append(
                        "\nReleased: "
                    )
                    .append(
                        releaseYear
                    )
            }

            if (genre.isNotBlank()) {

                details
                    .append(
                        "\nGenre: "
                    )
                    .append(
                        genre
                    )
            }

            if (developer.isNotBlank()) {

                details
                    .append(
                        "\nDeveloper: "
                    )
                    .append(
                        developer
                    )
            }

            if (publisher.isNotBlank()) {

                details
                    .append(
                        "\nPublisher: "
                    )
                    .append(
                        publisher
                    )
            }

            if (provider.isNotBlank()) {

                val providerLabel =
                    when (
                        provider
                            .trim()
                            .lowercase()
                    ) {

                        "libretro" ->
                            "Libretro"

                        else ->
                            provider
                    }

                details
                    .append(
                        "\nMetadata: "
                    )
                    .append(
                        providerLabel
                    )
            }
        }

        val playerMode =
            json.optString(
                "player_mode",
                "unknown"
            )
                .trim()
                .lowercase()

        val playerModeSource =
            json.optString(
                "player_mode_source",
                "unknown"
            )
                .trim()
                .lowercase()

        val maxPlayers =
            json.optInt(
                "max_players",
                0
            )

        val playerLabel =
            when (playerMode) {

                "single" ->
                    if (maxPlayers == 1) {
                        "1 - Single Player"
                    } else {
                        "Single Player"
                    }

                "multi" ->
                    if (maxPlayers > 1) {
                        "Multiplayer (up to $maxPlayers players)"
                    } else {
                        "Multiplayer"
                    }

                else ->
                    "Unknown"
            }

        details
            .append(
                "\nPlayers: "
            )
            .append(
                playerLabel
            )

        when (playerModeSource) {

            "manual" ->
                details.append(
                    " (override)"
                )

            "metadata" ->
                details.append(
                    " (metadata)"
                )
        }

        val boxArtAvailable =
            json.optBoolean(
                "box_art_available",
                false
            )

        details
            .append(
                "\nBox art: "
            )
            .append(
                if (boxArtAvailable) {
                    "Local cache"
                } else {
                    "Not available"
                }
            )

        if (
            json.optBoolean(
                "user_content_catalog_only",
                false
            )
        ) {

            val cheatFileCount =
                json.optInt(
                    "cheat_file_count",
                    0
                )

            val modFileCount =
                json.optInt(
                    "mod_file_count",
                    0
                )

            details
                .append(
                    "\nCheat files: "
                )
                .append(
                    cheatFileCount
                )
                .append(
                    "\nMod patches: "
                )
                .append(
                    modFileCount
                )
        }

        val format =
            json.optString(
                "format",
                ""
            )

        val sizeBytes =
            json.optLong(
                "size_bytes",
                0L
            )

        val relativePath =
            json.optString(
                "relative_path",
                ""
            )

        if (format.isNotBlank()) {

            details
                .append(
                    "\nFormat: "
                )
                .append(
                    format.uppercase()
                )
        }

        if (sizeBytes > 0L) {

            details
                .append(
                    "\nSize: "
                )
                .append(
                    formatGameSize(
                        sizeBytes
                    )
                )
        }

        if (relativePath.isNotBlank()) {

            details
                .append(
                    "\nLibrary: "
                )
                .append(
                    relativePath
                )
        }

        val favorite =
            json.optBoolean(
                "favorite",
                false
            )

        val playCount =
            json.optInt(
                "play_count",
                0
            )

        val continueAvailable =
            json.optBoolean(
                "continue_available",
                false
            )

        details
            .append(
                "\nFavorite: "
            )
            .append(
                if (favorite) {
                    "Yes"
                } else {
                    "No"
                }
            )

        if (playCount > 0) {

            details
                .append(
                    "\nPlay count: "
                )
                .append(
                    playCount
                )
        }

        if (continueAvailable) {

            details.append(
                "\nPrivyHub save state: Available"
            )
        }

        val controllerLabel =
            json.optString(
                "controller_profile_label",
                ""
            )

        if (controllerLabel.isNotBlank()) {

            details
                .append(
                    "\nController: "
                )
                .append(
                    controllerLabel
                )
        }

        details.append(
            "\n\nLaunch starts the game on the PrivyHub companion. " +
                "Streaming uses PrivyHub's native transport."
        )

        return details.toString()
    }

    private fun buildGameSessionMessage(
        json: JSONObject
    ): String {

        val active =
            json.optBoolean(
                "active",
                false
            )

        val paused =
            json.optBoolean(
                "paused",
                false
            )

        val ready =
            json.optBoolean(
                "ready",
                false
            )

        val details =
            StringBuilder()

        details.append(
            if (
                active &&
                paused
            ) {
                "Game: PAUSED"
            } else if (active) {
                "Game: RUNNING"
            } else if (ready) {
                "Game: READY"
            } else {
                "Game: SETUP REQUIRED"
            }
        )

        val game =
            json.optJSONObject(
                "game"
            )

        if (game != null) {

            details
                .append(
                    "\nTitle: "
                )
                .append(
                    game.optString(
                        "title",
                        "Unknown"
                    )
                )

            details
                .append(
                    "\nSystem: "
                )
                .append(
                    game.optString(
                        "system_name",
                        "Unknown"
                    )
                )
        }

        if (
            !json.isNull(
                "elapsed_seconds"
            )
        ) {

            val elapsed =
                json.optLong(
                    "elapsed_seconds",
                    -1L
                )

            if (elapsed >= 0L) {

                details
                    .append(
                        "\nRuntime: "
                    )
                    .append(
                        formatTime(
                            elapsed * 1000L
                        )
                    )
            }
        }

        val streamHost =
            json.optJSONObject(
                "stream_host"
            )

        if (streamHost != null) {

            details
                .append(
                    "\nStream Host: "
                )
                .append(
                    when {
                        streamHost.optBoolean(
                            "active",
                            false
                        ) ->
                            "RUNNING"

                        streamHost.optBoolean(
                            "ready",
                            false
                        ) ->
                            "READY"

                        else ->
                            "SETUP REQUIRED"
                    }
                )
        }

        val missing =
            json.optJSONArray(
                "missing_cores"
            )

        if (
            missing != null &&
            missing.length() > 0
        ) {

            val names =
                mutableListOf<String>()

            for (
                index in
                0 until missing.length()
            ) {

                names.add(
                    missing.optString(
                        index
                    )
                )
            }

            details
                .append(
                    "\nMissing cores: "
                )
                .append(
                    names.joinToString(
                        ", "
                    )
                )
        }

        val runtimeError =
            json.optString(
                "runtime_error",
                ""
            )

        if (runtimeError.isNotBlank()) {

            details
                .append(
                    "\nEmulator error: "
                )
                .append(
                    runtimeError
                )
        }

        val message =
            json.optString(
                "message",
                ""
            )

        if (message.isNotBlank()) {

            details
                .append(
                    "\n\n"
                )
                .append(
                    message
                )
        }

        return details.toString()
    }


    private fun buildNativeStreamMessage(
        json: JSONObject
    ): String {

        val active =
            json.optBoolean(
                "active",
                false
            )

        val ready =
            json.optBoolean(
                "ready",
                false
            )

        return buildString {
            append(
                "Status: "
            )

            append(
                when {
                    active ->
                        "RUNNING"

                    ready ->
                        "READY"

                    else ->
                        "SETUP REQUIRED"
                }
            )

            append(
                "\nProfile: "
            )
            append(
                json.optInt(
                    "width",
                    1280
                )
            )
            append(
                "x"
            )
            append(
                json.optInt(
                    "height",
                    720
                )
            )
            append(
                "@"
            )
            append(
                json.optInt(
                    "fps",
                    60
                )
            )

            append(
                "\nCodec: H.264 NVENC"
            )

            append(
                "\nTransport: RTP/UDP"
            )

            append(
                "\nAudio: not implemented"
            )

            append(
                "\nController: not implemented"
            )

            val message =
                json.optString(
                    "message",
                    ""
                )

            if (message.isNotBlank()) {
                append(
                    "\n\n"
                )
                append(
                    message
                )
            }
        }
    }


    // B46: the title's last count sets the session's ports, only with the prompt on (debug.privyhub.player_prompt)
    // B54: hold-to-join's `&players_joined=N` (the title's highest joined count) replaces B46's `players_chosen`
    private fun playersChosenLaunchSuffix(gameId: String): String =
        try {
            if (!com.safeiot.privyhub.streaming.PlayerPromptFlag.fromSystem()) {
                ""
            } else {
                com.safeiot.privyhub.streaming.PlayerPrompt.gameKey(gameId)
                    ?.let { com.safeiot.privyhub.streaming.PrefsPlayerChoiceStore(this).get(it) }
                    ?.let { "&players_joined=$it" }
                    ?: ""
            }
        } catch (_: Exception) {
            ""
        }

    private fun openNativeGameStream(afterCode: Boolean = false, ownerChecked: Boolean = false) {

        // B351: with the hub's switch the owner is read again first: a stale bar never opens a stream on a game another
        // device owns (it asks Switch here instead). A launch's own open (the hub just answered it) is already checked.
        if (castSwitch && !ownerChecked) {
            castEnterAfterRead { openNativeGameStream(afterCode, ownerChecked = true) }
            return
        }

        // B352: one stream screen per start (a second opening inside one start bound ports the first holds)
        if (!castStreamOpen.open(android.os.SystemClock.uptimeMillis())) {
            Log.i(TAG, "stream open dropped: one is already opening (dropped=${castStreamOpen.dropped})")
            return
        }

        // B297: the stream screen gets the stored host, never the menu's loopback (its own gate decides the path;
        // given loopback it stopped the node on 12-02). The property absent: the same host as today.
        val host =
            if (overlayInApp) PrivyHubIdentity.effectiveHost(this, getStoredCompanionHost()) else getCompanionHost()

        if (host.isBlank()) {

            showCompanionSettings()

            return
        }

        startActivity(
            Intent(
                this,
                // G6-HM3: the handheld screen only when chosen on a touchscreen device; otherwise today's
                if (useHandheldGameScreen()) HandheldStreamActivity::class.java else NativeStreamActivity::class.java
            ).apply {
                putExtra(
                    NativeStreamActivity.EXTRA_COMPANION_HOST,
                    host
                )

                putExtra(
                    NativeStreamActivity.EXTRA_GAME_TITLE,
                    gameSessionTitle
                        ?: "Game"
                )

                // B323: RESUME on the "Could not bring the game back" message (absent on every other start)
                if (afterCode) putExtra(NativeStreamActivity.EXTRA_AFTER_CODE, true)

                // B333: the stream watches for "Moved to …" only with the hub's casts (absent: today)
                if (castOffered) putExtra(NativeStreamActivity.EXTRA_CAST_WATCH, true)
                // B346: with the hub's switch the watch reads every second (absent: today's 2 s)
                if (castSwitch) putExtra(NativeStreamActivity.EXTRA_CAST_SWITCH, true)
                // B352: a join's move id, so a stream that cannot start tells the hub at once (absent: no join)
                // only when the hub says `fail_fast` (else the answer would close the move and its 45-s bound never fire)
                if (castFailFast) castJoinMove?.let { putExtra(NativeStreamActivity.EXTRA_CAST_MOVE, it) }
                castJoinMove = null

                // D-BASE-P1: forward the diagnostic stale-output threshold
                // when the launcher was itself started with one. Absent —
                // every product launch — nothing is put and the decoder
                // uses its 60 ms default.
                val requestedStaleMs =
                    intent.getIntExtra(
                        NativeStreamActivity
                            .EXTRA_STALE_OUTPUT_MS,
                        0
                    )

                if (requestedStaleMs > 0) {
                    putExtra(
                        NativeStreamActivity
                            .EXTRA_STALE_OUTPUT_MS,
                        requestedStaleMs
                    )
                }
            }
        )
    }


    private fun stopNativeGameStreamHost() {

        val host =
            getCompanionHost()

        if (host.isBlank()) {
            return
        }

        statusText.text =
            "Stopping native stream..."

        networkExecutor.execute {

            try {

                httpPost(
                    "http://$host:$CONTROL_PORT" +
                        "/plugins/games/native-stream-stop"
                )

                runOnUiThread {

                    statusText.text =
                        "Native stream stopped"
                }

            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "Failed to stop native stream",
                    error
                )

                runOnUiThread {

                    statusText.text =
                        "Native stream stop failed"
                }
            }
        }
    }




    // PrivyHub Phase A5 follow-up: choose the initial game state before
    // performing the normal launch handoff. "Start Fresh" means the core's
    // normal boot path; it does not erase native SRAM or memory-card data.



    // PRIVYHUB_A7_PATCH_11_A7_4_SOFTPATCH_MODS_ADB_FIX
    private fun showGameExtrasMenu(
        gameId: String,
        title: String,
        discs: Int = 0,
        ps2PatchesAvailable: List<String> = emptyList(),
        ps2PatchesEnabled: List<String> = emptyList()
    ) {
        // B74: a set (discs > 1) also offers "Start on disc…"; B80: a PS2 title with a PCSX2 patch offers "Patches…";
        // every other game: today's two items
        val items = Ps2Patches.extrasItems(
            startOnDisc = DiscSafe.showStartOnDisc(discSafeOn, discs),
            patches = Ps2Patches.showEntry(ps2PatchesOn, ps2PatchesAvailable)
        )
        AlertDialog.Builder(this)
            .setTitle("Extras — $title")
            .setItems(items.toTypedArray()) { _, which ->
                when (items[which]) {
                    "Cheats" -> showGameCheatSelector(gameId, title)
                    "Mods" -> showGameModSelector(gameId, title)
                    DiscSafe.START_LABEL -> showStartDiscChooser(gameId, title, discs)
                    Ps2Patches.ENTRY_LABEL ->
                        showPs2PatchesDialog(gameId, title, ps2PatchesAvailable, ps2PatchesEnabled)
                }
            }
            .setNegativeButton("Cancel", null)
            .show()
    }

    // B80: tick the PCSX2 patches for this title; the hub remembers them for its next launch
    private fun showPs2PatchesDialog(
        gameId: String,
        title: String,
        available: List<String>,
        enabled: List<String>
    ) {
        val keys = Ps2Patches.known(available)
        val labels = keys.map { Ps2Patches.label(it) }.toTypedArray()
        val checked = BooleanArray(keys.size) { keys[it] in enabled }
        AlertDialog.Builder(this)
            .setTitle("${Ps2Patches.TITLE} — $title")
            .setMultiChoiceItems(labels, checked) { _, which, isChecked -> checked[which] = isChecked }
            .setPositiveButton(Ps2Patches.SAVE) { _, _ ->
                val host = getCompanionHost()
                if (host.isBlank()) {
                    showCompanionSettings()
                    return@setPositiveButton
                }
                val picked = keys.filterIndexed { index, _ -> checked[index] }.toSet()
                networkExecutor.execute {
                    val message = try {
                        httpPost(
                            "http://$host:$CONTROL_PORT/plugins/games/ps2-patches?" +
                                Ps2Patches.query(gameId, keys, picked)
                        )
                        Ps2Patches.SAVED
                    } catch (error: Exception) {
                        Log.e(TAG, "Failed to save PS2 patches", error)
                        "Patches not saved: ${error.message ?: "unknown error"}"
                    }
                    runOnUiThread { statusText.text = message }
                }
            }
            .setNegativeButton("Cancel", null)
            .show()
    }

    // B74: the set starts on the chosen disc (the host sets RetroArch's record; without a choice it starts on disc 1)
    private fun showStartDiscChooser(
        gameId: String,
        title: String,
        discs: Int
    ) {
        AlertDialog.Builder(this)
            .setTitle("${DiscSafe.START_TITLE} — $title")
            .setItems(DiscSafe.startChoices(discs).toTypedArray()) { _, which ->
                launchGameOnCompanion(
                    gameId = gameId,
                    title = title,
                    loadSaveAfterLaunch = false,
                    startDisc = DiscChange.discForChoice(which)
                )
            }
            .setNegativeButton("Cancel", null)
            .show()
    }

    private fun showGameModSelector(
        gameId: String,
        title: String
    ) {
        val host = getCompanionHost()
        if (host.isBlank()) {
            showCompanionSettings()
            return
        }
        statusText.text = "Loading mods for $title..."
        networkExecutor.execute {
            try {
                val profileJson = JSONObject(
                    httpPost(
                        "http://$host:$CONTROL_PORT" +
                            "/plugins/games/mod-profiles?id=$gameId"
                    )
                )
                val catalogJson = JSONObject(
                    httpPost(
                        "http://$host:$CONTROL_PORT" +
                            "/plugins/games/mod-catalog?id=$gameId"
                    )
                )
                val profiles = profileJson.optJSONArray("profiles") ?: JSONArray()
                val mods = catalogJson.optJSONArray("mods") ?: JSONArray()
                val supported = catalogJson.optBoolean("supported", false)
                val reason = catalogJson.optString("reason", "")
                val managedDirectory = catalogJson.optString("managed_directory", "")
                runOnUiThread {
                    statusText.text = "Games ready"
                    if (!supported) {
                        AlertDialog.Builder(this)
                            .setTitle("Mods unavailable")
                            .setMessage(
                                if (reason == "core_softpatching_unsupported") {
                                    "The configured core for this system does not support RetroArch softpatching."
                                } else {
                                    "Softpatch mods are unavailable for this game."
                                }
                            )
                            .setPositiveButton("OK", null)
                            .show()
                    } else if (profiles.length() <= 0 && mods.length() <= 0) {
                        AlertDialog.Builder(this)
                            .setTitle("Mods")
                            .setMessage(
                                "No IPS/BPS/UPS/XDelta mods were found.\n\n" +
                                    "Managed folder:\n$managedDirectory"
                            )
                            .setPositiveButton("OK", null)
                            .show()
                    } else {
                        showGameModProfileMenu(gameId, title, profiles, mods)
                    }
                }
            } catch (error: Exception) {
                Log.e(TAG, "Failed to load game mods", error)
                runOnUiThread {
                    statusText.text = "Mod catalog unavailable"
                    AlertDialog.Builder(this)
                        .setTitle("Mods unavailable")
                        .setMessage(error.message ?: "Unknown error")
                        .setPositiveButton("OK", null)
                        .show()
                }
            }
        }
    }

    private fun showGameModProfileMenu(
        gameId: String,
        title: String,
        profiles: JSONArray,
        mods: JSONArray
    ) {
        val labels = mutableListOf<String>()
        val profileObjects = mutableListOf<JSONObject>()
        for (index in 0 until profiles.length()) {
            val profile = profiles.optJSONObject(index) ?: continue
            val filename = profile.optString("filename", "").trim()
            val modIndex = profile.optInt("mod_index", -1)
            if (filename.isBlank() || modIndex < 0) continue
            val occupied = profile.optJSONArray("occupied_slots") ?: JSONArray()
            val slots = mutableListOf<Int>()
            for (slotIndex in 0 until occupied.length()) {
                val slot = occupied.optInt(slotIndex, -1)
                if (slot > 0) slots.add(slot)
            }
            val suffix = when {
                slots.size == 1 -> " — Slot ${slots[0]}"
                slots.size > 1 -> " — Slots ${slots.joinToString(", ")}"
                profile.optBoolean("persistent_save_present", false) -> " — Game save present"
                else -> " — No state saves"
            }
            labels.add("Mod: $filename$suffix")
            profileObjects.add(profile)
        }
        if (mods.length() > 0) labels.add("New Mod Session")
        if (labels.isEmpty()) {
            AlertDialog.Builder(this)
                .setTitle("Mods")
                .setMessage("No usable mod profiles or patch files are available.")
                .setPositiveButton("OK", null)
                .show()
            return
        }
        AlertDialog.Builder(this)
            .setTitle("Mods — $title")
            .setItems(labels.toTypedArray()) { _, which ->
                if (which < profileObjects.size) {
                    showExistingGameModProfileDialog(
                        gameId = gameId,
                        title = title,
                        profile = profileObjects[which]
                    )
                } else {
                    showGameModEntryDialog(gameId, title, mods)
                }
            }
            .setNegativeButton("Cancel", null)
            .show()
    }

    private fun showExistingGameModProfileDialog(
        gameId: String,
        title: String,
        profile: JSONObject
    ) {
        val modIndex = profile.optInt("mod_index", -1)
        val filename = profile.optString("filename", "").trim()
        if (modIndex < 0 || filename.isBlank()) {
            AlertDialog.Builder(this)
                .setTitle("Mod profile unavailable")
                .setMessage("This saved mod profile cannot be reconstructed safely.")
                .setPositiveButton("OK", null)
                .show()
            return
        }
        val profileLabel = "Mod: $filename"
        val occupied = profile.optJSONArray("occupied_slots") ?: JSONArray()
        val slots = mutableListOf<Int>()
        for (index in 0 until occupied.length()) {
            val slot = occupied.optInt(index, -1)
            if (slot > 0) slots.add(slot)
        }
        val details = StringBuilder()
            .append(profileLabel)
            .append("\nFormat: ")
            .append(profile.optString("format", "").uppercase())
            .append("\nSave states: ")
            .append(if (slots.isEmpty()) "None" else slots.joinToString(", ") { "Slot $it" })
            .append("\nPersistent game save: ")
            .append(if (profile.optBoolean("persistent_save_present", false)) "Present" else "None detected")
        val builder = AlertDialog.Builder(this)
            .setTitle("Existing Mod Profile")
            .setMessage(details.toString())
            .setPositiveButton("Start Fresh") { _, _ ->
                launchGameOnCompanion(
                    gameId = gameId,
                    title = title,
                    loadSaveAfterLaunch = false,
                    cheatProfileLabel = profileLabel,
                    modIndex = modIndex
                )
            }
            .setNeutralButton("Cancel", null)
        if (slots.isNotEmpty()) {
            builder.setNegativeButton("Load Save") { _, _ ->
                launchGameOnCompanion(
                    gameId = gameId,
                    title = title,
                    loadSaveAfterLaunch = true,
                    cheatProfileLabel = profileLabel,
                    modIndex = modIndex
                )
            }
        }
        builder.show()
    }

    private fun showGameModEntryDialog(
        gameId: String,
        title: String,
        mods: JSONArray
    ) {
        if (mods.length() <= 0) return
        val usable = mutableListOf<JSONObject>()
        val labels = mutableListOf<String>()
        for (index in 0 until mods.length()) {
            val mod = mods.optJSONObject(index) ?: continue
            val modIndex = mod.optInt("mod_index", -1)
            val filename = mod.optString("filename", "").trim()
            if (modIndex < 0 || filename.isBlank()) continue
            usable.add(mod)
            val format = mod.optString("format", "").uppercase()
            labels.add(if (format.isBlank()) filename else "$filename ($format)")
        }
        if (usable.isEmpty()) return
        AlertDialog.Builder(this)
            .setTitle("New Mod Session — $title")
            .setItems(labels.toTypedArray()) { _, which ->
                val mod = usable[which]
                val modIndex = mod.optInt("mod_index", -1)
                val filename = mod.optString("filename", "Mod")
                val profileLabel = "Mod: $filename"
                AlertDialog.Builder(this)
                    .setTitle("Start $profileLabel?")
                    .setMessage(
                        "This launches an isolated mod profile. Normal saves and cheat profiles are not modified."
                    )
                    .setPositiveButton("Start Mod Session") { _, _ ->
                        launchGameOnCompanion(
                            gameId = gameId,
                            title = title,
                            loadSaveAfterLaunch = false,
                            cheatProfileLabel = profileLabel,
                            modIndex = modIndex
                        )
                    }
                    .setNegativeButton("Cancel", null)
                    .show()
            }
            .setNegativeButton("Cancel", null)
            .show()
    }

    // PRIVYHUB_A7_PATCH_10V3_ANDROID_CHEAT_GUI
        // PRIVYHUB_A7_PATCH_10V4_EXISTING_CHEAT_PROFILES
    private fun showGameCheatSelector(
        gameId: String,
        title: String
    ) {
        val host = getCompanionHost()
        if (host.isBlank()) {
            showCompanionSettings()
            return
        }

        statusText.text = "Loading cheat profiles for $title..."
        networkExecutor.execute {
            try {
                val profileResponse = httpPost(
                    "http://$host:$CONTROL_PORT" +
                        "/plugins/games/cheat-profiles?id=$gameId"
                )
                val catalogResponse = httpPost(
                    "http://$host:$CONTROL_PORT" +
                        "/plugins/games/cheat-catalog?id=$gameId"
                )
                val profileJson = JSONObject(profileResponse)
                val catalogJson = JSONObject(catalogResponse)
                val profiles = profileJson.optJSONArray("profiles") ?: JSONArray()
                val sources = catalogJson.optJSONArray("sources") ?: JSONArray()

                runOnUiThread {
                    statusText.text = "Games ready"
                    if (profiles.length() <= 0 && sources.length() <= 0) {
                        AlertDialog.Builder(this)
                            .setTitle("Cheats")
                            .setMessage("No validated cheats are available for this game.")
                            .setPositiveButton("OK", null)
                            .show()
                    } else {
                        showGameCheatProfileMenu(
                            gameId = gameId,
                            title = title,
                            profiles = profiles,
                            sources = sources
                        )
                    }
                }
            } catch (error: Exception) {
                Log.e(TAG, "Failed to load game cheat profiles", error)
                runOnUiThread {
                    statusText.text = "Cheat profiles unavailable"
                    AlertDialog.Builder(this)
                        .setTitle("Cheats unavailable")
                        .setMessage(error.message ?: "Unknown error")
                        .setPositiveButton("OK", null)
                        .show()
                }
            }
        }
    }

    private fun showGameCheatProfileMenu(
        gameId: String,
        title: String,
        profiles: JSONArray,
        sources: JSONArray
    ) {
        val labels = mutableListOf<String>()
        val profileObjects = mutableListOf<JSONObject>()

        for (index in 0 until profiles.length()) {
            val profile = profiles.optJSONObject(index) ?: continue
            val enabled = profile.optJSONArray("enabled_cheats") ?: JSONArray()
            val descriptions = mutableListOf<String>()
            for (entryIndex in 0 until enabled.length()) {
                val description = enabled
                    .optJSONObject(entryIndex)
                    ?.optString("description", "")
                    ?.trim()
                    .orEmpty()
                if (description.isNotBlank()) {
                    descriptions.add(description)
                }
            }
            if (descriptions.isEmpty()) {
                continue
            }

            val profileLabel = GameCheatUiState.buildProfileLabel(descriptions)
            val occupied = profile.optJSONArray("occupied_slots") ?: JSONArray()
            val slotNumbers = mutableListOf<Int>()
            for (slotIndex in 0 until occupied.length()) {
                val slot = occupied.optInt(slotIndex, -1)
                if (slot > 0) {
                    slotNumbers.add(slot)
                }
            }
            val suffix = when {
                slotNumbers.size == 1 -> " — Slot ${slotNumbers[0]}"
                slotNumbers.size > 1 -> " — Slots ${slotNumbers.joinToString(", ")}"
                profile.optBoolean("persistent_save_present", false) -> " — Game save present"
                else -> " — No state saves"
            }
            labels.add(profileLabel + suffix)
            profileObjects.add(profile)
        }

        if (sources.length() > 0) {
            labels.add("New Cheat Session")
        }

        if (labels.isEmpty()) {
            AlertDialog.Builder(this)
                .setTitle("Cheats")
                .setMessage("No usable cheat profiles or validated cheat sources are available.")
                .setPositiveButton("OK", null)
                .show()
            return
        }

        AlertDialog.Builder(this)
            .setTitle("Cheats — $title")
            .setItems(labels.toTypedArray()) { _, which ->
                if (which < profileObjects.size) {
                    showExistingGameCheatProfileDialog(
                        gameId = gameId,
                        title = title,
                        profile = profileObjects[which]
                    )
                } else {
                    showGameCheatSourceDialog(gameId, title, sources)
                }
            }
            .setNegativeButton("Cancel", null)
            .show()
    }

    private fun showExistingGameCheatProfileDialog(
        gameId: String,
        title: String,
        profile: JSONObject
    ) {
        val sourceIndex = profile.optInt("source_index", -1)
        val rawIndexes = profile.optJSONArray("enabled_cheat_indexes") ?: JSONArray()
        val enabledIndexes = mutableListOf<Int>()
        for (index in 0 until rawIndexes.length()) {
            val value = rawIndexes.optInt(index, -1)
            if (value >= 0) {
                enabledIndexes.add(value)
            }
        }

        val enabled = profile.optJSONArray("enabled_cheats") ?: JSONArray()
        val descriptions = mutableListOf<String>()
        for (index in 0 until enabled.length()) {
            val description = enabled
                .optJSONObject(index)
                ?.optString("description", "")
                ?.trim()
                .orEmpty()
            if (description.isNotBlank()) {
                descriptions.add(description)
            }
        }

        if (sourceIndex < 0 || enabledIndexes.isEmpty() || descriptions.isEmpty()) {
            AlertDialog.Builder(this)
                .setTitle("Cheat profile unavailable")
                .setMessage("This saved cheat profile is incomplete and cannot be launched safely.")
                .setPositiveButton("OK", null)
                .show()
            return
        }

        val profileLabel = GameCheatUiState.buildProfileLabel(descriptions)
        val occupied = profile.optJSONArray("occupied_slots") ?: JSONArray()
        val occupiedSlots = mutableListOf<Int>()
        for (index in 0 until occupied.length()) {
            val slot = occupied.optInt(index, -1)
            if (slot > 0) {
                occupiedSlots.add(slot)
            }
        }

        val details = StringBuilder()
            .append(profileLabel)
            .append("\nSource: ")
            .append(profile.optString("source_filename", "Validated cheat source"))
            .append("\nSave states: ")
            .append(
                if (occupiedSlots.isEmpty()) {
                    "None"
                } else {
                    occupiedSlots.joinToString(", ") { "Slot $it" }
                }
            )
            .append("\nPersistent game save: ")
            .append(
                if (profile.optBoolean("persistent_save_present", false)) {
                    "Present"
                } else {
                    "None detected"
                }
            )

        val builder = AlertDialog.Builder(this)
            .setTitle("Existing Cheat Profile")
            .setMessage(details.toString())
            .setPositiveButton("Start Fresh") { _, _ ->
                launchGameOnCompanion(
                    gameId = gameId,
                    title = title,
                    loadSaveAfterLaunch = false,
                    cheatSourceIndex = sourceIndex,
                    cheatEnabledIndexes = enabledIndexes,
                    cheatProfileLabel = profileLabel
                )
            }
            .setNeutralButton("Cancel", null)

        if (occupiedSlots.isNotEmpty()) {
            builder.setNegativeButton("Load Save") { _, _ ->
                launchGameOnCompanion(
                    gameId = gameId,
                    title = title,
                    loadSaveAfterLaunch = true,
                    cheatSourceIndex = sourceIndex,
                    cheatEnabledIndexes = enabledIndexes,
                    cheatProfileLabel = profileLabel
                )
            }
        }

        builder.show()
    }

    private fun showGameCheatSourceDialog(
        gameId: String,
        title: String,
        sources: JSONArray
    ) {
        if (sources.length() == 1) {
            showGameCheatEntryDialog(gameId, title, sources.getJSONObject(0))
            return
        }

        var selectedSource = 0
        val labels = Array(sources.length()) { index ->
            val source = sources.getJSONObject(index)
            val filename = source.optString("filename", "Cheat source ${index + 1}")
            val count = source.optJSONArray("entries")?.length() ?: 0
            "$filename ($count cheats)"
        }

        AlertDialog.Builder(this)
            .setTitle("Cheat source — $title")
            .setSingleChoiceItems(labels, 0) { _, which -> selectedSource = which }
            .setPositiveButton("Next") { _, _ ->
                showGameCheatEntryDialog(
                    gameId,
                    title,
                    sources.getJSONObject(selectedSource)
                )
            }
            .setNegativeButton("Cancel", null)
            .show()
    }

    private fun showGameCheatEntryDialog(
        gameId: String,
        title: String,
        source: JSONObject
    ) {
        val sourceIndex = source.optInt("source_index", -1)
        val entries = source.optJSONArray("entries") ?: JSONArray()
        if (sourceIndex < 0 || entries.length() <= 0) {
            AlertDialog.Builder(this)
                .setTitle("Cheats unavailable")
                .setMessage("This cheat source has no selectable entries.")
                .setPositiveButton("OK", null)
                .show()
            return
        }

        // B84: PrivyHub's own picker (Launch at the top, a filter, sections); debug.privyhub.cheat_picker=0 = this dialog
        if (com.safeiot.privyhub.streaming.CheatPicker.fromSystem()) {
            showCheatPickerScreen(gameId, title, sourceIndex, entries)
            return
        }

        val labels = Array(entries.length()) { index ->
            entries.getJSONObject(index).optString("description", "Cheat ${index + 1}")
        }
        val indexes = IntArray(entries.length()) { index ->
            entries.getJSONObject(index).optInt("index", -1)
        }
        val checked = BooleanArray(entries.length())

        AlertDialog.Builder(this)
            .setTitle("Cheats — $title")
            .setMultiChoiceItems(labels, checked) { _, which, enabled ->
                checked[which] = enabled
            }
            .setPositiveButton("Launch Cheat Session") { _, _ ->
                val selectedIndexes = mutableListOf<Int>()
                val selectedDescriptions = mutableListOf<String>()
                for (index in checked.indices) {
                    if (checked[index] && indexes[index] >= 0) {
                        selectedIndexes.add(indexes[index])
                        selectedDescriptions.add(labels[index])
                    }
                }

                if (selectedIndexes.isEmpty()) {
                    AlertDialog.Builder(this)
                        .setTitle("No cheats selected")
                        .setMessage("Select at least one cheat, or use Start Fresh for a normal session.")
                        .setPositiveButton("OK", null)
                        .show()
                } else {
                    val profileLabel =
                        GameCheatUiState.buildProfileLabel(selectedDescriptions)
                    launchGameOnCompanion(
                        gameId = gameId,
                        title = title,
                        loadSaveAfterLaunch = false,
                        cheatSourceIndex = sourceIndex,
                        cheatEnabledIndexes = selectedIndexes,
                        cheatProfileLabel = profileLabel
                    )
                }
            }
            .setNegativeButton("Cancel", null)
            .show()
    }

    // B84: the cheat picker as PrivyHub's own screen. The model (streaming/CheatPicker.kt) holds the rows, the focus, the
    // keys, the filter, the sections and the selection; this view draws the fixed bar and filter row and a recycled list.
    private fun showCheatPickerScreen(
        gameId: String,
        title: String,
        sourceIndex: Int,
        entries: JSONArray
    ) {
        val picker = com.safeiot.privyhub.streaming.CheatPicker
        val list = ArrayList<com.safeiot.privyhub.streaming.CheatEntry>(entries.length())
        for (i in 0 until entries.length()) {
            val e = entries.optJSONObject(i) ?: continue
            val index = e.optInt("index", -1)
            if (index < 0) continue
            list.add(
                com.safeiot.privyhub.streaming.CheatEntry(
                    index = index,
                    label = e.optString("description", "Cheat ${i + 1}"),
                    group = picker.groupOf(e.optString("group", "")),
                    variantOf = if (e.has("variant_of") && !e.isNull("variant_of")) e.optInt("variant_of") else null
                )
            )
        }
        val model = com.safeiot.privyhub.streaming.CheatPickerModel(list)
        val dialog = android.app.Dialog(this, android.R.style.Theme_Black_NoTitleBar_Fullscreen)
        val focusColor = 0xFF2E5C8A.toInt()
        val root = android.widget.LinearLayout(this).apply {
            orientation = android.widget.LinearLayout.VERTICAL
            setPadding(40, 24, 40, 16)
        }
        val heading = TextView(this).apply { text = "Cheats — $title"; textSize = 20f }
        val bar = android.widget.LinearLayout(this).apply { orientation = android.widget.LinearLayout.HORIZONTAL }
        val launchButton = TextView(this).apply { text = picker.LAUNCH; textSize = 19f; setPadding(24, 12, 24, 12) }
        val cancelButton = TextView(this).apply { text = picker.CANCEL; textSize = 19f; setPadding(24, 12, 24, 12) }
        val countLine = TextView(this).apply { textSize = 17f; setPadding(24, 12, 24, 12) }
        bar.addView(launchButton)
        bar.addView(cancelButton)
        bar.addView(countLine)
        val filterRow = android.widget.LinearLayout(this).apply { orientation = android.widget.LinearLayout.HORIZONTAL }
        val filterEdit = android.widget.EditText(this).apply {
            hint = picker.FILTER_HINT
            setSingleLine(true)
            isFocusable = false
            isFocusableInTouchMode = false
        }
        val selectedOnlyText = TextView(this).apply { textSize = 17f; setPadding(24, 12, 24, 12) }
        filterRow.addView(filterEdit, android.widget.LinearLayout.LayoutParams(0, android.view.ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
        filterRow.addView(selectedOnlyText)
        val hint = TextView(this).apply { text = picker.HINT; textSize = 14f; setPadding(8, 4, 8, 8) }
        val listView = android.widget.ListView(this).apply {
            isFocusable = false
            itemsCanFocus = false
            divider = null
        }
        val adapter = object : android.widget.BaseAdapter() {
            override fun getCount(): Int = (model.rows.size - 2).coerceAtLeast(0)
            override fun getItem(position: Int): Any = model.rows[position + 2]
            override fun getItemId(position: Int): Long = position.toLong()
            override fun getView(position: Int, convertView: android.view.View?, parent: android.view.ViewGroup?): android.view.View {
                val view = (convertView as? TextView) ?: TextView(this@MainActivity).apply {
                    textSize = 18f
                    setPadding(16, 10, 16, 10)
                }
                val row = model.rows[position + 2]
                view.text = model.text(row)
                view.setTypeface(null, if (row is com.safeiot.privyhub.streaming.PickerRow.Header) android.graphics.Typeface.BOLD else android.graphics.Typeface.NORMAL)
                view.setBackgroundColor(if (model.focus == position + 2) focusColor else 0)
                return view
            }
        }
        listView.adapter = adapter
        root.addView(heading)
        root.addView(bar)
        root.addView(filterRow)
        root.addView(hint)
        root.addView(listView, android.widget.LinearLayout.LayoutParams(android.view.ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f))
        dialog.setContentView(root)

        var editing = false
        fun redraw() {
            launchButton.setBackgroundColor(if (model.focus == 0 && model.barButton == 0) focusColor else 0)
            cancelButton.setBackgroundColor(if (model.focus == 0 && model.barButton == 1) focusColor else 0)
            countLine.text = picker.selectedLine(model.selectedCount)
            filterRow.setBackgroundColor(if (model.focus == 1) focusColor else 0)
            selectedOnlyText.text = (if (model.selectedOnly) "☑ " else "☐ ") + picker.SELECTED_ONLY
            adapter.notifyDataSetChanged()
            val pos = model.focus - 2
            if (pos >= 0) {
                val first = listView.firstVisiblePosition
                val last = listView.lastVisiblePosition
                if (last > first) model.pageSize = (last - first).coerceAtLeast(1)
                if (pos < first || pos > last || last < 0) listView.setSelection((pos - model.pageSize / 2).coerceAtLeast(0))
            } else {
                listView.setSelection(0)
            }
        }
        fun launch() {
            val chosen = model.selection()
            if (chosen.isEmpty()) {
                AlertDialog.Builder(this)
                    .setTitle("No cheats selected")
                    .setMessage("Select at least one cheat, or use Start Fresh for a normal session.")
                    .setPositiveButton("OK", null)
                    .show()
                return
            }
            dialog.dismiss()
            launchGameOnCompanion(
                gameId = gameId,
                title = title,
                loadSaveAfterLaunch = false,
                cheatSourceIndex = sourceIndex,
                cheatEnabledIndexes = chosen.map { it.index },
                cheatProfileLabel = GameCheatUiState.buildProfileLabel(chosen.map { it.label })
            )
        }
        fun stopEditing() {
            editing = false
            filterEdit.isFocusable = false
            filterEdit.isFocusableInTouchMode = false
            val imm = getSystemService(android.content.Context.INPUT_METHOD_SERVICE) as android.view.inputmethod.InputMethodManager
            imm.hideSoftInputFromWindow(filterEdit.windowToken, 0)
        }
        filterEdit.addTextChangedListener(object : android.text.TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) {}
            override fun afterTextChanged(s: android.text.Editable?) {
                model.setFilter(s?.toString().orEmpty())
                redraw()
            }
        })
        filterEdit.setOnEditorActionListener { _, _, _ -> stopEditing(); model.onKey(com.safeiot.privyhub.streaming.PickerKey.DOWN); redraw(); true }
        dialog.setOnKeyListener { _, keyCode, event ->
            if (event.action != android.view.KeyEvent.ACTION_DOWN) return@setOnKeyListener false
            val key = com.safeiot.privyhub.streaming.CheatPickerModel.keyOf(keyCode)
            if (editing) {
                // the keyboard owns the keys while the filter is typed; Down or Back leaves it
                if (key == com.safeiot.privyhub.streaming.PickerKey.DOWN || key == com.safeiot.privyhub.streaming.PickerKey.BACK) {
                    stopEditing()
                    if (key == com.safeiot.privyhub.streaming.PickerKey.DOWN) model.onKey(key)
                    redraw()
                    return@setOnKeyListener true
                }
                return@setOnKeyListener false
            }
            if (key == com.safeiot.privyhub.streaming.PickerKey.OTHER) return@setOnKeyListener false
            when (model.onKey(key)) {
                com.safeiot.privyhub.streaming.PickerAction.LAUNCH -> launch()
                com.safeiot.privyhub.streaming.PickerAction.CANCEL -> dialog.dismiss()
                com.safeiot.privyhub.streaming.PickerAction.EDIT_FILTER -> {
                    editing = true
                    filterEdit.isFocusable = true
                    filterEdit.isFocusableInTouchMode = true
                    filterEdit.requestFocus()
                    val imm = getSystemService(android.content.Context.INPUT_METHOD_SERVICE) as android.view.inputmethod.InputMethodManager
                    imm.showSoftInput(filterEdit, android.view.inputmethod.InputMethodManager.SHOW_IMPLICIT)
                }
                com.safeiot.privyhub.streaming.PickerAction.NONE -> {}
            }
            redraw()
            true
        }
        launchButton.setOnClickListener { launch() }
        cancelButton.setOnClickListener { dialog.dismiss() }
        listView.setOnItemClickListener { _, _, position, _ ->
            val row = model.rows.getOrNull(position + 2)
            if (row is com.safeiot.privyhub.streaming.PickerRow.Item) model.toggle(row.entry.index)
            if (row is com.safeiot.privyhub.streaming.PickerRow.Header && model.filter.isBlank() && !model.selectedOnly) model.toggleSection(row.group)
            redraw()
        }
        dialog.setOnShowListener { redraw() }
        dialog.show()
    }

    // PRIVYHUB_A8_PATCH_03_ANDROID_INPUT_PROFILE_EDITOR
    private fun inputProfileQuery(
        values: Map<String, String>
    ): String {

        return values.entries.joinToString("&") { entry ->

            URLEncoder.encode(
                entry.key,
                StandardCharsets.UTF_8.name()
            ) +
                "=" +
                URLEncoder.encode(
                    entry.value,
                    StandardCharsets.UTF_8.name()
                )
        }
    }


    private fun postInputProfileAction(
        action: String,
        values: Map<String, String>
    ): JSONObject {

        val host =
            getCompanionHost()

        if (host.isBlank()) {

            throw IllegalStateException(
                "Companion host is not configured."
            )
        }

        val query =
            inputProfileQuery(
                values
            )

        return JSONObject(
            httpPost(
                "http://$host:$CONTROL_PORT" +
                    "/plugins/games/$action?$query"
            )
        )
    }


    private fun inputProfileStrings(
        array: JSONArray?
    ): List<String> {

        if (array == null) {
            return emptyList()
        }

        val values =
            mutableListOf<String>()

        for (index in 0 until array.length()) {

            val value =
                array.optString(
                    index,
                    ""
                )
                    .trim()
                    .lowercase()

            if (value.isNotBlank()) {
                values.add(value)
            }
        }

        return values
    }


    // PRIVYHUB_PHASE_A_FOUR_PLAYER_A8_PROFILE_EXTENSION
    private fun inputProfilePlayers(
        payload: JSONObject
    ): List<String> {

        return inputProfileStrings(
            payload.optJSONObject(
                "capabilities"
            )
                ?.optJSONArray(
                    "players"
                )
        )
    }


    private fun inputProfilePlayerLabel(
        player: String
    ): String {

        val normalized =
            player.trim()
                .lowercase()

        val number =
            normalized.removePrefix(
                "player"
            )
                .toIntOrNull()

        return if (
            number != null &&
            normalized == "player$number"
        ) {
            "Player $number"
        } else {
            player
        }
    }


    private fun inputProfileTargetLabel(
        target: String
    ): String {

        return when (
            target.trim().lowercase()
        ) {

            "up" -> "D-pad Up"
            "down" -> "D-pad Down"
            "left" -> "D-pad Left"
            "right" -> "D-pad Right"
            "a" -> "A"
            "b" -> "B"
            "x" -> "X"
            "y" -> "Y"
            "l" -> "LB"
            "r" -> "RB"
            "l2" -> "LT"
            "r2" -> "RT"
            "l3" -> "L3"
            "r3" -> "R3"
            "select" -> "Back"
            "start" -> "Start"
            "left_stick_left" -> "Left Stick Left"
            "left_stick_right" -> "Left Stick Right"
            "left_stick_up" -> "Left Stick Up"
            "left_stick_down" -> "Left Stick Down"
            "right_stick_left" -> "Right Stick Left"
            "right_stick_right" -> "Right Stick Right"
            "right_stick_up" -> "Right Stick Up"
            "right_stick_down" -> "Right Stick Down"
            else -> target
        }
    }

    private fun inputProfileSourceLabel(
        source: String
    ): String {

        return when (
            source.trim().lowercase()
        ) {

            "up" -> "D-pad Up"
            "down" -> "D-pad Down"
            "left" -> "D-pad Left"
            "right" -> "D-pad Right"
            "a" -> "A"
            "b" -> "B"
            "x" -> "X"
            "y" -> "Y"
            "l" -> "LB"
            "r" -> "RB"
            "l2" -> "LT"
            "r2" -> "RT"
            "l3" -> "L3"
            "r3" -> "R3"
            "select" -> "Back"
            "start" -> "Start"
            "left_stick_left" -> "Left Stick Left"
            "left_stick_right" -> "Left Stick Right"
            "left_stick_up" -> "Left Stick Up"
            "left_stick_down" -> "Left Stick Down"
            "right_stick_left" -> "Right Stick Left"
            "right_stick_right" -> "Right Stick Right"
            "right_stick_up" -> "Right Stick Up"
            "right_stick_down" -> "Right Stick Down"
            else -> source
        }
    }

    private fun inputProfileMappingCopy(
        profile: JSONObject
    ): JSONObject {

        val existing =
            profile.optJSONObject(
                "mapping"
            )

        return if (existing == null) {
            JSONObject()
        } else {
            JSONObject(
                existing.toString()
            )
        }
    }


    // PRIVYHUB_A8_PATCH_03V4_COMPLETE_DIRECTIONAL_EDITOR
    // PRIVYHUB_A8_PATCH_03V5_EDITOR_UI_REACHABILITY
    private fun inputProfileEditorTargets(
        payload: JSONObject
    ): List<String> {

        return inputProfileStrings(
            payload.optJSONObject(
                "capabilities"
            )
                ?.optJSONArray(
                    "editor_targets"
                )
        )
    }


    private fun inputProfileEditorSources(
        payload: JSONObject
    ): List<String> {

        return inputProfileStrings(
            payload.optJSONObject(
                "capabilities"
            )
                ?.optJSONArray(
                    "editor_sources"
                )
        )
    }


    private fun inputProfileEditorDefaultMapping(
        payload: JSONObject
    ): LinkedHashMap<String, String> {

        val targets =
            inputProfileEditorTargets(
                payload
            )

        val sources =
            inputProfileEditorSources(
                payload
            )

        val rawDefault =
            payload.optJSONObject(
                "capabilities"
            )
                ?.optJSONObject(
                    "editor_default_mapping"
                )
                ?: throw IllegalStateException(
                    "Companion did not provide the default directional mapping."
                )

        if (
            targets.isEmpty() ||
            sources.isEmpty() ||
            targets.size != sources.size
        ) {

            throw IllegalStateException(
                "Companion directional input capabilities are incomplete."
            )
        }

        val result =
            linkedMapOf<String, String>()

        for (target in targets) {

            val source =
                rawDefault.optString(
                    target,
                    ""
                )
                    .trim()
                    .lowercase()

            if (source !in sources) {

                throw IllegalStateException(
                    "Default input mapping is invalid for $target."
                )
            }

            result[target] = source
        }

        if (
            result.values.toSet().size !=
            sources.size
        ) {

            throw IllegalStateException(
                "Default input mapping is not one-to-one."
            )
        }

        return result
    }


    private fun inputProfileMappingJson(
        mapping: Map<String, String>
    ): JSONObject {

        val result = JSONObject()

        for ((target, source) in mapping) {
            result.put(
                target,
                source
            )
        }

        return result
    }


    private fun inputProfileCompleteDefaultJson(
        payload: JSONObject
    ): JSONObject {

        val defaultMapping =
            inputProfileEditorDefaultMapping(
                payload
            )

        val players =
            inputProfilePlayers(
                payload
            )

        if (players.isEmpty()) {
            throw IllegalStateException(
                "Companion did not provide supported input-profile players."
            )
        }

        val result =
            JSONObject()

        for (player in players) {
            result.put(
                player,
                inputProfileMappingJson(
                    defaultMapping
                )
            )
        }

        return result
    }

    private fun inputProfileWorkingPlayerMapping(
        profile: JSONObject,
        payload: JSONObject,
        player: String
    ): LinkedHashMap<String, String> {

        val working =
            inputProfileEditorDefaultMapping(
                payload
            )

        val rawPlayer =
            profile.optJSONObject(
                "mapping"
            )
                ?.optJSONObject(
                    player
                )
                ?: return working

        for (target in working.keys.toList()) {

            if (rawPlayer.has(target)) {

                working[target] =
                    rawPlayer.optString(
                        target,
                        ""
                    )
                        .trim()
                        .lowercase()
            }
        }

        val legacyAxes =
            mapOf(
                "left_x" to Pair(
                    "left_stick_left",
                    "left_stick_right"
                ),
                "left_y" to Pair(
                    "left_stick_up",
                    "left_stick_down"
                ),
                "right_x" to Pair(
                    "right_stick_left",
                    "right_stick_right"
                ),
                "right_y" to Pair(
                    "right_stick_up",
                    "right_stick_down"
                )
            )

        for ((legacyTarget, targetPair) in legacyAxes) {

            if (!rawPlayer.has(legacyTarget)) {
                continue
            }

            val legacySource =
                rawPlayer.optString(
                    legacyTarget,
                    ""
                )
                    .trim()
                    .lowercase()

            val sourcePair =
                legacyAxes[
                    legacySource
                ]
                    ?: continue

            working[targetPair.first] =
                sourcePair.first

            working[targetPair.second] =
                sourcePair.second
        }

        return working
    }


    private fun inputProfileInvalidTargets(
        targets: List<String>,
        sources: List<String>,
        working: Map<String, String>
    ): Set<String> {

        val counts =
            mutableMapOf<String, Int>()

        for (target in targets) {

            val source =
                working[target]
                    .orEmpty()

            if (source.isNotBlank()) {
                counts[source] =
                    (counts[source] ?: 0) + 1
            }
        }

        return targets.filter { target ->

            val source =
                working[target]
                    .orEmpty()

            source.isBlank() ||
                source !in sources ||
                counts[source] != 1
        }.toSet()
    }


    private fun inputProfileSavedMapping(
        profile: JSONObject,
        payload: JSONObject,
        player: String,
        working: Map<String, String>
    ): JSONObject {

        val result =
            inputProfileMappingCopy(
                profile
            )

        val playerMapping =
            result.optJSONObject(
                player
            )
                ?: JSONObject()

        val removable =
            mutableListOf<String>()

        val iterator =
            playerMapping.keys()

        while (iterator.hasNext()) {

            val key =
                iterator.next()

            if (
                key in inputProfileEditorTargets(
                    payload
                ) ||
                key in setOf(
                    "left_x",
                    "left_y",
                    "right_x",
                    "right_y"
                )
            ) {
                removable.add(key)
            }
        }

        for (key in removable) {
            playerMapping.remove(key)
        }

        for ((target, source) in working) {
            playerMapping.put(
                target,
                source
            )
        }

        result.put(
            player,
            playerMapping
        )

        return result
    }

    private fun showGameInputProfileDialog(
        gameId: String,
        title: String
    ) {

        val host =
            getCompanionHost()

        if (host.isBlank()) {

            showCompanionSettings()

            return
        }

        statusText.text =
            "Loading input profiles for $title..."

        val encodedId =
            URLEncoder.encode(
                gameId,
                StandardCharsets.UTF_8.name()
            )

        networkExecutor.execute {

            try {

                val payload =
                    JSONObject(
                        httpGet(
                            "http://$host:$CONTROL_PORT" +
                                "/plugins/games/input-profiles?id=$encodedId"
                        )
                    )

                runOnUiThread {

                    statusText.text =
                        "Games ready"

                    showGameInputProfileMenu(
                        gameId,
                        title,
                        payload
                    )
                }

            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "Failed to load input profiles",
                    error
                )

                runOnUiThread {

                    statusText.text =
                        "Input profiles unavailable"

                    AlertDialog.Builder(this)
                        .setTitle(
                            "Input profiles unavailable"
                        )
                        .setMessage(
                            error.message
                                ?: "Unknown error"
                        )
                        .setPositiveButton(
                            "OK",
                            null
                        )
                        .show()
                }
            }
        }
    }


    private fun showGameInputProfileMenu(
        gameId: String,
        title: String,
        payload: JSONObject
    ) {

        val profiles =
            payload.optJSONArray(
                "profiles"
            )
                ?: JSONArray()

        val effective =
            payload.optJSONObject(
                "effective"
            )

        val effectiveId =
            effective
                ?.optString(
                    "profile_id",
                    "default"
                )
                ?.trim()
                ?.lowercase()
                ?: "default"

        val effectiveName =
            effective
                ?.optString(
                    "profile_name",
                    "Default"
                )
                ?.takeIf {
                    it.isNotBlank()
                }
                ?: "Default"

        val profileObjects =
            mutableListOf<JSONObject>()

        val labels =
            mutableListOf<String>()

        for (
            index in
            0 until profiles.length()
        ) {

            val profile =
                profiles.optJSONObject(
                    index
                )
                    ?: continue

            val profileId =
                profile.optString(
                    "id",
                    ""
                )
                    .trim()
                    .lowercase()

            val profileName =
                profile.optString(
                    "name",
                    profileId
                )
                    .takeIf {
                        it.isNotBlank()
                    }
                    ?: profileId

            if (
                profileId.isBlank()
            ) {
                continue
            }

            labels.add(
                if (
                    profileId == effectiveId
                ) {
                    "Assign $profileName (Current)"
                } else {
                    "Assign $profileName"
                }
            )

            profileObjects.add(
                profile
            )
        }

        val effectiveCustomProfile =
            profileObjects.firstOrNull { profile ->

                profile.optString(
                    "id",
                    ""
                )
                    .trim()
                    .lowercase() == effectiveId &&
                    !profile.optBoolean(
                        "builtin",
                        false
                    )
            }

        val editPlayerIndexes =
            linkedMapOf<Int, String>()

        if (effectiveCustomProfile != null) {

            for (player in inputProfilePlayers(payload)) {

                val index =
                    labels.size

                labels.add(
                    "Edit Current ${inputProfilePlayerLabel(player)} Mapping"
                )

                editPlayerIndexes[index] =
                    player
            }
        }

        val createIndex =
            labels.size

        labels.add(
            "Create New Profile"
        )

        val manageIndex =
            labels.size

        labels.add(
            "Manage Custom Profiles"
        )

        // PRIVYHUB_A8_PATCH_03V3_DIALOG_LIST_FIX
        AlertDialog.Builder(this)
            .setTitle(
                "Input Profile - Current: $effectiveName"
            )
            .setItems(
                labels.toTypedArray()
            ) { _, which ->

                when {

                    which <
                        profileObjects.size -> {

                        val profile =
                            profileObjects[
                                which
                            ]

                        assignGameInputProfile(
                            gameId,
                            title,
                            profile.optString(
                                "id",
                                "default"
                            )
                        )
                    }

                    effectiveCustomProfile != null &&
                        editPlayerIndexes.containsKey(
                            which
                        ) -> {

                        val player =
                            editPlayerIndexes[
                                which
                            ]

                        if (player != null) {
                            showEditInputProfilePlayerDialog(
                                gameId,
                                title,
                                effectiveCustomProfile,
                                payload,
                                player
                            )
                        }
                    }

                    which ==
                        createIndex -> {

                        showCreateInputProfileDialog(
                            gameId,
                            title,
                            payload
                        )
                    }

                    which ==
                        manageIndex -> {

                        showManageInputProfilesDialog(
                            gameId,
                            title,
                            payload
                        )
                    }
                }
            }
            .setNegativeButton(
                "Cancel",
                null
            )
            .show()
    }


    private fun assignGameInputProfile(
        gameId: String,
        title: String,
        profileId: String
    ) {

        statusText.text =
            "Assigning input profile..."

        networkExecutor.execute {

            try {

                val result =
                    postInputProfileAction(
                        "input-profile-assign",
                        mapOf(
                            "id" to gameId,
                            "profile_id" to profileId
                        )
                    )

                val profileName =
                    result.optString(
                        "profile_name",
                        "Input profile"
                    )

                runOnUiThread {

                    statusText.text =
                        "Input profile: $profileName"

                    AlertDialog.Builder(this)
                        .setTitle(
                            "Input profile assigned"
                        )
                        .setMessage(
                            "$profileName will be used the next time $title launches."
                        )
                        .setPositiveButton(
                            "OK",
                            null
                        )
                        .show()
                }

            } catch (error: Exception) {

                showInputProfileNetworkError(
                    "Unable to assign input profile",
                    error
                )
            }
        }
    }


    private fun showCreateInputProfileDialog(
        gameId: String,
        title: String,
        payload: JSONObject
    ) {

        val input =
            EditText(
                this
            )

        input.setText(
            "Custom Profile"
        )

        input.selectAll()

        AlertDialog.Builder(this)
            .setTitle(
                "Create Input Profile"
            )
            .setMessage(
                "Creates a complete one-to-one gameplay mapping from the validated Default layout."
            )
            .setView(
                input
            )
            .setPositiveButton(
                "Create"
            ) { _, _ ->

                val name =
                    input.text
                        .toString()
                        .trim()

                if (name.isBlank()) {

                    AlertDialog.Builder(this)
                        .setTitle(
                            "Invalid profile name"
                        )
                        .setMessage(
                            "Profile name cannot be blank."
                        )
                        .setPositiveButton(
                            "OK",
                            null
                        )
                        .show()

                } else {

                    createAndAssignInputProfile(
                        gameId,
                        title,
                        name,
                        payload
                    )
                }
            }
            .setNegativeButton(
                "Cancel",
                null
            )
            .show()
    }

    private fun createAndAssignInputProfile(
        gameId: String,
        title: String,
        name: String,
        payload: JSONObject
    ) {

        statusText.text =
            "Creating input profile..."

        val mapping =
            try {
                inputProfileCompleteDefaultJson(
                    payload
                )
            } catch (error: Exception) {
                showInputProfileNetworkError(
                    "Unable to build default input mapping",
                    error
                )
                return
            }

        networkExecutor.execute {

            try {

                val created =
                    postInputProfileAction(
                        "input-profile-create",
                        mapOf(
                            "name" to name,
                            "mapping" to mapping.toString()
                        )
                    )

                val profile =
                    created.optJSONObject(
                        "profile"
                    )
                        ?: throw IllegalStateException(
                            "Companion did not return the created input profile."
                        )

                val profileId =
                    profile.optString(
                        "id",
                        ""
                    )
                        .trim()

                if (profileId.isBlank()) {
                    throw IllegalStateException(
                        "Created input profile is missing an id."
                    )
                }

                postInputProfileAction(
                    "input-profile-assign",
                    mapOf(
                        "id" to gameId,
                        "profile_id" to profileId
                    )
                )

                runOnUiThread {

                    statusText.text =
                        "Input profile: $name"

                    showEditInputProfilePlayerDialog(
                        gameId,
                        title,
                        profile,
                        payload,
                        "player1"
                    )
                }

            } catch (error: Exception) {

                showInputProfileNetworkError(
                    "Unable to create input profile",
                    error
                )
            }
        }
    }

    private fun showManageInputProfilesDialog(
        gameId: String,
        title: String,
        payload: JSONObject
    ) {

        val profiles =
            payload.optJSONArray(
                "profiles"
            )
                ?: JSONArray()

        val customProfiles =
            mutableListOf<JSONObject>()

        val labels =
            mutableListOf<String>()

        for (
            index in
            0 until profiles.length()
        ) {

            val profile =
                profiles.optJSONObject(
                    index
                )
                    ?: continue

            if (
                profile.optBoolean(
                    "builtin",
                    false
                )
            ) {
                continue
            }

            val name =
                profile.optString(
                    "name",
                    "Custom Profile"
                )

            customProfiles.add(
                profile
            )

            labels.add(
                name
            )
        }

        if (customProfiles.isEmpty()) {

            AlertDialog.Builder(this)
                .setTitle(
                    "Custom Input Profiles"
                )
                .setMessage(
                    "No custom input profiles exist yet."
                )
                .setPositiveButton(
                    "Create"
                ) { _, _ ->

                    showCreateInputProfileDialog(
                        gameId,
                        title,
                        payload
                    )
                }
                .setNegativeButton(
                    "Cancel",
                    null
                )
                .show()

            return
        }

        AlertDialog.Builder(this)
            .setTitle(
                "Custom Input Profiles"
            )
            .setItems(
                labels.toTypedArray()
            ) { _, which ->

                if (
                    which in
                    customProfiles.indices
                ) {

                    showInputProfileActionsDialog(
                        gameId,
                        title,
                        customProfiles[
                            which
                        ],
                        payload
                    )
                }
            }
            .setPositiveButton(
                "Create New"
            ) { _, _ ->

                showCreateInputProfileDialog(
                    gameId,
                    title,
                    payload
                )
            }
            .setNegativeButton(
                "Cancel",
                null
            )
            .show()
    }


    private fun showInputProfileActionsDialog(
        gameId: String,
        title: String,
        profile: JSONObject,
        payload: JSONObject
    ) {

        val profileName =
            profile.optString(
                "name",
                "Custom Profile"
            )

        val options =
            mutableListOf<String>()

        val editPlayerIndexes =
            linkedMapOf<Int, String>()

        options.add(
            "Assign to This Game"
        )

        for (player in inputProfilePlayers(payload)) {

            val index =
                options.size

            options.add(
                "Edit ${inputProfilePlayerLabel(player)} Mapping"
            )

            editPlayerIndexes[index] =
                player
        }

        val renameIndex =
            options.size
        options.add(
            "Rename"
        )

        val duplicateIndex =
            options.size
        options.add(
            "Duplicate"
        )

        val resetIndex =
            options.size
        options.add(
            "Reset Mapping to Default"
        )

        val deleteIndex =
            options.size
        options.add(
            "Delete"
        )

        AlertDialog.Builder(this)
            .setTitle(
                "$profileName - Actions"
            )
            .setItems(
                options.toTypedArray()
            ) { _, which ->

                when {

                    which == 0 ->
                        assignGameInputProfile(
                            gameId,
                            title,
                            profile.optString(
                                "id",
                                ""
                            )
                        )

                    editPlayerIndexes.containsKey(
                        which
                    ) -> {

                        val player =
                            editPlayerIndexes[
                                which
                            ]

                        if (player != null) {
                            showEditInputProfilePlayerDialog(
                                gameId,
                                title,
                                profile,
                                payload,
                                player
                            )
                        }
                    }

                    which == renameIndex ->
                        showRenameInputProfileDialog(
                            gameId,
                            title,
                            profile
                        )

                    which == duplicateIndex ->
                        showDuplicateInputProfileDialog(
                            gameId,
                            title,
                            profile,
                            payload
                        )

                    which == resetIndex ->
                        confirmResetInputProfile(
                            gameId,
                            title,
                            profile,
                            payload
                        )

                    which == deleteIndex ->
                        confirmDeleteInputProfile(
                            gameId,
                            title,
                            profile
                        )
                }
            }
            .setNegativeButton(
                "Cancel",
                null
            )
            .show()
    }

    private fun showRenameInputProfileDialog(
        gameId: String,
        title: String,
        profile: JSONObject
    ) {

        val input =
            EditText(
                this
            )

        input.setText(
            profile.optString(
                "name",
                ""
            )
        )

        input.selectAll()

        AlertDialog.Builder(this)
            .setTitle(
                "Rename Input Profile"
            )
            .setView(
                input
            )
            .setPositiveButton(
                "Rename"
            ) { _, _ ->

                val name =
                    input.text
                        .toString()
                        .trim()

                if (name.isNotBlank()) {

                    updateInputProfileName(
                        gameId,
                        title,
                        profile.optString(
                            "id",
                            ""
                        ),
                        name
                    )
                }
            }
            .setNegativeButton(
                "Cancel",
                null
            )
            .show()
    }


    private fun updateInputProfileName(
        gameId: String,
        title: String,
        profileId: String,
        name: String
    ) {

        statusText.text =
            "Renaming input profile..."

        networkExecutor.execute {

            try {

                postInputProfileAction(
                    "input-profile-update",
                    mapOf(
                        "profile_id" to profileId,
                        "name" to name
                    )
                )

                runOnUiThread {

                    statusText.text =
                        "Games ready"

                    showGameInputProfileDialog(
                        gameId,
                        title
                    )
                }

            } catch (error: Exception) {

                showInputProfileNetworkError(
                    "Unable to rename input profile",
                    error
                )
            }
        }
    }


    private fun showDuplicateInputProfileDialog(
        gameId: String,
        title: String,
        profile: JSONObject,
        payload: JSONObject
    ) {

        val input =
            EditText(
                this
            )

        input.setText(
            profile.optString(
                "name",
                "Custom Profile"
            ) + " Copy"
        )

        input.selectAll()

        AlertDialog.Builder(this)
            .setTitle(
                "Duplicate Input Profile"
            )
            .setMessage(
                "The duplicate keeps the same gameplay mapping for all supported players."
            )
            .setView(
                input
            )
            .setPositiveButton(
                "Duplicate"
            ) { _, _ ->

                val name =
                    input.text
                        .toString()
                        .trim()

                if (name.isNotBlank()) {

                    duplicateInputProfile(
                        gameId,
                        title,
                        profile,
                        payload,
                        name
                    )
                }
            }
            .setNegativeButton(
                "Cancel",
                null
            )
            .show()
    }

    private fun duplicateInputProfile(
        gameId: String,
        title: String,
        profile: JSONObject,
        payload: JSONObject,
        name: String
    ) {

        statusText.text =
            "Duplicating input profile..."

        val mapping =
            inputProfileMappingCopy(
                profile
            )

        if (mapping.length() == 0) {
            val defaults =
                inputProfileCompleteDefaultJson(
                    payload
                )

            for (player in inputProfilePlayers(payload)) {
                mapping.put(
                    player,
                    defaults.optJSONObject(
                        player
                    )
                )
            }
        }

        networkExecutor.execute {

            try {

                postInputProfileAction(
                    "input-profile-create",
                    mapOf(
                        "name" to name,
                        "mapping" to mapping.toString()
                    )
                )

                runOnUiThread {

                    statusText.text =
                        "Games ready"

                    showGameInputProfileDialog(
                        gameId,
                        title
                    )
                }

            } catch (error: Exception) {

                showInputProfileNetworkError(
                    "Unable to duplicate input profile",
                    error
                )
            }
        }
    }

    // PRIVYHUB_A8_PATCH_03V6_SIMPLE_CURRENT_MAPPING_EDITOR
    // PRIVYHUB_A8_PATCH_03V7_XBOX_LABELS_PLAYER_SYNC
    // PRIVYHUB_A8_PATCH_03V8_CONFLICT_CHOICES_RED
    private fun showEditInputProfilePlayerDialog(
        gameId: String,
        title: String,
        profile: JSONObject,
        payload: JSONObject,
        player: String
    ) {

        val targets =
            inputProfileEditorTargets(
                payload
            )

        val sources =
            inputProfileEditorSources(
                payload
            )

        if (
            targets.isEmpty() ||
            sources.isEmpty()
        ) {

            AlertDialog.Builder(this)
                .setTitle(
                    "Input mapping unavailable"
                )
                .setMessage(
                    "The companion did not provide directional mapping capabilities."
                )
                .setPositiveButton(
                    "OK",
                    null
                )
                .show()

            return
        }

        val working =
            try {
                inputProfileWorkingPlayerMapping(
                    profile,
                    payload,
                    player
                )
            } catch (error: Exception) {
                showInputProfileNetworkError(
                    "Unable to open input mapping",
                    error
                )
                return
            }

        val playerLabel =
            inputProfilePlayerLabel(
                player
            )

        val container =
            android.widget.LinearLayout(
                this
            ).apply {
                orientation =
                    android.widget.LinearLayout.VERTICAL
                setPadding(
                    24,
                    16,
                    24,
                    16
                )
            }

        val heading =
            TextView(
                this
            ).apply {
                text =
                    "Current mapping"
                textSize =
                    18f
                setPadding(
                    8,
                    8,
                    8,
                    8
                )
            }

        container.addView(
            heading
        )

        // B86: a controller picture of the current mapping and one set of letters (debug.privyhub.mapping_picture=0 =
        // today's editor); display only, the stored mapping is never touched here
        val editorDefault: Map<String, String>? =
            if (com.safeiot.privyhub.streaming.MappingPicture.fromSystem()) {
                try { inputProfileEditorDefaultMapping(payload) } catch (_: Exception) { null }
            } else {
                null
            }
        val pictureView =
            if (editorDefault != null) com.safeiot.privyhub.streaming.ControllerPictureView(this) else null
        // B91: on a wide screen the picture sits beside the rows (left pane, outside their scroll), its labels at the
        // rows' text size; on a tall one it stays above them (B89)
        val editorPlan =
            if (pictureView != null) com.safeiot.privyhub.streaming.MappingEditorLayout.plan(
                resources.displayMetrics.widthPixels, resources.displayMetrics.heightPixels, resources.displayMetrics.density
            ) else null
        val pictureLegend =
            if (pictureView != null) TextView(this).apply {
                text = com.safeiot.privyhub.streaming.MappingPicture.LEGEND
                setPadding(8, 4, 8, 16)
            } else null
        if (pictureView != null && editorPlan?.beside != true) {
            container.addView(pictureView)
            container.addView(pictureLegend)
        }
        fun editorSourceLabel(source: String): String =
            if (pictureView != null) com.safeiot.privyhub.streaming.MappingPicture.padLabel(source)
            else inputProfileSourceLabel(source)

        val status =
            TextView(
                this
            ).apply {
                text =
                    "Tap Change for the control you want to update."
                setPadding(
                    8,
                    0,
                    8,
                    20
                )
            }

        val defaultStatusColors =
            status.textColors

        container.addView(
            status
        )

        val otherPlayers =
            inputProfilePlayers(
                payload
            )
                .filter { candidate ->
                    candidate != player
                }

        val syncButton =
            Button(
                this
            ).apply {
                text =
                    "Copy Mapping From Another Player"
                isAllCaps =
                    false
                isEnabled =
                    otherPlayers.isNotEmpty()
            }

        container.addView(
            syncButton,
            android.widget.LinearLayout.LayoutParams(
                android.view.ViewGroup.LayoutParams.MATCH_PARENT,
                android.view.ViewGroup.LayoutParams.WRAP_CONTENT
            )
        )

        val targetLabels =
            linkedMapOf<String, TextView>()

        val currentLabels =
            linkedMapOf<String, TextView>()

        val changeButtons =
            linkedMapOf<String, Button>()

        val defaultTargetColors =
            mutableMapOf<String, android.content.res.ColorStateList>()

        val defaultCurrentColors =
            mutableMapOf<String, android.content.res.ColorStateList>()

        val defaultButtonColors =
            mutableMapOf<String, android.content.res.ColorStateList>()

        for (target in targets) {

            val row =
                android.widget.LinearLayout(
                    this
                ).apply {
                    orientation =
                        android.widget.LinearLayout.VERTICAL
                    setPadding(
                        8,
                        8,
                        8,
                        20
                    )
                }

            val targetLabel =
                TextView(
                    this
                ).apply {
                    text =
                        inputProfileTargetLabel(
                            target
                        )
                    textSize =
                        com.safeiot.privyhub.streaming.MappingEditorLayout.ROW_TEXT_SP   // B91: 17 sp, one constant
                }

            val currentLabel =
                TextView(
                    this
                ).apply {
                    setPadding(
                        0,
                        4,
                        0,
                        8
                    )
                }

            val changeButton =
                Button(
                    this
                ).apply {
                    text =
                        "Change"
                    isAllCaps =
                        false
                }

            targetLabels[target] =
                targetLabel

            currentLabels[target] =
                currentLabel

            changeButtons[target] =
                changeButton

            defaultTargetColors[target] =
                targetLabel.textColors

            defaultCurrentColors[target] =
                currentLabel.textColors

            defaultButtonColors[target] =
                changeButton.textColors

            row.addView(
                targetLabel
            )

            row.addView(
                currentLabel
            )

            row.addView(
                changeButton,
                android.widget.LinearLayout.LayoutParams(
                    android.view.ViewGroup.LayoutParams.MATCH_PARENT,
                    android.view.ViewGroup.LayoutParams.WRAP_CONTENT
                )
            )

            container.addView(
                row,
                android.widget.LinearLayout.LayoutParams(
                    android.view.ViewGroup.LayoutParams.MATCH_PARENT,
                    android.view.ViewGroup.LayoutParams.WRAP_CONTENT
                )
            )
        }

        val scroll =
            android.widget.ScrollView(
                this
            ).apply {
                addView(
                    container
                )
            }

        // B91: the two panes — the picture and its legend on the left, the rows' scroll on the right
        val editorView: View =
            if (pictureView != null && editorPlan != null && editorPlan.beside) {
                pictureView.beside(editorPlan.labelTextPx)
                android.widget.LinearLayout(this).apply {
                    orientation = android.widget.LinearLayout.HORIZONTAL
                    val left = android.widget.LinearLayout(this@MainActivity).apply {
                        orientation = android.widget.LinearLayout.VERTICAL
                        setPadding(com.safeiot.privyhub.streaming.MappingEditorLayout.PAD_H,
                                   com.safeiot.privyhub.streaming.MappingEditorLayout.PAD_V, 0, 0)
                        addView(pictureView, android.widget.LinearLayout.LayoutParams(
                            editorPlan.pictureW, editorPlan.pictureH))
                        addView(pictureLegend)
                    }
                    addView(left, android.widget.LinearLayout.LayoutParams(
                        editorPlan.leftW + com.safeiot.privyhub.streaming.MappingEditorLayout.PAD_H,
                        android.view.ViewGroup.LayoutParams.MATCH_PARENT))
                    addView(scroll, android.widget.LinearLayout.LayoutParams(
                        0, android.view.ViewGroup.LayoutParams.MATCH_PARENT, 1f).apply {
                        leftMargin = com.safeiot.privyhub.streaming.MappingEditorLayout.GAP_PX
                    })
                }
            } else {
                scroll
            }

        val dialog =
            AlertDialog.Builder(this)
                .setTitle(
                    "${profile.optString("name", "Input Profile")} - $playerLabel"
                )
                .setView(
                    editorView
                )
                .setPositiveButton(
                    "Save",
                    null
                )
                .setNegativeButton(
                    "Cancel",
                    null
                )
                .create()

        fun invalidTargets(): Set<String> {
            return inputProfileInvalidTargets(
                targets,
                sources,
                working
            )
        }

        fun refreshRows() {

            val invalid =
                invalidTargets()
            // B92: the rows changed from the default (only with the picture on)
            val changedRows =
                if (pictureView != null) com.safeiot.privyhub.streaming.MappingPicture.changedRows(
                    working, editorDefault ?: emptyMap()
                ) else emptySet()

            for (target in targets) {

                val source =
                    working[target]
                        .orEmpty()

                val targetLabel =
                    targetLabels[target]
                        ?: continue

                val currentLabel =
                    currentLabels[target]
                        ?: continue

                val changeButton =
                    changeButtons[target]
                        ?: continue

                currentLabel.text =
                    "Current: " +
                        if (source.isBlank()) {
                            "UNMAPPED"
                        } else {
                            editorSourceLabel(
                                source
                            )
                        }

                if (pictureView != null) {
                    targetLabel.text =
                        com.safeiot.privyhub.streaming.MappingPicture.rowText(target, source)
                    currentLabel.visibility = View.GONE
                }
                if (target in invalid) {
                    targetLabel.setTextColor(
                        0xFFFF5252.toInt()
                    )
                    currentLabel.setTextColor(
                        0xFFFF5252.toInt()
                    )
                    changeButton.setTextColor(
                        0xFFFF5252.toInt()
                    )
                } else if (pictureView != null && target in changedRows) {
                    // B92: a changed row yellow in the list too, as on the picture (red rows above win)
                    targetLabel.setTextColor(com.safeiot.privyhub.streaming.MappingPicture.CHANGED_COLOR)
                    currentLabel.setTextColor(
                        defaultCurrentColors[target]
                            ?: currentLabel.textColors
                    )
                    changeButton.setTextColor(
                        defaultButtonColors[target]
                            ?: changeButton.textColors
                    )
                } else {
                    targetLabel.setTextColor(
                        defaultTargetColors[target]
                            ?: targetLabel.textColors
                    )
                    currentLabel.setTextColor(
                        defaultCurrentColors[target]
                            ?: currentLabel.textColors
                    )
                    changeButton.setTextColor(
                        defaultButtonColors[target]
                            ?: changeButton.textColors
                    )
                }
            }

            pictureView?.show(working, editorDefault ?: emptyMap())
            if (invalid.isEmpty()) {
                status.text =
                    "Mapping valid - Save is enabled."
                status.setTextColor(
                    defaultStatusColors
                )
            } else {
                status.text =
                    "${invalid.size} row(s) need attention. Fix red rows before Save."
                status.setTextColor(
                    0xFFFF5252.toInt()
                )
            }

            dialog.getButton(
                android.content.DialogInterface.BUTTON_POSITIVE
            )?.isEnabled =
                invalid.isEmpty()
        }

        syncButton.setOnClickListener {

            val labels =
                otherPlayers.map { candidate ->
                    inputProfilePlayerLabel(
                        candidate
                    )
                }.toTypedArray()

            AlertDialog.Builder(this)
                .setTitle(
                    "Copy $playerLabel Mapping From"
                )
                .setItems(
                    labels
                ) { _, which ->

                    if (which in otherPlayers.indices) {

                        val sourcePlayer =
                            otherPlayers[
                                which
                            ]

                        try {
                            val sourceMapping =
                                inputProfileWorkingPlayerMapping(
                                    profile,
                                    payload,
                                    sourcePlayer
                                )

                            working.clear()
                            working.putAll(
                                sourceMapping
                            )

                            refreshRows()

                        } catch (error: Exception) {
                            showInputProfileNetworkError(
                                "Unable to copy player mapping",
                                error
                            )
                        }
                    }
                }
                .setNegativeButton(
                    "Cancel",
                    null
                )
                .show()
        }

        for (target in targets) {

            changeButtons[target]
                ?.setOnClickListener {

                    val currentSource =
                        working[target]
                            .orEmpty()

                    val overlapSources =
                        working.entries
                            .filter { entry ->
                                entry.key != target &&
                                    entry.value.isNotBlank()
                            }
                            .map { entry ->
                                entry.value
                            }
                            .toSet()

                    val labels =
                        mutableListOf(
                            if (currentSource.isBlank()) {
                                "UNMAPPED (Current)"
                            } else {
                                "UNMAPPED"
                            }
                        )

                    for (source in sources) {

                        labels.add(
                            editorSourceLabel(
                                source
                            ) +
                                if (source == currentSource) {
                                    " (Current)"
                                } else {
                                    ""
                                }
                        )
                    }

                    val currentLabel =
                        if (currentSource.isBlank()) {
                            "UNMAPPED"
                        } else {
                            editorSourceLabel(
                                currentSource
                            )
                        }

                    val normalTextValue =
                        android.util.TypedValue()

                    theme.resolveAttribute(
                        android.R.attr.textColorPrimary,
                        normalTextValue,
                        true
                    )

                    val normalTextColor =
                        if (normalTextValue.resourceId != 0) {
                            ContextCompat.getColor(
                                this,
                                normalTextValue.resourceId
                            )
                        } else {
                            normalTextValue.data
                        }

                    val sourceAdapter =
                        object : android.widget.ArrayAdapter<String>(
                            this,
                            android.R.layout.simple_list_item_1,
                            labels
                        ) {

                            override fun getView(
                                position: Int,
                                convertView: View?,
                                parent: ViewGroup
                            ): View {

                                val view =
                                    super.getView(
                                        position,
                                        convertView,
                                        parent
                                    )

                                val textView =
                                    view as? TextView

                                val source =
                                    if (position == 0) {
                                        null
                                    } else {
                                        sources.getOrNull(
                                            position - 1
                                        )
                                    }

                                textView?.setTextColor(
                                    if (
                                        source != null &&
                                        source in overlapSources
                                    ) {
                                        0xFFFF5252.toInt()
                                    } else {
                                        normalTextColor
                                    }
                                )

                                return view
                            }
                        }

                    AlertDialog.Builder(this)
                        .setTitle(
                            if (pictureView != null) {
                                "Change what sends the game's " +
                                    "${com.safeiot.privyhub.streaming.MappingPicture.gameLabel(target)} — now: $currentLabel"
                            } else {
                                "Change ${inputProfileTargetLabel(target)} - Current: $currentLabel"
                            }
                        )
                        .setAdapter(
                            sourceAdapter
                        ) { _, which ->

                            working[target] =
                                if (which == 0) {
                                    ""
                                } else {
                                    sources[
                                        which - 1
                                    ]
                                }

                            refreshRows()
                        }
                        .setNegativeButton(
                            "Cancel",
                            null
                        )
                        .show()
                }
        }

        dialog.setOnShowListener {

            dialog.getButton(
                android.content.DialogInterface.BUTTON_POSITIVE
            ).setOnClickListener {

                val invalid =
                    invalidTargets()

                if (invalid.isNotEmpty()) {
                    refreshRows()
                    return@setOnClickListener
                }

                val mapping =
                    inputProfileSavedMapping(
                        profile,
                        payload,
                        player,
                        working
                    )

                dialog.dismiss()

                saveInputProfileMapping(
                    gameId,
                    title,
                    profile.optString(
                        "id",
                        ""
                    ),
                    mapping
                )
            }

            refreshRows()
        }

        dialog.show()
        // B91: the dialog made wide enough for the two panes (92 % of the screen)
        if (editorPlan != null && editorPlan.beside && editorView !== scroll) {
            dialog.window?.setLayout(editorPlan.dialogW, editorPlan.dialogH)
        }
    }

    private fun saveInputProfileMapping(
        gameId: String,
        title: String,
        profileId: String,
        mapping: JSONObject
    ) {

        statusText.text =
            "Saving input mapping..."

        networkExecutor.execute {

            try {

                postInputProfileAction(
                    "input-profile-update",
                    mapOf(
                        "profile_id" to profileId,
                        "mapping" to mapping.toString()
                    )
                )

                runOnUiThread {

                    statusText.text =
                        "Input mapping saved"

                    showGameInputProfileDialog(
                        gameId,
                        title
                    )
                }

            } catch (error: Exception) {

                showInputProfileNetworkError(
                    "Unable to save input mapping",
                    error
                )
            }
        }
    }

    private fun confirmResetInputProfile(
        gameId: String,
        title: String,
        profile: JSONObject,
        payload: JSONObject
    ) {

        AlertDialog.Builder(this)
            .setTitle(
                "Reset ${profile.optString("name", "Input Profile")}?"
            )
            .setMessage(
                "Restore the complete validated Default gameplay mapping for all supported players?"
            )
            .setPositiveButton(
                "Reset"
            ) { _, _ ->

                resetInputProfile(
                    gameId,
                    title,
                    profile.optString(
                        "id",
                        ""
                    ),
                    payload
                )
            }
            .setNegativeButton(
                "Cancel",
                null
            )
            .show()
    }

    private fun resetInputProfile(
        gameId: String,
        title: String,
        profileId: String,
        payload: JSONObject
    ) {

        statusText.text =
            "Resetting input profile..."

        val mapping =
            try {
                inputProfileCompleteDefaultJson(
                    payload
                )
            } catch (error: Exception) {
                showInputProfileNetworkError(
                    "Unable to build default input mapping",
                    error
                )
                return
            }

        networkExecutor.execute {

            try {

                postInputProfileAction(
                    "input-profile-update",
                    mapOf(
                        "profile_id" to profileId,
                        "mapping" to mapping.toString()
                    )
                )

                runOnUiThread {

                    statusText.text =
                        "Games ready"

                    showGameInputProfileDialog(
                        gameId,
                        title
                    )
                }

            } catch (error: Exception) {

                showInputProfileNetworkError(
                    "Unable to reset input profile",
                    error
                )
            }
        }
    }

    private fun confirmDeleteInputProfile(
        gameId: String,
        title: String,
        profile: JSONObject
    ) {

        AlertDialog.Builder(this)
            .setTitle(
                "Delete ${profile.optString("name", "Input Profile")}?"
            )
            .setMessage(
                "Assigned profiles cannot be deleted. Reassign any games using this profile first."
            )
            .setPositiveButton(
                "Delete"
            ) { _, _ ->

                deleteInputProfile(
                    gameId,
                    title,
                    profile.optString(
                        "id",
                        ""
                    )
                )
            }
            .setNegativeButton(
                "Cancel",
                null
            )
            .show()
    }


    private fun deleteInputProfile(
        gameId: String,
        title: String,
        profileId: String
    ) {

        statusText.text =
            "Deleting input profile..."

        networkExecutor.execute {

            try {

                postInputProfileAction(
                    "input-profile-delete",
                    mapOf(
                        "profile_id" to profileId
                    )
                )

                runOnUiThread {

                    statusText.text =
                        "Games ready"

                    showGameInputProfileDialog(
                        gameId,
                        title
                    )
                }

            } catch (error: Exception) {

                showInputProfileNetworkError(
                    "Unable to delete input profile",
                    error
                )
            }
        }
    }


    private fun showInputProfileNetworkError(
        title: String,
        error: Exception
    ) {

        Log.e(
            TAG,
            title,
            error
        )

        runOnUiThread {

            statusText.text =
                "Input profile operation failed"

            AlertDialog.Builder(this)
                .setTitle(
                    title
                )
                .setMessage(
                    error.message
                        ?: "Unknown error"
                )
                .setPositiveButton(
                    "OK",
                    null
                )
                .show()
        }
    }


    // B80: a JSON array of strings (none -> an empty list)
    private fun jsonStrings(array: JSONArray?): List<String> =
        if (array == null) emptyList() else (0 until array.length()).mapNotNull { array.optString(it, null) }

    private fun showGameLaunchModeDialog(
        gameId: String,
        title: String,
        discs: Int = 0,
        ps2PatchesAvailable: List<String> = emptyList(),
        ps2PatchesEnabled: List<String> = emptyList()
    ) {

        AlertDialog.Builder(this)
            .setTitle(
                "Start $title"
            )
            .setMessage(
                "Start from the game's normal boot, or load one of its " +
                    "PrivyHub save states?"
            )
            .setPositiveButton(
                "Start Fresh"
            ) { _, _ ->

                launchGameOnCompanion(
                    gameId = gameId,
                    title = title,
                    loadSaveAfterLaunch = false
                )
            }
            .setNegativeButton(
                "Load Save"
            ) { _, _ ->

                launchGameOnCompanion(
                    gameId = gameId,
                    title = title,
                    loadSaveAfterLaunch = true
                )
            }
            .setNeutralButton(
                "Extras"
            ) { _, _ ->
                showGameExtrasMenu(
                    gameId,
                    title,
                    discs,
                    ps2PatchesAvailable,
                    ps2PatchesEnabled
                )
            }
            .show()
            .also { lookMainButton(it.getButton(android.content.DialogInterface.BUTTON_POSITIVE)) }   // B440: Start Fresh
    }


    private fun launchGameOnCompanion(
        gameId: String,
        title: String,
        loadSaveAfterLaunch: Boolean = false,
        cheatSourceIndex: Int? = null,
        cheatEnabledIndexes: List<Int> = emptyList(),
        cheatProfileLabel: String = "Normal",
        modIndex: Int? = null,
        startDisc: Int? = null,
        // B333: a picked-up cast's id, the ownership question's "take it over", and a cast / move's stream always
        // opened (none: today's launch, byte for byte)
        castRequest: String? = null,
        castTakeOver: Boolean = false,
        castForceOpen: Boolean = false,
        // B357: a switch's answer that already carries the join's launch answer (null = today: the launch call)
        castJoinAnswer: JSONObject? = null
    ) {

        val host =
            getCompanionHost()

        if (host.isBlank()) {

            showCompanionSettings()

            return
        }

        statusText.text =
            "Launching $title..."

        val cheatQuerySuffix =
            if (
                cheatSourceIndex != null &&
                cheatSourceIndex >= 0 &&
                cheatEnabledIndexes.isNotEmpty()
            ) {
                "&cheat_source=$cheatSourceIndex&cheat_indexes=" +
                    cheatEnabledIndexes
                        .distinct()
                        .sorted()
                        .joinToString(",")
            } else {
                ""
            }

        val modQuerySuffix =
            if (modIndex != null && modIndex >= 0) {
                "&mod_index=$modIndex"
            } else {
                ""
            }

        networkExecutor.execute {

            try {

                val response =
                    castJoinAnswer?.toString() ?: httpPost(
                        "http://$host:$CONTROL_PORT" +
                            "/plugins/games/launch?id=$gameId$cheatQuerySuffix$modQuerySuffix" +
                            // B46 / B54: the title's last joined count sets the session's ports (none, or the prompt off: today)
                            playersChosenLaunchSuffix(gameId) +
                            // B74: "Start on disc…"'s pick (none: today's URL; the host starts a set on disc 1)
                            DiscSafe.launchSuffix(startDisc) +
                            // G6-SCREEN1b: the handheld screen's launch (PS2 without its widescreen patch); "" = today's URL
                            com.safeiot.privyhub.streaming.HandheldGeometry.launchSuffix(useHandheldGameScreen()) +
                            // B333: "" unless a cast or the ownership question's answer (today's URL)
                            Cast.launchSuffix(castRequest, castTakeOver)
                    )

                val json =
                    JSONObject(
                        response
                    )

                // B333: the hub asks first when another device is playing (only a hub with casts answers this way)
                val castOwnership =
                    json.optJSONObject("ownership")
                if (castOwnership != null) {
                    runOnUiThread {
                        castAskOwnership(
                            castOwnership,
                            onTake = {
                                launchGameOnCompanion(
                                    gameId, title, loadSaveAfterLaunch, cheatSourceIndex, cheatEnabledIndexes,
                                    cheatProfileLabel, modIndex, startDisc,
                                    castRequest = castRequest, castTakeOver = true, castForceOpen = castForceOpen
                                )
                            },
                            onLeave = {
                                statusText.text = "Left it on ${castOwnership.optString("owner_name", "the other device")}"
                                if (castRequest != null) castAnswer(castRequest, "cancelled")
                            }
                        )
                    }
                    return@execute
                }

                val active =
                    json.optBoolean(
                        "active",
                        false
                    )

                val paused =
                    json.optBoolean(
                        "paused",
                        false
                    )


                if (active) {
                    GameCheatUiState.setProfileLabel(
                        this@MainActivity,
                        cheatProfileLabel
                    )
                }
                val streamWarning =
                    ""

                // PrivyHub Phase A5: the launch request already waits for
                // RetroArch command readiness, establishes the paused A3
                // handoff, and returns native/A4 readiness metadata. Use
                // that existing evidence before entering fullscreen.
                val nativeStream =
                    json.optJSONObject(
                        "native_stream"
                    )

                val nativeReady =
                    nativeStream
                        ?.optBoolean(
                            "ready",
                            false
                        )
                        ?: false

                val nativeMessage =
                    nativeStream
                        ?.optString(
                            "message",
                            ""
                        )
                        .orEmpty()

                val hostWindowPolicy =
                    json.optJSONObject(
                        "host_window_policy"
                    )

                val hostWindowFound =
                    hostWindowPolicy
                        ?.optBoolean(
                            "window_found",
                            false
                        )
                        ?: false

                // PRIVYHUB_D4_LINUX_HANDOFF_FIX_01
                // Require the legacy host-window confirmation only on hosts
                // that explicitly support that policy. Linux reports it as
                // unsupported and uses its native X11 capture readiness path.
                val hostWindowPolicySupported =
                    hostWindowPolicy
                        ?.optBoolean(
                            "supported",
                            false
                        )
                        ?: false

                val autoOpen =
                    getGameAutoOpenAfterLaunch() || castForceOpen

                // B333: the TV tells the handheld that sent it (none: today)
                if (castRequest != null) {
                    castAnswer(castRequest, if (active && paused) "started" else "failed")
                }

                runOnUiThread {

                    if (
                        active &&
                        paused
                    ) {

                        showGameSessionBanner(
                            title,
                            paused = true,
                            discs = readDiscState(json)
                        )

                        if (loadSaveAfterLaunch) {

                            statusText.text =
                                "Choose a save for $title"

                            showGameSlotDialog(
                                action = "load-state",
                                onSuccess = {

                                    completeGameLaunchHandoff(
                                        title = title,
                                        autoOpen = autoOpen,
                                        nativeReady = nativeReady,
                                        nativeMessage = nativeMessage,
                                        hostWindowPolicySupported = hostWindowPolicySupported,
                                        hostWindowFound = hostWindowFound,
                                        streamWarning = streamWarning
                                    )
                                }
                            )

                        } else {

                            completeGameLaunchHandoff(
                                title = title,
                                autoOpen = autoOpen,
                                nativeReady = nativeReady,
                                nativeMessage = nativeMessage,
                                hostWindowPolicySupported = hostWindowPolicySupported,
                                hostWindowFound = hostWindowFound,
                                streamWarning = streamWarning
                            )
                        }

                    } else if (active) {

                        statusText.text =
                            "Game launch handoff unavailable"

                        AlertDialog.Builder(
                            this
                        )
                            .setTitle(
                                "Game launch incomplete"
                            )
                            .setMessage(
                                "The game launched, but PrivyHub did not " +
                                    "receive the required paused handoff. " +
                                    "It was not opened automatically."
                            )
                            .setPositiveButton(
                                "OK",
                                null
                            )
                            .show()

                    } else {

                        statusText.text =
                            "Game launch did not remain active"

                        if (streamWarning.isNotBlank()) {

                            AlertDialog.Builder(
                                this
                            )
                                .setTitle(
                                    "Game launch unavailable"
                                )
                                .setMessage(
                                    streamWarning
                                )
                                .setPositiveButton(
                                    "OK",
                                    null
                                )
                                .show()
                        }
                    }
                }

            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "Failed to launch game",
                    error
                )

                if (castRequest != null) castAnswer(castRequest, "failed")   // B333

                runOnUiThread {

                    statusText.text =
                        "Game launch failed"

                    AlertDialog.Builder(
                        this
                    )
                        .setTitle(
                            "Game launch failed"
                        )
                        .setMessage(
                            sanitizeGameNetworkError(
                                error,
                                host
                            )
                        )
                        .setPositiveButton(
                            "OK",
                            null
                        )
                        .show()
                }
            }
        }
    }


    // PrivyHub A2/A3 patch 01: Live-TV-style paused game-session controls.
    private fun createGameSessionActionButton(
        label: String
    ): Button {

        val button =
            Button(this)

        button.text =
            label

        button.textSize =
            13f

        button.setTextColor(
            ContextCompat.getColorStateList(
                this,
                com.safeiot.privyhub.streaming.LookAndroid.buttonText()
            )
        )

        button.setBackgroundResource(
            com.safeiot.privyhub.streaming.LookAndroid.buttonBackground()
        )

        button.isFocusable =
            true

        button.visibility =
            View.GONE

        button.layoutParams =
            android.widget.LinearLayout.LayoutParams(
                dp(104),
                dp(52)
            ).apply {
                marginStart =
                    dp(8)
            }

        return button
    }


    // ------------------------------------------------------------------
    // D-BASE-R3: the recovery-save prompt.
    //
    // The stream was lost, the host gave up waiting and saved the game to
    // its own file — never one of the three player slots. The user is asked
    // on return, not during the outage, and the copy option writes a slot
    // through the same path a manual save uses, occupied-slot confirmation
    // included.
    // ------------------------------------------------------------------

    private fun formatRecoveryTime(
        savedAt: String
    ): String {

        // The companion sends UTC ISO-8601. Show local wall-clock time; if
        // it cannot be parsed, say nothing rather than something wrong.
        if (savedAt.isBlank()) {
            return ""
        }

        return try {
            val parsed =
                java.text.SimpleDateFormat(
                    "yyyy-MM-dd'T'HH:mm:ss",
                    java.util.Locale.US
                ).apply {
                    timeZone =
                        java.util.TimeZone.getTimeZone("UTC")
                }.parse(
                    savedAt.take(19)
                )

            if (parsed == null) {
                ""
            } else {
                java.text.SimpleDateFormat(
                    "HH:mm",
                    java.util.Locale.US
                ).format(parsed)
            }
        } catch (_: Exception) {
            ""
        }
    }


    private fun showRecoveryPrompt(
        gameId: String,
        savedAt: String,
        title: String
    ) {

        val whenText =
            formatRecoveryTime(savedAt)

        val message =
            if (whenText.isBlank()) {
                "The stream was lost and $title was saved automatically."
            } else {
                "The stream was lost at $whenText and $title was saved " +
                    "automatically."
            }

        val options =
            arrayOf(
                "Resume from recovery save",
                "Copy to slot 1",
                "Copy to slot 2",
                "Copy to slot 3",
                "Discard"
            )

        // setMessage and setItems cannot both render in an AlertDialog —
        // the message wins and the list disappears. The sentence therefore
        // goes into a custom title view above the five options.
        val header =
            androidx.appcompat.widget.LinearLayoutCompat(this).apply {
                orientation =
                    androidx.appcompat.widget.LinearLayoutCompat.VERTICAL
                setPadding(
                    48,
                    40,
                    48,
                    8
                )

                addView(
                    TextView(context).apply {
                        text =
                            "Recovery Save"
                        textSize =
                            20f
                    }
                )

                addView(
                    TextView(context).apply {
                        text =
                            message
                        textSize =
                            15f
                        setPadding(
                            0,
                            12,
                            0,
                            0
                        )
                    }
                )
            }

        AlertDialog.Builder(this)
            .setCustomTitle(
                header
            )
            .setItems(
                options
            ) { _, which ->

                recoveryPromptVisible = false

                // D-BASE-R3c2: every choice ends in a launch. Resume and
                // copy launch on the companion (a fresh core; the resume
                // loads into it while it runs); discard then launches
                // plain from here.
                val openStream = {
                    gameSessionTitle =
                        title
                    openNativeGameStream()
                }

                // B407: the game Resume brings back, for a failed resume's Start Fresh (nothing kept with the property 0)
                if (which == 0 && offerFreshOn) { offerFreshGameId = gameId; offerFreshTitle = title }

                when (which) {
                    0 -> requestRecoveryAction(
                        action = "recovery-resume",
                        onSuccess = openStream
                    )

                    1, 2, 3 -> requestRecoveryAction(
                        action = "recovery-copy",
                        slot = which,
                        onSuccess = openStream
                    )

                    else -> requestRecoveryAction(
                        action = "recovery-discard",
                        onSuccess = {
                            launchGameOnCompanion(
                                gameId = gameId,
                                title = title,
                                loadSaveAfterLaunch = false
                            )
                        }
                    )
                }
            }
            .setNegativeButton(
                "Not now"
            ) { _, _ ->
                recoveryPromptVisible = false
            }
            .setOnCancelListener {
                recoveryPromptVisible = false
            }
            .show()
    }


    private fun requestRecoveryAction(
        action: String,
        slot: Int = 0,
        replace: Boolean = false,
        onSuccess: (() -> Unit)? = null
    ) {

        val host =
            getCompanionHost()

        if (host.isBlank()) {
            showCompanionSettings()
            return
        }

        statusText.text =
            when (action) {
                "recovery-resume" ->
                    "Loading recovery save..."

                "recovery-copy" ->
                    "Copying recovery save to slot $slot..."

                else ->
                    "Discarding recovery save..."
            }

        val query =
            when (action) {
                "recovery-copy" ->
                    "?slot=$slot" +
                        if (replace) "&replace=true" else ""

                else ->
                    ""
            }

        networkExecutor.execute {

            try {

                httpPost(
                    "http://$host:$CONTROL_PORT" +
                        "/plugins/games/$action$query"
                )

                runOnUiThread {
                    statusText.text =
                        when (action) {
                            "recovery-resume" ->
                                "Recovery save loaded"

                            "recovery-copy" ->
                                "Recovery save copied to slot $slot"

                            else ->
                                "Recovery save discarded"
                        }

                    refreshCurrentGameLibraryView()

                    onSuccess?.invoke()
                }

            } catch (error: Exception) {

                val replacementRequired =
                    action == "recovery-copy" &&
                        !replace &&
                        error.message
                            ?.contains(
                                "explicit replacement confirmation is required",
                                ignoreCase = true
                            ) == true

                runOnUiThread {

                    if (replacementRequired) {

                        statusText.text =
                            "Profile save slot $slot is occupied"

                        AlertDialog.Builder(this)
                            .setTitle("Replace Profile Save?")
                            .setMessage(
                                "Slot $slot already contains a save.\n\n" +
                                    "Replace this slot completely?"
                            )
                            .setPositiveButton(
                                "Replace Completely"
                            ) { _, _ ->
                                requestRecoveryAction(
                                    action = action,
                                    slot = slot,
                                    replace = true,
                                    onSuccess = onSuccess
                                )
                            }
                            .setNegativeButton(
                                "Cancel",
                                null
                            )
                            .show()

                        return@runOnUiThread
                    }

                    statusText.text =
                        "Recovery save action failed"

                    AlertDialog.Builder(this)
                        .setTitle(
                            "Recovery Save"
                        )
                        .setMessage(
                            sanitizeGameNetworkError(
                                error,
                                host
                            )
                        )
                        .setPositiveButton(
                            "OK",
                            null
                        )
                        .show()
                }
            }
        }
    }


    private fun showGameSessionBanner(
        title: String,
        paused: Boolean,
        discs: DiscChange.State? = null
    ) {

        // B71: the session's discs (null on a one-disc game, an old host, or the property off)
        gameSessionDiscs =
            discs

        gameSessionActive =
            true

        gameSessionPaused =
            paused

        gameSessionTitle =
            title.ifBlank {
                "Game"
            }

        if (player == null) {
            updateNowPlayingUi()
        } else {
            playingLinesRedraw()   // B418 (queue DI): a movie plays here: the game's row still drawn (offered only)
        }
    }


    private fun clearGameSessionBanner() {

        clearGamePausedFrame()

        gameSessionActive =
            false

        gameSessionPaused =
            false

        gameSessionTitle =
            null

        gameSessionDiscs =
            null

        updateNowPlayingUi()
        playingLinesRedraw()   // B417 (queue DI): a game's line never outlives the game (offered only)
    }


    // D-BASE-R2 piece 3. `retry` paces the success-side re-poll while a
    // session is unpausing; `unreachableRetry` is separate and counts
    // consecutive failures to reach the companion. A failed poll used to be
    // swallowed, which left "NOW PLAYING" on screen indefinitely once the
    // companion was gone — the state the first autonomous teardown left the
    // onn in. After UNREACHABLE_RETRIES attempts the banner is cleared and
    // the status line says so, rather than showing a session that cannot be
    // confirmed.
    private fun refreshGameSessionBanner(
        retry: Int = 0,
        unreachableRetry: Int = 0
    ) {

        val host =
            getCompanionHost()

        if (host.isBlank()) {
            return
        }

        networkExecutor.execute {

            try {

                val json =
                    JSONObject(
                        httpGet(
                            "http://$host:$CONTROL_PORT" +
                                "/plugins/games/status"
                        )
                    )

                // B333: the hub's word on casts, from the read the banner already makes (no `cast`: nothing runs)
                castReadOffer(json)

                val active =
                    json.optBoolean(
                        "active",
                        false
                    )

                val paused =
                    json.optBoolean(
                        "paused",
                        false
                    )

                val title =
                    json.optJSONObject(
                        "game"
                    )
                        ?.optString(
                            "title",
                            "Game"
                        )
                        ?: "Game"

                runOnUiThread {

                    // D-BASE-R3c2: the recovery prompt is no longer raised
                    // by this poll; it is offered by the game tile, before
                    // a launch, and only when no session is live.

                    // A reachable companion retires the unreachable
                    // notice; nothing else rewrites this line, so without
                    // this it would stand for the rest of the session and
                    // be its own stale assertion.
                    if (
                        statusText.text.toString() ==
                        UNREACHABLE_STATUS_TEXT
                    ) {
                        statusText.text =
                            "Connected: ${shownHost(host)}"
                    }

                    menuRedrawOnHubAnswered("status")   // B408: an empty top catalog read again

                    if (active) {

                        showGameSessionBanner(
                            title,
                            paused,
                            discs = readDiscState(json)
                        )

                        if (
                            !paused &&
                            retry < 4
                        ) {

                            playbackUiHandler.postDelayed(
                                {
                                    refreshGameSessionBanner(
                                        retry + 1,
                                        0
                                    )
                                },
                                350L
                            )
                        }

                    } else {

                        clearGameSessionBanner()
                    }
                }

            } catch (error: Exception) {

                if (retry == 0 && unreachableRetry == 0) {
                    Log.d(
                        TAG,
                        "Game-session refresh unavailable",
                        error
                    )
                }

                runOnUiThread {

                    if (
                        unreachableRetry <
                        UNREACHABLE_RETRIES
                    ) {

                        playbackUiHandler.postDelayed(
                            {
                                refreshGameSessionBanner(
                                    retry,
                                    unreachableRetry + 1
                                )
                            },
                            UNREACHABLE_RETRY_DELAY_MS
                        )

                    } else {

                        clearGameSessionBanner()

                        statusText.text =
                            UNREACHABLE_STATUS_TEXT

                        castApply(castMenu.onUnreachable())   // B340

                        overlayStatusUnreachable()   // B342: read again by itself while its own connection runs
                    }
                }
            }
        }
    }


    private fun completeGameLaunchHandoff(
        title: String,
        autoOpen: Boolean,
        nativeReady: Boolean,
        nativeMessage: String,
        hostWindowPolicySupported: Boolean,
        hostWindowFound: Boolean,
        streamWarning: String
    ) {

        if (
            autoOpen &&
            nativeReady &&
            (
                !hostWindowPolicySupported ||
                hostWindowFound
            )
        ) {

            statusText.text =
                "Opening $title..."

            openNativeGameStream(ownerChecked = true)   // B351: the launch's own answer is the hub's word

        } else if (autoOpen) {

            statusText.text =
                "Game paused - stream preflight unavailable"

            val reasons =
                mutableListOf<String>()

            if (!nativeReady) {
                reasons.add(
                    nativeMessage.ifBlank {
                        "Native streaming is not ready."
                    }
                )
            }

            if (
                hostWindowPolicySupported &&
                !hostWindowFound
            ) {
                reasons.add(
                    "The managed RetroArch window was not " +
                        "confirmed by the host-coexistence preflight."
                )
            }

            if (
                reasons.isEmpty() &&
                streamWarning.isNotBlank()
            ) {
                reasons.add(
                    streamWarning
                )
            }

            AlertDialog.Builder(
                this
            )
                .setTitle(
                    "Game ready, stream not opened"
                )
                .setMessage(
                    reasons.joinToString(
                        separator = "\n\n"
                    ).ifBlank {
                        "The game remains safely paused in PrivyHub."
                    }
                )
                .setPositiveButton(
                    "OK",
                    null
                )
                .show()

        } else {

            statusText.text =
                "Paused on companion: $title"
        }
    }


    private fun showGameSlotDialog(
        action: String,
        endAfterSave: Boolean = false,
        onSuccess: (() -> Unit)? = null
    ) {

        val saving =
            action == "save-state"

        val loading =
            action == "load-state"

        if (!saving && !loading) {
            return
        }

        if (!gameSessionActive) {
            return
        }

        val host =
            getCompanionHost()

        if (host.isBlank()) {
            showCompanionSettings()
            return
        }

        statusText.text =
            "Checking save slots..."

        networkExecutor.execute {

            var details: JSONArray? =
                null

            try {
                val status =
                    JSONObject(
                        httpGet(
                            "http://$host:$CONTROL_PORT" +
                                "/plugins/games/status"
                        )
                    )

                details =
                    status.optJSONArray(
                        "save_state_slot_details"
                    )
            } catch (error: Exception) {
                Log.d(
                    TAG,
                    "Save-slot metadata unavailable",
                    error
                )
            }

            runOnUiThread {
                showGameSlotDialogResolved(
                    action = action,
                    endAfterSave = endAfterSave,
                    details = details,
                    onSuccess = onSuccess
                )
            }
        }
    }


    private fun showGameSlotDialogResolved(
        action: String,
        endAfterSave: Boolean,
        details: JSONArray?,
        onSuccess: (() -> Unit)?
    ) {

        val saving =
            action == "save-state"

        val slots =
            Array(3) { index ->
                buildGameSlotLabel(
                    slot = index + 1,
                    details = details
                )
            }

        statusText.text =
            if (gameSessionPaused) {
                "Game paused"
            } else {
                "Game running"
            }

        AlertDialog.Builder(this)
            .setTitle(
                GameCheatUiState.dialogTitle(
                    this,
                    if (saving) {
                        "Save State"
                    } else {
                        "Load State"
                    }
                )
            )
            .setItems(
                slots
            ) { _, which ->

                val slot =
                    which + 1

                val detail =
                    findGameSlotDetail(
                        slot,
                        details
                    )

                if (
                    !saving &&
                    detail != null &&
                    !detail.optBoolean(
                        "exists",
                        false
                    )
                ) {
                    statusText.text =
                        "Slot $slot is empty"
                    return@setItems
                }

                requestGameStateAction(
                    action = action,
                    slot = slot,
                    onSuccess =
                        if (
                            saving &&
                            endAfterSave
                        ) {
                            {
                                stopGameOnCompanion(savedSlot = slot)   // B431: the playing device is told the slot
                            }
                        } else {
                            onSuccess
                        }
                )
            }
            .setNegativeButton(
                "Cancel",
                null
            )
            .show()
    }


    private fun findGameSlotDetail(
        slot: Int,
        details: JSONArray?
    ): JSONObject? {

        if (details == null) {
            return null
        }

        for (index in 0 until details.length()) {
            val item =
                details.optJSONObject(
                    index
                ) ?: continue

            if (
                item.optInt(
                    "slot",
                    0
                ) == slot
            ) {
                return item
            }
        }

        return null
    }


    // PrivyHub A2/A3 patch 07: game-qualified slot labels
    private fun buildGameSlotLabel(
        slot: Int,
        details: JSONArray?
    ): String {

        val item =
            findGameSlotDetail(
                slot,
                details
            )

        if (item == null) {
            return "Slot $slot"
        }

        val gameTitle =
            item.optString(
                "game_title",
                ""
            ).trim()

        val prefix =
            if (gameTitle.isNotBlank()) {
                "Slot $slot - $gameTitle"
            } else {
                "Slot $slot"
            }

        if (
            item.optBoolean(
                "ambiguous",
                false
            )
        ) {
            return "$prefix - Multiple matching saves"
        }

        if (
            !item.optBoolean(
                "exists",
                false
            )
        ) {
            return "$prefix - Empty"
        }

        val modifiedMs =
            item.optLong(
                "modified_unix_ms",
                0L
            )

        val sizeBytes =
            item.optLong(
                "size_bytes",
                0L
            )

        val savedText =
            if (modifiedMs > 0L) {
                java.text.DateFormat
                    .getDateTimeInstance(
                        java.text.DateFormat.SHORT,
                        java.text.DateFormat.SHORT
                    )
                    .format(
                        java.util.Date(
                            modifiedMs
                        )
                    )
            } else {
                "Saved"
            }

        val sizeText =
            formatGameStateSize(
                sizeBytes
            )

        return "$prefix - $savedText - $sizeText"
    }


    private fun formatGameStateSize(
        sizeBytes: Long
    ): String {

        if (sizeBytes <= 0L) {
            return "unknown size"
        }

        val megabyte =
            1024.0 * 1024.0

        return if (
            sizeBytes >= megabyte
        ) {
            String.format(
                java.util.Locale.US,
                "%.1f MB",
                sizeBytes / megabyte
            )
        } else {
            val kilobytes =
                maxOf(
                    1L,
                    sizeBytes / 1024L
                )

            "$kilobytes KB"
        }
    }


    private fun showGameEndDialog(fromRow: Boolean = false) {

        if (!gameSessionActive) {
            return
        }

        // B346: with the hub's switch, END on another device's game ends nothing: the words and Switch here
        // B429 (queue DM): the row menu's End is the real END box (it reaches the game where it plays)
        if (!(fromRow && movieMoveOffered) && Cast.showsSwitchHere(castSwitch, true, castOwnedHere)) {
            AlertDialog.Builder(this)
                .setTitle("End Game")
                .setMessage(Cast.refusedWords(null, castOwnerName))
                .setPositiveButton(Cast.SWITCH_HERE) { _, _ -> castSwitchHere() }
                .setNegativeButton("Cancel", null)
                .show()
            return
        }
        // B429: Move to leaves the END box (the user: "remove the move to on hitting end"): its question, Don't Save, Save
        if (!com.safeiot.privyhub.streaming.RowMenu.endBoxHasMoveTo(movieMoveOffered)) {
            showGameEndDialogWith(emptyList())
            return
        }
        if (castSwitch) {
            val host = getCompanionHost()
            if (host.isNotBlank()) {
                networkExecutor.execute {
                    val targets = castReadAll(host)
                    runOnUiThread { showGameEndDialogWith(targets, switchOn = true) }
                }
                return
            }
        }
        // B333: with the hub's casts, the devices it can move to are read first ("Move to …"); else today's dialog
        if (castOffered) {
            castWithTargets(Cast.moveClass(castDeviceClass)) { targets -> showGameEndDialogWith(targets) }
            return
        }

        showGameEndDialogWith(emptyList())
    }


    private fun showGameEndDialogWith(
        castTargets: List<Cast.Target>,
        switchOn: Boolean = false
    ) {

        val castMoveLabel =
            if (switchOn) Cast.moveToLabel(castTargets) else Cast.moveLabel(castDeviceClass, castTargets)

        val builder = AlertDialog.Builder(this)
            .setTitle(
                "End Game"
            )
            .setMessage(
                "Save a state before ending?"
            )
            .setPositiveButton(
                "Save"
            ) { _, _ ->

                showGameSlotDialog(
                    action = "save-state",
                    endAfterSave = true
                )
            }
            .setNegativeButton(
                "Don't Save"
            ) { _, _ ->

                stopGameOnCompanion()
            }

        // B333: "Move to TV" / "Move to <name>" in the third place (Back still cancels); none: today's Cancel
        if (castMoveLabel != null) {
            builder.setNeutralButton(castMoveLabel) { _, _ ->
                if (castTargets.isEmpty()) castSay(Cast.nobodyWords(castUnable))   // B346: why, per device
                else castChooseThen(castTargets) { castMove(it) }
            }
        } else {
            builder.setNeutralButton("Cancel", null)
        }
        builder.show()
    }


    private fun isIdempotentLoadTransportFailure(
        error: Throwable
    ): Boolean {

        var current: Throwable? =
            error

        while (current != null) {
            if (
                current is java.net.SocketTimeoutException ||
                current is java.net.ConnectException ||
                current is java.net.NoRouteToHostException
            ) {
                return true
            }
            current = current.cause
        }
        return false
    }


    private fun sanitizeGameNetworkError(
        error: Throwable,
        host: String
    ): String {

        // B334: the app's own words, never a status code or the hub's raw body
        val message =
            com.safeiot.privyhub.streaming.HubWords.plain(
                error.message
                    ?: "Unknown error"
            )

        return if (host.isBlank()) {
            message
        } else {
            message.replace(
                host,
                "<companion-host>"
            )
        }
    }


        // PRIVYHUB_A7_PATCH_10V5_CHEAT_SAVE_REPLACE_CONFIRMATION
private fun requestGameStateAction(
        action: String,
        slot: Int,
        onSuccess: (() -> Unit)? = null,
        replace: Boolean = false,
        transportRetryAttempt: Int = 0
    ) {

        val endpoint =
            when (action) {
                "save-state" -> "save-state"
                "load-state" -> "load-state"
                else -> return
            }

        if (slot !in 1..3) {
            return
        }

        val host =
            getCompanionHost()

        if (host.isBlank()) {
            showCompanionSettings()
            return
        }

        val loading =
            endpoint == "load-state"

        statusText.text =
            if (loading) {
                "Loading state slot $slot..."
            } else {
                "Saving state slot $slot..."
            }

        val replaceQuerySuffix =
            if (endpoint == "save-state" && replace) {
                "&replace=true"
            } else {
                ""
            }

        networkExecutor.execute {

            try {

                val result =
                    JSONObject(
                        httpPost(
                            "http://$host:$CONTROL_PORT" +
                                "/plugins/games/$endpoint" +
                                "?slot=$slot$replaceQuerySuffix" +
                                com.safeiot.privyhub.streaming.RowMenu.gameRowQuery(movieMoveOffered, castOwnedHere)   // B429
                        )
                    )

                // B429: a refusal in the hub's words, never "Saved" / "Loaded" (offered only; off: as before)
                com.safeiot.privyhub.streaming.RowMenu.refusedWords(movieMoveOffered, result.optBoolean("ok", true),
                    result.optString("text"))?.let { w -> runOnUiThread { statusText.text = w }; return@execute }

                val slotDetail =
                    result.optJSONObject(
                        "slot_detail"
                    )

                val detailLabel =
                    buildGameSlotLabel(
                        slot = slot,
                        details =
                            if (slotDetail != null) {
                                JSONArray().apply {
                                    put(slotDetail)
                                }
                            } else {
                                null
                            }
                    )

                runOnUiThread {
                    statusText.text =
                        if (loading) {
                            // B432: a row's Load on a playing game: the hub's "Loaded slot N on <name>" (else as before)
                            com.safeiot.privyhub.streaming.RemoteEnd.askerWords(movieMoveOffered,
                                if (result.optBoolean("resumed", false)) result.optString("text") else "",
                                "Loaded $detailLabel")
                        } else {
                            "Saved $detailLabel"
                        }

                    if (!loading) {
                        refreshCurrentGameLibraryView()
                    }

                    onSuccess?.invoke()
                }

            } catch (error: Exception) {

                if (
                    loading &&
                    transportRetryAttempt < 1 &&
                    isIdempotentLoadTransportFailure(
                        error
                    )
                ) {
                    Log.w(
                        TAG,
                        "Load-state transport failed; retrying once",
                        error
                    )

                    runOnUiThread {
                        statusText.text =
                            "Load response unavailable - retrying once..."

                        requestGameStateAction(
                            action = action,
                            slot = slot,
                            onSuccess = onSuccess,
                            replace = replace,
                            transportRetryAttempt =
                                transportRetryAttempt + 1
                        )
                    }

                    return@execute
                }

                Log.e(
                    TAG,
                    "Game state action failed",
                    error
                )

                val replacementRequired =
                    endpoint == "save-state" &&
                        !replace &&
                        error.message
                            ?.contains(
                                "explicit replacement confirmation is required",
                                ignoreCase = true
                            ) == true

                runOnUiThread {
                    if (replacementRequired) {
                        val profileLabel =
                            GameCheatUiState.currentProfileLabel(this)

                        statusText.text =
                            "Profile save slot $slot is occupied"

                        AlertDialog.Builder(this)
                            .setTitle("Replace Profile Save?")
                            .setMessage(
                                "Slot $slot already contains a save in:\n\n" +
                                    "$profileLabel\n\n" +
                                    "Replace this slot completely?\n\n" +
                                    "Normal saves and other profiles " +
                                    "are not affected."
                            )
                            .setPositiveButton(
                                "Replace Completely"
                            ) { _, _ ->
                                requestGameStateAction(
                                    action = action,
                                    slot = slot,
                                    onSuccess = onSuccess,
                                    replace = true
                                )
                            }
                            .setNegativeButton(
                                "Cancel",
                                null
                            )
                            .show()
                    } else {
                        statusText.text =
                            if (loading) {
                                "Load state failed"
                            } else {
                                "Save state failed"
                            }

                        val stateDialog =
                            AlertDialog.Builder(this)
                            .setTitle(
                                "Game State"
                            )
                            .setMessage(
                                sanitizeGameNetworkError(
                                    error,
                                    host
                                )
                            )
                            .setPositiveButton(
                                "OK",
                                null
                            )

                        // B334: a load refused while the game is still starting gets the app's retry (the stream
                        // still waits for the load: Continue's onSuccess runs only after it)
                        if (
                            loading &&
                            com.safeiot.privyhub.streaming.HubWords.retryable(error.message)
                        ) {
                            stateDialog.setNegativeButton(
                                com.safeiot.privyhub.streaming.HubWords.TRY_AGAIN
                            ) { _, _ ->
                                requestGameStateAction(
                                    action = action,
                                    slot = slot,
                                    onSuccess = onSuccess
                                )
                            }
                        }

                        stateDialog.show()
                    }
                }
            }
        }
    }


    // B71: the host's `discs` / `disc` (absent keys or the property off -> null -> today's bar)
    private fun readDiscState(
        json: JSONObject?
    ): DiscChange.State? {

        if (!discChangeOn || json == null || !json.has("discs")) {
            return null
        }

        return DiscChange.fromValues(
            json.optInt("discs", 0),
            if (json.has("disc") && !json.isNull("disc")) json.optInt("disc", 0) else null
        )
    }


    // B74: "Change discs only when the game asks…" with "I understand" (remembered), then B71's chooser
    private fun showDiscWarningThenChooser() {

        if (gameSessionDiscs == null || !gameSessionPaused) {
            return
        }

        val prefs =
            getSharedPreferences(
                PREFS_NAME,
                MODE_PRIVATE
            )

        if (!DiscSafe.needsWarning(discSafeOn, prefs.getBoolean(DiscSafe.PREF_UNDERSTOOD, false))) {
            showDiscChooser()
            return
        }

        AlertDialog.Builder(this)
            .setTitle(
                DiscSafe.TITLE
            )
            .setMessage(
                DiscSafe.WARNING
            )
            .setPositiveButton(
                DiscSafe.UNDERSTAND
            ) { _, _ ->

                prefs.edit()
                    .putBoolean(
                        DiscSafe.PREF_UNDERSTOOD,
                        true
                    )
                    .apply()

                showDiscChooser()
            }
            .setNegativeButton(
                "Cancel",
                null
            )
            .show()
    }


    private fun showDiscChooser() {

        val state =
            gameSessionDiscs
                ?: return

        if (!gameSessionPaused) {
            return
        }

        AlertDialog.Builder(this)
            .setTitle(
                "Change disc"
            )
            .setItems(
                DiscChange.choices(state).toTypedArray()
            ) { _, which ->

                requestDiscSwap(
                    DiscChange.discForChoice(which)
                )
            }
            .setNegativeButton(
                "Cancel",
                null
            )
            .show()
    }


    private fun requestDiscSwap(
        disc: Int
    ) {

        val host =
            getCompanionHost()

        if (host.isBlank()) {
            showCompanionSettings()
            return
        }

        statusText.text =
            DiscChange.progressLine(disc)

        gameDiscButton.isEnabled =
            false

        networkExecutor.execute {

            try {

                val result =
                    JSONObject(
                        httpPost(
                            "http://$host:$CONTROL_PORT" +
                                "/plugins/games/${DiscChange.ENDPOINT}" +
                                "?${DiscChange.query(disc)}"
                        )
                    )

                val state =
                    readDiscState(
                        result
                    )

                runOnUiThread {

                    if (state != null) {
                        gameSessionDiscs =
                            state
                    }

                    gameDiscButton.isEnabled =
                        gameSessionPaused

                    // B74: "Disc j of n — if the game freezes, use LOAD or END" (property off: B71's line)
                    statusText.text =
                        (state ?: gameSessionDiscs)
                            ?.let {
                                if (discSafeOn) DiscSafe.afterChangeLine(it) else DiscChange.statusLine(it)
                            }
                            ?: "Disc $disc"

                    nowPlayingProgress.text =
                        gameSessionStreamStatusText()
                }

            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "Disc change failed",
                    error
                )

                runOnUiThread {

                    gameDiscButton.isEnabled =
                        gameSessionPaused

                    statusText.text =
                        "Disc change failed"

                    AlertDialog.Builder(this)
                        .setTitle(
                            "Change disc"
                        )
                        .setMessage(
                            sanitizeGameNetworkError(
                                error,
                                host
                            )
                        )
                        .setPositiveButton(
                            "OK",
                            null
                        )
                        .show()
                }
            }
        }
    }


    // B407: [onEnded] runs once the hub answered the end (null = today's end, nothing after)
    private fun stopGameOnCompanion(onEnded: (() -> Unit)? = null, savedSlot: Int? = null) {

        val host =
            getCompanionHost()

        if (host.isBlank()) {
            return
        }

        statusText.text =
            "Ending game..."

        gameSaveButton.isEnabled =
            false

        gameLoadButton.isEnabled =
            false

        gameEndButton.isEnabled =
            false

        gameDiscButton.isEnabled =
            false

        networkExecutor.execute {

            try {

                val json =
                    JSONObject(
                        httpPost(
                            "http://$host:$CONTROL_PORT" +
                                "/plugins/games/stop" +
                                com.safeiot.privyhub.streaming.RowMenu.gameRowQuery(movieMoveOffered, castOwnedHere).replaceFirst("&", "?") +   // B429
                                com.safeiot.privyhub.streaming.RemoteEnd.savedSuffix(   // B431: `saved=N` after the box's Save
                                    com.safeiot.privyhub.streaming.RowMenu.gameRowQuery(movieMoveOffered, castOwnedHere), savedSlot)
                        )
                    )
                // B429: a refusal in the hub's words, never "Game ended" (offered only; off: as before)
                com.safeiot.privyhub.streaming.RowMenu.refusedWords(movieMoveOffered, json.optBoolean("ok", true),
                    json.optString("text"))?.let { w -> runOnUiThread { statusText.text = w }; return@execute }

                val graceful =
                    json.optBoolean(
                        "graceful",
                        false
                    )

                runOnUiThread {

                    clearGameSessionBanner()

                    statusText.text =
                        if (graceful) {
                            // B431: a row's End: the hub's "Ended on <name>" (off, or none: as before)
                            com.safeiot.privyhub.streaming.RemoteEnd.askerWords(movieMoveOffered,
                                json.optString("ended_text"), "Game ended")
                        } else {
                            "Game ended with forced shutdown"
                        }

                    onEnded?.invoke()   // B407: Start Fresh after a failed resume

                    if (!graceful) {

                        AlertDialog.Builder(this)
                            .setTitle(
                                "Game Ended"
                            )
                            .setMessage(
                                "RetroArch required a forced shutdown. " +
                                    "Normal in-game save persistence is not " +
                                    "considered verified for this run."
                            )
                            .setPositiveButton(
                                "OK",
                                null
                            )
                            .show()
                    }
                }

            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "Failed to end game",
                    error
                )

                runOnUiThread {

                    gameSaveButton.isEnabled =
                        gameSessionPaused

                    gameLoadButton.isEnabled =
                        gameSessionPaused

                    gameEndButton.isEnabled =
                        true

                    gameDiscButton.isEnabled =
                        gameSessionPaused

                    statusText.text =
                        "Game end failed"

                    AlertDialog.Builder(this)
                        .setTitle(
                            "End Game"
                        )
                        .setMessage(
                            sanitizeGameNetworkError(
                                error,
                                host
                            )
                        )
                        .setPositiveButton(
                            "OK",
                            null
                        )
                        .show()
                }
            }
        }
    }






    private fun formatGameSize(
        sizeBytes: Long
    ): String {

        if (sizeBytes < 1024L) {

            return "$sizeBytes B"
        }

        val kib =
            sizeBytes /
                1024.0

        if (kib < 1024.0) {

            return String.format(
                "%.1f KB",
                kib
            )
        }

        val mib =
            kib /
                1024.0

        if (mib < 1024.0) {

            return String.format(
                "%.1f MB",
                mib
            )
        }

        return String.format(
            "%.2f GB",
            mib /
                1024.0
        )
    }


    /*
     * ----------------------------------------------------------------
     * SOURCE CONTROL
     * ----------------------------------------------------------------
     */


    private fun startSource(
        node: SourceNode
    ) {

        val directPlayback =
            node.playback

        val directUrl =
            directPlayback?.url


        if (
            directPlayback != null &&
            !directUrl.isNullOrBlank()
        ) {

            statusText.text =
                "Starting ${node.name}..."


            beginPlayback(
                node = node,
                playback = directPlayback,
                mediaUrl = directUrl,
                startPositionMs = 0L,
                clearSavedProgress = false
            )


            val companionHost =
                getCompanionHost()

            if (companionHost.isNotBlank()) {

                networkExecutor.execute {

                    try {

                        httpPost(
                            "http://$companionHost:$CONTROL_PORT/stop"
                        )

                    } catch (error: Exception) {

                        Log.w(
                            TAG,
                            "Unable to stop previous companion source",
                            error
                        )
                    }
                }
            }

            return
        }


        val host =
            getCompanionHost()


        if (host.isBlank()) {

            showCompanionSettings()

            return
        }


        releasePlayer()


        statusText.text =
            "Starting ${node.name}..."


        networkExecutor.execute {

            try {

                val response =
                    httpPost(
                        "http://$host:$CONTROL_PORT" +
                            "/sources/${node.id}/start"
                    )


                val playback =
                    parseStartedSourcePlayback(
                        response
                    )


                val mediaUrl =
                    "http://$host:" +
                        "${playback.port}" +
                        playback.path


                runOnUiThread {

                    handleReadySource(
                        node = node,
                        playback = playback,
                        mediaUrl = mediaUrl
                    )
                }

            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "Failed to start source ${node.id}",
                    error
                )


                runOnUiThread {

                    statusText.text =
                        "Failed: ${node.name}"
                }
            }
        }
    }


    private fun handleReadySource(
        node: SourceNode,
        playback: PlaybackInfo,
        mediaUrl: String
    ) {

        if (
            playback.type !=
            "vod"
        ) {

            beginPlayback(
                node = node,
                playback = playback,
                mediaUrl = mediaUrl,
                startPositionMs = 0L,
                clearSavedProgress = false
            )

            return
        }


        val progress =
            loadProgress(
                node.id
            )


        if (
            progress != null &&
            !progress.completed &&
            progress.positionMs >=
                MIN_RESUME_POSITION_MS
        ) {

            val resumeLabel =
                formatTime(
                    progress.positionMs
                )


            val dialog =
                AlertDialog.Builder(this)
                    .setTitle(
                        node.name
                    )
                    .setMessage(
                        "Resume from $resumeLabel?"
                    )
                    .setPositiveButton(
                        "Resume"
                    ) { _, _ ->

                        beginPlayback(
                            node = node,
                            playback = playback,
                            mediaUrl = mediaUrl,
                            startPositionMs =
                                progress.positionMs,
                            clearSavedProgress =
                                false
                        )
                    }
                    .setNegativeButton(
                        "Start Over"
                    ) { _, _ ->

                        beginPlayback(
                            node = node,
                            playback = playback,
                            mediaUrl = mediaUrl,
                            startPositionMs = 0L,
                            clearSavedProgress =
                                true
                        )
                    }
                    .create()


            dialog.setOnCancelListener {

                statusText.text =
                    "Ready: ${node.name}"
            }


            dialog.show()

            return
        }


        /*
         * Completed media, or a trivial saved position,
         * begins at the start.
         */
        beginPlayback(
            node = node,
            playback = playback,
            mediaUrl = mediaUrl,
            startPositionMs = 0L,
            clearSavedProgress =
                progress?.completed == true
        )
    }


    private fun beginPlayback(
        node: SourceNode,
        playback: PlaybackInfo,
        mediaUrl: String,
        startPositionMs: Long,
        clearSavedProgress: Boolean
    ) {

        if (clearSavedProgress) {

            clearProgress(
                node.id
            )
        }


        activeSourceId =
            node.id


        statusText.text =
            if (
                startPositionMs >
                0L
            ) {

                "Resuming: ${node.name}"

            } else {

                "Playing: ${node.name}"
            }


        renderCurrentPage()


        playMedia(
            sourceId = node.id,
            sourceName = node.name,
            url = mediaUrl,
            playback = playback,
            startPositionMs =
                startPositionMs
        )
    }


    private fun parseStartedSourcePlayback(
        jsonText: String
    ): PlaybackInfo {

        val root =
            JSONObject(
                jsonText
            )


        if (
            !root.optBoolean(
                "ok",
                false
            )
        ) {

            throw IllegalStateException(
                root.optString(
                    "error",
                    "Companion rejected source"
                )
            )
        }


        val source =
            root.getJSONObject(
                "source"
            )


        val playback =
            source.getJSONObject(
                "playback"
            )


        return PlaybackInfo(
            type =
                playback.getString(
                    "type"
                ),
            port =
                playback.optInt(
                    "port",
                    DEFAULT_MEDIA_PORT
                ),
            path =
                playback.getString(
                    "path"
                ),
            url =
                playback.optString(
                    "url",
                    ""
                ).takeIf {
                    it.isNotBlank()
                },
            referrer =
                playback.optString(
                    "referrer",
                    ""
                ).takeIf {
                    it.isNotBlank()
                },
            userAgent =
                playback.optString(
                    "user_agent",
                    ""
                ).takeIf {
                    it.isNotBlank()
                }
        )
    }


    private fun stopPlaybackAndRemoteSource() {

        releasePlayer()

        activeSourceId =
            null

        renderCurrentPage()

        statusText.text =
            "Stopping..."


        val host =
            getCompanionHost()


        if (host.isBlank()) {

            statusText.text =
                "Stopped"

            return
        }


        networkExecutor.execute {

            try {

                httpPost(
                    "http://$host:$CONTROL_PORT/stop"
                )


                runOnUiThread {

                    statusText.text =
                        "Stopped"
                }

            } catch (error: Exception) {

                Log.e(
                    TAG,
                    "Failed to stop companion source",
                    error
                )


                runOnUiThread {

                    statusText.text =
                        "Stopped locally; control error"
                }
            }
        }
    }


    /*
     * ----------------------------------------------------------------
     * PLAYBACK PROGRESS
     * ----------------------------------------------------------------
     */


    private fun progressKey(
        sourceId: String,
        field: String
    ): String {

        return "progress.$sourceId.$field"
    }


    private fun loadProgress(
        sourceId: String
    ): PlaybackProgress? {

        val prefs =
            getSharedPreferences(
                PREFS_NAME,
                MODE_PRIVATE
            )


        val positionKey =
            progressKey(
                sourceId,
                "position_ms"
            )


        if (
            !prefs.contains(
                positionKey
            )
        ) {

            return null
        }


        return PlaybackProgress(
            positionMs =
                prefs.getLong(
                    positionKey,
                    0L
                ),
            durationMs =
                prefs.getLong(
                    progressKey(
                        sourceId,
                        "duration_ms"
                    ),
                    0L
                ),
            updatedAtMs =
                prefs.getLong(
                    progressKey(
                        sourceId,
                        "updated_at_ms"
                    ),
                    0L
                ),
            completed =
                prefs.getBoolean(
                    progressKey(
                        sourceId,
                        "completed"
                    ),
                    false
                )
        )
    }


    private fun saveProgress(
        sourceId: String,
        positionMs: Long,
        durationMs: Long,
        completed: Boolean
    ) {

        getSharedPreferences(
            PREFS_NAME,
            MODE_PRIVATE
        )
            .edit()
            .putLong(
                progressKey(
                    sourceId,
                    "position_ms"
                ),
                positionMs
            )
            .putLong(
                progressKey(
                    sourceId,
                    "duration_ms"
                ),
                durationMs
            )
            .putLong(
                progressKey(
                    sourceId,
                    "updated_at_ms"
                ),
                System.currentTimeMillis()
            )
            .putBoolean(
                progressKey(
                    sourceId,
                    "completed"
                ),
                completed
            )
            .apply()
    }


    private fun clearProgress(
        sourceId: String
    ) {

        getSharedPreferences(
            PREFS_NAME,
            MODE_PRIVATE
        )
            .edit()
            .remove(
                progressKey(
                    sourceId,
                    "position_ms"
                )
            )
            .remove(
                progressKey(
                    sourceId,
                    "duration_ms"
                )
            )
            .remove(
                progressKey(
                    sourceId,
                    "updated_at_ms"
                )
            )
            .remove(
                progressKey(
                    sourceId,
                    "completed"
                )
            )
            .apply()
    }


    private fun saveCurrentProgress(
        forceCompleted: Boolean =
            false
    ) {

        val sourceId =
            currentSourceId
                ?: return

        val playback =
            currentPlayback
                ?: return

        if (
            playback.type !=
            "vod"
        ) {

            return
        }


        val exoPlayer =
            player
                ?: return


        val positionMs =
            exoPlayer.currentPosition
                .coerceAtLeast(
                    0L
                )


        val rawDurationMs =
            exoPlayer.duration


        val durationMs =
            if (
                rawDurationMs ==
                C.TIME_UNSET ||
                rawDurationMs <
                0L
            ) {

                0L

            } else {

                rawDurationMs
            }


        val completed =
            forceCompleted ||
                isEffectivelyCompleted(
                    positionMs =
                        positionMs,
                    durationMs =
                        durationMs
                )


        saveProgress(
            sourceId = sourceId,
            positionMs = positionMs,
            durationMs = durationMs,
            completed = completed
        )
    }


    private fun isEffectivelyCompleted(
        positionMs: Long,
        durationMs: Long
    ): Boolean {

        if (
            durationMs <=
            0L
        ) {

            return false
        }


        val remainingMs =
            (
                durationMs -
                positionMs
            ).coerceAtLeast(
                0L
            )


        val twoPercent =
            (
                durationMs *
                0.02
            ).toLong()


        val completionWindowMs =
            minOf(
                120_000L,
                twoPercent.coerceAtLeast(
                    10_000L
                )
            )


        return remainingMs <=
            completionWindowMs
    }


    private fun restartCurrentVod() {

        val exoPlayer =
            player
                ?: return

        val sourceId =
            currentSourceId
                ?: return

        val sourceName =
            currentSourceName
                ?: "VOD"

        val playback =
            currentPlayback
                ?: return


        if (
            playback.type !=
            "vod"
        ) {

            return
        }


        clearProgress(
            sourceId
        )


        exoPlayer.seekTo(
            0L
        )

        exoPlayer.playWhenReady =
            true


        statusText.text =
            "Restarted: $sourceName"


        updateNowPlayingUi()
    }


    /*
     * ----------------------------------------------------------------
     * FULL SCREEN
     * ----------------------------------------------------------------
     */


    private fun movePlayerViewTo(
        host: ViewGroup
    ) {

        val currentParent =
            playerView.parent
                as? ViewGroup


        if (currentParent === host) {

            return
        }


        currentParent?.removeView(
            playerView
        )


        host.addView(
            playerView,
            ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
            )
        )
    }


    private fun setFullscreenMode(
        fullscreen: Boolean
    ) {

        if (
            fullscreen &&
            player == null
        ) {

            return
        }


        if (
            fullscreen ==
            isFullscreen
        ) {

            return
        }


        isFullscreen =
            fullscreen

        // B450 (queue DS): the background's lift not behind the movie's full screen (look_gradient on; else nothing)
        com.safeiot.privyhub.streaming.LookAndroid.liftFor(findViewById<ViewGroup>(android.R.id.content).getChildAt(0), fullscreen)


        if (fullscreen) {

            /*
             * Move the same PlayerView instead of creating a second decoder
             * or video surface. The catalog never participates in sizing the
             * video while browsing.
             */
            movePlayerViewTo(
                fullscreenPlayerHost
            )

            fullscreenPlayerHost.visibility =
                View.VISIBLE

            playingLinesHost?.visibility = View.GONE   // B419 (queue DI): the rows go with the top row

            topControlBar.visibility =
                View.GONE

            statusText.visibility =
                View.GONE

            sourceScroll.visibility =
                View.GONE

            nowPlayingBar.visibility =
                View.GONE


            playerView.useController =
                true

            playerView.requestFocus()

            playerView.showController()

        } else {

            playerView.hideController()

            playerView.useController =
                false


            movePlayerViewTo(
                previewPlayerHost
            )

            fullscreenPlayerHost.visibility =
                View.GONE

            topControlBar.visibility =
                View.VISIBLE

            statusText.visibility =
                View.VISIBLE

            sourceScroll.visibility =
                View.VISIBLE


            updateNowPlayingUi()
            playingLinesRedraw()   // B419 (queue DI)


            playerView.post {

                playerView.requestFocus()
            }
        }
    }


    /*
     * ----------------------------------------------------------------
     * NOW PLAYING
     * ----------------------------------------------------------------
     */


    private fun showNowPlaying() {

        nowPlayingBar.visibility =
            if (isFullscreen) {

                View.GONE

            } else {

                View.VISIBLE
            }
    }


    private fun hideNowPlaying() {

        nowPlayingBar.visibility =
            View.GONE

        nowPlayingTitle.text =
            "Nothing playing"

        nowPlayingProgress.text =
            ""

        playerView.visibility =
            View.VISIBLE

        gameSessionPreview.visibility =
            View.GONE

        gameSessionPreviewLabel.visibility =
            View.GONE

        releaseGamePausedFrameBitmap()

        restartButton.visibility =
            View.VISIBLE

        restartButton.isEnabled =
            false

        gameSaveButton.visibility =
            View.GONE

        gameLoadButton.visibility =
            View.GONE

        gameEndButton.visibility =
            View.GONE

        gameDiscButton.visibility =
            View.GONE

        restorePausedBar()   // B73
    }


    // PrivyHub A3 patch 11v2: frozen gameplay banner frame.
    private fun gamePausedFrameFile():
        File? {

        val title =
            gameSessionTitle
                ?.trim()
                .orEmpty()

        if (title.isBlank()) {
            return null
        }

        return File(
            cacheDir,
            NativeStreamActivity.pausedFrameFileName(
                title
            )
        )
    }


    private fun releaseGamePausedFrameBitmap() {

        gameSessionPreview.setImageDrawable(
            null
        )

        gameSessionPreviewBitmap
            ?.recycle()

        gameSessionPreviewBitmap =
            null
    }


    private fun clearGamePausedFrame() {

        releaseGamePausedFrameBitmap()

        try {
            gamePausedFrameFile()
                ?.delete()
        } catch (_: Exception) {
        }
    }


    private fun loadGamePausedFrame():
        Boolean {

        if (!gameSessionPaused) {
            releaseGamePausedFrameBitmap()
            return false
        }

        val frame =
            gamePausedFrameFile()
                ?: run {
                    releaseGamePausedFrameBitmap()
                    return false
                }

        if (
            !frame.isFile ||
            frame.length() <= 0L
        ) {
            releaseGamePausedFrameBitmap()
            return false
        }

        val bitmap =
            try {
                BitmapFactory.decodeFile(
                    frame.absolutePath
                )
            } catch (_: Exception) {
                null
            }

        if (bitmap == null) {
            releaseGamePausedFrameBitmap()
            return false
        }

        releaseGamePausedFrameBitmap()

        gameSessionPreviewBitmap =
            bitmap

        gameSessionPreview.setImageBitmap(
            bitmap
        )

        return true
    }


    private fun gameSessionStreamStatusText():
        String {

        val sessionPhase =
            if (
                gameSessionPaused
            ) {
                "PAUSED"
            } else {
                "RUNNING"
            }

        // B71: a multi-disc session's disc under the phase ("Disc 2 of 4")
        val discLine =
            gameSessionDiscs
                ?.let { "\n" + DiscChange.statusLine(it) }
                .orEmpty()

        val snapshot =
            GameStreamStatusUi.latestFor(
                gameSessionTitle
            )
                ?: return sessionPhase + discLine

        return sessionPhase +
            discLine +
            "\n" +
            GameStreamStatusUi.compactMetadata(
                snapshot
            )
    }


    private fun showGameSessionBannerUi() {

        // B429 (queue DM): the game's card only on the device holding it; elsewhere its row alone (offered only)
        if (!rowMenuGameCardShown()) {
            rowMenuCardLeaves()
            return
        }
        rowMenuHidCard = false

        showNowPlaying()

        nowPlayingTitle.text =
            gameSessionTitle
                ?: "Game"

        nowPlayingProgress.text =
            gameSessionStreamStatusText()

        playerView.visibility =
            View.GONE

        gameSessionPreview.visibility =
            View.VISIBLE

        val hasPausedFrame =
            loadGamePausedFrame()
        gamePausedFrameShown = hasPausedFrame   // B427: the box comes back with its picture
        if (playingLinesHidBox) playingLinesHidBox = false   // B427: this draw made the box visible again
        com.safeiot.privyhub.streaming.MenuCounters.counts.menuDrawn()   // B426

        castBarKey = castOwnerKey   // B356: the owner word this bar shows
        // B346: another device's game shows "Playing on <name>" / SWITCH HERE; B359: with the in-flight hub, over the
        // paused picture at once (before: hidden whenever a paused picture existed, and a switched game is paused)
        val drawn = Cast.barDrawn(castSwitch, castInflight, castOwnedHere, castOwnerName, gameSessionPaused,
            hasPausedFrame)
        gameSessionPreviewLabel.text = drawn.label

        gameSessionPreviewLabel.visibility =
            if (drawn.labelShown) {
                View.VISIBLE
            } else {
                View.GONE
            }
        if (drawn.labelShown) com.safeiot.privyhub.streaming.MenuCounters.counts.bannerDrawn()   // B426

        gameSessionPreview.isEnabled =
            gameSessionActive

        gameSessionPreviewLabel.isEnabled =
            gameSessionActive

        restartButton.visibility =
            View.GONE

        gameSaveButton.visibility =
            View.VISIBLE

        gameLoadButton.visibility =
            View.VISIBLE

        gameEndButton.visibility =
            View.VISIBLE

        gameSaveButton.isEnabled =
            gameSessionPaused

        gameLoadButton.isEnabled =
            gameSessionPaused

        gameEndButton.isEnabled =
            gameSessionActive

        // B71: only on a multi-disc session; paused only, as SAVE / LOAD
        gameDiscButton.visibility =
            if (DiscChange.showEntry(discChangeOn, gameSessionDiscs)) {
                View.VISIBLE
            } else {
                View.GONE
            }

        gameDiscButton.isEnabled =
            gameSessionPaused

        // B73: the four buttons sized to the screen (three buttons: today's bar, untouched)
        applyPausedBarPlan(
            gameDiscButton.visibility == View.VISIBLE
        )
        playingLinesRedraw()   // B419 (queue DI): the game's line on its own row (offered only; else nothing)
    }


    // G6-PHONE2: on the handheld screen, the bar stacks when its row (B73's plan included) does not fit the width.
    // Without the handheld choice (the TV: no touchscreen) it returns false at once and B73's code below is today's.
    private var handheldPausedStack: com.safeiot.privyhub.streaming.HandheldPausedStack? = null

    private fun applyHandheldPausedStack(
        fourButtons: Boolean
    ): Boolean {
        if (!useHandheldGameScreen()) {
            handheldPausedStack?.restore()
            return false
        }
        val density = resources.displayMetrics.density
        val widthDp = (resources.displayMetrics.widthPixels / density).toInt()
        val root = findViewById<ViewGroup>(android.R.id.content).getChildAt(0)
        val sideDp = ((root.paddingLeft + root.paddingRight) / density).toInt()
        val plan = PausedBar.plan(pausedBarFitOn, fourButtons, widthDp)
        if (!PausedBar.stacks(handheld = true, plan = plan, screenWidthDp = widthDp, sidePaddingDp = sideDp)) {
            handheldPausedStack?.restore()
            return false
        }
        if (pausedBarApplied) {
            restorePausedBar()
        }
        val stack = PausedBar.stack(fourButtons, widthDp, sideDp)
        val s = handheldPausedStack
            ?: com.safeiot.privyhub.streaming.HandheldPausedStack(
                bar = nowPlayingBar as android.widget.LinearLayout,
                title = nowPlayingTitle.parent as View,
                status = nowPlayingProgress,
                preview = previewPlayerHost,
                buttons = listOf(gameSaveButton, gameLoadButton, gameDiscButton, gameEndButton),
                disc = gameDiscButton
            ).also { handheldPausedStack = it }
        s.apply(stack.previewWidthDp, stack.previewHeightDp, PausedBar.FIT_DISC_LABEL)
        return true
    }


    // B73: the first four-button plan captures the views' own values; anything else puts them back (only if changed)
    private fun applyPausedBarPlan(
        fourButtons: Boolean
    ) {

        // G6-PHONE2: the handheld stack (false without the handheld choice, or when the row fits)
        if (applyHandheldPausedStack(fourButtons)) {
            return
        }

        val buttons =
            listOf(gameSaveButton, gameLoadButton, gameDiscButton, gameEndButton)

        val plan =
            PausedBar.plan(
                pausedBarFitOn,
                fourButtons,
                (resources.displayMetrics.widthPixels / resources.displayMetrics.density).toInt()
            )

        if (plan.fourButtons && plan != PausedBar.TODAY.copy(fourButtons = true)) {

            if (pausedBarSaved == null) {
                pausedBarSaved =
                    IntArray(buttons.size * 2 + 2).also { saved ->
                        buttons.forEachIndexed { i, b ->
                            val lp = b.layoutParams as android.widget.LinearLayout.LayoutParams
                            saved[i * 2] = lp.width
                            saved[i * 2 + 1] = lp.marginStart
                        }
                        saved[buttons.size * 2] = nowPlayingProgress.layoutParams.width
                        saved[buttons.size * 2 + 1] = nowPlayingBar.paddingEnd
                    }
                pausedBarSavedDiscText =
                    gameDiscButton.text
            }

            buttons.forEach { b ->
                val lp = b.layoutParams as android.widget.LinearLayout.LayoutParams
                lp.width = dp(if (b === gameDiscButton) plan.discDp else plan.buttonDp)
                lp.marginStart = dp(plan.marginDp)
                b.layoutParams = lp
            }
            gameDiscButton.text = plan.discLabel
            nowPlayingProgress.layoutParams =
                nowPlayingProgress.layoutParams.apply { width = dp(plan.statusDp) }
            nowPlayingBar.setPaddingRelative(
                nowPlayingBar.paddingStart,
                nowPlayingBar.paddingTop,
                dp(plan.padEndDp),
                nowPlayingBar.paddingBottom
            )
            pausedBarApplied = true
            return
        }

        restorePausedBar()
    }


    private fun restorePausedBar() {

        // G6-PHONE2: unstack first (nothing happens unless the handheld stack is on)
        handheldPausedStack?.restore()

        if (!pausedBarApplied) {
            return
        }

        val saved =
            pausedBarSaved
                ?: return

        val buttons =
            listOf(gameSaveButton, gameLoadButton, gameDiscButton, gameEndButton)

        buttons.forEachIndexed { i, b ->
            val lp = b.layoutParams as android.widget.LinearLayout.LayoutParams
            lp.width = saved[i * 2]
            lp.marginStart = saved[i * 2 + 1]
            b.layoutParams = lp
        }
        gameDiscButton.text = pausedBarSavedDiscText
        nowPlayingProgress.layoutParams =
            nowPlayingProgress.layoutParams.apply { width = saved[buttons.size * 2] }
        nowPlayingBar.setPaddingRelative(
            nowPlayingBar.paddingStart,
            nowPlayingBar.paddingTop,
            saved[buttons.size * 2 + 1],
            nowPlayingBar.paddingBottom
        )
        pausedBarApplied = false
    }


    private fun showMediaNowPlayingControls() {

        playerView.visibility =
            View.VISIBLE

        gameSessionPreview.visibility =
            View.GONE

        gameSessionPreviewLabel.visibility =
            View.GONE

        releaseGamePausedFrameBitmap()

        restartButton.visibility =
            View.VISIBLE

        gameSaveButton.visibility =
            View.GONE

        gameLoadButton.visibility =
            View.GONE

        gameEndButton.visibility =
            View.GONE

        gameDiscButton.visibility =
            View.GONE

        restorePausedBar()   // B73
    }


    private fun startPlaybackUiTicker() {

        playbackUiHandler.removeCallbacks(
            playbackUiRunnable
        )

        playbackUiTicks =
            0

        updateNowPlayingUi()

        playbackUiHandler.postDelayed(
            playbackUiRunnable,
            PLAYBACK_UI_INTERVAL_MS
        )
    }


    private fun stopPlaybackUiTicker() {

        playbackUiHandler.removeCallbacks(
            playbackUiRunnable
        )

        playbackUiTicks =
            0
    }


    private fun updateNowPlayingUi() {

        val exoPlayer =
            player

        val sourceName =
            currentSourceName

        val playback =
            currentPlayback


        if (
            exoPlayer == null ||
            sourceName == null ||
            playback == null
        ) {

            if (gameSessionActive) {
                showGameSessionBannerUi()
            } else {
                hideNowPlaying()
            }

            return
        }


        showNowPlaying()

        showMediaNowPlayingControls()


        nowPlayingTitle.text =
            sourceName


        if (
            playback.type ==
            "live"
        ) {

            nowPlayingProgress.text =
                "LIVE"

            restartButton.isEnabled =
                false

            return
        }


        restartButton.isEnabled =
            true


        val positionMs =
            exoPlayer.currentPosition
                .coerceAtLeast(
                    0L
                )


        val rawDurationMs =
            exoPlayer.duration


        val durationMs =
            if (
                rawDurationMs ==
                C.TIME_UNSET ||
                rawDurationMs <
                0L
            ) {

                0L

            } else {

                rawDurationMs
            }


        nowPlayingProgress.text =
            if (
                durationMs >
                0L
            ) {

                "${formatTime(positionMs)} / " +
                    formatTime(durationMs)

            } else {

                formatTime(
                    positionMs
                )
            }
    }


    private fun formatTime(
        milliseconds: Long
    ): String {

        val totalSeconds =
            (
                milliseconds /
                1_000L
            ).coerceAtLeast(
                0L
            )


        val hours =
            totalSeconds /
                3_600L

        val minutes =
            (
                totalSeconds %
                3_600L
            ) /
                60L

        val seconds =
            totalSeconds %
                60L


        return if (
            hours >
            0L
        ) {

            String.format(
                "%d:%02d:%02d",
                hours,
                minutes,
                seconds
            )

        } else {

            String.format(
                "%d:%02d",
                minutes,
                seconds
            )
        }
    }


    /*
     * ----------------------------------------------------------------
     * HTTP
     * ----------------------------------------------------------------
     */


    private fun httpGet(
        urlString: String,
        identityAttempt: Int = 0
    ): String {

        val connection =
            URL(
                urlString
            ).openConnection()
                as HttpURLConnection


        return try {

            connection.requestMethod =
                "GET"

            connection.connectTimeout =
                CONTROL_CONNECT_TIMEOUT_MS

            connection.readTimeout =
                CATALOG_READ_TIMEOUT_MS

            connection.useCaches =
                false

            connection.setRequestProperty(
                "Cache-Control",
                "no-cache"
            )

            // G3-S2: the session header, only with identity_v2 on.
            PrivyHubIdentity.decorate(
                this,
                connection,
                urlString
            )


            val responseCode =
                connection.responseCode


            val body =
                readResponseBody(
                    connection,
                    responseCode
                )


            if (
                responseCode <
                HttpURLConnection.HTTP_OK ||
                responseCode >=
                HttpURLConnection.HTTP_MULT_CHOICE
            ) {

                // G3-S2: a token refusal gets one fresh setup and one retry;
                // the host's reason code is the message. Off: unchanged.
                val identity =
                    PrivyHubIdentity.get(this)

                if (
                    identity.onResponse(
                        responseCode,
                        body,
                        identityAttempt
                    )
                ) {
                    return httpGet(
                        urlString,
                        identityAttempt + 1
                    )
                }

                throw IllegalStateException(
                    identity.refusalMessage(
                        responseCode,
                        body
                    ) ?: "HTTP $responseCode: $body"
                )
            }


            body

        } finally {

            connection.disconnect()
        }
    }


    private fun httpPost(
        urlString: String,
        identityAttempt: Int = 0,
        form: String? = null   // B398: a form body (a movie call's fields); null: no body, as today
    ): String {

        val connection =
            URL(
                urlString
            ).openConnection()
                as HttpURLConnection


        return try {

            connection.requestMethod =
                "POST"

            connection.connectTimeout =
                CONTROL_CONNECT_TIMEOUT_MS

            connection.readTimeout =
                CONTROL_READ_TIMEOUT_MS

            connection.useCaches =
                false

            val formBytes = form?.toByteArray(Charsets.UTF_8)
            connection.doOutput =
                formBytes != null

            connection.setRequestProperty(
                "Content-Length",
                (formBytes?.size ?: 0).toString()
            )
            if (formBytes != null) {
                connection.setRequestProperty("Content-Type", "application/x-www-form-urlencoded")
            }

            connection.setRequestProperty(
                "Cache-Control",
                "no-cache"
            )

            // G3-S2: the session header, only with identity_v2 on.
            PrivyHubIdentity.decorate(
                this,
                connection,
                urlString
            )
            if (formBytes != null) connection.outputStream.use { it.write(formBytes) }


            val responseCode =
                connection.responseCode


            val body =
                readResponseBody(
                    connection,
                    responseCode
                )


            if (
                responseCode <
                HttpURLConnection.HTTP_OK ||
                responseCode >=
                HttpURLConnection.HTTP_MULT_CHOICE
            ) {

                // G3-S2: a token refusal gets one fresh setup and one retry;
                // the host's reason code is the message. Off: unchanged.
                val identity =
                    PrivyHubIdentity.get(this)

                if (
                    identity.onResponse(
                        responseCode,
                        body,
                        identityAttempt
                    )
                ) {
                    return httpPost(
                        urlString,
                        identityAttempt + 1,
                        form
                    )
                }

                throw IllegalStateException(
                    identity.refusalMessage(
                        responseCode,
                        body
                    ) ?: "HTTP $responseCode: $body"
                )
            }


            body

        } finally {

            connection.disconnect()
        }
    }


    private fun readResponseBody(
        connection: HttpURLConnection,
        responseCode: Int
    ): String {

        val stream =
            if (
                responseCode >=
                400
            ) {

                connection.errorStream

            } else {

                connection.inputStream
            }


        if (stream == null) {

            return ""
        }


        return stream
            .bufferedReader()
            .use {

                it.readText()
            }
    }


    /*
     * ----------------------------------------------------------------
     * PLAYER
     * ----------------------------------------------------------------
     */


    private fun playMedia(
        sourceId: String,
        sourceName: String,
        url: String,
        playback: PlaybackInfo,
        startPositionMs: Long
    ) {

        val keepFullscreen =
            preserveFullscreenOnNextPlayback &&
                isFullscreen

        preserveFullscreenOnNextPlayback =
            false

        releasePlayer(
            preserveFullscreen =
                keepFullscreen
        )


        val isLive =
            playback.type ==
                "live"

        // B35: null unless the flag reads 1 (and not live): every vodRetry?. below is then a no-op.
        vodRetry =
            if (VodRetryController.wanted(VodRetryFlag.read(), isLive)) {
                VodRetryAndroid(
                    this,
                    playerView,
                    sourceId,
                    { "http://${getCompanionHost()}:$CONTROL_PORT/diagnostics/vod-client" },
                    { player },
                    // B43: the host the media token is refetched for
                    { getCompanionHost() }
                )
            } else {
                null
            }


        val loadControl =
            if (isLive) {

                DefaultLoadControl.Builder()
                    .setBufferDurationsMs(
                        10_000,
                        25_000,
                        8_000,
                        10_000
                    )
                    .setPrioritizeTimeOverSizeThresholds(
                        true
                    )
                    .build()

            } else {

                DefaultLoadControl.Builder()
                    .setBufferDurationsMs(
                        15_000,
                        30_000,
                        10_000,
                        15_000
                    )
                    .setPrioritizeTimeOverSizeThresholds(
                        true
                    )
                    .build()
            }


        val audioAttributes =
            AudioAttributes.Builder()
                .setUsage(
                    C.USAGE_MEDIA
                )
                .setContentType(
                    C.AUDIO_CONTENT_TYPE_MOVIE
                )
                .build()


        currentSourceId =
            sourceId

        currentSourceName =
            sourceName

        currentPlayback =
            playback


        val httpDataSourceFactory =
            DefaultHttpDataSource.Factory()
        // B392 (queue DF): a movie's own record (not live TV; debug.privyhub.movie_report=0: none)
        movieSession =
            if (!isLive && com.safeiot.privyhub.streaming.MovieReportAndroid.propertyOn()) {
                com.safeiot.privyhub.streaming.MovieReportAndroid.Session(this, url, { getCompanionHost() },
                    { player }, { vodRetry != null }).also { httpDataSourceFactory.setTransferListener(it.transfers) }
            } else null

        if (
            !playback.userAgent.isNullOrBlank()
        ) {

            httpDataSourceFactory.setUserAgent(
                playback.userAgent
            )
        }

        if (
            !playback.referrer.isNullOrBlank()
        ) {

            httpDataSourceFactory.setDefaultRequestProperties(
                mapOf(
                    "Referer" to playback.referrer
                )
            )
        }

        // G3-S3: with identity_v2 on, the hub's media requests carry the
        // session header (never a third-party URL); off, today's factory.
        val movieReads =
                followFallback(
                if (PrivyHubIdentity.isEnabled(this)) {
                    hubMediaDataSourceFactory(
                        this,
                        httpDataSourceFactory,
                        getCompanionHost()
                    )
                } else {
                    httpDataSourceFactory
                }
                )
        val mediaSourceFactory =
            DefaultMediaSourceFactory(
                this
            ).setDataSourceFactory(
                // B428 (queue DL): a movie's index kept on the device once read (movie_move offered; live TV: as today)
                if (!isLive && movieMoveOffered) com.safeiot.privyhub.streaming.MovieIndex.Factory(movieReads)
                else movieReads
            )


        player =
            ExoPlayer.Builder(this)
                .setMediaSourceFactory(
                    mediaSourceFactory
                )
                .setLoadControl(
                    loadControl
                )
                .build()
                .also { exoPlayer ->


                    playerView.player =
                        exoPlayer

                    // B340: live TV or a video in front: off its menu; B418 (queue DI): with a movie's moves offered
                    // the listener keeps running (the other things' lines and the game's state stay fresh)
                    castApply(castMenu.onPlaying(
                        com.safeiot.privyhub.streaming.PlayingLines.listenerTreatsAsPlaying(movieMoveOffered)))


                    exoPlayer.setAudioAttributes(
                        audioAttributes,
                        true
                    )


                    exoPlayer.volume =
                        1.0f
                    movieSession?.let { exoPlayer.addListener(it.listener); exoPlayer.addAnalyticsListener(it.analytics); it.start() }   // B392; B434: the decoder's making
                    if (!isLive) movieMoveAttach(exoPlayer, url, sourceId)   // B394 (not offered: nothing)


                    exoPlayer.addListener(

                        object :
                            Player.Listener {


                            override fun onPlayerError(
                                error:
                                    PlaybackException
                            ) {

                                Log.e(
                                    TAG,
                                    "Playback failed",
                                    error
                                )


                                saveCurrentProgress()


                                // B35: a retryable VOD load / IO error retries (null = today)
                                if (vodRetry?.onError(error, exoPlayer.currentPosition) == true) {
                                    return
                                }


                                if (
                                    !playback.url.isNullOrBlank()
                                ) {

                                    if (
                                        tvRepository.isTvStreamId(
                                            sourceId
                                        )
                                    ) {

                                        tvRepository.recordFailure(
                                            sourceId
                                        )

                                        statusText.text =
                                            "Playback error - health updated"

                                        refreshCurrentTvResultPage()

                                    } else {

                                        markIptvFailed(
                                            sourceId
                                        )

                                        statusText.text =
                                            "Playback error - marked recently failed"
                                    }

                                } else {

                                    statusText.text =
                                        "Playback error"
                                }


                                // B35: past the bound, Retry offered (null = today)
                                vodRetry?.afterTodaysError()
                            }


                            override fun onPlaybackStateChanged(
                                playbackState:
                                    Int
                            ) {

                                val stateName =
                                    when (
                                        playbackState
                                    ) {

                                        Player.STATE_IDLE ->
                                            "IDLE"

                                        Player.STATE_BUFFERING ->
                                            "BUFFERING"

                                        Player.STATE_READY ->
                                            "READY"

                                        Player.STATE_ENDED ->
                                            "ENDED"

                                        else ->
                                            "UNKNOWN"
                                    }


                                Log.d(
                                    TAG,
                                    "Playback state = $stateName"
                                )


                                // B35: a retry episode closes on READY (null = today)
                                if (playbackState == Player.STATE_READY) {
                                    vodRetry?.onReady()
                                }


                                Log.d(
                                    TAG,
                                    "Buffered position = " +
                                        "${exoPlayer.bufferedPosition} ms"
                                )


                                if (isLive) {

                                    Log.d(
                                        TAG,
                                        "Current live offset = " +
                                            "${exoPlayer.currentLiveOffset} ms"
                                    )
                                }


                                if (
                                    playbackState ==
                                    Player.STATE_READY &&
                                    !playback.url.isNullOrBlank()
                                ) {

                                    if (
                                        tvRepository.isTvStreamId(
                                            sourceId
                                        )
                                    ) {

                                        tvRepository.recordSuccess(
                                            sourceId
                                        )

                                        tvRepository.recordWatched(
                                            sourceId
                                        )

                                        refreshTvEpgForStream(
                                            sourceId
                                        )

                                    } else {

                                        clearIptvFailure(
                                            sourceId
                                        )
                                    }
                                }


                                if (
                                    playbackState ==
                                    Player.STATE_ENDED &&
                                    !isLive
                                ) {

                                    saveCurrentProgress(
                                        forceCompleted =
                                            true
                                    )

                                    statusText.text =
                                        "Finished: $sourceName"
                                }


                                updateNowPlayingUi()
                            }
                        }
                    )


                    val mediaItem =
                        if (isLive) {

                            val liveConfiguration =
                                MediaItem
                                    .LiveConfiguration
                                    .Builder()
                                    .setTargetOffsetMs(
                                        15_000
                                    )
                                    .setMinOffsetMs(
                                        10_000
                                    )
                                    .setMaxOffsetMs(
                                        25_000
                                    )
                                    .build()


                            MediaItem.Builder()
                                .setUri(
                                    url
                                )
                                .setLiveConfiguration(
                                    liveConfiguration
                                )
                                .build()

                        } else {

                            MediaItem.Builder()
                                .setUri(
                                    url
                                )
                                .build()
                        }


                    Log.d(
                        TAG,
                        "Opening media: " +
                            PrivyHubIdentity.urlForLog(
                                this,
                                url
                            )
                    )


                    exoPlayer.setMediaItem(
                        mediaItem
                    )


                    if (
                        !isLive &&
                        startPositionMs >
                        0L
                    ) {

                        exoPlayer.seekTo(
                            startPositionMs
                        )
                    }


                    exoPlayer.prepare()


                    exoPlayer.playWhenReady =
                        true
                }


        showNowPlaying()

        startPlaybackUiTicker()
    }


    /** B392 (queue DF): the playing movie's own record (null = none: live TV, or the property 0). */
    private var movieSession: com.safeiot.privyhub.streaming.MovieReportAndroid.Session? = null

    /**
     * B395 (queue DF): a movie's reads open on the host the app dials now (its own connection's loopback, or the Tailscale
     * app's way while the fallback carries), so the player's own retry after a stalled read goes the way that answers. A
     * read that is open is never moved. Off (the property 0, or the own connection not in use): the factory as given.
     */
    private fun followFallback(upstream: androidx.media3.datasource.DataSource.Factory):
        androidx.media3.datasource.DataSource.Factory {
        if (!overlayInApp || !com.safeiot.privyhub.streaming.ConnFallbackAndroid.propertyOn(this)) return upstream   // B399: by class
        val own = com.safeiot.privyhub.streaming.OverlayInApp.LOOPBACK
        return androidx.media3.datasource.ResolvingDataSource.Factory(upstream) { spec ->
            val now = getCompanionHost()
            val from = if (spec.uri.host == own) own else (com.safeiot.privyhub.streaming.ConnFallback.fallbackHost ?: "")
            val to = com.safeiot.privyhub.streaming.ConnFallback.rewriteHost(spec.uri.toString(), from, now)
            com.safeiot.privyhub.streaming.ConnFallbackAndroid.noteCall(true)
            if (to == spec.uri.toString()) spec else spec.withUri(android.net.Uri.parse(to))
        }
    }

    private fun releasePlayer(
        preserveFullscreen: Boolean = false
    ) {

        // B35: a pending retry dropped (null = today)
        vodRetry?.cancel()
        vodRetry = null
        // B392: the movie's last record (null = today)
        movieSession?.end()
        movieSession = null
        movieMoveEndBeat()   // B394 (not beating: nothing)

        saveCurrentProgress()

        stopPlaybackUiTicker()


        if (
            isFullscreen &&
            !preserveFullscreen
        ) {

            setFullscreenMode(
                false
            )
        }


        player?.release()

        player =
            null

        playerView.player =
            null

        castApply(castMenu.onPlaying(false))   // B340: back on its menu


        currentSourceId =
            null

        currentSourceName =
            null

        currentPlayback =
            null


        hideNowPlaying()
    }


    /*
     * ----------------------------------------------------------------
     * UTILITIES / LIFECYCLE
     * ----------------------------------------------------------------
     */


    private fun dp(
        value: Int
    ): Int {

        return (
            value *
                resources.displayMetrics.density
            ).toInt()
    }


    override fun onResume() {

        super.onResume()

        // B383 (queue DE): a close on a notice handed its notice: the bar from it on this first frame
        Cast.takeHandedNotice(android.os.SystemClock.uptimeMillis())?.let { castOnHandedNotice(it) }

        castApply(castMenu.onResume())   // B340: the listener at once when the hub's last word was `cast`
        castStreamOpen.menuBack()   // B352: the stream screen closed (or never came): the next open may go
        if (castJoin.joining) castJoin.settled()   // B352: the join's stream screen came and went

        overlayInFront = true   // B342: network changes heard while the menu is in front (the watch is B329's callback)
        if (overlayInApp) {
            com.safeiot.privyhub.streaming.OverlayNetWatch.listener = { kind -> runOnUiThread { overlayNetChanged(kind) } }
            com.safeiot.privyhub.streaming.OverlayNetWatch.start(applicationContext)
        }

        refreshOverlayPath()   // B288: nothing unless debug.privyhub.overlay_in_app=1

        // B319 (queue CQ): the stream screen's "Could not bring the game back" stays until dismissed
        com.safeiot.privyhub.streaming.ResumeWatch.takeNotice()?.let { text ->
            // B407: Try again (RESUME's start) / Start Fresh (asked once) / Not now (the game stays; its card rejoins)
            if (offerFreshOn) { offerFreshNotice(text); return@let }
            AlertDialog.Builder(this)
                .setTitle("PrivyHub")
                .setMessage(text)
                .setCancelable(false)
                // RESUME starts the stream again (as the paused picture does; with no picture there is no such tile)
                // B323: a clean start (the stream screen waits for the old stream's end) watched to a picture or the code
                .setPositiveButton("RESUME") { _, _ -> if (gameSessionActive) openNativeGameStream(afterCode = true) }
                .setNegativeButton("OK", null)
                .setOnDismissListener { menuRedrawAfterNotice() }   // B408 (nothing when menu_redraw=0)
                .show()
        }

        playbackUiHandler.postDelayed(
            {
                refreshGameSessionBanner()
                refreshCurrentGameLibraryView()
            },
            350L
        )
    }


    // ---- B407 / B408 (queue DH): the automatic save's offer never strands (debug.privyhub.offer_fresh=0: as before);
    // the menu is read and drawn again by itself (debug.privyhub.menu_redraw=0: as before). Rules in OfferFresh.kt.

    private val offerFreshOn: Boolean by lazy { com.safeiot.privyhub.streaming.OfferFresh.fromSystem() }
    private val menuRedrawOn: Boolean by lazy { com.safeiot.privyhub.streaming.MenuRedraw.fromSystem() }
    private var menuCatalogReadAtMs = -1_000_000L   // B408: the last catalog read again by the rule
    @Volatile private var offerFreshGameId: String? = null   // B407: the game the offer's Resume brought back
    @Volatile private var offerFreshTitle: String? = null

    private fun menuAtTop(): Boolean = navigationStack.isEmpty() && !isInTv()

    private fun menuRedrawApply(action: com.safeiot.privyhub.streaming.MenuRedraw.Action, why: String) {
        when (action) {
            com.safeiot.privyhub.streaming.MenuRedraw.Action.NONE -> {}
            com.safeiot.privyhub.streaming.MenuRedraw.Action.LOAD_CATALOG -> {
                Log.i(TAG, "menu redraw: catalog read again why=$why")
                menuCatalogReadAtMs = android.os.SystemClock.uptimeMillis()
                loadCatalog()
            }
            com.safeiot.privyhub.streaming.MenuRedraw.Action.REDRAW -> renderCurrentPage()
        }
    }

    /** B408: the hub answered (a status read, or the own connection up): an empty top catalog is read again. */
    private fun menuRedrawOnHubAnswered(why: String) =
        menuRedrawApply(com.safeiot.privyhub.streaming.MenuRedraw.onHubAnswered(menuRedrawOn, rootNodes.isEmpty(),
            menuAtTop(), android.os.SystemClock.uptimeMillis() - menuCatalogReadAtMs), why)

    /** B408: a notice over the menu closed: the menu drawn again (an empty top catalog read again). */
    private fun menuRedrawAfterNotice() =
        menuRedrawApply(com.safeiot.privyhub.streaming.MenuRedraw.afterNotice(menuRedrawOn, rootNodes.isEmpty(),
            menuAtTop(), android.os.SystemClock.uptimeMillis() - menuCatalogReadAtMs), "notice")

    /** B407: the failed resume's words: Try again / Start Fresh / Not now. */
    private fun offerFreshNotice(text: String) {
        val b = com.safeiot.privyhub.streaming.OfferFresh.noticeButtons(true)
        AlertDialog.Builder(this)
            .setTitle("PrivyHub")
            .setMessage(text)
            .setCancelable(false)
            // Try again: RESUME's clean start, watched to a picture or the code (B323)
            .setPositiveButton(b[0]) { _, _ ->
                if (gameSessionActive) openNativeGameStream(afterCode = true) else refreshGameSessionBanner()
            }
            .setNeutralButton(b[1]) { _, _ -> offerFreshAskAfterCode() }
            // Not now: the game stays on the hub, paused; a tap on its card is Try again's start
            .setNegativeButton(b[2], null)
            .setOnDismissListener { menuRedrawAfterNotice() }
            .show()
    }

    /** B407: Start Fresh after a failed resume, asked once: the hub's game ends without saving, then a plain launch. */
    private fun offerFreshAskAfterCode() {
        val fresh = com.safeiot.privyhub.streaming.OfferFresh.freshLaunch(afterCode = true)
        val id = offerFreshGameId ?: castLiveGameId.ifBlank { null }
        val title = offerFreshTitle ?: gameSessionTitle ?: "Game"
        AlertDialog.Builder(this)
            .setTitle("PrivyHub")
            .setMessage(com.safeiot.privyhub.streaming.OfferFresh.FRESH_AFTER_CODE_ASK_WORDS)
            .setPositiveButton(com.safeiot.privyhub.streaming.OfferFresh.START_FRESH) { _, _ ->
                val launch = { if (id != null) launchGameOnCompanion(id, title, loadSaveAfterLaunch = fresh.loadSaveAfterLaunch) }
                if (fresh.endLiveFirst && gameSessionActive) stopGameOnCompanion(onEnded = launch) else launch()
            }
            .setNegativeButton(com.safeiot.privyhub.streaming.OfferFresh.CANCEL, null)
            .setOnDismissListener { menuRedrawAfterNotice() }
            .show()
    }

    /** B407: a game with an automatic save waiting: Resume (the offer, unchanged) beside Start Fresh. */
    private fun offerFreshChooser(gameId: String, title: String, savedAt: String) {
        val b = com.safeiot.privyhub.streaming.OfferFresh.CHOOSE_BUTTONS
        AlertDialog.Builder(this)
            .setTitle("Start $title")
            .setMessage(com.safeiot.privyhub.streaming.OfferFresh.CHOOSE_WORDS)
            .setPositiveButton(b[0]) { _, _ ->
                recoveryPromptVisible = true
                showRecoveryPrompt(gameId = gameId, savedAt = savedAt, title = title)
            }
            .setNegativeButton(b[1]) { _, _ ->
                val fresh = com.safeiot.privyhub.streaming.OfferFresh.freshLaunch(afterCode = false)
                AlertDialog.Builder(this)
                    .setTitle("Start $title")
                    .setMessage(com.safeiot.privyhub.streaming.OfferFresh.FRESH_ASK_WORDS)
                    .setPositiveButton(com.safeiot.privyhub.streaming.OfferFresh.START_FRESH) { _, _ ->
                        launchGameOnCompanion(gameId = gameId, title = title, loadSaveAfterLaunch = fresh.loadSaveAfterLaunch)
                    }
                    .setNegativeButton(com.safeiot.privyhub.streaming.OfferFresh.CANCEL, null)
                    .show()
            }
            .setNeutralButton(b[2], null)
            .show()
    }


    // ---- B394 (queue DF): a movie's Play on / Move to / Switch here, as a game's (debug.privyhub.movie_move=0: none;
    // a hub whose status lacks `cast.movie`: none — no mm=1, no beat, no bar, the stop button and long-press as today)

    private val movieMovePropertyOn: Boolean by lazy { com.safeiot.privyhub.streaming.MovieMove.fromSystem() }
    @Volatile private var movieMoveOffered = false
    @Volatile private var movieMoveBeatMs = com.safeiot.privyhub.streaming.MovieMove.BEAT_MS
    @Volatile private var movieMoveBeating = false
    @Volatile private var movieMoveSrc: String? = null
    @Volatile private var movieMoveHash = ""
    @Volatile private var movieMoveAwaiting: String? = null
    /** B428 (queue DL): the request whose first picture the next beat says once more (its started call may be lost). */
    @Volatile private var movieMoveSayPicture: String? = null
    private var movieMoveAwaitingSrc = ""
    private var movieMoveAwaitingAt = 0L
    private var movieMoveStages: com.safeiot.privyhub.streaming.MovieMove.Stages? = null
    private var movieMoveShownPickup: String? = null
    private var movieMoveShownNotice: String? = null
    private var movieMoveBarText: String? = null
    private var movieMovePosAtPress = 0L

    private fun movieMoveFind(id: String, nodes: List<SourceNode> = rootNodes): SourceNode? {
        for (n in nodes) {
            if (n.id == id) return n
            movieMoveFind(id, n.children)?.let { return it }
        }
        return null
    }

    /** The menu's poll answer (null: not offered — a bar it drew is taken away). Main thread. */
    private fun movieMoveOnPoll(json: JSONObject?) {
        val mm = com.safeiot.privyhub.streaming.MovieMove
        val list = if (json != null) mm.playingFrom(json) else emptyList()
        movieMoveDrawBar(list)
        if (json == null) return
        mm.pickupFrom(json)?.let { movieMoveOnPickup(it) }
        com.safeiot.privyhub.streaming.RowMenu.remoteFrom(json.optJSONObject("movie_notice"))?.let { rowMenuOnRemote(it) }   // B429
        mm.noticeFrom(json.optJSONObject("movie_notice"))?.let { movieMoveOnNotice(it) }
        movieMoveReadIndexAhead(list)   // B428
    }

    /** B428 (queue DL): on the menu, while another device plays a movie this device could take, its index is read
     *  ahead and kept ([com.safeiot.privyhub.streaming.MovieIndex]): no player, no decoder. The movie's file is found
     *  in this device's own catalog by the hash the hub names it by; not found: nothing read. */
    private fun movieMoveReadIndexAhead(list: List<com.safeiot.privyhub.streaming.MovieMove.Playing>) {
        if (player != null || !movieMoveOffered) return
        val host = getCompanionHost()
        if (host.isBlank()) return
        val want = list.firstOrNull { it.switchHere && it.movie.isNotEmpty() } ?: return
        val pb = movieMoveFindByHash(want.movie)?.playback ?: return
        val f = com.safeiot.privyhub.streaming.MovieMove.vodFile(pb.type, pb.port, pb.path) ?: return
        val http = DefaultHttpDataSource.Factory()
        com.safeiot.privyhub.streaming.MovieIndex.prefetch("http://$host:${f.port}${f.path}",
            followFallback(if (PrivyHubIdentity.isEnabled(this)) hubMediaDataSourceFactory(this, http, host) else http))
    }

    private fun movieMoveFindByHash(hash: String, nodes: List<SourceNode> = rootNodes): SourceNode? {
        for (n in nodes) {
            val pb = n.playback
            if (pb != null && com.safeiot.privyhub.streaming.MovieMove.playOnHash(pb.type, pb.path) == hash) return n
            movieMoveFindByHash(hash, n.children)?.let { return it }
        }
        return null
    }

    /** "Playing on <name> · SWITCH HERE", one row a movie, in the status line while this device plays nothing.
     *  B417-B419 (queue DI): offered, each movie is a row of its own beside the game's ([playingLinesRedraw]), also
     *  while a movie plays here; the status line is left to its words. */
    private fun movieMoveDrawBar(list: List<com.safeiot.privyhub.streaming.MovieMove.Playing>) {
        if (movieMoveOffered) {
            if (movieMoveBarText != null) {   // a bar the one-line way drew before: taken away
                movieMoveBarText = null
                statusText.setOnClickListener(null)
                statusText.isClickable = false
                statusText.isFocusable = false
            }
            playingLinesMovies = list
            playingLinesRedraw()
            return
        }
        if (playingLinesMovies.isNotEmpty()) {   // offered no more: the rows' movies go
            playingLinesMovies = emptyList()
            playingLinesRedraw()
        }
        if (list.isEmpty() || player != null) {
            if (movieMoveBarText != null) {
                movieMoveBarText = null
                statusText.setOnClickListener(null)
                statusText.isClickable = false
                statusText.isFocusable = false
            }
            return
        }
        val text = com.safeiot.privyhub.streaming.MovieMove.barRows(list).joinToString("\n")
        if (text == movieMoveBarText) return
        movieMoveBarText = text
        statusText.text = text
        if (list.any { it.switchHere }) {
            statusText.isFocusable = true
            statusText.setOnClickListener { movieMoveSwitchHere() }
        } else {
            statusText.setOnClickListener(null)
            statusText.isClickable = false
            statusText.isFocusable = false
        }
    }

    // ---- B417-B419 (queue DI): one row a thing playing on another device, the game's and each movie's ------------
    private var playingLinesHost: android.widget.LinearLayout? = null
    private var playingLinesMovies: List<com.safeiot.privyhub.streaming.MovieMove.Playing> = emptyList()
    private var playingLinesKey = ""

    // B425 (queue DK): default names shown by class, this device's form on its poll
    private val classNamesOn: Boolean by lazy { com.safeiot.privyhub.streaming.ClassNames.fromSystem() }
    private val classNamesForm: String by lazy {
        com.safeiot.privyhub.streaming.ClassNames.ownForm(
            castDeviceClass == com.safeiot.privyhub.streaming.BuildIdentity.TV,
            resources.configuration.smallestScreenWidthDp)
    }
    // B427: the small picture's box hidden by the rows (put back when they no longer hide it); the card's last picture
    private var playingLinesHidBox = false
    private var gamePausedFrameShown = false
    // B424: the TV box's decoder warmed once a process while it is a target
    private val moveFastOn: Boolean by lazy { com.safeiot.privyhub.streaming.MoveFast.fromSystem() }
    @Volatile private var moveFastWarmed = false

    /** The rows under the top row (made the first time there is one to draw: never, with the property off). */
    /** B424: the device's available memory in MB (null when it cannot be read). */
    private fun availMbNow(): Long? = try {
        val am = getSystemService(android.content.Context.ACTIVITY_SERVICE) as android.app.ActivityManager
        val info = android.app.ActivityManager.MemoryInfo()
        am.getMemoryInfo(info)
        info.availMem / 1_048_576L
    } catch (_: Throwable) {
        null
    }

    private fun playingLinesRedraw() {
        val pl = com.safeiot.privyhub.streaming.PlayingLines
        val movieNames = rowNameMovies()   // B448 (queue DR): each row names its thing when the app knows it (0: none)
        val lines = pl.lines(movieMoveOffered,
            pl.gameElsewhere(castSwitch, gameSessionActive, castOwnedHere, castMovingAwayTo),
            castOwnerName, castSwitch, playingLinesMovies, rowNameGame,
            { m -> com.safeiot.privyhub.streaming.RowName.movieName(rowNameOn, movieNames, m.movie) })
        val shown = pl.rowsShown(lines, isFullscreen)
        val isTv = castDeviceClass == com.safeiot.privyhub.streaming.BuildIdentity.TV
        // B429 (queue DM): the card follows "playing here" at every redraw (a move away: gone within this poll)
        if (movieMoveOffered && gameSessionActive && player == null && !isFullscreen) {
            val want = rowMenuGameCardShown()
            if (!want && nowPlayingBar.visibility == View.VISIBLE) rowMenuCardLeaves()
            else if (want && rowMenuHidCard && nowPlayingBar.visibility != View.VISIBLE) { updateNowPlayingUi(); return }
        }
        rowMenuLine?.let { open -> if (!com.safeiot.privyhub.streaming.RowMenu.stillThere(open, lines)) rowMenuClose() }   // B429: closes by itself
        val elsewhere = pl.gameElsewhere(castSwitch, gameSessionActive, castOwnedHere, castMovingAwayTo)
        // the game's row is its one control (the label over the small picture not drawn); B427: on every class
        val gameRow = shown && lines.any { it.kind == pl.KIND_GAME }
        if (movieMoveOffered && gameSessionActive && player == null && !pl.gameLabelOverPicture(isTv, gameRow)) {
            gameSessionPreviewLabel.visibility = View.GONE
        }
        // B427: no empty dark box while the game plays elsewhere; the box back when its picture is (or the row goes)
        if (movieMoveOffered && gameSessionActive && player == null) {
            if (!pl.previewBoxShown(elsewhere, gameRow, gamePausedFrameShown)) {
                gameSessionPreview.visibility = View.GONE
                playingLinesHidBox = true
            } else if (playingLinesHidBox) {
                gameSessionPreview.visibility = View.VISIBLE
                playingLinesHidBox = false
            }
        }
        // B424: the TV box as a target warms its decoder once, off the main thread
        if (!moveFastWarmed && com.safeiot.privyhub.streaming.MoveFast.shouldPrewarm(moveFastOn, isTv, elsewhere,
                moveFastWarmed, availMbNow())) {
            moveFastWarmed = true
            Thread({
                val ms = com.safeiot.privyhub.streaming.MoveFast.prewarm()
                Log.i("PrivyHubMoveFast", "decoder warmed ms=$ms")
            }, "privyhub-decoder-warm").start()
        }
        if (playingLinesHost == null && !shown) return
        val host = playingLinesHost ?: android.widget.LinearLayout(this).apply {
            orientation = android.widget.LinearLayout.VERTICAL
            val parent = topControlBar.parent as ViewGroup
            parent.addView(this, parent.indexOfChild(topControlBar) + 1, android.widget.LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT))
        }.also { playingLinesHost = it }
        host.visibility = if (shown) View.VISIBLE else View.GONE
        // B430 (queue DN): the rows hold still -- changed only when the set of rows or a row's words change, and then
        // in place (a row's text set, a row added or taken away); the rows that stay are never made again, so the
        // TV's focus and a press that began on a row stay on it across any number of polls
        val now = if (shown) lines else emptyList()
        val rh = com.safeiot.privyhub.streaming.RowsHold
        val plan = rh.plan(playingLinesDrawn, now, host.focusedChild?.tag as? String)
        playingLinesDrawn = now
        playingLinesKey = now.joinToString("/") { it.key }
        if (plan.changed) {
            com.safeiot.privyhub.streaming.MenuCounters.counts.rowsRebuilt()   // B426; B430: a real change only
            playingLinesApply(host, plan, now)
        }
        // B429: the card left while it held the TV's focus: the focus goes to the first row
        if (rowMenuFocusToRow && shown) {
            rowMenuFocusToRow = false
            if (host.getChildAt(0)?.takeIf { it.isFocusable }?.requestFocus() == true)
                com.safeiot.privyhub.streaming.MenuCounters.counts.focusMoved()
        }
    }

    /** B430: the rows drawn (what the planner compares the poll's rows to). */
    private var playingLinesDrawn: List<com.safeiot.privyhub.streaming.PlayingLines.Line> = emptyList()

    /** B430: one row's view; its tag is what it names, its press goes to the row as it is when released. */
    private fun playingLinesRowView(line: com.safeiot.privyhub.streaming.PlayingLines.Line): TextView {
        val pl = com.safeiot.privyhub.streaming.PlayingLines
        val d = resources.displayMetrics.density
        return TextView(this).apply {
            tag = com.safeiot.privyhub.streaming.RowsHold.identity(line)
            textSize = pl.ROW_TEXT_SP
            setTextColor(0xFFFFFFFF.toInt())
            isSingleLine = false          // the name never cut: the row wraps
            setPadding((pl.ROW_PAD_H_DP * d).toInt(), (pl.ROW_PAD_V_DP * d).toInt(),
                (pl.ROW_PAD_H_DP * d).toInt(), (pl.ROW_PAD_V_DP * d).toInt())
            setBackgroundResource(com.safeiot.privyhub.streaming.LookAndroid.rowBackground())   // the menu's own look (B444: the look's row)
            if (com.safeiot.privyhub.streaming.LookAndroid.on) {
                setTag(R.id.look_row, true)
                setTextColor(com.safeiot.privyhub.streaming.Look.TEXT_MAIN)
            }
            setOnClickListener { v ->
                com.safeiot.privyhub.streaming.RowsHold.pressTarget(v.tag as String, playingLinesDrawn)
                    ?.let { playingLinesPress(it) }
            }
            playingLinesRowWords(this, line)
        }
    }

    /** B430: a row's words and whether it takes a press, set in place. */
    private fun playingLinesRowWords(row: TextView, named: com.safeiot.privyhub.streaming.PlayingLines.Line) {
        // B448 (queue DR): the name known, the row names it (one line, only the name shortened); else today's words
        val words = if (named.thing.isBlank()) null else com.safeiot.privyhub.streaming.LookAndroid.rowTextNamed(row,
            named, lookRowWidthPx(), com.safeiot.privyhub.streaming.LookAndroid.on)
        val line = if (words == null && named.thing.isNotBlank()) named.copy(thing = "") else named
        if (words != null) {
            row.text = words
            row.contentDescription = com.safeiot.privyhub.streaming.RowName.spoken(named)
            playingLinesRowPress(row, line)
            return
        }
        if (row.contentDescription != null) row.contentDescription = null   // a name gone: what is heard goes with it
        row.text = line.text
        // B444 (queue DQ): the row says what it is -- GAME or MOVIE before its words, the name semibold, the action's
        // words in cyan (under the name only if one line cannot hold it); the words themselves as before (0: as before)
        if (com.safeiot.privyhub.streaming.LookAndroid.on) {
            row.text = com.safeiot.privyhub.streaming.LookAndroid.rowText(row, line.kind, line.text, line.name,
                lookRowWidthPx())
        }
        playingLinesRowPress(row, line)
    }

    private fun playingLinesRowPress(row: TextView, line: com.safeiot.privyhub.streaming.PlayingLines.Line) {
        // B429: every row opens its menu (offered); else the Switch here rows only, as before
        val pressable = com.safeiot.privyhub.streaming.RowMenu.rowPressable(movieMoveOffered, line)
        row.isFocusable = pressable
        row.isClickable = pressable
    }

    // ---- B448 (queue DR, debug.privyhub.row_name, on unless 0): the row names the game or the movie -------------------
    private val rowNameOn: Boolean by lazy { com.safeiot.privyhub.streaming.RowName.fromSystem() }
    @Volatile private var rowNameGame: String = ""
    private var rowNameIndexOf: List<SourceNode>? = null
    private var rowNameIndex: Map<String, String> = emptyMap()

    /** The catalog's movies by the hub's hash of them, made again only when the catalog is a new one (0: none). */
    private fun rowNameMovies(): Map<String, String> {
        if (!rowNameOn) return emptyMap()
        val nodes = rootNodes
        if (nodes !== rowNameIndexOf) {
            val movies = ArrayList<Pair<String, String>>()
            fun walk(list: List<SourceNode>) {
                for (n in list) {
                    if (n.children.isNotEmpty()) walk(n.children)
                    val pb = n.playback ?: continue
                    if (pb.type == "vod") movies.add(pb.path to n.name)
                }
            }
            walk(nodes)
            rowNameIndex = com.safeiot.privyhub.streaming.RowName.movieIndex(movies)
            rowNameIndexOf = nodes
        }
        return rowNameIndex
    }

    /** The row's menu's title with the name: the small line and the name under it (wraps to two lines at most). */
    private fun rowNameTitleView(ctx: android.content.Context, lines: Pair<String, String>, look: Boolean): View =
        android.widget.LinearLayout(ctx).apply {
            orientation = android.widget.LinearLayout.VERTICAL
            if (!look) setPadding(dp(24), dp(20), dp(24), dp(4))
            addView(TextView(ctx).apply {
                text = lines.first
                textSize = 12f
                letterSpacing = 0.08f
                if (look) setTextColor(com.safeiot.privyhub.streaming.Look.TEXT_SECONDARY) else alpha = 0.7f
                setPadding(dp(4), 0, dp(4), dp(2))
            })
            addView(TextView(ctx).apply {
                text = lines.second
                textSize = if (look) 18f else 20f
                maxLines = 2
                ellipsize = android.text.TextUtils.TruncateAt.END
                if (look) setTextColor(com.safeiot.privyhub.streaming.Look.TEXT_MAIN)
                setPadding(dp(4), 0, dp(4), if (look) dp(12) else 0)
            })
        }

    private fun playingLinesRowParams(): android.widget.LinearLayout.LayoutParams {
        val gap = (com.safeiot.privyhub.streaming.PlayingLines.ROW_GAP_DP * resources.displayMetrics.density).toInt()
        return android.widget.LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT,
            ViewGroup.LayoutParams.WRAP_CONTENT).apply {
            // B443 (queue DQ): on the TV with the look, the rows inside the 5 % margins (0: as before)
            val side = if (lookTvMargins()) dp(com.safeiot.privyhub.streaming.Look.TV_ROW_SIDE_DP) else gap * 4
            setMargins(side, gap, side, gap)
        }
    }

    /** B430: the plan applied in place. The focus is moved before a focused row is taken away (never to a tile). */
    private fun playingLinesApply(host: android.widget.LinearLayout,
                                  plan: com.safeiot.privyhub.streaming.RowsHold.Plan,
                                  now: List<com.safeiot.privyhub.streaming.PlayingLines.Line>) {
        val rh = com.safeiot.privyhub.streaming.RowsHold
        val counts = com.safeiot.privyhub.streaming.MenuCounters.counts
        fun viewOf(id: String): View? = (0 until host.childCount).map { host.getChildAt(it) }.firstOrNull { it.tag == id }
        if (plan.reordered) {
            // the rows that stay came in another order: laid out again, the same views (the focus kept on its row)
            val focusedId = host.focusedChild?.tag as? String
            val kept = (0 until host.childCount).map { host.getChildAt(it) }.associateBy { it.tag as String }
            host.removeAllViews()
            for (line in now) {
                val v = (kept[rh.identity(line)] as? TextView)?.also { playingLinesRowWords(it, line) }
                    ?: playingLinesRowView(line)
                host.addView(v, playingLinesRowParams())
            }
            val to = (plan.focus as? com.safeiot.privyhub.streaming.RowsHold.Focus.ToRow)?.identity ?: focusedId
            if (plan.focus is com.safeiot.privyhub.streaming.RowsHold.Focus.ToStop) {
                if (stopButton.requestFocus()) counts.focusMoved()
            } else if (to != null && viewOf(to)?.requestFocus() == true) counts.focusMoved()
            return
        }
        // the focus first, off a row that goes (to the next row, else the one before, else STOP)
        when (val f = plan.focus) {
            is com.safeiot.privyhub.streaming.RowsHold.Focus.ToRow ->
                if (viewOf(f.identity)?.requestFocus() == true) counts.focusMoved()
            is com.safeiot.privyhub.streaming.RowsHold.Focus.ToStop -> if (stopButton.requestFocus()) counts.focusMoved()
            else -> Unit
        }
        for (id in plan.removed) viewOf(id)?.let { host.removeView(it) }
        for ((index, line) in plan.added) host.addView(playingLinesRowView(line), index.coerceIn(0, host.childCount),
            playingLinesRowParams())
        for (line in plan.retexted) (viewOf(rh.identity(line)) as? TextView)?.let { playingLinesRowWords(it, line) }
        val f = plan.focus
        if (f is com.safeiot.privyhub.streaming.RowsHold.Focus.ToRow && host.focusedChild?.tag != f.identity &&
            plan.added.any { rh.identity(it.second) == f.identity }) {
            if (viewOf(f.identity)?.requestFocus() == true) counts.focusMoved()
        }
    }

    private fun playingLinesPress(line: com.safeiot.privyhub.streaming.PlayingLines.Line) {
        if (movieMoveOffered) { rowMenuShow(line); return }   // B429 (queue DM): the row's menu, not a switch at once
        when (val p = com.safeiot.privyhub.streaming.PlayingLines.press(line)) {
            is com.safeiot.privyhub.streaming.PlayingLines.Press.GameSwitch -> castTapBar()
            is com.safeiot.privyhub.streaming.PlayingLines.Press.MovieSwitch -> movieMoveSwitchHere(p.holder)
            else -> Unit
        }
    }

    // ---- Queue DQ (B439-B446, under debug.privyhub.look, on unless 0): the look on the menu's own views -------------
    // Only drawing: no listener of a control, no words, no order and no request is changed here; with the look 0 none
    // of these is called (lookInstall returns at once, the others are only reached behind LookAndroid.on).

    private fun lookIsTv(): Boolean = castDeviceClass == com.safeiot.privyhub.streaming.BuildIdentity.TV

    /** B443: the TV's 5 % margins apply (the look on and the TV class). */
    private fun lookTvMargins(): Boolean = com.safeiot.privyhub.streaming.LookAndroid.on && lookIsTv()

    /**
     * B449 (queue DS): a tile drawn even, only with the look and tiles_even on. The guide's own list page (one column of
     * channel rows of up to four lines, under their group names) is left as it was: one tile a row, nothing to line up,
     * and two lines would cut its programme lines.
     */
    private fun lookTileEven(button: Button, node: SourceNode, guideListPage: Boolean, lp: GridLayout.LayoutParams) {
        val la = com.safeiot.privyhub.streaming.LookAndroid
        la.tilePlainLeftAsWas(button, node.nodeType, guideListPage)   // B451 (queue DT): no "  >" there either (tiles_plain on)
        if (!la.tilesEven || guideListPage) return
        val second = if (button.text.contains('\n')) 1 else 0
        val art = if (node.nodeType == "game" && node.artworkPath != null) dp(72 + 12) else 0   // scaleGameArtwork's widest + its padding
        la.tileEven(button, node.nodeType, second, art, lp)
    }

    /** B449 (queue DS): every tile of the screen at the screen's tallest need (look and tiles_even on; not the guide's list). */
    private fun lookTilesEvenRows(guideListPage: Boolean) {
        if (!com.safeiot.privyhub.streaming.LookAndroid.tilesEven || guideListPage) return
        val tiles = (0 until sourceGrid.childCount).map { sourceGrid.getChildAt(it) }
        val h = com.safeiot.privyhub.streaming.TilesEven.screenHeightPx(tiles.map { it.layoutParams.height })
        for (t in tiles) {
            val lp = t.layoutParams
            if (lp.height != h) {
                lp.height = h
                t.layoutParams = lp
            }
        }
    }

    private fun lookInstall() {
        val la = com.safeiot.privyhub.streaming.LookAndroid
        val lk = com.safeiot.privyhub.streaming.Look
        if (!la.on) return
        val root = findViewById<ViewGroup>(android.R.id.content).getChildAt(0)
        // B440: dark always, the palette's background; the top row's buttons outlines with their words
        la.liftOn(root)   // B450 (queue DS): with look_gradient, the background's faint lift in the top-left corner
        if (la.gradient) topControlBar.background = null else topControlBar.setBackgroundColor(lk.BACKGROUND)
        for (b in listOf(backButton, refreshButton, settingsButton, stopButton, restartButton)) {
            b.backgroundTintList = null   // the layout's buttons are Material's: no colorPrimary tint over the outline
            b.setBackgroundResource(la.buttonBackground())
            b.setTextColor(ContextCompat.getColorStateList(this, la.buttonText()))
        }
        statusText.setTextColor(lk.TEXT_SECONDARY)
        breadcrumbText.setTextColor(lk.TEXT_MAIN)
        // B444: the NOW PLAYING card -- the raised surface, its picture's frame with rounded corners
        nowPlayingBar.setBackgroundResource(la.cardBackground())
        la.frameOn(previewPlayerHost)   // B450 (queue DS): the picture frame where no picture is drawn
        la.frameOn(gameSessionPreview)
        (nowPlayingBar.layoutParams as? ViewGroup.MarginLayoutParams)?.let {
            it.setMargins(dp(12), dp(4), dp(12), dp(6))
            nowPlayingBar.layoutParams = it
        }
        ((nowPlayingBar.getChildAt(0) as? ViewGroup)?.getChildAt(0) as? TextView)?.setTextColor(lk.TEXT_SECONDARY)
        nowPlayingTitle.setTextColor(lk.TEXT_MAIN)
        nowPlayingProgress.setTextColor(lk.TEXT_SECONDARY)
        previewPlayerHost.outlineProvider = object : android.view.ViewOutlineProvider() {
            override fun getOutline(view: View, outline: android.graphics.Outline) {
                outline.setRoundRect(0, 0, view.width, view.height, dp(10).toFloat())
            }
        }
        previewPlayerHost.clipToOutline = true
        // B443: the TV's 5 % margins (48 dp at the sides, 27 dp top and bottom) and room for the growth
        if (lookTvMargins()) {
            val side = dp(lk.TV_SIDE_DP)
            val tb = dp(lk.TV_TOP_BOTTOM_DP + 2)
            val bar = dp(lk.TV_SIDE_DP + lk.TV_GROW_ROOM_DP)   // the end buttons' growth stays inside the margin
            topControlBar.setPadding(bar, tb, bar, topControlBar.paddingBottom)
            statusText.setPadding(side + dp(4), statusText.paddingTop, side, statusText.paddingBottom)
            (nowPlayingBar.layoutParams as? ViewGroup.MarginLayoutParams)?.let {
                it.marginStart = side
                it.marginEnd = side
                nowPlayingBar.layoutParams = it
            }
            sourceScroll.setPadding(side, sourceScroll.paddingTop, side, tb)
        }
        // B442: the wordmark where the plain title was
        lookWordmarkShow()
        breadcrumbText.addTextChangedListener(object : android.text.TextWatcher {
            override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) = Unit
            override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) = Unit
            override fun afterTextChanged(s: android.text.Editable?) = lookWordmarkShow()
        })
        // B441/B443: every text in Inter, every focusable button with the TV's growth, at every layout
        la.keepStyled(root)
    }

    /**
     * B442: the top screen's plain "PrivyHub" drawn as the wordmark (the words stay the view's text, drawn clear, so a
     * screen reader still reads them and the handhelds' compact top row hides it as before); a deeper screen keeps its
     * place name, on the handhelds with the small icon mark before it.
     */
    private fun lookWordmarkShow() {
        val lk = com.safeiot.privyhub.streaming.Look
        if (lk.wordmarkFor(breadcrumbText.text)) {
            val h = dp(if (lookIsTv()) 34 else 28)
            val d = ContextCompat.getDrawable(this, R.drawable.privyhub_wordmark)?.mutate()
            d?.setBounds(0, 0, (h * 1414.84f / 512f).toInt(), h)
            breadcrumbText.setCompoundDrawablesRelative(d, null, null, null)
            breadcrumbText.setTextColor(android.graphics.Color.TRANSPARENT)
            breadcrumbText.contentDescription = lk.PLAIN_TITLE
        } else {
            val d = if (lookIsTv()) null else ContextCompat.getDrawable(this, R.drawable.privyhub_icon)?.mutate()?.also {
                val h = dp(20)
                it.setBounds(0, 0, h * it.intrinsicWidth / it.intrinsicHeight.coerceAtLeast(1), h)
            }
            breadcrumbText.setCompoundDrawablesRelative(d, null, null, null)
            breadcrumbText.compoundDrawablePadding = dp(8)
            breadcrumbText.setTextColor(lk.TEXT_MAIN)
            breadcrumbText.contentDescription = null
        }
    }

    /** B444: a row's room for its words on one line (the screen less the row's margins and padding). */
    private fun lookRowWidthPx(): Float {
        val pl = com.safeiot.privyhub.streaming.PlayingLines
        val lp = playingLinesRowParams()
        val root = findViewById<ViewGroup>(android.R.id.content).getChildAt(0)
        return (resources.displayMetrics.widthPixels - lp.leftMargin - lp.rightMargin - root.paddingLeft -
            root.paddingRight - 2 * pl.ROW_PAD_H_DP * resources.displayMetrics.density).coerceAtLeast(1f)
    }

    /** B440: the one main action of a box drawn as the cyan fill with near-black words (0: not called). */
    private fun lookMainButton(b: Button?) {
        if (b == null || !com.safeiot.privyhub.streaming.LookAndroid.on) return
        b.setBackgroundResource(R.drawable.look_main_background)
        b.backgroundTintList = null
        b.setTextColor(ContextCompat.getColorStateList(this, R.color.look_main_text))
    }

    /**
     * B444: the row's menu in the look -- on the TV a centred box, on the handhelds a sheet rising from the bottom
     * edge. The same buttons in the same order with the same actions (each press: the box closes, then
     * [rowMenuDo] with that item, as the list's press did); Switch here the cyan fill and first in focus on the TV;
     * Cancel as plain words last (closes, as the box's Cancel did). The title is the one line as today.
     */
    private fun lookRowMenuShow(line: com.safeiot.privyhub.streaming.PlayingLines.Line,
                                items: List<com.safeiot.privyhub.streaming.RowMenu.Item>) {
        val lk = com.safeiot.privyhub.streaming.Look
        val la = com.safeiot.privyhub.streaming.LookAndroid
        val tv = lookIsTv()
        val dialog: android.app.Dialog = if (tv) AlertDialog.Builder(this).create()
            else com.google.android.material.bottomsheet.BottomSheetDialog(this)
        val main = lk.mainIndex(com.safeiot.privyhub.streaming.Look.Box.ROW_MENU, items.map { it.label })
        val box = android.widget.LinearLayout(this).apply {
            orientation = android.widget.LinearLayout.VERTICAL
            setPadding(dp(20), dp(20), dp(20), dp(16))
        }
        val named = com.safeiot.privyhub.streaming.RowName.titleLines(line)   // B448 (queue DR): null = as before
        if (named != null) box.addView(rowNameTitleView(this, named, true)) else
        box.addView(TextView(this).apply {
            text = com.safeiot.privyhub.streaming.RowMenu.title(line)
            textSize = 18f
            setTextColor(lk.TEXT_MAIN)
            setPadding(dp(4), 0, dp(4), dp(12))
        })
        val buttons = ArrayList<Button>()
        for ((i, item) in items.withIndex()) {
            val b = Button(this).apply {
                text = item.label
                isAllCaps = true
                textSize = 15f
                isFocusable = true
                setBackgroundResource(la.buttonBackground())
                setTextColor(ContextCompat.getColorStateList(this@MainActivity, la.buttonText()))
                setOnClickListener {
                    dialog.dismiss()
                    rowMenuDo(line, item)
                }
            }
            if (i == main) lookMainButton(b)
            buttons.add(b)
            box.addView(b, android.widget.LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(52)).apply {
                setMargins(0, dp(5), 0, dp(5))
            })
        }
        val cancel = Button(this).apply {
            text = com.safeiot.privyhub.streaming.RowMenu.Item.CANCEL.label
            isAllCaps = true
            textSize = 15f
            isFocusable = true
            setBackgroundResource(R.drawable.look_tile_background)
            background?.alpha = 0
            setTextColor(lk.TEXT_SECONDARY)
            setOnFocusChangeListener { v, has -> v.background?.alpha = if (has) 255 else 0 }
            setOnClickListener { dialog.dismiss() }
        }
        box.addView(cancel, android.widget.LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, dp(52)).apply {
            setMargins(0, dp(6), 0, 0)
        })
        if (dialog is AlertDialog) dialog.setView(box) else dialog.setContentView(box)
        dialog.setOnShowListener {
            la.styleTree(box)
            la.sheetOn((dialog as? com.google.android.material.bottomsheet.BottomSheetDialog)
                ?.findViewById(com.google.android.material.R.id.design_bottom_sheet))   // B450 (queue DS)
            // the TV: the box's first button in focus as the list's first was (OK then OK still switches)
            if (tv) buttons.getOrNull(com.safeiot.privyhub.streaming.RowMenu.firstFocus(items))?.requestFocus()
        }
        dialog.setOnDismissListener { if (rowMenuBox === dialog) { rowMenuBox = null; rowMenuLine = null } }
        rowMenuBox = dialog
        rowMenuLine = line
        dialog.show()
    }

    // ---- B429 (queue DM): the card only where it plays, and the row's menu --------------------------------------------

    private var rowMenuBox: android.app.Dialog? = null   // B444: the look's box may be the handhelds' sheet
    private var rowMenuLine: com.safeiot.privyhub.streaming.PlayingLines.Line? = null
    private var rowMenuFocusToRow = false
    private var rowMenuHidCard = false   // the card taken away here (only then put back by a redraw)
    private var rowMenuShownRemote = ""

    /** "Playing here", the one question the game's card asks (off: the card whenever a game is active, as before). */
    private fun rowMenuGameCardShown(): Boolean =
        com.safeiot.privyhub.streaming.RowMenu.gameCardShown(movieMoveOffered, gameSessionActive, castSwitch, castOwnedHere, castMovingAwayTo)

    /** The game's card goes (it plays elsewhere): the whole bar, its picture box, SAVE, LOAD and END with it. */
    private fun rowMenuCardLeaves() {
        // B430 (queue DN): asked at every poll while a game plays elsewhere; the card already gone, nothing to do (it
        // blanked the rows' compare here and rebuilt them all once a second, the TV's focus and a press lost with them)
        if (com.safeiot.privyhub.streaming.RowsHold.cardAlreadyGone(rowMenuHidCard, nowPlayingBar.visibility == View.VISIBLE)) return
        if (nowPlayingBar.hasFocus()) rowMenuFocusToRow = true
        rowMenuHidCard = true
        hideNowPlaying()
        playingLinesRedraw()   // the rows as they are (the TV's focus to the first row when the card held it)
    }

    private fun rowMenuShow(line: com.safeiot.privyhub.streaming.PlayingLines.Line) {
        rowMenuClose()
        val items = com.safeiot.privyhub.streaming.RowMenu.items(line.kind, line.switchHere).filter { it != com.safeiot.privyhub.streaming.RowMenu.Item.CANCEL }
        if (com.safeiot.privyhub.streaming.LookAndroid.on) { lookRowMenuShow(line, items); return }   // B444 (queue DQ)
        val named = com.safeiot.privyhub.streaming.RowName.titleLines(line)   // B448 (queue DR): null = as before
        val dialog = AlertDialog.Builder(this)
            .let { b -> if (named != null) b.setCustomTitle(rowNameTitleView(b.context, named, false))
                else b.setTitle(com.safeiot.privyhub.streaming.RowMenu.title(line)) }
            .setItems(items.map { it.label }.toTypedArray()) { _, which -> rowMenuDo(line, items[which]) }
            .setNegativeButton(com.safeiot.privyhub.streaming.RowMenu.Item.CANCEL.label, null)
            .create()
        dialog.setOnShowListener {
            dialog.listView?.let { lv ->
                lv.requestFocus()
                lv.setSelection(com.safeiot.privyhub.streaming.RowMenu.firstFocus(items))   // the TV: OK then OK still switches
            }
        }
        dialog.setOnDismissListener { if (rowMenuBox === dialog) { rowMenuBox = null; rowMenuLine = null } }
        rowMenuBox = dialog
        rowMenuLine = line
        dialog.show()
    }

    private fun rowMenuClose() {
        val d = rowMenuBox ?: return
        rowMenuBox = null
        rowMenuLine = null
        if (d.isShowing) d.dismiss()
    }

    private fun rowMenuDo(line: com.safeiot.privyhub.streaming.PlayingLines.Line, item: com.safeiot.privyhub.streaming.RowMenu.Item) {
        when (val a = com.safeiot.privyhub.streaming.RowMenu.action(line, item)) {
            is com.safeiot.privyhub.streaming.RowMenu.Action.GameSwitch -> castTapBar()   // the row's press until now
            is com.safeiot.privyhub.streaming.RowMenu.Action.GameSave -> showGameSlotDialog(action = "save-state")
            is com.safeiot.privyhub.streaming.RowMenu.Action.GameLoad -> showGameSlotDialog(action = "load-state")
            is com.safeiot.privyhub.streaming.RowMenu.Action.GameEnd -> showGameEndDialog(fromRow = true)
            is com.safeiot.privyhub.streaming.RowMenu.Action.MovieSwitch -> movieMoveSwitchHere(a.holder)
            is com.safeiot.privyhub.streaming.RowMenu.Action.MovieRemote -> rowMenuRemote(a.holder, a.what)
            else -> Unit
        }
    }

    /** A movie's Restart or Stop where it plays: the hub tells that device on its next beat. */
    private fun rowMenuRemote(holder: String, what: String) {
        val host = getCompanionHost()
        if (host.isBlank()) return
        val form = com.safeiot.privyhub.streaming.RowMenu.remoteForm(holder, what)
        networkExecutor.execute {
            val words = try {
                val r = JSONObject(httpPost("http://$host:$CONTROL_PORT${com.safeiot.privyhub.streaming.RowMenu.REMOTE_PATH}", form = form))
                r.optString("text", if (r.optBoolean("ok", false)) "" else "Couldn't reach that device.")
            } catch (error: Exception) {
                Log.w(TAG, "row menu remote failed: ${error.javaClass.simpleName}")
                "Couldn't reach that device."
            }
            runOnUiThread { if (words.isNotEmpty()) statusText.text = words }
        }
    }

    /** This device plays the movie a row's menu named: Stop as STOP does, Restart as RESTART does (once a request). */
    private fun rowMenuOnRemote(r: com.safeiot.privyhub.streaming.RowMenu.Remote) {
        if (rowMenuShownRemote == r.key) return
        rowMenuShownRemote = r.key
        if (player == null) return
        when (r.what) {
            com.safeiot.privyhub.streaming.RowMenu.DO_STOP -> stopPlaybackAndRemoteSource()
            com.safeiot.privyhub.streaming.RowMenu.DO_RESTART -> restartCurrentVod()
        }
        if (r.text.isNotEmpty()) android.widget.Toast.makeText(this, r.text, android.widget.Toast.LENGTH_LONG).show()
    }

    private fun movieMoveSwitchHere(holder: String = "") {
        val host = getCompanionHost()
        if (host.isBlank()) return
        val press = android.os.SystemClock.uptimeMillis()
        statusText.text = "Switching here…"
        // B417 (queue DI): the line's own movie, by its holder (none: the hub's newest, as before)
        val form = com.safeiot.privyhub.streaming.PlayingLines.movieSwitchForm(holder)
        networkExecutor.execute {
            try {
                val url = "http://$host:$CONTROL_PORT${com.safeiot.privyhub.streaming.MovieMove.SWITCH_PATH}"
                val r = JSONObject(if (form.isEmpty()) httpPost(url) else httpPost(url, form = form))
                runOnUiThread {
                    if (!r.optBoolean("ok", false)) {
                        statusText.text = r.optString("text", "Couldn't switch here.")
                        return@runOnUiThread
                    }
                    val st = com.safeiot.privyhub.streaming.MovieMove.Stages(press)
                    st.told(android.os.SystemClock.uptimeMillis())
                    movieMoveStartAt(r.optString("movie_move"), r.optString("src"), r.optLong("pos_ms", 0L),
                        r.optString("text"), st, com.safeiot.privyhub.streaming.MovieMove.vodFileFrom(r))
                }
            } catch (error: Exception) {
                Log.w(TAG, "movie switch here failed: ${error.javaClass.simpleName}")
                runOnUiThread { statusText.text = "Couldn't switch here." }
            }
        }
    }

    private fun movieMoveOnPickup(p: com.safeiot.privyhub.streaming.MovieMove.Pickup) {
        if (movieMoveShownPickup == p.request) return
        movieMoveShownPickup = p.request
        if (player != null && movieMoveBeating) {
            // the hub only sends one to a device not playing a movie; a race: said failed, the sender gets RESUME
            movieMoveTellStarted(p.request, false)
            return
        }
        movieMoveStartAt(p.request, p.src, p.posMs, p.text,
            com.safeiot.privyhub.streaming.MovieMove.Stages(android.os.SystemClock.uptimeMillis()), p.file)
    }

    private fun movieMoveOnNotice(n: com.safeiot.privyhub.streaming.MovieMove.Notice) {
        if (n.kind == "remote") return   // B429: a row's Stop / Restart is rowMenuOnRemote's (never only words)
        val key = n.kind + ":" + n.request
        if (movieMoveShownNotice == key) return
        movieMoveShownNotice = key
        if (com.safeiot.privyhub.streaming.MovieMove.stopsOnBeat(n)) {
            if (movieMoveBeating) movieMoveStopHere(n.text)
            return
        }
        statusText.text = n.text
        if (n.resume && n.src.isNotEmpty()) {
            val at = com.safeiot.privyhub.streaming.MovieMove.resumeAt(n.posMs, movieMovePosAtPress)
            AlertDialog.Builder(this)
                .setTitle("PrivyHub")
                .setMessage(n.text)
                .setPositiveButton("RESUME") { _, _ -> movieMoveStartAt(null, n.src, at, "Resuming…", null) }
                .setNegativeButton("OK", null)
                .show()
        } else {
            android.widget.Toast.makeText(this, n.text, android.widget.Toast.LENGTH_LONG).show()
        }
    }

    /** Start a movie by its source id at a place (a pickup, a Switch here, a RESUME): no "Resume from" question. */
    private fun movieMoveStartAt(request: String?, src: String, posMs: Long, text: String,
                                 stages: com.safeiot.privyhub.streaming.MovieMove.Stages?,
                                 file: com.safeiot.privyhub.streaming.MovieMove.VodFile? = null) {
        if (src.isEmpty()) return
        val host = getCompanionHost()
        if (host.isBlank()) { request?.let { movieMoveTellStarted(it, false) }; return }
        movieMoveAwaiting = request
        movieMoveAwaitingSrc = src                                   // B428
        movieMoveAwaitingAt = android.os.SystemClock.uptimeMillis()
        movieMoveStages = stages
        statusText.text = text
        val node = movieMoveFind(src) ?: SourceNode(id = src, name = "the movie", nodeType = "source")
        val direct = node.playback
        if (direct != null && !direct.url.isNullOrBlank()) {
            beginPlayback(node = node, playback = direct, mediaUrl = direct.url, startPositionMs = posMs,
                clearSavedProgress = false)
            stages?.started(android.os.SystemClock.uptimeMillis())
            return
        }
        // B402: a movie file whose place is known opens at once at the place; the hub's start call goes beside it
        val atOnce = com.safeiot.privyhub.streaming.MovieMove.openAtOnce(host, file,
            direct?.let { com.safeiot.privyhub.streaming.MovieMove.vodFile(it.type, it.port, it.path) })
        if (atOnce != null) {
            val f = file ?: com.safeiot.privyhub.streaming.MovieMove.vodFile(direct?.type, direct?.port ?: 0, direct?.path)!!
            networkExecutor.execute {
                try { httpPost("http://$host:$CONTROL_PORT/sources/$src/start") } catch (_: Exception) { }
            }
            beginPlayback(node = node, playback = direct ?: PlaybackInfo(type = "vod", port = f.port, path = f.path),
                mediaUrl = atOnce, startPositionMs = posMs, clearSavedProgress = false)
            stages?.started(android.os.SystemClock.uptimeMillis())
            return
        }
        releasePlayer()
        networkExecutor.execute {
            try {
                val playback = parseStartedSourcePlayback(httpPost("http://$host:$CONTROL_PORT/sources/$src/start"))
                val mediaUrl = "http://$host:${playback.port}${playback.path}"
                runOnUiThread {
                    beginPlayback(node = node, playback = playback, mediaUrl = mediaUrl, startPositionMs = posMs,
                        clearSavedProgress = false)
                    stages?.started(android.os.SystemClock.uptimeMillis())
                }
            } catch (error: Exception) {
                Log.w(TAG, "movie start for a move failed: ${error.javaClass.simpleName}")
                movieMoveAwaiting = null
                request?.let { movieMoveTellStarted(it, false) }
                runOnUiThread { statusText.text = "Couldn't start the movie here." }
            }
        }
    }

    private fun movieMoveTellStarted(request: String, ok: Boolean) {
        val host = getCompanionHost()
        if (host.isBlank()) return
        networkExecutor.execute {
            try {
                val r = com.safeiot.privyhub.streaming.MovieMove.startedCall(request, ok).let {
                    httpPost("http://$host:$CONTROL_PORT${it.path}", form = it.form)
                }
                // B428 (queue DL): the hub had already given the movie back: this late picture stops itself
                val back = com.safeiot.privyhub.streaming.MovieMove.givenBackFrom(
                    try { JSONObject(r) } catch (_: Exception) { null })
                if (ok && back != null) runOnUiThread {
                    movieMoveSayPicture = null
                    if (movieMoveBeating) movieMoveStopHere(back)
                }
            } catch (error: Exception) {
                Log.w(TAG, "movie started answer failed: ${error.javaClass.simpleName}")
            }
        }
    }

    /** Called from playMedia (a movie, not live TV): the first picture answers a waiting move; the beat starts. */
    private fun movieMoveAttach(exoPlayer: ExoPlayer, url: String, sourceId: String) {
        if (!movieMoveOffered) { movieMoveAwaiting = null; return }
        // B428 (queue DL): a request left waiting (stopped before its picture) never answers for another start
        if (!com.safeiot.privyhub.streaming.MovieMove.awaitingHolds(movieMoveAwaitingSrc, movieMoveAwaitingAt,
                sourceId, android.os.SystemClock.uptimeMillis())) movieMoveAwaiting = null
        movieMoveSrc = sourceId
        movieMoveHash = com.safeiot.privyhub.streaming.MovieReport.movieHash(url)
        exoPlayer.addListener(object : Player.Listener {
            override fun onRenderedFirstFrame() {
                val req = movieMoveAwaiting ?: return
                movieMoveAwaiting = null
                movieMoveSayPicture = req   // B428
                movieMoveStages?.let {
                    it.picture(android.os.SystemClock.uptimeMillis())
                    Log.i(TAG, it.line())
                }
                movieMoveTellStarted(req, true)
            }
            override fun onPlayerError(error: androidx.media3.common.PlaybackException) {
                val req = movieMoveAwaiting ?: return
                movieMoveAwaiting = null
                movieMoveTellStarted(req, false)
            }
        })
        movieMoveBeating = true
        castHandler.removeCallbacks(movieMoveBeat)
        castHandler.post(movieMoveBeat)
        movieMoveTargetsStart()   // B403 / B423: the targets read while a movie plays (STOP's box holds Move to)
    }

    private val movieMoveBeat: Runnable = object : Runnable {
        override fun run() {
            if (!movieMoveBeating) return
            val p = player ?: return
            val src = movieMoveSrc ?: return
            val host = getCompanionHost()
            val pos = p.currentPosition
            val state = if (p.playWhenReady) "playing" else "paused"
            val movie = movieMoveHash
            // B428 (queue DL): while a moved movie starts here, the beat says how far it has got
            val start = (movieMoveAwaiting ?: movieMoveSayPicture)?.let { req ->
                val picture = movieMoveAwaiting == null
                movieMoveSayPicture = null
                com.safeiot.privyhub.streaming.MovieMove.Start(req,
                    com.safeiot.privyhub.streaming.MovieMove.startWord(picture, false,
                        p.duration != androidx.media3.common.C.TIME_UNSET, movieSession?.bytesRead() ?: 0L),
                    movieSession?.bytesRead() ?: -1L)
            }
            if (host.isNotBlank()) networkExecutor.execute {
                try {
                    val r = com.safeiot.privyhub.streaming.MovieMove.beatCall(src, movie, pos, state, start).let {
                        JSONObject(httpPost("http://$host:$CONTROL_PORT${it.path}", form = it.form))
                    }
                    val n = com.safeiot.privyhub.streaming.MovieMove.noticeFrom(r.optJSONObject("notice"))
                    if (com.safeiot.privyhub.streaming.MovieMove.stopsOnBeat(n)) runOnUiThread { movieMoveOnNotice(n!!) }
                    com.safeiot.privyhub.streaming.RowMenu.remoteFrom(r.optJSONObject("notice"))?.let { rm -> runOnUiThread { rowMenuOnRemote(rm) } }   // B429
                } catch (_: Exception) {
                    // a missed beat: the next one (the hub's play goes stale after its own time)
                }
            }
            castHandler.postDelayed(this, movieMoveBeatMs)
        }
    }

    /** From releasePlayer: the beat stops and the hub hears the movie ended here (once). */
    private fun movieMoveEndBeat() {
        movieMoveTargetsStop()   // B403
        if (!movieMoveBeating) return
        movieMoveBeating = false
        castHandler.removeCallbacks(movieMoveBeat)
        val src = movieMoveSrc ?: return
        val host = getCompanionHost()
        if (host.isBlank()) return
        networkExecutor.execute {
            try {
                com.safeiot.privyhub.streaming.MovieMove.beatCall(src, movieMoveHash, 0L, "ended").let {
                    httpPost("http://$host:$CONTROL_PORT${it.path}", form = it.form)
                }
            } catch (_: Exception) {
            }
        }
    }

    /** This device's movie went to another: stop here without stopping the hub's source (the other device plays it). */
    private fun movieMoveStopHere(text: String) {
        movieMoveAwaiting = null      // B428: a stop (moved away, or given back while starting) answers nothing more
        movieMoveSayPicture = null
        releasePlayer()
        activeSourceId = null
        renderCurrentPage()
        statusText.text = text
        android.widget.Toast.makeText(this, text, android.widget.Toast.LENGTH_LONG).show()
    }

    private fun movieMoveReadTargets(host: String): Pair<List<Cast.Target>, List<String>> {
        val r = JSONObject(httpPost("http://$host:$CONTROL_PORT${com.safeiot.privyhub.streaming.MovieMove.TARGETS_PATH}"))
        val can = r.optJSONArray("targets")
        val cannot = r.optJSONArray("unable")
        val ok = (0 until (can?.length() ?: 0)).mapNotNull { i ->
            can?.optJSONObject(i)?.let {   // B423: with its class, so Move to names a TV as the game does
                com.safeiot.privyhub.streaming.ClassNames.target(classNamesOn,   // B425 (off: as sent)
                    Cast.Target(it.optString("id"), it.optString("name", "a paired device"), it.optString("class")))
            }
        }.filter { it.id.isNotEmpty() }
        val why = (0 until (cannot?.length() ?: 0)).mapNotNull { i -> cannot?.optJSONObject(i)?.optString("text") }
            .filter { it.isNotEmpty() }
        return ok to why
    }

    // ---- B403 (queue DG) / B423 (queue DJ), under debug.privyhub.movie_move: STOP's box holds Move to ------------------
    // B423: the Move to button beside STOP is gone (it crammed the TV's top); a movie's Move to lives inside its STOP box
    // as a game's lives inside its END box (MovieStopBox). The targets are still read while a movie plays.
    @Volatile private var movieMoveTargets: List<Cast.Target> = emptyList()
    private var movieMoveTargetsLookAt = -1L
    private var movieStopBox: AlertDialog? = null

    private val movieMoveTargetsLook: Runnable = object : Runnable {
        override fun run() {
            if (!movieMoveBeating || player == null) { movieStopBoxClose(); return }
            val now = android.os.SystemClock.uptimeMillis()
            val open = movieStopBox?.isShowing == true
            if (open || com.safeiot.privyhub.streaming.MovieStopControls.targetsLookDue(now, movieMoveTargetsLookAt)) {
                movieMoveTargetsLookAt = now
                val host = getCompanionHost()
                if (host.isNotBlank()) networkExecutor.execute {
                    val t = try { movieMoveReadTargets(host).first } catch (_: Exception) { emptyList() }
                    runOnUiThread { movieMoveTargets = t; movieStopBoxRefresh() }
                }
            }
            castHandler.postDelayed(this, com.safeiot.privyhub.streaming.MovieStopBox.lookMs(open))
        }
    }

    private fun movieMoveTargetsStart() {
        movieMoveTargetsLookAt = -1L
        castHandler.removeCallbacks(movieMoveTargetsLook)
        castHandler.post(movieMoveTargetsLook)
    }

    private fun movieMoveTargetsStop() {
        castHandler.removeCallbacks(movieMoveTargetsLook)
        movieMoveTargets = emptyList()
        movieStopBoxClose()   // B423: the box closes by itself when its movie ends here or is pulled away
    }

    /** B423: STOP with a movie playing here: the box (Move to inside), or at once with no device to take it. */
    private fun movieStopPressed() {
        // B429 (queue DM): Move to leaves the STOP box too: STOP stops at once, one press, on every class
        if (!com.safeiot.privyhub.streaming.RowMenu.stopOpensBox(movieMoveOffered, true)) { stopPlaybackAndRemoteSource(); return }
        when (com.safeiot.privyhub.streaming.MovieStopBox.onStop(movieMovePropertyOn, movieMoveOffered,
                player != null && movieMoveBeating, movieMoveTargets)) {
            com.safeiot.privyhub.streaming.MovieStopBox.StopPress.OPEN_BOX -> movieStopBoxShow()
            else -> stopPlaybackAndRemoteSource()
        }
    }

    /** The movie's STOP box, the game's END box's twin: Move to (left), Cancel, Stop (right); the TV's focus on Stop. */
    private fun movieStopBoxShow() {
        val box = com.safeiot.privyhub.streaming.MovieStopBox
        val buttons = box.buttons(movieMoveTargets) ?: run { stopPlaybackAndRemoteSource(); return }
        val label = { place: com.safeiot.privyhub.streaming.MovieStopBox.Place -> buttons.first { it.place == place }.label }
        val dialog = AlertDialog.Builder(this)
            .setTitle(box.TITLE)
            .setMessage(box.QUESTION)
            .setPositiveButton(label(MovieStopPlace.POSITIVE)) { _, _ -> stopPlaybackAndRemoteSource() }
            .setNegativeButton(label(MovieStopPlace.NEGATIVE), null)
            .setNeutralButton(label(MovieStopPlace.NEUTRAL)) { _, _ ->
                when (val p = box.press(MovieStopPlace.NEUTRAL, movieMoveTargets)) {
                    is com.safeiot.privyhub.streaming.MovieStopBox.Press.MoveTo -> movieMoveSend(p.target.id, "move")
                    // several: the game's own "Choose a device" list (castChooseThen), then the move
                    is com.safeiot.privyhub.streaming.MovieStopBox.Press.Choose ->
                        castChooseThen(p.targets) { movieMoveSend(it.id, "move") }
                    else -> Unit
                }
            }
            .create()
        dialog.setOnShowListener {
            if (box.firstFocus(castDeviceClass == com.safeiot.privyhub.streaming.BuildIdentity.TV) == MovieStopPlace.POSITIVE) {
                dialog.getButton(AlertDialog.BUTTON_POSITIVE)?.requestFocus()
            }
        }
        dialog.setOnDismissListener { if (movieStopBox === dialog) movieStopBox = null }
        movieStopBox = dialog
        dialog.show()
        movieMoveTargetsStart()   // read every second while the box is open (a leaving target loses its button)
    }

    /** The targets read again with the box open: Move to's label as the game names it, or its button gone. */
    private fun movieStopBoxRefresh() {
        val d = movieStopBox ?: return
        if (!d.isShowing) return
        val b = d.getButton(AlertDialog.BUTTON_NEUTRAL) ?: return
        val label = com.safeiot.privyhub.streaming.MovieStopBox.moveLabelAfter(movieMoveTargets)
        if (label == null) {
            if (b.hasFocus()) d.getButton(AlertDialog.BUTTON_POSITIVE)?.requestFocus()
            b.visibility = View.GONE
        } else {
            if (b.text?.toString() != label) b.text = label
            b.visibility = View.VISIBLE
        }
    }

    private fun movieStopBoxClose() {
        val d = movieStopBox ?: return
        movieStopBox = null
        if (d.isShowing) d.dismiss()
    }

    /** A movie's long-press (offered): Play on <name> (or the words of why none can). */
    private fun movieMovePlayOn(node: SourceNode) {
        val host = getCompanionHost()
        if (host.isBlank()) return
        networkExecutor.execute {
            val (targets, why) = try { movieMoveReadTargets(host) } catch (_: Exception) { emptyList<Cast.Target>() to emptyList() }
            runOnUiThread {
                if (targets.isEmpty()) {
                    android.widget.Toast.makeText(this, why.firstOrNull() ?: "No other device can play it now.",
                        android.widget.Toast.LENGTH_LONG).show()
                    return@runOnUiThread
                }
                AlertDialog.Builder(this).setTitle("Play on")
                    .setItems(targets.map { "Play on ${it.name}" }.toTypedArray()) { _, i ->
                        movieMoveSend(targets[i].id, "play", node.id,
                            com.safeiot.privyhub.streaming.MovieMove.playOnHash(node.playback?.type, node.playback?.path), 0L)
                    }
                    .setNegativeButton("Cancel", null).show()
            }
        }
    }

    private fun movieMoveSend(target: String, kind: String, srcIn: String? = null, movieIn: String? = null,
                              posIn: Long = -1L) {
        val host = getCompanionHost()
        if (host.isBlank()) return
        val src = srcIn ?: movieMoveSrc ?: return
        val movie = movieIn ?: movieMoveHash
        val pos = if (posIn >= 0L) posIn else (player?.currentPosition ?: 0L)
        movieMovePosAtPress = pos
        val press = android.os.SystemClock.uptimeMillis()
        networkExecutor.execute {
            try {
                val r = com.safeiot.privyhub.streaming.MovieMove.moveCall(target, kind, src, movie, pos).let {
                    JSONObject(httpPost("http://$host:$CONTROL_PORT${it.path}", form = it.form))
                }
                val told = android.os.SystemClock.uptimeMillis() - press
                runOnUiThread {
                    val text = r.optString("text", if (r.optBoolean("ok")) "" else "Couldn't move it.")
                    Log.i(TAG, "movie move told_ms=$told kind=$kind ok=${r.optBoolean("ok")}")
                    if (r.optBoolean("ok") && r.optBoolean("stop_here")) movieMoveStopHere(text)
                    else android.widget.Toast.makeText(this, text, android.widget.Toast.LENGTH_LONG).show()
                }
            } catch (error: Exception) {
                Log.w(TAG, "movie move failed: ${error.javaClass.simpleName}")
                runOnUiThread { statusText.text = "Couldn't reach the hub." }
            }
        }
    }


    // ---- B333: Play on TV and Move a running game (all of it only when the hub's status carries `cast`) ----------

    @Volatile
    private var castOffered = false

    // B346: the hub's status said `cast.switch` (PRIVYHUB_SWITCH=1 there); who owns the running game (null: nobody)
    @Volatile
    private var castSwitch = false
    @Volatile
    private var castOwnedHere: Boolean? = null
    @Volatile
    private var castOwnerName: String = ""
    @Volatile
    private var castLiveGameId: String = ""
    @Volatile
    private var castUnable: List<Cast.Unable> = emptyList()

    // B340: every start and stop of the menu's listener (Cast.MenuListener; touched on the main thread only)
    private val castMenu = Cast.MenuListener()

    // B351 (queue CY): the owner word as the bar last showed it, its last read, and a fresh switch away's hold
    @Volatile private var castOwnerKey: String? = null
    @Volatile private var castOwnerReadAtMs = 0L
    @Volatile private var castOwnerReadInFlight = false
    @Volatile private var castMovedTo: String? = null
    @Volatile private var castMovedAtMs = 0L

    // B352 (queue CY): one press, one join, one stream screen (main thread only); the join's move id for the stream
    private val castJoin = Cast.JoinGuard()
    @Volatile private var castFailFast = false
    private val castStreamOpen = Cast.StreamOpenGuard()
    private var castJoinMove: String? = null

    // B356 (queue CZ): the hub's in-flight word, the bar's last drawn owner key, the last status read, this run's
    // pressed switches; B357: the switch's answer carries the join (each only when the hub's status says so)
    @Volatile private var castInflight = false
    @Volatile private var castOneCall = false
    @Volatile private var castMovingAwayTo: String? = null   // B359 (only with the in-flight hub)
    @Volatile private var castBarKey: String? = null
    @Volatile private var castLastStatus: JSONObject? = null
    private val castPressedSwitches = LinkedHashSet<String>()

    @Volatile
    private var castPollInFlight = false

    // B343: the process's first answered poll, said once in the log (when a device becomes a target, seen from the app)
    private var castFirstPollSaid = false
    private var castUpAtMs = 0L

    private fun castSayFirstPoll() {
        castFirstPollSaid = true
        val now = android.os.SystemClock.uptimeMillis()
        val sinceStart = now - android.os.Process.getStartUptimeMillis()
        val sinceUp = if (castUpAtMs > 0L) (now - castUpAtMs).toString() else "none"
        Log.i(TAG, "cast first poll ok ms_since_process_start=$sinceStart ms_since_connection_up=$sinceUp starts=${castMenu.starts}")
    }

    private var castShownPickup: String? = null

    private var castShownNotice: String? = null

    private val castHandler =
        android.os.Handler(android.os.Looper.getMainLooper())

    private val castDeviceClass: String? by lazy {
        com.safeiot.privyhub.streaming.BuildIdentity.deviceClassOf(packageManager)
    }

    private fun castTakes(): Boolean {
        val prefs = getSharedPreferences(PREFS_NAME, MODE_PRIVATE)
        val stored = if (prefs.contains(Cast.SETTING_KEY)) prefs.getBoolean(Cast.SETTING_KEY, false) else null
        return Cast.takes(stored, castDeviceClass)
    }

    private fun castReadOffer(json: JSONObject) {
        val c = json.optJSONObject("cast")
        val paired = c?.optBoolean("paired", false) == true
        castOffered = Cast.offered(c != null, paired)
        castSwitch = Cast.switchOffered(castOffered, c?.has("switch") == true)   // B346 (absent: false, today's app)
        // B394: a movie's moves (the property on, paired, and `cast.movie` in the status; else false: today's app)
        movieMoveOffered = com.safeiot.privyhub.streaming.MovieMove.offered(movieMovePropertyOn && castOffered, c)
        movieMoveBeatMs = com.safeiot.privyhub.streaming.MovieMove.beatMs(c)
        castFailFast = Cast.failFastOffered(castSwitch, c?.optJSONObject("switch")?.optInt("fail_fast", 0) ?: 0)
        val sw = c?.optJSONObject("switch")
        castInflight = Cast.inflightOffered(castSwitch, sw?.optInt("inflight", 0) ?: 0)   // B356 (absent: false)
        castOneCall = Cast.oneCallOffered(castSwitch, sw?.optInt("one_call", 0) ?: 0)     // B357 (absent: false)
        val moving = if (castInflight) sw?.optJSONObject("moving") else null
        castLastStatus = json
        val ownedHereRaw = if (c == null || c.isNull("owned_here")) null else c.optBoolean("owned_here")
        val ownerNameRaw = if (c == null || c.isNull("owner_name")) "" else c.optString("owner_name", "")
        castLiveGameId = json.optJSONObject("game")?.optString("id", "").orEmpty()
        // B448 (queue DR): the game's own name for its row, from this same answer (0: "", the row's words as before)
        rowNameGame = com.safeiot.privyhub.streaming.RowName.gameName(rowNameOn,
            json.optJSONObject("game")?.let { g -> if (g.isNull("title")) null else g.optString("title") })
        // B351: the owner word as the bar shows it (a fresh "Moved to" holds it elsewhere until the hub says so too)
        val raw = Cast.ownerWord(json.optBoolean("active", false), json.optBoolean("paused", false), ownedHereRaw,
            ownerNameRaw, castLiveGameId)
        val movedTo = castMovedTo
        val ago = android.os.SystemClock.uptimeMillis() - castMovedAtMs
        if (movedTo != null && Cast.moveAwayOver(raw, ago)) castMovedTo = null
        val held = if (castSwitch) Cast.shownWord(raw, castMovedTo, ago) else raw
        // B356: the hub's moving word: "away" shows the other device's name at once (absent: the word as before)
        val shown = if (moving != null) Cast.shownWithMoving(held, moving.optString("here"),
            moving.optString("to_name")) else held
        castOwnedHere = if (castSwitch) shown.ownedHere else ownedHereRaw   // without the switch: today's value
        // B359: this device's game is going away (the moving word "away"): a tap only says so
        castMovingAwayTo = Cast.movingAwayTo(castInflight, moving?.optString("here"), moving?.optString("to_name"))
        castOwnerName = if (castSwitch) shown.ownerName else ownerNameRaw
        castOwnerKey = shown.key
        runOnUiThread {
            castApply(castMenu.onStatus(c != null, paired))   // B340: every status read says
            overlayStatusOk()   // B342
        }
    }

    /** B340: what a [Cast.MenuListener] event asks for: the tick posted (once), removed, or the menu's status read. */
    private fun castApply(act: Cast.Act) {
        when (act) {
            Cast.Act.START -> {
                castHandler.removeCallbacks(castTick)
                castHandler.post(castTick)
            }
            Cast.Act.STOP -> castHandler.removeCallbacks(castTick)
            Cast.Act.READ_STATUS -> {
                // B351: a REFRESH must not stop a running listener (before: the tick removed, `running` left true)
                if (Cast.readStatusRemovesTick(castMenu.running)) castHandler.removeCallbacks(castTick)
                refreshGameSessionBanner()
            }
            Cast.Act.NONE -> Unit
        }
    }

    /** The menu's listener: one poll a second while the menu is in front (a timed post, never a busy loop). */
    private val castTick = object : Runnable {
        override fun run() {
            if (!castMenu.running) return
            castPollOnce()
            // B351: the owner word every second tick (with the switch only)
            val now = android.os.SystemClock.uptimeMillis()
            if (Cast.ownerReadDue(castSwitch, castMenu.running, now - castOwnerReadAtMs, castInflight)) castOwnerRead()
            // B375 (queue DC): every 250 ms while this device may be told its game moved (switch in flight only)
            castHandler.postDelayed(this, Cast.menuPollMs(castOwnerPollOn, castInflight, castOwnedHere, castMovingAwayTo))
        }
    }

    /** B375: `debug.privyhub.owner_poll=0` = the 1-s poll always (read once). */
    private val castOwnerPollOn: Boolean by lazy { Cast.ownerPollFromSystem() }


    private fun castPollOnce() {
        if (castPollInFlight) return
        val host = getCompanionHost()
        if (host.isBlank()) return
        castPollInFlight = true
        // on its menu = PrivyHub in front with no live TV or video playing in it
        val path = Cast.pollPath(castDeviceClass, player == null, castTakes(), castSwitch) +
            com.safeiot.privyhub.streaming.MovieMove.pollSuffix(movieMoveOffered) +   // B394 (off: "")
            com.safeiot.privyhub.streaming.RowMenu.pollSuffix(movieMoveOffered) +   // B429 (off: "")
            com.safeiot.privyhub.streaming.ClassNames.pollSuffix(classNamesOn, classNamesForm)   // B425 (off: "")
        val mmOn = movieMoveOffered
        pollExecutor.execute {   // B426: its own thread (tap_lane=0: networkExecutor, as before)
            var polled = false
            try {
                val json = JSONObject(httpPost("http://$host:$CONTROL_PORT$path"))
                polled = true
                val pickup = json.optJSONObject("pickup")?.let {
                    Cast.Pickup(it.optString("request"), it.optString("kind"), it.optString("game_id"),
                        it.optString("title", "the game"), it.optString("from_name"), it.optInt("cancel_s", 0),
                        it.optString("text"), switch = it.optInt("switch", 0) == 1)   // B356 (absent: false)
                }
                val notice = json.optJSONObject("notice")?.let { castNotice(it) }
                runOnUiThread {
                    if (castMenu.pollsOk == 0 && !castFirstPollSaid) castSayFirstPoll()   // B343
                    castMenu.onPollOk()
                    if (pickup != null && pickup.request.isNotEmpty()) castOnPickup(pickup)
                    if (notice != null) castOnNotice(notice)
                    if (mmOn || movieMoveBarText != null || playingLinesMovies.isNotEmpty())   // B394; B417: the rows
                        movieMoveOnPoll(if (mmOn) json else null)
                }
            } catch (_: Exception) {
                // a missed poll is the next second's; B340: three in a row stop it and the menu reads the status once
                castPollInFlight = false   // B343: free before the UI's turn, so a first poll's retry goes at once
                runOnUiThread { castApply(castMenu.onPollFailed()) }
            } finally {
                castPollInFlight = false
                com.safeiot.privyhub.streaming.MenuCounters.counts.poll(polled)   // B426: the minute's polls
            }
        }
    }

    private fun castNotice(it: JSONObject): Cast.Notice =
        Cast.Notice(it.optString("kind"), it.optString("text"), it.optString("request").ifEmpty { null },
            it.optBoolean("resume", false), it.optDouble("age_s", 0.0))

    private fun castOnPickup(p: Cast.Pickup) {
        if (castShownPickup == p.request) return
        castShownPickup = p.request
        if (p.kind == "move") {
            // B356: a switch's own move this run of the app did not press for (a restart's first poll): not joined
            if (!Cast.pickupJoins(p, castPressedSwitches)) {
                Log.i(TAG, "cast join dropped: a switch this run did not press for")
                return
            }
            // B352: one join per move (a switch's own move is marked by its answer; a second launch is dropped)
            if (!castJoin.begin(p.request, android.os.SystemClock.uptimeMillis())) {
                Log.i(TAG, "cast join dropped: already joining (dropped=${castJoin.dropped})")
                return
            }
            castMovedTo = null
            castJoinMove = p.request
            // the game moved here: its stream starts on the paused game and resumes when the picture is up
            statusText.text = p.text
            gameSessionTitle = p.title
            launchGameOnCompanion(p.gameId, p.title, castForceOpen = true)
            return
        }
        var left = p.cancelS
        var cancelled = false
        val dialog = AlertDialog.Builder(this)
            .setTitle("PrivyHub")
            .setMessage(Cast.startingLine(p, left))
            .setCancelable(false)
            .setNegativeButton("Cancel") { _, _ ->
                cancelled = true
                statusText.text = "Cancelled"
                castAnswer(p.request, "cancelled")
            }
            .show()
        val tick = object : Runnable {
            override fun run() {
                if (cancelled || !dialog.isShowing) return
                left -= 1
                if (left <= 0) {
                    dialog.dismiss()
                    launchGameOnCompanion(p.gameId, p.title, castRequest = p.request, castForceOpen = true)
                    return
                }
                dialog.setMessage(Cast.startingLine(p, left))
                castHandler.postDelayed(this, 1_000L)
            }
        }
        castHandler.postDelayed(tick, 1_000L)
    }

    private fun castOnNotice(n: Cast.Notice) {
        val key = Cast.noticeKey(n)
        if (castShownNotice == key) return
        castShownNotice = key
        statusText.text = n.text
        // B351: a notice that changes the owner: the bar from the owner word at once (no REFRESH)
        Cast.movedToName(n)?.let { name ->
            castMovedTo = name
            castMovedAtMs = android.os.SystemClock.uptimeMillis() - (n.ageS * 1000.0).toLong()
        }
        if (n.kind == "move_failed") castMovedTo = null
        // B356: the bar from the notice itself, at once (the last status read with the hold / moving word applied)
        if (Cast.redrawOnNotice(castSwitch, n)) castLastStatus?.let { last ->
            castReadOffer(last)
            castRedrawBar(last)
        }
        if (castSwitch && Cast.noticeChangesOwner(n)) castOwnerRead(force = true)
        if (n.resume) {
            AlertDialog.Builder(this)
                .setTitle("PrivyHub")
                .setMessage(n.text)
                .setPositiveButton("RESUME") { _, _ -> openNativeGameStream() }
                .setNegativeButton("OK", null)
                .show()
        } else {
            android.widget.Toast.makeText(this, n.text, android.widget.Toast.LENGTH_LONG).show()
        }
    }

    /**
     * B383 (queue DE): the stream screen closed on this notice and handed it over: the bar is drawn from it now, before
     * the menu's first frame (the stream screen already showed its words, so no second toast, and the poll's read of
     * the same notice shows nothing more). The owner read now and the banner's own read at 350 ms confirm it, and draw
     * the bar again from the hub's word if it disagrees.
     */
    private fun castOnHandedNotice(n: Cast.Notice) {
        castShownNotice = Cast.noticeKey(n)
        statusText.text = n.text
        val bar = Cast.handedBar(castSwitch, n)
        when (bar) {
            Cast.HandedBar.MOVED -> {
                castMovedTo = Cast.movedToName(n)
                castMovedAtMs = android.os.SystemClock.uptimeMillis() - (n.ageS * 1000.0).toLong()
                castLastStatus?.let { last ->
                    castReadOffer(last)
                    castRedrawBar(last)
                }
            }
            Cast.HandedBar.ENDED -> clearGameSessionBanner()
            Cast.HandedBar.NONE -> Unit
        }
        Log.i(TAG, "switch bar from the handed notice: ${bar.name.lowercase()} last_status=${castLastStatus != null}")
        if (castSwitch) castOwnerRead(force = true)
    }

    private fun castAnswer(request: String, answer: String, text: String = "") {
        val host = getCompanionHost()
        if (host.isBlank()) return
        networkExecutor.execute {
            try {
                httpPost("http://$host:$CONTROL_PORT" + Cast.answerPath(request, answer, text))
            } catch (_: Exception) {
                // the handheld then reads "timed out" from the hub's own bound
            }
        }
    }

    private fun castSay(text: String) {
        statusText.text = text
        AlertDialog.Builder(this).setTitle("PrivyHub").setMessage(text).setPositiveButton("OK", null)
            .setOnDismissListener { menuRedrawAfterNotice() }   // B408: the menu drawn again (nothing with menu_redraw=0)
            .show()
    }

    /** The question when another device is playing: take it over, or leave it (nothing ends without the answer). */
    private fun castAskOwnership(o: JSONObject, onTake: () -> Unit, onLeave: () -> Unit) {
        AlertDialog.Builder(this)
            .setTitle("PrivyHub")
            .setMessage(o.optString("text", "The hub is running a game on another device."))
            .setCancelable(false)
            .setPositiveButton(o.optString("take_over", "Take it over")) { _, _ -> onTake() }
            .setNegativeButton(o.optString("leave", "Leave it")) { _, _ -> onLeave() }
            .show()
    }

    /** Resume on a game another device is playing: the same question; taken = moved here. */
    private fun castAskSameTitle(gameId: String, title: String, ownerName: String) {
        val o = JSONObject()
            .put("text", "The hub is running a game on ${ownerName.ifBlank { "another device" }}.")
            .put("take_over", "Move it here")
            .put("leave", "Leave it")
        castAskOwnership(o, onTake = {
            launchGameOnCompanion(gameId, title, castTakeOver = true, castForceOpen = true)
        }, onLeave = {})
    }

    /** B346: every paired device the hub knows, any class: those that can take a game, and why the others cannot
     *  (kept in [castUnable] for the words). Runs on the network executor's thread. */
    private fun castReadAll(host: String): List<Cast.Target> =
        try {
            val json = JSONObject(httpPost("http://$host:$CONTROL_PORT" + Cast.TARGETS_ALL_PATH))
            val arr = json.optJSONArray("targets")
            val un = json.optJSONArray("unable")
            castUnable = (0 until (un?.length() ?: 0)).mapNotNull { i ->
                un?.optJSONObject(i)?.let {
                    Cast.Unable(it.optString("id"), it.optString("name", "a device"), it.optString("class"),
                        it.optString("reason"), it.optString("text"))
                }
            }
            (0 until (arr?.length() ?: 0)).mapNotNull { i ->
                arr?.optJSONObject(i)?.let {
                    com.safeiot.privyhub.streaming.ClassNames.target(classNamesOn,   // B425 (off: as sent)
                        Cast.Target(it.optString("id"), it.optString("name", "a device"), it.optString("class")))
                }
            }.filter { it.id.isNotEmpty() }
        } catch (_: Exception) {
            castUnable = emptyList()
            emptyList()
        }

    /** B346: Switch here — one press, no question: the hub pauses and keeps the game, ends the other device's stream,
     *  and this device joins the kept game (the move's own path: its stream resumes it when the picture is up). */
    /** B359: a tap on the bar (the picture, its label, the title): Switch here, "It's moving to <name>", or open. */
    private fun castTapBar() {
        when (Cast.tapAction(castSwitch, castInflight, castOwnedHere, castMovingAwayTo)) {
            Cast.Tap.MOVING_AWAY -> {
                Log.i(TAG, "switch tap while moving away: words only")
                castSay(Cast.movingAwayWords(castMovingAwayTo))
            }
            Cast.Tap.SWITCH_HERE -> castSwitchHere()
            Cast.Tap.OPEN ->
                // B407: after a failed resume (the code, the game still on the hub) the tap is Try again's start
                if (com.safeiot.privyhub.streaming.OfferFresh.tapIsTryAgain(offerFreshOn,
                        com.safeiot.privyhub.streaming.ResumeWatch.codesInARow, gameSessionActive)) {
                    Log.i(TAG, "card tap after the code: Try again's start")
                    openNativeGameStream(afterCode = true)
                } else {
                    openNativeGameStream()
                }
        }
    }

    private fun castSwitchHere() {
        val host = getCompanionHost()
        if (host.isBlank()) return
        // B359: this device's own game is going away: never pressed (the hub would answer "moving")
        val away = castMovingAwayTo
        if (Cast.tapAction(castSwitch, castInflight, castOwnedHere, away) == Cast.Tap.MOVING_AWAY) {
            castSay(Cast.movingAwayWords(away))
            return
        }
        // B352: one press, one join: a press while one switch is out (or its join still starting) is dropped
        if (!castJoin.press(android.os.SystemClock.uptimeMillis())) {
            Log.i(TAG, "switch press dropped: one is already out (dropped=${castJoin.dropped})")
            return
        }
        val fallbackTitle = gameSessionTitle ?: "the game"
        statusText.text = "Switching $fallbackTitle here…"
        // B354: the app's own time marks (the hub's access log stamps a call's end only)
        val pressMs = android.os.SystemClock.elapsedRealtime()
        Log.i(TAG, "switch mark press")
        networkExecutor.execute {
            try {
                val callMs = android.os.SystemClock.elapsedRealtime()
                Log.i(TAG, "switch mark call_sent ms_since_press=${callMs - pressMs}")
                val json = JSONObject(httpPost("http://$host:$CONTROL_PORT" + Cast.SWITCH_PATH))
                val answerMs = android.os.SystemClock.elapsedRealtime()
                Log.i(TAG, "switch mark answer ms_since_press=${answerMs - pressMs} call_ms=${answerMs - callMs} " +
                    "ok=${json.optBoolean("ok", false)}")
                runOnUiThread {
                    Log.i(TAG, "switch mark ui ms_since_press=${android.os.SystemClock.elapsedRealtime() - pressMs}")
                    castJoin.answered()
                    if (json.optBoolean("ok", false)) {
                        val t = json.optString("title", fallbackTitle)
                        val move = json.optString("move", json.optString("switch", ""))
                        // B352, the cause: the hub opens this switch's move already picked up, so the next poll hands
                        // it back as a "move" pickup; it is this device's own, never a second join
                        if (move.isNotEmpty()) castShownPickup = move
                        if (move.isNotEmpty()) {          // B356: this run pressed for it
                            castPressedSwitches.add(move)
                            while (castPressedSwitches.size > 16) castPressedSwitches.remove(castPressedSwitches.first())
                        }
                        if (!castJoin.begin(move, android.os.SystemClock.uptimeMillis())) {
                            Log.i(TAG, "switch join dropped: already joining (dropped=${castJoin.dropped})")
                            return@runOnUiThread
                        }
                        castMovedTo = null
                        castJoinMove = move.ifEmpty { null }
                        gameSessionTitle = t
                        // B357: the hub's answer carries the join (one_call): the stream opens from it, no second call
                        val joinAnswer = json.optJSONObject("join")
                        if (Cast.usesJoinInAnswer(castOneCall, joinAnswer != null)) {
                            Log.i(TAG, "switch mark join_in_answer ms_since_press=${android.os.SystemClock.elapsedRealtime() - pressMs}")
                        }
                        launchGameOnCompanion(json.optString("game_id", castLiveGameId), t, castForceOpen = true,
                            castJoinAnswer = if (Cast.usesJoinInAnswer(castOneCall, joinAnswer != null)) joinAnswer else null)
                    } else {
                        val refused = json.optString("refused")
                        Log.i(TAG, "switch refused reason=$refused")
                        // B359: with the in-flight hub a refusal never opens a stream (the proof's 1.3-s stream screen)
                        when (Cast.onSwitchRefused(castInflight, refused)) {
                            // B351: the bar was stale — the game is already this device's: open it
                            Cast.Refusal.OPEN_STREAM -> openNativeGameStream(ownerChecked = true)
                            // B351: the game ended meanwhile (B359: or is here after all): the bar from the hub's word
                            Cast.Refusal.REDRAW -> {
                                if (refused == "no_game") {
                                    castSay(json.optString("text", "There's no game running to switch here."))
                                }
                                refreshGameSessionBanner()
                            }
                            Cast.Refusal.SAY -> castSay(json.optString("text", "The game couldn't be switched here."))
                        }
                    }
                }
            } catch (_: Exception) {
                runOnUiThread {
                    castJoin.answered()
                    castSay("The hub didn't answer. Try again.")
                }
            }
        }
    }

    /** B351: the owner word read now (every second tick of the listener, or at once on a notice that changes it); the
     *  bar redrawn only when it changed. Runs the read on the network executor (one in flight). */
    private fun castOwnerRead(force: Boolean = false) {
        val now = android.os.SystemClock.uptimeMillis()
        if (castOwnerReadInFlight) return
        if (!force && !Cast.ownerReadDue(castSwitch, castMenu.running, now - castOwnerReadAtMs, castInflight)) return
        val host = getCompanionHost()
        if (host.isBlank()) return
        castOwnerReadInFlight = true
        castOwnerReadAtMs = now
        pollExecutor.execute {   // B426: its own thread (tap_lane=0: networkExecutor, as before)
            try {
                val before = castOwnerKey
                val json = JSONObject(httpGet("http://$host:$CONTROL_PORT" + "/plugins/games/status"))
                castReadOffer(json)
                // B356: also when another read already took the new word but nothing drew it (the late bar's cause)
                if (castOwnerKey != before || (castSwitch && castOwnerKey != castBarKey)) runOnUiThread { castRedrawBar(json) }
            } catch (_: Exception) {
                // the next read (the listener's own misses say when the hub is gone)
            } finally {
                castOwnerReadInFlight = false
            }
        }
    }

    /** B351: the bar from a status read (as the banner's own read draws it; no retries). */
    private fun castRedrawBar(json: JSONObject) {
        if (json.optBoolean("active", false)) {
            val title = json.optJSONObject("game")?.optString("title", "Game") ?: "Game"
            showGameSessionBanner(title, json.optBoolean("paused", false), discs = readDiscState(json))
        } else {
            clearGameSessionBanner()
        }
    }

    /** B351: every way into the stream with the switch: the owner read again, then open, ask Switch here, or clear. */
    private fun castEnterAfterRead(open: () -> Unit) {
        val host = getCompanionHost()
        if (host.isBlank()) {
            open()
            return
        }
        networkExecutor.execute {
            val json = try {
                JSONObject(httpGet("http://$host:$CONTROL_PORT" + "/plugins/games/status"))
            } catch (_: Exception) {
                null
            }
            if (json != null) castReadOffer(json)
            runOnUiThread {
                if (json == null) {
                    open()   // unread: today's path (a refused stream screen closes itself with the words)
                    return@runOnUiThread
                }
                val word = Cast.ownerWord(json.optBoolean("active", false), json.optBoolean("paused", false),
                    castOwnedHere, castOwnerName, castLiveGameId)
                when (Cast.entryAfterRead(castSwitch, word)) {
                    Cast.Entry.OPEN -> open()
                    Cast.Entry.SWITCH_HERE -> {
                        castRedrawBar(json)
                        AlertDialog.Builder(this)
                            .setTitle("PrivyHub")
                            .setMessage(Cast.refusedWords(null, castOwnerName))
                            .setPositiveButton(Cast.SWITCH_HERE) { _, _ -> castSwitchHere() }
                            .setNegativeButton("Cancel", null)
                            .show()
                    }
                    Cast.Entry.GONE -> {
                        castRedrawBar(json)
                        statusText.text = "The game has ended."
                    }
                }
            }
        }
    }

    /** Runs on the network executor's thread. */
    private fun castReadTargets(host: String, cls: String?): List<Cast.Target> =
        try {
            val arr = JSONObject(httpPost("http://$host:$CONTROL_PORT" + Cast.targetsPath(cls)))
                .optJSONArray("targets")
            (0 until (arr?.length() ?: 0)).mapNotNull { i ->
                arr?.optJSONObject(i)?.let {
                    com.safeiot.privyhub.streaming.ClassNames.target(classNamesOn,   // B425 (off: as sent)
                        Cast.Target(it.optString("id"), it.optString("name", "a device"), it.optString("class")))
                }
            }.filter { it.id.isNotEmpty() }
        } catch (_: Exception) {
            emptyList()
        }

    private fun castWithTargets(cls: String?, then: (List<Cast.Target>) -> Unit) {
        val host = getCompanionHost()
        if (host.isBlank() || cls == null) {
            then(emptyList())
            return
        }
        networkExecutor.execute {
            val targets = castReadTargets(host, cls)
            runOnUiThread { then(targets) }
        }
    }

    /** One target: at once; more: a short list by the names their users gave them. */
    private fun castChooseThen(targets: List<Cast.Target>, then: (Cast.Target) -> Unit) {
        if (targets.size == 1) {
            then(targets[0])
            return
        }
        AlertDialog.Builder(this)
            .setTitle("Choose a device")
            .setItems(targets.map { it.name }.toTypedArray()) { _, i -> then(targets[i]) }
            .setNegativeButton("Cancel", null)
            .show()
    }

    /** Play on TV: the request, the question if the hub asks it, then the TV's answer in words. */
    private fun castSend(gameId: String, title: String, target: Cast.Target, takeOver: Boolean) {
        val host = getCompanionHost()
        if (host.isBlank()) return
        statusText.text = "Sending $title to ${target.name}…"
        networkExecutor.execute {
            try {
                val json = JSONObject(httpPost("http://$host:$CONTROL_PORT" + Cast.requestPath(gameId, target.id, takeOver)))
                val own = json.optJSONObject("ownership")
                if (own != null) {
                    runOnUiThread { castAskOwnership(own, onTake = { castSend(gameId, title, target, true) }, onLeave = {}) }
                    return@execute
                }
                if (!json.optBoolean("ok", false)) {
                    runOnUiThread { castSay(json.optString("text", "It couldn't be sent to ${target.name}.")) }
                    return@execute
                }
                castFollow(host, json.optString("request"), target, json.optString("text"))
            } catch (_: Exception) {
                runOnUiThread { castSay("The hub didn't answer. Try again.") }
            }
        }
    }

    /** The handheld's wait for the TV's answer: one read a second on its own thread, the words in a window. */
    private fun castFollow(host: String, request: String, target: Cast.Target, firstText: String) {
        var dialog: AlertDialog? = null
        runOnUiThread {
            dialog = AlertDialog.Builder(this)
                .setTitle(Cast.PLAY_ON_TV)
                .setMessage(Cast.resultWords("pending", firstText, target.name))
                .setPositiveButton("OK", null)
                .show()
        }
        kotlin.concurrent.thread(isDaemon = true, name = "PrivyHub-Cast-Result") {
            val t0 = android.os.SystemClock.elapsedRealtime()
            var words = Cast.resultWords("timed_out", null, target.name)
            while (android.os.SystemClock.elapsedRealtime() - t0 < Cast.RESULT_WAIT_MS) {
                try {
                    Thread.sleep(Cast.RESULT_POLL_MS)
                    val r = JSONObject(httpPost("http://$host:$CONTROL_PORT" + Cast.resultPath(request)))
                    val state = r.optString("state", "pending")
                    val now = Cast.resultWords(state, r.optString("text"), target.name)
                    runOnUiThread { dialog?.takeIf { it.isShowing }?.setMessage(now); statusText.text = now }
                    if (r.optBoolean("done", false) || Cast.isFinal(state)) {
                        words = now
                        break
                    }
                } catch (_: InterruptedException) {
                    return@thread
                } catch (_: Exception) {
                    // the next second's read
                }
            }
            runOnUiThread { dialog?.takeIf { it.isShowing }?.setMessage(words); statusText.text = words }
        }
    }

    /** Move: the hub pauses and keeps the game, this device's stream is over, the other device picks it up. */
    private fun castMove(target: Cast.Target) {
        val host = getCompanionHost()
        if (host.isBlank()) return
        statusText.text = "Moving to ${target.name}…"
        networkExecutor.execute {
            try {
                val json = JSONObject(httpPost("http://$host:$CONTROL_PORT" + Cast.movePath(target.id)))
                val text = json.optString("text", "")
                runOnUiThread {
                    if (json.optBoolean("ok", false)) {
                        castShownNotice = "moved|${json.optString("move")}|$text"
                        castMovedTo = target.name                                  // B351: the bar holds "Playing on"
                        castMovedAtMs = android.os.SystemClock.uptimeMillis()
                        clearGameSessionBanner()
                        statusText.text = text
                        android.widget.Toast.makeText(this, text, android.widget.Toast.LENGTH_LONG).show()
                    } else {
                        castSay(text.ifBlank { "It couldn't be moved. The game is still here." })
                    }
                }
            } catch (_: Exception) {
                runOnUiThread { castSay("The hub didn't answer. The game is still here.") }
            }
        }
    }

    override fun onPause() {
        castApply(castMenu.onPause())   // B333/B340: the listener stops with the menu
        overlayInFront = false   // B342: no retry while the menu is not in front
        overlayRetryHandler.removeCallbacks(overlayRetryTick)
        com.safeiot.privyhub.streaming.OverlayNetWatch.listener = null
        if (!com.safeiot.privyhub.streaming.OverlayRuntime.active) com.safeiot.privyhub.streaming.OverlayNetWatch.stop()
        super.onPause()
    }


    override fun onStop() {

        /*
         * Save VOD progress before local playback is released.
         * The companion source is intentionally left alone.
         */
        releasePlayer()

        super.onStop()
    }


    override fun onDestroy() {

        stopPlaybackUiTicker()

        releaseGamePausedFrameBitmap()

        networkExecutor.shutdownNow()
        gameArtworkExecutor.shutdownNow()

        super.onDestroy()
    }
}
