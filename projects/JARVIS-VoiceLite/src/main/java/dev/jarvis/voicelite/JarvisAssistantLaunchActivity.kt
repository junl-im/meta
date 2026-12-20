package dev.jarvis.voicelite

import android.app.Activity
import android.app.KeyguardManager
import android.content.Intent
import android.os.Bundle
import android.widget.Toast

/** System-created visible assistant activity: immediately routes a fixed safe action. */
class JarvisAssistantLaunchActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        try {
            if (getSystemService(KeyguardManager::class.java).isKeyguardLocked) return
            val kind = intent.getStringExtra("jarvis_action") ?: return
            val query = intent.getStringExtra("jarvis_query").orEmpty().take(100)
            if(kind=="gemini_handoff"){
                if(!GeminiHandoff.open(this,query))Toast.makeText(this,"Gemini를 열 수 없습니다",Toast.LENGTH_LONG).show()
                return
            }
            val target = JarvisIntentRouter.intent(this, JarvisIntentRouter.Action(kind, query))
                ?: return
            startActivity(target)
            if(kind == "package") {
                JarvisMemoryStore(this).use { store ->
                    store.entries().filter { it.packageName == query && it.confirmed }
                        .forEach { store.recordLaunch(it.category, it.packageName, it.label) }
                }
            }
        } catch (_: RuntimeException) {
            Toast.makeText(this, "기기에서 직접 실행이 제한되었습니다", Toast.LENGTH_LONG).show()
        } finally {
            finish()
        }
    }
}
