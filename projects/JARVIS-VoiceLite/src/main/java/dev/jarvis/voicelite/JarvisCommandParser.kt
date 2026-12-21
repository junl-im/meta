package dev.jarvis.voicelite

/**
 * Pure, testable Korean command parser for GomFox Jarvis.
 *
 * Design rules:
 * - Never execute a negated command ("유튜브 열지 마").
 * - Prefer a specific intent (YouTube search) over a generic one (open YouTube).
 * - Return null for anything we do not understand; the caller asks again
 *   instead of guessing. An LLM brain can later sit behind this same
 *   [JarvisIntentRouter.Action] contract.
 */
internal object JarvisCommandParser {

    private val negations = listOf(
        "열지 마", "열지마", "켜지 마", "켜지마", "하지 마", "하지마",
        "실행하지 마", "실행하지마", "틀지 마", "틀지마", "검색하지 마", "검색하지마"
    )

    private val koreanNumbers = mapOf(
        "한" to 1, "하나" to 1, "두" to 2, "둘" to 2, "세" to 3, "셋" to 3,
        "네" to 4, "넷" to 4, "다섯" to 5, "여섯" to 6, "일곱" to 7,
        "여덟" to 8, "아홉" to 9, "열" to 10, "스무" to 20, "서른" to 30
    )

    fun parse(raw: String): JarvisIntentRouter.Action? {
        val value = raw.trim().replace(Regex("\\s+"), " ")
            .replace(Regex("(열어|실행해|켜|띄워) 줘"), "$1줘")
            .trimEnd('.', ',', '?', '!', '。').take(180)
        if (value.isBlank()) return null
        if (negations.any { it in value }) return JarvisIntentRouter.Action("negated")

        val chatPhrase = value.replace(" ", "")
        if (chatPhrase in setOf("채팅모드", "자비스채팅모드", "자비스채팅") ||
            ((chatPhrase.contains("채팅모드") || chatPhrase.contains("자비스채팅")) &&
                Regex("열어|켜|시작|보여|띄워").containsMatchIn(value)))
            return JarvisIntentRouter.Action("chat_mode")

        // Stop / cancel listening.
        if (value in setOf("그만", "중지", "멈춰", "꺼줘", "대기 종료", "듣기 중지") ||
            "음성 대기" in value && ("꺼" in value || "중지" in value || "종료" in value)
        ) return JarvisIntentRouter.Action("stop_listening")

        // Information questions are answered by voice, no app launch.
        when {
            "몇 시" in value || "현재 시간" in value || value == "시간" ->
                return JarvisIntentRouter.Action("time")
            "오늘 날짜" in value || "며칠" in value || "무슨 요일" in value ->
                return JarvisIntentRouter.Action("date")
            "배터리" in value && ("몇" in value || "얼마" in value || "남았" in value || "잔량" in value) ->
                return JarvisIntentRouter.Action("battery")
        }

        // Timer: "5분 타이머", "1시간 30분 뒤에 알려줘", "30초 타이머 맞춰줘"
        if ("타이머" in value || ("뒤에" in value && "알려" in value)) {
            durationSeconds(value)?.let {
                return JarvisIntentRouter.Action("timer", it.toString())
            }
        }

        // Alarm: "내일 아침 7시 알람", "오후 3시 30분 알람 맞춰줘"
        if ("알람" in value && ("맞춰" in value || "설정" in value || "켜" in value || "울리" in value)) {
            alarmTime(value)?.let { (hour, minute) ->
                return JarvisIntentRouter.Action("alarm", "$hour:$minute")
            }
            return JarvisIntentRouter.Action("alarms")
        }

        // Flashlight.
        if (("손전등" in value || "플래시" in value || "후레쉬" in value) &&
            Regex("켜|꺼|끄|온|오프").containsMatchIn(value)) {
            return JarvisIntentRouter.Action(
                if ("꺼" in value || "끄" in value) "flashlight_off" else "flashlight_on"
            )
        }

        // Volume / media.
        when {
            ("음량" in value || "볼륨" in value || "소리" in value) &&
                Regex("올려|높여|키워|줄여|낮춰|작게|크게|꺼|끄|무음").containsMatchIn(value) -> {
                return JarvisIntentRouter.Action(
                    when {
                        "꺼" in value || "끄" in value || "무음" in value -> "volume_mute"
                        "줄" in value || "낮" in value || "작게" in value -> "volume_down"
                        else -> "volume_up"
                    }
                )
            }
            "다음 곡" in value || "다음곡" in value -> return JarvisIntentRouter.Action("media_next")
            "이전 곡" in value || "이전곡" in value -> return JarvisIntentRouter.Action("media_previous")
            "일시정지" in value || "재생" in value && "음악" in value ->
                return JarvisIntentRouter.Action("media_play_pause")
        }

        // YouTube search must win over plain YouTube launch.
        if ("유튜브" in value && "검색" in value && "검색 방법" !in value) {
            val query = value
                .replace("유튜브에서", "").replace("유튜브에", "").replace("유튜브", "")
                .replace("검색해줘", "").replace("검색해", "").replace("검색", "")
                .trim().trim(',', ' ')
            if (query.isNotBlank()) return JarvisIntentRouter.Action("youtube_search", query.take(100))
        }

        // Web search.
        if ("검색" in value && "검색 방법" !in value) {
            val query = value.replace("검색해줘", "").replace("검색해", "")
                .replace("검색", "").trim().trim(',', ' ')
            if (query.isNotBlank()) return JarvisIntentRouter.Action("search", query.take(100))
        }

        // Settings panels.
        when {
            ("와이파이" in value || "wifi" in value.lowercase()) &&
                ("설정" in value || "켜" in value || "열" in value) ->
                return JarvisIntentRouter.Action("wifi_settings")
            "블루투스" in value && ("설정" in value || "켜" in value || "열" in value) ->
                return JarvisIntentRouter.Action("bluetooth_settings")
        }

        // Known app launches.
        val opens = Regex("열어|실행|켜줘|켜줄래|보여줘|띄워줘").containsMatchIn(value)
        when {
            ("유튜브" in value && opens) || value == "유튜브" -> return JarvisIntentRouter.Action("youtube")
            (("카카오톡" in value || "카톡" in value) && opens) || value in setOf("카카오톡", "카톡") -> return JarvisIntentRouter.Action("kakao")
            ("카메라" in value && opens) || value == "카메라" -> return JarvisIntentRouter.Action("camera")
            ("계산기" in value && opens) || value == "계산기" -> return JarvisIntentRouter.Action("calculator")
            (("시계" in value || "알람" in value) && opens) || value == "시계" -> return JarvisIntentRouter.Action("alarms")
            ("설정" in value && opens) || value == "설정" -> return JarvisIntentRouter.Action("settings")
            value in listOf("뮤직","음악","노래") ||
                "뮤직" in value || "음악 틀어" in value || "노래 틀어" in value ->
                return JarvisIntentRouter.Action("media_play_pause")
        }

        // Generic launch: "<앱 이름> 열어줘 / 실행해줘 / 켜줘"
        val launch = Regex("^(.+?)\\s*(열어줘|열어줄래|열어달라|열어|실행해줘|실행해줄래|실행해달라|실행해|실행|켜줘|켜줄래|켜달라|켜|띄워줘|틀어줘)$")
            .matchEntire(value)
        if (launch != null) {
            val app = launch.groupValues[1].trim().trim(',', ' ')
                .replace(Regex("^(?:앱|어플|애플리케이션)\\s+"), "")
                .replace(Regex("\\s+(?:앱|어플)$"), "")
            if (app.length in 1..30) return JarvisIntentRouter.Action("app", app)
        }
        return null
    }

    private fun numberBefore(value: String, unit: String): Int? {
        Regex("(\\d+)\\s*$unit").find(value)?.let { return it.groupValues[1].toIntOrNull() }
        for ((word, number) in koreanNumbers) {
            if (Regex("$word\\s*$unit").containsMatchIn(value)) return number
        }
        return null
    }

    private fun durationSeconds(value: String): Int? {
        val hours = numberBefore(value, "시간") ?: 0
        val minutes = numberBefore(value, "분") ?: 0
        val seconds = numberBefore(value, "초") ?: 0
        val total = hours * 3600 + minutes * 60 + seconds
        return total.takeIf { it in 1..(24 * 3600) }
    }

    private fun alarmTime(value: String): Pair<Int, Int>? {
        val match = Regex("(\\d{1,2})\\s*시(?:\\s*(\\d{1,2})\\s*분)?").find(value) ?: return null
        var hour = match.groupValues[1].toIntOrNull() ?: return null
        val minute = match.groupValues[2].toIntOrNull() ?: 0
        if (hour !in 0..23 || minute !in 0..59) return null
        if (("오후" in value || "저녁" in value || "밤" in value) && hour < 12) hour += 12
        if (("오전" in value || "아침" in value || "새벽" in value) && hour == 12) hour = 0
        return hour to minute
    }
}
