package dev.jarvis.voicelite

/** Avoid choosing one app when recognition alternatives disagree on its name. */
internal object AppSpeechAlternatives {
    fun names(commands: List<String>): List<String> = commands.mapNotNull { candidate ->
        val action = JarvisCommandParser.parse(candidate) ?: return@mapNotNull null
        when (action.type) {
            "app" -> "app:${action.query.lowercase().replace(Regex("\\s+"), "")}"
            "youtube", "kakao", "camera", "calculator", "alarms", "settings" -> action.type
            else -> null
        }
    }.distinct()
}
