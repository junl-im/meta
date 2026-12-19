package dev.jarvis.voicelite

import android.Manifest
import android.app.Activity
import android.app.role.RoleManager
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.provider.Settings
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
    private lateinit var orb: OrbitView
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
        body.addView(label("곰같은여우의 자비스",27f,cyan,true))
        body.addView(label("J.A.R.V.I.S  V0.8.0  •  음성 코어",12f,0xFF9CBACE.toInt()))
        orb=OrbitView(this)
        body.addView(orb,LinearLayout.LayoutParams(dp(300),dp(300)).apply{topMargin=dp(4)})
        status=label("음성 대기 꺼짐",17f,Color.WHITE,true)
        body.addView(status,LinearLayout.LayoutParams(-1,dp(50)))
        body.addView(label("직접 실행하려면 먼저 시스템 기본 디지털 어시스턴트로 자비스를 선택하세요.\n이 설정은 기존 Gemini·Bixby 호출 역할을 대체할 수 있습니다.",
          13f,0xFFACD1E0.toInt()),LinearLayout.LayoutParams(-1,-2).apply{bottomMargin=dp(16)})
        body.addView(button("① 기본 디지털 어시스턴트로 자비스 지정",true) { requestAssistantRole() },
          LinearLayout.LayoutParams(-1,dp(56)).apply{bottomMargin=dp(11)})
        body.addView(button("② 음성 호출 대기 시작 · 자동 최소화",true){startMic()},
          LinearLayout.LayoutParams(-1,dp(56)).apply{bottomMargin=dp(12)})
        body.addView(button("③ 자비스 두뇌 설정 (무료·ChatGPT·Gemini)",false){
            startActivity(Intent(this,BrainSettingsActivity::class.java))
        },LinearLayout.LayoutParams(-1,dp(52)).apply{bottomMargin=dp(11)})
        body.addView(button("음성 대기 중지",false){
            startService(Intent(this,VoiceWakeService::class.java).setAction(VoiceWakeService.STOP))
            status.text="중지 요청됨"
        },LinearLayout.LayoutParams(-1,dp(54)))
        body.addView(label(
          "예시: ‘자비스, 유튜브에서 고양이 검색해줘’\n‘자비스, 5분 타이머 맞춰줘’ · ‘자비스, 손전등 켜줘’\n‘자비스, 지금 몇 시야?’ · ‘자비스, 배터리 얼마 남았어?’\n설치된 앱은 이름으로 열 수 있어요: ‘자비스, 네이버 열어줘’",
          14f,0xFFC8F7FF.toInt()).apply{setPadding(0,dp(23),0,dp(18))})
        body.addView(label(
          "기본 어시스턴트로 지정하지 않은 경우 알림 확인 방식 유지.\n이 설치용 코어에는 화면 읽기·자동 터치가 없습니다. 전체 제어판은 별도로 개발 중입니다.\nPlay 프로텍트 해제는 필요하지 않습니다.\n화면이 꺼지면 듣기를 종료합니다.",
          12f,0xFF94ABBB.toInt()))
        setContentView(ScrollView(this).apply{isFillViewport=true;addView(body)})
    }
    override fun onResume() {
        super.onResume()
        refreshStatus()
        main.postDelayed(object : Runnable {
            override fun run() {
                if(isDestroyed||isFinishing) return
                refreshStatus()
                main.postDelayed(this, 1200L)
            }
        }, 1200L)
    }
    override fun onPause() {
        main.removeCallbacksAndMessages(null)
        super.onPause()
    }
    private fun refreshStatus() {
        if(!::status.isInitialized) return
        status.text =
            (if (AssistantSettings.isSelected(this)) "기본 어시스턴트: 자비스 ✓" else "기본 어시스턴트: 미설정") +
            " | " + (if(VoiceWakeService.active) VoiceWakeService.state else "음성 대기 꺼짐")
        if(::orb.isInitialized) orb.mode = when {
            VoiceWakeService.speaking -> OrbitView.Mode.SPEAKING
            VoiceWakeService.active -> OrbitView.Mode.LISTENING
            else -> OrbitView.Mode.IDLE
        }
        if(VoiceWakeService.lastHeard.isNotEmpty())
            status.text = status.text.toString() + "\n들은 말: " + VoiceWakeService.lastHeard.take(40)
    }

    private fun requestAssistantRole() {
        if(AssistantSettings.isSelected(this)) {
            status.text = "자비스가 이미 기본 디지털 어시스턴트입니다"
            return
        }
        status.text = "설정에서 기본 디지털 어시스턴트 앱으로 곰같은여우의 자비스를 선택하세요"
        AssistantSettings.open(this)
    }

    @Deprecated("Deprecated in Java")
    override fun onBackPressed() {
        android.app.AlertDialog.Builder(this)
            .setTitle("자비스를 닫을까요?")
            .setMessage(if(VoiceWakeService.active)
                "음성 대기는 계속 켜둘 수 있습니다." else "앱을 종료합니다.")
            .setPositiveButton("닫기") { _, _ -> finish() }
            .setNeutralButton("음성 대기 끄고 닫기") { _, _ ->
                startService(Intent(this,VoiceWakeService::class.java)
                    .setAction(VoiceWakeService.STOP))
                finish()
            }
            .setNegativeButton("취소", null)
            .show()
    }

    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode == 403) {
            status.text = if (AssistantSettings.isSelected(this))
                "기본 디지털 어시스턴트 설정 완료"
                else "기본 어시스턴트를 선택하지 않았습니다. 알림 방식은 계속 사용할 수 있습니다"
        }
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
