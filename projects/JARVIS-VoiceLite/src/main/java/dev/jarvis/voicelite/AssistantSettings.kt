package dev.jarvis.voicelite

import android.app.Activity
import android.app.role.RoleManager
import android.content.Intent
import android.os.Build
import android.provider.Settings
import android.widget.Toast

/** Source-level integration helper; requires the original Android project. */
object AssistantSettings {
    fun isSelected(activity: Activity): Boolean {
        if (Build.VERSION.SDK_INT >= 29) {
            val manager = activity.getSystemService(RoleManager::class.java)
            if (manager != null && manager.isRoleAvailable(RoleManager.ROLE_ASSISTANT)) {
                return manager.isRoleHeld(RoleManager.ROLE_ASSISTANT)
            }
        }
        val component = Settings.Secure.getString(activity.contentResolver, "assistant")
        return component?.substringBefore('/') == activity.packageName
    }

    fun open(activity: Activity) {
        val actions = listOf("android.settings.VOICE_INPUT_SETTINGS", "android.settings.MANAGE_DEFAULT_APPS_SETTINGS", Settings.ACTION_SETTINGS)
        for (action in actions) {
            try {
                activity.startActivity(Intent(action))
                return
            } catch (_: android.content.ActivityNotFoundException) {
            } catch (_: SecurityException) {
            }
        }
        Toast.makeText(activity, "설정에서 기본 디지털 어시스턴트 앱을 선택해 주세요.", Toast.LENGTH_LONG).show()
    }
}
