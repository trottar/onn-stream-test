package com.safeiot.privyhub.streaming

import android.util.Log
import android.app.Activity
import com.safeiot.privyhub.identity.PrivyHubIdentity
import android.content.pm.ActivityInfo
import android.graphics.Bitmap
import android.graphics.Color
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.Gravity
import android.view.KeyEvent
import android.view.MotionEvent
import android.view.PointerIcon
import android.view.PixelCopy
import android.view.Surface
import android.view.SurfaceHolder
import android.view.SurfaceView
import android.view.View
import android.view.WindowManager
import android.widget.FrameLayout
import android.widget.TextView
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder
import kotlin.concurrent.thread

open class NativeStreamActivity :
    Activity(),
    SurfaceHolder.Callback {

    companion object {
        /** B330: the return's watch stays up until the picture has run this long with no gap of RESUME_GAP_MS. */
        const val RESUME_RUN_MS = 5_000L
        const val RESUME_GAP_MS = 1_000L
        const val EXTRA_COMPANION_HOST =
            "privyhub_companion_host"

        const val EXTRA_GAME_TITLE =
            "privyhub_game_title"

        // D-BASE-P1: diagnostic knob for the stale-presentation threshold.
        // Absent — which is every product launch — the decoder keeps its
        // 60 ms default and behaves exactly as before.
        const val EXTRA_STALE_OUTPUT_MS =
            "privyhub.stale_output_ms"

        // B323 (queue CR): the start was asked by RESUME on the "Could not bring the game back" message
        const val EXTRA_AFTER_CODE =
            "privyhub.after_code"

        // B333: the menu set this only when the hub has casts (absent: no watch, today's stream)
        // B346: the hub has the switch: the cast watch reads every second (absent: today's 2 s)
        const val EXTRA_CAST_SWITCH =
            "privyhub.cast_switch"
        const val EXTRA_CAST_WATCH =
            "privyhub.cast_watch"
        // B352: the join's move id (a switch or a move to this device): a stream that cannot start tells the hub
        const val EXTRA_CAST_MOVE =
            "privyhub.cast_move"

        fun pausedFrameFileName(
            gameTitle: String
        ): String {

            val token =
                Integer.toHexString(
                    gameTitle
                        .trim()
                        .hashCode()
                )

            return "privyhub_game_paused_$token.jpg"
        }

        private const val CONTROL_PORT = 8765
        private const val VIDEO_PORT = 48100
        private const val AUDIO_PORT = 48101
        private const val INPUT_PORT = 48102
        private const val VIDEO_WIDTH = 1280
        private const val VIDEO_HEIGHT = 720
        private const val VIDEO_FPS = 60
        private const val EXPECTED_HOST_ALPHA = "0.7"
        private const val CLIENT_PROFILER_VERSION = "0.12.3"

        // PRIVYHUB_B1_CLIENT_HEALTH_V1
        private const val CLIENT_HEALTH_INTERVAL_MS =
            2_000L
        private const val CLIENT_HEALTH_INTERVAL_NS =
            CLIENT_HEALTH_INTERVAL_MS *
                1_000_000L

        // PRIVYHUB_D_BASE_R2_STALL_VISIBILITY
        private const val HEARTBEAT_INTERVAL_MS =
            2_000L
        private const val HEARTBEAT_INTERVAL_NS =
            HEARTBEAT_INTERVAL_MS *
                1_000_000L

        // PRIVYHUB_D_BASE_P2_AUDIO_TICK_SERIES
        // 400 ticks at the existing 500 ms cadence = 200 s, which covers
        // the probe's 120 s sessions with headroom. Diagnostic only.
        private const val AUDIO_TICK_SERIES_CAPACITY =
            400

        // PRIVYHUB_D_BASE_R3_LINK_DROP_RECOVERY
        // The design note's constants; do not tune them here.
        private const val DESYNC_MS =
            1_000L
        private const val RECOVERY_CLEAN_TICKS =
            3

        private const val STABILIZATION_CLEAN_TICKS =
            6
        private const val STABILIZATION_TIMEOUT_MS =
            15_000L
        // B54: the relaunch's answer (the host's budget is 15 s; its steps are bounded)
        private const val RELAUNCH_READ_TIMEOUT_MS =
            30_000
        private const val STABILIZATION_MIN_FPS =
            45.0
        private const val STABILIZATION_MAX_OUTPUT_GAP_MS =
            120L
        private const val STABILIZATION_MAX_RX_DECODE_MS =
            150L
    }

    private lateinit var surfaceView: SurfaceView
    private lateinit var statusView: TextView
    private lateinit var stabilizationOverlay: TextView

    private val GATE_BOUND_MS = 45_000L

    private val uiHandler =
        Handler(
            Looper.getMainLooper()
        )

    @Volatile
    private var decoder:
        AvcLowLatencyDecoder? =
        null

    private var receiver:
        RtpH264Receiver? =
        null

    private var audioReceiver:
        NativeAudioReceiver? =
        null

    private var controllerSender:
        NativeControllerSender? =
        null

    @Volatile
    private var sessionStarted =
        false

    @Volatile
    private var stopping =
        false

    @Volatile
    private var streamState =
        "Preparing receiver..."

    @Volatile
    private var captureDescription =
        "Capture target: waiting..."

    @Volatile
    private var hostAlphaVersion =
        "unknown"

    @Volatile
    private var hostGopFrames =
        0

    @Volatile
    private var hostVideoBitrateKbps =
        0

    @Volatile
    private var hostFecEnabled =
        false

    @Volatile
    private var hostFecGroupSize =
        0

    @Volatile
    private var hostMetadataComplete =
        false

    @Volatile
    private var hostMetadataError =
        ""

    @Volatile
    private var hostCaptureBackend =
        "unknown"

    @Volatile
    private var hostAudioState =
        "Audio host: waiting"

    @Volatile
    private var hostInputState =
        "Controller host: waiting"

    private var lastMetricAtNs =
        0L

    private var lastRtpBytes =
        0L

    private var lastRtpFrames =
        0L

    private var recentVideoMbps =
        0.0

    private var recentVideoFps =
        0.0

    private var lastClientHealthPostAtNs =
        0L

    private var clientHealthSequence =
        0L

    // D-BASE-P2: one row per 500 ms tick, so the audio underrun burst can be
    // located in time instead of inferred from a session total.
    private val audioTickSeries =
        ArrayList<LongArray>(
            AUDIO_TICK_SERIES_CAPACITY
        )

    private var audioTickLastUnderruns = 0L

    private var audioTickLastStarvation = 0L

    private var audioTickLastConcealed = 0L

    // D-BASE-R3: the client's own desync detector and its recovery pass
    // through the same stabilization gate.
    @Volatile
    private var recoveryActive =
        false

    private var desyncPostedForEpisode =
        false

    private var lastRtpPacketsSeen =
        0L

    private var lastRtpAdvanceAtNs =
        0L

    // D-BASE-R2: host-side trace of a terminal stall.
    private var lastHeartbeatPostAtNs =
        0L

    private var heartbeatSequence =
        0L

    // D-BASE-P8, diagnostic: the companion may slow the heartbeat for one
    // session (PRIVYHUB_HEARTBEAT_MS, 1,000-10,000 ms); default unchanged.
    @Volatile
    private var heartbeatIntervalMs =
        HEARTBEAT_INTERVAL_MS

    @Volatile
    private var heartbeatPostInFlight =
        false

    @Volatile
    private var clientHealthPostInFlight =
        false

    @Volatile
    private var clientHealthControlRoundTripMs:
        Long? =
        null

    @Volatile
    // D-BASE-T1 piece 1. Created per session; every read is best-effort
    // and none of it is on the decode, audio or transport path.
    private var thermalSampler: ThermalSampler? =
        null

    private var sessionStartedAtNs =
        0L

    // B288: the overlay built into the app, only with debug.privyhub.overlay_in_app=1 (false = today)
    // B303: the property, when set, else the stored setting "Use PrivyHub's own connection"
    private val overlayDecided: OverlayInApp.ModeChoice by lazy { OverlayInApp.decideFor(this) }
    private val overlayInApp: Boolean by lazy { overlayDecided.mode != 0 }
    @Volatile
    private var overlayChoice: OverlayInApp.Choice? = null
    private var overlayChoosing = false

    // B297: the stream screen's bound on finding its path (the sign-in's own 5 minutes are the user's, not counted)
    private var gateGaveUp = false
    private var overlayConnAtStart: String? = null
    // B421: the connection in use at the stream's start, in the health beat's and a movie's words (ConnWord)
    private var overlayConnSaid: ConnWord.Said? = null
    private var netChangesAtStart = 0   // B329
    private val gateBound: Runnable = object : Runnable {
        override fun run() {
            if (!overlayChoosing || isFinishing || isDestroyed) return
            if (OverlayGate.signInShowing) { uiHandler.postDelayed(this, 5_000L); return }
            gateGaveUp = true
            overlayChoosing = false
            val code = StreamStartCode.GATE_TIMEOUT
            Log.w(OverlayRuntime.TAG, "stream start failed code=$code")
            OverlayRuntime.lastFailure = code
            statusView.text = "Stream not started. Code: $code"
        }
    }

    @Volatile
    private var cachedSessionReport:
        String? =
        null

    // PrivyHub A3 patch 11v2: capture the final rendered gameplay frame.
    @Volatile
    private var pausedFrameCaptureStatus =
        "not_requested"

    @Volatile
    private var pausedFrameBytes =
        0L

    @Volatile
    private var pausedFrameWidth =
        0

    @Volatile
    private var pausedFrameHeight =
        0

    @Volatile
    private var backExitInProgress =
        false

    @Volatile
    private var gameplayReleased =
        false

    @Volatile
    private var stabilizationFailed =
        false

    @Volatile
    private var releaseRequestInFlight =
        false

    @Volatile
    private var stabilizationPhase =
        "Launching"

    private var stabilizationStartedAtNs =
        0L

    private var stabilizationBaselineSet =
        false

    private var stabilizationCleanTicks =
        0

    private var stabilizationLastRendered =
        0L

    private var stabilizationLastDropped =
        0L

    private var stabilizationLastOverflow =
        0L

    private val metricsTick =
        object : Runnable {
            override fun run() {
                updateMetrics()
                // B14: the link notice from the client's own link reading (null = today)
                linkNotice?.let { tickLinkNotice(it) }
                // B32: the re-attached decoder's first frame closes the held row (null = today)
                surfaceHold?.stallAgeMs(System.nanoTime() / 1_000_000L, decoder?.renderedFrameCount() ?: 0L)
                tickPlayWatch()   // B330
                uiHandler.postDelayed(
                    this,
                    500
                )
            }
        }

    override fun onCreate(
        savedInstanceState: Bundle?
    ) {
        super.onCreate(
            savedInstanceState
        )

        // B420: the configuration a pad's change is measured against (PadKeepsSurface)
        padConfig = android.content.res.Configuration(resources.configuration)

        requestedOrientation =
            streamOrientation

        window.addFlags(
            WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON
        )

        @Suppress("DEPRECATION")
        window.decorView.systemUiVisibility =
            View.SYSTEM_UI_FLAG_FULLSCREEN or
                View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or
                View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY

        val root =
            FrameLayout(
                this
            ).apply {
                setBackgroundColor(
                    Color.BLACK
                )
            }

        surfaceView =
            SurfaceView(
                this
            )

        root.addView(
            surfaceView,
            FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.MATCH_PARENT
            )
        )

        statusView =
            TextView(
                this
            ).apply {
                setTextColor(
                    Color.WHITE
                )
                setBackgroundColor(
                    0x99000000.toInt()
                )
                textSize = 14f
                setPadding(
                    18,
                    10,
                    18,
                    10
                )
                text =
                    "PrivyHub Native Video Alpha\nPreparing receiver..."
            }

        // two_player_clean_presentation_poc_v0.1.1
        statusView.visibility =
            View.GONE

        val statusLayout =
            FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.WRAP_CONTENT,
                FrameLayout.LayoutParams.WRAP_CONTENT
            ).apply {
                gravity =
                    Gravity.TOP or
                        Gravity.START
            }

        root.addView(
            statusView,
            statusLayout
        )

        stabilizationOverlay =
            TextView(
                this
            ).apply {
                setTextColor(
                    Color.WHITE
                )
                setBackgroundColor(
                    Color.BLACK
                )
                textSize = 18f
                gravity =
                    Gravity.CENTER
                setPadding(
                    48,
                    32,
                    48,
                    32
                )
                text =
                    "Stabilizing game…\nPreparing smooth playback"
                visibility =
                    View.VISIBLE
            }

        root.addView(
            stabilizationOverlay,
            FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.MATCH_PARENT
            )
        )
        // B446 (queue DQ): the between-screen's words in Inter with the small icon mark above them, on the same view
        // (it goes when the overlay goes, at the same points; no call, wait or word changed; 0: as before)
        LookAndroid.stageMark(stabilizationOverlay)

        // B14: the link notice's line, bottom-left over the picture (null = today: no view)
        if (linkNotice != null) {
            val notice = TextView(this).apply {
                setTextColor(Color.WHITE)
                setBackgroundColor(0xCC000000.toInt())
                textSize = 15f
                setPadding(20, 12, 20, 12)
                visibility = View.GONE
            }
            noticeView = notice
            root.addView(notice, FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.WRAP_CONTENT, FrameLayout.LayoutParams.WRAP_CONTENT
            ).apply { gravity = Gravity.BOTTOM or Gravity.START; setMargins(24, 24, 24, 24) })
        }

        // B41: the prompt line and the badge above it, bottom-centre over the picture (null = today: no views)
        if (playerPrompt != null) {
            fun line(size: Float) = TextView(this).apply {
                setTextColor(Color.WHITE)
                setBackgroundColor(0xCC000000.toInt())
                textSize = size
                setPadding(24, 12, 24, 12)
                visibility = View.GONE
            }
            promptView = line(18f).also { v ->
                root.addView(v, FrameLayout.LayoutParams(
                    FrameLayout.LayoutParams.WRAP_CONTENT, FrameLayout.LayoutParams.WRAP_CONTENT
                ).apply { gravity = Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL; setMargins(24, 24, 24, 48) })
            }
            promptBadgeView = line(22f).also { v ->
                root.addView(v, FrameLayout.LayoutParams(
                    FrameLayout.LayoutParams.WRAP_CONTENT, FrameLayout.LayoutParams.WRAP_CONTENT
                ).apply { gravity = Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL; setMargins(24, 24, 24, 130) })
            }
            // B67: the N64 layout card (shown once per onn at the first N64 start)
            // B72 (a): at the top, the overlay's text pushed under it while it shows (n64_card_top=0: B67's centre)
            val cardTop = N64LayoutCard.topFromSystem()
            n64CardTop = cardTop
            n64CardView = line(20f).also { v ->
                v.setPadding(36, 24, 36, 24)
                root.addView(v, FrameLayout.LayoutParams(
                    FrameLayout.LayoutParams.WRAP_CONTENT, FrameLayout.LayoutParams.WRAP_CONTENT
                ).apply { gravity = N64LayoutCard.gravity(cardTop); setMargins(48, 48, 48, 48) })
                if (cardTop) {
                    v.addOnLayoutChangeListener { card, _, _, _, _, _, _, _, _ ->
                        val o = stabilizationOverlay
                        val want = if (card.visibility == View.VISIBLE) {
                            N64LayoutCard.overlayTopPadding(card.bottom)
                        } else {
                            N64LayoutCard.OVERLAY_BASE_TOP_PX
                        }
                        if (o.paddingTop != want) {
                            o.setPadding(o.paddingLeft, want, o.paddingRight, o.paddingBottom)
                        }
                    }
                }
            }
        }

        setContentView(
            wrapStreamLayer(root)
        )

        // B70: every view's pointer icon the null icon (guard on only)
        pointerRoot = root
        pointerGuard.onAttach(pointerHost)

        surfaceView.holder.addCallback(
            this
        )

        // B15: the guard's pending kept beyond this object (a private file), and this instance's place in its process
        // (null = today)
        restartGuard?.attach(FilePendingStore(File(noBackupFilesDir, RestartGuard.STORE_FILE)),
            RestartGuardProcess.nextInstance(), RestartGuardProcess.mark)

        // B32: input-device events for the surface_lost rows (null = today: no listener)
        surfaceHold?.let { registerHoldDeviceListener() }

        uiHandler.post(
            metricsTick
        )
        // B41: the prompt's tick (null = today: none)
        if (playerPrompt != null) uiHandler.post(promptTick)
    }

    override fun surfaceCreated(
        holder: SurfaceHolder
    ) {
        if (
            Build.VERSION.SDK_INT >=
            Build.VERSION_CODES.R
        ) {
            try {
                holder.surface.setFrameRate(
                    VIDEO_FPS.toFloat(),
                    Surface.FRAME_RATE_COMPATIBILITY_FIXED_SOURCE
                )
            } catch (_: Exception) {
            }
        }

        // B32: within the hold's bound the same session continues on the new surface (null = today)
        if (surfaceHold?.let { endSurfaceHold(it, holder.surface) } == true) return

        startSession(
            holder.surface
        )
    }

    override fun surfaceChanged(
        holder: SurfaceHolder,
        format: Int,
        width: Int,
        height: Int
    ) {
    }

    override fun surfaceDestroyed(
        holder: SurfaceHolder
    ) {
        if (
            Build.VERSION.SDK_INT >=
            Build.VERSION_CODES.R
        ) {
            try {
                holder.surface.setFrameRate(
                    0f,
                    Surface.FRAME_RATE_COMPATIBILITY_DEFAULT
                )
            } catch (_: Exception) {
            }
        }

        // B323: a start still waiting for the old stream's end is dropped with its surface
        cancelCleanStart()

        // B32: a brief loss of the screen keeps the session (null = today)
        if (sessionStarted && !isFinishing && surfaceHold?.let { beginSurfaceHold(it) } == true) return

        if (sessionStarted) {
            cacheSessionReport()
        }

        // B378: a close on a notice stops the pipeline off the main thread (the bye's wait goes with it)
        val stopOffMain = Cast.stopOffMainThread(noticeCloseOn, isFinishing, castClosingOnNotice)

        // B18: a finishing activity tells the host its session is ending, before the sender stops (null = today)
        if (isFinishing && !stopOffMain) {
            stallMonitor?.let { m ->
                m.requestBye()
                val until = System.nanoTime() + 60_000_000L
                while (m.byesSent == 0L && System.nanoTime() < until) {
                    Thread.sleep(5L)
                }
            }
        }

        // B11: the guard keeps the cached report and the cause for the next start (null = today)
        if (sessionStarted) {
            restartGuard?.onSurfaceLost(
                cachedSessionReport,
                decoder?.lastOutputAgeMs() ?: -1L,
                if (lastRtpAdvanceAtNs > 0L) (System.nanoTime() - lastRtpAdvanceAtNs) / 1_000_000L else -1L,
                recoveryActive
            )
        }

        if (stopOffMain) stopLocalPipelineOffMain() else stopLocalPipeline()
        sessionStarted = false
    }

    /** B378: the local stop has not finished yet (its thread marks the teardown gate's local end itself). */
    @Volatile private var pipelineStopOffMain = false

    /**
     * B378 (queue DD): the close on a notice. On the main thread, only what must be: the Wi-Fi lock, and the video
     * receiver (stopped first, so no parameter set builds a decoder on the surface that is going; its socket's close
     * ends its worker at once). The bye's wait (60 ms at most), the pad sender, the audio and the decoder's release (the
     * codec's stop on its worker, a join of up to 1 s) go to a thread, so the menu's bar redraw on the same main thread
     * is not held behind them. A new stream's start still waits for them: the teardown gate's local end is marked only
     * when the thread is done, and every codec is counted until released (B323).
     */
    private fun stopLocalPipelineOffMain() {
        streamWifiLock?.release()
        receiver?.stop()
        receiver = null
        val c = controllerSender; controllerSender = null
        val a = audioReceiver; audioReceiver = null
        val d = decoder; decoder = null
        d?.let { noteDecoderClosed(it) }   // B321: its counts (read before its close; the last few frames may be missing)
        val m = stallMonitor
        m?.requestBye()
        StreamTeardown.begin(teardownToken)   // B323: before the thread can mark its end
        pipelineStopOffMain = true
        thread(start = true, isDaemon = true, name = "PrivyHub-Stop-Off-Main") {
            try {
                if (m != null) {
                    val until = System.nanoTime() + 60_000_000L
                    while (m.byesSent == 0L && System.nanoTime() < until) Thread.sleep(5L)
                }
                try { c?.stop() } catch (_: Exception) { }
                try { a?.stop() } catch (_: Exception) { }
                try { d?.close() } catch (_: Exception) { }
            } finally {
                pipelineStopOffMain = false
                StreamTeardown.localDone(teardownToken)
            }
        }
    }

    // B5: the lock follows the foreground (low-latency mode works only there); null = today.
    override fun onPause() {
        super.onPause()
        streamWifiLock?.release()
        // B11: when the activity last paused, for a self-restart's cause (null = today)
        restartGuard?.notePause()
        // B307: away again: the next return arms the watch afresh
        disarmResumeWatch()
        // B32: the pause for the rows; no input reaches a paused activity, so nothing stays held (null = today)
        surfaceHold?.let { it.onPause(); controllerSender?.neutralize() }
    }

    // B333: "Moved to …" / "… started another game": a notice newer than this screen closes it with those words.
    // One read every 2 s on its own thread while this screen is in front; only with EXTRA_CAST_WATCH (absent: none).
    private val castWatchOn: Boolean by lazy { intent.getBooleanExtra(EXTRA_CAST_WATCH, false) }
    private val castWatchMs: Long by lazy { Cast.streamWatchMs(intent.getBooleanExtra(EXTRA_CAST_SWITCH, false)) }
    private val castOpenedAt = android.os.SystemClock.elapsedRealtime()
    @Volatile private var castWatchBusy = false
    private val castWatchTick = object : Runnable {
        override fun run() {
            if (isFinishing) return
            uiHandler.postDelayed(this, castWatchMs)
            castWatchRead()
        }
    }

    // B365 (queue DA→DB): on a switch-capable hub, this screen's picture going quiet is read at once — the cast status
    // asked within about 0.35 s of the packets stopping (a warm switch holds them before the 1-s watch reads the
    // notice), so the screen closes on "Moved to …" before the 1-s "Reconnecting…" (the 12-05 proof: 1.85-2.12 s once)
    private val castQuietOn: Boolean by lazy {
        castWatchOn && intent.getBooleanExtra(EXTRA_CAST_SWITCH, false) && Cast.quietReadFromSystem()
    }
    private var castQuietRead = false
    private val castQuietTick = object : Runnable {
        override fun run() {
            if (isFinishing) return
            uiHandler.postDelayed(this, Cast.QUIET_CHECK_MS)
            val age = decoder?.lastOutputAgeMs() ?: -1L
            if (Cast.quietReadDue(castQuietOn, age, castQuietRead) && castWatchRead()) {
                castQuietRead = true          // one read per quiet spell; a read already in flight: the next check
                Log.i(OverlayRuntime.TAG, "switch quiet read age_ms=$age")
            } else if (age in 0 until Cast.QUIET_READ_MS) {
                castQuietRead = false          // the picture back: the next quiet spell is read again
            }
        }
    }

    /** B375 (queue DC): a notice that closes this screen was read: no link recovery, no desync, no "Reconnecting…". */
    @Volatile private var castClosingOnNotice = false

    /** B378 (queue DD): `debug.privyhub.notice_close=0` = the close on a notice as before (read once). */
    private val noticeCloseOn: Boolean by lazy { Cast.noticeCloseFromSystem() }

    /** B378: a "moved" / "ended" notice closes this screen with no window transition, so the menu's first frame (the
     *  bar) is the next thing drawn. Back, END, a refusal and the code keep their own close. Main thread. */
    private fun finishOnNotice() {
        val bare = Cast.closeWithoutTransition(noticeCloseOn, Cast.CloseWhy.NOTICE)
        if (bare && Build.VERSION.SDK_INT >= Build.VERSION_CODES.UPSIDE_DOWN_CAKE) {
            overrideActivityTransition(OVERRIDE_TRANSITION_CLOSE, 0, 0)
        }
        finish()
        if (bare && Build.VERSION.SDK_INT < Build.VERSION_CODES.UPSIDE_DOWN_CAKE) {
            @Suppress("DEPRECATION") overridePendingTransition(0, 0)
        }
        if (bare) Log.i(OverlayRuntime.TAG, "switch close on notice: no transition")
    }

    /** B383 (queue DE): `debug.privyhub.hand_notice=0` = nothing handed to the menu (read once). */
    private val handNoticeOn: Boolean by lazy { Cast.handNoticeFromSystem() }
    /** B384 (queue DE): `debug.privyhub.not_owner_notice=0` = a not_owner answer's words at once (read once). */
    private val notOwnerNoticeOn: Boolean by lazy { Cast.notOwnerNoticeFromSystem() }
    /** B384: the owner's name of a not_owner answer waiting for the notice read (null = none). */
    private val notOwnerPending = java.util.concurrent.atomic.AtomicReference<String?>(null)

    /** B375 / B378: a "moved" / "ended" notice closes this screen (once); B383: handed to the menu first. Any thread. */
    private fun closeOnNotice(notice: Cast.Notice) {
        if (castClosingOnNotice) return
        castClosingOnNotice = true   // B375: the desync check stops now, before the close
        // B437: told the game moved: nothing more is sent for it (debug.privyhub.switch_quiet=0: as before)
        if (SwitchQuiet.silences(switchQuietOn, notice.kind)) {
            movedQuiet = true
            stallMonitor?.quiet = true
            Log.i(OverlayRuntime.TAG, "switch quiet: told moved, nothing more sent for this game")
        }
        if (Cast.handsNotice(handNoticeOn, true, notice)) {
            Cast.handNotice(notice, android.os.SystemClock.uptimeMillis())
            Log.i(OverlayRuntime.TAG, "switch close on notice: handed to the menu kind=${notice.kind}")
        }
        runOnUiThread {
            if (!isFinishing) {
                android.widget.Toast.makeText(this@NativeStreamActivity, notice.text,
                    android.widget.Toast.LENGTH_LONG).show()
                finishOnNotice()   // B378
            }
        }
    }

    // B437: read once; set at a "moved" close (a heartbeat, a stop, a ready and the stall datagrams stop there)
    private val switchQuietOn: Boolean by lazy { SwitchQuiet.fromSystem() }
    @Volatile private var movedQuiet = false

    /** B384 (queue DE): a not_owner answer (a start, a heartbeat or a ready): in a move it is read as the notice. */
    private fun notOwnerSaid(ownerName: String, moving: Boolean) {
        val host = intent.getStringExtra(EXTRA_COMPANION_HOST)?.trim().orEmpty()
        when (Cast.notOwnerRead(notOwnerNoticeOn, moving, castClosingOnNotice, castWatchOn && host.isNotBlank())) {
            Cast.NotOwnerRead.PLAIN -> cannotStart(Cast.notOwnerWords(ownerName), "not_owner")
            Cast.NotOwnerRead.CLOSING -> Unit   // the notice's words stand
            Cast.NotOwnerRead.NOTICE -> {
                Log.w(OverlayRuntime.TAG, "stream not_owner read as the notice why=moving")
                closeOnNotice(Cast.Notice("moved", Cast.movedWords(ownerName), null, false, 0.0))
            }
            Cast.NotOwnerRead.READ_FIRST -> {
                Log.i(OverlayRuntime.TAG, "stream not_owner: the notice read first")
                notOwnerPending.set(ownerName)
                // a read in flight takes it at its end; if that read ended just now, a new one is started
                if (!castWatchRead() && !castWatchBusy && !castWatchRead()) {
                    notOwnerPending.getAndSet(null)?.let { cannotStart(Cast.notOwnerWords(it), "not_owner") }
                }
            }
        }
    }

    /** B431 / B432 (queue DO): the read says `re=1`, an "ended" notice is acknowledged, a "said" one shown once. */
    private val remoteEndOn: Boolean by lazy { MovieMove.fromSystem() }
    @Volatile private var remoteEndSaid: String? = null

    /** One read of the cast status (closes on a notice); false = not started (no host, or a read in flight). */
    private fun castWatchRead(): Boolean {
        run {
            val host = intent.getStringExtra(EXTRA_COMPANION_HOST)?.trim().orEmpty()
            if (host.isBlank() || castWatchBusy) return false
            castWatchBusy = true
            thread(start = true, isDaemon = true, name = "PrivyHub-Cast-Watch") {
                try {
                    val n = JSONObject(httpPost("http://$host:$CONTROL_PORT" + RemoteEnd.statusPath(remoteEndOn),
                        readTimeoutMs = 3_000))   // B431: `re=1` under debug.privyhub.movie_move (off: as before)
                        .optJSONObject("notice")
                    if (n != null) {
                        val notice = Cast.Notice(n.optString("kind"), n.optString("text"), n.optString("request"),
                            n.optBoolean("resume", false), n.optDouble("age_s", 1e9))
                        val openMs = android.os.SystemClock.elapsedRealtime() - castOpenedAt
                        when (RemoteEnd.step(remoteEndOn, notice, openMs, castClosingOnNotice)) {
                            RemoteEnd.Step.CLOSE -> closeOnNotice(notice)   // B375 / B378 (B383: handed to the menu)
                            // B431: a row's End on another device: closing first (no reconnect from here), then the ack
                            RemoteEnd.Step.CLOSE_AND_ACK -> {
                                closeOnNotice(notice)
                                try {
                                    httpPost("http://$host:$CONTROL_PORT" + RemoteEnd.ackPath(notice.request.orEmpty()),
                                        readTimeoutMs = 1_500)
                                    Log.i(OverlayRuntime.TAG, "remote end: acknowledged")
                                } catch (_: Exception) {
                                    // the hub ends it at its own 1.5 s
                                }
                            }
                            // B432: a row's Load on this game: its word once, nothing closed
                            RemoteEnd.Step.SAY -> if (remoteEndSaid != Cast.noticeKey(notice)) {
                                remoteEndSaid = Cast.noticeKey(notice)
                                runOnUiThread {
                                    if (!isFinishing) android.widget.Toast.makeText(this@NativeStreamActivity,
                                        notice.text, android.widget.Toast.LENGTH_LONG).show()
                                }
                            }
                            RemoteEnd.Step.NOTHING -> Unit
                        }
                    }
                } catch (_: Exception) {
                    // the next read
                } finally {
                    castWatchBusy = false
                    // B384: a not_owner answer waited for this read: no notice closed the screen, so its own words
                    notOwnerPending.getAndSet(null)?.let { name ->
                        if (!castClosingOnNotice) cannotStart(Cast.notOwnerWords(name), "not_owner")
                    }
                }
            }
        }
        return true
    }

    // ---- B369 / B370 (queue DB): a join's first frame, the warm join's faster gate, and its no-picture fall-back ----

    private val castMove: String by lazy { intent.getStringExtra(EXTRA_CAST_MOVE).orEmpty() }
    private val castOpenedNs = System.nanoTime()
    @Volatile private var castStartAnsweredNs = 0L
    private var castFirstFrameMarked = false
    private var castNoPictureDone = false
    /** This screen is the fresh start of a warm join that had no picture (B370): its own bound gives the game back. */
    private val castFellBack: Boolean by lazy { Cast.fellBack(castMove) }
    private val castWarmTickMs: Long by lazy { Cast.warmTickFromSystem() }
    private val castFallBackOn: Boolean by lazy { Cast.warmFallBackFromSystem() }
    /** B373 / B374 (queue DC): the join's stall ask and its bounds, cancelled for good at the resume. */
    private val castJoinWatch: Cast.JoinWatch by lazy {
        Cast.JoinWatch(Cast.stallAskFromSystem(), Cast.rebuildNotYetFromSystem(), Cast.fallBackAfterAskFromSystem())   // B388
    }
    /** B379 (queue DD): every ask lets the decoder give way (`debug.privyhub.ask_give_way=0`: queue DC's ask). */
    private val castAskGiveWay: Boolean by lazy { Cast.askGiveWayFromSystem() }
    /** B380 (queue DD): the join's look every 100 ms on its own tick (`debug.privyhub.join_look_ms=250`: the gate's). */
    private val castJoinLookMs: Long by lazy { Cast.joinLookFromSystem() }
    private val castJoinLookOwn: Boolean by lazy { Cast.joinLookOwnTick(castJoinLookMs, castWarmTickMs) }

    /** B380: while the warm join's fast gate runs, the join is looked at every [castJoinLookMs] (not the gate's 250). */
    private val castJoinLookTick = object : Runnable {
        override fun run() {
            if (isFinishing || !castFastGate) return
            castJoinTick()
            if (castFastGate) uiHandler.postDelayed(this, castJoinLookMs)
        }
    }
    @Volatile private var castFastGate = false

    /** B369: a warm join's gate on its own 250-ms tick (the 500-ms tick leaves the gate to it until the release). */
    private val castFastGateTick = object : Runnable {
        override fun run() {
            if (isFinishing || !castFastGate) return
            if (gameplayReleased || stabilizationFailed || recoveryActive) {
                castFastGate = false
                return
            }
            if (!castJoinLookOwn) castJoinTick()   // B380: else the join's own 100-ms look
            updateStabilization(System.nanoTime())
            if (castFastGate) uiHandler.postDelayed(this, castWarmTickMs)
        }
    }

    /** On the gate's tick, a join's stream only: the first-frame mark, then the no-picture check (B370). */
    private fun castJoinTick() {
        if (castMove.isEmpty()) return
        if (!castFirstFrameMarked) {
            val at = decoder?.firstOutputAtNs() ?: 0L
            if (at != 0L) {
                castFirstFrameMarked = true
                Log.i(OverlayRuntime.TAG, "switch mark first_frame ms_since_open=${(at - castOpenedNs) / 1_000_000L} " +
                    "ms_since_answer=${if (castStartAnsweredNs > 0L) (at - castStartAnsweredNs) / 1_000_000L else -1L} " +
                    "warm=$castStartWarm")
            }
        }
        if (castNoPictureDone || castStartAnsweredNs == 0L || cannotStartSaid) return
        val since = (System.nanoTime() - castStartAnsweredNs) / 1_000_000L
        val age = decoder?.lastOutputAgeMs() ?: -1L
        // B373 / B374: one look; a resumed join (the ready answered) or a ready in flight: nothing, for good
        val nowMs = System.nanoTime() / 1_000_000L
        // B388: a decoder rebuilt by a give-way (or waiting to be) with no frame yet is "not yet" for its first 300 ms
        val notYet = Cast.rebuildNotYetMs(nowMs, if (replacedDecoder != null) giveWayWaitingSinceMs else -1L, giveWayBuiltAtMs,
            if (giveWayBuiltAtMs >= 0L) decoder?.renderedFrameCount() ?: 0L else 0L)
        val look = castJoinWatch.look(nowMs, castStartWarm, castFellBack, gameplayReleased,
            releaseRequestInFlight, since, age, castFirstFrameMarked, notYet)
        if (look == Cast.JoinLook.ASK_KEYFRAME) { castStallAsk(since, age); return }
        if (!castFallBackOn) return
        when (look) {
            Cast.JoinLook.WAIT, Cast.JoinLook.ASK_KEYFRAME -> Unit
            Cast.JoinLook.FRESH_START -> {
                castNoPictureDone = true
                if (restartGuard != null && Cast.markFellBack(castMove)) {
                    // the restart guard hands the open session to the next instance's start (guard_end=1): the hub
                    // starts it fresh (the warm hold is spent), inside the same switch
                    Log.w(OverlayRuntime.TAG, "switch warm join: no picture in $since ms (output_age_ms=$age); a fresh start")
                    recreate()
                } else {
                    Log.w(OverlayRuntime.TAG, "switch warm join: no picture in $since ms; no restart guard, given back")
                    cannotStart(Cast.NO_PICTURE_WORDS, "no_picture")
                }
            }
            Cast.JoinLook.GIVE_BACK -> {
                castNoPictureDone = true
                Log.w(OverlayRuntime.TAG, "switch join: the fresh start had no picture in $since ms; given back")
                cannotStart(Cast.NO_PICTURE_WORDS, "no_picture")
            }
        }
    }

    /**
     * B373 (queue DC): a join's picture stopped after its first frame: the keyframe asked now (the resume watch's own
     * request, earlier; the hub's encoder cannot make one on demand, so its next natural IDR follows, at most 250 ms
     * away) and the decoder let give way at the parameter sets that come with it. The join's watch falls back only if
     * no frame follows inside [Cast.STALL_ASK_BOUND_MS].
     */
    private fun castStallAsk(sinceAnswerMs: Long, ageMs: Long) {
        val now = System.nanoTime() / 1_000_000L
        val stoppedAt = if (ageMs >= 0L) now - ageMs else now
        resumeKeyframe.set(KeyframeRequestPacket.encode(resumeKeyframeSeq++, 0L, 0L))
        val watched = resumeWatch.onJoinStall(now, stoppedAt, decoder?.renderedFrameCount() ?: 0L, castAskGiveWay)
        if (watched) {
            playWatch.reset()
            uiHandler.removeCallbacks(resumeWatchTick)
            uiHandler.postDelayed(resumeWatchTick, ResumeWatch.TICK_MS)
        }
        Log.i(OverlayRuntime.TAG, "switch join stall: keyframe asked at once since_answer_ms=$sinceAnswerMs " +
            "output_age_ms=$ageMs ask=${castJoinWatch.asks} decoder_may_give_way=$watched")
    }

    /**
     * B351 / B352: this stream cannot start here (the hub refused it: another device owns the game; or a socket
     * could not be opened): the words on the screen at once, the hub told when this was a join (its move answered
     * "failed", so the game goes back to its owner now, not at the hub's 45-s bound), and the screen closes inside
     * [Cast.REFUSED_CLOSE_MS] — the menu back. Once only; any thread.
     */
    @Volatile private var cannotStartSaid = false

    private fun cannotStart(words: String, why: String) {
        if (cannotStartSaid) return
        cannotStartSaid = true
        Log.w(OverlayRuntime.TAG, "stream cannot start why=$why")
        val host = intent.getStringExtra(EXTRA_COMPANION_HOST)?.trim().orEmpty()
        val move = intent.getStringExtra(EXTRA_CAST_MOVE).orEmpty()
        if (host.isNotBlank() && move.isNotEmpty() && why != "not_owner") {
            thread(start = true, isDaemon = true, name = "PrivyHub-Cast-Answer") {
                try {
                    httpPost("http://$host:$CONTROL_PORT" + Cast.answerPath(move, "failed"), readTimeoutMs = 3_000)
                } catch (_: Exception) {
                    // the hub's own 45-s bound gives it back
                }
            }
        }
        runOnUiThread {
            if (isFinishing) return@runOnUiThread
            streamState = words
            try { statusView.text = words } catch (_: Exception) { }
            android.widget.Toast.makeText(this, words, android.widget.Toast.LENGTH_LONG).show()
            uiHandler.postDelayed({ if (!isFinishing) finish() }, Cast.REFUSED_CLOSE_MS)
        }
    }

    override fun onResume() {
        super.onResume()
        if (castWatchOn) { uiHandler.removeCallbacks(castWatchTick); uiHandler.postDelayed(castWatchTick, castWatchMs) }   // B333
        if (castQuietOn) { uiHandler.removeCallbacks(castQuietTick); uiHandler.postDelayed(castQuietTick, Cast.QUIET_CHECK_MS) }   // B365
        if (sessionStarted) streamWifiLock?.acquire()
        // B326: the pad's motion unbuffered, only with debug.privyhub.pad_unbuffered=1 (false = today: nothing asked)
        if (padUnbuffered) padUnbufferedAsked = PadUnbuffered.apply(true, window.decorView, surfaceView)
    }

    // B326 (queue CR): read once (false = today)
    private val padUnbuffered: Boolean by lazy { PadUnbuffered.fromSystem() }
    private var padUnbufferedAsked = false

    override fun onDestroy() {
        uiHandler.removeCallbacks(castWatchTick)   // B333 (never posted without the hub's casts)
        uiHandler.removeCallbacks(castQuietTick)   // B365
        uiHandler.removeCallbacks(castFastGateTick)   // B369
        uiHandler.removeCallbacks(castJoinLookTick)   // B380
        uiHandler.removeCallbacks(
            metricsTick
        )
        // B41: the prompt's tick (null = today)
        if (playerPrompt != null) uiHandler.removeCallbacks(promptTick)
        disarmResumeWatch()   // B307

        // B32: a hold open at the end: today's stop path follows (null = today)
        surfaceHold?.let { h ->
            uiHandler.removeCallbacks(holdExpiry); h.onEndedInHold(); unregisterHoldDeviceListener()
            // B39: a report cached at the loss carries the ended_in_hold count
            cachedSessionReport = h.refreshReport(cachedSessionReport)
        }

        stopSession()
        if (overlayChoice?.path == "overlay_in_app") OverlayRuntime.holdPath(false)   // B329

        super.onDestroy()
    }

    private fun startSession(
        surface: Surface
    ) {
        if (sessionStarted) {
            return
        }

        // B323: a clean start: nothing of an old stream left (its screen ended, its codecs released, its stop sent)
        if (!cleanStartGo(surface)) return

        val host =
            intent.getStringExtra(
                EXTRA_COMPANION_HOST
            )
                ?.trim()
                .orEmpty()

        if (host.isBlank()) {
            statusView.text =
                "Native stream unavailable: companion host is not configured."
            return
        }

        // B288: with debug.privyhub.overlay_in_app=1 only, the path is chosen first (absent = today: not read again)
        if (overlayChoice == null && overlayInApp) {
            if (overlayChoosing) return
            overlayChoosing = true
            // B297: says what it waits for, and gives up with a code within a bound
            statusView.text = "Connecting to the hub through the private network (up to ${GATE_BOUND_MS / 1000} s)…"
            gateGaveUp = false
            uiHandler.postDelayed(gateBound, GATE_BOUND_MS)
            OverlayGate.ensure(this, host) { choice ->
                uiHandler.removeCallbacks(gateBound)
                if (gateGaveUp) return@ensure
                overlayChoosing = false
                overlayChoice = choice
                if (choice.path == "none") {
                    // B297: no path (the code is on the TV and in the log): the stream is not started
                    statusView.text = "Stream not started. Code: ${choice.why.removePrefix("overlay_")}"
                    return@ensure
                }
                if (choice.path == "overlay_in_app") {
                    intent.putExtra(EXTRA_COMPANION_HOST, choice.dialHost)
                }
                // B299: relayed is said, never hidden: the stream starts anyway, the TV shows one line, the report keeps it
                overlayConnAtStart = if (choice.path == "overlay_in_app") OverlayRuntime.conn() else null
                overlayConnSaid = try { ConnWord.now(this, host) } catch (_: Throwable) { null }   // B421
                Log.i(OverlayRuntime.TAG, "stream start path=${choice.path} why=${choice.why}" +
                    (overlayConnAtStart?.let { " conn=$it" } ?: ""))
                if (overlayConnAtStart == "relayed") {
                    android.widget.Toast.makeText(this, OverlayInApp.RELAYED_LINE, android.widget.Toast.LENGTH_LONG).show()
                }
                if (choice.path == "overlay_in_app") {   // B329: the path held awake, the changes counted from here
                    netChangesAtStart = OverlayRuntime.netChangesTold
                    OverlayRuntime.holdPath(true)
                }
                if (!isFinishing && !isDestroyed) startSession(surface)
            }
            return
        }

        sessionStarted = true
        stopping = false
        cachedSessionReport = null
        // B32: the surface the held decoder is built on (null = today: the closure's surface)
        if (surfaceHold != null) heldSurface = surface
        // B16: a new session waits for its own host's fast ready (null = today)
        fastReady?.let { uiHandler.removeCallbacks(fastReadyTick) }
        fastReady = null
        // B22: a new session's fast restart is armed only by its own start's response (null = today)
        restartFast?.let { uiHandler.removeCallbacks(restartFastTick) }
        restartFast = null
        // B5: the Wi-Fi lock for the session (null = today)
        streamWifiLock?.acquire()
        // B14: a new session re-arms the link notice (null = today)
        linkNotice?.onSessionStart()
        noticeView?.visibility = View.GONE
        pausedFrameCaptureStatus =
            "not_requested"
        pausedFrameBytes =
            0L
        pausedFrameWidth =
            0
        pausedFrameHeight =
            0
        backExitInProgress =
            false
        gameplayReleased =
            false
        stabilizationFailed =
            false
        releaseRequestInFlight =
            false
        stabilizationPhase =
            "Launching"
        stabilizationStartedAtNs =
            System.nanoTime()
        startGateRearm.arm(0L)      // B67: a new start's first window
        stabilizationBaselineSet =
            false
        stabilizationCleanTicks =
            0
        stabilizationLastRendered =
            0L
        stabilizationLastDropped =
            0L
        stabilizationLastOverflow =
            0L
        stabilizationOverlay.visibility =
            View.VISIBLE
        hostMetadataComplete = false
        hostMetadataError = ""
        sessionStartedAtNs =
            System.nanoTime()
        thermalSampler =
            ThermalSampler(this).also {
                it.start(sessionStartedAtNs)
            }
        // B247: the display's active mode at the stream's start
        noteDisplayMode()
        lastClientHealthPostAtNs =
            0L
        clientHealthSequence =
            0L
        clientHealthPostInFlight =
            false
        lastHeartbeatPostAtNs =
            0L
        heartbeatSequence =
            0L
        heartbeatPostInFlight =
            false
        audioTickSeries.clear()
        audioTickLastUnderruns =
            0L
        audioTickLastStarvation =
            0L
        audioTickLastConcealed =
            0L
        recoveryActive =
            false
        desyncPostedForEpisode =
            false
        lastRtpPacketsSeen =
            0L
        lastRtpAdvanceAtNs =
            0L
        clientHealthControlRoundTripMs =
            null

        // B17: a taken pending holds the audio until the guard's start response is in (null = today)
        val guardHoldsAudio = restartGuard?.prepareStart() == true

        audioReceiver =
            NativeAudioReceiver(
                port = AUDIO_PORT
            ).also {
                it.onBindFailed = { cannotStart(BindSoft.WORDS, "bind_audio") }   // B352
                if (!guardHoldsAudio) it.start()
            }

        controllerSender =
            NativeControllerSender(
                host = host,
                port = INPUT_PORT
            ).also {
                // B34: stable slots, gamepads only (null = today)
                padSlots?.let { s -> it.padSlots = s; it.connectedPads = { connectedPadDevices() } }
                // B41: the prompt over the slots (null = today)
                playerPrompt?.let { p -> it.playerPrompt = p }
                // B234: the press stamp (null = today)
                pressTiming?.let { pt -> it.pressTiming = pt }
                // B249: send on the input event itself (false = today)
                it.sendOnEvent = SendOnEvent.fromSystem()
                it.start()
            }
        // B7: the stall signal on the controller socket (null = today)
        stallMonitor?.let { m -> controllerSender?.stallTick = { now -> m.tick(now, stallInputs()) } }
        // B10: the loss guard's keyframe request on the controller socket (null = today)
        lossGuard?.let { g -> controllerSender?.keyframeTick = { g.tick() } }   // B29: the cap's own clock, then the request
        // B307: the resume watch's one request after a return, beside the loss guard's (the guard's clock first)
        controllerSender?.keyframeTick = lossGuard?.let { g -> { g.tick() ?: resumeKeyframe.getAndSet(null) } }
            ?: { resumeKeyframe.getAndSet(null) }

        receiver =
            RtpH264Receiver(
                port = VIDEO_PORT,
                onParameterSets = { sps, pps ->
                    // B32: with the hold, a decoder only on a live surface (null = today's branch)
                    if (surfaceHold != null) {
                        buildHeldDecoder(sps, pps)
                    } else if (decoder == null) {
                        try {
                            decoder =
                                AvcLowLatencyDecoder(
                                    surface = surface,
                                    width = VIDEO_WIDTH,
                                    height = VIDEO_HEIGHT,
                                    fps = VIDEO_FPS,
                                    sps = sps,
                                    pps = pps,
                                    staleOutputMs =
                                        requestedStaleOutputMs(),
                                    softwareCodec = softwareDecoder   // B323
                                ).also { d ->
                                    // B234: the render hook (null = today)
                                    pressTiming?.let { pt -> d.onRendered = { p, s -> pt.onRendered(p, s) } }
                                    // B243: the shown-pace hook (null = today)
                                    shownPace?.let { sp -> d.onShown = { t -> sp.onShown(t) } }
                                    // B251 / B252 (null = today)
                                    attachPanelAndPace(d)
                                }

                            runOnUiThread {
                                streamState =
                                    "Decoder active"

                                updateMetrics()
                            }
                        } catch (error: Exception) {
                            runOnUiThread {
                                statusView.text =
                                    "MediaCodec setup failed\n" +
                                        (
                                            error.message
                                                ?: "Unknown error"
                                        )
                            }
                        }
                    }
                },
                onAccessUnit = { accessUnit, presentationTimeUs ->
                    if (surfaceHold == null) {
                        decoder?.queueAccessUnit(
                            data = accessUnit,
                            presentationTimeUs = presentationTimeUs
                        )
                    } else {
                        // B307: with the hold, the frames sent while the screen is away are kept (the lock keeps the
                        // kept keyframe ahead of the live frames when the screen comes back)
                        synchronized(heldDecoderLock) {
                            val d = decoder
                            if (d != null) d.queueAccessUnit(data = accessUnit, presentationTimeUs = presentationTimeUs)
                            else awayKeyframe.onAccessUnit(accessUnit, presentationTimeUs)
                        }
                    }
                },
                onStreamDiscontinuity = { discontinuityAtNs ->
                    // C3.L2b: an SSRC change or a sequence resync opens a
                    // marked window on the decoder's slow-event buffer, so
                    // the actuator cycle's rows survive alongside ordinary
                    // play instead of being evicted by it. decoder may still
                    // be null this early (it is created lazily from the
                    // first in-band SPS/PPS), which is fine: there is
                    // nothing to mark yet because nothing has decoded.
                    decoder?.markCycleWindow(
                        discontinuityAtNs
                    )
                }
            ).also {
                // B234: each access unit's RTP timestamp to press timing (null = today)
                pressTiming?.let { pt -> it.onAccessUnitRtp = { ts, rx -> pt.onAccessUnit(ts, rx) } }
                // B262: frames arriving (first and last packet) to shown pace (null = nothing)
                shownPace?.let { sp -> it.onFrameArrival = { first, t -> sp.onArrival(first, t) } }
                it.onBindFailed = { cannotStart(BindSoft.WORDS, "bind_video") }   // B352
                it.start()
            }
        // B10: the loss guard on the receiver (null = today)
        receiver?.lossGuard = lossGuard

        // B323: RESUME after the code is watched as a return is: a picture within the bound, or the code again (with
        // RESUME), never a frozen screen
        if (intent.getBooleanExtra(EXTRA_AFTER_CODE, false)) {
            armResumeWatch()
            resumeWatch.afterCodeStarts++
            Log.i(OverlayRuntime.TAG, "clean start after the code: waited ${cleanStartWaitedMs} ms" +
                (if (cleanStartAtBound) " (at the bound)" else "") +
                (if (softwareDecoder) ", the software decoder (codes in a row ${ResumeWatch.codesInARow})" else ""))
        } else {
            ResumeWatch.codesInARow = 0   // a start from the menu: the count starts again
        }

        streamState =
            "Starting host stream..."

        updateMetrics()

        thread(
            start = true,
            isDaemon = true,
            name = "PrivyHub-Native-Session"
        ) {
            try {
                // B11: a self-restart first ends the old session: its report, then native-stream-stop (null = today)
                val restart = restartGuard?.takePending()
                // B17: the old session's end rides in the start (guard_end=1); the report follows it
                restart?.let { p -> restartGuard?.beginViaStart(p) }
                // B22: the receiver's SSRC changes at the guarded start's POST (a read; used only with the host's key)
                val ssrcAtStart = restart?.let { receiver?.snapshot()?.ssrcChanges } ?: 0L

                val response =
                    httpPost(
                        "http://$host:$CONTROL_PORT" +
                            "/plugins/games/native-stream-start" +
                            "?port=$VIDEO_PORT" + (if (restart != null) "&guard_end=1" else "") + padSlotsQuery() +
                            // B41: the prompt asks for the title's players and sends its claims (null = today: nothing)
                            (if (playerPrompt != null) "&player_prompt=1" + promptClaimsQuery() else "") +
                            // B54: a self-restart carries the session's joined count (null = today: nothing)
                            (if (playerPrompt != null && restart != null) promptJoinedQuery(PlayerPromptProcess.lastJoined) else ""),
                        readTimeoutMs =
                            30_000
                    )

                val json =
                    JSONObject(
                        response
                    )

                // B363: the hub's own word that this stream was re-aimed, not started (absent: false, today's gate)
                castStartWarm = Cast.startWasWarm(if (json.has("warm")) json.optBoolean("warm", false) else null)
                if (castStartWarm) Log.i(OverlayRuntime.TAG, "switch warm start: the join's gate at ${Cast.READY_TICKS_WARM} ticks")
                castStartAnsweredNs = System.nanoTime()   // B370: a join's no-picture bound counts from here
                // B369: a warm join's gate on its own faster tick (debug.privyhub.warm_tick_ms=500 puts it back)
                if (Cast.fastGateOn(castStartWarm, castJoinGate, recoveryActive, castWarmTickMs)) {
                    Log.i(OverlayRuntime.TAG, "switch warm start: the gate ticks every $castWarmTickMs ms")
                    runOnUiThread {
                        if (!isFinishing) {
                            castFastGate = true
                            uiHandler.removeCallbacks(castFastGateTick)
                            uiHandler.post(castFastGateTick)
                            if (castJoinLookOwn) {   // B380
                                uiHandler.removeCallbacks(castJoinLookTick)
                                uiHandler.post(castJoinLookTick)
                            }
                        }
                    }
                }

                // B22: the host's fast restart, armed only by its key at a guarded start (null = today)
                if (restart != null) {
                    json.optJSONObject(RestartFastHint.KEY)?.let { k ->
                        if (k.optBoolean(RestartFastHint.ARMED, false)) {
                            restartFast = RestartFast(ssrcAtStart, k.optBoolean(RestartFastHint.OLD_STREAM, true))
                                .also { it.onResponse() }
                        }
                    }
                }

                // B17: the host's acknowledgement, then the old report on its own thread (null = today)
                restart?.let { p ->
                    restartGuard?.noteStartResponse(json.optBoolean("guard_end", false))
                    thread(start = true, isDaemon = true, name = "PrivyHub-Guard-Report") {
                        restartGuard?.reportAfterStart(p) { r -> postRestartReport(host, r) }
                        // B22: the release waits for this (null = today)
                        restartFast?.reportDone = true
                    }
                }

                if (
                    !json.optBoolean(
                        "active",
                        false
                    )
                ) {
                    throw IllegalStateException(
                        json.optString(
                            "message",
                            "Native stream did not remain active"
                        )
                    )
                }

                hostAlphaVersion =
                    json.optString(
                        "alpha_version",
                        "unknown"
                    )

                heartbeatIntervalMs =
                    json.optLong(
                        "heartbeat_interval_ms",
                        HEARTBEAT_INTERVAL_MS
                    ).coerceIn(
                        1_000L,
                        10_000L
                    )

                // B41: the title's player count (an old host: no key, 2) (null = today)
                // B46: the chooser opens at every start but a self-restart; the session's ports from the host's echo
                playerPrompt?.onStartResponse(
                    restart != null,
                    json.optInt("players", PlayerPrompt.DEFAULT_PLAYERS),
                    PortsSet.parse(json.optJSONObject("ports_set")),
                    PlayerPrompt.gameKey(json.optJSONObject("game_session")?.optJSONObject("game")?.optString("id")),
                    connectedPadDevices()
                )
                // G6-HM3: the handheld activity's start (a no-op here)
                onPlayersOpened(restart != null)
                // G6-SCREEN1: the launched game's system, from its catalog entry in the reply (a no-op here)
                onGameSystem(json.optJSONObject("game_session")?.optJSONObject("game")?.optString("system"))
                // G6-SCREEN1b: the reply's `widescreen` (a handheld PS2 launch; absent = null) (a no-op here)
                onGameWidescreen(json.optJSONObject("game_session")?.let { if (it.has("widescreen")) it.optBoolean("widescreen") else null })
                // B67: the N64 layout once per onn (only with the prompt on: the card's view exists then)
                n64CardView?.let { card ->
                    val prefs = getSharedPreferences(N64LayoutCard.PREFS, MODE_PRIVATE)
                    val system = json.optJSONObject("game_session")?.optJSONObject("game")?.optString("system")
                    // B72 (a): the top layout's own key (shown once more after B67's centred card); off: B67's key
                    val shownKey = N64LayoutCard.shownKey(n64CardTop)
                    if (N64LayoutCard.shouldShow(system, playerPrompt != null, prefs.getBoolean(shownKey, false))) {
                        prefs.edit().putBoolean(shownKey, true).apply()
                        runOnUiThread {
                            card.text = N64LayoutCard.text { g -> card.paint.hasGlyph(g) }
                            card.visibility = View.VISIBLE
                        }
                    }
                }

                // B16: the host's fast ready, only with PRIVYHUB_STALL_RESUME=1 (absent key = today's gate)
                if (json.optJSONObject(FastReadyHint.KEY)?.optBoolean(FastReadyHint.FIELD, false) == true) {
                    fastReady = FastReady()
                }

                // B11: the host restarted its audio at sequence 0: a fresh receiver, its start-up hold re-armed
                if (restart != null) {
                    audioReceiver?.stop()
                    audioReceiver = NativeAudioReceiver(port = AUDIO_PORT)
                        .also { it.onBindFailed = { cannotStart(BindSoft.WORDS, "bind_audio") } }   // B352
                }

                // D-BASE-P9: the companion's declared audio cushion (its
                // profile, or an environment override). Absent means the
                // receiver's client defaults (3 / 8) stay in force.
                json.optJSONObject(
                    "audio_cushion"
                )?.let { cushion ->
                    audioReceiver?.configureCushion(
                        targetPackets =
                            cushion.optInt(
                                "queue_target_packets",
                                0
                            ),
                        capacityPackets =
                            cushion.optInt(
                                "queue_capacity_packets",
                                0
                            )
                    )
                }

                // D-BASE-P10: the companion's audio redundancy. Absent means
                // off (one copy), as before.
                json.optJSONObject(
                    "audio_redundancy"
                )?.let { redundancy ->
                    audioReceiver?.configureRedundancy(
                        copies =
                            redundancy.optInt(
                                "copies",
                                0
                            ),
                        offsetPackets =
                            redundancy.optInt(
                                "offset_packets",
                                0
                            )
                    )
                }

                // B11: the rebuilt receiver starts with the host's cushion and redundancy already in force
                // B22: with the host's fast restart, at the ready's return instead (restartFast null = today)
                if (restart != null && restartFast == null) audioReceiver?.start()

                if (
                    hostAlphaVersion !=
                    EXPECTED_HOST_ALPHA
                ) {
                    throw IllegalStateException(
                        "Companion restart required: client expects " +
                            "v$EXPECTED_HOST_ALPHA but host is " +
                            "v$hostAlphaVersion"
                    )
                }

                hostCaptureBackend =
                    json.optString(
                        "capture_backend",
                        "unknown"
                    )

                hostGopFrames =
                    json.optInt(
                        "gop_frames",
                        0
                    )

                hostVideoBitrateKbps =
                    json.optInt(
                        "source_bitrate_kbps",
                        json.optInt(
                            "bitrate_kbps",
                            0
                        )
                    )

                hostFecEnabled =
                    json.optBoolean(
                        "fec_enabled",
                        false
                    )

                hostFecGroupSize =
                    json.optInt(
                        "fec_group_size",
                        0
                    )

                val capture =
                    json.optJSONObject(
                        "capture_target"
                    )

                captureDescription =
                    if (
                        capture?.optString(
                            "type"
                        ) ==
                        "window"
                    ) {
                        val title =
                            capture.optString(
                                "title",
                                "RetroArch"
                            )

                        val width =
                            capture.optInt(
                                "width",
                                0
                            )

                        val height =
                            capture.optInt(
                                "height",
                                0
                            )

                        "Capture: RetroArch window  " +
                            "${width}x${height}\n" +
                            title
                    } else {
                        val reason =
                            capture?.optString(
                                "fallback_reason",
                                "RetroArch window unavailable"
                            )
                                ?: "RetroArch window unavailable"

                        "Capture: DESKTOP FALLBACK\n$reason"
                    }

                val audio =
                    json.optJSONObject(
                        "audio"
                    )

                hostAudioState =
                    if (
                        audio?.optBoolean(
                            "active",
                            false
                        ) ==
                        true
                    ) {
                        "Audio host: process loopback -> PCM 48k stereo"
                    } else {
                        "Audio host: " +
                            (
                                audio?.optString(
                                    "error",
                                    "inactive"
                                )
                                    ?: "inactive"
                            )
                    }

                val controller =
                    json.optJSONObject(
                        "controller"
                    )

                hostInputState =
                    if (
                        controller?.optBoolean(
                            "active",
                            false
                        ) ==
                        true
                    ) {
                        "Controller host: UDP -> ViGEm X360"
                    } else {
                        "Controller host: " +
                            (
                                controller?.optString(
                                    "error",
                                    "inactive"
                                )
                                    ?: "inactive"
                            )
                    }

                hostMetadataComplete =
                    true

                hostMetadataError =
                    ""

                runOnUiThread {
                    if (decoder == null) {
                        streamState =
                            "Host streaming; waiting for in-band SPS/PPS..."
                    }

                    updateMetrics()

                    // B22: the fast restart's 50-ms release tick (null = today)
                    restartFast?.let {
                        uiHandler.removeCallbacks(restartFastTick)
                        uiHandler.postDelayed(restartFastTick, 50L)
                    }
                }

            } catch (error: Exception) {
                hostMetadataComplete =
                    false

                hostMetadataError =
                    (
                        error.message
                            ?: "Unknown error"
                    )

                // B297: under the property, a start call not sent or not answered is a code (log, screen, next
                // report), never a raw message with an address (absent = today's line)
                val startCode = if (overlayChoice != null) StreamStartCode.of(error) else null
                if (startCode != null) {
                    Log.w(OverlayRuntime.TAG, "stream start failed code=$startCode")
                    OverlayRuntime.lastFailure = startCode
                    hostMetadataError = "code $startCode"
                }

                // B351: the hub refused the start because another device owns the game: this screen closes itself
                // with the app's own words inside about two seconds (before: it sat with no picture)
                val ownerRefused = Cast.ownerRefusalName(error.message)
                if (ownerRefused != null) {
                    cannotStart(Cast.refusedStreamWords(ownerRefused), "not_owner")
                    return@thread
                }

                runOnUiThread {
                    streamState =
                        "Host start response unavailable; " +
                            "stream receiver remains active: " +
                            hostMetadataError

                    updateMetrics()
                }
            }
        }
    }

    private fun stopLocalPipeline() {
        // B5: the Wi-Fi lock never outlives the session (null = today)
        streamWifiLock?.release()

        controllerSender?.stop()
        controllerSender = null

        audioReceiver?.stop()
        audioReceiver = null

        receiver?.stop()
        receiver = null

        decoder?.let { noteDecoderClosed(it) }   // B321
        decoder?.close()
        decoder = null
    }

    // B321 (queue CQ): the frame ledger over the stream's decoders (FrameLedger.across)
    private var closedLedger: FrameLedger.Counts? = null
    private var lastPacerLedger = 0L to 0L
    private var ledgerDecoders = 0L

    private fun noteDecoderClosed(d: AvcLowLatencyDecoder) {
        try {
            val c = d.ledger()
            synchronized(this) {
                closedLedger = FrameLedger.add(closedLedger, FrameLedger.decoderOnly(c))
                lastPacerLedger = c.pacerDropped to c.pacerWaiting
                ledgerDecoders++
            }
        } catch (_: Exception) {
        }
    }

    private fun stopSession() {
        if (stopping) {
            return
        }

        stopping = true
        StreamTeardown.begin(teardownToken)   // B323

        // B15: a recreation hands the open session to the next instance's start (report, stop, start in order); a
        // pending another instance already flushed is not posted twice (null = today)
        if (restartGuard?.handOver(isChangingConfigurations, sessionStarted) { cacheSessionReport() } == true) {
            thermalSampler?.stop()
            sessionStarted = false
            stopLocalPipeline()
            // B323: the next instance's start carries the end to the hub
            StreamTeardown.localDone(teardownToken); StreamTeardown.hostDone(teardownToken)
            return
        }

        // B11: the activity ends; today's stop path posts the cached report and the stop (null = today)
        restartGuard?.onSessionStopped()

        val report =
            cacheSessionReport()

        // After the report, which reads the sampler's totals.
        thermalSampler?.stop()

        sessionStarted = false

        stopLocalPipeline()
        if (!pipelineStopOffMain) StreamTeardown.localDone(teardownToken)   // B323 (B378: else its thread marks it)

        val host =
            intent.getStringExtra(
                EXTRA_COMPANION_HOST
            )
                ?.trim()
                .orEmpty()

        if (host.isBlank()) StreamTeardown.hostDone(teardownToken)   // B323: nothing to tell
        if (host.isNotBlank()) {
            thread(
                start = true,
                isDaemon = true,
                name = "PrivyHub-Native-Stop"
            ) {
              try {
                if (
                    !report.isNullOrBlank()
                ) {
                    try {
                        // CL-B1: the report as a POST body, not in the
                        // request target (the request line capped it).
                        httpPostBody(
                            "http://$host:$CONTROL_PORT" +
                                DecoderReportUpload.PATH,
                            DecoderReportUpload.encode(report),
                            DecoderReportUpload.CONTENT_TYPE
                        )
                    } catch (_: Exception) {
                        // Logging must never prevent the existing stop path.
                    }
                }

                try {
                    if (SwitchQuiet.mayCall(movedQuiet, SwitchQuiet.Call.STOP)) httpPost(
                        "http://$host:$CONTROL_PORT" +
                            "/plugins/games/native-stream-stop"
                    ) else Log.i(OverlayRuntime.TAG, "switch quiet: no stop (the game moved)")   // B437
                } catch (_: Exception) {
                }
              } finally {
                StreamTeardown.hostDone(teardownToken)   // B323: the stop has reached the hub (or failed)
              }
            }
        }
    }

    // B323 (queue CR): the clean start. Asked at the start; true = go now. Waiting shows one line and asks again.
    private val teardownToken = StreamTeardown.newToken()
    // B323: the software decoder only for a RESUME after two codes in a row (12-04 in the emulator: the default
    // decoder of a clean start stuck the same way twice; read once, at the first decoder)
    private val softwareDecoder: Boolean by lazy {
        ResumeWatch.softwareFor(intent.getBooleanExtra(EXTRA_AFTER_CODE, false), ResumeWatch.codesInARow) ||
            decoderProp   // B330: debug.privyhub.decoder=software (absent = today)
    }
    private val decoderProp: Boolean by lazy { DecoderChoice.fromSystem() }
    private var cleanStartAskedMs = -1L
    private var cleanStartWaitedMs = 0L
    private var cleanStartAtBound = false
    private var cleanStartSurface: Surface? = null
    private val cleanStartRetry: Runnable by lazy {
        Runnable {
            val s = cleanStartSurface ?: return@Runnable
            if (!sessionStarted && !isFinishing && !isDestroyed && s.isValid) startSession(s)
        }
    }

    private fun cleanStartGo(surface: Surface): Boolean {
        val now = System.nanoTime() / 1_000_000L
        if (cleanStartAskedMs < 0L) cleanStartAskedMs = now
        val d = StreamTeardown.decide(teardownToken, cleanStartAskedMs, now)
        if (d == TeardownGate.Decision.WAIT) {
            if (cleanStartSurface == null) {
                statusView.text = "Closing the last stream…"
                Log.i(OverlayRuntime.TAG, "clean start: waiting (screens ending ${StreamTeardown.gate.endingOthers(teardownToken)}, " +
                    "codecs alive ${StreamTeardown.liveCodecs()})")
            }
            cleanStartSurface = surface
            uiHandler.removeCallbacks(cleanStartRetry)
            uiHandler.postDelayed(cleanStartRetry, StreamTeardown.POLL_MS)
            return false
        }
        val waited = now - cleanStartAskedMs
        val atBound = d == TeardownGate.Decision.GO_AFTER_BOUND
        // kept from the wait (a second ask by the overlay's own path goes at once and does not clear it)
        if (waited > 0L || atBound) { cleanStartWaitedMs = waited; cleanStartAtBound = atBound }
        if (atBound) Log.w(OverlayRuntime.TAG, "clean start: went on at the bound (${cleanStartWaitedMs} ms)")
        cleanStartAskedMs = -1L
        cleanStartSurface = null
        return true
    }

    private fun cancelCleanStart() {
        uiHandler.removeCallbacks(cleanStartRetry)
        cleanStartSurface = null
        cleanStartAskedMs = -1L
    }


    private fun cacheSessionReport():
        String? {
        val existing =
            cachedSessionReport

        if (!existing.isNullOrBlank()) {
            return existing
        }

        val report =
            buildSessionReport()

        if (report.isBlank()) {
            return null
        }

        cachedSessionReport = report
        return report
    }

    // D-BASE-P2. One row per 500 ms tick: elapsed, then the deltas since the
    // previous tick for the three counters that a burst would move, plus the
    // instantaneous queue depth. Deltas rather than totals because the
    // question is *when*, and a total answers only *how many*.
    private fun sampleAudioTick(
        nowNs: Long
    ) {
        if (
            !sessionStarted ||
            stopping ||
            audioTickSeries.size >=
            AUDIO_TICK_SERIES_CAPACITY
        ) {
            return
        }

        val audio =
            audioReceiver?.snapshot()
                ?: return

        val elapsedMs =
            if (sessionStartedAtNs > 0L) {
                (
                    nowNs -
                        sessionStartedAtNs
                ).coerceAtLeast(0L) /
                    1_000_000L
            } else {
                0L
            }

        val underruns =
            audio.underruns.toLong()

        val starvation =
            audio.prolongedStarvationEvents

        val concealed =
            audio.concealedUnderruns

        audioTickSeries.add(
            longArrayOf(
                elapsedMs,
                (
                    underruns -
                        audioTickLastUnderruns
                ).coerceAtLeast(0L),
                (
                    starvation -
                        audioTickLastStarvation
                ).coerceAtLeast(0L),
                (
                    concealed -
                        audioTickLastConcealed
                ).coerceAtLeast(0L),
                audio.queueDepth.toLong(),
                audio.bufferedMs
            )
        )

        audioTickLastUnderruns =
            underruns
        audioTickLastStarvation =
            starvation
        audioTickLastConcealed =
            concealed
    }


    // D-BASE-R4: session-relative time for a slow-event row, and the row
    // itself in the seven-column shape every existing reader expects.
    // D-BASE-P2. -1 when the event has not happened yet.
    private fun elapsedMsSinceSessionStart(
        atNs: Long
    ): Long {
        if (
            atNs <= 0L ||
            sessionStartedAtNs <= 0L
        ) {
            return -1L
        }

        return (
            atNs -
                sessionStartedAtNs
        ).coerceAtLeast(0L) /
            1_000_000L
    }


    private fun elapsedMsOf(
        event: DecoderSlowEvent
    ): Long {
        return if (sessionStartedAtNs > 0L) {
            (
                event.eventAtNs -
                    sessionStartedAtNs
            ).coerceAtLeast(0L) /
                1_000_000L
        } else {
            0L
        }
    }


    private fun slowEventRows(
        events: List<DecoderSlowEvent>
    ): JSONArray {
        val rows = JSONArray()

        for (event in events) {
            rows.put(
                JSONArray().apply {
                    put(elapsedMsOf(event))
                    put(event.receiveToDecodeMs)
                    put(event.feedDelayMs)
                    put(event.codecMs)
                    put(event.codecInFlight)
                    put(event.appQueueDepth)
                    put(event.outputGapMs)
                }
            )
        }

        return rows
    }


    private fun buildSessionReport():
        String {
        // D-BASE-R4 item 1: last chance to see a gap that is still open as
        // the report is written — BACK during a terminal stall lands here
        // with output stopped. Must run before snapshot(), so the
        // max_output_gap_ms the report carries already includes it.
        val outputAgeAtEndMs =
            decoder?.noteOutputStall(
                System.nanoTime()
            )
                ?: -1L

        val rtp =
            receiver?.snapshot()

        val dec =
            decoder?.snapshot()

        val audio =
            audioReceiver?.snapshot()

        val controller =
            controllerSender?.snapshot()

        if (
            rtp == null &&
            dec == null &&
            audio == null &&
            controller == null
        ) {
            return ""
        }

        val observedFec =
            (
                rtp?.fecParityPackets
                    ?: 0L
            ) >
                0L

        val reportFecEnabled =
            hostFecEnabled ||
                observedFec

        val reportFecGroupSize =
            if (
                hostFecGroupSize >
                0
            ) {
                hostFecGroupSize
            } else if (
                observedFec
            ) {
                8
            } else {
                0
            }

        val reportGopFrames =
            if (
                hostGopFrames >
                0
            ) {
                hostGopFrames
            } else if (
                observedFec
            ) {
                15
            } else {
                0
            }

        val reportBitrateKbps =
            if (
                hostVideoBitrateKbps >
                0
            ) {
                hostVideoBitrateKbps
            } else if (
                observedFec
            ) {
                7000
            } else {
                0
            }

        val nowNs =
            System.nanoTime()

        val durationMs =
            if (sessionStartedAtNs > 0L) {
                (
                    nowNs -
                        sessionStartedAtNs
                ).coerceAtLeast(0L) /
                    1_000_000L
            } else {
                0L
            }

        val root =
            JSONObject()

        root.put(
            "schema",
            // D-BASE-P8: v2 adds audio.arrival_holes and
            // audio.heartbeat_interval_ms; every v1 field is unchanged.
            "privyhub_native_decoder_session_v2"
        )
        root.put(
            "client_profiler_version",
            CLIENT_PROFILER_VERSION
        )
        // B238: which build and which device (a class, never a serial), and the debug properties set
        root.put("app_version", BuildIdentity.appVersion)
        root.put("app_version_code", BuildIdentity.appVersionCode)
        identityDeviceClass?.let { root.put("device_class", it) }
        root.put("screen", gameScreen)
        root.put("debug_properties", JSONObject(BuildIdentity.debugPropertiesFromSystem() as Map<*, *>))
        root.put(
            "duration_ms",
            durationMs
        )
        root.put(
            "host_alpha",
            hostAlphaVersion
        )
        root.put(
            "encoder_gop_frames",
            reportGopFrames
        )
        root.put(
            "encoder_bitrate_kbps",
            reportBitrateKbps
        )
        root.put(
            "fec_enabled",
            reportFecEnabled
        )
        root.put(
            "fec_group_size",
            reportFecGroupSize
        )
        root.put(
            "host_metadata_complete",
            hostMetadataComplete
        )
        root.put(
            "host_metadata_error",
            hostMetadataError
        )
        root.put(
            "capture_backend",
            hostCaptureBackend
        )
        root.put(
            "capture_description",
            captureDescription
        )
        root.put(
            "paused_frame_capture_status",
            pausedFrameCaptureStatus
        )
        root.put(
            "paused_frame_bytes",
            pausedFrameBytes
        )
        root.put(
            "paused_frame_width",
            pausedFrameWidth
        )
        root.put(
            "paused_frame_height",
            pausedFrameHeight
        )

        if (rtp != null) {
            root.put(
                "video",
                JSONObject().apply {
                    put("packets", rtp.packets)
                    put("bytes", rtp.bytes)
                    put(
                        "lost_packets",
                        rtp.lostPackets
                    )
                    put(
                        "lost_packets_in_resyncs",
                        rtp.lostPacketsInResyncs
                    )
                    put("frames", rtp.frames)
                    put(
                        "dropped_frames",
                        rtp.droppedFrames
                    )
                    put(
                        "robust_missing_packets",
                        rtp.robustMissingPackets
                    )
                    put(
                        "forward_gap_events",
                        rtp.forwardGapEvents
                    )
                    put(
                        "late_or_reordered_packets",
                        rtp.lateOrReorderedPackets
                    )
                    put(
                        "duplicate_highest_packets",
                        rtp.duplicateHighestPackets
                    )
                    put(
                        "max_forward_gap_packets",
                        rtp.maxForwardGapPackets
                    )
                    put(
                        "sequence_gap_au_drops",
                        rtp.sequenceGapAccessUnitDrops
                    )
                    put(
                        "incomplete_au_drops",
                        rtp.incompleteAccessUnitDrops
                    )
                    put(
                        "fec_parity_packets",
                        rtp.fecParityPackets
                    )
                    put(
                        "fec_parity_bytes",
                        rtp.fecParityBytes
                    )
                    put(
                        "fec_groups_received",
                        rtp.fecGroupsReceived
                    )
                    put(
                        "fec_recovered_packets",
                        rtp.fecRecoveredPackets
                    )
                    put(
                        "fec_recovered_marker_packets",
                        rtp.fecRecoveredMarkerPackets
                    )
                    put(
                        "fec_recovered_idr_packets",
                        rtp.fecRecoveredIdrPackets
                    )
                    put(
                        "fec_gap_holds",
                        rtp.fecGapHolds
                    )
                    put(
                        "fec_hold_timeouts",
                        rtp.fecHoldTimeouts
                    )
                    put(
                        "fec_max_hold_ms",
                        rtp.fecMaxHoldMs
                    )
                    put(
                        "fec_max_held_packets",
                        rtp.fecMaxHeldPackets
                    )
                    put(
                        "fec_unrecoverable_groups",
                        rtp.fecUnrecoverableGroups
                    )
                    put(
                        "ssrc_changes",
                        rtp.ssrcChanges
                    )
                    put(
                        "sequence_resyncs",
                        rtp.sequenceResyncs
                    )
                    put(
                        "largest_resync_jump_packets",
                        rtp.largestResyncJumpPackets
                    )
                    // C5a session totals.
                    put(
                        "idr_aus_rejected_waiting_for_idr",
                        rtp.idrAusRejectedWaitingForIdr
                    )
                    put(
                        "non_idr_aus_dropped_waiting_for_idr",
                        rtp.nonIdrAusDroppedWaitingForIdr
                    )
                    put(
                        "packets_dropped_waiting_for_idr",
                        rtp.packetsDroppedWaitingForIdr
                    )
                    put(
                        "resync_to_idr_ms",
                        rtp.resyncToIdrMs
                    )
                    put(
                        "max_resync_to_idr_ms",
                        rtp.maxResyncToIdrMs
                    )
                    put(
                        "first_clean_idr_ms",
                        rtp.firstCleanIdrMs
                    )
                    put(
                        "waiting_for_idr",
                        rtp.waitingForIdr
                    )
                    put(
                        "idr_frames",
                        rtp.idrFrames
                    )
                    put(
                        "max_frames_between_idr",
                        rtp.maxFramesBetweenIdr
                    )
                    put(
                        "current_frames_since_idr",
                        rtp.currentFramesSinceIdr
                    )
                    put(
                        "recent_fps",
                        recentVideoFps
                    )
                    put(
                        "recent_mbps",
                        recentVideoMbps
                    )
                }
            )

            // C3.L2b: elapsed_ms-anchored discontinuities and per-event
            // first-IDR-after-discontinuity context, so a reader can locate
            // an actuator cycle in the timeline without relying on the
            // whole-session cumulative counters above (ssrc_changes,
            // sequence_resyncs, max_resync_to_idr_ms) to attribute a moment.
            val discontinuities =
                receiver
                    ?.discontinuityEventsSnapshot()
                    .orEmpty()

            val discontinuityArray =
                JSONArray()

            for (event in discontinuities) {
                discontinuityArray.put(
                    JSONObject().apply {
                        put("elapsed_ms", event.elapsedMs)
                        put("type", event.type)
                        put("jump_packets", event.jumpPackets)
                    }
                )
            }

            root.put(
                "stream_discontinuities",
                discontinuityArray
            )
            root.put(
                "stream_discontinuity_capacity",
                64
            )

            val idrContexts =
                receiver
                    ?.firstIdrAfterDiscontinuityEventsSnapshot()
                    .orEmpty()

            val idrContextArray =
                JSONArray()

            for (event in idrContexts) {
                idrContextArray.put(
                    JSONObject().apply {
                        put("elapsed_ms", event.elapsedMs)
                        put("resync_to_idr_ms", event.resyncToIdrMs)
                        put("au_complete", event.auComplete)
                        put("au_fec_recovered", event.auFecRecovered)
                        put(
                            "au_fec_unrecoverable_group",
                            event.auFecUnrecoverableGroup
                        )
                        // C5a
                        put(
                            "rejected_idr_aus",
                            event.rejectedIdrAus
                        )
                        put(
                            "dropped_non_idr_aus",
                            event.droppedNonIdrAus
                        )
                    }
                )
            }

            root.put(
                "first_idr_after_discontinuity",
                idrContextArray
            )
            root.put(
                "first_idr_after_discontinuity_capacity",
                64
            )
        }

        if (dec != null) {
            root.put(
                "decoder",
                JSONObject().apply {
                    put(
                        "queued_frames",
                        dec.queuedFrames
                    )
                    put(
                        "rendered_frames",
                        dec.renderedFrames
                    )
                    put(
                        "dropped_frames",
                        dec.droppedFrames
                    )
                    put(
                        "queue_depth",
                        dec.queueDepth
                    )
                    put(
                        "max_queue_depth",
                        dec.maxQueueDepth
                    )
                    put(
                        "input_waits",
                        dec.inputWaits
                    )
                    put(
                        "queue_overflow_drops",
                        dec.queueOverflowDrops
                    )
                    put(
                        "stale_output_drops",
                        dec.staleOutputDrops
                    )
                    put(
                        "latest_feed_delay_ms",
                        dec.latestFeedDelayMs
                    )
                    put(
                        "max_feed_delay_ms",
                        dec.maxFeedDelayMs
                    )
                    put(
                        "latest_codec_ms",
                        dec.latestCodecMs
                    )
                    put(
                        "max_codec_ms",
                        dec.maxCodecMs
                    )
                    put(
                        "latest_rx_to_decode_ms",
                        dec.latestReceiveToDecodeMs
                    )
                    put(
                        "max_rx_to_decode_ms",
                        dec.maxReceiveToDecodeMs
                    )
                    put(
                        "timestamp_anomalies",
                        dec.timestampAnomalies
                    )
                    put(
                        "spike_20_ms",
                        dec.spike20ms
                    )
                    put(
                        "spike_50_ms",
                        dec.spike50ms
                    )
                    put(
                        "spike_80_ms",
                        dec.spike80ms
                    )
                    put(
                        "spike_250_ms",
                        dec.spike250ms
                    )
                    put(
                        "spike_500_ms",
                        dec.spike500ms
                    )
                    put(
                        "codec_in_flight",
                        dec.codecInFlight
                    )
                    put(
                        "max_codec_in_flight",
                        dec.maxCodecInFlight
                    )
                    put(
                        "latest_output_gap_ms",
                        dec.latestOutputGapMs
                    )
                    put(
                        "max_output_gap_ms",
                        dec.maxOutputGapMs
                    )
                    put(
                        "codec_name",
                        dec.codecName
                    )
                    put(
                        "hardware_accelerated",
                        dec.hardwareAccelerated
                    )
                    put(
                        "vendor_codec",
                        dec.vendorCodec
                    )
                    put(
                        "stale_output_ms",
                        decoder
                            ?.staleOutputThresholdMs()
                            ?: AvcLowLatencyDecoder
                                .DEFAULT_STALE_OUTPUT_MS
                    )
                    put(
                        "rx_to_output_histogram_ms",
                        JSONArray(
                            decoder
                                ?.rxToOutputHistogramSnapshot()
                                .orEmpty()
                        )
                    )
                    put(
                        "rx_to_output_histogram_bucket_ms",
                        AvcLowLatencyDecoder
                            .RX_TO_OUTPUT_BUCKET_MS
                    )
                    put(
                        "low_latency_enabled",
                        dec.lowLatencyEnabled
                    )
                }
            )

            // C3.L2b: the predecessor's single 128-entry ring evicted the
            // oldest row regardless of cause, so an actuator cycle's rows
            // were indistinguishable from ordinary play and were discarded
            // by it (C3.L2a E1). The decoder now keeps two segments; this
            // report merges them back into one chronological array so the
            // shape and columns stay exactly what earlier tooling expects,
            // while the marked segment's presence is what keeps a cycle's
            // rows from being silently evicted by later ordinary spikes.
            val markedDecoderEvents =
                decoder
                    ?.markedSlowEventsSnapshot()
                    .orEmpty()

            val recentDecoderEvents =
                decoder
                    ?.slowEventsSnapshot()
                    .orEmpty()

            val decoderEvents =
                (markedDecoderEvents + recentDecoderEvents)
                    .sortedBy { it.eventAtNs }

            val events =
                JSONArray()

            for (event in decoderEvents) {
                val elapsedMs =
                    if (sessionStartedAtNs > 0L) {
                        (
                            event.eventAtNs -
                                sessionStartedAtNs
                        ).coerceAtLeast(0L) /
                            1_000_000L
                    } else {
                        0L
                    }

                events.put(
                    JSONArray().apply {
                        put(elapsedMs)
                        put(
                            event.receiveToDecodeMs
                        )
                        put(
                            event.feedDelayMs
                        )
                        put(event.codecMs)
                        put(
                            event.codecInFlight
                        )
                        put(
                            event.appQueueDepth
                        )
                        put(
                            event.outputGapMs
                        )
                    }
                )
            }

            root.put(
                "slow_event_columns",
                JSONArray(
                    listOf(
                        "elapsed_ms",
                        "rx_to_decode_ms",
                        "feed_delay_ms",
                        "codec_ms",
                        "codec_in_flight",
                        "app_queue_depth",
                        "output_gap_ms"
                    )
                )
            )
            root.put(
                "slow_events_ge_50_ms",
                events
            )
            root.put(
                "slow_event_retained",
                decoderEvents.size
            )
            // CL-B1: the total of the two segments (was a literal 128,
            // which the rings' growth would have made wrong).
            root.put(
                "slow_event_capacity",
                AvcLowLatencyDecoder.MAX_MARKED_SLOW_EVENTS +
                    AvcLowLatencyDecoder.MAX_RECENT_SLOW_EVENTS
            )
            root.put(
                "slow_event_retained_marked",
                markedDecoderEvents.size
            )
            root.put(
                "slow_event_capacity_marked",
                AvcLowLatencyDecoder.MAX_MARKED_SLOW_EVENTS
            )
            root.put(
                "slow_event_retained_recent",
                recentDecoderEvents.size
            )
            root.put(
                "slow_event_capacity_recent",
                AvcLowLatencyDecoder.MAX_RECENT_SLOW_EVENTS
            )

            // D-BASE-R4 item 1. A gap that never ended has no closing
            // frame, so it is not in the arrays above and its columns for
            // receive-to-output, feed delay and codec time read -1. It is
            // emitted on its own key, explicitly flagged, so a reader can
            // tell it from a gap that ended.
            val terminalEvent =
                decoder
                    ?.terminalSlowEventSnapshot()

            root.put(
                "output_age_at_end_ms",
                outputAgeAtEndMs
            )

            root.put(
                "terminal_slow_event",
                if (terminalEvent == null) {
                    JSONObject.NULL
                } else {
                    JSONObject().apply {
                        put("terminal", true)
                        put(
                            "elapsed_ms",
                            elapsedMsOf(terminalEvent)
                        )
                        put(
                            "rx_to_decode_ms",
                            terminalEvent.receiveToDecodeMs
                        )
                        put(
                            "feed_delay_ms",
                            terminalEvent.feedDelayMs
                        )
                        put(
                            "codec_ms",
                            terminalEvent.codecMs
                        )
                        put(
                            "codec_in_flight",
                            terminalEvent.codecInFlight
                        )
                        put(
                            "app_queue_depth",
                            terminalEvent.appQueueDepth
                        )
                        put(
                            "output_gap_ms",
                            terminalEvent.outputGapMs
                        )
                    }
                }
            )

            // D-BASE-R4 item 2. Worst-of-session, so the events that matter
            // most survive the two rolling segments. Same seven columns.
            // The terminal gap joins the by-gap list, which is what keeps
            // its maximum equal to max_output_gap_ms.
            val topGapEvents =
                (
                    decoder
                        ?.topGapSlowEventsSnapshot()
                        .orEmpty() +
                        listOfNotNull(terminalEvent)
                )
                    .sortedByDescending {
                        it.outputGapMs
                    }
                    .take(
                        AvcLowLatencyDecoder.MAX_TOP_SLOW_EVENTS
                    )

            val topLatencyEvents =
                decoder
                    ?.topLatencySlowEventsSnapshot()
                    .orEmpty()

            root.put(
                "slow_events_top_gap",
                slowEventRows(topGapEvents)
            )
            root.put(
                "slow_event_retained_top_gap",
                topGapEvents.size
            )
            root.put(
                "slow_event_capacity_top_gap",
                AvcLowLatencyDecoder.MAX_TOP_SLOW_EVENTS
            )
            root.put(
                "slow_events_top_latency",
                slowEventRows(topLatencyEvents)
            )
            root.put(
                "slow_event_retained_top_latency",
                topLatencyEvents.size
            )
            root.put(
                "slow_event_capacity_top_latency",
                AvcLowLatencyDecoder.MAX_TOP_SLOW_EVENTS
            )
        }

        // D-BASE-T1 piece 1: both ends' temperatures in one report. The
        // host half arrives through host metadata; this is the onn's.
        thermalSampler?.let { sampler ->
            root.put(
                "thermal",
                sampler.reportJson()
            )
        }

        if (audio != null) {
            root.put(
                "audio",
                JSONObject().apply {
                    put("packets", audio.packets)
                    put(
                        "lost_packets",
                        audio.lostPackets
                    )
                    put(
                        "pcm_bytes",
                        audio.pcmBytes
                    )
                    put(
                        "write_errors",
                        audio.writeErrors
                    )
                    put(
                        "stale_drops",
                        audio.staleDrops
                    )
                    put(
                        "queue_depth",
                        audio.queueDepth
                    )
                    put(
                        "max_queue_depth",
                        audio.maxQueueDepth
                    )
                    put(
                        "track_buffer_frames",
                        audio.trackBufferFrames
                    )
                    put(
                        "buffered_ms",
                        audio.bufferedMs
                    )
                    put(
                        "underruns",
                        audio.underruns
                    )
                    put(
                        "low_latency_mode",
                        audio.lowLatencyMode
                    )
                    put(
                        "concealed_loss_packets",
                        audio.concealedLossPackets
                    )
                    put(
                        "concealed_underruns",
                        audio.concealedUnderruns
                    )
                    put(
                        "prolonged_starvation_events",
                        audio.prolongedStarvationEvents
                    )

                    // D-BASE-P8: every arrival gap over 15 ms (last
                    // 4,000), with where the heartbeat and client-health
                    // senders were when it opened.
                    audioReceiver
                        ?.arrivalHolesJson()
                        ?.let {
                            put(
                                "arrival_holes",
                                it
                            )
                        }
                    put(
                        "heartbeat_interval_ms",
                        heartbeatIntervalMs
                    )
                    put(
                        "smooth_latency_trims",
                        audio.smoothLatencyTrims
                    )

                    // D-BASE-P2 / P2a diagnostics.
                    put(
                        "startup_wait_ms",
                        audioReceiver
                            ?.startupWaitMs()
                            ?: -1L
                    )
                    put(
                        "startup_wait_timed_out",
                        audioReceiver
                            ?.startupWaitTimedOut()
                            ?: false
                    )
                    put(
                        "first_write_elapsed_ms",
                        elapsedMsSinceSessionStart(
                            audioReceiver
                                ?.firstWriteAtNs()
                                ?: 0L
                        )
                    )
                    put(
                        "first_video_output_elapsed_ms",
                        elapsedMsSinceSessionStart(
                            decoder
                                ?.firstOutputAtNs()
                                ?: 0L
                        )
                    )
                    put(
                        "tick_series_columns",
                        JSONArray(
                            listOf(
                                "elapsed_ms",
                                "underruns_delta",
                                "starvation_delta",
                                "concealed_delta",
                                "queue_depth",
                                "buffered_ms"
                            )
                        )
                    )
                    put(
                        "tick_series_capacity",
                        AUDIO_TICK_SERIES_CAPACITY
                    )
                    put(
                        "tick_series",
                        JSONArray().apply {
                            for (row in audioTickSeries) {
                                put(
                                    JSONArray().apply {
                                        for (v in row) {
                                            put(v)
                                        }
                                    }
                                )
                            }
                        }
                    )
                    put(
                        "crossfaded_packets",
                        audio.crossfadedPackets
                    )
                    put(
                        "max_queue_residence_ms",
                        audio.maxQueueResidenceMs
                    )
                    put(
                        "avg_queue_residence_ms",
                        audio.avgQueueResidenceMs
                    )
                    put(
                        "queue_target_packets",
                        audio.queueTargetPackets
                    )
                    put(
                        "queue_capacity_packets",
                        audio.queueCapacityPackets
                    )
                    put(
                        "queue_cushion_source",
                        audio.queueCushionSource
                    )
                    put(
                        "cushion_applied_before_first_pcm",
                        audio.cushionAppliedBeforeFirstPcm
                    )
                    // D-BASE-P10
                    put(
                        "redundancy_copies",
                        audio.redundancyCopies
                    )
                    put(
                        "redundancy_offset_packets",
                        audio.redundancyOffsetPackets
                    )
                    put(
                        "redundancy_source",
                        audio.redundancySource
                    )
                    put(
                        "duplicates_dropped",
                        audio.duplicatesDropped
                    )
                    put(
                        "recovered_by_duplicate",
                        audio.recoveredByDuplicate
                    )
                    put(
                        "late_unplaced",
                        audio.lateUnplaced
                    )
                    put(
                        "sequence_gap_packets",
                        audio.sequenceGapPackets
                    )
                    put(
                        "sequence_gap_histogram",
                        JSONObject().apply {
                            val labels =
                                arrayOf("1", "2", "3", "4-7", "8+")

                            for (i in labels.indices) {
                                put(
                                    labels[i],
                                    audio.sequenceGapHistogram[i]
                                )
                            }
                        }
                    )
                    put(
                        "startup_prefill_ms",
                        audio.startupPrefillMs
                    )
                    // CL-B4: the codec; with "opus" the loss counters
                    // above count Opus frames (frame_samples each).
                    put(
                        "codec",
                        audio.codec
                    )
                    if (audio.codec == "opus") {
                        put(
                            "opus",
                            JSONObject().apply {
                                put("frame_samples", audio.opusFrameSamples)
                                put("frames_decoded", audio.opusFramesDecoded)
                                put("frames_abandoned", audio.opusFramesAbandoned)
                                put("decode_errors", audio.opusDecodeErrors)
                                put("drain_timeouts", audio.opusDrainTimeouts)
                                put("format_errors", audio.opusFormatErrors)
                                put("max_held_frames", audio.opusMaxHeldFrames)
                                put("decode_avg_us", audio.opusDecodeAvgUs)
                                put("decode_max_us", audio.opusDecodeMaxUs)
                                put("decoder", audio.opusDecoder)
                                put("copy_offset_frames", audio.opusCopyOffsetFrames)
                                // CL-B5: the decode thread's queue
                                put("decode_queue_depth_max", audio.opusDecodeQueueDepthMax)
                                put("decode_queue_wait_max_us", audio.opusDecodeQueueWaitMaxUs)
                                put("decode_queue_drops", audio.opusDecodeQueueDrops)
                                put("decode_failures", audio.opusDecodeFailures)
                                // CL-B7P: only when not today's drain
                                if (audio.opusDecodeMode.isNotEmpty()) {
                                    put("decode_mode", audio.opusDecodeMode)
                                }
                            }
                        )
                    }
                }
            )
        }

        if (controller != null) {
            root.put(
                "controller",
                JSONObject().apply {
                    put(
                        "packets_sent",
                        controller.packetsSent
                    )
                    put(
                        "send_errors",
                        controller.sendErrors
                    )
                    put(
                        "motion_events",
                        controller.motionEvents
                    )
                }
            )
        }

        // B7: the stall signal's threshold and counts (null = today: no key)
        stallMonitor?.let { m ->
            root.put("stall_signal_ms", m.thresholdMs)
            root.put("stall_signal_stalls_sent", m.stallsSent)
            root.put("stall_signal_ends_sent", m.endsSent)
        }

        // B14: the link notice's count and last reasons (null = today: no key)
        linkNotice?.let { n ->
            root.put("link_notice_shown", n.shownCount)
            root.put("link_notice_last_reasons", n.lastReasons)
        }

        // B11: the self-restart's cause (null = today: no key)
        restartGuard?.lastCause?.let { c -> root.put("restart_cause", JSONObject(c)) }
        // B32: the hold's counters (null = today: no key)
        surfaceHold?.let { h -> root.put("surface_hold", JSONObject(h.reportFields())) }
        // B312: the in-app cost properties used (no key on tonight's build)
        if (InAppCost.used.isNotEmpty()) root.put("inapp_cost", JSONObject(InAppCost.used as Map<*, *>))
        // B307: the returns to a running stream and how each ended (no key before the first return)
        if (resumeWatch.returns > 0L || resumeWatch.stuckInPlay > 0L) root.put("resume_watch", JSONObject(resumeWatch.reportFields() as Map<*, *>))
        if (decoderProp) root.put("decoder_forced", "software")   // B330
        // B326: the pad's motion asked unbuffered (no key without the property)
        if (padUnbuffered) root.put("pad_unbuffered", padUnbufferedAsked)
        // B323: a start that waited for the old stream's end (no key when it went at once)
        if (cleanStartWaitedMs > 0L || cleanStartAtBound) root.put("clean_start", JSONObject()
            .put("waited_ms", cleanStartWaitedMs).put("at_bound", cleanStartAtBound))

        // B34: the slot map (null = today: no key)
        padSlots?.let { s ->
            root.put("pad_slots_mode", "stable")
            root.put("pad_slots", s.toJson())
        }
        // B41: the prompt's claims and the title's players (null = today: no key)
        playerPrompt?.let { p ->
            root.put("players", p.players)
            root.put("pad_claims", p.claimsJson())
            // B54: hold-to-join's count, the relaunches and the session's ports
            root.put("join", "hold")
            root.put("players_joined", p.joined)
            root.put("relaunches", p.relaunchesJson())
            root.put("ports_set", p.ports.toJson())
        }

        // B16: the fast ready's releases (null = today: no key)
        fastReady?.let { f ->
            root.put("fast_ready_releases", f.releases)
            root.put("fast_ready_frame_to_post_ms", f.lastFrameToPostMs)
        }

        // B22: the fast restart's release (null = today: no key)
        restartFast?.let { r ->
            root.put("restart_fast_released_by", r.releasedBy)
            root.put("restart_fast_response_to_switch_ms", r.responseToSwitchMs)
            root.put("restart_fast_switch_to_release_ms", r.switchToReleaseMs)
            root.put("restart_fast_response_to_release_ms", r.responseToReleaseMs)
            root.put("restart_fast_report_wait_ms", r.reportWaitMs)
            root.put("restart_fast_gate_resets", r.gateResets)
            root.put("restart_fast_gate_last_reset", r.gateLastReset)
        }

        // B247: the display's active mode, and whether it changed in the session
        noteDisplayMode()
        displayModeLog.report()?.let { root.put("display_mode", it) }

        // B288: the path chosen at the start and why (null = today: no key)
        overlayChoice?.let { c ->
            root.put("path", c.path)
            root.put("path_why", c.why)
            root.put("overlay_decided_by", overlayDecided.why)   // B303: "property" or "setting"
            if (c.path == "overlay_in_app") root.put("overlay_conn", OverlayRuntime.conn())
            overlayConnAtStart?.let { root.put("overlay_conn_start", it) }   // B299
            overlayConnSaid?.let {   // B421: as the health beat and a movie's report say it
                root.put("conn_in_use", it.word); root.put("conn_decided_by", it.decidedBy); root.put("conn_why", it.why)
            }
            if (c.path == "overlay_in_app") {   // B329: the network's changes told in this stream, the path's pings
                root.put("overlay_net_changes", OverlayRuntime.netChangesTold - netChangesAtStart)
                root.put("overlay_net_kinds", OverlayRuntime.netKindsLine())
                root.put("overlay_path_held", OverlayRuntime.pathHeld)
                root.put("overlay_path_pings", OverlayRuntime.statusNumber("path_pings"))
                root.put("overlay_path_ping_fails", OverlayRuntime.statusNumber("path_ping_fails"))
            }
        }
        // B391 (queue DF): the device's health block (debug.privyhub.device_health=0, or not installed: no key)
        DeviceHealthAndroid.blockForReport()?.let { root.put("device_health", it) }
        // B292: the last in-app start's failure code, in the next report (null = none, or the property absent)
        if (overlayChoice != null) OverlayRuntime.takeLastFailure()?.let { root.put("overlay_fail", it) }

        // B243: the time between frames shown (null: no key); B261: on unless the property is 0, and why
        shownPace?.let { sp -> root.put("shown_pace", sp.report()) }
        root.put("shown_pace_why", shownPaceChoice.why)
        root.put("shown_pace_on", shownPace != null)

        // B252: frames released on the display's beat (null = today: no key)
        framePace?.let { fp ->
            val ms = if (sessionStartedAtNs > 0L) (System.nanoTime() - sessionStartedAtNs) / 1_000_000L else 0L
            root.put("frame_pace", fp.report(framePaceRefreshHz, ms))
        }
        // B301: every frame between received and shown, named, so the report adds up (FrameLedger)
        // B321: summed over the stream's decoders (a decoder rebuilt by Home and back no longer leaves -778)
        synchronized(this) { FrameLedger.across(closedLedger, decoder?.ledger(), lastPacerLedger) to ledgerDecoders }
            .let { (c, n) ->
                if (c != null) root.put("frame_ledger", JSONObject(FrameLedger.terms(c).also { it["decoders"] = n + (if (decoder != null) 1L else 0L) } as Map<*, *>))
            }
        // B261: the value used (0 = off) and why ("default: tv", "default: handheld", "property"), as the guard's
        root.put("frame_pace_target", if (framePace != null) framePaceChoice.target ?: 0 else 0)
        root.put("frame_pace_why", framePaceChoice.why)

        // B234: press timing (null = today: no key)
        pressTiming?.let { pt ->
            pt.controlRoundTripMs = clientHealthControlRoundTripMs
            root.put("press_timing", pt.report())
        }
        // B261: on unless the property is 0, and why
        root.put("press_timing_why", pressTimingChoice.why)
        root.put("press_timing_on", pressTiming != null)

        // B10: the loss guard's mode and counters; B244: and why ("property", "default: tv", "default: handheld")
        root.put("loss_guard_why", lossGuardChoice.why)
        if (lossGuard == null) root.put("loss_guard_mode", "off")
        lossGuard?.let { g ->
            root.put("loss_guard_mode", g.mode.wire)
            root.put("frames_after_dropped_reference", g.framesAfterDroppedReference.get())
            root.put("loss_guard_episodes", g.episodes.get())
            root.put("loss_guard_frames_held", g.framesHeld.get())
            root.put("loss_guard_timeouts", g.timeouts.get())
            root.put("loss_guard_max_wait_ms", g.maxWaitObservedMs.get())
            root.put("loss_guard_max_hold_ms", g.maxHoldObservedMs.get())   // B29: the hold's own length
            root.put("keyframe_requests_sent", g.requestsSent.get())
        }

        // B5: the lock asked and whether the platform held it (null = today: no key)
        streamWifiLock?.let { lock ->
            root.put("wifi_lock_mode", lock.mode.wire)
            root.put("wifi_lock_held", lock.heldAtFirstAcquire ?: false)
        }

        // G6-HM3: the handheld activity's keys (a no-op here: no key added)
        putHandheldReport(root)

        return root.toString()
    }


    // D-BASE-R2, piece 2. A terminal stall leaves nothing behind today:
    // the client stops posting and the report is never written, so the host
    // cannot tell a stall from a clean exit. This posts a small fixed
    // payload every HEARTBEAT_INTERVAL_MS while a session is open. Purely a
    // trace: the companion appends it to a log and exposes the newest one.
    // Nothing acts on it — automatic recovery is a separate, unauthorized
    // item. Failures are swallowed, like every other diagnostic post here.
    // D-BASE-T1. Three fields, URL-encoded, omitted individually when the
    // device does not report them — an absent field is the finding, and a
    // substitute number would not be.
    // B7: the stall signal's monitor, only with debug.privyhub.stall_signal=<1|ms> (null = today).
    private val stallMonitor: StallMonitor? by lazy { StallSignalFlag.fromSystem()?.let { StallMonitor(it) } }

    // B7: what the player sees: the output's age, the frame id, the recovery gate (read by the controller thread).
    private fun stallInputs(): StallInputs =
        StallInputs(
            outputAgeMs = decoder?.lastOutputAgeMs() ?: -1L,
            renderedFrames = decoder?.renderedFrameCount() ?: 0L,
            inGate = recoveryActive && !gameplayReleased,
            released = gameplayReleased || recoveryActive,
            holdingAgeMs = lossGuard?.holdingAgeMs() ?: -1L,   // B29: a guard hold is not a stall (null guard = today)
        )

    // B14: the link notice, only with debug.privyhub.link_notice=1 (null = today); its own sampler if link_report=0.
    private val linkNotice: LinkNotice? by lazy { if (LinkNoticeFlag.fromSystem()) LinkNotice() else null }
    private val noticeSampler: LinkSampler? by lazy {
        if (linkNotice != null && linkSampler == null) LinkSampler({ readWifi(applicationContext) }) else null
    }
    private var noticeView: TextView? = null

    // B14: one evaluation per UI tick; the view and the diagnostics page's line follow the transitions
    private fun tickLinkNotice(n: LinkNotice) {
        if (!sessionStarted) return
        val s = (linkSampler ?: noticeSampler)?.current()
        when (val ev = n.update(s, System.nanoTime() / 1_000_000L)) {
            is LinkNotice.Event.Shown -> {
                noticeView?.text = ev.text
                noticeView?.visibility = View.VISIBLE
                LinkNoticeStatus.lastText = ev.text
                LinkNoticeStatus.lastShownAtMs = System.currentTimeMillis()
                LinkNoticeStatus.showing = true
            }
            LinkNotice.Event.Cleared -> {
                noticeView?.visibility = View.GONE
                LinkNoticeStatus.showing = false
            }
            null -> {}
        }
    }

    // B16: the recovery gate's ready at the first decodable frame, only with the host's fast ready (null = today).
    @Volatile
    private var fastReady: FastReady? = null

    private val fastReadyTick: Runnable by lazy {
        object : Runnable {
            override fun run() {
                val f = fastReady ?: return
                if (!sessionStarted || stopping || !recoveryActive || gameplayReleased) return
                if (f.tick(fastReadyInputs())) {
                    requestGameplayRelease()
                    return
                }
                uiHandler.postDelayed(this, 50L)
            }
        }
    }

    // B22: a guarded restart's release at the new stream's first fresh frame, only with the host's key (null = today).
    @Volatile
    private var restartFast: RestartFast? = null

    private val restartFastTick: Runnable by lazy {
        object : Runnable {
            override fun run() {
                val r = restartFast ?: return
                if (!sessionStarted || stopping || gameplayReleased) return
                if (r.tick(restartFastInputs(r))) {
                    requestGameplayRelease()
                    return
                }
                if (r.releasedBy == "none") uiHandler.postDelayed(this, 50L)
            }
        }
    }

    private fun restartFastInputs(r: RestartFast): RestartFastInputs {
        val rtp = receiver?.snapshot()
        return RestartFastInputs(
            released = gameplayReleased,
            requestInFlight = releaseRequestInFlight,
            hostMetadataComplete = hostMetadataComplete,
            ssrcChanges = rtp?.ssrcChanges ?: 0L,
            waitingForIdr = rtp?.waitingForIdr ?: true,
            renderedFrames = decoder?.renderedFrameCount() ?: 0L,
            outputAgeMs = decoder?.lastOutputAgeMs() ?: -1L,
            reportDone = r.reportDone,
        )
    }

    private fun fastReadyInputs(): FastReadyInputs =
        FastReadyInputs(
            recoveryActive = recoveryActive,
            released = gameplayReleased,
            requestInFlight = releaseRequestInFlight,
            hostMetadataComplete = hostMetadataComplete,
            waitingForIdr = receiver?.snapshot()?.waitingForIdr ?: true,
            renderedFrames = decoder?.renderedFrameCount() ?: 0L,
            outputAgeMs = decoder?.lastOutputAgeMs() ?: -1L,
        )

    // B11: the self-restart guard, only with debug.privyhub.restart_guard=1 (null = today).
    private val restartGuard: RestartGuard? by lazy { if (RestartGuardFlag.fromSystem()) RestartGuard() else null }

    // B34: stable player slots, gamepads only, with debug.privyhub.pad_slots=stable (null = today); one per process
    // B41: the player prompt implies stable slots under it
    private val padSlots: PadSlots? by lazy {
        if (PadSlotsFlag.fromSystem() || PlayerPromptFlag.fromSystem()) PadSlotsProcess.slots else null
    }
    private fun padSlotsQuery(): String =
        padSlots?.let { "&pad_slots=" + URLEncoder.encode(it.mapString(), "UTF-8") } ?: ""

    // B41: the player prompt, with debug.privyhub.player_prompt=1 (null = today)
    private val playerPrompt: PlayerPrompt? by lazy {
        if (PlayerPromptFlag.fromSystem()) padSlots?.let { PlayerPrompt(it, PrefsPlayerChoiceStore(this)) } else null
    }
    private var promptView: TextView? = null
    // B67: the N64 layout card (once per onn; null with the prompt off) and the start gate's re-arm (B65)
    private var n64CardView: TextView? = null
    private var n64CardTop = false     // B72 (a)
    private val startGateRearm = StartGateRearm(StartGateRearm.fromSystem())
    // B70: the touchpad / mouse consumed and the onn's pointer hidden in a game (pointer_hide=0 = today)
    private val pointerGuard = PointerGuard(PointerGuard.fromSystem())
    private var pointerRoot: View? = null
    private val pointerHost = object : PointerGuard.Host {
        override fun hideIcon() {
            val icon = PointerIcon.getSystemIcon(this@NativeStreamActivity, PointerIcon.TYPE_NULL)
            fun walk(v: View) {
                v.pointerIcon = icon
                if (v is android.view.ViewGroup) for (i in 0 until v.childCount) walk(v.getChildAt(i))
            }
            pointerRoot?.let { walk(it) }
            window.decorView.pointerIcon = icon
        }
        override fun requestCapture() {
            if (android.os.Build.VERSION.SDK_INT < 26) return
            pointerRoot?.let { r ->
                r.setOnCapturedPointerListener { _, _ -> true }
                window.decorView.setOnCapturedPointerListener { _, _ -> true }
                r.requestPointerCapture()
            }
        }
        override fun releaseCapture() {
            if (android.os.Build.VERSION.SDK_INT < 26) return
            pointerRoot?.releasePointerCapture()
        }
    }
    private var promptBadgeView: TextView? = null
    private fun promptClaimsQuery(): String =
        playerPrompt?.let { "&pad_claims=" + URLEncoder.encode(it.claimsString(), "UTF-8") } ?: ""
    // B54: hold-to-join's count for the host (every start and heartbeat)
    private fun promptJoinedQuery(n: Int? = playerPrompt?.joined): String = n?.let { "&players_joined=$it" } ?: ""
    private val promptTick = object : Runnable {
        override fun run() {
            playerPrompt?.let { p ->
                val now = System.nanoTime() / 1_000_000L
                val connected = connectedPadDevices()
                p.tick(now, connected)
                // B54: a hold that needs more ports: the multitap relaunch, at once
                p.takeRelaunchRequest()?.let { n -> startRelaunch(n) }
                val v = p.view(now, connected)
                promptView?.let { t -> t.text = v.prompt ?: ""; t.visibility = if (v.prompt != null) View.VISIBLE else View.GONE }
                promptBadgeView?.let { t -> t.text = v.badge ?: ""; t.visibility = if (v.badge != null) View.VISIBLE else View.GONE }
                // B54: every 50 ms while a pad is holding (the join lands 500-550 ms after the press), else 200 ms
                uiHandler.postDelayed(this, if (p.holdPending()) PlayerPrompt.TICK_HOLD_MS else PlayerPrompt.TICK_MS)
            }
        }
    }

    // B54: the multitap relaunch (only from the prompt's request; null prompt = never). The gate is re-entered as the
    // link recovery's (nothing torn down, the last frame kept), with no desync post and no release until the host's
    // answer; then the new encoder's frames pass the gate and the ready resumes the relaunched core.
    @Volatile
    private var relaunchActive = false
    private var relaunchPlayers = PlayerPrompt.MAX_PLAYERS

    private fun startRelaunch(players: Int) {
        val p = playerPrompt ?: return
        val host = intent.getStringExtra(EXTRA_COMPANION_HOST)?.trim().orEmpty()
        if (host.isBlank()) {
            p.onRelaunchResult(false, null, null, null, System.nanoTime() / 1_000_000L, connectedPadDevices())
            return
        }
        relaunchActive = true
        relaunchPlayers = players
        recoveryActive = true
        desyncPostedForEpisode = true
        gameplayReleased = false
        stabilizationFailed = false
        releaseRequestInFlight = false
        stabilizationBaselineSet = false
        stabilizationCleanTicks = 0
        stabilizationStartedAtNs = System.nanoTime()
        stabilizationPhase = "Setting up $players players"
        streamState = "Reconnecting"
        publishStreamStatus()
        updateStabilizationOverlay()
        thread(start = true, isDaemon = true, name = "PrivyHub-Relaunch-Ports") {
            var ok = false
            var ports: PortsSet? = null
            var state: String? = null
            var totalMs: Long? = null
            try {
                val json = JSONObject(httpPost("http://$host:$CONTROL_PORT" +
                    "/plugins/games/native-stream-relaunch-ports?players=$players" + promptJoinedQuery(),
                    readTimeoutMs = RELAUNCH_READ_TIMEOUT_MS))
                ok = json.optBoolean("ok", false)
                ports = json.optJSONObject("ports_set")?.let { PortsSet.parse(it) }
                json.optJSONObject("relaunch")?.let { r ->
                    state = r.optString("state", "").ifEmpty { null }
                    totalMs = r.optLong("total_ms", -1L).takeIf { it >= 0L }
                }
            } catch (_: Exception) {
                ok = false
            }
            runOnUiThread {
                p.onRelaunchResult(ok, ports, state, totalMs, System.nanoTime() / 1_000_000L, connectedPadDevices())
                relaunchActive = false
                stabilizationStartedAtNs = System.nanoTime()
                stabilizationBaselineSet = false
                stabilizationCleanTicks = 0
                stabilizationPhase = "Reconnecting"
                publishStreamStatus()
                updateStabilizationOverlay()
            }
        }
    }

    // B11: the old session's report and stop, posted at a self-restart (the guard's transport)
    private fun postRestartReport(host: String, report: String) {
        httpPostBody("http://$host:$CONTROL_PORT" + DecoderReportUpload.PATH, DecoderReportUpload.encode(report),
            DecoderReportUpload.CONTENT_TYPE)
    }

    private fun postRestartStop(host: String) {
        httpPost("http://$host:$CONTROL_PORT" + "/plugins/games/native-stream-stop")
    }

    // B10: the loss guard, only with debug.privyhub.loss_guard=<1|count> (null = today).
    // B247: the display's active mode (width, height, refresh rate) over the session; a failed read notes nothing
    private val displayModeLog = DisplayModeLog()

    @Suppress("DEPRECATION")
    private fun noteDisplayMode() {
        try {
            val m = windowManager.defaultDisplay?.mode ?: return
            displayModeLog.note(m.physicalWidth, m.physicalHeight, m.refreshRate)
        } catch (_: Throwable) {
        }
    }

    // B244: the default by device class: not set, off on "tv" (no object: as the onn's builds since 10-29), on elsewhere
    private val lossGuardChoice: LossGuardFlag.Choice by lazy { LossGuardFlag.chooseFromSystem(identityDeviceClass) }
    private val lossGuard: LossGuard? by lazy { lossGuardChoice.mode?.let { LossGuard(it) } }
    // B234: press timing; B261: on by default on both classes, debug.privyhub.press_timing=0 off (null: no stamp,
    // no hook, no report object)
    private val pressTimingChoice: MeasureDefault.Choice by lazy { MeasureDefault.chooseFromSystem(PressTiming.PROPERTY) }
    private val pressTiming: PressTiming? by lazy { PressTiming.fromChoice(pressTimingChoice) }
    // B243: shown pace; B261: on by default on both classes, debug.privyhub.shown_pace=0 off (null: no hook, no
    // report object, no heartbeat field)
    private val shownPaceChoice: MeasureDefault.Choice by lazy { MeasureDefault.chooseFromSystem(ShownPace.PROPERTY) }
    @Suppress("DEPRECATION")
    private val shownPace: ShownPace? by lazy { ShownPace.fromChoice(shownPaceChoice) { windowManager.defaultDisplay.refreshRate } }
    // B277: the video receive socket's drops per heartbeat, only while shown pace measures (null = today)
    private val socketDrops: SocketDrops? by lazy { if (shownPace != null) SocketDrops(VIDEO_PORT, android.os.Process.myUid()) else null }

    // B252: debug.privyhub.frame_pace=<1-4> (absent = today: null, frames released the moment they are decoded, no key)
    @Suppress("DEPRECATION")
    private val framePaceRefreshHz: Float by lazy {
        (try { windowManager.defaultDisplay.refreshRate } catch (_: Throwable) { 60f }).let { if (it in 20f..240f) it else 60f }
    }
    // B261: the target by device class (one refresh on "tv", off on "handheld"); the property set still decides
    private val framePaceChoice: FramePace.Companion.Choice by lazy { FramePace.chooseFromSystem(identityDeviceClass) }
    private val vsyncGrid: VsyncGrid? by lazy {
        framePaceChoice.target?.let { VsyncGrid((1_000_000_000.0 / framePaceRefreshHz).toLong()) }
    }
    private val framePace: FramePace<AvcLowLatencyDecoder.PacedFrame>? by lazy {
        vsyncGrid?.let { g -> framePaceChoice.target?.let { FramePace(it, g.periodNs) } }
    }
    @Volatile
    private var vsyncWatching = false

    /** B252: the main thread's Choreographer writes each vsync's time into the grid while the activity lives. */
    private fun startVsyncWatch() {
        val grid = vsyncGrid ?: return
        runOnUiThread {
            if (!vsyncWatching) {
                vsyncWatching = true
                val ch = android.view.Choreographer.getInstance()
                ch.postFrameCallback(object : android.view.Choreographer.FrameCallback {
                    override fun doFrame(frameTimeNanos: Long) {
                        grid.noteVsync(frameTimeNanos)
                        if (!isFinishing && !isDestroyed) ch.postFrameCallback(this) else vsyncWatching = false
                    }
                })
            }
        }
    }

    /** B251: the panel's render times (with shown pace); B252: the pacer (with frame_pace). Both null = nothing. */
    private fun attachPanelAndPace(d: AvcLowLatencyDecoder) {
        shownPace?.let { sp ->
            d.onShownPts = { p, t -> sp.onReleased(p, t) }
            d.watchPanel(Handler(Looper.getMainLooper())) { p, t -> sp.onPanel(p, t) }
        }
        framePace?.let { fp ->
            d.vsyncGrid = vsyncGrid
            d.framePace = fp
            startVsyncWatch()
        }
    }

    // B5: the stream's Wi-Fi lock, only with debug.privyhub.wifi_lock=<low_latency|high_perf> (null = today).
    private val streamWifiLock: StreamWifiLock? by lazy { StreamWifiLock.fromSystem(this) }

    // B3: the Wi-Fi link sampler, only with debug.privyhub.link_report=1 (read on first use, on a report thread).
    private val linkSampler: LinkSampler? by lazy {
        if (LinkReportFlag.fromSystem()) LinkSampler({ readWifi(applicationContext) }) else null
    }

    private fun thermalQuery(): String {
        val sampler =
            thermalSampler
                ?: return ""

        val parts =
            StringBuilder()

        val status =
            sampler.statusNow()

        if (status >= 0) {
            parts.append(
                "&thermal_status=$status"
            )
        }

        val headroom =
            sampler.headroomNow()

        if (!headroom.isNaN()) {
            parts.append(
                "&thermal_headroom=$headroom"
            )
        }

        val zones =
            sampler.zonesNowCompact()

        if (zones.isNotEmpty()) {
            parts.append(
                "&thermal_zones_c=" +
                    URLEncoder.encode(
                        zones,
                        "UTF-8"
                    )
            )
        }

        return parts.toString()
    }

    /**
     * D-BASE-P7: the audio block of the heartbeat query.
     *
     * Every field is **omitted** when the audio receiver is absent, rather
     * than sent as 0 — the `D-BASE-P4` rule, so a missing value reads as
     * missing and never as "measured zero".
     */
    private fun audioQuery(
        aud: NativeAudioMetrics?,
        windowGapMs: Long?
    ): String {
        if (aud == null) {
            return ""
        }

        return "&audio_prolonged_starvation_events=" +
            "${aud.prolongedStarvationEvents}" +
            "&audio_lost_packets=${aud.lostPackets}" +
            "&audio_rx_packets=${aud.packets}" +
            "&audio_concealed_underruns=${aud.concealedUnderruns}" +
            "&audio_concealed_loss_packets=" +
            "${aud.concealedLossPackets}" +
            "&audio_underruns=${aud.underruns}" +
            "&audio_queue_depth=${aud.queueDepth}" +
            "&audio_queue_ms=${aud.bufferedMs}" +
            "&audio_session_max_arrival_gap_ms=" +
            "${aud.maxArrivalGapMs}" +
            // CL-B4: the codec (the host keeps only the fields it knows).
            "&audio_codec=${aud.codec}" +
            (
                if (windowGapMs != null) {
                    "&audio_max_arrival_gap_ms=$windowGapMs"
                } else {
                    ""
                }
            )
    }

    private fun maybeSendStallHeartbeat(
        nowNs: Long
    ) {
        if (
            !sessionStarted ||
            stopping ||
            heartbeatPostInFlight ||
            !SwitchQuiet.mayCall(movedQuiet, SwitchQuiet.Call.HEARTBEAT)   // B437: the game moved
        ) {
            return
        }

        if (
            lastHeartbeatPostAtNs > 0L &&
            nowNs - lastHeartbeatPostAtNs <
                heartbeatIntervalMs * 1_000_000L
        ) {
            return
        }

        val activeDecoder =
            decoder
                ?: return

        val dec =
            activeDecoder.snapshot()

        val rtp =
            receiver?.snapshot()
                ?: return

        // D-BASE-P7: the audio side of the same tick, read from the same
        // snapshot the end-of-session report reads. The window arrival gap
        // is taken separately because it resets on read.
        val aud =
            audioReceiver?.snapshot()

        val audWindowGapMs =
            audioReceiver?.takeWindowMaxArrivalGapMs()

        val host =
            intent.getStringExtra(
                EXTRA_COMPANION_HOST
            )
                ?.trim()
                .orEmpty()

        if (host.isBlank()) {
            return
        }

        val elapsedMs =
            if (sessionStartedAtNs > 0L) {
                (
                    nowNs -
                        sessionStartedAtNs
                ).coerceAtLeast(0L) /
                    1_000_000L
            } else {
                0L
            }

        val lastOutputAgeMs =
            activeDecoder.lastOutputAgeMs()

        // B247: the display's active mode, read at each heartbeat
        noteDisplayMode()

        heartbeatSequence +=
            1L

        val sequence =
            heartbeatSequence

        val address =
            "http://$host:$CONTROL_PORT" +
                "/plugins/games/native-stream-heartbeat" +
                "?sequence=$sequence" +
                "&interval_ms=$heartbeatIntervalMs" +
                "&last_output_age_ms=$lastOutputAgeMs" +
                "&rendered_frames=${dec.renderedFrames}" +
                "&queued_frames=${dec.queuedFrames}" +
                // B310 (queue CO): the late frames (out of the codec too late to show) and the queue's overflows,
                // cumulative like the loss counters, so any part's minutes or halves can be read from the heartbeats
                "&stale_output_drops=${dec.staleOutputDrops}" +
                "&queue_overflow_drops=${dec.queueOverflowDrops}" +
                "&rx_packets=${rtp.packets}" +
                "&elapsed_ms=$elapsedMs" +
                // D-BASE-R5: the receiver's own cumulative loss counters,
                // the same ones the end-of-session report reads. Nothing
                // new is sampled or counted — these are already maintained
                // on the receive path — so a per-tick delta is exact and a
                // per-minute loss series becomes readable from the
                // heartbeat log alone. `D-BASE-P4` showed the alternative,
                // deriving loss from host-sent minus client-received, is
                // 29x noise.
                "&lost_packets=${rtp.lostPackets}" +
                "&lost_packets_in_resyncs=" +
                "${rtp.lostPacketsInResyncs}" +
                "&forward_gap_events=${rtp.forwardGapEvents}" +
                "&max_forward_gap_packets=" +
                "${rtp.maxForwardGapPackets}" +
                // sequence resyncs and SSRC changes are both stream
                // discontinuities; the report keeps them apart and this
                // carries their sum, which is what a per-minute series
                // needs.
                "&stream_resyncs=" +
                "${rtp.sequenceResyncs + rtp.ssrcChanges}" +
                "&fec_recovered_packets=${rtp.fecRecoveredPackets}" +
                "&fec_unrecoverable_groups=" +
                "${rtp.fecUnrecoverableGroups}" +
                // D-BASE-P7: the audio counters, cumulative and from the
                // same snapshot the report reads, so a per-tick delta is
                // exact. `audio_max_arrival_gap_ms` is the window figure
                // (reset each heartbeat); `audio_session_max_arrival_gap_ms`
                // is the whole-session one. Nothing new is sampled — the
                // gap is one max() already taken on the receive path.
                audioQuery(aud, audWindowGapMs) +
                // B10: the loss guard's counters (null = today: nothing)
                (lossGuard?.query() ?: "") +
                // B14: the link notice's state (null = today: nothing)
                (linkNotice?.query() ?: "") +
                // B32: one queued surface_lost row (null = today: nothing)
                (surfaceHold?.query() ?: "") +
                // B34: the slot map (null = today: nothing)
                padSlotsQuery() +
                // B41: the prompt's claims (null = today: nothing); B54: the joined count
                // B67: no joined count between a start and its response (the last game's map: B64's stale row)
                promptClaimsQuery() + promptJoinedQuery(playerPrompt?.joinedForHeartbeat()) +
                // B238: which build, which device, which screen (an old hub drops the keys)
                BuildIdentity.heartbeatQuery(BuildIdentity.appVersion, identityDeviceClass, gameScreen,
                    BuildIdentity.apkSha256) +
                // B247: the display's active mode now
                displayModeLog.heartbeatQuery() +
                // B243: the frames shown in this window (null = today: nothing)
                (shownPace?.heartbeatQuery() ?: "") +
                // B277: the video socket's drops in this window, inside shown pace (null = today: nothing)
                (socketDrops?.heartbeatQuery() ?: "") +
                // D-BASE-T1: the onn's own thermal state travels with the
                // heartbeat, so a session that never posts a report still
                // leaves a temperature trace on the host.
                thermalQuery()

        lastHeartbeatPostAtNs =
            nowNs
        heartbeatPostInFlight =
            true

        thread(
            start = true,
            isDaemon = true,
            name = "PrivyHub-Stall-Heartbeat"
        ) {
            // D-BASE-P8: mark the send for the audio hole ring.
            AudioHoleTrace.heartbeatLastStartNs.set(
                System.nanoTime()
            )
            AudioHoleTrace.heartbeatInFlight.set(
                true
            )

            try {
                // B3: the Wi-Fi link fields (null sampler = today: no key)
                val answer = httpPost(
                    address + (linkSampler?.current()?.query() ?: ""),
                    readTimeoutMs = 1_500
                )
                // B356: the hub no longer lets this device own the game: closed with words at the first such answer
                notOwnerCloses(answer)
            } catch (_: Exception) {
                // A heartbeat that cannot be delivered is itself the
                // symptom; it must never disturb gameplay.
            } finally {
                AudioHoleTrace.heartbeatInFlight.set(
                    false
                )
                heartbeatPostInFlight =
                    false
            }
        }
    }


    private fun maybeSendClientHealth(
        nowNs: Long
    ) {
        if (
            !sessionStarted ||
            stopping ||
            clientHealthPostInFlight
        ) {
            return
        }

        if (
            lastClientHealthPostAtNs > 0L &&
            nowNs - lastClientHealthPostAtNs <
                CLIENT_HEALTH_INTERVAL_NS
        ) {
            return
        }

        val rtp =
            receiver?.snapshot()
                ?: return

        val dec =
            decoder?.snapshot()
                ?: return

        val host =
            intent.getStringExtra(
                EXTRA_COMPANION_HOST
            )
                ?.trim()
                .orEmpty()

        if (host.isBlank()) {
            return
        }

        val elapsedMs =
            if (sessionStartedAtNs > 0L) {
                (
                    nowNs -
                        sessionStartedAtNs
                ).coerceAtLeast(0L) /
                    1_000_000L
            } else {
                0L
            }

        clientHealthSequence +=
            1L

        val payload =
            JSONObject().apply {
                put(
                    "schema",
                    "privyhub_client_health_v1"
                )
                put(
                    "sequence",
                    clientHealthSequence
                )
                put(
                    "interval_ms",
                    CLIENT_HEALTH_INTERVAL_MS
                )
                put(
                    "session_elapsed_ms",
                    elapsedMs
                )

                clientHealthControlRoundTripMs
                    ?.let { roundTripMs ->
                        put(
                            "control_round_trip_ms",
                            roundTripMs
                        )
                    }

                put(
                    "video",
                    JSONObject().apply {
                        put("packets", rtp.packets)
                        put("lost_packets", rtp.lostPackets)
                        put(
                            "lost_packets_in_resyncs",
                            rtp.lostPacketsInResyncs
                        )
                        put("dropped_frames", rtp.droppedFrames)
                        put(
                            "fec_recovered_packets",
                            rtp.fecRecoveredPackets
                        )
                        put(
                            "fec_unrecoverable_groups",
                            rtp.fecUnrecoverableGroups
                        )
                        put(
                            "late_or_reordered_packets",
                            rtp.lateOrReorderedPackets
                        )
                        put(
                            "forward_gap_events",
                            rtp.forwardGapEvents
                        )
                        put("recent_fps", recentVideoFps)
                        put("recent_mbps", recentVideoMbps)
                        put(
                            "interarrival_jitter_ms",
                            rtp.interarrivalJitterMs
                        )
                        put("waiting_for_idr", rtp.waitingForIdr)
                    }
                )
                put(
                    "decoder",
                    JSONObject().apply {
                        put("queued_frames", dec.queuedFrames)
                        put("rendered_frames", dec.renderedFrames)
                        put("dropped_frames", dec.droppedFrames)
                        put("queue_depth", dec.queueDepth)
                        put(
                            "queue_overflow_drops",
                            dec.queueOverflowDrops
                        )
                        put(
                            "stale_output_drops",
                            dec.staleOutputDrops
                        )
                        put(
                            "latest_rx_to_decode_ms",
                            dec.latestReceiveToDecodeMs
                        )
                        put(
                            "latest_output_gap_ms",
                            dec.latestOutputGapMs
                        )
                        put(
                            "hardware_accelerated",
                            dec.hardwareAccelerated
                        )
                        put("vendor_codec", dec.vendorCodec)
                        put(
                            "low_latency_enabled",
                            dec.lowLatencyEnabled
                        )
                    }
                )
            }

        lastClientHealthPostAtNs =
            nowNs
        clientHealthPostInFlight =
            true

        thread(
            start = true,
            isDaemon = true,
            name = "PrivyHub-Client-Health"
        ) {
            val postStartedNs =
                System.nanoTime()

            // D-BASE-P8: the other 2 s sender, marked for the hole ring.
            AudioHoleTrace.healthLastStartNs.set(
                postStartedNs
            )

            try {
                // B3: the Wi-Fi link object (null sampler = today: no key)
                linkSampler?.current()?.let { link ->
                    payload.put("link", JSONObject().apply { link.fields().forEach { (k, v) -> put(k, v) } })
                }
                httpPostJson(
                    "http://$host:$CONTROL_PORT" +
                        "/diagnostics/client-health",
                    payload
                )

                clientHealthControlRoundTripMs =
                    (
                        System.nanoTime() -
                            postStartedNs
                    ).coerceAtLeast(0L) /
                        1_000_000L
            } catch (_: Exception) {
                // Diagnostic feedback must never disturb gameplay.
            } finally {
                clientHealthPostInFlight =
                    false
            }
        }
    }


    private fun currentGameTitle():
        String {

        return intent.getStringExtra(
            EXTRA_GAME_TITLE
        )
            ?.trim()
            ?.ifBlank {
                "Game"
            }
            ?: "Game"
    }


    private fun hostAudioReady():
        Boolean {

        return hostAudioState.startsWith(
            "Audio host: process"
        )
    }


    private fun hostControllerReady():
        Boolean {

        return hostInputState.startsWith(
            "Controller host: UDP"
        )
    }


    private fun publishStreamStatus(
        phase: String =
            stabilizationPhase
    ) {
        val rtp =
            receiver?.snapshot()

        val videoState =
            when {
                rtp == null ->
                    "Connecting"

                rtp.waitingForIdr ->
                    "Synchronizing"

                decoder == null ->
                    "Starting decoder"

                gameplayReleased ->
                    "Stable"

                else ->
                    "Checking stability"
            }

        GameStreamStatusUi.publish(
            GameStreamStatusSnapshot(
                gameTitle =
                    currentGameTitle(),
                phase =
                    phase,
                width =
                    VIDEO_WIDTH,
                height =
                    VIDEO_HEIGHT,
                fps =
                    VIDEO_FPS,
                bitrateKbps =
                    hostVideoBitrateKbps,
                fecEnabled =
                    hostFecEnabled,
                fecGroupSize =
                    hostFecGroupSize,
                videoState =
                    videoState,
                audioActive =
                    hostAudioReady(),
                controllerActive =
                    hostControllerReady(),
                updatedAtMs =
                    System.currentTimeMillis()
            )
        )
    }


    private fun updateStabilizationOverlay() {

        if (
            gameplayReleased
        ) {
            stabilizationOverlay.visibility =
                View.GONE
            return
        }

        val snapshot =
            GameStreamStatusUi.latestFor(
                currentGameTitle()
            )

        stabilizationOverlay.visibility =
            View.VISIBLE

        stabilizationOverlay.text =
            buildString {
                append(
                    when {
                        stabilizationFailed ->
                            "Game stream isn't ready"

                        // B54: the multitap relaunch (false = today)
                        relaunchActive ->
                            "Setting up $relaunchPlayers players…"

                        recoveryActive ->
                            "Reconnecting…"

                        else ->
                            "Stabilizing game…"
                    }
                )
                append(
                    if (relaunchActive) {
                        "\nThe game restarts with $relaunchPlayers controller ports and comes back where it was"
                    } else if (recoveryActive) {
                        "\nThe game is paused until the stream returns"
                    } else {
                        "\nPreparing smooth playback"
                    }
                )
                append(
                    "\n\n${currentGameTitle()}"
                )

                if (
                    snapshot != null
                ) {
                    append(
                        "\n\n" +
                            GameStreamStatusUi.compactMetadata(
                                snapshot
                            )
                    )
                }

                append(
                    "\n\nStream: $stabilizationPhase"
                )

                if (
                    stabilizationFailed
                ) {
                    append(
                        "\n\nPress Back to return to Game Session."
                    )
                }
            }
    }


    private fun failStabilization(
        reason: String
    ) {
        stabilizationFailed =
            true
        releaseRequestInFlight =
            false
        stabilizationCleanTicks =
            0
        stabilizationPhase =
            reason
        publishStreamStatus()
        updateStabilizationOverlay()
    }


    private fun requestGameplayRelease() {

        if (
            gameplayReleased ||
            stabilizationFailed ||
            releaseRequestInFlight ||
            !SwitchQuiet.mayCall(movedQuiet, SwitchQuiet.Call.READY)   // B437: the game moved
        ) {
            return
        }
        if (castMove.isNotEmpty()) {   // B369: picture → resumed, as the app sees it (a join's stream only)
            val first = decoder?.firstOutputAtNs() ?: 0L
            Log.i(OverlayRuntime.TAG, "switch mark ready_sent ms_since_open=${(System.nanoTime() - castOpenedNs) / 1_000_000L} " +
                "ms_since_first_frame=${if (first != 0L) (System.nanoTime() - first) / 1_000_000L else -1L}")
        }

        val host =
            intent.getStringExtra(
                EXTRA_COMPANION_HOST
            )
                ?.trim()
                .orEmpty()

        if (
            host.isBlank()
        ) {
            failStabilization(
                "Companion unavailable"
            )
            return
        }

        releaseRequestInFlight =
            true
        stabilizationPhase =
            "Ready"
        // B22: who released (a release the fast tick did not make is the gate's; null = today)
        restartFast?.noteRelease()
        publishStreamStatus()
        updateStabilizationOverlay()

        thread(
            start = true,
            isDaemon = true,
            name = "PrivyHub-Native-Ready"
        ) {
            try {
                val response =
                    httpPost(
                        "http://$host:$CONTROL_PORT" +
                            "/plugins/games/native-stream-ready",
                        readTimeoutMs =
                            10_000
                    )

                val json =
                    JSONObject(
                        response
                    )

                // B356: a ready answered not_owner closes this screen with words at once (before: retried, 22 s)
                if (Cast.notOwnerAnswer(json.optString("ignored", ""))) {
                    notOwnerSaid(json.optString("owner_name", ""), Cast.answerSaysMoving(json.opt("moving")))   // B384
                    return@thread
                }

                if (
                    !json.optBoolean(
                        "released",
                        false
                    )
                ) {
                    throw IllegalStateException(
                        "Gameplay release was not confirmed"
                    )
                }

                // B22: the host's new audio is up once the ready returns: the rebuilt receiver now (null = today)
                if (restartFast?.takeAudio() == true) audioReceiver?.start()

                runOnUiThread {
                    // B374 (queue DC): the join resumed here: every fall-back and give-back bound of it cancelled
                    if (castMove.isNotEmpty()) {
                        castJoinWatch.onResumed()
                        castNoPictureDone = true
                        Log.i(OverlayRuntime.TAG, "switch join resumed: its bounds cancelled")
                    }
                    releaseRequestInFlight =
                        false
                    gameplayReleased =
                        true
                    // G6-HM3: the handheld activity's 5-s rule (a no-op here)
                    onGameplayReleased()
                    recoveryActive =
                        false
                    desyncPostedForEpisode =
                        false
                    lastRtpAdvanceAtNs =
                        System.nanoTime()
                    stabilizationPhase =
                        "Playing"
                    streamState =
                        "Playing"
                    publishStreamStatus()
                    updateStabilizationOverlay()
                }

            } catch (_: Exception) {
                // B22: a refused ready starts the held receiver too (null = today)
                if (restartFast?.takeAudio() == true) audioReceiver?.start()

                runOnUiThread {
                    failStabilization(
                        "Release failed — game remains paused"
                    )
                }
            }
        }
    }


    // D-BASE-R3 piece: the client's own desync detector. Secondary to the
    // host's controller-silence trigger — the host pauses on its own
    // evidence — but it is the only one that fires when the link drops in
    // one direction only, which is exactly the injected fault case.
    //
    // The last decoded frame stays on screen (nothing is released), the
    // controller sender keeps running because it is the host's liveness
    // signal, and the desync notice is posted once per episode: it must
    // never become a second periodic post.
    private fun maybeEnterLinkRecovery(
        nowNs: Long
    ) {
        if (
            !sessionStarted ||
            stopping
        ) {
            return
        }
        // B375 (queue DC): the game moved (its notice read): the screen is closing; nothing drawn over it, nothing sent
        if (!Cast.desyncCheckOn(castClosingOnNotice)) return

        val rtp =
            receiver?.snapshot()
                ?: return

        if (
            rtp.packets != lastRtpPacketsSeen
        ) {
            lastRtpPacketsSeen =
                rtp.packets
            lastRtpAdvanceAtNs =
                nowNs
        }

        if (
            !gameplayReleased ||
            recoveryActive
        ) {
            return
        }

        val outputAgeMs =
            decoder?.lastOutputAgeMs()
                ?: -1L

        val rxSilenceMs =
            if (lastRtpAdvanceAtNs > 0L) {
                (
                    nowNs - lastRtpAdvanceAtNs
                ).coerceAtLeast(0L) /
                    1_000_000L
            } else {
                0L
            }

        val reason =
            when {
                outputAgeMs >= DESYNC_MS ->
                    "output_silence"

                rxSilenceMs >= DESYNC_MS ->
                    "rx_silence"

                else ->
                    ""
            }

        if (reason.isEmpty()) {
            return
        }

        val ageMs =
            if (reason == "output_silence") {
                outputAgeMs
            } else {
                rxSilenceMs
            }

        enterLinkRecovery(
            reason,
            ageMs
        )
    }


    private fun enterLinkRecovery(
        reason: String,
        ageMs: Long
    ) {
        recoveryActive =
            true

        // Re-enter the same gate the session passed at startup. Nothing is
        // torn down: the decoder, receiver, audio and controller all keep
        // running, and the surface keeps the last frame.
        gameplayReleased =
            false
        stabilizationFailed =
            false
        releaseRequestInFlight =
            false
        stabilizationBaselineSet =
            false
        stabilizationCleanTicks =
            0
        stabilizationStartedAtNs =
            System.nanoTime()
        stabilizationPhase =
            "Reconnecting"
        streamState =
            "Reconnecting"

        // B16: the recovery's 50-ms fast-ready tick (null = today)
        fastReady?.let { f ->
            f.onRecoveryEntered(decoder?.renderedFrameCount() ?: 0L)
            uiHandler.removeCallbacks(fastReadyTick)
            uiHandler.postDelayed(fastReadyTick, 50L)
        }

        publishStreamStatus()
        updateStabilizationOverlay()

        if (desyncPostedForEpisode) {
            return
        }

        desyncPostedForEpisode =
            true

        val host =
            intent.getStringExtra(
                EXTRA_COMPANION_HOST
            )
                ?.trim()
                .orEmpty()

        if (host.isBlank()) {
            return
        }

        val address =
            "http://$host:$CONTROL_PORT" +
                "/plugins/games/native-stream-desync" +
                "?reason=$reason" +
                "&age_ms=$ageMs"

        thread(
            start = true,
            isDaemon = true,
            name = "PrivyHub-Native-Desync"
        ) {
            try {
                httpPost(
                    address,
                    readTimeoutMs = 1_500
                )
            } catch (_: Exception) {
                // Best-effort. When the link is down in both directions
                // the host pauses on controller silence instead.
            }
        }
    }


    // D-BASE-P1. Read once per session from the launch intent; anything
    // outside a sane band is ignored in favour of the product default, so a
    // typo cannot silently disable the stale policy.
    private fun requestedStaleOutputMs(): Long {
        val requested =
            intent.getIntExtra(
                EXTRA_STALE_OUTPUT_MS,
                AvcLowLatencyDecoder
                    .DEFAULT_STALE_OUTPUT_MS
                    .toInt()
            )
                .toLong()

        if (
            requested < 16L ||
            requested > 1_000L
        ) {
            return AvcLowLatencyDecoder
                .DEFAULT_STALE_OUTPUT_MS
        }

        return requested
    }


    private fun requiredCleanTicks(): Int {
        // B357: a join (a move's or a switch's stream, EXTRA_CAST_MOVE) resumes after the recovery's three clean ticks;
        // debug.privyhub.join_gate=0 = six, as a fresh start keeps (and as every stream before)
        if (!recoveryActive && castJoinGate) {
            // B363: a warm join (the hub's start answer said `warm`) resumes after two; debug.privyhub.warm_gate=0 = three
            return Cast.readyCleanTicks(recovery = false, join = true, gateOn = true, warm = castStartWarm,
                warmGateOn = castWarmGate)
        }
        return if (recoveryActive) {
            RECOVERY_CLEAN_TICKS
        } else {
            STABILIZATION_CLEAN_TICKS
        }
    }

    // B433: read once: a join's ready at its first picture (debug.privyhub.join_first_picture=0 = the clean ticks)
    private val joinFirstPicture: Boolean by lazy { JoinReady.fromSystem() }

    // B363: the hub's answer to this stream's start said `warm` (only a hub with PRIVYHUB_SWITCH_WARM sends it)
    @Volatile private var castStartWarm = false
    private val castWarmGate: Boolean by lazy { Cast.warmGateFromSystem() }

    // B357: read once: this stream is a join and the property does not turn the join's gate off
    private val castJoinGate: Boolean by lazy {
        intent.getStringExtra(EXTRA_CAST_MOVE).orEmpty().isNotEmpty() && Cast.joinGateFromSystem()
    }

    /** B356: a heartbeat's answer `ignored: not_owner` (the hub's switch): this screen closes with words, once. */
    private fun notOwnerCloses(answer: String?) {
        if (answer.isNullOrEmpty() || !answer.contains("not_owner")) return
        try {
            val json = JSONObject(answer)
            if (Cast.notOwnerAnswer(json.optString("ignored", ""))) {
                notOwnerSaid(json.optString("owner_name", ""), Cast.answerSaysMoving(json.opt("moving")))   // B384
            }
        } catch (_: Exception) {
            // not an answer this reads
        }
    }


    private fun updateStabilization(
        nowNs: Long
    ) {

        if (
            gameplayReleased ||
            stabilizationFailed
        ) {
            publishStreamStatus()
            updateStabilizationOverlay()
            return
        }

        // B54: no release until the host answers the relaunch (false = today)
        if (relaunchActive) {
            stabilizationCleanTicks = 0
            stabilizationBaselineSet = false
            publishStreamStatus()
            updateStabilizationOverlay()
            return
        }

        val elapsedMs =
            if (
                stabilizationStartedAtNs >
                0L
            ) {
                (
                    nowNs -
                        stabilizationStartedAtNs
                ).coerceAtLeast(
                    0L
                ) /
                    1_000_000L
            } else {
                0L
            }

        if (
            elapsedMs >=
            STABILIZATION_TIMEOUT_MS
        ) {
            if (recoveryActive) {
                // D-BASE-R3: a recovery does not give up on a timeout. The
                // link may be down for minutes; the host owns the encoder
                // restarts and the give-up decision.
                stabilizationStartedAtNs =
                    System.nanoTime()
                stabilizationBaselineSet =
                    false
                stabilizationCleanTicks =
                    0
                stabilizationPhase =
                    "Reconnecting"
                publishStreamStatus()
                updateStabilizationOverlay()
                return
            }

            // B67 (B65): a start whose frames keep coming gets a new window (at most 3; off: today)
            if (startGateRearm.onTimeout(decoder?.snapshot()?.renderedFrames ?: 0L)) {
                stabilizationStartedAtNs =
                    System.nanoTime()
                stabilizationBaselineSet =
                    false
                stabilizationCleanTicks =
                    0
                publishStreamStatus()
                updateStabilizationOverlay()
                return
            }
            // B298: under the property the give-up is a code too (log, next report): never a bare line
            if (overlayChoice != null) {
                val snap = decoder?.snapshot()
                val code = StreamStartCode.ofStall(snap?.queuedFrames ?: 0L, snap?.renderedFrames ?: 0L, stabilizationPhase)
                Log.w(OverlayRuntime.TAG, "stream start failed code=$code")
                OverlayRuntime.lastFailure = code
            }
            failStabilization(
                "Stability timeout — game remains paused"
            )
            return
        }

        val rtp =
            receiver?.snapshot()

        val dec =
            decoder?.snapshot()

        val waitingPhase =
            when {
                !hostMetadataComplete ->
                    "Starting encoder"

                rtp == null ->
                    "Connecting receiver"

                dec == null ->
                    "Starting decoder"

                rtp.waitingForIdr ->
                    "Synchronizing video"

                !hostAudioReady() ->
                    "Starting audio"

                !hostControllerReady() ->
                    "Connecting controller"

                else ->
                    ""
            }

        if (
            waitingPhase.isNotEmpty()
        ) {
            stabilizationPhase =
                waitingPhase
            stabilizationCleanTicks =
                0
            stabilizationBaselineSet =
                false
            publishStreamStatus()
            updateStabilizationOverlay()
            return
        }

        // B433: a join says ready at its first picture; the stability counters go on after it (0 = the clean ticks)
        if (JoinReady.releaseAtPicture(joinFirstPicture, castMove.isNotEmpty(), recoveryActive, false, dec!!.renderedFrames)) {
            Log.i(OverlayRuntime.TAG, "switch join ready at first picture rendered=${dec.renderedFrames}")
            requestGameplayRelease()
            return
        }

        val currentRendered =
            dec!!.renderedFrames

        val currentDropped =
            dec.droppedFrames

        val currentOverflow =
            dec.queueOverflowDrops

        if (
            !stabilizationBaselineSet
        ) {
            stabilizationBaselineSet =
                true
            stabilizationLastRendered =
                currentRendered
            stabilizationLastDropped =
                currentDropped
            stabilizationLastOverflow =
                currentOverflow
            stabilizationCleanTicks =
                0
            stabilizationPhase =
                "Checking stability"
            publishStreamStatus()
            updateStabilizationOverlay()
            return
        }

        val clean =
            currentRendered >
                stabilizationLastRendered &&
                currentDropped ==
                    stabilizationLastDropped &&
                currentOverflow ==
                    stabilizationLastOverflow &&
                dec.queueDepth ==
                    0 &&
                recentVideoFps >=
                    STABILIZATION_MIN_FPS &&
                dec.latestOutputGapMs <=
                    STABILIZATION_MAX_OUTPUT_GAP_MS &&
                dec.latestReceiveToDecodeMs <=
                    STABILIZATION_MAX_RX_DECODE_MS

        // B22: the gate's resets while a fast restart is armed, with the failed condition (null = today)
        restartFast?.let { r ->
            if (!clean) {
                r.noteGateReset(
                    when {
                        currentRendered <= stabilizationLastRendered -> "no_new_frame"
                        currentDropped != stabilizationLastDropped -> "dropped"
                        currentOverflow != stabilizationLastOverflow -> "overflow"
                        dec.queueDepth != 0 -> "queue"
                        recentVideoFps < STABILIZATION_MIN_FPS -> "fps"
                        dec.latestOutputGapMs > STABILIZATION_MAX_OUTPUT_GAP_MS -> "gap"
                        else -> "rx_decode"
                    }
                )
            }
        }

        stabilizationLastRendered =
            currentRendered
        stabilizationLastDropped =
            currentDropped
        stabilizationLastOverflow =
            currentOverflow

        stabilizationCleanTicks =
            if (
                clean
            ) {
                stabilizationCleanTicks +
                    1
            } else {
                0
            }

        stabilizationPhase =
            "Checking stability"

        publishStreamStatus()
        updateStabilizationOverlay()

        if (
            stabilizationCleanTicks >=
            requiredCleanTicks()
        ) {
            requestGameplayRelease()
        }
    }


    private fun updateMetrics() {
        val rtp =
            receiver?.snapshot()

        val dec =
            decoder?.snapshot()

        val nowNs =
            System.nanoTime()

        if (
            rtp != null &&
            lastMetricAtNs > 0L
        ) {
            val elapsed =
                (
                    nowNs -
                        lastMetricAtNs
                ).toDouble() /
                    1_000_000_000.0

            if (
                elapsed > 0.0
            ) {
                recentVideoMbps =
                    (
                        (
                            rtp.bytes -
                                lastRtpBytes
                        ) *
                            8.0
                    ) /
                        elapsed /
                        1_000_000.0

                recentVideoFps =
                    (
                        rtp.frames -
                            lastRtpFrames
                    ) /
                        elapsed
            }
        }

        if (rtp != null) {
            lastMetricAtNs =
                nowNs

            lastRtpBytes =
                rtp.bytes

            lastRtpFrames =
                rtp.frames
        }

        maybeSendClientHealth(
            nowNs
        )

        maybeSendStallHeartbeat(
            nowNs
        )

        sampleAudioTick(
            nowNs
        )

        // D-BASE-T1: at most one read per 10 s, whatever the tick rate.
        thermalSampler?.sample(
            nowNs
        )

        // D-BASE-R4 item 1: a gap that never ends is invisible to
        // drainOutputs, which only records a slow event when a frame comes
        // out. This is the only place that can see one while it is
        // happening.
        decoder?.noteOutputStall(
            nowNs
        )

        maybeEnterLinkRecovery(
            nowNs
        )

        // B369: a warm join's gate runs on its own faster tick until the release (absent / any other stream: here)
        if (!castFastGate) {
            castJoinTick()   // B369 / B370: a join's first-frame mark and no-picture check (nothing for other streams)
            updateStabilization(
                nowNs
            )
        }

        statusView.text =
            buildString {
                append(
                    "PrivyHub Native Audio Smoothing Alpha v0.12.2"
                )
                append(
                    "\nHost alpha: $hostAlphaVersion"
                )
                append(
                    "\nCapture backend: $hostCaptureBackend"
                )
                append(
                    "\nFEC: " +
                        if (hostFecEnabled) {
                            "XOR ${hostFecGroupSize}+1  " +
                                "${hostVideoBitrateKbps}kbps source"
                        } else {
                            "off"
                        }
                )
                append(
                    "\nResync: ${rtp?.sequenceResyncs ?: 0}" +
                        "  SSRC=${rtp?.ssrcChanges ?: 0}" +
                        "  waitIDR=${if (rtp?.waitingForIdr == true) "yes" else "no"}"
                )
                append(
                    "\nEncoder GOP: $hostGopFrames frames"
                )
                append(
                    "\n$streamState"
                )
                append(
                    "\n$captureDescription"
                )
                append(
                    "\nOutput: ${VIDEO_WIDTH}x${VIDEO_HEIGHT}@" +
                        "${VIDEO_FPS} H.264 RTP/UDP"
                )

                append(
                    "\n$hostAudioState"
                )
                append(
                    "\n$hostInputState"
                )

                val audio =
                    audioReceiver?.snapshot()

                if (audio != null) {
                    append(
                        "\nAudio packets: ${audio.packets}"
                    )
                    append(
                        "  Lost: ${audio.lostPackets}"
                    )
                    append(
                        "  Stale: ${audio.staleDrops}"
                    )
                    append(
                        "\nAudio queue: ${audio.queueDepth}" +
                            "  Max: ${audio.maxQueueDepth}"
                    )
                    append(
                        "  Track: ${audio.bufferedMs}ms"
                    )
                    append(
                        "\nAudio buffer frames: ${audio.trackBufferFrames}" +
                            "  Underruns: ${audio.underruns}" +
                            "  LL=${if (audio.lowLatencyMode) "yes" else "no"}"
                    )
                    append(
                        "  Write errors: ${audio.writeErrors}"
                    )
                    append(
                        "\nAudio smooth: conceal=${audio.concealedUnderruns}" +
                            " loss=${audio.concealedLossPackets}" +
                            " trims=${audio.smoothLatencyTrims}" +
                            " fades=${audio.crossfadedPackets}"
                    )
                    append(
                        String.format(
                            java.util.Locale.US,
                            "  Queue avg/max: %.1f/%dms",
                            audio.avgQueueResidenceMs,
                            audio.maxQueueResidenceMs
                        )
                    )
                }

                val controller =
                    controllerSender?.snapshot()

                if (controller != null) {
                    append(
                        "\nController sent: ${controller.packetsSent}"
                    )
                    append(
                        "  Errors: ${controller.sendErrors}"
                    )
                    append(
                        "  Motion: ${controller.motionEvents}"
                    )
                    append(
                        "\nL: ${controller.lx},${controller.ly}"
                    )
                    append(
                        "  R: ${controller.rx},${controller.ry}"
                    )
                    append(
                        "  Hat: ${controller.hatX},${controller.hatY}"
                    )
                }

                if (rtp == null) {
                    return@buildString
                }

                append(
                    "\nPackets: ${rtp.packets}"
                )
                append(
                    "  Lost: ${rtp.lostPackets}"
                )
                append(
                    String.format(
                        java.util.Locale.US,
                        "\nVideo RX: %.1f fps  %.2f Mb/s",
                        recentVideoFps,
                        recentVideoMbps
                    )
                )
                append(
                    "\nCodec config: SPS=${if (rtp.hasSps) "yes" else "no"}" +
                        " PPS=${if (rtp.hasPps) "yes" else "no"}"
                )
                append(
                    "\nFrames: ${rtp.frames}"
                )
                append(
                    "  RTP dropped: ${rtp.droppedFrames}"
                )

                if (dec != null) {
                    append(
                        "\nRendered: ${dec.renderedFrames}"
                    )
                    append(
                        "  Decode dropped: ${dec.droppedFrames}"
                    )
                    append(
                        "\nApp queue: ${dec.queueDepth}" +
                            "  Max: ${dec.maxQueueDepth}" +
                            "  OverflowDrops: ${dec.queueOverflowDrops}"
                    )
                    append(
                        "  Stale: ${dec.staleOutputDrops}"
                    )
                    append(
                        "\nFeed: ${dec.latestFeedDelayMs}ms" +
                            "  Max: ${dec.maxFeedDelayMs}ms"
                    )
                    append(
                        "\nCodec: ${dec.latestCodecMs}ms" +
                            "  Max: ${dec.maxCodecMs}ms" +
                            "  InFlight: ${dec.codecInFlight}" +
                            "  MaxIF: ${dec.maxCodecInFlight}"
                    )
                    append(
                        "\nRX->decode: ${dec.latestReceiveToDecodeMs}ms" +
                            "  Max: ${dec.maxReceiveToDecodeMs}ms" +
                            "  PTSbad=${dec.timestampAnomalies}"
                    )
                    append(
                        "\nSpikes 20/50/80/250/500: " +
                            "${dec.spike20ms}/" +
                            "${dec.spike50ms}/" +
                            "${dec.spike80ms}/" +
                            "${dec.spike250ms}/" +
                            "${dec.spike500ms}"
                    )
                    append(
                        "\nOutput gap: ${dec.latestOutputGapMs}ms" +
                            "  Max: ${dec.maxOutputGapMs}ms"
                    )
                    append(
                        "\nDecoder: ${dec.codecName}" +
                            " HW=${if (dec.hardwareAccelerated) "yes" else "no"}" +
                            " Vendor=${if (dec.vendorCodec) "yes" else "no"}" +
                            " LL=${if (dec.lowLatencyEnabled) "yes" else "no"}"
                    )
                }
            }
    }

    // PrivyHub A3 patch 11v2: capture before stream teardown.
    private fun finishAfterPausedFrameCapture() {

        if (!isFinishing) {
            super.onBackPressed()
        }
    }


    private fun persistPausedFrame(
        source: Bitmap
    ): Long {

        val title =
            intent.getStringExtra(
                EXTRA_GAME_TITLE
            )
                ?.trim()
                .orEmpty()

        if (title.isBlank()) {
            throw IllegalStateException(
                "Game title is unavailable for paused-frame storage"
            )
        }

        val target =
            File(
                cacheDir,
                pausedFrameFileName(
                    title
                )
            )

        val temporary =
            File(
                cacheDir,
                target.name + ".tmp"
            )

        // G6-SCREEN1: hook H11, its default today's scaled copy
        val preview =
            pausedFramePreview(
                source
            )

        try {
            FileOutputStream(
                temporary
            ).use { output ->

                val compressed =
                    preview.compress(
                        Bitmap.CompressFormat.JPEG,
                        88,
                        output
                    )

                if (!compressed) {
                    throw IllegalStateException(
                        "Bitmap compression failed"
                    )
                }

                output.fd.sync()
            }

            if (
                target.exists() &&
                !target.delete()
            ) {
                throw IllegalStateException(
                    "Unable to replace previous paused frame"
                )
            }

            if (
                !temporary.renameTo(
                    target
                )
            ) {
                temporary.copyTo(
                    target,
                    overwrite = true
                )
                temporary.delete()
            }

            val size =
                target.length()

            if (size <= 0L) {
                throw IllegalStateException(
                    "Paused-frame output was empty"
                )
            }

            pausedFrameWidth =
                preview.width

            pausedFrameHeight =
                preview.height

            return size

        } finally {
            if (
                preview !==
                source
            ) {
                preview.recycle()
            }

            source.recycle()

            try {
                if (temporary.exists()) {
                    temporary.delete()
                }
            } catch (_: Exception) {
            }
        }
    }


    private fun capturePausedFrameAndFinish() {

        stabilizationPhase =
            "Paused"
        publishStreamStatus(
            phase = "Paused"
        )

        if (backExitInProgress) {
            return
        }

        backExitInProgress =
            true

        // B323: this screen is ending: a start elsewhere waits until it has (before the menu's RESUME can be pressed)
        StreamTeardown.begin(teardownToken)

        pausedFrameCaptureStatus =
            "requested"

        if (
            Build.VERSION.SDK_INT <
            Build.VERSION_CODES.N
        ) {
            pausedFrameCaptureStatus =
                "unsupported_api"

            finishAfterPausedFrameCapture()
            return
        }

        val width =
            surfaceView.width

        val height =
            surfaceView.height

        if (
            width <= 0 ||
            height <= 0 ||
            !surfaceView.holder.surface.isValid
        ) {
            pausedFrameCaptureStatus =
                "surface_unavailable"

            finishAfterPausedFrameCapture()
            return
        }

        val bitmap =
            try {
                Bitmap.createBitmap(
                    width,
                    height,
                    Bitmap.Config.ARGB_8888
                )
            } catch (_: Exception) {
                pausedFrameCaptureStatus =
                    "bitmap_allocation_failed"

                finishAfterPausedFrameCapture()
                return
            }

        pausedFrameCaptureStatus =
            "pixelcopy_pending"

        PixelCopy.request(
            surfaceView,
            bitmap,
            { result ->

                if (
                    result !=
                    PixelCopy.SUCCESS
                ) {
                    pausedFrameCaptureStatus =
                        "pixelcopy_error_$result"

                    bitmap.recycle()

                    finishAfterPausedFrameCapture()
                    return@request
                }

                pausedFrameCaptureStatus =
                    "pixelcopy_complete"

                thread(
                    start = true,
                    isDaemon = true,
                    name = "PrivyHub-Paused-Frame"
                ) {
                    try {
                        pausedFrameBytes =
                            persistPausedFrame(
                                bitmap
                            )

                        pausedFrameCaptureStatus =
                            "saved"

                    } catch (error: Exception) {
                        pausedFrameBytes =
                            0L

                        pausedFrameCaptureStatus =
                            "write_error_" +
                                error.javaClass.simpleName

                        if (!bitmap.isRecycled) {
                            bitmap.recycle()
                        }
                    }

                    uiHandler.post {
                        finishAfterPausedFrameCapture()
                    }
                }
            },
            uiHandler
        )
    }


    // B32: the hold, only with debug.privyhub.surface_hold=<1|ms> (null = today).
    private val surfaceHold: SurfaceHold? by lazy { SurfaceHoldFlag.fromSystem()?.let { SurfaceHold(it) } }

    @Volatile
    private var heldSurface: Surface? = null

    private val heldDecoderLock = Any()

    private var holdDeviceListener: android.hardware.input.InputManager.InputDeviceListener? = null

    private val holdExpiry: Runnable by lazy {
        Runnable {
            val h = surfaceHold ?: return@Runnable
            if (!h.holding) return@Runnable
            if (!h.expired()) {
                uiHandler.postDelayed(holdExpiry, 100L)
                return@Runnable
            }
            val ageMs = h.stallAgeMs(System.nanoTime() / 1_000_000L, 0L) ?: -1L
            h.onExpired()
            // B39: the cached report's surface_hold object with the outcome (restarted)
            cachedSessionReport = h.refreshReport(cachedSessionReport)
            // today's surface-loss path, deferred to the bound (the report cached at the loss)
            restartGuard?.onSurfaceLost(
                cachedSessionReport,
                ageMs,
                if (lastRtpAdvanceAtNs > 0L) (System.nanoTime() - lastRtpAdvanceAtNs) / 1_000_000L else -1L,
                recoveryActive
            )
            stopLocalPipeline()
            sessionStarted = false
        }
    }

    /** B32, `surfaceDestroyed`: the decoder goes (it cannot outlive its surface); the rest keeps running. */
    private fun beginSurfaceHold(h: SurfaceHold): Boolean {
        val interactive = try {
            (getSystemService(android.content.Context.POWER_SERVICE) as? android.os.PowerManager)?.isInteractive
        } catch (_: Exception) {
            null
        }
        h.onSurfaceLost(decoder?.lastOutputAgeMs() ?: -1L, interactive)
        // B39: the snapshot after the loss is counted (its outcome is refreshed in when it is decided)
        cacheSessionReport()
        controllerSender?.neutralize()
        synchronized(heldDecoderLock) {
            heldSurface = null
            awayKeyframe.clear()   // B307: only what comes while away is kept
            val d = decoder
            decoder = null
            d?.let { h.onDecoderClosed(it.renderedFrameCount()); noteDecoderClosed(it); it.close() }   // B321
        }
        // the stall signal reads the held age (the game pauses on the host as at a link stall)
        stallMonitor?.let { m ->
            controllerSender?.stallTick = { now ->
                val i = stallInputs()
                m.tick(now, h.stallAgeMs(now, i.renderedFrames)?.let { a -> i.copy(outputAgeMs = a) } ?: i)
            }
        }
        uiHandler.removeCallbacks(holdExpiry)
        uiHandler.postDelayed(holdExpiry, h.boundMs)
        return true
    }

    /** B32, `surfaceCreated`: within the bound, the next SPS/PPS builds the decoder on this surface. */
    private fun endSurfaceHold(h: SurfaceHold, surface: Surface): Boolean {
        if (!sessionStarted || !h.onSurfaceBack()) return false
        uiHandler.removeCallbacks(holdExpiry)
        // B39: the session continues, so the report cached at the loss is obsolete (the next loss or stop builds one)
        cachedSessionReport = null
        synchronized(heldDecoderLock) {
            heldSurface = surface
            // B307: the keyframe the hub sent while the screen was away, shown at once on the new surface
            if (decoder == null) {
                val s0 = awayKeyframe.sps; val p0 = awayKeyframe.pps
                val kept = awayKeyframe.take()
                if (kept != null && s0 != null && p0 != null) {
                    buildHeldDecoder(s0, p0)
                    decoderFromKept = decoder != null
                    decoder?.let { d ->
                        // stamped now: the decoder drops output older than its stale bound by the receive stamp
                        val nowUs = System.nanoTime() / 1000L
                        kept.forEachIndexed { i, (au, _) -> d.queueAccessUnit(data = au, presentationTimeUs = nowUs + i) }
                        resumeWatch.keptShown++
                        Log.i(OverlayRuntime.TAG, "resume watch: the keyframe kept while away shown (${kept.size} frames)")
                    }
                }
            }
        }
        // B307: the picture must come back by itself within the watch's bound, or the stream ends the clean way
        armResumeWatch()
        return true
    }

    // B307 (queue CO): Home and back never leaves a frozen picture (ResumeWatch.kt).
    // B330: the watch stays up until the picture has run RUN_MS with no gap of GAP_MS
    private val resumeWatch = ResumeWatch(runMs = RESUME_RUN_MS, gapMs = RESUME_GAP_MS)
    private val playWatch = PlayWatch()
    private val awayKeyframe = AwayKeyframe()   // guarded by heldDecoderLock
    private var decoderFromKept = false         // guarded by heldDecoderLock
    private var decoderBuiltAtMs = -1L          // B319: when the held decoder was built; guarded by heldDecoderLock
    private val resumeRebase = java.util.concurrent.atomic.AtomicBoolean(false)
    private val resumeKeyframe = java.util.concurrent.atomic.AtomicReference<ByteArray?>(null)
    private var resumeKeyframeSeq = 0

    private fun armResumeWatch() {
        uiHandler.removeCallbacks(resumeWatchTick)
        resumeWatch.onReturn(System.nanoTime() / 1_000_000L, decoder?.renderedFrameCount() ?: 0L)
        uiHandler.postDelayed(resumeWatchTick, ResumeWatch.TICK_MS)
    }

    /** B330: frames arriving and none shown in ordinary play: handed to the resume watch (as a stopped picture). */
    private fun tickPlayWatch() {
        val d = decoder
        val now = System.nanoTime() / 1_000_000L
        if (d == null || !sessionStarted || stopping || isFinishing) { playWatch.reset(); return }
        if (playWatch.tick(now, d.queuedFrameCount(), d.renderedFrameCount(), resumeWatch.armed)) {
            Log.w(OverlayRuntime.TAG, "play watch: frames arriving, none shown for ${playWatch.stuckMs} ms; watched as a return")
            resumeWatch.onStuckInPlay(now, playWatch.stillSinceMs, d.renderedFrameCount())
            playWatch.reset()
            uiHandler.removeCallbacks(resumeWatchTick)
            uiHandler.postDelayed(resumeWatchTick, ResumeWatch.TICK_MS)
        }
    }

    private fun disarmResumeWatch() {
        resumeWatch.disarm()
        uiHandler.removeCallbacks(resumeWatchTick)
    }

    private val resumeWatchTick: Runnable by lazy {
        Runnable {
            if (!sessionStarted || stopping || isFinishing) { resumeWatch.disarm(); return@Runnable }
            if (resumeRebase.getAndSet(false)) resumeWatch.rebase(0L)   // a fresh decoder counts from zero
            when (resumeWatch.tick(System.nanoTime() / 1_000_000L, decoder?.renderedFrameCount() ?: 0L)) {
                ResumeWatch.Action.NONE -> uiHandler.postDelayed(resumeWatchTick, ResumeWatch.TICK_MS)
                ResumeWatch.Action.ASK_KEYFRAME -> {
                    resumeKeyframe.set(KeyframeRequestPacket.encode(resumeKeyframeSeq++, 0L, 0L))

                    Log.i(OverlayRuntime.TAG, "resume watch: no picture yet, keyframe asked")
                    uiHandler.postDelayed(resumeWatchTick, ResumeWatch.TICK_MS)
                }
                ResumeWatch.Action.PICKED_UP -> {
                    ResumeWatch.codesInARow = 0   // B323: a picture
                    Log.i(OverlayRuntime.TAG, "resume watch: picked up after ${resumeWatch.lastPickMs} ms")
                    uiHandler.postDelayed(resumeWatchTick, ResumeWatch.TICK_MS)   // B330: the run watched
                }
                ResumeWatch.Action.STOPPED -> {   // B330: the picture stopped inside the run: as no picture
                    Log.w(OverlayRuntime.TAG, "resume watch: the picture stopped after it picked up; watched again")
                    uiHandler.postDelayed(resumeWatchTick, ResumeWatch.TICK_MS)
                }
                ResumeWatch.Action.HELD -> {
                    Log.i(OverlayRuntime.TAG, "resume watch: the picture held ${resumeWatch.runMs} ms")
                }
                ResumeWatch.Action.END -> {
                    Log.w(OverlayRuntime.TAG, "resume watch: no picture in ${resumeWatch.boundMs} ms, code=${ResumeWatch.CODE}")
                    statusView.text = ResumeWatch.MESSAGE
                    ResumeWatch.codesInARow++   // B323
                    ResumeWatch.leaveNotice()   // B319: the menu shows it until dismissed
                    capturePausedFrameAndFinish()
                }
            }
        }
    }

    /** B385 (queue DE): `debug.privyhub.one_rebuild=0` = each parameter set after an ask may rebuild at once. */
    private val oneRebuild: Boolean by lazy { Cast.oneRebuildFromSystem() }
    @Volatile private var replacedDecoder: AvcLowLatencyDecoder? = null   // B385: given way, its release not yet seen; heldDecoderLock (B388 reads it on the main thread)
    @Volatile private var giveWayWaitingSinceMs = -1L   // B388: when the give-way now waiting for its release began
    @Volatile private var giveWayBuiltAtMs = -1L                          // B385: the current decoder built by a give-way; same lock (B388: read too)
    private var rebuildsWaited = 0L                             // B385: parameter sets that waited; same lock

    /** B32: the receiver's parameter sets, with the hold: a decoder only on a live surface. */
    private fun buildHeldDecoder(sps: ByteArray, pps: ByteArray) {
        synchronized(heldDecoderLock) {
            val nowMs = System.nanoTime() / 1_000_000L
            var gaveWay = false
            // B385: the decoder a give-way replaced is released now: the build that follows is that give-way's
            replacedDecoder?.let { if (it.released) { replacedDecoder = null; gaveWay = true } }
            // B385: a rebuild begins only after the decoder it replaces is released, and the next of one ask only after
            // this one's first output or [Cast.REBUILD_SPACING_MS]; the parameter sets that wait change nothing
            val wait = Cast.rebuildNow(
                oneRebuild, replacedDecoder == null,
                if (decoder != null && giveWayBuiltAtMs >= 0L) nowMs - giveWayBuiltAtMs else -1L,
                decoder?.renderedFrameCount() ?: 0L
            )
            if (wait != Cast.Rebuild.GO && (decoder != null || wait == Cast.Rebuild.WAIT_RELEASE)) {
                awayKeyframe.onParameterSets(sps, pps)
                if (rebuildsWaited++ % 30L == 0L) {
                    Log.i(OverlayRuntime.TAG, "decoder rebuild waits why=${wait.name.lowercase()} " +
                        "codecs_alive=${StreamTeardown.liveCodecs()}")
                }
                return
            }
            decoder?.let { d ->
                // B307: after a return, a decoder that has not picked up gives way to the hub's next parameter sets
                // (its restart's keyframe follows them; 12-03: one showed 3-4 frames and no more while frames kept
                // arriving at 60 a second); any other decoder stays, as before
                // B319 (queue CQ): only a decoder that has shown nothing for 1.5 s, and a few times a return (12-03:
                // in-band parameter sets come with every keyframe, and the old rule rebuilt it at each: 60 resets)
                if (!resumeWatch.mayGiveWay(System.nanoTime() / 1_000_000L, decoderBuiltAtMs, d.renderedFrameCount())) return
                decoder = null; decoderFromKept = false; noteDecoderClosed(d); d.close()   // B321: its counts kept
                resumeRebase.set(true)
                gaveWay = true
                if (oneRebuild) {
                    // B385: counted from the new decoder at once (not at the watch's next tick), so a decoder that
                    // shows a frame is not taken for the stopped one; and not built while the old one is alive
                    synchronized(resumeWatch) { resumeWatch.rebase(0L) }
                    if (!d.released) {
                        replacedDecoder = d
                        giveWayWaitingSinceMs = nowMs   // B388
                        Log.w(OverlayRuntime.TAG, "decoder rebuild waits for the release " +
                            "codecs_alive=${StreamTeardown.liveCodecs()}")
                        awayKeyframe.onParameterSets(sps, pps)
                        return
                    }
                }
            }
            awayKeyframe.onParameterSets(sps, pps)   // B307: kept for a return before the next ones
            val target = heldSurface ?: return
            try {
                decoder =
                    AvcLowLatencyDecoder(
                        surface = target,
                        width = VIDEO_WIDTH,
                        height = VIDEO_HEIGHT,
                        fps = VIDEO_FPS,
                        sps = sps,
                        pps = pps,
                        staleOutputMs =
                            requestedStaleOutputMs(),
                        softwareCodec = softwareDecoder   // B323
                    ).also { d ->
                        // B234: the render hook on the rebuilt decoder too (null = today)
                        pressTiming?.let { pt -> d.onRendered = { p, s -> pt.onRendered(p, s) } }
                        // B243: the shown-pace hook on the rebuilt decoder too (null = today)
                        shownPace?.let { sp -> d.onShown = { t -> sp.onShown(t) } }
                        // B251 / B252 on the rebuilt decoder too (null = today)
                        attachPanelAndPace(d)
                    }
                surfaceHold?.onDecoderBuilt()
                decoderBuiltAtMs = System.nanoTime() / 1_000_000L   // B319
                giveWayBuiltAtMs = if (gaveWay) decoderBuiltAtMs else -1L   // B385
                if (gaveWay) {
                    Log.i(OverlayRuntime.TAG, "decoder rebuild resets=${resumeWatch.decoderResets} " +
                        "codecs_alive=${StreamTeardown.liveCodecs()} one_at_a_time=$oneRebuild")
                }
            } catch (error: Exception) {
                runOnUiThread {
                    statusView.text =
                        "MediaCodec setup failed\n" + (error.message ?: "Unknown error")
                }
                return
            }
        }
        runOnUiThread {
            streamState =
                "Decoder active"

            updateMetrics()
        }
    }

    private fun registerHoldDeviceListener() {
        val im = getSystemService(android.content.Context.INPUT_SERVICE) as? android.hardware.input.InputManager ?: return
        fun sourcesOf(id: Int): Int = try { android.view.InputDevice.getDevice(id)?.sources ?: 0 } catch (_: Exception) { 0 }
        val l = object : android.hardware.input.InputManager.InputDeviceListener {
            override fun onInputDeviceAdded(deviceId: Int) { surfaceHold?.onDevice("added", sourcesOf(deviceId)) }
            override fun onInputDeviceRemoved(deviceId: Int) { surfaceHold?.onDevice("removed", 0) }
            override fun onInputDeviceChanged(deviceId: Int) { surfaceHold?.onDevice("changed", sourcesOf(deviceId)) }
        }
        try {
            im.registerInputDeviceListener(l, uiHandler)
            holdDeviceListener = l
        } catch (_: Exception) {
        }
    }

    private fun unregisterHoldDeviceListener() {
        val l = holdDeviceListener ?: return
        holdDeviceListener = null
        try {
            (getSystemService(android.content.Context.INPUT_SERVICE) as? android.hardware.input.InputManager)
                ?.unregisterInputDeviceListener(l)
        } catch (_: Exception) {
        }
    }

    // B32: the foreground's events for the surface_lost rows (null = today: nothing)
    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        surfaceHold?.onFocus(hasFocus)
        // B70: the pointer captured while the game has the focus (guard on only)
        pointerGuard.onFocus(pointerHost, hasFocus)
    }

    override fun onTopResumedActivityChanged(isTopResumedActivity: Boolean) {
        super.onTopResumedActivityChanged(isTopResumedActivity)
        surfaceHold?.onTopResumed(isTopResumedActivity)
    }

    // B420: a pad arriving, leaving or re-pairing (the manifest's keyboard|keyboardHidden|navigation) keeps this screen,
    // its surface and its decoder; debug.privyhub.pad_keeps_surface=0 = re-created as Android did before
    private val padKeepsSurface: Boolean by lazy { PadKeepsSurface.fromSystem() }
    private var padConfig: android.content.res.Configuration? = null

    override fun onConfigurationChanged(newConfig: android.content.res.Configuration) {
        val diff = padConfig?.diff(newConfig) ?: 0
        padConfig = android.content.res.Configuration(newConfig)
        super.onConfigurationChanged(newConfig)
        when (PadKeepsSurface.onConfigChange(padKeepsSurface, diff)) {
            PadKeepsSurface.Action.NONE -> Unit
            PadKeepsSurface.Action.KEEP ->
                Log.i(OverlayRuntime.TAG, "pad keeps surface: config change 0x${Integer.toHexString(diff)} kept")
            PadKeepsSurface.Action.RECREATE -> {
                Log.i(OverlayRuntime.TAG, "pad keeps surface off: config change 0x${Integer.toHexString(diff)} re-created")
                recreate()
            }
        }
    }

    override fun onUserLeaveHint() {
        super.onUserLeaveHint()
        surfaceHold?.onUserLeave()
    }

    override fun dispatchKeyEvent(
        event: KeyEvent
    ): Boolean {
        // B70: a touchpad / mouse key (e.g. a secondary click's Back) does nothing, before the Back handling
        if (pointerGuard.consumeKey(event.source)) {
            return true
        }
        // B67: the N64 layout card goes at the first key-down (the key is not consumed: it goes on as today)
        if (event.action == KeyEvent.ACTION_DOWN) {
            n64CardView?.takeIf { it.visibility == View.VISIBLE }?.let { card ->
                card.visibility = View.GONE
                // B72 (a): the overlay's own padding back (a GONE card is not laid out again)
                if (n64CardTop) {
                    val o = stabilizationOverlay
                    o.setPadding(o.paddingLeft, N64LayoutCard.OVERLAY_BASE_TOP_PX, o.paddingRight, o.paddingBottom)
                }
            }
        }
        // B32: every key noted; a guide / Home-class key from a pad consumed here (null = today)
        if (surfaceHold?.onKey(event.keyCode, event.action == KeyEvent.ACTION_DOWN, event.source) == true) {
            return true
        }

        if (
            event.keyCode ==
            KeyEvent.KEYCODE_BACK
        ) {
            if (
                event.action ==
                KeyEvent.ACTION_UP
            ) {
                capturePausedFrameAndFinish()
            }

            return true
        }

        // B54: hold-to-join: an unclaimed pad's keys are its hold, never play (null = today)
        playerPrompt?.let { p ->
            if (p.onJoinKey(event.keyCode, event.action == KeyEvent.ACTION_DOWN, event.repeatCount,
                    event.device?.let { AndroidPadDevice(it) }, System.nanoTime() / 1_000_000L)) {
                return true
            }
        }

        if (
            !gameplayReleased
        ) {
            return true
        }

        if (
            controllerSender?.handleKeyEvent(
                event
            ) ==
            true
        ) {
            return true
        }

        return super.dispatchKeyEvent(
            event
        )
    }

    override fun dispatchGenericMotionEvent(
        event: MotionEvent
    ): Boolean {
        // B70: a touchpad / mouse motion (hover, scroll, a swipe) does nothing
        if (pointerGuard.consumeMotion(event.source)) {
            return true
        }
        if (
            !gameplayReleased
        ) {
            return true
        }

        if (
            controllerSender?.handleMotionEvent(
                event
            ) ==
            true
        ) {
            return true
        }

        return super.dispatchGenericMotionEvent(
            event
        )
    }


    // B70: a touchpad / mouse press or click reaches no view
    override fun dispatchTouchEvent(event: MotionEvent): Boolean {
        if (!exemptFromPointerGuard(event) && pointerGuard.consumeTouch(event.source)) {
            return true
        }
        return super.dispatchTouchEvent(event)
    }

    override fun dispatchTrackballEvent(event: MotionEvent): Boolean {
        if (pointerGuard.consumeTrackball()) {
            return true
        }
        return super.dispatchTrackballEvent(event)
    }

    // G6-HM3: the handheld activity's hooks (design `docs/memory/evidence/g6_hm1_2026-11-19/`, hashed before code, §1).
    // Each default is the code it replaced, so this activity (the onn's) runs as before; only HandheldStreamActivity
    // overrides them.
    protected open val streamOrientation: Int get() = ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE
    protected open fun wrapStreamLayer(streamLayer: FrameLayout): View = streamLayer
    protected open fun exemptFromPointerGuard(event: MotionEvent): Boolean = false
    protected open fun connectedPadDevices(): List<PadDevice> = AndroidPadDevice.connected()
    /** After the prompt's start response (the session's thread, not the UI's). */
    protected open fun onPlayersOpened(selfRestart: Boolean) {}
    /** On the UI thread, at each gameplay release. */
    protected open fun onGameplayReleased() {}
    protected open fun putHandheldReport(report: JSONObject) {}

    // B238: the game screen in use ("tv" here; the handheld screen overrides it), and the device's class from its
    // features (leanback = "tv", a touchscreen without it = "handheld", else none). Reports and heartbeats only.
    protected open val gameScreen: String get() = BuildIdentity.TV
    private val identityDeviceClass: String? by lazy {
        BuildIdentity.hashApkInBackground(this)   // B306: the APK's own hash, once, for the heartbeat
        BuildIdentity.deviceClassOf(packageManager)
    }
    // G6-SCREEN1 (H10, H11): each default is the code it replaced or nothing, as H1-H7.
    /** H10: the launched game's catalog `system` from the start reply (the session's thread). */
    protected open fun onGameSystem(system: String?) {}
    /** H11: the paused picture's stored preview from the surface's copy; the default is the expression it replaced. */
    protected open fun pausedFramePreview(source: Bitmap): Bitmap =
        Bitmap.createScaledBitmap(
            source,
            480,
            270,
            true
        )
    /** H12 (G6-SCREEN1b): the start reply's `game_session.widescreen` (null without it); the session's thread. */
    protected open fun onGameWidescreen(widescreen: Boolean?) {}
    protected val streamSurface: View get() = surfaceView
    protected val streamSender: NativeControllerSender? get() = controllerSender
    protected val streamPrompt: PlayerPrompt? get() = playerPrompt
    protected val streamSlots: PadSlots? get() = padSlots
    protected val gameplayLive: Boolean get() = gameplayReleased
    protected fun endToPausedFrame() = capturePausedFrameAndFinish()

    private fun httpPostJson(
        address: String,
        payload: JSONObject,
        identityAttempt: Int = 0
    ) {
        val body =
            payload.toString()
                .toByteArray(
                    Charsets.UTF_8
                )

        val connection =
            (
                URL(address).openConnection()
                    as HttpURLConnection
                ).apply {
                    requestMethod = "POST"
                    connectTimeout = 1_500
                    readTimeout = 1_500
                    doInput = true
                    doOutput = true
                    setRequestProperty(
                        "Content-Type",
                        "application/json"
                    )
                    setFixedLengthStreamingMode(
                        body.size
                    )
                }

        // G3-S2: the session header, only with identity_v2 on.
        PrivyHubIdentity.decorate(this, connection, address)

        try {
            connection.outputStream.use {
                it.write(body)
            }

            val code =
                connection.responseCode

            val stream =
                if (code in 200..299) {
                    connection.inputStream
                } else {
                    connection.errorStream
                }

            // G3-S2: the refusal body is read only with identity_v2 on.
            val errorBody =
                if (code !in 200..299 && PrivyHubIdentity.isEnabled(this)) {
                    stream?.bufferedReader()?.use { it.readText() }
                } else {
                    null
                }

            stream?.close()

            if (code !in 200..299) {
                val identity = PrivyHubIdentity.get(this)
                if (identity.onResponse(code, errorBody, identityAttempt)) {
                    return httpPostJson(address, payload, identityAttempt + 1)
                }
                throw IllegalStateException(
                    identity.refusalMessage(code, errorBody) ?: "HTTP $code"
                )
            }
        } finally {
            connection.disconnect()
        }
    }


    // CL-B1: a POST with a body; the same timeouts and error handling as
    // httpPost.
    private fun httpPostBody(
        address: String,
        body: ByteArray,
        contentType: String,
        readTimeoutMs: Int = 10_000,
        identityAttempt: Int = 0
    ): String {
        val connection =
            (URL(address).openConnection() as HttpURLConnection).apply {
                requestMethod = "POST"
                connectTimeout = 5_000
                readTimeout = readTimeoutMs
                doInput = true
                doOutput = true
                setRequestProperty("Content-Type", contentType)
                setFixedLengthStreamingMode(body.size)
            }

        // G3-S2: the session header, only with identity_v2 on.
        PrivyHubIdentity.decorate(this, connection, address)

        try {
            connection.outputStream.use { it.write(body) }

            val code = connection.responseCode
            val stream =
                if (code in 200..299) connection.inputStream else connection.errorStream
            val text = stream?.bufferedReader()?.use { it.readText() }.orEmpty()

            if (code !in 200..299) {
                // G3-S2: one fresh setup on a token refusal; the reason code shown.
                val identity = PrivyHubIdentity.get(this)
                if (identity.onResponse(code, text, identityAttempt)) {
                    return httpPostBody(address, body, contentType, readTimeoutMs, identityAttempt + 1)
                }
                identity.refusalMessage(code, text)?.let { throw IllegalStateException(it) }
                val message =
                    try {
                        JSONObject(text).optString("error", text)
                    } catch (_: Exception) {
                        text
                    }
                throw IllegalStateException(message.ifBlank { "HTTP $code" })
            }

            return text
        } finally {
            connection.disconnect()
        }
    }

    private fun httpPost(
        address: String,
        readTimeoutMs: Int =
            10_000,
        identityAttempt: Int = 0
    ): String {
        val connection =
            (
                URL(
                    address
                ).openConnection()
                    as HttpURLConnection
                ).apply {
                    requestMethod =
                        "POST"
                    connectTimeout =
                        5_000
                    readTimeout =
                        readTimeoutMs
                    doInput =
                        true
                }

        // G3-S2: the session header, only with identity_v2 on.
        PrivyHubIdentity.decorate(this, connection, address)

        try {
            val code =
                connection.responseCode

            val stream =
                if (
                    code in
                    200..299
                ) {
                    connection.inputStream
                } else {
                    connection.errorStream
                }

            val body =
                stream
                    ?.bufferedReader()
                    ?.use {
                        it.readText()
                    }
                    .orEmpty()

            if (
                code !in
                200..299
            ) {
                // G3-S2: one fresh setup on a token refusal; the reason code shown.
                val identity = PrivyHubIdentity.get(this)
                if (identity.onResponse(code, body, identityAttempt)) {
                    return httpPost(address, readTimeoutMs, identityAttempt + 1)
                }
                identity.refusalMessage(code, body)?.let { throw IllegalStateException(it) }
                val message =
                    try {
                        JSONObject(
                            body
                        ).optString(
                            "error",
                            body
                        )
                    } catch (_: Exception) {
                        body
                    }

                throw IllegalStateException(
                    message.ifBlank {
                        "HTTP $code"
                    }
                )
            }

            return body

        } finally {
            connection.disconnect()
        }
    }
}
