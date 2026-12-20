package dev.jarvis.voicelite

import android.content.Context

internal object VoiceTiming {
    private const val PREF="jarvis_voice"
    val options=listOf(5,10,15,30)
    fun seconds(c:Context)=c.getSharedPreferences(PREF,Context.MODE_PRIVATE).getInt("follow_up",10).takeIf{it in options}?:10
    fun set(c:Context,v:Int){if(v in options)c.getSharedPreferences(PREF,Context.MODE_PRIVATE).edit().putInt("follow_up",v).apply()}
}
