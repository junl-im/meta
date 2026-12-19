package dev.freedive

fun main() {
    val yes = listOf("자비스", "헤이 자비스", "자비스, 유튜브 열어줘", "Jarvis", "Hey Jarvis")
    val no = listOf("자 바스", "안녕", "오늘 자비스 영화 봤어", "")
    yes.forEach { require(JarvisWakeMatcher.matches(listOf(it))) { "Missed: $it" } }
    no.forEach { require(!JarvisWakeMatcher.matches(listOf(it))) { "False positive: $it" } }
    println("PASS: 5 positive / 4 negative cases")
}
