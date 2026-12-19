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
import android.provider.AlarmClock
import android.provider.MediaStore
import android.provider.Settings
import java.net.URLEncoder
import java.util.Locale

/** Voice-only assistant. No AccessibilityService, screen capture, or overlay. */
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
    }

    private val main = Handler(Looper.getMainLooper())
    private var recognizer: SpeechRecognizer? = null
    private var generation = 0
    private var failures = 0
    private var expectingCommand = false
    private var stopped = false
    private var tts: TextToSpeech? = null
    private var ttsReady = false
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
            if(ttsReady) tts?.language=Locale.KOREAN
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
            .setContentTitle("JARVIS Voice Lite • 호출 대기 중")
            .setContentText("화면이 꺼지면 중지됩니다. 언제든 '중지'를 누르세요.")
            .setContentIntent(open)
            .setOngoing(true)
            .addAction(android.R.drawable.ic_menu_close_clear_cancel,"중지",stop)
            .build()
    }

    private fun release(){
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
        if(!canListen()){stopSelf();return}
        release()
        val mine=generation
        val request=Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE,"ko-KR")
            putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE,true)
        }
        try {
            recognizer=SpeechRecognizer.createOnDeviceSpeechRecognizer(this).apply {
                setRecognitionListener(object: RecognitionListener{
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
                    override fun onRmsChanged(rmsdB:Float)=Unit
                    override fun onBufferReceived(buffer:ByteArray?)=Unit
                    override fun onEndOfSpeech()=Unit
                    override fun onPartialResults(results:Bundle?)=Unit
                    override fun onEvent(type:Int,params:Bundle?)=Unit
                })
                startListening(request)
            }
        }catch(_:Exception){repeatAfter(1700L,true)}
    }

    private val wake=Regex(
        """^(?:(?:헤이|hey)\s*[,!]?\s*)?(?:자비스|저비스|jarvis)(?:야)?(?=\s|[,!?:~]|$)\s*[,!?:~]?\s*(.*)$""",
        RegexOption.IGNORE_CASE
    )

    private fun handle(words:List<String>){
        val command=if(expectingCommand)words.firstOrNull()?.trim()
            else words.firstNotNullOfOrNull { wake.matchEntire(it.trim())?.groupValues?.get(1)?.trim() }
        if(command==null) return repeatAfter(520L)
        release()
        failures=0
        if(command.isEmpty()){
            expectingCommand=true
            speak("네, 말씀하세요")
            main.postDelayed(next,1800L)
            return
        }
        expectingCommand=false
        val (answer,action)=commandAction(command)
        speak(answer)
        if(action!=null) postAction(command,action)
        main.postDelayed(next,1700L)
    }

    private fun speak(value:String){
        if(ttsReady) runCatching{tts?.speak(value,TextToSpeech.QUEUE_FLUSH,null,"jarvis") }
    }

    private fun commandAction(s:String):Pair<String,Intent?> {
        val q=s.trim()
        if(q.contains("유튜브"))
            return "유튜브 실행 알림을 표시했습니다" to
                Intent(Intent.ACTION_VIEW,Uri.parse("https://www.youtube.com"))
        if(q.contains("카카오톡"))
            return "카카오톡 실행 알림을 표시했습니다" to
                packageManager.getLaunchIntentForPackage("com.kakao.talk")
        if(q.contains("카메라"))
            return "카메라 실행 알림을 표시했습니다" to
                Intent(MediaStore.INTENT_ACTION_STILL_IMAGE_CAMERA)
        if(q.contains("시계") || q.contains("알람"))
            return "시계 실행 알림을 표시했습니다" to Intent(AlarmClock.ACTION_SHOW_ALARMS)
        if(q.contains("설정"))
            return "설정 실행 알림을 표시했습니다" to Intent(Settings.ACTION_SETTINGS)
        if(q.contains("계산기")){
            val apps=listOf("com.sec.android.app.popupcalculator","com.google.android.calculator")
            val app=apps.firstNotNullOfOrNull {packageManager.getLaunchIntentForPackage(it)}
            return (if(app==null)"계산기를 찾지 못했습니다" else "계산기 실행 알림을 표시했습니다") to app
        }
        if(q.contains("검색")){
            val query=q.replace("검색해줘","").replace("검색해","").replace("검색","").trim()
            if(query.isNotEmpty())
                return "검색 실행 알림을 표시했습니다" to Intent(Intent.ACTION_VIEW,
                    Uri.parse("https://www.google.com/search?q="+URLEncoder.encode(query,"UTF-8")))
        }
        return "이 명령은 음성 전용 테스트판에서 아직 지원하지 않습니다" to null
    }

    private fun postAction(command:String,intent:Intent) {
        // Do not launch background activities silently. Require a user tap.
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
        stopped=true;active=false;state="음성 대기 꺼짐"
        main.removeCallbacksAndMessages(null)
        release()
        tts?.stop();tts?.shutdown();tts=null
        try{unregisterReceiver(off)}catch(_:Exception){}
        super.onDestroy()
    }
}
