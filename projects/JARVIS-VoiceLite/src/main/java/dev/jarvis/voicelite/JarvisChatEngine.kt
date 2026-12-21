package dev.jarvis.voicelite

import android.content.Context
import android.content.Intent

/** Shared command path for the in-app chat and the accessibility chat overlay. */
internal object JarvisChatEngine {
    fun tapTarget(question: String): String? =
        Regex("^(.{1,60}?)\\s*(?:을|를)?\\s*(?:눌러줘|눌러|터치해줘|클릭해줘)$")
            .matchEntire(question)?.groupValues?.get(1)?.trim()
            ?: Regex("^tap (.{1,60})$", RegexOption.IGNORE_CASE)
                .matchEntire(question)?.groupValues?.get(1)?.trim()

    fun answer(context: Context, question: String, launch: (Intent) -> Unit): String {
        val action = JarvisIntentRouter.fromSpeech(question)
        if (action != null) return execute(context, action, launch)
        return when (JarvisBrain.provider(context)) {
            JarvisBrain.Provider.LOCAL -> "아직 이해하지 못했습니다. 다른 표현으로 입력해 주세요."
            JarvisBrain.Provider.NANO -> QwenBrain.answer(context, question)
                ?: "무료 AI 모델이 준비되지 않았습니다. 설정에서 모델을 설치해 주세요."
            JarvisBrain.Provider.CHATGPT -> {
                if (!JarvisBrain.isChatGptSignedIn(context)) "ChatGPT 연결이 필요합니다. 자비스 설정에서 로그인해 주세요."
                else {
                    val decision = JarvisBrain.decideWithChatGpt(context, question)
                    when {
                        decision?.action != null -> execute(context, decision.action, launch)
                        !decision?.reply.isNullOrBlank() -> decision!!.reply!!
                        else -> "ChatGPT 응답에 실패했습니다. 설정의 연결 테스트를 확인해 주세요."
                    }
                }
            }
            JarvisBrain.Provider.GEMINI_APP -> {
                val target = JarvisIntentRouter.intent(context, JarvisIntentRouter.Action("gemini_handoff", question))
                if (target != null) {
                    launch(target)
                    "질문을 복사하고 Gemini를 엽니다. 입력창에 붙여넣어 주세요."
                } else "Gemini 앱을 열 수 없습니다."
            }
        }
    }

    private fun execute(context: Context, action: JarvisIntentRouter.Action, launch: (Intent) -> Unit): String {
        if (action.type == "chat_mode") return "채팅 모드가 열려 있습니다."
        if (action.type == "stop_listening") return "음성 모드는 홈 화면에서 중지할 수 있습니다."
        if (action.type in JarvisIntentRouter.deviceActionTypes)
            return JarvisDeviceActions.execute(context, action) ?: "이 기기에서는 실행할 수 없습니다."
        val target = JarvisIntentRouter.intent(context, action) ?: return "실행할 앱이나 명령을 찾지 못했습니다."
        launch(target)
        return "실행을 요청했습니다."
    }
}
