package dev.jarvis.voicelite

import android.accessibilityservice.AccessibilityService
import android.accessibilityservice.GestureDescription
import android.graphics.Path
import android.graphics.Rect
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityNodeInfo

/** Screen reading + approved tapping inside the existing Jarvis app. */
class JarvisAccessibilityService : AccessibilityService() {
    override fun onAccessibilityEvent(event: AccessibilityEvent?) {}
    override fun onInterrupt() {}
    override fun onServiceConnected() { instance = this }
    override fun onDestroy() { if (instance === this) instance = null; super.onDestroy() }

    fun screenText(): List<String> {
        val root = rootInActiveWindow ?: return emptyList()
        val out = mutableListOf<String>()
        fun walk(node: AccessibilityNodeInfo) {
            node.text?.toString()?.trim()?.takeIf { it.isNotEmpty() }?.let { out += it }
            node.contentDescription?.toString()?.trim()?.takeIf { it.isNotEmpty() && it !in out }?.let { out += it }
            for (i in 0 until node.childCount) node.getChild(i)?.let { walk(it) }
        }
        walk(root)
        return out.distinct().take(60)
    }

    fun tapByText(query: String): Boolean {
        val root = rootInActiveWindow ?: return false
        val matches = root.findAccessibilityNodeInfosByText(query)
        val node = matches.firstOrNull { it.isClickable || it.parent?.isClickable == true }
            ?: matches.firstOrNull() ?: return false
        val bounds = Rect(); node.getBoundsInScreen(bounds)
        if (!bounds.isEmpty) moveCursorTo(bounds.centerX(), bounds.centerY())
        var target: AccessibilityNodeInfo? = node
        while (target != null && !target.isClickable) target = target.parent
        if (target != null && target.performAction(AccessibilityNodeInfo.ACTION_CLICK)) return true
        val rect = Rect(); node.getBoundsInScreen(rect)
        if (rect.isEmpty) return false
        val path = Path().apply { moveTo(rect.centerX().toFloat(), rect.centerY().toFloat()) }
        val gesture = GestureDescription.Builder()
            .addStroke(GestureDescription.StrokeDescription(path, 0, 80)).build()
        return dispatchGesture(gesture, null, null)
    }


    private var cursorView: android.widget.TextView? = null
    private var cursorParams: android.view.WindowManager.LayoutParams? = null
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
                runCatching { wm.addView(view, params) }
                cursorView = view; cursorParams = params
            }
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
            anim.start()
            hudHandler.postDelayed({
                cursorView?.let { runCatching { wm.removeView(it) } }
                cursorView = null; cursorParams = null
            }, 4000)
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
            hudHandler.removeCallbacksAndMessages(null)
            hudHandler.postDelayed({
                hudView?.let { runCatching { wm.removeView(it) } }
                hudView = null
            }, 15000L)
        }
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
        var focused: AccessibilityNodeInfo? = null
        fun walk(node: AccessibilityNodeInfo) {
            if (node.isFocused && node.isEditable) focused = node
            for (i in 0 until node.childCount) node.getChild(i)?.let { walk(it) }
        }
        walk(root)
        val node = focused ?: return false
        val args = android.os.Bundle().apply {
            putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, text)
        }
        return node.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, args)
    }

    companion object {
        @Volatile var instance: JarvisAccessibilityService? = null
    }
}
