package dev.jarvis.voicelite

import org.junit.Assert.assertEquals
import org.junit.Test

class AppSpeechAlternativesTest {
    @Test fun sameAppPhrasedDifferentlyIsOneCandidate() {
        assertEquals(listOf("뮤즈"), AppSpeechAlternatives.names(listOf("앱 뮤즈 열어줘", "뮤즈 앱 열어줘")))
    }

    @Test fun conflictingAppNamesAreVisibleToCaller() {
        assertEquals(listOf("뮤즈", "뉴스"), AppSpeechAlternatives.names(listOf("뮤즈 열어줘", "뉴스 열어줘")))
    }
}
