package dev.jarvis.voicelite

import android.content.Context
import com.google.ai.edge.litertlm.Backend
import com.google.ai.edge.litertlm.Engine
import com.google.ai.edge.litertlm.EngineConfig
import java.io.File
import java.net.HttpURLConnection
import java.net.URL
import kotlinx.coroutines.*

/** Qwen3-0.6B on-device free brain. Model downloaded directly by the app
 * over any network (mobile data included) with resume support. */
internal object QwenBrain {
    private const val MODEL_URL =
        "https://huggingface.co/litert-community/Qwen3-0.6B-int4/resolve/main/qwen3_0.6b_nothink_q4_block32_ekv1280.litertlm"
    private const val MODEL_NAME = "qwen3_0.6b_nothink.litertlm"
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    @Volatile var status = "Qwen 모델 확인 전"
        private set
    @Volatile var available = false
        private set
    @Volatile var busy = false
        private set
    private var engine: Engine? = null

    private fun modelFile(context: Context) = File(context.filesDir, MODEL_NAME)

    fun check(context: Context) {
        val f = modelFile(context)
        available = f.exists() && f.length() > 300_000_000L
        status = if (available) "Qwen 준비 완료 · 오프라인"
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
                val total = existing + conn.contentLengthLong.coerceAtLeast(0)
                conn.inputStream.use { input ->
                    java.io.FileOutputStream(part, code == 206).use { out ->
                        val buf = ByteArray(64 * 1024)
                        var done = existing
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
                val dest = modelFile(app)
                if (dest.exists()) dest.delete()
                part.renameTo(dest)
                check(app)
            } catch (_: Exception) {
                status = "Qwen 다운로드 중단 · 다시 누르면 이어받기"
            } finally { busy = false }
        }
    }

    @Synchronized private fun ensureEngine(context: Context): Engine? {
        engine?.let { return it }
        val f = modelFile(context)
        if (!f.exists()) return null
        return try {
            val e = Engine(EngineConfig(modelPath = f.absolutePath, backend = Backend.CPU()))
            e.initialize()
            engine = e
            e
        } catch (_: Throwable) { status = "Qwen 엔진 초기화 실패"; null }
    }

    fun answer(context: Context, question: String): String? {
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
                }
            }
        } catch (_: Throwable) { null }
    }
}
