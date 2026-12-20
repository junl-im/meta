package dev.jarvis.voicelite

/** A deliberate request to locate one visible label, scrolling if needed. */
internal object FindAndTapCommand {
    private val pattern = Regex("^(.{1,60}?)\\s*(?:찾아서|찾아|찾을\\s*때까지)(?:\\s*스크롤해서)?\\s*(?:눌러|터치해|클릭해)(?:줘|주세요|라)?[.!?]?$" )
    private val blocked = Regex("결제|구매|송금|이체|삭제|지워|로그인|비밀번호|인증|동의|전송|보내기|제출|구독|승인|허용")
    private val ambiguous = setOf("확인", "계속", "다음", "완료", "예", "네")

    fun parse(command: String): String? {
        if (command.contains("하지 마") || command.contains("하지마")) return null
        val target = pattern.matchEntire(command.trim())?.groupValues?.get(1)
            ?.trim()?.removeSuffix("을")?.removeSuffix("를")?.trim().orEmpty()
        return target.takeIf { it.length in 2..60 && !blocked.containsMatchIn(it) && it !in ambiguous }
    }
}
