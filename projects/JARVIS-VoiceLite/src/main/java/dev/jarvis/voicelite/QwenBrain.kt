package dev.jarvis.voicelite

import android.content.Context
import com.google.ai.edge.litertlm.Backend
import com.google.ai.edge.litertlm.Engine
import com.google.ai.edge.litertlm.EngineConfig
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import java.security.MessageDigest
import kotlinx.coroutines.*

/** Qwen3-0.6B on-device free brain. Model downloaded directly by the app
 * over any network (mobile data included) with resume support. */
internal object QwenBrain {
    private const val MODEL_URL =
        "https://huggingface.co/litert-community/Qwen3-0.6B-int4/resolve/main/qwen3_0.6b_nothink_q4_block32_ekv1280.litertlm"
    private const val MODEL_NAME = "qwen3_0.6b_nothink.litertlm"
    private const val MODEL_SHA256 = "2df6821ec12702dafd33915e7a1a1adc7c4b053f3672fd9555dfaf3a114c4139"
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    @Volatile var status = "Qwen 모델 확인 전"
        private set
    @Volatile var available = false
        private set
    @Volatile var busy = false
        private set
    @Volatile var lastError = ""
        private set
    private var engine: Engine? = null
    @Volatile private var verified = false

    private fun modelFile(context: Context) = File(context.filesDir, MODEL_NAME)

    fun check(context: Context) {
        val f = modelFile(context)
        available = f.exists() && f.length() > 300_000_000L
        status = if (available && verified) "Qwen 준비 완료 · 오프라인"
            else if (available) "Qwen 모델 파일 있음 · 첫 사용 시 무결성 확인"
            else if (File(context.filesDir, "$MODEL_NAME.part").exists()) "Qwen 다운로드 중단됨 · 이어받기 가능"
            else "Qwen 모델 다운로드 필요 (약 330MB, 모바일 데이터 가능)"
    }

    @Synchronized fun download(context: Context) {
        if (busy) return
        busy = true
        val app = context.applicationContext
        scope.launch {
            try {
                val part = File(app.filesDir, "$MODEL_NAME.part")
                val existing = if (part.exists()) part.length() else 0L
                val conn = URL(MODEL_URL).openConnection() as HttpURLConnection
                conn.connectTimeout = 20_000
                conn.readTimeout = 60_000
                if (existing > 0) conn.setRequestProperty("Range", "bytes=$existing-")
                conn.connect()
                val code = conn.responseCode
                if (code !in 200..299) { status = "Qwen 다운로드 실패 HTTP $code"; return@launch }
                val resume = code == HttpURLConnection.HTTP_PARTIAL &&
                    conn.getHeaderField("Content-Range")?.startsWith("bytes $existing-") == true
                if (code == HttpURLConnection.HTTP_PARTIAL && !resume) {
                    status = "Qwen 이어받기 범위 오류 · 다시 시도해 주세요"; conn.disconnect(); return@launch
                }
                val start = if (resume) existing else 0L
                val total = start + conn.contentLengthLong.coerceAtLeast(0)
                conn.inputStream.use { input ->
                    java.io.FileOutputStream(part, resume).use { out ->
                        val buf = ByteArray(64 * 1024)
                        var done = start
                        while (true) {
                            val n = input.read(buf)
                            if (n < 0) break
                            out.write(buf, 0, n)
                            done += n
                            val pct = if (total > 0) done * 100 / total else 0
                            status = "Qwen 다운로드 중 $pct% (${done / 1048576}/${total / 1048576} MB)"
                        }
                    }
                }
                conn.disconnect()
                if (!validModel(part)) {
                    status = "Qwen 파일 검증 실패 · 다시 다운로드해 주세요"
                    part.delete()
                    return@launch
                }
                val dest = modelFile(app)
                if (dest.exists()) dest.delete()
                if (!part.renameTo(dest)) {
                    status = "Qwen 모델 저장 실패"; return@launch
                }
                verified = true
                check(app)
            } catch (_: Exception) {
                status = "Qwen 다운로드 중단 · 다시 누르면 이어받기"
            } finally { busy = false }
        }
    }

    @Synchronized private fun ensureEngine(context: Context): Engine? {
        engine?.let { return it }
        val f = modelFile(context)
        if (!f.exists()) { lastError = "Qwen 모델을 먼저 다운로드해 주세요"; return null }
        if (!verified && runCatching { validModel(f) }.getOrDefault(false).not()) {
            available = false
            status = "Qwen 파일 검증 실패 · 모델을 다시 다운로드해 주세요"
            lastError = status
            return null
        }
        verified = true
        return try {
            val e = Engine(EngineConfig(modelPath = f.absolutePath, backend = Backend.CPU()))
            e.initialize()
            engine = e
            e
        } catch (_: Throwable) { status = "Qwen 엔진 초기화 실패"; lastError = status; null }
    }

    private fun validModel(file: File): Boolean {
        if (!file.isFile || file.length() < 300_000_000L) return false
        val digest = MessageDigest.getInstance("SHA-256")
        file.inputStream().buffered().use { input ->
            val bytes = ByteArray(64 * 1024)
            while (true) {
                val count = input.read(bytes)
                if (count < 0) break
                digest.update(bytes, 0, count)
            }
        }
        return digest.digest().joinToString("") { "%02x".format(it) } == MODEL_SHA256
    }

    fun answer(context: Context, question: String): String? {
        lastError = ""
        val e = ensureEngine(context) ?: return null
        return try {
            runBlocking(Dispatchers.IO) {
                withTimeout(60_000) {
                    val sb = StringBuilder()
                    e.createConversation().use { conv ->
                        conv.sendMessageAsync(
                            "당신은 곰같은여우의 자비스입니다. 한국어로 짧고 정확하게 대답하세요. 모르는 것은 모른다고 하세요. 질문: " + question.take(300)
                        ).collect { sb.append(it.toString()) }
                    }
                    sb.toString().trim().takeIf { it.isNotBlank() }?.take(300)
                        .also { if (it == null) lastError = "Qwen 응답이 비어 있습니다" }
                }
            }
        } catch (_: Throwable) { lastError = "Qwen 응답 중 오류 또는 시간 초과"; null }
    }
}
