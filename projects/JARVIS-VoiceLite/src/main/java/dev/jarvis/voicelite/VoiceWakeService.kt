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
import android.os.SystemClock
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
        /** Set by the running service; returns true only if a goal loop was stopped. */
        @Volatile var agentStopHandler: (() -> Boolean)? = null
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
    private data class FindRun(
        val target: String,
        val screen: JarvisAccessibilityService.ScreenIdentity,
        val deadlineMs: Long,
        var scrolls: Int = 0,
        var stalls: Int = 0,
        var previousText: String? = null,
        var beforeTapText: String? = null
    )
    private var findRun: FindRun? = null
    private var pendingAppConfirmation: String? = null
    private var agentRun = 0
    private var agentActive = false
    private val memory by lazy { JarvisMemoryStore(this) }
    private val appSpeechHints by lazy { JarvisIntentRouter.launcherLabels(this) }
    private val voiceVolume by lazy {
        VoiceVolumeController(getSystemService(android.media.AudioManager::class.java))
    }
    private val hudTick = object : Runnable {
        override fun run() {
            if (stopped || !active || !HudPresentation.engaged()) {
                JarvisAccessibilityService.instance?.hideHudOverlay()
                return
            }
            if (!HudPresentation.shouldShow(this@VoiceWakeService)) {
                JarvisAccessibilityService.instance?.hideHudOverlay()
                main.postDelayed(this, 240L)
                return
            }
            if (HudPresentation.mayRequest(this@VoiceWakeService)) {
                HudPresentation.requested()
                if (!JarvisAssistantService.showHud(this@VoiceWakeService)) {
                    JarvisAccessibilityService.instance?.showHudOverlay()
                }
            }
            if (HudPresentation.sessionVisible) JarvisAccessibilityService.instance?.hideHudOverlay()
            // Overlay only as fallback when assistant session HUD is absent.
            if (!HudPresentation.sessionVisible && !JarvisAssistantService.isSelected(this@VoiceWakeService)) {
                JarvisAccessibilityService.instance?.showHudOverlay()
            }
            main.postDelayed(this, 240L)
        }
    }
    private fun startHud(durationMs: Long) {
        HudPresentation.begin(durationMs)
        if (!JarvisAssistantService.isSelected(this) && HudPresentation.shouldShow(this)) {
            JarvisAccessibilityService.instance?.showHudOverlay()
        }
        main.removeCallbacks(hudTick)
        main.post(hudTick)
    }
    private fun finishSpeech(id: String?) {
        main.post {
            if (id != currentUtterance || stopped) return@post
            speaking = false
            if (expectingCommand && active) voiceVolume.waiting() else voiceVolume.restore()
            currentUtterance = ""
            if (findRun != null) main.postDelayed({ findStep() }, 200L)
            else if(!thinking) resumeListening()
        }
    }
    private val next = Runnable { listen() }
    private fun resumeListening(){
        if(stopped||!active||thinking||speaking)return
        if(expectingCommand) {
            val waitMs = VoiceTiming.seconds(this) * 1000L
            expectingUntilMs=SystemClock.elapsedRealtime()+waitMs
            HudPresentation.tail(waitMs)
            voiceVolume.waiting()
        }
        main.removeCallbacks(next)
        main.postDelayed(next,260L)
    }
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
        agentStopHandler = { emergencyStopAgent() }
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
        if(failures>=5) { failures=0; state="자비스 호출 대기 중" }
        main.removeCallbacks(next)
        main.postDelayed(next,delay)
    }

    private fun listen(){
        if(stopped||!active)return
        if(speaking||thinking)return
        if(expectingCommand&&SystemClock.elapsedRealtime()>=expectingUntilMs){
            expectingCommand=false;state="자비스 호출 대기 중";voiceVolume.restore()
        }
        if(!canListen()){ main.removeCallbacks(next); main.postDelayed(next,3000L); return }
        release()
        val mine=generation
        val request=Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE,"ko-KR")
            putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE,true)
            putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS,true)
            putExtra(RecognizerIntent.EXTRA_MAX_RESULTS,5)
            if(android.os.Build.VERSION.SDK_INT >= 33) {
                val preferred = memory.entries().filter { it.confirmed }.map { it.label }.take(12)
                val hints = listOf("자비스", "자비스야", "음악 틀어줘", "내비 열어줘", "타이머 맞춰줘", "손전등 켜줘") +
                    preferred + preferred.map { "앱 $it 열어줘" } + appSpeechHints.take(60)
                putStringArrayListExtra(RecognizerIntent.EXTRA_BIASING_STRINGS, ArrayList(hints.distinct().take(90)))
            }
            putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS,1000L)
            putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_POSSIBLY_COMPLETE_SILENCE_LENGTH_MILLIS,700L)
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
                        repeatAfter(if(silence)320L else 1500L,!silence)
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
                        // Partial recognition animates HUD, but commands run only on final results to avoid truncating speech.
                        val command=extractCommand(words)
                        if (command != null && !hudWakeSeen) {
                            hudWakeSeen = true
                            startHud(7_000L)
                        }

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
        // Follow-up expires 5/10/15/30s after the actual response. Idle wake detection continues.
        if(expectingCommand && SystemClock.elapsedRealtime() >= expectingUntilMs) {
            expectingCommand=false
            pendingAppConfirmation=null
            voiceVolume.restore()
        }
        val wasFollowing = expectingCommand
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
            expectingUntilMs=Long.MAX_VALUE
            state="명령을 기다리는 중"
            speak("네, 말씀하세요")

            return
        }
        // Re-open the configured follow-up only when speech is actually finished.
        expectingCommand=true
        expectingUntilMs=Long.MAX_VALUE
        state="마지막 명령: "+command.take(40)+" · 이어서 말씀하세요"
        val appAlternatives = AppSpeechAlternatives.names(words.mapNotNull { word ->
            wake.matchEntire(word.trim())?.groupValues?.get(1)?.trim()
                ?: word.trim().takeIf { wasFollowing }
        })
        if (appAlternatives.size > 1) {
            speak("앱 이름이 여러 가지로 들렸습니다. 다시 천천히 말씀해 주세요.")
            return
        }
        pendingAppConfirmation?.let { label ->
            pendingAppConfirmation = null
            when (command.trim().trimEnd('.', '!', '?')) {
                "맞아", "맞아요", "응", "네", "그래" -> {
                    executeAction(command, JarvisIntentRouter.Action("app", label)); return
                }
                "아니", "아니야", "아니요" -> {
                    speak("알겠습니다. 앱 이름을 다시 말씀해 주세요."); return
                }
            }
        }
        if (command.contains("찾") && listOf("눌러", "터치해", "클릭해").any { command.contains(it) }) {
            val target = FindAndTapCommand.parse(command)
            val svc = JarvisAccessibilityService.instance
            when {
                target == null -> speak("이 요청은 자동으로 누를 수 없습니다. 일반 항목 이름을 정확히 말씀해 주세요.")
                svc == null -> speak("화면제어가 꺼져 있습니다. 접근성에서 자비스 화면제어를 켜 주세요.")
                else -> {
                    val screen = svc.screenIdentity()
                    if (screen == null || screen.packageName.isBlank()) speak("현재 화면을 확인할 수 없습니다.")
                    else {
                        findRun = FindRun(target, screen, SystemClock.elapsedRealtime() + 12_000L)
                        thinking = true
                        state = "$target 찾는 중 · 알림의 중지 버튼으로 중단 가능"
                        speak("$target 항목을 찾겠습니다. 최대 다섯 번 스크롤합니다.")
                    }
                }
            }
            return
        }
        val memoryInstruction = MemoryInstructionParser.parse(command)
        if(memoryInstruction != null) { handleMemory(memoryInstruction); return }
        val categoryRequest = MemoryCategoryCommand.parse(command)
        if(categoryRequest != null) {
            val category = categoryRequest
            val saved = memory.preferred(category)
            if(saved != null && JarvisIntentRouter.intent(this, JarvisIntentRouter.Action("package", saved.packageName)) != null) {
                executeAction(command, JarvisIntentRouter.Action("package", saved.packageName)); return
            }
            if(category == "music") { executeAction(command, JarvisIntentRouter.Action("media_play_pause")); return }
            speak("기억한 내비 앱이 없습니다. 예를 들어 '네비는 티맵으로 기억해'라고 말해 주세요."); return
        }
        if (ScreenReadCommand.matches(command)) {
            val svc = JarvisAccessibilityService.instance
            if (svc == null) speak("화면제어가 꺼져 있습니다. 설정 접근성에서 자비스 화면제어를 켜 주세요.")
            else {
                val texts = runCatching { svc.screenText() }.getOrNull()
                speak(when {
                    texts == null -> "화면을 읽는 중 오류가 발생했습니다. 화면제어를 다시 켜 주세요."
                    texts.isEmpty() -> "화면에서 읽을 글자를 찾지 못했습니다."
                    else -> "화면에는 " + texts.take(12).joinToString(", ") + " 등이 보입니다."
                })
            }
            return
        }
        Regex("^(.+?)(?:을|를)?\\s*(?:눌러|터치해|클릭해)").find(command)?.let { m ->
            val target = m.groupValues[1].trim()
            val svc = JarvisAccessibilityService.instance
            when {
                svc == null -> speak("화면제어가 꺼져 있습니다. 설정 접근성에서 자비스 화면제어를 켜 주세요.")
                target.isBlank() -> speak("무엇을 누를지 말씀해 주세요.")
                svc.tapByText(target) -> speak(target + " 터치를 요청했습니다.")
                else -> speak(target + " 버튼을 화면에서 찾지 못했습니다.")
            }
            return
        }
        val svc2 = JarvisAccessibilityService.instance
        when {
            command.contains("위로") && (command.contains("스크롤") || command.contains("스와이프") || command.contains("넘겨")) -> {
                speak(if (svc2?.swipe("up") == true) "위로 넘겼습니다." else "화면제어가 꺼져 있습니다."); return }
            command.contains("아래로") && (command.contains("스크롤") || command.contains("스와이프") || command.contains("넘겨")) -> {
                speak(if (svc2?.swipe("down") == true) "아래로 넘겼습니다." else "화면제어가 꺼져 있습니다."); return }
            command == "뒤로" || command.startsWith("뒤로 가") -> {
                speak(if (svc2?.global(android.accessibilityservice.AccessibilityService.GLOBAL_ACTION_BACK) == true) "뒤로 갔습니다." else "화면제어가 꺼져 있습니다."); return }
            command.startsWith("홈으로") || command == "홈" -> {
                speak(if (svc2?.global(android.accessibilityservice.AccessibilityService.GLOBAL_ACTION_HOME) == true) "홈으로 갔습니다." else "화면제어가 꺼져 있습니다."); return }
        }
        Regex("^(.+?)(?:이라고|라고)\\s*(?:입력해|써줘|적어줘)").find(command)?.let { m ->
            val text = m.groupValues[1].trim()
            speak(if (svc2?.typeText(text) == true) "입력했습니다." else "입력할 칸을 찾지 못했습니다. 입력 칸을 먼저 눌러 주세요.")
            return
        }
        val aliased = memory.aliases().entries.firstOrNull { (alias, _) ->
            command.startsWith(alias)
        }?.let { (alias, label) -> label + command.removePrefix(alias) } ?: command
        val action = JarvisIntentRouter.fromSpeech(aliased)
        if(action == null) {
            askBrain(command)
            return
        }
        executeAction(command, action)
    }

    private fun findStep() {
        val run = findRun ?: return
        val svc = JarvisAccessibilityService.instance
        val screen = svc?.screenIdentity()
        val result = when {
            stopped || !active -> return
            SystemClock.elapsedRealtime() >= run.deadlineMs -> "시간이 지나 탐색을 멈췄습니다."
            svc == null || screen != run.screen -> "화면이 바뀌어 탐색을 멈췄습니다."
            else -> {
                val count = svc.exactTargetCount(run.target)
                when {
                    count > 1 -> "같은 이름의 항목이 여러 개라 누르지 않았습니다."
                    count == 1 -> {
                        val before = svc.screenSignature()
                        if (svc.tapByText(run.target) { delivered ->
                                if (findRun !== run || stopped || !active) return@tapByText
                                if (delivered) main.postDelayed({ verifyFindTap(run) }, 650L)
                                else {
                                    findRun = null
                                    thinking = false
                                    speak("대상이 바뀌거나 터치가 취소되어 누르지 않았습니다.")
                                }
                            }) {
                            run.beforeTapText = before
                            return
                        }
                        "대상이 바뀌어 누르지 않았습니다."
                    }
                    run.scrolls >= 5 -> "다섯 번 스크롤했지만 ${run.target} 항목을 찾지 못했습니다."
                    else -> {
                        val snapshot = svc.screenSignature()
                        if (run.previousText == snapshot && run.stalls++ == 0) {
                            main.postDelayed({ findStep() }, 600L)
                            return
                        }
                        if (run.previousText == snapshot) "화면 내용이 더 바뀌지 않아 탐색을 멈췄습니다."
                        else if (!svc.scrollForward()) "더 스크롤할 수 없어 탐색을 멈췄습니다."
                        else {
                            run.previousText = snapshot
                            run.stalls = 0
                            run.scrolls++
                            main.postDelayed({ findStep() }, 600L)
                            return
                        }
                    }
                }
            }
        }
        findRun = null
        thinking = false
        speak(result)
    }

    private fun verifyFindTap(run: FindRun) {
        if (findRun !== run || stopped || !active) return
        val svc = JarvisAccessibilityService.instance
        val screen = svc?.screenIdentity()
        val changed = svc?.screenSignature() != run.beforeTapText
        findRun = null
        thinking = false
        speak(when {
            screen == null -> "터치는 요청했지만 화면 결과를 확인하지 못했습니다."
            screen != run.screen -> "${run.target} 터치 뒤 화면 전환을 확인했습니다."
            changed -> "${run.target} 터치 뒤 화면 내용 변화를 확인했습니다."
            else -> "터치는 요청했지만 화면 변화는 확인하지 못했습니다."
        })
    }

    private fun handleMemory(instruction: MemoryInstructionParser.Instruction) {
        val name = if(instruction.category == "navigation") "내비" else if(instruction.category == "music") "음악" else "동영상"
        when(instruction.kind) {
            "remember" -> {
                val candidates = JarvisIntentRouter.matchingApps(this, instruction.label)
                when(candidates.size) {
                    0 -> speak("${instruction.label} 앱을 찾지 못했습니다.")
                    1 -> { memory.remember(instruction.category, candidates[0].first, candidates[0].second)
                        speak("$name 앱을 ${candidates[0].second}로 기억했습니다.") }
                    else -> speak("같은 이름의 앱이 여러 개입니다. 설정의 기억 관리에서 선택해 주세요.")
                }
            }
            "query" -> speak(memory.preferred(instruction.category)?.let { "$name 앱은 ${it.label}로 기억하고 있습니다." }
                ?: "$name 앱을 아직 기억하지 않았습니다.")
            "delete" -> { memory.forget(instruction.category); speak("$name 앱 기억을 지웠습니다.") }
            "change" -> speak("$name 앱 이름을 말하며 기억해 달라고 해 주세요.")
            "alias" -> {
                val candidates = JarvisIntentRouter.matchingApps(this, instruction.label)
                when(candidates.size) {
                    0 -> speak("${instruction.label} 앱을 찾지 못했습니다.")
                    1 -> { memory.setAlias(instruction.category, candidates[0].second)
                        speak("${candidates[0].second}을(를) ${instruction.category}라고 부르겠습니다.") }
                    else -> speak("같은 이름의 앱이 여러 개입니다.")
                }
            }
            "list" -> speak(memory.entries().filter { it.confirmed }.joinToString(", ") { "${it.category}: ${it.label}" }.ifBlank { "기억한 앱이 없습니다." })
        }
    }

    /** Local parser failed: ask the selected brain. No API keys are used. */
    private fun askBrain(command:String){
        when(JarvisBrain.provider(this)) {
            JarvisBrain.Provider.LOCAL -> {
                speak("아직 이해하지 못한 명령입니다. 다르게 말씀해 주세요.")

            }
            JarvisBrain.Provider.GEMINI_APP -> {
                val action=JarvisIntentRouter.Action("gemini_handoff",command.take(100))
                if(JarvisAssistantService.launch(this,action)){
                    speak("Gemini 앱에 질문을 복사합니다. 붙여넣어 주세요.")
                }else{
                    speak("알림을 눌러 Gemini 앱을 열고 질문을 복사하세요.")
                    val handoff=Intent(this,JarvisAssistantLaunchActivity::class.java).putExtra("jarvis_action","gemini_handoff").putExtra("jarvis_query",command.take(100))
                    postAction(command,handoff)
                }

            }
            JarvisBrain.Provider.NANO -> { speak("잠시만요."); startAgent(command) }
            JarvisBrain.Provider.CHATGPT -> {
                if(!JarvisBrain.isChatGptSignedIn(this)) {
                    speak("ChatGPT 연결이 필요합니다. 자비스 두뇌 설정에서 로그인하세요.")
    
                    return
                }
                speak("잠시만요.")
                startAgent(command)
            }
        }
    }

    private fun startAgent(goal:String){
        val run = ++agentRun
        agentActive = true
        JarvisAccessibilityService.instance?.showAgentStopOverlay { emergencyStopAgent() }
        agentLoop(goal, 0, run)
    }
    private fun finishAgent(){
        agentActive = false
        JarvisAccessibilityService.instance?.hideAgentStopOverlay()
    }
    /** Stop button / volume-down triple press: invalidate the run so any
        in-flight decision or delayed next step is dropped. */
    private fun emergencyStopAgent(): Boolean {
        if (!agentActive) return false
        agentRun++
        finishAgent()
        thinking = false
        state = "목표 진행 중지됨"
        speak("목표 진행을 중지했습니다.")
        return true
    }

    private fun agentLoop(goal:String, step:Int, run:Int, history:List<String> = emptyList(), seen:Set<String> = emptySet(), lastSig:Int? = null, lastActionKey:String? = null){
        if(stopped || !active || !agentActive || run != agentRun) return
        if(step >= 8){ thinking=false; finishAgent(); speak("여기까지 진행했습니다. 계속할지 말씀해 주세요."); return }
        thinking=true; state="목표 진행 중 ${step+1}단계"
        val screen = runCatching { JarvisAccessibilityService.instance?.screenText().orEmpty() }.getOrDefault(emptyList())
        val sig = screen.take(40).joinToString("\n").hashCode()
        val noChange = lastSig != null && sig == lastSig
        Thread {
            val enriched = goal + "\n[목표 진행 ${step+1}단계, 이미 한 행동은 반복하지 말고 다음 행동 하나만 결정. 목표가 끝났으면 reply로 완료를 알려줘.]" +
                (if(history.isEmpty()) "" else "\n[이전 행동 이력]\n" + history.joinToString("\n")) +
                (if(noChange) "\n[주의: 직전 행동 뒤 화면이 바뀌지 않았습니다. 같은 행동(${lastActionKey.orEmpty()})을 다시 하지 말고 다른 방법을 택하거나, 불가능하면 reply로 알려줘.]" else "") +
                if(screen.isEmpty()) "" else "\n[현재 화면]\n" + screen.take(40).joinToString("\n")
            val decision = if (JarvisBrain.provider(this) == JarvisBrain.Provider.NANO)
                runCatching { qwenDecide(enriched) }.getOrNull()
            else runCatching { JarvisBrain.decideWithChatGpt(this, enriched) }.getOrNull()
            main.post {
                if(stopped || !active || !agentActive || run != agentRun){ return@post }
                val act = decision?.action
                val danger = act?.query?.let { q -> listOf("결제","송금","삭제","전송","보내기","구매").any{ q.contains(it) } } == true
                val actionKey = act?.let { it.type + ":" + it.query }
                val seenKey = actionKey?.let { it + "@" + sig }
                when {
                    act != null && danger -> { thinking=false; finishAgent(); speak("위험한 행동이라 여기서 멈췄습니다. 직접 확인해 주세요.") }
                    act != null && seenKey != null && seenKey in seen -> {
                        thinking=false; finishAgent()
                        speak("같은 화면에서 같은 행동을 반복하게 돼서 멈췄습니다. 화면을 확인해 주세요.")
                    }
                    act != null && noChange && actionKey == lastActionKey -> {
                        thinking=false; finishAgent()
                        speak("화면이 바뀌지 않아 같은 행동 재시도를 막고 멈췄습니다. 직접 확인해 주세요.")
                    }
                    act != null && act.type in setOf("tap_text","scroll_up","scroll_down","go_back","go_home","app") -> {
                        executeAction(goal, act)
                        val entry = "${step+1}단계: ${act.type} '${act.query}'"
                        main.postDelayed({ agentLoop(goal, step+1, run, history + entry, seen + listOfNotNull(seenKey), sig, actionKey) }, 2500L)
                    }
                    act != null -> { thinking=false; finishAgent(); executeAction(goal, act) }
                    !decision?.reply.isNullOrBlank() -> { thinking=false; finishAgent(); speak(decision!!.reply!!) }
                    else -> { thinking=false; finishAgent(); speak("두뇌 응답 실패입니다. 설정에서 연결을 확인해 주세요.") }
                }
            }
        }.start()
    }

    private fun qwenDecide(prompt:String): JarvisBrain.Decision? {
        val raw = QwenBrain.answer(this, prompt + "\n반드시 JSON 하나로만 답해: {\"action\":\"tap_text|scroll_down|scroll_up|go_back|go_home|app|null\",\"query\":\"글자\",\"reply\":\"완료시 말\"}") ?: return null
        val json = raw.substringAfter("{").substringBeforeLast("}")
        fun field(k:String) = Regex("\"" + k + "\"\\s*:\\s*\"([^\"]*)\"").find(json)?.groupValues?.get(1)
        val type = field("action")?.takeIf { it != "null" && it.isNotBlank() }
        val reply = field("reply")?.takeIf { it.isNotBlank() && it != "null" }
        return JarvisBrain.Decision(type?.let { JarvisIntentRouter.Action(it, field("query").orEmpty()) }, reply)
    }

    private fun executeAction(command:String, action:JarvisIntentRouter.Action){
        if (action.type == "chat_mode") {
            val screenControl = JarvisAccessibilityService.instance
            if (screenControl == null) speak("채팅 모드를 쓰려면 설정에서 자비스 화면제어를 켜 주세요.")
            else {
                screenControl.showChatOverlay()
                speak("채팅 모드를 열었습니다.")
            }
            return
        }
        if (action.type == "app" && JarvisIntentRouter.intent(this, action) == null) {
            val candidate = JarvisIntentRouter.closestAppLabel(appSpeechHints, action.query)
            if (candidate != null) {
                pendingAppConfirmation = candidate
                speak("${candidate} 앱을 말씀하셨나요? 맞아 또는 아니야라고 답해 주세요.")
            } else speak("해당 앱을 찾을 수 없습니다. 앱 이름을 다시 말씀해 주세요.")
            return
        }
        when {
            action.type == "stop_listening" -> {
                expectingCommand=false
                speak("음성 대기를 종료합니다.")
                main.postDelayed({ stopSelf() }, 1200L)
                return
            }
            action.type in JarvisIntentRouter.deviceActionTypes -> {
                val sentence = runCatching { JarvisDeviceActions.execute(this, action) }.getOrNull()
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
        if(!ttsReady) {
            if (findRun != null) main.post { findStep() }
            else { HudPresentation.tail(900L); resumeListening() }
            return
        }
        utteranceSerial++
        val id = "jarvis-" + utteranceSerial
        currentUtterance = id
        speaking=true
        voiceVolume.speaking()
        if (!JarvisAssistantService.isSelected(this) && HudPresentation.shouldShow(this)) {
            JarvisAccessibilityService.instance?.showHudOverlay()
        }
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
        findRun = null
        pendingAppConfirmation = null
        main.removeCallbacksAndMessages(null)
        HudPresentation.reset()
        agentStopHandler = null
        agentActive = false
        JarvisAccessibilityService.instance?.hideAgentStopOverlay()
        JarvisAccessibilityService.instance?.hideHudOverlay()
        release()
        tts?.stop();tts?.shutdown();tts=null
        voiceVolume.restore()
        try{unregisterReceiver(off)}catch(_:Exception){}
        super.onDestroy()
    }
}
