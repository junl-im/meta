package dev.freedive

fun main() {
    val yes = listOf("자비스", "헤이 자비스", "자비스, 유튜브 열어줘", "Jarvis", "Hey Jarvis", "자비스야 음악 틀어줘")
    val no = listOf("자 바스", "안녕", "오늘 자비스 영화 봤어", "", "자비스타", "자비스라고 부를게")
    yes.forEach { require(JarvisWakeMatcher.matches(listOf(it))) { "Missed: $it" } }
    no.forEach { require(!JarvisWakeMatcher.matches(listOf(it))) { "False positive: $it" } }
    val commands = mapOf(
        "자비스" to "",
        "헤이 자비스" to "",
        "자비스, 유튜브 열어줘" to "유튜브 열어줘",
        "자비스야 음악 틀어줘" to "음악 틀어줘",
        "Hey Jarvis, open YouTube" to "open YouTube",
        "헤이, 자비스! 사진 찾아줘" to "사진 찾아줘"
    )
    commands.forEach { (utterance, expected) ->
        check(JarvisWakeMatcher.commandAfterWake(utterance) == expected) {
            "Bad extraction for $utterance: ${JarvisWakeMatcher.commandAfterWake(utterance)}"
        }
    }
    println("PASS: ${yes.size} positive, ${no.size} negative, ${commands.size} extraction tests")
}
