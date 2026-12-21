package dev.jarvis.voicelite

import android.content.Context
import android.content.Intent
import android.net.Uri
import android.provider.AlarmClock
import android.provider.MediaStore
import android.provider.Settings
import java.net.URLEncoder

/**
 * Fixed allowlist of harmless, user-spoken navigation intents.
 * Device actions that need no Activity (flashlight, volume, spoken answers)
 * live in [JarvisDeviceActions]; this router only builds launch intents.
 */
internal object JarvisIntentRouter {
    data class Action(val type: String, val query: String = "")

    /** Types handled without launching an Activity. */
    val deviceActionTypes = setOf(
        "time", "date", "battery", "flashlight_on", "flashlight_off",
        "volume_up", "volume_down", "volume_mute",
        "media_play_pause", "media_next", "media_previous",
        "stop_listening", "negated", "tap_text", "scroll_up", "scroll_down", "go_back", "go_home"
    )

    fun fromSpeech(speech: String): Action? = JarvisCommandParser.parse(speech)

    fun intent(context: Context, action: Action): Intent? = runCatching {
        val pm = context.packageManager
        val target = when (action.type) {
            "youtube" -> pm.getLaunchIntentForPackage("com.google.android.youtube")
                ?: Intent(Intent.ACTION_VIEW, Uri.parse("https://www.youtube.com"))
            "youtube_search" -> action.query.takeIf { it.isNotBlank() }?.let {
                Intent(
                    Intent.ACTION_VIEW,
                    Uri.parse(
                        "https://www.youtube.com/results?search_query=" +
                            URLEncoder.encode(it.take(100), "UTF-8")
                    )
                ).setPackage("com.google.android.youtube")
            }
            "gemini_handoff" -> GeminiHandoff.intent(context)
            "chat_mode" -> Intent(context, JarvisChatActivity::class.java)
            "kakao" -> pm.getLaunchIntentForPackage("com.kakao.talk")
            "camera" -> Intent(MediaStore.INTENT_ACTION_STILL_IMAGE_CAMERA)
            "alarms" -> Intent(AlarmClock.ACTION_SHOW_ALARMS)
            "alarm" -> {
                val parts = action.query.split(":")
                val hour = parts.getOrNull(0)?.toIntOrNull()
                val minute = parts.getOrNull(1)?.toIntOrNull() ?: 0
                if (hour == null) null else Intent(AlarmClock.ACTION_SET_ALARM).apply {
                    putExtra(AlarmClock.EXTRA_HOUR, hour)
                    putExtra(AlarmClock.EXTRA_MINUTES, minute)
                    putExtra(AlarmClock.EXTRA_MESSAGE, "곰같은여우의 자비스")
                    putExtra(AlarmClock.EXTRA_SKIP_UI, true)
                }
            }
            "timer" -> action.query.toIntOrNull()?.takeIf { it > 0 }?.let { seconds ->
                Intent(AlarmClock.ACTION_SET_TIMER).apply {
                    putExtra(AlarmClock.EXTRA_LENGTH, seconds)
                    putExtra(AlarmClock.EXTRA_MESSAGE, "곰같은여우의 자비스")
                    putExtra(AlarmClock.EXTRA_SKIP_UI, true)
                }
            }
            "settings" -> Intent(Settings.ACTION_SETTINGS)
            "wifi_settings" -> Intent(Settings.ACTION_WIFI_SETTINGS)
            "bluetooth_settings" -> Intent(Settings.ACTION_BLUETOOTH_SETTINGS)
            "calculator" -> listOf(
                "com.sec.android.app.popupcalculator",
                "com.google.android.calculator"
            ).firstNotNullOfOrNull(pm::getLaunchIntentForPackage)
            "search" -> action.query.takeIf { it.isNotBlank() && it.length <= 100 }?.let {
                Intent(
                    Intent.ACTION_VIEW,
                    Uri.parse(
                        "https://www.google.com/search?q=" +
                            URLEncoder.encode(it, "UTF-8")
                    )
                )
            }
            "app" -> launchIntentForLabel(context, action.query)
            "package" -> pm.getLaunchIntentForPackage(action.query)
            else -> null
        }
        target?.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    }.getOrNull()

    /**
     * Launch an installed launcher app by its spoken label.
     * Uses only MAIN/LAUNCHER visibility declared in the manifest queries,
     * never QUERY_ALL_PACKAGES.
     */
    fun matchingApps(context: Context, spoken: String): List<Pair<String, String>> {
        val wanted = normalize(spoken)
        if (wanted.isBlank()) return emptyList()
        val pm = context.packageManager
        val launcher = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
        val candidates = runCatching { pm.queryIntentActivities(launcher, 0) }.getOrDefault(emptyList())
        return candidates.mapNotNull { info ->
            runCatching { info.activityInfo.packageName to info.loadLabel(pm).toString() }.getOrNull()
        }
            .filter { val label = normalize(it.second); label.isNotBlank() &&
                (label.contains(wanted) || wanted.contains(label)) }.distinctBy { it.first }
            .sortedByDescending { normalize(it.second) == wanted }
    }

    fun launcherLabels(context: Context): List<String> = runCatching {
        val pm = context.packageManager
        val launcher = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
        pm.queryIntentActivities(launcher, 0).mapNotNull { info ->
            runCatching { info.loadLabel(pm).toString().trim() }.getOrNull()
        }.filter { it.length in 2..30 }.distinct().take(200)
    }.getOrDefault(emptyList())

    internal fun closestAppLabel(labels: List<String>, spoken: String): String? {
        val wanted = normalize(spoken)
        if (wanted.length !in 2..30) return null
        val scored = labels.map { it to editDistance(wanted, normalize(it)) }
            .filter { it.second in 1..2 }
        val best = scored.minOfOrNull { it.second } ?: return null
        return scored.filter { it.second == best }.singleOrNull()?.first
    }

    private fun editDistance(a: String, b: String): Int {
        if (kotlin.math.abs(a.length - b.length) > 2) return 3
        val row = IntArray(b.length + 1) { it }
        for (i in a.indices) {
            var previous = row[0]
            row[0] = i + 1
            for (j in b.indices) {
                val old = row[j + 1]
                row[j + 1] = minOf(row[j + 1] + 1, row[j] + 1,
                    previous + if (a[i] == b[j]) 0 else 1)
                previous = old
            }
        }
        return row[b.length]
    }

    private fun launchIntentForLabel(context: Context, spoken: String): Intent? {
        val selected = chooseUniqueApp(matchingApps(context, spoken), spoken) ?: return null
        val pm = context.packageManager
        val launcher = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
        val partial = pm.queryIntentActivities(launcher, 0).firstOrNull { it.activityInfo.packageName == selected.first }
        val info = partial?.activityInfo ?: return null
        return Intent(Intent.ACTION_MAIN)
            .addCategory(Intent.CATEGORY_LAUNCHER)
            .setClassName(info.packageName, info.name)
    }

    private fun normalize(value: String): String =
        value.lowercase().replace(Regex("[^0-9a-z가-힣]"), "")

    internal fun chooseUniqueApp(candidates: List<Pair<String, String>>, spoken: String): Pair<String, String>? {
        val wanted = normalize(spoken)
        val exact = candidates.filter { normalize(it.second) == wanted }
        return when {
            exact.size == 1 -> exact.single()
            exact.size > 1 -> null
            candidates.size == 1 -> candidates.single()
            else -> null
        }
    }
}
