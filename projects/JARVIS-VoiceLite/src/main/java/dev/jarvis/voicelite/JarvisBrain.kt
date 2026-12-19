package dev.jarvis.voicelite

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import org.json.JSONArray
import org.json.JSONObject
import java.io.BufferedReader
import java.io.InputStreamReader
import java.net.HttpURLConnection
import java.net.ServerSocket
import java.net.URL
import java.net.URLEncoder
import java.security.KeyStore
import java.security.MessageDigest
import java.security.SecureRandom
import java.util.UUID
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

/**
 * Selectable Jarvis brain. No API keys anywhere, by design:
 * - LOCAL: free on-device commands only (always the fast path).
 * - CHATGPT: "Sign in with ChatGPT" plan usage. The user signs in with
 *   their ChatGPT account; requests draw on their Plus/Pro plan through
 *   the official open-source/local-app flow. No API key is created.
 * - GEMINI_APP: Google offers no subscription sign-in for third-party
 *   apps, so the question is handed to the Gemini app instead.
 */
internal object JarvisBrain {

    enum class Provider(val label: String) {
        LOCAL("무료 로컬 명령만 (기본)"),
        CHATGPT("ChatGPT 계정 로그인 (구독 사용, API 키 없음)"),
        GEMINI_APP("Gemini 앱 연동 (질문 넘기기)")
    }

    data class Decision(val action: JarvisIntentRouter.Action?, val reply: String?)

    private const val PREFS = "jarvis_brain"
    private const val KEY_ALIAS = "jarvis_brain_tokens"
    private const val AUTHORIZE_URL = "https://auth.openai.com/api/accounts/authorize"
    private const val TOKEN_URL = "https://auth.openai.com/api/accounts/oauth/token"
    private const val RESOURCE = "https://api.openai.com/v1"
    private const val SCOPES =
        "openid profile email offline_access resource.invoke chatgpt.tokens.use.direct"
    const val CALLBACK_PORT = 1455
    const val REDIRECT_URI = "http://127.0.0.1:$CALLBACK_PORT/auth/callback"

    fun provider(context: Context): Provider {
        val name = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .getString("provider", Provider.LOCAL.name)
        return runCatching { Provider.valueOf(name!!) }.getOrDefault(Provider.LOCAL)
    }

    fun setProvider(context: Context, provider: Provider) {
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit()
            .putString("provider", provider.name).apply()
    }

    fun isChatGptSignedIn(context: Context): Boolean =
        loadTokens(context).optString("refresh_token").isNotBlank()

    fun signOutChatGpt(context: Context) {
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit()
            .remove("tokens_enc").remove("model").apply()
    }

    // --- Sign in with ChatGPT (official local/open-source flow) ---

    class SignInAttempt(
        val authorizeUrl: String,
        private val verifier: String,
        val state: String,
        private val hostId: String
    ) {
        /** Returns null on success, or a human-readable failure reason. */
        fun exchange(context: Context, code: String): String? {
            val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            val clientId = prefs.getString("client_id", null) ?: "dynamic_agent_client"
            val form = mapOf(
                "grant_type" to "authorization_code",
                "client_id" to clientId,
                "code" to code,
                "code_verifier" to verifier,
                "redirect_uri" to REDIRECT_URI,
                "resource" to RESOURCE,
                "ext_agent_host_id" to hostId
            )
            val tokens = postForm(TOKEN_URL, form)
                ?: return "토큰 서버에 연결하지 못했습니다"
            if (tokens.optString("access_token").isBlank()) {
                val detail = tokens.optString("error_description")
                    .ifBlank { tokens.optString("error") }
                    .ifBlank { "access_token 없음" }
                return "토큰 교환 실패: $detail"
            }
            // Issued client id may arrive as a field or as the id_token audience.
            if (tokens.optString("client_id").isBlank()) {
                audienceOf(tokens.optString("id_token"))?.let { tokens.put("client_id", it) }
            }
            saveTokens(context, tokens)
            return null
        }
    }

    private fun audienceOf(idToken: String): String? {
        val payload = idToken.split('.').getOrNull(1) ?: return null
        return runCatching {
            val json = JSONObject(
                String(Base64.decode(payload, Base64.URL_SAFE or Base64.NO_WRAP), Charsets.UTF_8)
            )
            json.optString("aud").takeIf { it.isNotBlank() }
        }.getOrNull()
    }

    fun beginSignIn(context: Context): SignInAttempt {
        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val hostId = prefs.getString("host_id", null) ?: ("urn:uuid:" + UUID.randomUUID()).also {
            prefs.edit().putString("host_id", it).apply()
        }
        val issuedClientId = prefs.getString("client_id", null)
        val verifier = randomUrlSafe(48)
        val challenge = Base64.encodeToString(
            MessageDigest.getInstance("SHA-256").digest(verifier.toByteArray(Charsets.US_ASCII)),
            Base64.URL_SAFE or Base64.NO_WRAP or Base64.NO_PADDING
        )
        val state = randomUrlSafe(24)
        val params = linkedMapOf(
            "response_type" to "code",
            "client_id" to (issuedClientId ?: "dynamic_agent_client"),
            "redirect_uri" to REDIRECT_URI,
            "scope" to SCOPES,
            "resource" to RESOURCE,
            "state" to state,
            "nonce" to randomUrlSafe(24),
            "code_challenge_method" to "S256",
            "code_challenge" to challenge,
            "ext_agent_host_id" to hostId
        )
        if (issuedClientId == null) params["agent_name_hint"] = "곰같은여우의 자비스"
        val query = params.entries.joinToString("&") {
            URLEncoder.encode(it.key, "UTF-8") + "=" + URLEncoder.encode(it.value, "UTF-8")
        }
        return SignInAttempt("$AUTHORIZE_URL?$query", verifier, state, hostId)
    }

    /** Waits for the loopback OAuth callback. Blocking: background thread only. */
    fun awaitCallback(expectedState: String, timeoutMs: Int = 300_000): String? {
        val deadline = System.currentTimeMillis() + timeoutMs
        ServerSocket(CALLBACK_PORT).use { server ->
            while (System.currentTimeMillis() < deadline) {
                server.soTimeout = (deadline - System.currentTimeMillis())
                    .coerceIn(1_000L, timeoutMs.toLong()).toInt()
                val socket = runCatching { server.accept() }.getOrNull() ?: return null
                socket.use {
                    val reader = BufferedReader(InputStreamReader(it.getInputStream()))
                    val requestLine = reader.readLine() ?: return@use
                    val path = requestLine.split(' ').getOrNull(1) ?: return@use
                    // Ignore favicon/preconnect noise; only the callback counts.
                    if (!path.startsWith("/auth/callback")) return@use
                    val query = path.substringAfter('?', "")
                    val params = query.split('&').mapNotNull { part ->
                        val pieces = part.split('=', limit = 2)
                        if (pieces.size == 2) pieces[0] to
                            java.net.URLDecoder.decode(pieces[1], "UTF-8")
                        else null
                    }.toMap()
                    val ok = params["state"] == expectedState && params["code"] != null
                    val html = if (ok) "<h2>자비스 연결 완료</h2><p>앱으로 돌아가세요.</p>"
                    else "<h2>연결 실패</h2><p>앱에서 다시 시도하세요.</p>"
                    val bytes = ("HTTP/1.1 200 OK\r\nContent-Type: text/html; charset=utf-8\r\n" +
                        "Content-Length: ${html.toByteArray(Charsets.UTF_8).size}\r\n\r\n" + html)
                        .toByteArray(Charsets.UTF_8)
                    it.getOutputStream().write(bytes)
                    if (ok) return params["code"]
                    if (params["error"] != null) return null
                }
            }
        }
        return null
    }

    private fun refreshIfNeeded(context: Context): String? {
        val tokens = loadTokens(context)
        val expiresAt = tokens.optLong("expires_at_ms", 0L)
        if (tokens.optString("access_token").isNotBlank() &&
            System.currentTimeMillis() < expiresAt - 60_000L
        ) return tokens.optString("access_token")
        val refresh = tokens.optString("refresh_token")
        if (refresh.isBlank()) return null
        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val clientId = prefs.getString("client_id", null) ?: return null
        val renewed = postForm(
            TOKEN_URL, mapOf(
                "grant_type" to "refresh_token",
                "client_id" to clientId,
                "refresh_token" to refresh,
                "resource" to RESOURCE
            )
        ) ?: return null
        if (renewed.optString("access_token").isBlank()) return null
        if (renewed.optString("refresh_token").isBlank()) renewed.put("refresh_token", refresh)
        saveTokens(context, renewed)
        return renewed.optString("access_token")
    }

    private fun pickModel(context: Context, accessToken: String): String? {
        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        prefs.getString("model", null)?.let { return it }
        val connection = URL("$RESOURCE/models").openConnection() as HttpURLConnection
        return try {
            connection.setRequestProperty("Authorization", "Bearer $accessToken")
            connection.connectTimeout = 10_000
            connection.readTimeout = 15_000
            if (connection.responseCode !in 200..299) return null
            val json = JSONObject(connection.inputStream.bufferedReader(Charsets.UTF_8).readText())
            val models = json.optJSONArray("models") ?: json.optJSONArray("data") ?: return null
            var slug: String? = null
            for (i in 0 until models.length()) {
                val model = models.optJSONObject(i) ?: continue
                if (model.optString("visibility") == "list") {
                    slug = model.optString("slug").ifBlank { model.optString("id") }
                    break
                }
            }
            if (slug.isNullOrBlank() && models.length() > 0) {
                val first = models.optJSONObject(0)
                slug = first?.optString("slug")?.ifBlank { first.optString("id") }
            }
            slug?.also { prefs.edit().putString("model", it).apply() }
        } catch (_: Exception) {
            null
        } finally {
            connection.disconnect()
        }
    }

    /** Ask ChatGPT (plan usage) to map an utterance to an action or a reply. Blocking. */
    fun decideWithChatGpt(context: Context, utterance: String): Decision? {
        val accessToken = refreshIfNeeded(context) ?: return null
        val model = pickModel(context, accessToken) ?: return null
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
            put("model", model)
            put("store", false)
            put("stream", true)
            put(
                "input", JSONArray()
                    .put(JSONObject().put("role", "system").put("content", system))
                    .put(JSONObject().put("role", "user").put("content", utterance.take(300)))
            )
        }
        val connection = URL("$RESOURCE/responses").openConnection() as HttpURLConnection
        return try {
            connection.requestMethod = "POST"
            connection.connectTimeout = 10_000
            connection.readTimeout = 60_000
            connection.doOutput = true
            connection.setRequestProperty("Content-Type", "application/json")
            connection.setRequestProperty("Authorization", "Bearer $accessToken")
            connection.outputStream.use { it.write(body.toString().toByteArray(Charsets.UTF_8)) }
            if (connection.responseCode !in 200..299) return null
            val text = StringBuilder()
            var completed = false
            connection.inputStream.bufferedReader(Charsets.UTF_8).forEachLine { line ->
                if (!line.startsWith("data:")) return@forEachLine
                val payload = line.removePrefix("data:").trim()
                if (payload == "[DONE]") return@forEachLine
                val event = runCatching { JSONObject(payload) }.getOrNull() ?: return@forEachLine
                when (event.optString("type")) {
                    "response.output_text.delta" -> text.append(event.optString("delta"))
                    "response.completed" -> completed = true
                }
            }
            if (!completed) null else parseDecision(text.toString())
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

    // --- token storage, encrypted with an Android Keystore key ---

    private fun saveTokens(context: Context, tokens: JSONObject) {
        val expiresIn = tokens.optLong("expires_in", 3600L)
        tokens.put("expires_at_ms", System.currentTimeMillis() + expiresIn * 1000L)
        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val editor = prefs.edit().putString("tokens_enc", encrypt(tokens.toString()))
        // Dynamic registration returns the issued client id for later sign-ins.
        val issued = tokens.optString("client_id")
        if (issued.isNotBlank()) editor.putString("client_id", issued)
        editor.apply()
    }

    private fun loadTokens(context: Context): JSONObject {
        val stored = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .getString("tokens_enc", null)
        val plain = decrypt(stored)
        return runCatching { JSONObject(plain) }.getOrDefault(JSONObject())
    }

    private fun postForm(url: String, form: Map<String, String>): JSONObject? {
        val connection = URL(url).openConnection() as HttpURLConnection
        return try {
            connection.requestMethod = "POST"
            connection.connectTimeout = 10_000
            connection.readTimeout = 20_000
            connection.doOutput = true
            connection.setRequestProperty("Content-Type", "application/x-www-form-urlencoded")
            val encoded = form.entries.joinToString("&") {
                URLEncoder.encode(it.key, "UTF-8") + "=" + URLEncoder.encode(it.value, "UTF-8")
            }
            connection.outputStream.use { it.write(encoded.toByteArray(Charsets.UTF_8)) }
            val stream = if (connection.responseCode in 200..299) connection.inputStream
            else connection.errorStream
            val text = stream?.bufferedReader(Charsets.UTF_8)?.readText() ?: return null
            runCatching { JSONObject(text) }.getOrNull()
        } catch (_: Exception) {
            null
        } finally {
            connection.disconnect()
        }
    }

    private fun randomUrlSafe(bytes: Int): String {
        val buffer = ByteArray(bytes)
        SecureRandom().nextBytes(buffer)
        return Base64.encodeToString(
            buffer, Base64.URL_SAFE or Base64.NO_WRAP or Base64.NO_PADDING
        )
    }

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

    private fun encrypt(plain: String): String = try {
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
