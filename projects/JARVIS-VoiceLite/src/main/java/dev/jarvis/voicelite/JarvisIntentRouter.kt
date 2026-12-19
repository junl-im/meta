package dev.jarvis.voicelite

import android.content.Context
import android.content.Intent
import android.net.Uri
import android.provider.AlarmClock
import android.provider.MediaStore
import android.provider.Settings
import java.net.URLEncoder

/** Fixed allowlist of harmless, user-spoken navigation intents. */
internal object JarvisIntentRouter {
    data class Action(val type: String, val query: String = "")

    fun fromSpeech(speech: String): Action? {
        val value = speech.trim().take(180)
        return when {
            "유튜브" in value -> Action("youtube")
            "카카오톡" in value -> Action("kakao")
            "카메라" in value -> Action("camera")
            "시계" in value || "알람" in value -> Action("alarms")
            "설정" in value -> Action("settings")
            "계산기" in value -> Action("calculator")
            "검색" in value -> value.replace("검색해줘", "")
                .replace("검색해", "").replace("검색", "").trim()
                .take(100).takeIf { it.isNotBlank() }?.let { Action("search", it) }
            else -> null
        }
    }

    fun intent(context: Context, action: Action): Intent? {
        val pm = context.packageManager
        val target = when (action.type) {
            "youtube" -> pm.getLaunchIntentForPackage("com.google.android.youtube")
                ?: Intent(Intent.ACTION_VIEW, Uri.parse("https://www.youtube.com"))
            "kakao" -> pm.getLaunchIntentForPackage("com.kakao.talk")
            "camera" -> Intent(MediaStore.INTENT_ACTION_STILL_IMAGE_CAMERA)
            "alarms" -> Intent(AlarmClock.ACTION_SHOW_ALARMS)
            "settings" -> Intent(Settings.ACTION_SETTINGS)
            "calculator" -> listOf("com.sec.android.app.popupcalculator",
                "com.google.android.calculator").firstNotNullOfOrNull(pm::getLaunchIntentForPackage)
            "search" -> action.query.takeIf { it.isNotBlank() && it.length <= 100 }?.let {
                Intent(Intent.ACTION_VIEW, Uri.parse(
                    "https://www.google.com/search?q=" + URLEncoder.encode(it, "UTF-8")))
            }
            else -> null
        }
        return target?.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    }
}
