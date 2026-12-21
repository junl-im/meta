package dev.jarvis.voicelite

import android.app.Activity
import android.content.Intent
import android.graphics.Color
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.Gravity
import android.view.inputmethod.InputMethodManager
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView

/** Text entry for the selected Jarvis brain and the same local command router. */
class JarvisChatActivity : Activity() {
    private val main = Handler(Looper.getMainLooper())
    private lateinit var history: LinearLayout
    private lateinit var scroll: ScrollView
    private lateinit var input: EditText
    private lateinit var send: Button
    private var requestId = 0
    private fun dp(value: Int) = (value * resources.displayMetrics.density).toInt()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = 0xFF020811.toInt()
        window.navigationBarColor = 0xFF020811.toInt()
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(0xFF061626.toInt())
            setPadding(dp(16), dp(12), dp(16), dp(12))
        }
        val title = TextView(this).apply {
            text = "J.A.R.V.I.S  /  채팅 모드"
            textSize = 20f
            setTextColor(0xFFBDEEFF.toInt())
            setPadding(0, dp(8), 0, dp(12))
        }
        root.addView(title)
        scroll = ScrollView(this).apply { isFillViewport = true }
        history = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        scroll.addView(history)
        root.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
        val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        input = EditText(this).apply {
            hint = "자비스에게 입력하세요"
            contentDescription = "자비스 채팅 입력"
            setSingleLine(false)
            maxLines = 4
            textSize = 16f
            setTextColor(Color.WHITE)
            setHintTextColor(0xFF88AFC3.toInt())
            backgroundTintList = android.content.res.ColorStateList.valueOf(0xFF58D9FF.toInt())
        }
        row.addView(input, LinearLayout.LayoutParams(0, -2, 1f))
        send = Button(this).apply {
            text = "전송"
            contentDescription = "채팅 전송"
            isAllCaps = false
            setOnClickListener { submit() }
        }
        row.addView(send, LinearLayout.LayoutParams(dp(72), dp(52)))
        root.addView(row)
        setContentView(root)
        addMessage("자비스", "질문이나 명령을 입력하세요. 선택한 두뇌와 연결됩니다.")
    }

    private fun addMessage(speaker: String, message: String) {
        val card = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(12), dp(10), dp(12), dp(10))
            setBackgroundColor(if (speaker == "나") 0xFF123654.toInt() else 0xFF0C253D.toInt())
        }
        card.addView(TextView(this).apply {
            text = speaker
            textSize = 14f
            setTextColor(0xFF58D9FF.toInt())
        })
        card.addView(TextView(this).apply {
            text = message
            textSize = 16f
            setTextColor(if (speaker == "나") 0xFFE2F9FF.toInt() else 0xFF9DDCFF.toInt())
            contentDescription = message
            setOnClickListener {
                input.setText(message)
                input.setSelection(input.text.length)
            }
        })
        history.addView(card, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = dp(8) })
        scroll.post { scroll.fullScroll(ScrollView.FOCUS_DOWN) }
    }

    private fun submit() {
        val question = input.text.toString().trim().take(500)
        if (question.isEmpty() || !send.isEnabled) return
        input.text.clear()
        addMessage("나", question)
        val tap = tapTarget(question)
        if (tap != null) {
            // Accessibility calls for our own window must run on the UI thread.
            // A worker-thread query can wait on the same window it is querying.
            val svc = JarvisAccessibilityService.instance
            val result = when {
                svc == null -> "화면제어가 꺼져 있습니다. 접근성에서 자비스 화면제어를 켜 주세요."
                svc.tapByText(tap) -> "$tap 항목으로 커서를 이동한 뒤 터치를 요청했습니다."
                else -> "$tap 항목을 현재 화면에서 찾지 못했습니다."
            }
            addMessage("자비스", result)
            return
        }
        send.isEnabled = false
        val id = ++requestId
        Thread {
            val response = runCatching { answer(question) }.getOrElse { "요청을 처리하지 못했습니다." }
            main.post {
                if (isFinishing || isDestroyed || id != requestId) return@post
                addMessage("자비스", response)
                send.isEnabled = true
            }
        }.start()
    }

    private fun tapTarget(question: String): String? =
        Regex("^(.{1,60}?)\\s*(?:을|를)?\\s*(?:눌러줘|눌러|터치해줘|클릭해줘)$")
            .matchEntire(question)?.groupValues?.get(1)?.trim()
            ?: Regex("^tap (.{1,60})$", RegexOption.IGNORE_CASE)
                .matchEntire(question)?.groupValues?.get(1)?.trim()

    private fun answer(question: String): String {
        val action = JarvisIntentRouter.fromSpeech(question)
        if (action != null) return execute(action)
        return when (JarvisBrain.provider(this)) {
            JarvisBrain.Provider.LOCAL -> "아직 이해하지 못했습니다. 다른 표현으로 입력해 주세요."
            JarvisBrain.Provider.NANO -> QwenBrain.answer(this, question)
                ?: "무료 AI 모델이 준비되지 않았습니다. 설정에서 모델을 설치해 주세요."
            JarvisBrain.Provider.CHATGPT -> {
                if (!JarvisBrain.isChatGptSignedIn(this)) "ChatGPT 연결이 필요합니다. 자비스 설정에서 로그인해 주세요."
                else {
                    val decision = JarvisBrain.decideWithChatGpt(this, question)
                    when {
                        decision?.action != null -> execute(decision.action)
                        !decision?.reply.isNullOrBlank() -> decision!!.reply!!
                        else -> "ChatGPT 응답에 실패했습니다. 설정의 연결 테스트를 확인해 주세요."
                    }
                }
            }
            JarvisBrain.Provider.GEMINI_APP -> {
                val handoff = JarvisIntentRouter.intent(this, JarvisIntentRouter.Action("gemini_handoff", question))
                if (handoff != null) {
                    main.post { if (!isFinishing) startActivity(handoff) }
                    "질문을 복사하고 Gemini를 엽니다. 입력창에 붙여넣어 주세요."
                } else "Gemini 앱을 열 수 없습니다."
            }
        }
    }

    private fun execute(action: JarvisIntentRouter.Action): String {
        if (action.type == "chat_mode") return "채팅 모드가 열려 있습니다."
        if (action.type == "stop_listening") return "음성 모드는 홈 화면에서 중지할 수 있습니다."
        if (action.type in JarvisIntentRouter.deviceActionTypes)
            return JarvisDeviceActions.execute(this, action) ?: "이 기기에서는 실행할 수 없습니다."
        val target = JarvisIntentRouter.intent(this, action) ?: return "실행할 앱이나 명령을 찾지 못했습니다."
        main.post { if (!isFinishing) startActivity(target) }
        return "실행을 요청했습니다."
    }

    override fun onDestroy() { requestId++; main.removeCallbacksAndMessages(null); super.onDestroy() }
}
