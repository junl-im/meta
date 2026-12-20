package dev.jarvis.voicelite

/** Common Korean requests to describe the currently visible screen. */
internal object ScreenReadCommand {
    fun matches(command: String): Boolean {
        val words = command.replace(" ", "")
        val target = words.contains("화면") || words.contains("스크린")
        return target && listOf("봐", "보라", "보여", "읽", "뭐", "확인", "설명").any { words.contains(it) }
    }
}
