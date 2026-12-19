package dev.freedive

import android.Manifest
import android.app.KeyguardManager
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageManager
import android.content.pm.ServiceInfo
import android.os.Bundle
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.os.PowerManager
import android.os.SystemClock
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.widget.Toast

/**
 * V0.3 opt-in foreground microphone service.
 *
 * Re-arms the on-device speech recognizer AFTER Freedive closes its task UI,
 * never runs a second recognizer concurrently, and ends on screen-off.
 * This is NOT a DSP hotword engine or a promise of permanent background
 * listening on every Android build.
 */
class JarvisWakeService : Service() {
    companion object {
        const val ACTION_STOP = "dev.freedive.jarvis.STOP"
        private const val CHANNEL = "jarvis_wake_status"
        private const val NOTIFY_ID = 2718
        private const val MAX_ERRORS = 6
        private const val MAX_TASK_WAIT_MS = 330_000L

        @Volatile var active = false
            private set
        @Volatile var phase: String = "대기 꺼짐"
            private set
    }

    private val main = Handler(Looper.getMainLooper())
    private var recognizer: SpeechRecognizer? = null
    private var epoch = 0
    private var errors = 0
    private var stopping = false
    private var handingOff = false
    private var handedOffAt = 0L

    private val retry = Runnable { beginListening() }
    private val monitor = object : Runnable {
        override fun run() {
            if (!active || stopping || !handingOff) return
            if (!unlockedAndInteractive()) {
                stopSelf()
                return
            }
            val control = ControlService.connected
            if (control == null || SystemClock.elapsedRealtime() - handedOffAt > MAX_TASK_WAIT_MS) {
                stopSelf()
                return
            }
            val elapsed = SystemClock.elapsedRealtime() - handedOffAt
            if (elapsed < 1_200 || control.jarvisBusy) {
                main.postDelayed(this, 800L)
                return
            }
            // Task UI has closed (or its receipt auto-dismissed).
            control.hide()
            handingOff = false
            errors = 0
            updatePhase("자비스 호출 대기 중")
            main.postDelayed(retry, 900L)
        }
    }

    private val screenOff = object : BroadcastReceiver() {
        override fun onReceive(context: Context?, intent: Intent?) {
            if (intent?.action == Intent.ACTION_SCREEN_OFF) stopSelf()
        }
    }

    override fun onCreate() {
        super.onCreate()
        registerReceiver(screenOff, IntentFilter(Intent.ACTION_SCREEN_OFF))
        getSystemService(NotificationManager::class.java).createNotificationChannel(
            NotificationChannel(CHANNEL, "자비스 호출 대기", NotificationManager.IMPORTANCE_LOW)
        )
    }

    private fun unlockedAndInteractive(): Boolean =
        getSystemService(PowerManager::class.java).isInteractive &&
            !getSystemService(KeyguardManager::class.java).isKeyguardLocked

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_STOP) {
            stopSelf()
            return START_NOT_STICKY
        }
        if (active) return START_NOT_STICKY
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED ||
            !SpeechRecognizer.isOnDeviceRecognitionAvailable(this) || !unlockedAndInteractive() ||
            ControlService.connected == null) {
            Toast.makeText(this, "Freedive 접근성, 마이크, 한국어 음성 엔진 및 잠금 상태를 확인하세요",
                Toast.LENGTH_LONG).show()
            stopSelf()
            return START_NOT_STICKY
        }
        try {
            startForeground(NOTIFY_ID, notification("호출 대기 시작 중"),
                ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE)
            active = true
            updatePhase("자비스 호출 대기 중")
            beginListening()
        } catch (_: Exception) {
            Toast.makeText(this, "자비스 호출 대기 시작 실패", Toast.LENGTH_LONG).show()
            stopSelf()
        }
        return START_NOT_STICKY
    }

    private fun notification(description: String): Notification {
        val stop = PendingIntent.getService(this, 2,
            Intent(this, JarvisWakeService::class.java).setAction(ACTION_STOP),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        val open = PendingIntent.getActivity(this, 1,
            Intent(this, JarvisWakeActivity::class.java),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        return Notification.Builder(this, CHANNEL)
            .setContentTitle("JARVIS · $description")
            .setContentText("화면 켜짐·잠금 해제 시 사용 / 알림에서 언제든 중지")
            .setSmallIcon(android.R.drawable.ic_btn_speak_now)
            .setContentIntent(open)
            .setOngoing(true)
            .addAction(android.R.drawable.ic_menu_close_clear_cancel, "중지", stop)
            .build()
    }

    private fun updatePhase(value: String) {
        phase = value
        if (active) getSystemService(NotificationManager::class.java)
            .notify(NOTIFY_ID, notification(value))
    }

    private fun releaseRecognizer() {
        epoch += 1
        val previous = recognizer
        recognizer = null
        try { previous?.cancel() } catch (_: Exception) { }
        try { previous?.destroy() } catch (_: Exception) { }
    }

    private fun again(delay: Long = 650L, failed: Boolean = false) {
        if (stopping || !active || handingOff) return
        releaseRecognizer()
        errors = if (failed) errors + 1 else 0
        if (errors >= MAX_ERRORS) {
            Toast.makeText(this, "자비스 음성 엔진 오류로 대기를 중지했습니다", Toast.LENGTH_LONG).show()
            stopSelf()
            return
        }
        main.removeCallbacks(retry)
        main.postDelayed(retry, if (failed) maxOf(900L, delay) else delay)
    }

    private fun beginListening() {
        if (!active || stopping || handingOff) return
        if (!unlockedAndInteractive()) {
            stopSelf()
            return
        }
        val control = ControlService.connected ?: return stopSelf()
        // Do not take the mic away from a user-opened Freedive voice panel.
        if (control.jarvisBusy) {
            main.postDelayed(retry, 1_000L)
            return
        }
        // Hide the leftover Freedive floating handle during quiet wake standby.
        if (control.showing) control.hide()
        releaseRecognizer()
        val serial = epoch
        val request = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE, "ko-KR")
            putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, false)
            putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE, true)
        }
        try {
            recognizer = SpeechRecognizer.createOnDeviceSpeechRecognizer(this).apply {
                setRecognitionListener(object : RecognitionListener {
                    override fun onResults(results: Bundle?) {
                        if (serial == epoch) parseFinal(results)
                    }
                    override fun onError(code: Int) {
                        if (serial != epoch) return
                        val ordinarySilence = code == SpeechRecognizer.ERROR_NO_MATCH ||
                            code == SpeechRecognizer.ERROR_SPEECH_TIMEOUT
                        again(if (ordinarySilence) 650L else 1_400L, failed = !ordinarySilence)
                    }
                    override fun onReadyForSpeech(params: Bundle?) = Unit
                    override fun onBeginningOfSpeech() = Unit
                    override fun onRmsChanged(rmsdB: Float) = Unit
                    override fun onBufferReceived(buffer: ByteArray?) = Unit
                    override fun onEndOfSpeech() = Unit
                    override fun onPartialResults(results: Bundle?) = Unit
                    override fun onEvent(eventType: Int, params: Bundle?) = Unit
                })
                startListening(request)
            }
        } catch (_: Exception) {
            again(1_600L, failed = true)
        }
    }

    private fun parseFinal(bundle: Bundle?) {
        @Suppress("DEPRECATION")
        val alternatives = bundle?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION).orEmpty()
        val command = alternatives.firstNotNullOfOrNull(JarvisWakeMatcher::commandAfterWake)
        if (command == null) return again(500L)
        handingOff = true
        main.removeCallbacks(retry)
        releaseRecognizer()
        val control = ControlService.connected
        control?.showJarvisOrb()
        updatePhase("명령 처리 중")
        // Allow Android's recognizer to release microphone access before Pip starts.
        main.postDelayed({
            if (!active || stopping) return@postDelayed
            if (!unlockedAndInteractive()) return@postDelayed stopSelf()
            val target = ControlService.connected
            val started = if (command.isBlank()) target?.startListening() == true
                else target?.startGoal(command.take(512)) == true
            if (!started) {
                target?.hideJarvisOrb()
                handingOff = false
                updatePhase("다시 호출 대기")
                main.postDelayed(retry, 1_000L)
            } else {
                handedOffAt = SystemClock.elapsedRealtime()
                main.postDelayed(monitor, 1_350L)
            }
        }, 480L)
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onDestroy() {
        stopping = true
        active = false
        phase = "대기 꺼짐"
        main.removeCallbacksAndMessages(null)
        releaseRecognizer()
        ControlService.connected?.hideJarvisOrb()
        try { unregisterReceiver(screenOff) } catch (_: IllegalArgumentException) { }
        super.onDestroy()
    }
}
