package dev.jarvis.voicelite

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class JarvisCommandParserTest {

    private fun parse(command: String) = JarvisCommandParser.parse(command)

    @Test fun youtubeSearchBeatsYoutubeLaunch() {
        val action = parse("유튜브에서 고양이 검색해줘")
        assertEquals("youtube_search", action?.type)
        assertEquals("고양이", action?.query)
    }

    @Test fun negatedCommandNeverExecutes() {
        assertEquals("negated", parse("유튜브 열지 마")?.type)
        assertEquals("negated", parse("자비스 채팅 모드 열지 마")?.type)
    }

    @Test fun opensChatModeOnlyOnRequest() {
        assertEquals("chat_mode", parse("자비스 채팅 모드 열어줘")?.type)
        assertEquals("chat_mode", parse("채팅 모드 시작")?.type)
        assertEquals("chat_mode", parse("채팅모드")?.type)
        assertEquals("chat_mode", parse("자비스 채팅모드")?.type)
        assertNull(parse("채팅 모드가 뭐야"))
    }

    @Test fun timerParsesKoreanAndDigits() {
        assertEquals("300", parse("5분 타이머 맞춰줘")?.query)
        assertEquals("5400", parse("1시간 30분 타이머")?.query)
        assertEquals("180", parse("세 분 타이머 맞춰줘")?.query)
    }

    @Test fun alarmParsesAfternoon() {
        val action = parse("오후 3시 30분 알람 맞춰줘")
        assertEquals("alarm", action?.type)
        assertEquals("15:30", action?.query)
    }

    @Test fun deviceAndInfoCommands() {
        assertEquals("flashlight_on", parse("손전등 켜줘")?.type)
        assertEquals("flashlight_off", parse("손전등 꺼줘")?.type)
        assertEquals("time", parse("지금 몇 시야")?.type)
        assertEquals("battery", parse("배터리 얼마 남았어")?.type)
        assertEquals("volume_down", parse("소리 줄여줘")?.type)
        assertEquals("stop_listening", parse("그만")?.type)
    }

    @Test fun genericAppLaunchByName() {
        val action = parse("네이버 열어줘")
        assertEquals("app", action?.type)
        assertEquals("네이버", action?.query)
        assertEquals("뮤즈", parse("앱 뮤즈 열어줘")?.query)
        assertEquals("뮤즈", parse("뮤즈 앱 열어줘")?.query)
        assertEquals("뮤즈", parse("앱 뮤즈 열어 줘")?.query)
        assertEquals("뮤즈", parse("뮤즈 실행해줄래")?.query)
        assertEquals("뮤즈", parse("뮤즈 앱 띄워줘")?.query)
    }

    @Test fun unknownCommandIsNull() {
        assertNull(parse("오늘 기분이 어때"))
    }

    @Test fun questionsDoNotLaunchAppsOrChangeVolume() {
        assertNull(parse("유튜브는 어떻게 설치해?"))
        assertNull(parse("설정 방법 알려줘"))
        assertNull(parse("소리 왜 안 나와?"))
        assertNull(parse("손전등 어디 있어?"))
    }

    @Test fun explicitCommandsStillWorkWithPunctuation() {
        assertEquals("youtube", parse("유튜브 열어줘.")?.type)
        assertEquals("settings", parse("설정 열어줘")?.type)
        assertEquals("volume_up", parse("볼륨 올려줘")?.type)
    }
}

class JarvisBrainParseTest {
    @org.junit.Test fun parsesAllowedAction() {
        val d = JarvisBrain.parseDecision("""{"action":"youtube_search","query":"고양이","reply":null}""")
        org.junit.Assert.assertEquals("youtube_search", d?.action?.type)
        org.junit.Assert.assertEquals("고양이", d?.action?.query)
    }
    @org.junit.Test fun rejectsDangerousAction() {
        val d = JarvisBrain.parseDecision("""{"action":"send_message","query":"x","reply":"보낼까요?"}""")
        org.junit.Assert.assertNull(d?.action)
        org.junit.Assert.assertEquals("보낼까요?", d?.reply)
    }
    @org.junit.Test fun parsesReplyOnly() {
        val d = JarvisBrain.parseDecision("""{"action":null,"query":"","reply":"서울은 맑습니다."}""")
        org.junit.Assert.assertNull(d?.action)
        org.junit.Assert.assertEquals("서울은 맑습니다.", d?.reply)
    }
}

class AppSelectionTest {
    @org.junit.Test fun exactNameWinsWithoutGuessing() {
        val apps = listOf("a" to "뮤즈", "b" to "뮤즈 플레이어")
        org.junit.Assert.assertEquals("a", JarvisIntentRouter.chooseUniqueApp(apps, "뮤즈")?.first)
        org.junit.Assert.assertNull(JarvisIntentRouter.chooseUniqueApp(apps, "뮤")?.first)
    }
    @org.junit.Test fun fuzzyAppCandidateNeedsUniqueName() {
        org.junit.Assert.assertEquals("뮤즈", JarvisIntentRouter.closestAppLabel(listOf("뮤즈", "카메라"), "무즈"))
        org.junit.Assert.assertNull(JarvisIntentRouter.closestAppLabel(listOf("뮤즈", "루즈"), "누즈"))
        org.junit.Assert.assertNull(JarvisIntentRouter.closestAppLabel(listOf("뮤즈"), "뮤즈"))
    }
}
