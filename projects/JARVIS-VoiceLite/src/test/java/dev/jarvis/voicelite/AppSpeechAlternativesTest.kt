package dev.jarvis.voicelite

import org.junit.Assert.assertEquals
import org.junit.Test

class AppSpeechAlternativesTest {
    @Test fun sameAppPhrasedDifferentlyIsOneCandidate() {
        assertEquals(listOf("app:뮤즈"), AppSpeechAlternatives.names(listOf("앱 뮤즈 열어줘", "뮤즈 앱 열어줘")))
    }

    @Test fun conflictingAppNamesAreVisibleToCaller() {
        assertEquals(listOf("app:뮤즈", "app:뉴스"), AppSpeechAlternatives.names(listOf("뮤즈 열어줘", "뉴스 열어줘")))
    }

    @Test fun knownAndGenericAppConflictIsVisible() {
        assertEquals(listOf("youtube", "app:뮤즈"), AppSpeechAlternatives.names(listOf("유튜브 열어줘", "뮤즈 열어줘")))
    }

    @Test fun knownAppAliasesAgree() {
        assertEquals(listOf("kakao"), AppSpeechAlternatives.names(listOf("카톡 열어줘", "카카오톡 열어줘")))
    }
}
