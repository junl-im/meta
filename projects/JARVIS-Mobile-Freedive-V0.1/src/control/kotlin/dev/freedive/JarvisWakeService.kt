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
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.widget.Toast

/**
 * V0.1 foreground-only setup, unlocked phone use.
 * NOT a low-power always-on DSP wake-word implementation.
 */
class JarvisWakeService : Service(), RecognitionListener {
    companion object {
        const val ACTION_STOP = "dev.freedive.jarvis.STOP"
        private const val CHANNEL = "jarvis_wake_status"
        private const val NOTIFY_ID = 2718
        @Volatile var active = false
            private set
    }
    private val main = Handler(Looper.getMainLooper())
    private var recognizer: SpeechRecognizer? = null
    private var stopping = false
    private var triggered = false
    private var errors = 0
    private val retry = Runnable { listen() }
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

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_STOP) {
            stopSelf()
            return START_NOT_STICKY
        }
        if (active) return START_NOT_STICKY
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED ||
            !SpeechRecognizer.isOnDeviceRecognitionAvailable(this) ||
            getSystemService(KeyguardManager::class.java).isKeyguardLocked) {
            Toast.makeText(this, "마이크·온디바이스 음성 인식·잠금 상태 확인 필요", Toast.LENGTH_LONG).show()
            stopSelf()
            return START_NOT_STICKY
        }
        try {
            startForeground(NOTIFY_ID, notification(), ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE)
            recognizer = SpeechRecognizer.createOnDeviceSpeechRecognizer(this).apply {
                setRecognitionListener(this@JarvisWakeService)
            }
            active = true
            listen()
        } catch (_: Exception) {
            Toast.makeText(this, "자비스 호출 대기 시작 실패", Toast.LENGTH_LONG).show()
            stopSelf()
        }
        return START_NOT_STICKY
    }

    private fun notification(): Notification {
        val stop = PendingIntent.getService(this, 2,
            Intent(this, JarvisWakeService::class.java).setAction(ACTION_STOP),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        val open = PendingIntent.getActivity(this, 1,
            Intent(this, JarvisWakeActivity::class.java),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        return Notification.Builder(this, CHANNEL)
            .setContentTitle("자비스 호출 대기 중")
            .setContentText("화면이 켜진 상태에서 '자비스'라고 부르세요")
            .setSmallIcon(android.R.drawable.ic_btn_speak_now)
            .setContentIntent(open)
            .setOngoing(true)
            .addAction(android.R.drawable.ic_menu_close_clear_cancel, "중지", stop)
            .build()
    }

    private fun listen() {
        if (stopping || triggered || !active) return
        val request = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE, "ko-KR")
            putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, true)
            putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE, true)
        }
        try { recognizer?.startListening(request) }
        catch (_: Exception) { again(1000L) }
    }

    private fun again(ms: Long = 450L) {
        if (stopping || triggered) return
        main.removeCallbacks(retry)
        main.postDelayed(retry, ms)
    }

    private fun inspect(bundle: Bundle?) {
        if (triggered || stopping) return
        @Suppress("DEPRECATION")
        val alternatives = bundle?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION).orEmpty()
        val command = alternatives.firstNotNullOfOrNull { JarvisWakeMatcher.commandAfterWake(it) }
            ?: return
        triggered = true
        main.removeCallbacks(retry)
        recognizer?.cancel()
        recognizer?.destroy()
        recognizer = null
        main.postDelayed({
            val unlocked = !getSystemService(KeyguardManager::class.java).isKeyguardLocked
            val control = ControlService.connected
            val started = unlocked && (if (command.isBlank()) control?.startListening()
                else control?.startGoal(command.take(512))) == true
            if (!started) Toast.makeText(this,
                "Freedive Control 접근성을 켜고 잠금을 해제하세요", Toast.LENGTH_LONG).show()
            stopSelf()
        }, 650L)
    }

    // Wait for the FINAL transcript so the command following "자비스" is not lost.
    override fun onPartialResults(results: Bundle?) = Unit
    override fun onResults(results: Bundle?) {
        inspect(results)
        errors = 0
        again()
    }
    override fun onError(error: Int) {
        errors += 1
        again(if (errors > 3) 1800L else 600L)
    }
    override fun onReadyForSpeech(params: Bundle?) = Unit
    override fun onBeginningOfSpeech() = Unit
    override fun onRmsChanged(rmsdB: Float) = Unit
    override fun onBufferReceived(buffer: ByteArray?) = Unit
    override fun onEndOfSpeech() = Unit
    override fun onEvent(eventType: Int, params: Bundle?) = Unit
    override fun onBind(intent: Intent?): IBinder? = null

    override fun onDestroy() {
        stopping = true
        active = false
        main.removeCallbacksAndMessages(null)
        recognizer?.cancel()
        recognizer?.destroy()
        recognizer = null
        try { unregisterReceiver(screenOff) } catch (_: IllegalArgumentException) { }
        super.onDestroy()
    }
}
