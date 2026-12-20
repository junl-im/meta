package dev.jarvis.voicelite

import android.app.KeyguardManager
import android.content.Context
import android.os.PowerManager
import android.os.SystemClock

/**
 * State for the transient, system-selected voice assistant surface.
 * No overlay permission, no window capture, no touch injection. Updates occur
 * on the app main thread. A new explicit wake/accepted command opens a window;
 * unrelated ambient microphone events never open one.
 */
internal object HudPresentation {
    private const val PREFS = "jarvis_hud"
    private const val ENABLED = "background_hud"
    const val REQUEST = "jarvis_hud_display"
    private var startedScreens = 0
    private var expires = 0L
    private var hardExpires = 0L
    private var serial = 0L
    private var dismissedSerial = -1L
    private var redirectUntil = 0L
    private var showAttempts = 0
    private var lastRequest = 0L
    var sessionVisible = false
        private set

    fun enabled(context: Context) = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        .getBoolean(ENABLED, true)

    fun setEnabled(context: Context, value: Boolean) {
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putBoolean(ENABLED, value).apply()
    }

    fun screenStarted() { startedScreens++ }
    fun screenStopped() { startedScreens = (startedScreens - 1).coerceAtLeast(0) }

    fun begin(durationMs: Long) {
        val now = SystemClock.uptimeMillis()
        serial++
        expires = now + durationMs
        hardExpires = now + 120_000L
        showAttempts = 0
        lastRequest = 0L
    }

    fun hold(durationMs: Long) {
        if (hardExpires == 0L) return
        expires = maxOf(expires, SystemClock.uptimeMillis() + durationMs).coerceAtMost(hardExpires)
    }

    fun tail(ms:Long){ if(hardExpires!=0L)expires=minOf(SystemClock.uptimeMillis()+ms,hardExpires) }

    fun engaged(): Boolean {
        val now = SystemClock.uptimeMillis()
        return VoiceWakeService.active && now < hardExpires &&
            (now < expires || VoiceWakeService.speaking || VoiceWakeService.thinking)
    }

    fun shouldShow(context: Context): Boolean =
        engaged() && startedScreens == 0 && dismissedSerial != serial && enabled(context) &&
            SystemClock.uptimeMillis() >= redirectUntil &&
            context.getSystemService(PowerManager::class.java).isInteractive &&
            !context.getSystemService(KeyguardManager::class.java).isKeyguardLocked

    fun mayRequest(context: Context): Boolean {
        val now = SystemClock.uptimeMillis()
        return shouldShow(context) && !sessionVisible && showAttempts < 3 &&
            (lastRequest == 0L || now - lastRequest >= 1_300L)
    }

    fun requested() { lastRequest = SystemClock.uptimeMillis(); showAttempts++ }
    fun shown() { sessionVisible = true }
    fun hidden(userDismissed: Boolean) {
        sessionVisible = false
        if (userDismissed) dismissedSerial = serial
    }
    fun launching() {
        sessionVisible = false
        redirectUntil = SystemClock.uptimeMillis() + 850L
        // A system app launch may replace the voice session; allow a new HUD.
        lastRequest = 0L
        showAttempts = 0
    }
    fun reset() {
        expires = 0L; hardExpires = 0L; redirectUntil = 0L
        lastRequest = 0L; showAttempts = 0; sessionVisible = false
    }
}
