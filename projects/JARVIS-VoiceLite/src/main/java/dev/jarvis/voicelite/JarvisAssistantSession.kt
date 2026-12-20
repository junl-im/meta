package dev.jarvis.voicelite

import android.content.Context
import android.content.Intent
import android.graphics.Color
import android.graphics.drawable.ColorDrawable
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.service.voice.VoiceInteractionSession
import android.view.Gravity
import android.view.View
import android.view.WindowManager
import android.widget.FrameLayout

/**
 * The official selected-assistant window, not a SYSTEM_ALERT_WINDOW overlay.
 * The HUD is transient, transparent, display-only and asks for no app content.
 * The existing fixed-action assistant launch pathway is preserved.
 */
class JarvisAssistantSession(context: Context) : VoiceInteractionSession(context) {
    private val main = Handler(Looper.getMainLooper())
    private var hudShowing = false
    private var programmaticHide = false
    private var orb: OrbitView? = null
    private var root: FrameLayout? = null
    private val dp: (Int) -> Int = { (context.resources.displayMetrics.density * it).toInt() }
    private val monitor = object : Runnable {
        override fun run() {
            if (!hudShowing) return
            if (!HudPresentation.shouldShow(context)) {
                hideHud()
                return
            }
            main.postDelayed(this, 200L)
        }
    }

    init { setTheme(R.style.JarvisHudSessionTheme) }

    override fun onPrepareShow(args: Bundle?, showFlags: Int) {
        super.onPrepareShow(args, showFlags)
        val hud = args?.getBoolean(HudPresentation.REQUEST) == true
        if (!hud && hudShowing) {
            programmaticHide = true
            hudShowing = false
            main.removeCallbacks(monitor)
            HudPresentation.hidden(false)
            orb?.animate()?.cancel()
        }
        setUiEnabled(hud)
    }

    override fun onCreateContentView(): View {
        val container = FrameLayout(context).apply {
            setBackgroundColor(Color.TRANSPARENT)
            isClickable = false
            isFocusable = false
            importantForAccessibility = View.IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS
        }
        val reactor = OrbitView(context, transparentHud = true)
        root = container
        orb = reactor
        val layout = FrameLayout.LayoutParams(dp(232), dp(232), Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL)
        layout.bottomMargin = dp(82)
        container.addView(reactor, layout)
        container.addOnLayoutChangeListener { _, l, t, r, b, ol, ot, orr, ob ->
            if (r-l == orr-ol && b-t == ob-ot) return@addOnLayoutChangeListener
            val size = minOf(dp(248), ((r-l)*0.62f).toInt(), ((b-t)*0.48f).toInt()).coerceAtLeast(dp(96))
            val lp = reactor.layoutParams as FrameLayout.LayoutParams
            if (lp.width != size || lp.height != size) {
                lp.width = size; lp.height = size; reactor.layoutParams = lp
            }
        }
        return container
    }

    override fun onComputeInsets(outInsets: Insets) {
        super.onComputeInsets(outInsets)
        // No touchable region; leave the app beneath available for interaction.
        outInsets.touchableInsets = Insets.TOUCHABLE_INSETS_REGION
        outInsets.touchableRegion.setEmpty()
    }

    override fun onShow(args: Bundle?, showFlags: Int) {
        super.onShow(args, showFlags)
        if (args?.getBoolean(HudPresentation.REQUEST) == true) {
            if (!HudPresentation.shouldShow(context)) { programmaticHide = true; hide(); return }
            val win = window.window
            win?.setBackgroundDrawable(ColorDrawable(Color.TRANSPARENT))
            win?.clearFlags(WindowManager.LayoutParams.FLAG_DIM_BEHIND)
            win?.setDimAmount(0f)
            win?.addFlags(WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL or
                WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE or WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE)
            root?.setBackgroundColor(Color.TRANSPARENT)
            programmaticHide = false
            hudShowing = true
            HudPresentation.shown()
            orb?.apply {
                animate().cancel(); alpha = 0f; scaleX = 0.88f; scaleY = 0.88f
                animate().alpha(1f).scaleX(1f).scaleY(1f).setDuration(220L).start()
            }
            main.removeCallbacks(monitor)
            main.post(monitor)
            return
        }
        winReset()
        val type = args?.getString("jarvis_action") ?: return finish()
        val query = args.getString("jarvis_query").orEmpty()
        val action = JarvisIntentRouter.Action(type, query)
        if (JarvisIntentRouter.intent(context, action) == null) return finish()
        try {
            startAssistantActivity(Intent(context, JarvisAssistantLaunchActivity::class.java).apply {
                putExtra("jarvis_action", action.type)
                putExtra("jarvis_query", action.query.take(100))
            })
        } catch (_: RuntimeException) {
            // Respect system/OEM launch restrictions.
        } finally { finish() }
    }

    private fun winReset() {
        // Do not retain display-only window flags during the original launch flow.
        runCatching { window.window?.clearFlags(WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE or
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL) }
    }

    private fun hideHud() {
        if (!hudShowing) return
        programmaticHide = true
        hudShowing = false
        main.removeCallbacks(monitor)
        HudPresentation.hidden(false)
        orb?.animate()?.cancel()
        // Fade only while unlocked and interactive; visibility is already
        // transient, and hide must not be delayed over another system surface.
        hide()
    }

    override fun onHide() {
        val wasHud = hudShowing
        hudShowing = false
        main.removeCallbacks(monitor)
        orb?.animate()?.cancel()
        if (wasHud) HudPresentation.hidden(!programmaticHide)
        programmaticHide = false
        super.onHide()
    }

    override fun onDestroy() {
        main.removeCallbacksAndMessages(null)
        if (hudShowing) HudPresentation.hidden(false)
        hudShowing = false
        orb?.animate()?.cancel()
        super.onDestroy()
    }
}
