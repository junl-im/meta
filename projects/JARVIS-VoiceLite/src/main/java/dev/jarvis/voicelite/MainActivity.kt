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
    private lateinit var modeButton: Button
    private val navy = 0xFF071424.toInt()
    private val cyan = 0xFF68E5FB.toInt()
    private fun dp(v: Int) = (resources.displayMetrics.density*v).toInt()
    private fun shape(color: Int) = GradientDrawable().apply {
        setColor(color); cornerRadius = dp(14).toFloat()
        setStroke(dp(1), 0xFF2E7FA8.toInt())
    }
    private fun glass(strong: Boolean) = GradientDrawable(
        GradientDrawable.Orientation.LEFT_RIGHT,
        if (strong) intArrayOf(0xFF0E5E7A.toInt(), 0xFF123A6E.toInt())
        else intArrayOf(0xFF0B1E33.toInt(), 0xFF0E2A4A.toInt())
    ).apply {
        cornerRadius = dp(14).toFloat()
        setStroke(dp(1), if (strong) cyan else 0xFF2E7FA8.toInt())
    }
    private fun label(value: String, size: Float, color: Int=Color.WHITE, bold: Boolean=false): TextView =
        TextView(this).apply {
            text=value; textSize=size; setTextColor(color); gravity=Gravity.CENTER
            setLineSpacing(dp(3).toFloat(),1.05f)
            if (bold) setTypeface(null,Typeface.BOLD)
        }
    private fun button(value: String, strong: Boolean, click: () -> Unit): Button =
        Button(this).apply {
            text=value; textSize=13.5f; isAllCaps=false
            setTextColor(if(strong) 0xFFDFF9FF.toInt() else 0xFFBFE9F7.toInt())
            letterSpacing=0.04f
            background=glass(strong)
            setOnClickListener{click()}
        }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor=navy; window.navigationBarColor=navy
        val body=LinearLayout(this).apply{
            orientation=LinearLayout.VERTICAL
            setPadding(dp(16),dp(28),dp(16),dp(56))
            background=GradientDrawable(
                GradientDrawable.Orientation.TOP_BOTTOM,
                intArrayOf(0xFF030914.toInt(),0xFF020812.toInt(),0xFF081A2B.toInt()))
            gravity=Gravity.CENTER_HORIZONTAL
        }
        body.addView(label("곰같은여우의 자비스",20f,cyan,true))
        body.addView(label("J.A.R.V.I.S  V1.4.0",10.5f,0xFF7FA8C4.toInt()))
        body.addView(android.view.View(this),LinearLayout.LayoutParams(-1,dp(12)))
        orb=OrbitView(this)
        body.addView(orb,LinearLayout.LayoutParams(-1,0,1f))
        status=label("음성 대기 꺼짐",13.5f,Color.WHITE,true)
        body.addView(status,LinearLayout.LayoutParams(-1,dp(48)).apply{topMargin=dp(10)})
        body.addView(android.view.View(this),LinearLayout.LayoutParams(-1,dp(12)))
        modeButton=button("자비스 모드 시작",true){ toggleMode() }
        body.addView(modeButton,LinearLayout.LayoutParams(-1,dp(52)))
        val gearRow=LinearLayout(this).apply{
            orientation=LinearLayout.HORIZONTAL; gravity=Gravity.END
        }
        val gear=button("⚙",false){
            startActivity(Intent(this,BrainSettingsActivity::class.java))
        }.apply{
            textSize=30f; alpha=0.88f
            setBackgroundColor(Color.TRANSPARENT)
            setPadding(0, 0, 0, 0)
            contentDescription="자비스 설정"
        }
        gearRow.addView(gear,LinearLayout.LayoutParams(dp(52),dp(52)).apply{topMargin=dp(10)})
        body.addView(gearRow,LinearLayout.LayoutParams(-1,-2))
        setContentView(body)
        // First run: if Jarvis is not the default assistant, open settings first.
        val prefs=getSharedPreferences("permission_review",MODE_PRIVATE)
        if(!AssistantSettings.isSelected(this) && !prefs.getBoolean("settings_shown",false)) {
            prefs.edit().putBoolean("settings_shown",true).apply()
            startActivity(Intent(this,BrainSettingsActivity::class.java))
        }
    }
    override fun onStart() { super.onStart(); HudPresentation.screenStarted() }
    override fun onStop() { HudPresentation.screenStopped(); super.onStop() }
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
            VoiceWakeService.thinking -> OrbitView.Mode.PROCESSING
            VoiceWakeService.active -> OrbitView.Mode.LISTENING
            else -> OrbitView.Mode.IDLE
        }
        if(::modeButton.isInitialized)
            modeButton.text = if(VoiceWakeService.active) "자비스 모드 중지" else "자비스 모드 시작"
        if(VoiceWakeService.lastHeard.isNotEmpty())
            status.text = status.text.toString() + "\n들은 말: " + VoiceWakeService.lastHeard.take(40)
    }

    private fun toggleMode() {
        if(VoiceWakeService.active) {
            startService(Intent(this,VoiceWakeService::class.java)
                .setAction(VoiceWakeService.STOP))
            status.text="자비스 모드 중지됨"
        } else startMic()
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
        val dialog = android.app.Dialog(this)
        val box = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(24), dp(22), dp(24), dp(18))
            background = GradientDrawable(
                GradientDrawable.Orientation.TOP_BOTTOM,
                intArrayOf(0xFF0A1B33.toInt(), 0xFF071424.toInt())
            ).apply {
                cornerRadius = dp(22).toFloat()
                setStroke(dp(1), cyan)
            }
        }
        box.addView(label("자비스를 닫을까요?", 18f, cyan, true))
        box.addView(label(
            if (VoiceWakeService.active) "음성 대기는 계속 켜둘 수 있습니다."
            else "앱을 종료합니다.",
            13f, 0xFFACD1E0.toInt()
        ).apply { setPadding(0, dp(8), 0, dp(16)) })
        box.addView(button("닫기", true) { dialog.dismiss(); finish() },
            LinearLayout.LayoutParams(-1, dp(46)).apply { bottomMargin = dp(8) })
        box.addView(button("음성 대기 끄고 닫기", false) {
            startService(Intent(this, VoiceWakeService::class.java)
                .setAction(VoiceWakeService.STOP))
            dialog.dismiss(); finish()
        }, LinearLayout.LayoutParams(-1, dp(46)).apply { bottomMargin = dp(8) })
        box.addView(button("취소", false) { dialog.dismiss() },
            LinearLayout.LayoutParams(-1, dp(46)))
        dialog.setContentView(box)
        dialog.setCancelable(true)
        dialog.setCanceledOnTouchOutside(true)
        dialog.window?.setBackgroundDrawable(
            android.graphics.drawable.ColorDrawable(Color.TRANSPARENT))
        dialog.window?.setDimAmount(0.65f)
        dialog.window?.addFlags(android.view.WindowManager.LayoutParams.FLAG_DIM_BEHIND)
        dialog.window?.setLayout(
            (resources.displayMetrics.widthPixels * 0.88f).toInt(), -2)
        dialog.window?.setGravity(Gravity.CENTER)
        if (!isFinishing && !isDestroyed) dialog.show()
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
