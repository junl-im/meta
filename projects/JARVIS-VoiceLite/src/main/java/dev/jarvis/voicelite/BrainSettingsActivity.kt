package dev.jarvis.voicelite

import android.app.Activity
import android.content.Intent
import android.graphics.Color
import android.net.Uri
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.widget.Button
import android.widget.LinearLayout
import android.widget.RadioButton
import android.widget.RadioGroup
import android.widget.ScrollView
import android.widget.Switch
import android.widget.TextView
import android.widget.Toast

/**
 * Choose the Jarvis brain. No API keys:
 * free local commands, ChatGPT account sign-in (plan usage),
 * or handing questions to the Gemini app.
 */
class BrainSettingsActivity : Activity() {

    private lateinit var note: TextView
    private lateinit var chatGptButton: Button
    private lateinit var testButton: Button

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val dp = { v: Int -> (v * resources.displayMetrics.density).toInt() }
        val body = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(22), dp(22), dp(22), dp(20))
            background = android.graphics.drawable.GradientDrawable(
                android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
                intArrayOf(Color.rgb(5,11,28), Color.rgb(7,20,36), Color.rgb(10,27,51)))
        }
        body.addView(TextView(this).apply {
            text = "자비스 설정"
            textSize = 24f
            setTextColor(Color.rgb(125, 240, 255))
            gravity = Gravity.CENTER
        })
        body.addView(TextView(this).apply {
            text = "API 키는 쓰지 않습니다. 기본 명령은 무료 로컬로 즉시 실행되고, 못 알아들은 말만 선택한 두뇌에게 묻습니다."
            textSize = 14f
            setTextColor(Color.rgb(196, 205, 235))
            setPadding(0, dp(12), 0, dp(16))
        })

        body.addView(TextView(this).apply {
            text = "기본 어시스턴트"
            textSize = 16f
            setTextColor(Color.rgb(125, 240, 255))
            setPadding(0, dp(6), 0, dp(8))
        })
        body.addView(Button(this).apply {
            text = if (AssistantSettings.isSelected(this@BrainSettingsActivity))
                "기본 어시스턴트: 자비스 ✓ (바꾸기)" else "기본 어시스턴트로 자비스 지정"
            textSize = 14f
            isAllCaps = false
            setTextColor(Color.rgb(223,249,255))
            background = android.graphics.drawable.GradientDrawable(
                android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT,
                intArrayOf(Color.rgb(14,94,122), Color.rgb(18,58,110))
            ).apply {
                cornerRadius = dp(14).toFloat()
                setStroke(dp(1), Color.rgb(104,229,251))
            }
            setOnClickListener { AssistantSettings.open(this@BrainSettingsActivity) }
        }, LinearLayout.LayoutParams(-1, dp(50)).apply { bottomMargin = dp(18) })
        body.addView(Switch(this).apply {
            text = "다른 앱에서 반응형 HUD 표시"
            setTextColor(Color.rgb(223,249,255))
            textSize = 15f
            isChecked = HudPresentation.enabled(this@BrainSettingsActivity)
            setOnCheckedChangeListener { _, enabled ->
                HudPresentation.setEnabled(this@BrainSettingsActivity, enabled)
            }
        }, LinearLayout.LayoutParams(-1, dp(46)))
        body.addView(TextView(this).apply {
            text = "기본 어시스턴트로 지정한 경우, 호출하거나 응답할 때 투명 코어를 표시합니다. 응답이 끝나면 자동으로 사라집니다."
            textSize = 12f
            setTextColor(Color.rgb(155,194,216))
            setPadding(0, 0, 0, dp(16))
        })
        body.addView(TextView(this).apply {
            text = "자비스 두뇌"
            textSize = 16f
            setTextColor(Color.rgb(125, 240, 255))
            setPadding(0, 0, 0, dp(8))
        })
        val radios = RadioGroup(this)
        JarvisBrain.Provider.entries.forEachIndexed { index, provider ->
            radios.addView(RadioButton(this).apply {
                id = index + 1
                text = provider.label
                textSize = 16f
                setTextColor(Color.WHITE)
                isChecked = provider == JarvisBrain.provider(this@BrainSettingsActivity)
                setOnClickListener {
                    JarvisBrain.setProvider(this@BrainSettingsActivity, provider)
                    refreshNote()
                }
            })
        }
        body.addView(radios)

        note = TextView(this).apply {
            textSize = 13f
            setTextColor(Color.rgb(255, 214, 130))
            setPadding(0, dp(14), 0, dp(14))
        }
        body.addView(note)

        chatGptButton = Button(this).apply {
            textSize = 15f
            isAllCaps = false
            setTextColor(Color.rgb(223,249,255))
            background = android.graphics.drawable.GradientDrawable(
                android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT,
                intArrayOf(Color.rgb(14,94,122), Color.rgb(18,58,110))
            ).apply {
                cornerRadius = dp(14).toFloat()
                setStroke(dp(1), Color.rgb(104,229,251))
            }
            setOnClickListener { toggleChatGptSignIn() }
        }
        body.addView(chatGptButton, LinearLayout.LayoutParams(-1, dp(56)))

        testButton = Button(this).apply {
            text = "ChatGPT 연결 테스트"
            textSize = 14f
            isAllCaps = false
            setTextColor(Color.rgb(191,233,247))
            background = android.graphics.drawable.GradientDrawable(
                android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT,
                intArrayOf(Color.rgb(11,30,51), Color.rgb(14,42,74))
            ).apply {
                cornerRadius = dp(14).toFloat()
                setStroke(dp(1), Color.rgb(46,127,168))
            }
            setOnClickListener { testChatGpt() }
        }
        body.addView(testButton, LinearLayout.LayoutParams(-1, dp(52)).apply { topMargin = dp(10) })

        body.addView(TextView(this).apply {
            text = "온디바이스 무료 AI 모델(Gemma 등)은 다음 버전에서 다운로드 방식으로 추가 예정입니다."
            textSize = 13f
            setTextColor(Color.rgb(150, 160, 200))
            setPadding(0, dp(16), 0, 0)
        })

        val card = ScrollView(this).apply {
            addView(body)
            background = android.graphics.drawable.GradientDrawable(
                android.graphics.drawable.GradientDrawable.Orientation.TOP_BOTTOM,
                intArrayOf(Color.rgb(8,22,44), Color.rgb(5,15,34))
            ).apply {
                cornerRadius = dp(24).toFloat()
                setStroke(dp(1), Color.rgb(104,229,251))
            }
        }
        val outer = android.widget.FrameLayout(this).apply {
            setBackgroundColor(Color.argb(160, 2, 6, 18))
            setOnClickListener { finish() }
        }
        card.setOnClickListener { }
        outer.addView(card, android.widget.FrameLayout.LayoutParams(
            (resources.displayMetrics.widthPixels * 0.92f).toInt(),
            (resources.displayMetrics.heightPixels * 0.82f).toInt(),
            Gravity.CENTER))
        setContentView(outer)
        refreshNote()
    }

    override fun onStart() { super.onStart(); HudPresentation.screenStarted() }
    override fun onStop() { HudPresentation.screenStopped(); super.onStop() }
    override fun onResume() {
        super.onResume()
        if (::note.isInitialized) refreshNote()
    }

    private fun refreshNote() {
        val signedIn = JarvisBrain.isChatGptSignedIn(this)
        val showChatGpt = JarvisBrain.provider(this) == JarvisBrain.Provider.CHATGPT
        if (::chatGptButton.isInitialized)
            chatGptButton.visibility = if (showChatGpt) View.VISIBLE else View.GONE
        if (::testButton.isInitialized)
            testButton.visibility = if (showChatGpt) View.VISIBLE else View.GONE
        chatGptButton.text = if (signedIn) "ChatGPT 연결 해제" else "ChatGPT 계정으로 연결"
        note.text = when (JarvisBrain.provider(this)) {
            JarvisBrain.Provider.LOCAL ->
                "인터넷 없이 무료로 동작합니다. 대화형 질문은 답하지 못합니다."
            JarvisBrain.Provider.CHATGPT ->
                if (signedIn) "ChatGPT 구독 사용량으로 답합니다. API 키와 추가 요금은 없습니다."
                else "아래 버튼으로 ChatGPT 계정에 로그인하세요. 구독 사용량만 쓰고 API 키는 만들지 않습니다."
            JarvisBrain.Provider.GEMINI_APP ->
                "Google은 Gemini 구독 로그인을 외부 앱에 열어주지 않아, 질문을 복사해 Gemini 앱을 엽니다. 붙여넣기만 하면 됩니다."
        }
    }

    private fun toggleChatGptSignIn() {
        if (JarvisBrain.isChatGptSignedIn(this)) {
            JarvisBrain.signOutChatGpt(this)
            Toast.makeText(this, "ChatGPT 연결을 해제했습니다", Toast.LENGTH_LONG).show()
            refreshNote()
            return
        }
        note.text = "브라우저에서 ChatGPT 로그인과 권한 승인을 진행하세요…"
        Thread {
            val attempt = JarvisBrain.beginSignIn(this)
            runOnUiThread {
                startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(attempt.authorizeUrl)))
            }
            val code = runCatching { JarvisBrain.awaitCallback(attempt.state) }.getOrNull()
            val failure = when {
                code == null -> "브라우저 승인 후 앱으로 돌아오지 못했습니다. 다시 시도하세요."
                else -> attempt.exchange(this, code)
            }
            runOnUiThread {
                if (failure == null) {
                    Toast.makeText(this, "ChatGPT 연결 완료", Toast.LENGTH_LONG).show()
                } else {
                    note.text = "연결 실패: $failure"
                }
                refreshNote()
                if (failure != null) note.text = "연결 실패: $failure"
            }
        }.start()
    }

    private fun testChatGpt() {
        if (!JarvisBrain.isChatGptSignedIn(this)) {
            Toast.makeText(this, "먼저 ChatGPT 계정으로 연결하세요", Toast.LENGTH_LONG).show()
            return
        }
        note.text = "ChatGPT 연결 테스트 중…"
        Thread {
            val decision = JarvisBrain.decideWithChatGpt(this, "지금 몇 시야?")
            runOnUiThread {
                note.text = if (decision != null) {
                    "연결 성공: ${decision.action?.type ?: decision.reply ?: "응답 수신"}"
                } else {
                    "연결 실패: 구독 상태와 네트워크를 확인하세요"
                }
            }
        }.start()
    }
}
