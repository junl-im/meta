package dev.jarvis.voicelite

import android.content.Context
import android.app.Activity
import android.content.Intent
import android.net.Uri
import android.os.Handler
import android.os.Looper
import java.net.InetSocketAddress
import java.net.InetAddress
import com.nimbusds.jwt.SignedJWT
import com.nimbusds.jose.JWSAlgorithm
import com.nimbusds.jose.crypto.RSASSAVerifier
import com.nimbusds.jose.crypto.ECDSAVerifier
import com.nimbusds.jose.jwk.JWKSet
import com.nimbusds.jose.jwk.RSAKey
import com.nimbusds.jose.jwk.ECKey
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
        LOCAL("무료 기본 명령"),
        NANO("무료 오프라인 AI · Qwen3"),
        CHATGPT("ChatGPT · 계정 연결"),
        GEMINI_APP("Gemini · 앱 연동")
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

    @Volatile var signInBusy = false
        private set
    @Volatile var signInStatus = ""
        private set
    @Volatile var lastChatError = ""
        private set
    private val scopeRequired = setOf("resource.invoke","chatgpt.tokens.use.direct")
    private fun scopes(tokens:JSONObject)=tokens.optString("scope").split(Regex("\\s+")).toSet()
    private fun validRecord(tokens:JSONObject)=tokens.optBoolean("identity_verified") &&
        tokens.optString("client_id").startsWith("oaiapp_") &&
        tokens.optString("access_token").isNotBlank() && scopeRequired.all{it in scopes(tokens)} &&
        tokens.optString("refresh_token").isNotBlank()
    @Volatile private var cachedSignedIn: Boolean? = null
    fun isChatGptSignedIn(context: Context): Boolean = cachedSignedIn ?: validRecord(loadTokens(context)).also{cachedSignedIn=it}
    @Synchronized fun signOutChatGpt(context: Context) {
        context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit()
            .remove("tokens_enc").remove("client_id").remove("model").commit()
        cachedSignedIn=false
        signInStatus = "연결 해제됨"
    }

    /** Start the listener before browser navigation; keep the attempt alive
     * independently of a settings Activity recreation. No tokens in logs. */
    @Synchronized fun startSignIn(activity:Activity) {
        if(signInBusy) return
        signInBusy=true;signInStatus="로그인 준비 중…"
        val context=activity.applicationContext
        Thread {
            try {
                ServerSocket().use { server ->
                    server.reuseAddress=false
                    server.bind(InetSocketAddress(InetAddress.getByName("127.0.0.1"),0))
                    val redirect="http://127.0.0.1:${server.localPort}/auth/callback"
                    val prefs=context.getSharedPreferences(PREFS,Context.MODE_PRIVATE)
                    val hostId=prefs.getString("host_id",null)?:("urn:uuid:"+UUID.randomUUID()).also {
                        check(prefs.edit().putString("host_id",it).commit())
                    }
                    val previous=loadTokens(context).takeIf{validRecord(it)}
                    val issued=previous?.optString("client_id")
                    val verifier=randomUrlSafe(48)
                    val challenge=Base64.encodeToString(MessageDigest.getInstance("SHA-256").digest(verifier.toByteArray(Charsets.US_ASCII)),Base64.URL_SAFE or Base64.NO_WRAP or Base64.NO_PADDING)
                    val state=randomUrlSafe(24); val nonce=randomUrlSafe(24)
                    val params=linkedMapOf("response_type" to "code","client_id" to (issued?:"dynamic_agent_client"),
                        "redirect_uri" to redirect,"scope" to SCOPES,"resource" to RESOURCE,"state" to state,
                        "nonce" to nonce,"code_challenge_method" to "S256","code_challenge" to challenge,"ext_agent_host_id" to hostId)
                    if(issued==null)params["agent_name_hint"]="곰같은여우의 자비스"
                    val url=AUTHORIZE_URL+"?"+params.entries.joinToString("&"){URLEncoder.encode(it.key,"UTF-8")+"="+URLEncoder.encode(it.value,"UTF-8")}
                    signInStatus="브라우저 승인 대기 중…"
                    Handler(Looper.getMainLooper()).post {
                        try {
                            if(activity.isFinishing||activity.isDestroyed) throw IllegalStateException()
                            activity.startActivity(Intent(Intent.ACTION_VIEW,Uri.parse(url)))
                        } catch(_:Exception){signInStatus="브라우저를 열지 못했습니다";runCatching{server.close()}}
                    }
                    val deadline=android.os.SystemClock.elapsedRealtime()+600_000L
                    var done=false
                    while(!done && android.os.SystemClock.elapsedRealtime()<deadline){
                        server.soTimeout=(deadline-android.os.SystemClock.elapsedRealtime()).coerceIn(1L,600_000L).toInt()
                        val socket=runCatching{server.accept()}.getOrNull()?:break
                        socket.use { peer ->
                            peer.soTimeout=3000
                            val line=runCatching{
                                val reader=peer.getInputStream().bufferedReader();val sb=StringBuilder()
                                while(sb.length<16000){val ch=reader.read();if(ch<0||ch==10)break;if(ch!=13)sb.append(ch.toChar())}
                                sb.toString().takeIf{it.length<16000}
                            }.getOrNull()?:return@use
                            val path=line.split(' ').getOrNull(1)?:return@use
                            val callback=runCatching{Uri.parse(path)}.getOrNull()
                            if(!line.startsWith("GET ") || callback?.path!="/auth/callback" || callback.getQueryParameter("state")!=state){
                                replyBrowser(peer,"요청을 확인할 수 없습니다. 자비스 앱으로 돌아가세요.",400);return@use
                            }
                            done=true
                            if(callback.getQueryParameter("error")!=null){
                                signInStatus="권한 승인이 취소되었거나 거절되었습니다"
                            }else{
                                val client=resolveCallbackClient(issued,callback.getQueryParameter("client_id"))
                                val code=callback.getQueryParameter("code")
                                signInStatus=when {
                                    client==null -> "등록 실패: 콜백에 올바른 클라이언트 ID가 없습니다"
                                    code.isNullOrBlank() -> "등록 실패: 승인 코드가 없습니다"
                                    else -> {
                                        signInStatus="토큰 교환 및 계정 확인 중…"
                                        val failure=exchange(context,code,client,redirect,verifier,nonce,previous)
                                        failure?:"계정 인증 및 기기 저장 완료 · 연결 테스트를 해주세요"
                                    }
                                }
                            }
                            replyBrowser(peer,if(isChatGptSignedIn(context)&&signInStatus.startsWith("계정 인증")) "자비스 계정 인증 완료. 앱으로 돌아가 연결 테스트를 눌러 주세요." else "자비스 앱에서 연결 결과를 확인하세요.",200)
                        }
                    }
                    if(!done && signInStatus.startsWith("브라우저 승인")) signInStatus="승인 대기 시간 초과 · 다시 연결해 주세요"
                }
            }catch(_:Exception){signInStatus="연결 실패: 네트워크 또는 기기 콜백 오류"}
            finally{signInBusy=false}
        }.start()
    }

    internal fun resolveCallbackClient(previous:String?,returned:String?):String? {
        if(previous!=null) return previous.takeIf{it.startsWith("oaiapp_")&&(returned.isNullOrBlank()||returned==it)}
        return returned?.takeIf{it.startsWith("oaiapp_")&&it.length<=256&&it.matches(Regex("[a-zA-Z0-9_-]+"))}
    }
    private fun replyBrowser(socket:java.net.Socket,message:String,status:Int){
        runCatching {
            val payload=("<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><body style='background:#071421;color:#8deaff;font:18px sans-serif;padding:30px'><h2>GOMFOX JARVIS</h2><p>"+message+"</p></body>").toByteArray(Charsets.UTF_8)
            socket.getOutputStream().apply{write(("HTTP/1.1 "+status+" "+(if(status==200)"OK" else "Bad Request")+"\r\nCache-Control: no-store\r\nConnection: close\r\nContent-Type: text/html; charset=utf-8\r\nContent-Length: "+payload.size+"\r\n\r\n").toByteArray(Charsets.US_ASCII));write(payload);flush()}
        }
    }
    private fun exchange(context:Context,code:String,client:String,redirect:String,verifier:String,nonce:String,previous:JSONObject?):String? {
        val tokens=postForm(TOKEN_URL,mapOf("grant_type" to "authorization_code","client_id" to client,"code" to code,
            "code_verifier" to verifier,"redirect_uri" to redirect,"resource" to RESOURCE))?:return "토큰 교환 실패: 서버 연결 오류"
        if(tokens.optString("access_token").isBlank())return "토큰 교환 실패: "+safeCode(tokens.optString("error"))
        if(!scopeRequired.all{it in scopes(tokens)})return "ChatGPT 사용 권한이 승인되지 않았습니다"
        if(tokens.optString("refresh_token").isBlank())return "토큰 교환 실패: 갱신 토큰 없음"
        if(tokens.optString("client_id",client)!=client)return "토큰 등록 ID가 일치하지 않습니다"
        val identity=verifyIdentity(tokens.optString("id_token"),client,nonce)?:return "ID 토큰 서명 또는 계정 확인 실패"
        if(previous!=null && previous.optString("subject")!=identity)return "기존 계정과 일치하지 않습니다"
        tokens.put("client_id",client).put("subject",identity).put("identity_verified",true)
        if(!saveTokens(context,tokens))return "기기 보안 저장 실패"
        context.getSharedPreferences(PREFS,Context.MODE_PRIVATE).edit().remove("model").apply()
        return null
    }
    private fun verifyIdentity(id:String,client:String,nonce:String):String? = runCatching {
        val jwt=SignedJWT.parse(id);val connection=URL("https://auth.openai.com/.well-known/jwks.json").openConnection() as HttpURLConnection
        connection.connectTimeout=10000;connection.readTimeout=15000;connection.instanceFollowRedirects=false
        val jwks=try{check(connection.responseCode==200);JWKSet.parse(connection.inputStream.bufferedReader().use{it.readText()})}finally{connection.disconnect()}
        val key=jwks.getKeyByKeyId(jwt.header.keyID)?:return null
        val signed=when{
            jwt.header.algorithm==JWSAlgorithm.RS256&&key is RSAKey -> jwt.verify(RSASSAVerifier(key))
            jwt.header.algorithm==JWSAlgorithm.ES256&&key is ECKey -> jwt.verify(ECDSAVerifier(key))
            else -> false
        }
        val claims=jwt.jwtClaimsSet
        check(signed && claims.issuer=="https://auth.openai.com" && client in claims.audience &&
            (claims.audience.size==1||claims.getStringClaim("azp")==client) && claims.getStringClaim("nonce")==nonce)
        check(claims.expirationTime.time>System.currentTimeMillis()-30_000L)
        check(claims.issueTime.time<=System.currentTimeMillis()+60_000L)
        check(claims.notBeforeTime==null||claims.notBeforeTime.time<=System.currentTimeMillis()+30_000L)
        claims.subject.takeIf{it.isNotBlank()}
    }.getOrNull()
    private fun safeCode(raw:String)=raw.takeIf{it.matches(Regex("[a-zA-Z0-9_.-]{1,80}"))}?:"unknown_error"

    @Synchronized private fun refreshIfNeeded(context: Context): String? {
        val tokens=loadTokens(context)
        if(!validRecord(tokens)){lastChatError="계정 연결 또는 사용 권한 필요";return null}
        if(System.currentTimeMillis()<tokens.optLong("expires_at_ms")-60_000L)return tokens.optString("access_token")
        val renewed=postForm(TOKEN_URL,mapOf("grant_type" to "refresh_token","client_id" to tokens.optString("client_id"),
            "refresh_token" to tokens.optString("refresh_token"),"resource" to RESOURCE))
        if(renewed==null||renewed.optString("access_token").isBlank()){
            lastChatError="갱신 실패: "+safeCode(renewed?.optString("error").orEmpty());return null
        }
        mergeRenewedTokens(tokens, renewed)
        if(renewed.optString("client_id")!=tokens.optString("client_id")||!validRecord(renewed)||!saveTokens(context,renewed)){
            lastChatError="갱신 권한 또는 저장 실패";return null
        }
        return renewed.optString("access_token")
    }

    internal fun mergeRenewedTokens(tokens: JSONObject, renewed: JSONObject) {
        for(k in listOf("scope","client_id","subject","identity_verified","id_token","refresh_token")){
            if((!renewed.has(k)||renewed.isNull(k)||renewed.optString(k).isBlank()) && tokens.has(k))
                renewed.put(k,tokens.opt(k))
        }
    }

    private fun pickModel(context: Context, accessToken: String): String? {
        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        prefs.getString("model", null)?.let { return it }
        val connection = runCatching { URL("$RESOURCE/models").openConnection() as HttpURLConnection }
            .getOrElse { lastChatError="모델 목록 연결 오류"; return null }
        return try {
            connection.setRequestProperty("Authorization", "Bearer $accessToken")
            connection.connectTimeout = 10_000
            connection.readTimeout = 15_000
            if (connection.responseCode !in 200..299) { lastChatError="모델 목록 HTTP "+connection.responseCode;return null }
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
            if (slug.isNullOrBlank()) {lastChatError="계정에 표시 가능한 모델 없음";return null}
            slug?.also { prefs.edit().putString("model", it).apply() }
        } catch (_: Exception) {
            lastChatError="모델 목록 연결 오류";null
        } finally {
            connection.disconnect()
        }
    }

    /** Ask ChatGPT (plan usage) to map an utterance to an action or a reply. Blocking. */
    fun decideWithChatGpt(context: Context, utterance: String): Decision? {
        lastChatError=""
        val accessToken = refreshIfNeeded(context) ?: return null
        val model = pickModel(context, accessToken) ?: run { if(lastChatError.isBlank())lastChatError="사용 가능한 모델 없음";return null }
        val system = """
            You are GomFox Jarvis, a Korean Android voice assistant.
            Reply with ONE JSON object only, no markdown:
            {"action":"<type or null>","query":"<string>","reply":"<short Korean sentence or null>"}
            Allowed action types: youtube, youtube_search, kakao, camera, alarms,
            alarm (query "H:MM"), timer (query seconds), settings, wifi_settings,
            bluetooth_settings, calculator, search, app (query = app label),
            flashlight_on, flashlight_off, volume_up, volume_down, volume_mute,
            media_play_pause, media_next, media_previous, time, date, battery,
            tap_text (query = exact visible text to tap), scroll_up, scroll_down,
            go_back, go_home.
            The user message may include [현재 화면] listing visible screen texts.
            Use tap_text only with a text that appears in that list.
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
        val connection = runCatching { URL("$RESOURCE/responses").openConnection() as HttpURLConnection }
            .getOrElse { lastChatError="응답 네트워크 오류"; return null }
        return try {
            connection.requestMethod = "POST"
            connection.connectTimeout = 10_000
            connection.readTimeout = 60_000
            connection.doOutput = true
            connection.setRequestProperty("Content-Type", "application/json")
            connection.setRequestProperty("Authorization", "Bearer $accessToken")
            connection.outputStream.use { it.write(body.toString().toByteArray(Charsets.UTF_8)) }
            if (connection.responseCode !in 200..299) { lastChatError="응답 HTTP "+connection.responseCode;return null }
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
                    "response.failed","response.incomplete","error" -> lastChatError="응답 실패: "+safeCode(event.optJSONObject("response")?.optJSONObject("error")?.optString("code").orEmpty())
                }
            }
            if (!completed) {if(lastChatError.isBlank())lastChatError="응답 스트림 미완료";null} else parseDecision(text.toString()).also{if(it==null)lastChatError="AI 응답 형식을 확인할 수 없음"}
        } catch (_: Exception) {
            lastChatError="응답 네트워크 오류";null
        } finally {
            connection.disconnect()
        }
    }

    private val allowedActions = setOf(
        "youtube", "youtube_search", "kakao", "camera", "alarms", "alarm", "timer",
        "settings", "wifi_settings", "bluetooth_settings", "calculator", "search",
        "app", "flashlight_on", "flashlight_off", "volume_up", "volume_down",
        "volume_mute", "media_play_pause", "media_next", "media_previous",
        "time", "date", "battery", "tap_text", "scroll_up", "scroll_down",
        "go_back", "go_home"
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

    private fun saveTokens(context: Context, tokens: JSONObject): Boolean {
        val expiresIn = tokens.optLong("expires_in", 3600L)
        tokens.put("expires_at_ms", System.currentTimeMillis() + expiresIn * 1000L)
        val prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
        val encrypted=encrypt(tokens.toString())
        if(encrypted.isBlank()) return false
        val editor = prefs.edit().putString("tokens_enc", encrypted)
        // Dynamic registration returns the issued client id for later sign-ins.
        val issued = tokens.optString("client_id")
        if (issued.isNotBlank()) editor.putString("client_id", issued)
        return (editor.commit() && validRecord(loadTokens(context))).also{cachedSignedIn=it}
    }

    private fun loadTokens(context: Context): JSONObject {
        val stored = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE)
            .getString("tokens_enc", null)
        val plain = decrypt(stored)
        return runCatching { JSONObject(plain) }.getOrDefault(JSONObject())
    }

    private fun postForm(url: String, form: Map<String, String>): JSONObject? {
        val connection = runCatching { URL(url).openConnection() as HttpURLConnection }.getOrNull() ?: return null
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
