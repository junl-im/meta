package dev.jarvis.voicelite

import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.hardware.camera2.CameraCharacteristics
import android.hardware.camera2.CameraManager
import android.media.AudioManager
import android.os.BatteryManager
import android.view.KeyEvent
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/**
 * Safe on-device actions that need no Activity launch and no dangerous
 * permission. Returns a Korean sentence for TTS, or null if unsupported.
 */
internal object JarvisDeviceActions {

    fun execute(context: Context, action: JarvisIntentRouter.Action): String? =
        when (action.type) {
            "time" -> "지금은 " +
                SimpleDateFormat("a h시 m분", Locale.KOREAN).format(Date()) + "입니다."
            "date" -> "오늘은 " +
                SimpleDateFormat("M월 d일 E요일", Locale.KOREAN).format(Date()) + "입니다."
            "battery" -> batterySentence(context)
            "flashlight_on" -> setTorch(context, true)
            "flashlight_off" -> setTorch(context, false)
            "volume_up" -> adjustVolume(context, AudioManager.ADJUST_RAISE, "음량을 올렸습니다.")
            "volume_down" -> adjustVolume(context, AudioManager.ADJUST_LOWER, "음량을 내렸습니다.")
            "volume_mute" -> adjustVolume(context, AudioManager.ADJUST_MUTE, "음소거했습니다.")
            "media_play_pause" -> mediaKey(context, KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE)
            "media_next" -> mediaKey(context, KeyEvent.KEYCODE_MEDIA_NEXT)
            "media_previous" -> mediaKey(context, KeyEvent.KEYCODE_MEDIA_PREVIOUS)
            "negated" -> "알겠습니다. 실행하지 않겠습니다."
            "tap_text" -> {
                val svc = JarvisAccessibilityService.instance
                when {
                    svc == null -> "화면제어가 꺼져 있습니다."
                    svc.tapByText(action.query) -> action.query + " 터치를 요청했습니다."
                    else -> action.query + " 항목을 찾지 못했습니다."
                }
            }
            "scroll_up" -> if (JarvisAccessibilityService.instance?.swipe("up") == true) "위로 넘겼습니다." else "화면제어가 꺼져 있습니다."
            "scroll_down" -> if (JarvisAccessibilityService.instance?.swipe("down") == true) "아래로 넘겼습니다." else "화면제어가 꺼져 있습니다."
            "go_back" -> if (JarvisAccessibilityService.instance?.global(android.accessibilityservice.AccessibilityService.GLOBAL_ACTION_BACK) == true) "뒤로 갔습니다." else "화면제어가 꺼져 있습니다."
            "go_home" -> if (JarvisAccessibilityService.instance?.global(android.accessibilityservice.AccessibilityService.GLOBAL_ACTION_HOME) == true) "홈으로 갔습니다." else "화면제어가 꺼져 있습니다."
            else -> null
        }

    private fun batterySentence(context: Context): String? {
        val intent = context.registerReceiver(
            null, IntentFilter(Intent.ACTION_BATTERY_CHANGED)
        ) ?: return null
        val level = intent.getIntExtra(BatteryManager.EXTRA_LEVEL, -1)
        val scale = intent.getIntExtra(BatteryManager.EXTRA_SCALE, -1)
        if (level < 0 || scale <= 0) return null
        val percent = level * 100 / scale
        val charging = intent.getIntExtra(BatteryManager.EXTRA_STATUS, -1) ==
            BatteryManager.BATTERY_STATUS_CHARGING
        return "배터리는 ${percent}퍼센트" + if (charging) "이고 충전 중입니다." else "입니다."
    }

    private fun setTorch(context: Context, on: Boolean): String? {
        return try {
            val manager = context.getSystemService(CameraManager::class.java) ?: return null
            val cameraId = manager.cameraIdList.firstOrNull { id ->
                manager.getCameraCharacteristics(id)
                    .get(CameraCharacteristics.FLASH_INFO_AVAILABLE) == true
            } ?: return null
            manager.setTorchMode(cameraId, on)
            if (on) "손전등을 켰습니다." else "손전등을 껐습니다."
        } catch (_: RuntimeException) {
            null
        }
    }

    private fun adjustVolume(context: Context, direction: Int, sentence: String): String? {
        val audio = context.getSystemService(AudioManager::class.java) ?: return null
        audio.adjustStreamVolume(
            AudioManager.STREAM_MUSIC, direction, AudioManager.FLAG_SHOW_UI
        )
        return sentence
    }

    private fun mediaKey(context: Context, keyCode: Int): String? {
        val audio = context.getSystemService(AudioManager::class.java) ?: return null
        audio.dispatchMediaKeyEvent(KeyEvent(KeyEvent.ACTION_DOWN, keyCode))
        audio.dispatchMediaKeyEvent(KeyEvent(KeyEvent.ACTION_UP, keyCode))
        return "실행했습니다."
    }
}
