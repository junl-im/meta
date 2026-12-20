package dev.jarvis.voicelite

internal object MemoryInstructionParser {
    data class Instruction(val kind: String, val category: String = "", val label: String = "")
    fun parse(raw: String): Instruction? {
        val text = raw.trim().replace(Regex("\\s+"), " ").take(120)
        if(Regex("하지 마|하지마|틀지 마|틀지마|기억하지 마|기억하지마").containsMatchIn(text)) return null
        Regex("^(.+?)(?:을|를)\\s+(.+?)(?:이라고|라고)\\s*불러").find(text)?.let {
            return Instruction("alias", it.groupValues[2].trim(), it.groupValues[1].trim())
        }
        val category = when {
            Regex("음악|노래|뮤직").containsMatchIn(text) -> "music"
            Regex("내비|네비|길안내").containsMatchIn(text) -> "navigation"
            "동영상" in text || "비디오" in text -> "video"
            else -> return if("주로 쓰는 앱" in text && "보여" in text) Instruction("list") else null
        }
        if(Regex("기억.*(지워|삭제)|기억.*잊어").containsMatchIn(text)) return Instruction("delete", category)
        if(Regex("기억.*(뭐|알려|보여)|어떤 앱.*기억").containsMatchIn(text)) return Instruction("query", category)
        if("바꿔" in text) return Instruction("change", category)
        val match = Regex("^(?:앞으로 )?(?:음악|노래|뮤직|내비게이션|내비|네비|길안내|동영상|비디오)(?:은|는| 앱은| 앱을)?\\s+(.+?)(?:으로|로)\\s*(?:기억해|틀어줘|실행해|해줘)?[.!?]?$" ).find(text)
        val candidate = match?.groupValues?.getOrNull(1)?.trim()
        if(!candidate.isNullOrBlank()) return Instruction("remember", category, candidate)
        return null
    }
}
