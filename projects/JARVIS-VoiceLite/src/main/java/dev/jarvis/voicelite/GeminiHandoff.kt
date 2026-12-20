package dev.jarvis.voicelite
import android.content.Context
import android.content.Intent
import android.content.ClipboardManager
import android.content.ClipData
import android.net.Uri

/** Consumer Gemini app/web handoff, not a cloud subscription API. */
internal object GeminiHandoff {
    fun installed(c:Context)=c.packageManager.getLaunchIntentForPackage("com.google.android.apps.bard")!=null
    fun intent(c:Context):Intent=c.packageManager.getLaunchIntentForPackage("com.google.android.apps.bard")
        ?:Intent(Intent.ACTION_VIEW,Uri.parse("https://gemini.google.com/app"))
    fun open(c:Context,query:String=""):Boolean=runCatching{
        if(query.isNotBlank()) c.getSystemService(ClipboardManager::class.java).setPrimaryClip(ClipData.newPlainText("자비스 질문",query))
        c.startActivity(intent(c).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));true
    }.getOrDefault(false)
}
