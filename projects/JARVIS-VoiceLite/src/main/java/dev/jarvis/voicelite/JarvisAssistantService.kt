package dev.jarvis.voicelite

import android.app.role.RoleManager
import android.content.Context
import android.os.Bundle
import android.service.voice.VoiceInteractionService
import android.service.voice.VoiceInteractionSession
import java.lang.ref.WeakReference

/**
 * Only system-selected default assistant can request a VoiceInteractionSession.
 * No AccessibilityService and no background-activity-launch privilege spoofing.
 */
class JarvisAssistantService : VoiceInteractionService() {
    companion object {
        private var connected = WeakReference<JarvisAssistantService>(null)

        fun isSelected(context: Context): Boolean {
            val roles = context.getSystemService(RoleManager::class.java)
            return roles?.isRoleAvailable(RoleManager.ROLE_ASSISTANT) == true &&
                roles.isRoleHeld(RoleManager.ROLE_ASSISTANT)
        }

        internal fun showHud(context: Context): Boolean {
            if (!isSelected(context) || !HudPresentation.shouldShow(context)) return false
            val service = connected.get() ?: return false
            return runCatching {
                service.showSession(Bundle().apply { putBoolean(HudPresentation.REQUEST, true) }, 0)
                true
            }.getOrDefault(false)
        }

        internal fun launch(context: Context, action: JarvisIntentRouter.Action): Boolean {
            if (!isSelected(context)) return false
            val service = connected.get() ?: return false
            if (JarvisIntentRouter.intent(context, action) == null) return false
            return try {
                HudPresentation.launching()
                service.showSession(Bundle().apply {
                    putString("jarvis_action", action.type)
                    putString("jarvis_query", action.query.take(100))
                }, 0)
                true
            } catch (_: SecurityException) { false }
              catch (_: RuntimeException) { false }
        }
    }

    override fun onReady() {
        super.onReady()
        connected = WeakReference(this)
        // Even when system assistant is invoked, we do not request app content.
        setDisabledShowContext(VoiceInteractionSession.SHOW_WITH_ASSIST or VoiceInteractionSession.SHOW_WITH_SCREENSHOT)
    }

    override fun onShutdown() {
        if (connected.get() === this) connected.clear()
        super.onShutdown()
    }

    override fun onDestroy() {
        if (connected.get() === this) connected.clear()
        super.onDestroy()
    }
}
