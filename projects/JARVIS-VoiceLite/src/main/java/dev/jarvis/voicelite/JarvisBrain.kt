package dev.jarvis.voicelite

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import org.json.JSONArray
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

/**
 * Selectable Jarvis brain.
 *
 * Free local commands always run first (see [JarvisCommandParser]); the
 * brain is only asked when the local parser does not understand. Providers:
 * - LOCAL: no network, free forever.
 * - GEMINI / OPENAI_COMPATIBLE: user-supplied API key, stored encrypted
 *   with an Android Keystore key, sent only to the chosen endpoint.
 * ChatGPT-account and on-device (Gemini Nano) providers are planned and
 * intentionally not faked here.
 */
internal object JarvisBrain {

    enum class Provider(val label: String, val defaultBaseUrl: String, val defaultModel: String) {
        LOCAL("무료 로컬 명령만", "", ""),
        GEMINI(
            "Gemini API (무료 티어 가능)",
            "https://generativelanguage.googleapis.com/v1beta/openai",
            "gemini-3.8-flash"
        ),
        OPENAI_COMPATIBLE(
            "OpenAI 호환 API (OpenRouter 등)",
            "https://openrouter.ai/api/v1",
            "openrouter/free"
        )
    }

    data class Settings(
        val provider: Provider,
        val baseUrl: String,
        val model: String,
        val apiKey: String
    ) {
        val isConfigured: Boolean
            get() = provider != Provider.LOCAL &&
                baseUrl.startsWith("https://") && model.isNotBlank() && apiKey.isNotBlank()
    }

    data class Decision(val action: JarvisIntentRouter.Action?, val reply: String?)

    private const val PREFS = "jarvis_brain"
    private const val KEY_ALIAS = "jarvis_brain_api_key"

    fun load(context: Context): Settings {
        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val provider = runCatching {
            Provider.valueOf(prefs.getString("provider", Provider.LOCAL.name)!!)
        }.getOrDefault(Provider.LOCAL)
        return Settings(
            provider = provider,
            baseUrl = prefs.getString("base_url", provider.defaultBaseUrl) ?: provider.defaultBaseUrl,
            model = prefs.getString("model", provider.defaultModel) ?: provider.defaultModel,
            apiKey = decrypt(prefs.getString("api_key_enc", null))
        )
    }

    fun save(context: Context, settings: Settings) {
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit()
            .putString("provider", settings.provider.name)
            .putString("base_url", settings.baseUrl.trim().trimEnd('/'))
            .putString("model", settings.model.trim())
            .putString("api_key_enc", encrypt(settings.apiKey.trim()))
            .apply()
    }

    /**
     * Ask the configured model to map an utterance to one allowed action or
     * a short spoken reply. Blocking: call from a background thread.
     */
    fun decide(settings: Settings, utterance: String): Decision? {
        if (!settings.isConfigured) return null
        val system = """
            You are GomFox Jarvis, a Korean Android voice assistant.
            Reply with ONE JSON object only, no markdown:
            {"action":"<type or null>","query":"<string>","reply":"<short Korean sentence or null>"}
            Allowed action types: youtube, youtube_search, kakao, camera, alarms,
            alarm (query "H:MM"), timer (query seconds), settings, wifi_settings,
            bluetooth_settings, calculator, search, app (query = app label),
            flashlight_on, flashlight_off, volume_up, volume_down, volume_mute,
            media_play_pause, media_next, media_previous, time, date, battery.
            Never choose payment, sending messages, deletion, or login actions.
            If it is a question you can answer, set action null and reply briefly in Korean.
            If unsure, set both null.
        """.trimIndent()
        val body = JSONObject().apply {
            put("model", settings.model)
            put("temperature", 0.2)
            put(
                "messages", JSONArray()
                    .put(JSONObject().put("role", "system").put("content", system))
                    .put(JSONObject().put("role", "user").put("content", utterance.take(300)))
            )
        }
        val connection = URL(settings.baseUrl.trimEnd('/') + "/chat/completions")
            .openConnection() as HttpURLConnection
        return try {
            connection.requestMethod = "POST"
            connection.connectTimeout = 10_000
            connection.readTimeout = 25_000
            connection.doOutput = true
            connection.setRequestProperty("Content-Type", "application/json")
            connection.setRequestProperty("Authorization", "Bearer " + settings.apiKey)
            connection.outputStream.use { it.write(body.toString().toByteArray(Charsets.UTF_8)) }
            if (connection.responseCode !in 200..299) return null
            val text = connection.inputStream.bufferedReader(Charsets.UTF_8).readText()
            val content = JSONObject(text)
                .getJSONArray("choices").getJSONObject(0)
                .getJSONObject("message").getString("content")
            parseDecision(content)
        } catch (_: Exception) {
            null
        } finally {
            connection.disconnect()
        }
    }

    private val allowedActions = setOf(
        "youtube", "youtube_search", "kakao", "camera", "alarms", "alarm", "timer",
        "settings", "wifi_settings", "bluetooth_settings", "calculator", "search",
        "app", "flashlight_on", "flashlight_off", "volume_up", "volume_down",
        "volume_mute", "media_play_pause", "media_next", "media_previous",
        "time", "date", "battery"
    )

    internal fun parseDecision(content: String): Decision? {
        val jsonText = content.substringAfter('{', "").substringBeforeLast('}', "")
        if (jsonText.isBlank()) return null
        return try {
            val json = JSONObject("{$jsonText}")
            val type = json.optString("action").takeIf { it in allowedActions }
            val query = json.optString("query").take(100)
            val reply = json.optString("reply")
                .takeIf { it.isNotBlank() && it != "null" }?.take(220)
            Decision(type?.let { JarvisIntentRouter.Action(it, query) }, reply)
        } catch (_: Exception) {
            null
        }
    }

    // --- API key encryption with an Android Keystore AES key ---

    private fun secretKey(): SecretKey {
        val keyStore = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        (keyStore.getEntry(KEY_ALIAS, null) as? KeyStore.SecretKeyEntry)?.let {
            return it.secretKey
        }
        val generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
        generator.init(
            KeyGenParameterSpec.Builder(
                KEY_ALIAS,
                KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT
            )
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                .build()
        )
        return generator.generateKey()
    }

    private fun encrypt(plain: String): String {
        if (plain.isEmpty()) return ""
        return try {
            val cipher = Cipher.getInstance("AES/GCM/NoPadding")
            cipher.init(Cipher.ENCRYPT_MODE, secretKey())
            val iv = Base64.encodeToString(cipher.iv, Base64.NO_WRAP)
            val data = Base64.encodeToString(
                cipher.doFinal(plain.toByteArray(Charsets.UTF_8)), Base64.NO_WRAP
            )
            "$iv:$data"
        } catch (_: Exception) {
            ""
        }
    }

    private fun decrypt(stored: String?): String {
        if (stored.isNullOrBlank() || ':' !in stored) return ""
        return try {
            val (iv, data) = stored.split(":", limit = 2)
            val cipher = Cipher.getInstance("AES/GCM/NoPadding")
            cipher.init(
                Cipher.DECRYPT_MODE, secretKey(),
                GCMParameterSpec(128, Base64.decode(iv, Base64.NO_WRAP))
            )
            String(cipher.doFinal(Base64.decode(data, Base64.NO_WRAP)), Charsets.UTF_8)
        } catch (_: Exception) {
            ""
        }
    }
}
