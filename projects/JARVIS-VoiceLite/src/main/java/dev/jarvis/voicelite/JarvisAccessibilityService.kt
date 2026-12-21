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
    override fun onAccessibilityEvent(event: AccessibilityEvent?) {}
    override fun onInterrupt() {}
    override fun onServiceConnected() { instance = this }
    override fun onDestroy() {
        if (instance === this) instance = null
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

    fun exactTargetCount(query: String): Int = runCatching {
        val root = rootInActiveWindow ?: return@runCatching 0
        root.findAccessibilityNodeInfosByText(query).count { node ->
            node.isVisibleToUser && node.isEnabled && !node.isPassword &&
                (node.text?.toString()?.trim().equals(query, true) ||
                    node.contentDescription?.toString()?.trim().equals(query, true))
        }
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

    fun tapByText(query: String): Boolean = runCatching { tapByTextSafely(query) }.getOrDefault(false)

    private fun tapByTextSafely(query: String): Boolean {
        val root = rootInActiveWindow ?: return false
        val wanted = query.trim().removeSuffix(" 버튼").removeSuffix(" 항목").trim()
        if (wanted.isEmpty()) return false
        val matches = root.findAccessibilityNodeInfosByText(wanted)
            .filter { it.isVisibleToUser && it.isEnabled && !it.isPassword &&
                (it.text?.toString()?.trim().equals(wanted, true) ||
                    it.contentDescription?.toString()?.trim().equals(wanted, true)) }
        if (matches.size != 1) return false
        val node = matches.single()
        val bounds = Rect(); node.getBoundsInScreen(bounds)
        if (bounds.isEmpty) return false
        val screen = screenIdentity() ?: return false
        moveCursorTo(bounds.centerX(), bounds.centerY())
        // The cursor must reach the target before a click is dispatched. Re-resolve
        // the node after travel so a changed screen cannot receive a stale tap.
        hudHandler.postDelayed({
            if (screenIdentity() != screen) return@postDelayed
            val current = rootInActiveWindow ?: return@postDelayed
            val stillVisible = current.findAccessibilityNodeInfosByText(wanted).filter {
                it.isVisibleToUser && it.isEnabled && !it.isPassword &&
                    (it.text?.toString()?.trim().equals(wanted, true) ||
                        it.contentDescription?.toString()?.trim().equals(wanted, true))
            }
            val selected = stillVisible.singleOrNull() ?: return@postDelayed
            val rect = Rect().also { selected.getBoundsInScreen(it) }
            if (rect.isEmpty || rect.centerX() != bounds.centerX() || rect.centerY() != bounds.centerY()) return@postDelayed
            var target: AccessibilityNodeInfo? = selected
            while (target != null && !target.isClickable) target = target.parent
            if (target?.performAction(AccessibilityNodeInfo.ACTION_CLICK) == true) return@postDelayed
            val path = Path().apply { moveTo(rect.centerX().toFloat(), rect.centerY().toFloat()) }
            val gesture = GestureDescription.Builder()
                .addStroke(GestureDescription.StrokeDescription(path, 0, 80)).build()
            dispatchGesture(gesture, null, null)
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
