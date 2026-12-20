package dev.jarvis.voicelite

import org.junit.Assert.*
import org.junit.Test

class MemoryCategoryCommandTest {
    @Test fun navigationVariants() {
        assertEquals("navigation", MemoryCategoryCommand.parse("네비 틀어줘"))
        assertEquals("navigation", MemoryCategoryCommand.parse("내폰속 앱 이름으로 네비 틀어줘"))
        assertEquals("navigation", MemoryCategoryCommand.parse("내비 앱 열어줘"))
    }
    @Test fun musicAndQuestions() {
        assertEquals("music", MemoryCategoryCommand.parse("음악 틀어줘"))
        assertNull(MemoryCategoryCommand.parse("네비가 뭐야?"))
    }
}
