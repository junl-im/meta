package dev.jarvis.voicelite

import android.app.Activity
import android.graphics.Color
import android.os.Bundle
import android.text.InputType
import android.view.Gravity
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.RadioButton
import android.widget.RadioGroup
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast

/** Choose the Jarvis brain: free local commands, Gemini, or any OpenAI-compatible API. */
class BrainSettingsActivity : Activity() {

    private lateinit var radios: RadioGroup
    private lateinit var baseUrlInput: EditText
    private lateinit var modelInput: EditText
    private lateinit var apiKeyInput: EditText
    private lateinit var note: TextView

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val settings = JarvisBrain.load(this)
        val dp = { v: Int -> (v * resources.displayMetrics.density).toInt() }

        val body = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(22), dp(28), dp(22), dp(28))
            setBackgroundColor(Color.rgb(7, 10, 26))
        }
        body.addView(TextView(this).apply {
            text = "자비스 두뇌 설정"
            textSize = 24f
            setTextColor(Color.rgb(125, 240, 255))
            gravity = Gravity.CENTER
        })
        body.addView(TextView(this).apply {
            text = "기본 명령은 무료 로컬로 즉시 실행됩니다. 로컬이 못 알아들은 말만 선택한 AI에게 물어봅니다."
            textSize = 14f
            setTextColor(Color.rgb(196, 205, 235))
            setPadding(0, dp(12), 0, dp(16))
        })

        radios = RadioGroup(this)
        JarvisBrain.Provider.entries.forEachIndexed { index, provider ->
            radios.addView(RadioButton(this).apply {
                id = index + 1
                text = provider.label
                textSize = 16f
                setTextColor(Color.WHITE)
                isChecked = provider == settings.provider
                setOnClickListener {
                    if (provider != JarvisBrain.Provider.LOCAL) {
                        baseUrlInput.setText(provider.defaultBaseUrl)
                        modelInput.setText(provider.defaultModel)
                    }
                    refreshNote()
                }
            })
        }
        body.addView(radios)
        body.addView(TextView(this).apply {
            text = "ChatGPT 계정 로그인과 온디바이스(Gemini Nano) 두뇌는 준비 중입니다."
            textSize = 13f
            setTextColor(Color.rgb(150, 160, 200))
            setPadding(0, dp(8), 0, dp(8))
        })

        fun field(label: String, value: String, password: Boolean = false): EditText {
            body.addView(TextView(this).apply {
                text = label
                textSize = 14f
                setTextColor(Color.rgb(125, 240, 255))
                setPadding(0, dp(12), 0, dp(4))
            })
            return EditText(this).apply {
                setText(value)
                textSize = 15f
                setTextColor(Color.WHITE)
                setHintTextColor(Color.rgb(120, 130, 170))
                if (password) {
                    inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD
                    hint = "API 키 (기기 안에 암호화 저장)"
                }
                body.addView(this, LinearLayout.LayoutParams(-1, dp(52)))
            }
        }
        baseUrlInput = field("API 주소", settings.baseUrl)
        modelInput = field("모델 이름", settings.model)
        apiKeyInput = field("API 키", settings.apiKey, password = true)

        note = TextView(this).apply {
            textSize = 13f
            setTextColor(Color.rgb(255, 214, 130))
            setPadding(0, dp(14), 0, dp(14))
        }
        body.addView(note)
        refreshNote()

        body.addView(Button(this).apply {
            text = "저장"
            textSize = 17f
            setOnClickListener {
                val provider = selectedProvider()
                JarvisBrain.save(
                    this@BrainSettingsActivity,
                    JarvisBrain.Settings(
                        provider,
                        baseUrlInput.text.toString(),
                        modelInput.text.toString(),
                        apiKeyInput.text.toString()
                    )
                )
                Toast.makeText(
                    this@BrainSettingsActivity,
                    if (provider == JarvisBrain.Provider.LOCAL) "무료 로컬 두뇌로 저장했습니다"
                    else "두뇌 설정을 저장했습니다",
                    Toast.LENGTH_LONG
                ).show()
                finish()
            }
        }, LinearLayout.LayoutParams(-1, dp(56)))

        body.addView(Button(this).apply {
            text = "연결 테스트"
            textSize = 16f
            setOnClickListener { testConnection() }
        }, LinearLayout.LayoutParams(-1, dp(52)).apply { topMargin = dp(10) })

        setContentView(ScrollView(this).apply { addView(body) })
    }

    private fun selectedProvider(): JarvisBrain.Provider =
        JarvisBrain.Provider.entries.getOrElse(radios.checkedRadioButtonId - 1) {
            JarvisBrain.Provider.LOCAL
        }

    private fun refreshNote() {
        note.text = when (selectedProvider()) {
            JarvisBrain.Provider.LOCAL ->
                "인터넷 없이 무료로 동작합니다. 대화형 질문은 답하지 못합니다."
            JarvisBrain.Provider.GEMINI ->
                "Google AI Studio에서 무료 API 키를 만들 수 있습니다. 무료 티어 입력은 Google 제품 개선에 쓰일 수 있으니 민감한 내용은 말하지 마세요."
            JarvisBrain.Provider.OPENAI_COMPATIBLE ->
                "OpenRouter 무료 모델은 하루 요청 한도가 있습니다. API 키는 이 기기 안에 암호화되어 저장되고 선택한 API 주소로만 전송됩니다."
        }
    }

    private fun testConnection() {
        val settings = JarvisBrain.Settings(
            selectedProvider(),
            baseUrlInput.text.toString().trim().trimEnd('/'),
            modelInput.text.toString().trim(),
            apiKeyInput.text.toString().trim()
        )
        if (!settings.isConfigured) {
            Toast.makeText(this, "API 주소·모델·키를 먼저 입력하세요", Toast.LENGTH_LONG).show()
            return
        }
        note.text = "연결 테스트 중…"
        Thread {
            val decision = JarvisBrain.decide(settings, "지금 몇 시야?")
            runOnUiThread {
                note.text = if (decision != null) {
                    "연결 성공: ${decision.action?.type ?: decision.reply ?: "응답 수신"}"
                } else {
                    "연결 실패: 주소·모델·키와 네트워크를 확인하세요"
                }
            }
        }.start()
    }
}
