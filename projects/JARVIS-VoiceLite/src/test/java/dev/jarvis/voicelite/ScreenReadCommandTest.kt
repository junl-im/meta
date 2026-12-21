package dev.jarvis.voicelite

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class ScreenReadCommandTest {
    @Test fun reportedCrashPhraseUsesLocalScreenReader() {
        assertTrue(ScreenReadCommand.matches("폰 화면 봐"))
        assertTrue(ScreenReadCommand.matches("폰 화면 보라고"))
        assertTrue(ScreenReadCommand.matches("현재 화면 읽어줘"))
        assertTrue(ScreenReadCommand.matches("앱 안 화면 읽어줘"))
        assertTrue(ScreenReadCommand.matches("스크린에 뭐가 보여?"))
        assertFalse(JarvisCommandParser.parse("폰 화면 봐")?.type == "search")
    }

    @Test fun unrelatedRequestsStayInTheirOwnRoutes() {
        assertFalse(ScreenReadCommand.matches("화면 꺼줘"))
        assertFalse(ScreenReadCommand.matches("뮤즈 앱 열어줘"))
    }
}
