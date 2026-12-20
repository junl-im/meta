package dev.jarvis.voicelite

import org.junit.Assert.*
import org.junit.Test

class MemoryInstructionParserTest {
    @Test fun explicitPreference() {
        assertEquals(MemoryInstructionParser.Instruction("remember", "music", "유튜브 뮤직"),
            MemoryInstructionParser.parse("음악은 유튜브 뮤직으로 기억해"))
        assertEquals(MemoryInstructionParser.Instruction("remember", "navigation", "티맵"),
            MemoryInstructionParser.parse("앞으로 네비는 티맵으로"))
    }
    @Test fun queryAndDelete() {
        assertEquals("query", MemoryInstructionParser.parse("음악 앱 기억 뭐야?")?.kind)
        assertEquals("delete", MemoryInstructionParser.parse("네비 기억 지워줘")?.kind)
        assertNull(MemoryInstructionParser.parse("음악 틀지 마"))
    }
}
