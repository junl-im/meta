package dev.jarvis.voicelite

import android.Manifest
import android.app.KeyguardManager
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageManager
import android.content.pm.ServiceInfo
import android.net.Uri
import android.os.Bundle
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.os.PowerManager
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import android.provider.AlarmClock
import android.provider.MediaStore
import android.provider.Settings
import java.net.URLEncoder
import java.util.Locale

/** Voice-only assistant. Uses the user-selected system VoiceInteractionSession for direct launching; no AccessibilityService. */
class VoiceWakeService : Service() {
    companion object {
        const val STOP = "dev.jarvis.voicelite.STOP"
        private const val WAKE_CHANNEL = "jarvis_lite_wake"
        private const val ACTION_CHANNEL = "jarvis_lite_commands"
        private const val WAKE_ID = 710
        private const val ACTION_ID = 711
        @Volatile var active = false
            private set
        @Volatile var state = "음성 대기 꺼짐"
            private set
        @Volatile var lastHeard = ""
            private set
        @Volatile var speaking = false
            private set
        @Volatile var hudMicLevel = 0f
            private set
        @Volatile var thinking = false
            private set
    }

    private val main = Handler(Looper.getMainLooper())
    private var recognizer: SpeechRecognizer? = null
    private var generation = 0
    private var failures = 0
    private var expectingCommand = false
    private var expectingUntilMs = 0L
    private var stopped = false
    private var tts: TextToSpeech? = null
    private var ttsReady = false
    private var utteranceSerial = 0L
    private var currentUtterance = ""
    private val hudTick = object : Runnable {
        override fun run() {
            if (stopped || !active || !HudPresentation.engaged()) return
            if (HudPresentation.mayRequest(this@VoiceWakeService)) {
                HudPresentation.requested()
                JarvisAssistantService.showHud(this@VoiceWakeService)
            }
            main.postDelayed(this, 240L)
        }
    }
    private fun startHud(durationMs: Long) {
        HudPresentation.begin(durationMs)
        main.removeCallbacks(hudTick)
        main.post(hudTick)
    }
    private fun finishSpeech(id: String?) {
        main.post {
            if (id != currentUtterance || stopped) return@post
            speaking = false
            currentUtterance = ""
            HudPresentation.hold(900L)
        }
    }
    private val next = Runnable { listen() }
    private val off = object : BroadcastReceiver() {
        override fun onReceive(ctx: Context?, intent: Intent?) {
            if(intent?.action==Intent.ACTION_SCREEN_OFF) stopSelf()
        }
    }

    override fun onCreate(){
        super.onCreate()
        val notifications = getSystemService(NotificationManager::class.java)
        notifications.createNotificationChannel(NotificationChannel(WAKE_CHANNEL,
            "JARVIS 음성 대기",NotificationManager.IMPORTANCE_LOW))
        notifications.createNotificationChannel(NotificationChannel(ACTION_CHANNEL,
            "JARVIS 명령 결과",NotificationManager.IMPORTANCE_HIGH))
        registerReceiver(off,IntentFilter(Intent.ACTION_SCREEN_OFF))
        tts=TextToSpeech(this) { result ->
            ttsReady = result==TextToSpeech.SUCCESS
            if(ttsReady) {
                tts?.language=Locale.KOREAN
                tts?.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
                    override fun onStart(utteranceId: String?) = Unit
                    override fun onDone(utteranceId: String?) = finishSpeech(utteranceId)
                    @Deprecated("Deprecated in Java")
                    override fun onError(utteranceId: String?) = finishSpeech(utteranceId)
                    override fun onStop(utteranceId: String?, interrupted: Boolean) = finishSpeech(utteranceId)
                })
            }
        }
    }

    override fun onStartCommand(intent:Intent?, flags:Int, startId:Int):Int{
        if(intent?.action==STOP){stopSelf();return START_NOT_STICKY}
        if(active) return START_NOT_STICKY
        if(checkSelfPermission(Manifest.permission.RECORD_AUDIO)!=PackageManager.PERMISSION_GRANTED
            || !SpeechRecognizer.isOnDeviceRecognitionAvailable(this) || !canListen()){
            state="음성 엔진, 마이크, 잠금 상태 확인 필요"
            stopSelf()
            return START_NOT_STICKY
        }
        try {
            startForeground(WAKE_ID,waitNotification(),ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE)
            active=true; state="자비스 음성 대기 중"; listen()
        } catch(_:Exception){ stopSelf() }
        return START_NOT_STICKY
    }

    private fun canListen():Boolean =
        getSystemService(PowerManager::class.java).isInteractive &&
        !getSystemService(KeyguardManager::class.java).isKeyguardLocked

    private fun waitNotification():Notification{
        val stop=PendingIntent.getService(this,3,
            Intent(this,VoiceWakeService::class.java).setAction(STOP),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        val open=PendingIntent.getActivity(this,2,
            Intent(this,MainActivity::class.java),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        return Notification.Builder(this,WAKE_CHANNEL)
            .setSmallIcon(android.R.drawable.ic_btn_speak_now)
            .setContentTitle("곰같은여우의 자비스 • 호출 대기 중")
            .setContentText("화면이 꺼지면 중지됩니다. 언제든 '중지'를 누르세요.")
            .setContentIntent(open)
            .setOngoing(true)
            .addAction(android.R.drawable.ic_menu_close_clear_cancel,"중지",stop)
            .build()
    }

    private fun release(){
        hudMicLevel=0f
        generation+=1
        val old=recognizer
        recognizer=null
        try{old?.cancel()}catch(_:Exception){}
        try{old?.destroy()}catch(_:Exception){}
    }
    private fun repeatAfter(delay:Long=700L,failed:Boolean=false){
        if(stopped||!active) return
        release()
        failures=if(failed) failures+1 else 0
        if(failures>=5) {state="음성 인식 오류로 중지";stopSelf();return}
        main.removeCallbacks(next)
        main.postDelayed(next,delay)
    }

    private fun listen(){
        if(stopped||!active)return
        if(speaking){ main.postDelayed(next,700L); return }
        if(!canListen()){stopSelf();return}
        release()
        val mine=generation
        val request=Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE,"ko-KR")
            putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE,true)
            putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS,true)
            putExtra(RecognizerIntent.EXTRA_MAX_RESULTS,5)
        }
        try {
            recognizer=SpeechRecognizer.createOnDeviceSpeechRecognizer(this).apply {
                setRecognitionListener(object: RecognitionListener{
                    private var hudWakeSeen = false
                    override fun onResults(bundle:Bundle?){
                        if(mine!=generation)return
                        @Suppress("DEPRECATION")
                        val words=bundle?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION).orEmpty()
                        handle(words)
                    }
                    override fun onError(code:Int){
                        if(mine!=generation)return
                        val silence=code==SpeechRecognizer.ERROR_NO_MATCH ||
                            code==SpeechRecognizer.ERROR_SPEECH_TIMEOUT
                        repeatAfter(if(silence)650L else 1500L,!silence)
                    }
                    override fun onReadyForSpeech(params:Bundle?)=Unit
                    override fun onBeginningOfSpeech()=Unit
                    override fun onRmsChanged(rmsdB:Float) {
                        if(mine==generation) hudMicLevel = ((rmsdB + 2f) / 14f).coerceIn(0f, 1f)
                    }
                    override fun onBufferReceived(buffer:ByteArray?)=Unit
                    override fun onEndOfSpeech() { if(mine==generation) hudMicLevel=0f }
                    override fun onPartialResults(results:Bundle?){
                        if(mine!=generation)return
                        @Suppress("DEPRECATION")
                        val words=results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION).orEmpty()
                        val heard=words.firstOrNull()?.trim().orEmpty()
                        if(heard.isNotEmpty()) lastHeard=heard
                        // Continuous call: "자비스 뭐해줘" in one breath. Act as
                        // soon as a partial result carries wake + command, so
                        // endpointing cannot split it into a bare wake word.
                        val command=extractCommand(words)
                        if (command != null && !hudWakeSeen) {
                            hudWakeSeen = true
                            startHud(7_000L)
                        }
                        if(!command.isNullOrEmpty() && command.length>=2) handle(words)
                    }
                    override fun onEvent(type:Int,params:Bundle?)=Unit
                })
                startListening(request)
            }
        }catch(_:Exception){repeatAfter(1700L,true)}
    }

    private val wake=Regex(
        """^(?:(?:헤이|hey)\s*[,!]?\s*)?(?:자비스|저비스|자비수|자비쓰|jarvis|자비스야)(?:야|아)?[\s,!?:~]*(.*)$""",
        RegexOption.IGNORE_CASE
    )

    private fun extractCommand(words:List<String>):String? =
        words.firstNotNullOfOrNull { wake.matchEntire(it.trim())?.groupValues?.get(1)?.trim() }

    private fun handle(words:List<String>){
        // A bare "자비스" only opens an 8-second command window. Without a
        // deadline, unrelated speech minutes later would run as a command.
        if(expectingCommand && System.currentTimeMillis() > expectingUntilMs) {
            expectingCommand=false
        }
        words.firstOrNull()?.trim()?.takeIf { it.isNotEmpty() }?.let { lastHeard=it }
        val command=if(expectingCommand)
            extractCommand(words)?.takeIf { it.isNotEmpty() } ?: words.firstOrNull()?.trim()
            else extractCommand(words)
        if(command==null) return repeatAfter(320L)
        startHud(if(command.isEmpty()) 7_000L else 2_200L)
        release()
        failures=0
        if(command.isEmpty()){
            expectingCommand=true
            expectingUntilMs=System.currentTimeMillis()+15_000L
            state="명령을 기다리는 중"
            speak("네, 말씀하세요")
            main.postDelayed(next,1800L)
            return
        }
        // Follow-up window: for 30s after a command the user can keep
        // talking without saying the wake word again. Each follow-up
        // command refreshes the window.
        expectingCommand=true
        expectingUntilMs=System.currentTimeMillis()+30_000L
        state="마지막 명령: "+command.take(40)+" · 이어서 말씀하세요"
        val action = JarvisIntentRouter.fromSpeech(command)
        if(action == null) {
            askBrain(command)
            return
        }
        executeAction(command, action)
    }

    /** Local parser failed: ask the selected brain. No API keys are used. */
    private fun askBrain(command:String){
        when(JarvisBrain.provider(this)) {
            JarvisBrain.Provider.LOCAL -> {
                speak("아직 이해하지 못한 명령입니다. 다르게 말씀해 주세요.")
                main.postDelayed(next,2200L)
            }
            JarvisBrain.Provider.GEMINI_APP -> {
                speak("Gemini 앱으로 넘기겠습니다. 붙여넣어 주세요.")
                handOffToGemini(command)
                main.postDelayed(next,2200L)
            }
            JarvisBrain.Provider.CHATGPT -> {
                if(!JarvisBrain.isChatGptSignedIn(this)) {
                    speak("ChatGPT 연결이 필요합니다. 자비스 두뇌 설정에서 로그인하세요.")
                    main.postDelayed(next,2200L)
                    return
                }
                thinking=true
                state="ChatGPT에게 묻는 중"
                speak("잠시만요.")
                Thread {
                    val decision = runCatching { JarvisBrain.decideWithChatGpt(this, command) }.getOrNull()
                    main.post {
                        thinking=false
                        if(stopped || !active) return@post
                        when {
                            decision?.action != null -> executeAction(command, decision.action)
                            !decision?.reply.isNullOrBlank() -> {
                                speak(decision!!.reply!!)
                                main.postDelayed(next,2600L)
                            }
                            else -> {
                                speak("ChatGPT가 답하지 못했습니다. 다르게 말씀해 주세요.")
                                main.postDelayed(next,2200L)
                            }
                        }
                    }
                }.start()
            }
        }
    }

    /** Google has no Gemini subscription sign-in for other apps: copy + open. */
    private fun handOffToGemini(command:String){
        val clipboard = getSystemService(android.content.ClipboardManager::class.java)
        clipboard?.setPrimaryClip(android.content.ClipData.newPlainText("jarvis", command))
        val launch = packageManager.getLaunchIntentForPackage("com.google.android.apps.bard")
            ?: Intent(Intent.ACTION_VIEW, android.net.Uri.parse("https://gemini.google.com/app"))
        launch.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        runCatching { startActivity(launch) }
    }

    private fun executeAction(command:String, action:JarvisIntentRouter.Action){
        when {
            action.type == "stop_listening" -> {
                speak("음성 대기를 종료합니다.")
                main.postDelayed({ stopSelf() }, 1200L)
                return
            }
            action.type in JarvisIntentRouter.deviceActionTypes -> {
                val sentence = JarvisDeviceActions.execute(this, action)
                speak(sentence ?: "이 기기에서는 실행할 수 없습니다.")
            }
            JarvisIntentRouter.intent(this, action) == null ->
                speak("해당 앱을 찾을 수 없습니다.")
            JarvisAssistantService.launch(this, action) ->
                speak(confirmationFor(action))
            else -> {
                speak("직접 실행을 사용하려면 자비스를 기본 디지털 어시스턴트로 선택하세요.")
                JarvisIntentRouter.intent(this, action)?.let { postAction(command, it) }
            }
        }
        main.postDelayed(next,2200L)
    }

    private fun confirmationFor(action: JarvisIntentRouter.Action): String =
        when(action.type) {
            "timer" -> "타이머를 맞췄습니다."
            "alarm" -> "알람을 맞췄습니다."
            "youtube_search" -> "유튜브에서 검색하겠습니다."
            "search" -> "검색하겠습니다."
            "app" -> action.query + " 실행하겠습니다."
            else -> "실행하겠습니다."
        }

    private fun speak(value:String){
        if(!ttsReady) { HudPresentation.hold(1_600L); return }
        utteranceSerial++
        val id = "jarvis-" + utteranceSerial
        currentUtterance = id
        speaking=true
        val result = runCatching { tts?.speak(value, TextToSpeech.QUEUE_FLUSH, null, id) }
            .getOrNull()
        if (result != TextToSpeech.SUCCESS) { finishSpeech(id); return }
        // Progress callbacks track actual TTS completion. A bounded watchdog
        // handles engines that fail to report completion.
        main.postDelayed({
            if (currentUtterance == id) finishSpeech(id)
        }, (value.length * 350L + 5_000L).coerceIn(8_000L, 65_000L))
    }

    private fun postAction(command:String,intent:Intent) {
        // Only fallback when the app is NOT selected as system assistant.
        val target=intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        val available=packageManager.resolveActivity(target,PackageManager.MATCH_DEFAULT_ONLY)!=null
        if(!available){speak("실행할 앱을 찾지 못했습니다");return}
        val click=PendingIntent.getActivity(this,10,target,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        val alert=Notification.Builder(this,ACTION_CHANNEL)
            .setSmallIcon(android.R.drawable.ic_menu_view)
            .setContentTitle("JARVIS · 명령 준비 완료")
            .setContentText(command.take(90)+" — 눌러서 실행")
            .setStyle(Notification.BigTextStyle().bigText("보안상 사용자 확인 후 실행합니다: "+command))
            .setContentIntent(click)
            .setAutoCancel(true)
            .build()
        getSystemService(NotificationManager::class.java).notify(ACTION_ID,alert)
    }

    override fun onBind(intent:Intent?):IBinder?=null
    override fun onDestroy(){
        stopped=true;active=false;thinking=false;speaking=false;hudMicLevel=0f;state="음성 대기 꺼짐"
        main.removeCallbacksAndMessages(null)
        HudPresentation.reset()
        release()
        tts?.stop();tts?.shutdown();tts=null
        try{unregisterReceiver(off)}catch(_:Exception){}
        super.onDestroy()
    }
}
