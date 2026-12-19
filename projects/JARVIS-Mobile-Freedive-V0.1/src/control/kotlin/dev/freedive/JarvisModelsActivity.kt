package dev.freedive

import android.app.Activity
import android.content.Intent
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast

/**
 * JARVIS: deliberately user-selected model routing.
 *
 * Does not request an API key and does not silently fall back from on-device
 * inference to a paid or remote service.
 */
class JarvisModelsActivity : Activity() {
    private lateinit var status: TextView

    private val bg = Color.rgb(8, 17, 32)
    private val panel = Color.rgb(22, 35, 55)
    private val accent = Color.rgb(70, 214, 240)
    private val subdued = Color.rgb(177, 197, 214)

    private fun rounded(color: Int, radius: Float): GradientDrawable =
        GradientDrawable().apply {
            setColor(color)
            cornerRadius = radius * resources.displayMetrics.density
        }

    private fun text(value: String, sp: Float, bold: Boolean = false, color: Int = Color.WHITE) =
        TextView(this).apply {
            text = value
            textSize = sp
            setTextColor(color)
            if (bold) setTypeface(null, Typeface.BOLD)
            setLineSpacing(0f, 1.14f)
        }

    private fun section(
        parent: LinearLayout, code: String, heading: String, description: String, onClick: () -> Unit
    ) {
        val scale = resources.displayMetrics.density
        val card = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding((18 * scale).toInt(), (17 * scale).toInt(), (18 * scale).toInt(), (17 * scale).toInt())
            background = rounded(panel, 18f)
            isClickable = true
            isFocusable = true
            contentDescription = "$heading. $description"
            setOnClickListener { onClick() }
        }
        card.addView(text(code, 12f, true, accent))
        card.addView(text(heading, 19f, true))
        card.addView(text(description, 13f, false, subdued))
        parent.addView(card, LinearLayout.LayoutParams(
            LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT
        ).apply { bottomMargin = (12 * scale).toInt() })
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = bg
        window.navigationBarColor = bg
        val d = resources.displayMetrics.density
        val page = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding((20 * d).toInt(), (22 * d).toInt(), (20 * d).toInt(), (24 * d).toInt())
            setBackgroundColor(bg)
        }
        page.addView(text("J A R V I S   •   E N G I N E", 13f, true, accent))
        page.addView(text("AI 연결 설정", 30f, true))
        page.addView(text(
            "기본값은 무료입니다. 원하는 AI를 직접 선택하세요. 유료 모델이나 클라우드로 자동 전환하지 않습니다.",
            14f, false, subdued
        ), LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = (16 * d).toInt() })
        status = text("연결 상태 확인 중", 15f, true)
        status.setPadding(0, (6 * d).toInt(), 0, (18 * d).toInt())
        page.addView(status)

        section(page, "00  •  기본값", "무료 기본 명령", 
            "AI 연결 없이 지원되는 앱 열기·간단한 기기 명령을 사용합니다. 복잡한 대화는 제한됩니다.") {
            ModelSession.current = null
            agentScreenAccess = false
            getSharedPreferences("jarvis_provider", MODE_PRIVATE).edit()
                .putString("preferred", "free").apply()
            Toast.makeText(this, "무료 기본 명령 모드", Toast.LENGTH_SHORT).show()
            updateStatus()
        }
        section(page, "01  •  계정 로그인", "ChatGPT 계정", 
            "ChatGPT 계정으로 로그인합니다. API 키는 필요 없지만 계정 사용량 제한은 적용됩니다.") {
            choose("chatgpt")
        }
        section(page, "02  •  갤럭시 내장", "Gemini Nano (온디바이스)", 
            "AICore 지원 단말기에서 실행합니다. Google Gemini 유료 구독과는 별개의 기기 기능입니다.") {
            choose("nano")
        }
        section(page, "03  •  무료 오픈소스", "로컬 GGUF 모델", 
            "같은 휴대폰에서 실행하는 llama.cpp 호환 로컬 서버에 연결합니다. 모델 실행기는 별도 설치가 필요합니다.") {
            choose("gguf")
        }
        page.addView(text(
            "로컬 GGUF 안내: 휴대폰에 PocketLLM 등의 GGUF 실행기를 설치하고, " +
            "로컬 OpenAI 호환 서버를 켠 다음 127.0.0.1 주소·포트·모델을 설정하세요. " +
            "현재는 JARVIS APK에 GGUF 실행 엔진이 내장되어 있지 않습니다.",
            12f, false, subdued
        ), LinearLayout.LayoutParams(-1, -2).apply { topMargin = (5 * d).toInt() })
        val scroll = ScrollView(this).apply {
            isFillViewport = true
            addView(page)
        }
        setContentView(scroll)
    }

    private fun choose(mode: String) {
        // An explicit tap opens the provider-specific setup screen.
        startActivity(Intent(this, ModelSettings::class.java).putExtra("jarvis_mode", mode))
    }

    private fun updateStatus() {
        val session = ModelSession.current
        val cfg = session?.config
        val description = when {
            cfg == null -> "현재 연결: 무료 기본 명령 (AI 모델 없음)"
            cfg.phone -> "현재 연결: Gemini Nano (기기 내장)"
            cfg.provider == ModelProvider.CHATGPT -> "현재 연결: ChatGPT 계정 · ${cfg.model}"
            cfg.provider == ModelProvider.CUSTOM &&
                (cfg.baseUrl.startsWith("http://127.0.0.1:") ||
                cfg.baseUrl.startsWith("http://localhost:")) ->
                "현재 연결: 로컬 GGUF · ${cfg.model}"
            else -> "현재 연결: ${session.description(this)}"
        }
        status.text = description
    }

    override fun onResume() {
        super.onResume()
        if (::status.isInitialized) updateStatus()
    }
}
