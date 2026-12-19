package dev.freedive

/**
 * Text-level wake phrase parsing, not a trained acoustic wake-word model.
 * Accepts either "자비스" or a combined request such as
 * "자비스, 유튜브 열어줘".
 */
internal object JarvisWakeMatcher {
    private val pattern = Regex(
        """^\s*(?:(?:헤이|hey)\s*[,!?]?\s*)?(?:자비스|저비스|jarvis)(?:야)?(?=\s|[,!?:~]|$)\s*[,!?:~]?\s*(.*)$""",
        RegexOption.IGNORE_CASE
    )

    /** Null if the phrase lacks an initial wake word; empty for wake-only. */
    fun commandAfterWake(phrase: String): String? =
        pattern.matchEntire(phrase.trim())?.groupValues?.get(1)?.trim()

    fun matches(alternatives: List<String>): Boolean =
        alternatives.any { commandAfterWake(it) != null }
}
