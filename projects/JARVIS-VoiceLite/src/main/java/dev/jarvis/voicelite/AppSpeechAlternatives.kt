package dev.jarvis.voicelite

/** Avoid choosing one app when recognition alternatives disagree on its name. */
internal object AppSpeechAlternatives {
    fun names(commands: List<String>): List<String> = commands.mapNotNull { candidate ->
        JarvisCommandParser.parse(candidate)?.takeIf { it.type == "app" }?.query
    }.distinct()
}
