package dev.jarvis.voicelite

import android.app.Activity
import android.graphics.Color
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.Gravity
import android.view.View
import android.view.WindowManager
import android.view.WindowInsets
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
    private lateinit var historyPanel: LinearLayout
    private var requestId = 0
    private val positionTick = object : Runnable {
        override fun run() {
            updateWindowPosition()
            main.postDelayed(this, 200L)
        }
    }
    private fun dp(value: Int) = (value * resources.displayMetrics.density).toInt()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        JarvisAccessibilityService.instance?.let {
            it.showChatOverlay()
            finish()
            return
        }
        window.addFlags(WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL)
        window.clearFlags(WindowManager.LayoutParams.FLAG_DIM_BEHIND)
        window.setBackgroundDrawableResource(android.R.color.transparent)
        window.attributes = window.attributes.apply { gravity = Gravity.BOTTOM; dimAmount = 0f }
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(Color.TRANSPARENT)
            setPadding(dp(8), 0, dp(8), dp(6))
        }
        historyPanel = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            visibility = View.GONE
            setBackgroundColor(0xF0061626.toInt())
            setPadding(dp(12), dp(8), dp(12), dp(8))
        }
        scroll = ScrollView(this).apply { layoutParams = LinearLayout.LayoutParams(-1, dp(220)) }
        history = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        scroll.addView(history)
        historyPanel.addView(scroll)
        root.addView(historyPanel)
        val row = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(dp(6), dp(2), dp(6), dp(2))
            setBackgroundColor(0xE9072236.toInt())
        }
        row.addView(Button(this).apply {
            text = "▴"
            contentDescription = "채팅 기록 펼치기 또는 접기"
            setOnClickListener {
                historyPanel.visibility = if (historyPanel.visibility == View.VISIBLE) View.GONE else View.VISIBLE
                resizeWindow()
            }
        }, LinearLayout.LayoutParams(dp(44), dp(48)))
        input = EditText(this).apply {
            hint = "자비스에게 입력하세요"
            contentDescription = "자비스 채팅 입력"
            setSingleLine(true)
            imeOptions = android.view.inputmethod.EditorInfo.IME_ACTION_SEND
            setOnEditorActionListener { _, actionId, _ ->
                if (actionId == android.view.inputmethod.EditorInfo.IME_ACTION_SEND) { submit(); true } else false
            }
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
        resizeWindow()
        main.post(positionTick)
        addMessage("자비스", "질문이나 명령을 입력하세요. 선택한 두뇌와 연결됩니다.")
    }

    private fun updateWindowPosition() {
        val imeBottom = windowManager.currentWindowMetrics.windowInsets.getInsets(WindowInsets.Type.ime()).bottom
        val navId = resources.getIdentifier("navigation_bar_height", "dimen", "android")
        val navHeight = if (navId != 0) resources.getDimensionPixelSize(navId) else 0
        val bottom = maxOf(navHeight, imeBottom)
        if (window.attributes.y != bottom) window.attributes = window.attributes.apply { y = bottom }
    }

    private fun resizeWindow() {
        window.setLayout(WindowManager.LayoutParams.MATCH_PARENT, WindowManager.LayoutParams.WRAP_CONTENT)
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
        val tap = JarvisChatEngine.tapTarget(question)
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
            val response = runCatching {
                JarvisChatEngine.answer(this, question) { target ->
                    main.post { if (!isFinishing) startActivity(target) }
                }
            }.getOrElse { "요청을 처리하지 못했습니다." }
            main.post {
                if (isFinishing || isDestroyed || id != requestId) return@post
                addMessage("자비스", response)
                send.isEnabled = true
            }
        }.start()
    }

    override fun onDestroy() { requestId++; main.removeCallbacksAndMessages(null); super.onDestroy() }
}
