package dev.freedive

/** Transcript matcher only: not a trained acoustic keyword spotter. */
internal object JarvisWakeMatcher {
    private val prefixes = listOf("자비스", "헤이자비스", "저비스", "jarvis", "heyjarvis")
    fun matches(alternatives: List<String>): Boolean = alternatives.any { phrase ->
        val normalized = phrase.lowercase().replace(Regex("[^\\p{L}\\p{N}]"), "")
        prefixes.any { normalized.startsWith(it) }
    }
}
