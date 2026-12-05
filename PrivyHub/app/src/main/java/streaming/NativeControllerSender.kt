package com.safeiot.privyhub.streaming

import android.view.InputDevice
import android.view.KeyEvent
import android.view.MotionEvent
import java.net.DatagramPacket
import java.net.DatagramSocket
import java.net.InetAddress
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.concurrent.atomic.AtomicLong
import kotlin.concurrent.thread
import kotlin.math.abs
import kotlin.math.roundToInt

data class NativeControllerMetrics(
    val packetsSent: Long,
    val sendErrors: Long,
    val motionEvents: Long,
    val lx: Int,
    val ly: Int,
    val rx: Int,
    val ry: Int,
    val hatX: Int,
    val hatY: Int
)

class NativeControllerSender(
    private val host: String,
    private val port: Int
) {
    companion object {
        const val FOUR_PLAYER_POC_VERSION =
            "four_player_poc_v0.1"

        private const val PLAYER_COUNT =
            4

        private const val XUSB_DPAD_UP = 0x0001
        private const val XUSB_DPAD_DOWN = 0x0002
        private const val XUSB_DPAD_LEFT = 0x0004
        private const val XUSB_DPAD_RIGHT = 0x0008
        private const val XUSB_START = 0x0010
        private const val XUSB_BACK = 0x0020
        private const val XUSB_LEFT_THUMB = 0x0040
        private const val XUSB_RIGHT_THUMB = 0x0080
        private const val XUSB_LEFT_SHOULDER = 0x0100
        private const val XUSB_RIGHT_SHOULDER = 0x0200
        private const val XUSB_A = 0x1000
        private const val XUSB_B = 0x2000
        private const val XUSB_X = 0x4000
        private const val XUSB_Y = 0x8000
    }

    private data class State(
        var buttons: Int = 0,
        var lx: Short = 0,
        var ly: Short = 0,
        var rx: Short = 0,
        var ry: Short = 0,
        var lt: Int = 0,
        var rt: Int = 0,
        var digitalLt: Boolean = false,
        var digitalRt: Boolean = false,
        var hatX: Int = 0,
        var hatY: Int = 0
    )

    private val states =
        Array(PLAYER_COUNT) {
            State()
        }

    private val devicePlayers =
        mutableMapOf<String, Int>()

    private val lock =
        Any()

    private val packetsSent =
        AtomicLong(0)

    private val sendErrors =
        AtomicLong(0)

    private val motionEvents =
        AtomicLong(0)

    // B7: the stall signal's tick (StallMonitor via the activity; null = today)
    @Volatile
    var stallTick: ((Long) -> ByteArray?)? = null

    // B10: the loss guard's keyframe request (LossGuard.takeRequest via the activity; null = today)
    @Volatile
    var keyframeTick: (() -> ByteArray?)? = null

    // B234: the press stamp and the hub's frame tags (debug.privyhub.press_timing=1 via the activity; null = today)
    @Volatile
    var pressTiming: PressTiming? = null

    // B249: debug.privyhub.send_on_event=1 (via the activity): a new input wakes the send loop at once instead of
    // waiting out its 8 ms sleep (the loop stays the keep-alive). false = today: Thread.sleep(8), nothing woken.
    @Volatile
    var sendOnEvent: Boolean = false

    @Volatile
    private var sendThread: Thread? = null

    private fun wakeSender() {
        if (sendOnEvent) sendThread?.let { java.util.concurrent.locks.LockSupport.unpark(it) }
    }

    // B34: stable slots, gamepads only (debug.privyhub.pad_slots=stable via the activity; null = today)
    @Volatile
    var padSlots: PadSlots? = null
    var connectedPads: () -> List<PadDevice> = { emptyList() }

    // B41: the player prompt over the stable slots (debug.privyhub.player_prompt=1 via the activity; null = today)
    @Volatile
    var playerPrompt: PlayerPrompt? = null

    @Volatile
    private var running =
        false

    private var worker:
        Thread? =
        null

    fun start() {
        if (running) {
            return
        }

        synchronized(lock) {
            devicePlayers.clear()

            for (state in states) {
                resetState(state)
            }
        }

        // B34: the connected pads keep or take their slots (null = today)
        // B41: with the prompt, no pre-assignment: the first press claims (null = B34's line)
        val prompt = playerPrompt
        if (prompt != null) prompt.beginStart(connectedPads()) else padSlots?.beginStart(connectedPads())

        running = true

        worker =
            thread(
                start = true,
                isDaemon = true,
                name = "PrivyHub-Native-Controller"
            ) {
                sendLoop()
            }
    }

    fun stop() {
        synchronized(lock) {
            for (state in states) {
                resetState(state)
            }

            devicePlayers.clear()
        }

        running = false

        try {
            worker?.join(500)
        } catch (_: InterruptedException) {
            Thread.currentThread().interrupt()
        }

        worker = null
    }

    fun snapshot():
        NativeControllerMetrics {
        val current =
            synchronized(lock) {
                states[0].copy()
            }

        return NativeControllerMetrics(
            packetsSent = packetsSent.get(),
            sendErrors = sendErrors.get(),
            motionEvents = motionEvents.get(),
            lx = current.lx.toInt(),
            ly = current.ly.toInt(),
            rx = current.rx.toInt(),
            ry = current.ry.toInt(),
            hatX = current.hatX,
            hatY = current.hatY
        )
    }

    fun handleKeyEvent(
        event: KeyEvent
    ): Boolean {
        val bit =
            when (event.keyCode) {
                KeyEvent.KEYCODE_DPAD_UP -> XUSB_DPAD_UP
                KeyEvent.KEYCODE_DPAD_DOWN -> XUSB_DPAD_DOWN
                KeyEvent.KEYCODE_DPAD_LEFT -> XUSB_DPAD_LEFT
                KeyEvent.KEYCODE_DPAD_RIGHT -> XUSB_DPAD_RIGHT
                KeyEvent.KEYCODE_BUTTON_START -> XUSB_START
                KeyEvent.KEYCODE_BUTTON_SELECT -> XUSB_BACK
                KeyEvent.KEYCODE_BUTTON_THUMBL -> XUSB_LEFT_THUMB
                KeyEvent.KEYCODE_BUTTON_THUMBR -> XUSB_RIGHT_THUMB
                KeyEvent.KEYCODE_BUTTON_L1 -> XUSB_LEFT_SHOULDER
                KeyEvent.KEYCODE_BUTTON_R1 -> XUSB_RIGHT_SHOULDER
                KeyEvent.KEYCODE_BUTTON_A -> XUSB_A
                KeyEvent.KEYCODE_BUTTON_B -> XUSB_B
                KeyEvent.KEYCODE_BUTTON_X -> XUSB_X
                KeyEvent.KEYCODE_BUTTON_Y -> XUSB_Y
                else -> 0
            }

        val isDigitalTrigger =
            event.keyCode == KeyEvent.KEYCODE_BUTTON_L2 ||
                event.keyCode == KeyEvent.KEYCODE_BUTTON_R2

        if (bit == 0 && !isDigitalTrigger) {
            return false
        }

        val device =
            event.device
                ?: return false

        if (!isControllerDevice(device)) {
            return false
        }

        // B41: the prompt's slots (null = today's line); B54: only a joined pad has one (the join is a hold)
        val prompt = playerPrompt
        val player =
            (if (prompt != null) prompt.slotForKey(
                AndroidPadDevice(device), event.keyCode, event.action == KeyEvent.ACTION_DOWN,
                System.nanoTime() / 1_000_000L, connectedPads,
                // B46: a repeat never claims
                repeat = event.repeatCount
            ) else playerForDevice(device))
                ?: return false

        synchronized(lock) {
            val state = states[player]

            if (bit != 0) {
                if (event.action == KeyEvent.ACTION_DOWN) {
                    state.buttons =
                        state.buttons or bit
                } else if (event.action == KeyEvent.ACTION_UP) {
                    state.buttons =
                        state.buttons and bit.inv()
                }
            }

            if (event.keyCode == KeyEvent.KEYCODE_BUTTON_L2) {
                state.digitalLt =
                    event.action == KeyEvent.ACTION_DOWN
            }

            if (event.keyCode == KeyEvent.KEYCODE_BUTTON_R2) {
                state.digitalRt =
                    event.action == KeyEvent.ACTION_DOWN
            }

            // B234: the newest input event (null = today)
            pressTiming?.noteEvent(event.eventTime, event.action == KeyEvent.ACTION_DOWN && event.repeatCount == 0)
            wakeSender()   // B249 (false = today: nothing)
        }

        return true
    }

    fun handleMotionEvent(
        event: MotionEvent
    ): Boolean {
        if (event.action != MotionEvent.ACTION_MOVE) {
            return false
        }

        val source = event.source

        val isJoystick =
            (source and InputDevice.SOURCE_JOYSTICK) ==
                InputDevice.SOURCE_JOYSTICK

        val isGamepad =
            (source and InputDevice.SOURCE_GAMEPAD) ==
                InputDevice.SOURCE_GAMEPAD

        val device =
            event.device
                ?: return false

        val hasGameAxes =
            device.getMotionRange(
                MotionEvent.AXIS_X,
                source
            ) != null ||
                device.getMotionRange(
                    MotionEvent.AXIS_Y,
                    source
                ) != null ||
                device.getMotionRange(
                    MotionEvent.AXIS_HAT_X,
                    source
                ) != null ||
                device.getMotionRange(
                    MotionEvent.AXIS_HAT_Y,
                    source
                ) != null

        if (!isJoystick && !isGamepad && !hasGameAxes) {
            return false
        }

        // B41: a stick never claims (null = today's line)
        val prompt = playerPrompt
        val player =
            (if (prompt != null) prompt.slotForMotion(AndroidPadDevice(device), connectedPads) else playerForDevice(device))
                ?: return false

        val lx =
            stickAxis(
                event,
                device,
                MotionEvent.AXIS_X
            )

        val ly =
            stickAxis(
                event,
                device,
                MotionEvent.AXIS_Y
            )

        val rightX =
            when {
                device.getMotionRange(
                    MotionEvent.AXIS_Z,
                    source
                ) != null ->
                    MotionEvent.AXIS_Z

                device.getMotionRange(
                    MotionEvent.AXIS_RX,
                    source
                ) != null ->
                    MotionEvent.AXIS_RX

                else ->
                    MotionEvent.AXIS_Z
            }

        val rightY =
            when {
                device.getMotionRange(
                    MotionEvent.AXIS_RZ,
                    source
                ) != null ->
                    MotionEvent.AXIS_RZ

                device.getMotionRange(
                    MotionEvent.AXIS_RY,
                    source
                ) != null ->
                    MotionEvent.AXIS_RY

                else ->
                    MotionEvent.AXIS_RZ
            }

        val rx =
            stickAxis(
                event,
                device,
                rightX
            )

        val ry =
            stickAxis(
                event,
                device,
                rightY
            )

        val lt =
            triggerAxis(
                event,
                device,
                MotionEvent.AXIS_LTRIGGER,
                MotionEvent.AXIS_BRAKE
            )

        val rt =
            triggerAxis(
                event,
                device,
                MotionEvent.AXIS_RTRIGGER,
                MotionEvent.AXIS_GAS
            )

        val hatX =
            event.getAxisValue(
                MotionEvent.AXIS_HAT_X
            )

        val hatY =
            event.getAxisValue(
                MotionEvent.AXIS_HAT_Y
            )

        val hatXDigital =
            when {
                hatX <= -0.5f -> -1
                hatX >= 0.5f -> 1
                else -> 0
            }

        val hatYDigital =
            when {
                hatY <= -0.5f -> -1
                hatY >= 0.5f -> 1
                else -> 0
            }

        synchronized(lock) {
            val state = states[player]
            val buttonsBefore = state.buttons

            state.lx = toStick(lx)
            state.ly = toStick(-ly)
            state.rx = toStick(rx)
            state.ry = toStick(-ry)
            state.lt = toTrigger(lt)
            state.rt = toTrigger(rt)
            state.hatX = hatXDigital
            state.hatY = hatYDigital

            val dpadMask =
                XUSB_DPAD_UP or
                    XUSB_DPAD_DOWN or
                    XUSB_DPAD_LEFT or
                    XUSB_DPAD_RIGHT

            state.buttons =
                state.buttons and dpadMask.inv()

            if (hatXDigital < 0) {
                state.buttons =
                    state.buttons or XUSB_DPAD_LEFT
            } else if (hatXDigital > 0) {
                state.buttons =
                    state.buttons or XUSB_DPAD_RIGHT
            }

            if (hatYDigital < 0) {
                state.buttons =
                    state.buttons or XUSB_DPAD_UP
            } else if (hatYDigital > 0) {
                state.buttons =
                    state.buttons or XUSB_DPAD_DOWN
            }

            // B234: the newest input event; a d-pad newly down is a press (null = today)
            pressTiming?.noteEvent(event.eventTime, (state.buttons and buttonsBefore.inv()) != 0)
            wakeSender()   // B249 (false = today: nothing)
        }

        motionEvents.incrementAndGet()

        return true
    }

    private fun isControllerDevice(
        device: InputDevice
    ): Boolean {
        val sources = device.sources

        return (
            (sources and InputDevice.SOURCE_GAMEPAD) ==
                InputDevice.SOURCE_GAMEPAD
        ) || (
            (sources and InputDevice.SOURCE_JOYSTICK) ==
                InputDevice.SOURCE_JOYSTICK
        )
    }

    private fun playerForDevice(
        device: InputDevice
    ): Int? {
        // B34: by the device's key, eligible pads only (null = today's first-input order)
        padSlots?.let { return it.slotFor(AndroidPadDevice(device), connectedPads) }

        val descriptor =
            device.descriptor
                ?.takeIf {
                    it.isNotBlank()
                }
                ?: "id:${device.id}"

        return synchronized(lock) {
            devicePlayers[descriptor]
                ?: run {
                    val assigned =
                        (0 until PLAYER_COUNT)
                            .firstOrNull {
                                it !in devicePlayers.values
                            }

                    if (assigned != null) {
                        devicePlayers[descriptor] =
                            assigned
                    }

                    assigned
                }
        }
    }

    private fun resetState(
        state: State
    ) {
        state.buttons = 0
        state.lx = 0
        state.ly = 0
        state.rx = 0
        state.ry = 0
        state.lt = 0
        state.rt = 0
        state.digitalLt = false
        state.digitalRt = false
        state.hatX = 0
        state.hatY = 0
    }

    private fun stickAxis(
        event: MotionEvent,
        device: InputDevice,
        axis: Int
    ): Float {
        val range =
            device.getMotionRange(
                axis,
                event.source
            )
                ?: return 0f

        val value =
            event.getAxisValue(axis)

        return if (abs(value) <= range.flat) {
            0f
        } else {
            value.coerceIn(-1f, 1f)
        }
    }

    private fun triggerAxis(
        event: MotionEvent,
        device: InputDevice,
        primary: Int,
        fallback: Int
    ): Float {
        val source = event.source

        val axis =
            if (
                device.getMotionRange(
                    primary,
                    source
                ) != null
            ) {
                primary
            } else {
                fallback
            }

        val range =
            device.getMotionRange(
                axis,
                source
            )
                ?: return 0f

        val raw =
            event.getAxisValue(axis)

        val span =
            range.max - range.min

        if (span <= 0f) {
            return raw.coerceIn(0f, 1f)
        }

        return (
            (raw - range.min) / span
        ).coerceIn(0f, 1f)
    }

    private fun toStick(
        value: Float
    ): Short {
        val scaled =
            (
                value.coerceIn(-1f, 1f) *
                    32767f
            ).roundToInt()

        return scaled.coerceIn(
            -32768,
            32767
        ).toShort()
    }

    private fun toTrigger(
        value: Float
    ): Int {
        return (
            value.coerceIn(0f, 1f) *
                255f
        ).roundToInt()
            .coerceIn(
                0,
                255
            )
    }

    /** B352: the pad's socket could not be opened (one retry): the stream screen closes in words. */
    @Volatile
    var onBindFailed: (() -> Unit)? = null

    private fun sendLoop() {
        val address =
            try {
                InetAddress.getByName(host)
            } catch (_: Exception) {
                sendErrors.incrementAndGet()
                running = false
                return
            }

        // B352: the pad's socket never ends the app (one retry, then words)
        val socket =
            try {
                BindSoft.open({ DatagramSocket() })
            } catch (_: Exception) {
                null
            }
        if (socket == null) {
            sendErrors.incrementAndGet()
            running = false
            onBindFailed?.invoke()
            return
        }

        var sequence = 0

        try {
            socket.connect(
                address,
                port
            )

            // B234: the hub's frame tags arrive on this socket (null = today: nothing reads it)
            pressTiming?.let { pt -> startTagReader(socket, pt) }
            sendThread = Thread.currentThread()   // B249: the thread a new input wakes (only with sendOnEvent)

            while (running) {
                val snapshots =
                    synchronized(lock) {
                        Array(PLAYER_COUNT) {
                            states[it].copy()
                        }
                    }
                // B234: one stamp for this loop's packets (null = today: flags 0, the send time)
                val stamp = pressTiming?.stamp()

                for (
                    player in
                    0 until PLAYER_COUNT
                ) {
                    val snapshot =
                        snapshots[player]

                    val lt =
                        maxOf(
                            snapshot.lt,
                            if (snapshot.digitalLt) {
                                255
                            } else {
                                0
                            }
                        )

                    val rt =
                        maxOf(
                            snapshot.rt,
                            if (snapshot.digitalRt) {
                                255
                            } else {
                                0
                            }
                        )

                    val data =
                        ByteBuffer.allocate(36)
                            .order(
                                ByteOrder.LITTLE_ENDIAN
                            )
                            .apply {
                                put(
                                    byteArrayOf(
                                        'P'.code.toByte(),
                                        'H'.code.toByte(),
                                        'I'.code.toByte(),
                                        '1'.code.toByte()
                                    )
                                )
                                put(1.toByte())
                                put(player.toByte())
                                putShort((stamp?.first ?: 0).toShort())
                                putInt(sequence)
                                putLong(
                                    stamp?.second ?: (System.nanoTime() /
                                        1000L)
                                )
                                putInt(snapshot.buttons)
                                putShort(snapshot.lx)
                                putShort(snapshot.ly)
                                putShort(snapshot.rx)
                                putShort(snapshot.ry)
                                putShort(lt.toShort())
                                putShort(rt.toShort())
                            }
                            .array()

                    try {
                        socket.send(
                            DatagramPacket(
                                data,
                                data.size
                            )
                        )

                        packetsSent.incrementAndGet()
                    } catch (_: Exception) {
                        sendErrors.incrementAndGet()
                    }

                    sequence += 1
                }

                // B7: a stall / stall_end datagram when one is due (null = today)
                stallTick?.invoke(System.nanoTime() / 1_000_000L)?.let { d ->
                    try { socket.send(DatagramPacket(d, d.size)) } catch (_: Exception) { sendErrors.incrementAndGet() }
                }

                // B10: the loss guard's one keyframe_request per episode (null = today)
                keyframeTick?.invoke()?.let { d ->
                    try { socket.send(DatagramPacket(d, d.size)) } catch (_: Exception) { sendErrors.incrementAndGet() }
                }

                if (sendOnEvent) {
                    // B249: up to 8 ms, or until a new input wakes it (the loop stays the keep-alive)
                    java.util.concurrent.locks.LockSupport.parkNanos(8_000_000L)
                    if (Thread.currentThread().isInterrupted) break
                } else {
                    try {
                        Thread.sleep(8)
                    } catch (_: InterruptedException) {
                        Thread.currentThread().interrupt()
                        break
                    }
                }
            }
        } finally {
            try {
                socket.close()
            } catch (_: Exception) {
            }
        }
    }

    /** B32: every player's state neutral (no button held, sticks centred); the device map and the loop are kept. */
    // B234: the hub's PHF1 frame tags, read until the socket closes
    private fun startTagReader(socket: DatagramSocket, pt: PressTiming) {
        Thread({
            val buf = ByteArray(256)
            while (running && !socket.isClosed) {
                try {
                    val p = DatagramPacket(buf, buf.size)
                    socket.receive(p)
                    pt.onTag(p.data, p.length)
                } catch (_: Exception) {
                    if (socket.isClosed) break
                }
            }
        }, "PrivyHub-Press-Tags").apply { isDaemon = true; start() }
    }

    fun neutralize() {
        synchronized(lock) {
            for (state in states) {
                resetState(state)
            }
        }
    }

    /**
     * G6-HM2: one player's whole state from a source with no InputDevice (the touch pad), under the lock. The touch
     * pad is the only source for its player, so the state is overwritten (digital triggers and the hat cleared);
     * `ly` / `ry` are positive up, as [handleMotionEvent] stores them. False, nothing written, outside 0..3. Only the
     * handheld activity calls it (design `g6_hm1_2026-11-19` §3); the send loop is unchanged.
     */
    fun writePlayerState(
        player: Int, buttons: Int, lx: Short, ly: Short, rx: Short, ry: Short, lt: Int, rt: Int,
        eventTimeMs: Long = -1L
    ): Boolean {
        if (player !in 0 until PLAYER_COUNT) return false
        synchronized(lock) {
            val state = states[player]
            val buttonsBefore = state.buttons
            // B238: a write that changes the state is an input event for press timing, as the key and motion
            // handlers' are (pressTiming null = today: nothing noted); a button newly down is a press
            val changed = state.buttons != buttons || state.lx != lx || state.ly != ly || state.rx != rx ||
                state.ry != ry || state.lt != lt.coerceIn(0, 255) || state.rt != rt.coerceIn(0, 255) ||
                state.digitalLt || state.digitalRt || state.hatX != 0 || state.hatY != 0
            state.buttons = buttons
            state.lx = lx
            state.ly = ly
            state.rx = rx
            state.ry = ry
            state.lt = lt.coerceIn(0, 255)
            state.rt = rt.coerceIn(0, 255)
            state.digitalLt = false
            state.digitalRt = false
            state.hatX = 0
            state.hatY = 0
            if (changed) {
                pressTiming?.noteEvent(if (eventTimeMs >= 0L) eventTimeMs else System.nanoTime() / 1_000_000L,
                                       (buttons and buttonsBefore.inv()) != 0)
                wakeSender()   // B249 (false = today: nothing)
            }
        }
        return true
    }
}
