package dev.jarvis.voicelite

import android.content.Context
import android.content.Intent
import android.os.Bundle
import android.service.voice.VoiceInteractionSession

/**
 * System-mediated assistant activity launch after explicit default-assistant selection.
 * Does not request screenshots, assist structure, or another app's screen contents.
 */
class JarvisAssistantSession(context: Context) : VoiceInteractionSession(context) {
    override fun onPrepareShow(args: Bundle?, showFlags: Int) {
        super.onPrepareShow(args, showFlags)
        setUiEnabled(false)
    }

    override fun onShow(args: Bundle?, showFlags: Int) {
        super.onShow(args, showFlags)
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
            // The system or OEM can reject the launch. Never bypass its restrictions.
        } finally {
            finish()
        }
    }
}
