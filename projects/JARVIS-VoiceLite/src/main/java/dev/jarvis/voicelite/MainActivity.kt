package dev.jarvis.voicelite

import android.Manifest
import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.speech.SpeechRecognizer
import android.view.Gravity
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView

/** A safe, clearly labelled voice-only test application. */
class MainActivity : Activity() {
    private val main = Handler(Looper.getMainLooper())
    private lateinit var status: TextView
    private val navy = 0xFF071424.toInt()
    private val cyan = 0xFF68E5FB.toInt()
    private fun dp(v: Int) = (resources.displayMetrics.density*v).toInt()
    private fun shape(color: Int) = GradientDrawable().apply {
        setColor(color); cornerRadius = dp(16).toFloat()
    }
    private fun label(value: String, size: Float, color: Int=Color.WHITE, bold: Boolean=false): TextView =
        TextView(this).apply {
            text=value; textSize=size; setTextColor(color); gravity=Gravity.CENTER
            setLineSpacing(dp(3).toFloat(),1.05f)
            if (bold) setTypeface(null,Typeface.BOLD)
        }
    private fun button(value: String, strong: Boolean, click: () -> Unit): Button =
        Button(this).apply {
            text=value; textSize=15f; isAllCaps=false
            setTextColor(if(strong) navy else Color.WHITE)
            background=shape(if(strong) cyan else 0xFF1A3854.toInt())
            setOnClickListener{click()}
        }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor=navy; window.navigationBarColor=navy
        val body=LinearLayout(this).apply{
            orientation=LinearLayout.VERTICAL
            setPadding(dp(22),dp(28),dp(22),dp(30))
            setBackgroundColor(navy)
            gravity=Gravity.CENTER_HORIZONTAL
        }
        body.addView(label("J A R V I S",34f,cyan,true))
        body.addView(label("VOICE LITE  •  권한 최소화 테스트",12f,0xFF9CBACE.toInt()))
        body.addView(OrbitView(this),LinearLayout.LayoutParams(dp(208),dp(208)).apply{topMargin=dp(12)})
        status=label("음성 대기 꺼짐",17f,Color.WHITE,true)
        body.addView(status,LinearLayout.LayoutParams(-1,dp(50)))
        body.addView(label("이 버전에는 화면 읽기·자동 터치 권한이 없습니다.\n명령을 듣고 실행 알림을 표시하는 안전한 테스트판입니다.",
          13f,0xFFACD1E0.toInt()),LinearLayout.LayoutParams(-1,-2).apply{bottomMargin=dp(22)})
        body.addView(button("호출 대기 시작 · 자동 최소화",true){startMic()},
          LinearLayout.LayoutParams(-1,dp(56)).apply{bottomMargin=dp(12)})
        body.addView(button("음성 대기 중지",false){
            startService(Intent(this,VoiceWakeService::class.java).setAction(VoiceWakeService.STOP))
            status.text="중지 요청됨"
        },LinearLayout.LayoutParams(-1,dp(54)))
        body.addView(label(
          "예시: ‘자비스, 유튜브 열어줘’\n‘자비스, 설정 열어줘’\n명령 결과 알림을 눌러 앱 실행",
          14f,0xFFC8F7FF.toInt()).apply{setPadding(0,dp(23),0,dp(18))})
        body.addView(label(
          "완전한 Freedive Control의 대체품이 아닙니다.\nPlay 프로텍트 해제는 필요하지 않습니다.\n화면이 꺼지면 듣기를 종료합니다.",
          12f,0xFF94ABBB.toInt()))
        setContentView(ScrollView(this).apply{isFillViewport=true;addView(body)})
    }
    override fun onResume() {
        super.onResume()
        if(::status.isInitialized) status.text=if(VoiceWakeService.active) VoiceWakeService.state else "음성 대기 꺼짐"
    }

    private fun startMic() {
        if(!SpeechRecognizer.isOnDeviceRecognitionAvailable(this)) {
            status.text="온디바이스 음성 인식을 지원하지 않거나 언어팩이 없습니다";return
        }
        val permissions=mutableListOf<String>()
        if(checkSelfPermission(Manifest.permission.RECORD_AUDIO)!=PackageManager.PERMISSION_GRANTED)
            permissions.add(Manifest.permission.RECORD_AUDIO)
        val flags=getSharedPreferences("permission_review",MODE_PRIVATE)
        if(Build.VERSION.SDK_INT>=33 && !flags.getBoolean("notifications_asked",false) &&
            checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)!=PackageManager.PERMISSION_GRANTED) {
            flags.edit().putBoolean("notifications_asked",true).apply()
            permissions.add(Manifest.permission.POST_NOTIFICATIONS)
        }
        if(permissions.isNotEmpty()) {requestPermissions(permissions.toTypedArray(),101);return}
        try {
            if(!VoiceWakeService.active) startForegroundService(Intent(this,VoiceWakeService::class.java))
            status.text="서비스 시작 확인 중"
            minimize(12)
        } catch(_:Exception) {status.text="서비스 시작 오류"}
    }

    private fun minimize(left:Int) {
        if(isDestroyed||isFinishing) return
        if(VoiceWakeService.active) {
            status.text="자비스 음성 대기 중"
            main.postDelayed({if(!isFinishing)moveTaskToBack(true)},250L)
        } else if(left>0) main.postDelayed({minimize(left-1)},250L)
        else status.text="시작 실패: 마이크 또는 백그라운드 제한 확인"
    }
    override fun onRequestPermissionsResult(code:Int,permissions:Array<out String>,results:IntArray){
        super.onRequestPermissionsResult(code,permissions,results)
        if(code==101) {
            if(checkSelfPermission(Manifest.permission.RECORD_AUDIO)==PackageManager.PERMISSION_GRANTED)
                startMic()
            else status.text="마이크 권한이 필요합니다"
        }
    }
    override fun onDestroy(){
        main.removeCallbacksAndMessages(null);super.onDestroy()
    }
}
