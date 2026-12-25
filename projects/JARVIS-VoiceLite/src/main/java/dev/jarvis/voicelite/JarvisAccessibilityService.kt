package dev.jarvis.voicelite

import android.accessibilityservice.AccessibilityService
import android.accessibilityservice.GestureDescription
import android.graphics.Path
import android.graphics.Rect
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityNodeInfo
import java.util.ArrayDeque

/** Screen reading + approved tapping inside the existing Jarvis app. */
class JarvisAccessibilityService : AccessibilityService() {
    data class ScreenIdentity(val windowId: Int, val packageName: String)
    data class ScreenElement(
        val label: String,
        val bounds: Rect,
        val clickable: Boolean,
        val scrollable: Boolean
    )
    override fun onAccessibilityEvent(event: AccessibilityEvent?) {}

    private val volumeDownTimes = ArrayDeque<Long>()
    /** Volume-down triple press = emergency stop, only while a goal loop runs.
        Other presses pass through so normal volume control is untouched. */
    override fun onKeyEvent(event: android.view.KeyEvent): Boolean {
        if (event.keyCode != android.view.KeyEvent.KEYCODE_VOLUME_DOWN ||
            event.action != android.view.KeyEvent.ACTION_DOWN || event.repeatCount != 0)
            return false
        val now = android.os.SystemClock.uptimeMillis()
        while (volumeDownTimes.isNotEmpty() && now - volumeDownTimes.first() > 1500L)
            volumeDownTimes.removeFirst()
        volumeDownTimes.addLast(now)
        if (volumeDownTimes.size < 3) return false
        volumeDownTimes.clear()
        return VoiceWakeService.agentStopHandler?.invoke() == true
    }

    private var agentStopView: android.widget.Button? = null
    /** Small stop button shown only while the goal loop is running. */
    fun showAgentStopOverlay(onStop: () -> Unit) {
        hudHandler.post {
            if (agentStopView != null) return@post
            val wm = getSystemService(android.view.WindowManager::class.java) ?: return@post
            fun dp(v: Int) = (v * resources.displayMetrics.density).toInt()
            val button = android.widget.Button(this).apply {
                text = "■ 중지"; isAllCaps = false; textSize = 15f
                setTextColor(android.graphics.Color.WHITE)
                background = android.graphics.drawable.GradientDrawable().apply {
                    cornerRadius = dp(24).toFloat()
                    setColor(0xD9B71C1C.toInt())
                    setStroke(dp(1), 0xFFFF8A80.toInt())
                }
                setPadding(dp(18), dp(8), dp(18), dp(8))
                contentDescription = "자비스 목표 진행 중지"
                setOnClickListener { onStop() }
            }
            val params = android.view.WindowManager.LayoutParams(
                android.view.WindowManager.LayoutParams.WRAP_CONTENT,
                android.view.WindowManager.LayoutParams.WRAP_CONTENT,
                android.view.WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
                android.view.WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE,
                android.graphics.PixelFormat.TRANSLUCENT
            ).apply {
                gravity = android.view.Gravity.BOTTOM or android.view.Gravity.END
                x = dp(16); y = dp(96)
            }
            if (runCatching { wm.addView(button, params) }.isSuccess) agentStopView = button
        }
    }
    fun hideAgentStopOverlay() {
        hudHandler.post {
            val wm = getSystemService(android.view.WindowManager::class.java)
            agentStopView?.let { runCatching { wm?.removeView(it) } }
            agentStopView = null
        }
    }
    override fun onInterrupt() {}
    override fun onServiceConnected() { instance = this }
    override fun onDestroy() {
        if (instance === this) instance = null
        hideChatOverlay()
        hideAgentStopOverlay()
        hudHandler.removeCallbacksAndMessages(null)
        cursorAnimator?.cancel()
        val wm = getSystemService(android.view.WindowManager::class.java)
        cursorView?.let { runCatching { wm?.removeView(it) } }
        hudView?.let { runCatching { wm?.removeView(it) } }
        cursorView = null; cursorParams = null; hudView = null
        super.onDestroy()
    }

    fun screenText(): List<String> {
        val root = runCatching { rootInActiveWindow }.getOrNull() ?: return emptyList()
        val out = LinkedHashSet<String>()
        val queue = ArrayDeque<AccessibilityNodeInfo>()
        queue.add(root)
        var visited = 0
        while (queue.isNotEmpty() && visited++ < 400 && out.size < 60) {
            val node = queue.removeFirst()
            runCatching {
                if (node.isVisibleToUser && !node.isPassword) {
                    node.text?.toString()?.trim()?.take(120)?.takeIf { it.isNotEmpty() }?.let(out::add)
                    node.contentDescription?.toString()?.trim()?.take(120)?.takeIf { it.isNotEmpty() }?.let(out::add)
                    for (i in 0 until node.childCount) node.getChild(i)?.let(queue::addLast)
                }
            }
        }
        return out.take(60)
    }

    fun screenIdentity(): ScreenIdentity? = runCatching {
        rootInActiveWindow?.let { ScreenIdentity(it.windowId, it.packageName?.toString().orEmpty()) }
    }.getOrNull()

    /** Visible accessibility metadata for matching and detecting changed screens. */
    fun screenElements(): List<ScreenElement> = runCatching {
        val root = rootInActiveWindow ?: return@runCatching emptyList()
        val queue = ArrayDeque<AccessibilityNodeInfo>()
        val elements = ArrayList<ScreenElement>()
        queue.add(root)
        var visited = 0
        while (queue.isNotEmpty() && visited++ < 400) {
            val node = queue.removeFirst()
            if (!node.isVisibleToUser || node.isPassword) continue
            val bounds = Rect().also { node.getBoundsInScreen(it) }
            if (!bounds.isEmpty) {
                val label = node.text?.toString()?.trim()?.take(120)
                    ?.takeIf { it.isNotEmpty() }
                    ?: node.contentDescription?.toString()?.trim()?.take(120).orEmpty()
                if (label.isNotEmpty() || node.isScrollable) {
                    elements.add(ScreenElement(label, bounds, node.isClickable, node.isScrollable))
                }
            }
            for (i in 0 until node.childCount) node.getChild(i)?.let(queue::addLast)
        }
        elements
    }.getOrDefault(emptyList())

    fun screenSignature(): String = screenElements().joinToString("|") {
        "${it.label}@${it.bounds.flattenToString()}:${it.clickable}:${it.scrollable}"
    }

    fun exactTargetCount(query: String): Int = runCatching {
        val root = rootInActiveWindow ?: return@runCatching 0
        root.findAccessibilityNodeInfosByText(query).filter { node ->
            node.isVisibleToUser && node.isEnabled && !node.isPassword &&
                (node.text?.toString()?.trim().equals(query, true) ||
                    node.contentDescription?.toString()?.trim().equals(query, true))
        }.distinctBy { node -> Rect().also { node.getBoundsInScreen(it) }.flattenToString() }.size
    }.getOrDefault(0)

    fun scrollForward(): Boolean = runCatching {
        val root = rootInActiveWindow ?: return@runCatching false
        val queue = ArrayDeque<AccessibilityNodeInfo>()
        queue.add(root)
        var visited = 0
        while (queue.isNotEmpty() && visited++ < 400) {
            val node = queue.removeFirst()
            if (!node.isVisibleToUser) continue
            if (node.isScrollable && node.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD))
                return@runCatching true
            for (i in 0 until node.childCount) node.getChild(i)?.let(queue::addLast)
        }
        false
    }.getOrDefault(false)

    fun tapByText(query: String): Boolean = runCatching { tapByTextSafely(query, null) }.getOrDefault(false)

    fun tapByText(query: String, onResult: (Boolean) -> Unit): Boolean =
        runCatching { tapByTextSafely(query, onResult) }.getOrDefault(false)

    private fun tapByTextSafely(query: String, onResult: ((Boolean) -> Unit)?): Boolean {
        val root = rootInActiveWindow ?: return false
        val wanted = query.trim().removeSuffix(" 버튼").removeSuffix(" 항목").trim()
        if (wanted.isEmpty()) return false
        val matches = root.findAccessibilityNodeInfosByText(wanted)
            .filter { it.isVisibleToUser && it.isEnabled && !it.isPassword &&
                (it.text?.toString()?.trim().equals(wanted, true) ||
                    it.contentDescription?.toString()?.trim().equals(wanted, true)) }
            .distinctBy { node -> Rect().also { node.getBoundsInScreen(it) }.flattenToString() }
        if (matches.size != 1) return false
        val node = matches.single()
        val bounds = Rect(); node.getBoundsInScreen(bounds)
        if (bounds.isEmpty) return false
        val screen = screenIdentity() ?: return false
        moveCursorTo(bounds.centerX(), bounds.centerY())
        // The cursor must reach the target before a click is dispatched. Re-resolve
        // the node after travel so a changed screen cannot receive a stale tap.
        hudHandler.postDelayed({
            if (screenIdentity() != screen) { onResult?.invoke(false); return@postDelayed }
            val current = rootInActiveWindow ?: run { onResult?.invoke(false); return@postDelayed }
            val stillVisible = current.findAccessibilityNodeInfosByText(wanted).filter {
                it.isVisibleToUser && it.isEnabled && !it.isPassword &&
                    (it.text?.toString()?.trim().equals(wanted, true) ||
                        it.contentDescription?.toString()?.trim().equals(wanted, true))
            }.distinctBy { node -> Rect().also { node.getBoundsInScreen(it) }.flattenToString() }
            val selected = stillVisible.singleOrNull() ?: run { onResult?.invoke(false); return@postDelayed }
            val rect = Rect().also { selected.getBoundsInScreen(it) }
            if (rect.isEmpty || rect.centerX() != bounds.centerX() || rect.centerY() != bounds.centerY()) {
                onResult?.invoke(false); return@postDelayed
            }
            var target: AccessibilityNodeInfo? = selected
            while (target != null && !target.isClickable) target = target.parent
            if (target?.performAction(AccessibilityNodeInfo.ACTION_CLICK) == true) {
                onResult?.invoke(true); return@postDelayed
            }
            val path = Path().apply { moveTo(rect.centerX().toFloat(), rect.centerY().toFloat()) }
            val gesture = GestureDescription.Builder()
                .addStroke(GestureDescription.StrokeDescription(path, 0, 80)).build()
            val callback = if (onResult == null) null else object : GestureResultCallback() {
                override fun onCompleted(gestureDescription: GestureDescription?) { onResult(true) }
                override fun onCancelled(gestureDescription: GestureDescription?) { onResult(false) }
            }
            if (!dispatchGesture(gesture, callback, hudHandler)) onResult?.invoke(false)
        }, 480L)
        return true
    }


    private var cursorView: android.widget.TextView? = null
    private var cursorParams: android.view.WindowManager.LayoutParams? = null
    private var cursorAnimator: android.animation.ValueAnimator? = null
    private val hideCursor = Runnable {
        val wm = getSystemService(android.view.WindowManager::class.java)
        cursorAnimator?.cancel(); cursorAnimator = null
        cursorView?.let { runCatching { wm?.removeView(it) } }
        cursorView = null; cursorParams = null
    }
    private val hideHud = Runnable {
        val wm = getSystemService(android.view.WindowManager::class.java)
        hudView?.let { runCatching { wm?.removeView(it) } }
        hudView = null
    }
    /** Freedive-style visible cursor that glides to the tap target. */
    fun moveCursorTo(x: Int, y: Int) {
        hudHandler.post {
            val wm = getSystemService(android.view.WindowManager::class.java) ?: return@post
            if (cursorView == null) {
                val view = android.widget.TextView(this).apply {
                    text = "➤"; textSize = 26f
                    setTextColor(0xFF43E4FF.toInt())
                    setShadowLayer(8f, 0f, 0f, 0xFF43E4FF.toInt())
                }
                val params = android.view.WindowManager.LayoutParams(
                    android.view.WindowManager.LayoutParams.WRAP_CONTENT,
                    android.view.WindowManager.LayoutParams.WRAP_CONTENT,
                    android.view.WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
                    android.view.WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                        android.view.WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE,
                    android.graphics.PixelFormat.TRANSLUCENT
                ).apply {
                    gravity = android.view.Gravity.TOP or android.view.Gravity.START
                    this.x = resources.displayMetrics.widthPixels / 2
                    this.y = resources.displayMetrics.heightPixels / 2
                }
                if (runCatching { wm.addView(view, params) }.isFailure) return@post
                cursorView = view; cursorParams = params
            }
            cursorAnimator?.cancel()
            hudHandler.removeCallbacks(hideCursor)
            val params = cursorParams ?: return@post
            val startX = params.x; val startY = params.y
            val anim = android.animation.ValueAnimator.ofFloat(0f, 1f).apply {
                duration = 450
                addUpdateListener { a ->
                    val t = a.animatedValue as Float
                    params.x = (startX + (x - startX) * t).toInt()
                    params.y = (startY + (y - startY) * t).toInt()
                    cursorView?.let { runCatching { wm.updateViewLayout(it, params) } }
                }
            }
            cursorAnimator = anim
            anim.start()
            hudHandler.postDelayed(hideCursor, 4000)
        }
    }
    private var hudView: OrbitView? = null
    private val hudHandler = android.os.Handler(android.os.Looper.getMainLooper())
    private var chatView: android.widget.LinearLayout? = null
    private var chatParams: android.view.WindowManager.LayoutParams? = null
    private var chatRequestId = 0
    private val chatPositionTick = object : Runnable {
        override fun run() {
            val wm = getSystemService(android.view.WindowManager::class.java)
            val params = chatParams
            val view = chatView
            if (wm == null || params == null || view == null) return
            val navId = resources.getIdentifier("navigation_bar_height", "dimen", "android")
            val navHeight = if (navId != 0) resources.getDimensionPixelSize(navId) else 0
            val screenBottom = wm.maximumWindowMetrics.bounds.bottom
            val imeTop = windows.firstOrNull {
                it.type == android.view.accessibility.AccessibilityWindowInfo.TYPE_INPUT_METHOD
            }?.let { keyboard ->
                android.graphics.Rect().also { keyboard.getBoundsInScreen(it) }.top
            }
            val imeHeight = if (imeTop != null && imeTop in 1 until screenBottom)
                screenBottom - imeTop else 0
            val bottom = maxOf(navHeight, imeHeight)
            if (params.y != bottom) {
                params.y = bottom
                runCatching { wm.updateViewLayout(view, params) }
            }
            hudHandler.postDelayed(this, 200L)
        }
    }

    fun hideChatOverlay() {
        hudHandler.removeCallbacks(chatPositionTick)
        chatRequestId++
        val wm = getSystemService(android.view.WindowManager::class.java)
        chatView?.let { runCatching { wm?.removeView(it) } }
        chatView = null
        chatParams = null
    }

    /** Small touchable input window; every pixel outside its bounds remains available to the app below. */
    fun showChatOverlay() {
        hudHandler.post {
            if (chatView != null) return@post
            val wm = getSystemService(android.view.WindowManager::class.java) ?: return@post
            fun dp(v: Int) = (v * resources.displayMetrics.density).toInt()
            val root = android.widget.LinearLayout(this).apply {
                orientation = android.widget.LinearLayout.VERTICAL
                setPadding(dp(8), 0, dp(8), dp(6))
            }
            val history = android.widget.LinearLayout(this).apply {
                orientation = android.widget.LinearLayout.VERTICAL
                visibility = android.view.View.GONE
                setBackgroundColor(0xF0061626.toInt())
                setPadding(dp(8), dp(8), dp(8), dp(8))
            }
            val scroll = android.widget.ScrollView(this)
            val messages = android.widget.LinearLayout(this).apply { orientation = android.widget.LinearLayout.VERTICAL }
            scroll.addView(messages)
            history.addView(scroll, android.widget.LinearLayout.LayoutParams(-1, dp(220)))
            root.addView(history)
            val row = android.widget.LinearLayout(this).apply {
                orientation = android.widget.LinearLayout.HORIZONTAL
                gravity = android.view.Gravity.CENTER_VERTICAL
                setPadding(dp(5), dp(2), dp(5), dp(2))
                setBackgroundColor(0xEB072236.toInt())
            }
            row.addView(android.widget.Button(this).apply {
                text = "▴"
                contentDescription = "채팅 기록 펼치기 또는 접기"
                setOnClickListener {
                    history.visibility = if (history.visibility == android.view.View.VISIBLE)
                        android.view.View.GONE else android.view.View.VISIBLE
                    chatParams?.let { p -> runCatching { wm.updateViewLayout(root, p) } }
                }
            }, android.widget.LinearLayout.LayoutParams(dp(44), dp(48)))
            val input = android.widget.EditText(this).apply {
                hint = "자비스에게 입력하세요"
                contentDescription = "자비스 채팅 입력"
                setSingleLine(true)
                imeOptions = android.view.inputmethod.EditorInfo.IME_ACTION_SEND
                textSize = 16f
                setTextColor(android.graphics.Color.WHITE)
                setHintTextColor(0xFF88AFC3.toInt())
            }
            row.addView(input, android.widget.LinearLayout.LayoutParams(0, dp(50), 1f))
            val send = android.widget.Button(this).apply { text = "전송"; isAllCaps = false }
            row.addView(send, android.widget.LinearLayout.LayoutParams(dp(70), dp(50)))
            row.addView(android.widget.Button(this).apply {
                text = "×"; contentDescription = "채팅 닫기"
                setOnClickListener { hideChatOverlay() }
            }, android.widget.LinearLayout.LayoutParams(dp(42), dp(48)))
            root.addView(row)
            val params = android.view.WindowManager.LayoutParams(
                android.view.WindowManager.LayoutParams.MATCH_PARENT,
                android.view.WindowManager.LayoutParams.WRAP_CONTENT,
                android.view.WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
                android.view.WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL,
                android.graphics.PixelFormat.TRANSLUCENT
            ).apply {
                gravity = android.view.Gravity.BOTTOM
                softInputMode = android.view.WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE
            }
            if (runCatching { wm.addView(root, params) }.isFailure) return@post
            chatView = root
            chatParams = params
            hudHandler.post(chatPositionTick)
            fun addMessage(speaker: String, message: String) {
                messages.addView(android.widget.TextView(this).apply {
                    text = "$speaker: $message"
                    textSize = 15f
                    setTextColor(0xFFC8EEFF.toInt())
                    setPadding(dp(4), dp(5), dp(4), dp(5))
                })
                scroll.post { scroll.fullScroll(android.view.View.FOCUS_DOWN) }
            }
            fun submit() {
                val question = input.text.toString().trim().take(500)
                if (question.isEmpty() || !send.isEnabled) return
                input.text.clear()
                addMessage("나", question)
                val tap = JarvisChatEngine.tapTarget(question)
                if (tap != null) {
                    addMessage("자비스", if (tapByText(tap)) "$tap 항목으로 커서를 이동한 뒤 터치를 요청했습니다."
                        else "$tap 항목을 현재 화면에서 찾지 못했습니다.")
                    return
                }
                send.isEnabled = false
                val id = ++chatRequestId
                Thread {
                    val answer = runCatching {
                        JarvisChatEngine.answer(this, question) { target ->
                            target.addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK)
                            hudHandler.post { startActivity(target) }
                        }
                    }.getOrElse { "요청을 처리하지 못했습니다." }
                    hudHandler.post {
                        if (chatView !== root || id != chatRequestId) return@post
                        addMessage("자비스", answer)
                        send.isEnabled = true
                    }
                }.start()
            }
            send.setOnClickListener { submit() }
            input.setOnEditorActionListener { _, actionId, _ ->
                if (actionId == android.view.inputmethod.EditorInfo.IME_ACTION_SEND) { submit(); true } else false
            }
            addMessage("자비스", "질문이나 명령을 입력하세요.")
        }
    }
    fun showHudOverlay() {
        hudHandler.post {
            val wm = getSystemService(android.view.WindowManager::class.java) ?: return@post
            if (hudView == null) {
                val size = (resources.displayMetrics.widthPixels * 0.60f).toInt()
                val view = OrbitView(this, transparentHud = true)
                val params = android.view.WindowManager.LayoutParams(
                    size, size,
                    android.view.WindowManager.LayoutParams.TYPE_ACCESSIBILITY_OVERLAY,
                    android.view.WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                        android.view.WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE,
                    android.graphics.PixelFormat.TRANSLUCENT
                ).apply { gravity = android.view.Gravity.CENTER }
                runCatching { wm.addView(view, params); hudView = view }
            }
        }
    }
    fun hideHudOverlay() {
        hudHandler.post(hideHud)
    }
    fun swipe(direction: String): Boolean {
        val metrics = resources.displayMetrics
        val w = metrics.widthPixels.toFloat(); val h = metrics.heightPixels.toFloat()
        val (x1, y1, x2, y2) = when (direction) {
            "up" -> listOf(w/2, h*0.75f, w/2, h*0.25f)
            "down" -> listOf(w/2, h*0.25f, w/2, h*0.75f)
            "left" -> listOf(w*0.85f, h/2, w*0.15f, h/2)
            else -> listOf(w*0.15f, h/2, w*0.85f, h/2)
        }
        val path = Path().apply { moveTo(x1, y1); lineTo(x2, y2) }
        val gesture = GestureDescription.Builder()
            .addStroke(GestureDescription.StrokeDescription(path, 0, 350)).build()
        return dispatchGesture(gesture, null, null)
    }
    fun global(action: Int): Boolean = performGlobalAction(action)
    fun typeText(text: String): Boolean {
        val root = rootInActiveWindow ?: return false
        val queue = ArrayDeque<AccessibilityNodeInfo>()
        queue.add(root)
        var node: AccessibilityNodeInfo? = null
        var visited = 0
        while (queue.isNotEmpty() && visited++ < 400) {
            val current = queue.removeFirst()
            if (current.isFocused && current.isEditable && current.isVisibleToUser) {
                node = current; break
            }
            for (i in 0 until current.childCount) current.getChild(i)?.let(queue::addLast)
        }
        val focused = node ?: return false
        val args = android.os.Bundle().apply {
            putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, text)
        }
        return focused.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, args)
    }

    companion object {
        @Volatile var instance: JarvisAccessibilityService? = null
    }
}
