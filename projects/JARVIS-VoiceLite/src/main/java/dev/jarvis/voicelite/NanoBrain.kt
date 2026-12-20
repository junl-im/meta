package dev.jarvis.voicelite

import com.google.mlkit.genai.common.DownloadStatus
import com.google.mlkit.genai.common.FeatureStatus
import com.google.mlkit.genai.prompt.*
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.collect

/** Actual on-device Gemini Nano, optional user-requested download.
 * No cloud request/fallback, no downloaded model bundled in the APK. */
internal object NanoBrain {
    private val scope=CoroutineScope(SupervisorJob()+Dispatchers.IO)
    private val client by lazy { Generation.getClient() }
    @Volatile var status="기기 지원 여부 확인 전"
        private set
    @Volatile var available=false
        private set
    @Volatile var busy=false
        private set
    @Volatile var downloadPossible=false
        private set
    @Volatile var lastError=""
        private set

    private suspend fun checkInternal():Int {
        val code=client.checkStatus()
        available=code==FeatureStatus.AVAILABLE
        downloadPossible=code==FeatureStatus.DOWNLOADABLE
        status=when(code){
            FeatureStatus.AVAILABLE -> "모델 준비 완료 · 오프라인"
            FeatureStatus.DOWNLOADABLE -> "모델 다운로드 필요 (와이파이에서만 다운로드됨)"
            FeatureStatus.DOWNLOADING -> "모델 다운로드 중 (와이파이 연결 시 진행)"
            else -> "이 기기에서 현재 사용할 수 없음"
        }
        return code
    }
    @Synchronized fun check(){
        if(busy)return
        busy=true;status="모델 상태 확인 중…"
        scope.launch{try{withTimeout(20000){checkInternal()}}catch(_:Exception){status="AICore 상태 확인 실패";available=false;downloadPossible=false}finally{busy=false}}
    }
    @Synchronized fun download(){
        if(busy)return
        busy=true;status="모델 다운로드 확인 중…"
        scope.launch{
            try{
                val code = checkInternal()
                if(code==FeatureStatus.DOWNLOADABLE || code==FeatureStatus.DOWNLOADING){
                    client.download().collect { update ->
                        when(update){
                            is DownloadStatus.DownloadStarted -> status="다운로드 시작 (와이파이 필요)"
                            is DownloadStatus.DownloadProgress -> status="다운로드 중 · "+(update.totalBytesDownloaded/1048576)+" MB"
                            DownloadStatus.DownloadCompleted -> status="다운로드 완료"
                            is DownloadStatus.DownloadFailed -> status="다운로드 실패 · 다시 확인하세요"
                        }
                    }
                    checkInternal()
                }
            }catch(_:Exception){status="모델 다운로드 실패"}finally{busy=false}
        }
    }
    /** Simple text reply only; local command parser still executes device commands. */
    @Synchronized private fun claim():Boolean {if(busy)return false;busy=true;return true}
    fun answer(question:String):String? {
        if(!claim()){lastError="무료 AI 준비 또는 다운로드 중";return null}
        lastError=""
        return try {
            runBlocking(Dispatchers.IO) {
                withTimeout(30000) {
                    if(checkInternal()!=FeatureStatus.AVAILABLE) {lastError="무료 AI 모델이 준비되지 않았습니다";return@withTimeout null}
                    val answer=client.generateContent("당신은 곰같은여우의 자비스입니다. 질문에 한국어로 짧고 정확하게 대답하세요. 모르는 것은 모른다고 말하세요. 기기 동작을 실행한다고 주장하지 마세요. 질문: "+question.take(300)).candidates.firstOrNull()?.text
                    answer?.trim()?.take(220)?.takeIf{it.isNotBlank()}.also{if(it==null)lastError="무료 AI 응답 없음"}
                }
            }
        }catch(_:Exception){lastError="무료 AI 실행 실패 · 자비스 화면에서 연결 테스트를 해주세요. 백그라운드 제한 가능";null}
        finally{busy=false}
    }
}
