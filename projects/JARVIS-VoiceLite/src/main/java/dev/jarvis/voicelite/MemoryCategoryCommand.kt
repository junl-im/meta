package dev.jarvis.voicelite

/** Only category requests, never a guessed app preference. */
internal object MemoryCategoryCommand {
    fun parse(raw: String): String? {
        val value = raw.trim().replace(Regex("\\s+"), " ")
            .replace(Regex("^(?:내 ?폰(?: ?속|에 있는)? ?)?(?:앱 ?이름으로 ?)?"), "")
            .trimEnd('.', '!', '?')
        if(!Regex("(?:틀어줘|열어줘|실행해|켜줘)$").containsMatchIn(value)) return null
        return when {
            Regex("^(?:네비|내비|내비게이션)(?: 앱)? ?(?:틀어줘|열어줘|실행해|켜줘)$").matches(value) -> "navigation"
            Regex("^(?:음악|노래|뮤직)(?: 앱)? ?(?:틀어줘|열어줘|실행해|켜줘)$").matches(value) -> "music"
            else -> null
        }
    }
}
