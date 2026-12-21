package dev.jarvis.voicelite

import android.Manifest
import android.app.Activity
import android.app.Dialog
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
import android.os.SystemClock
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
    private lateinit var modeButton: ElectricModeButton
    private var modeImageActive: Boolean? = null
    private var exitDialog: Dialog? = null
    private var exitCommitted = false
    private var lastExitDismissedAt = 0L
    private var startupDialog: Dialog? = null
    private var accessPromptShown = false
    private var modelPromptShown = false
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
        window.statusBarColor=0xFF020811.toInt(); window.navigationBarColor=0xFF020811.toInt()
        window.decorView.systemUiVisibility=0
        window.setDecorFitsSystemWindows(false)
        val root=android.widget.FrameLayout(this).apply{setBackgroundColor(0xFF020811.toInt())}
        orb=OrbitView(this)
        root.addView(orb,android.widget.FrameLayout.LayoutParams(-1,-1))
        val top=LinearLayout(this).apply {
            orientation=LinearLayout.VERTICAL; gravity=Gravity.CENTER
            setPadding(dp(18),dp(22),dp(18),dp(14))
            background=GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,
                intArrayOf(0xD9092134.toInt(),0x00020911)).apply{cornerRadius=dp(20).toFloat()}
        }
        top.addView(label("GOMFOX   ◈   AI SYSTEM",9f,0xFF74BFD7.toInt(),true).apply{letterSpacing=.24f})
        top.addView(label("곰같은여우의 자비스",22f,0xFFE3F9FF.toInt(),true).apply{
            letterSpacing=.035f;setPadding(0,dp(5),0,dp(2))
            setShadowLayer(dp(10).toFloat(),0f,0f,cyan)
        })
        val version = runCatching { packageManager.getPackageInfo(packageName, 0).versionName }.getOrNull() ?: "?"
        top.addView(label("J.A.R.V.I.S   /   V$version",11f,0xFF86AFC8.toInt()).apply{letterSpacing=0.17f})
        top.addView(android.view.View(this).apply{setBackgroundColor(0x7746CDEB)},
            LinearLayout.LayoutParams(dp(130),dp(1)).apply{topMargin=dp(10)})
        root.addView(top,android.widget.FrameLayout.LayoutParams(-1,-2,Gravity.TOP))
        val bottom=LinearLayout(this).apply {
            orientation=LinearLayout.VERTICAL;gravity=Gravity.CENTER_HORIZONTAL
            setPadding(dp(28),0,dp(28),dp(18))
        }
        modeButton=ElectricModeButton(this).apply{
            setImageResource(R.drawable.jarvis_mode_start)
            scaleType=android.widget.ImageView.ScaleType.FIT_CENTER
            background=null;setPadding(0,0,0,0)
            contentDescription="자비스 모드 시작"
            setOnClickListener{toggleMode()}
        }
        modeImageActive=false
        bottom.addView(modeButton,LinearLayout.LayoutParams(dp(256),dp(78)).apply{gravity=Gravity.CENTER_HORIZONTAL})
        status=label("음성 대기 꺼짐",12f,0xFFD2EDFB.toInt(),true)
        bottom.addView(status,LinearLayout.LayoutParams(-1,-2).apply{topMargin=dp(7);bottomMargin=dp(10)})
        val gearRow=LinearLayout(this).apply{orientation=LinearLayout.HORIZONTAL;gravity=Gravity.END}
        val chat=HudUi.button(this,"채팅",false){startActivity(Intent(this,JarvisChatActivity::class.java))}.apply{
            textSize=13f;contentDescription="자비스 채팅 모드 열기"
        }
        gearRow.addView(chat,LinearLayout.LayoutParams(dp(68),dp(42)).apply{rightMargin=dp(8)})
        val gear=HudUi.button(this,"⚙",false){startActivity(Intent(this,BrainSettingsActivity::class.java))}.apply{
            textSize=29f;setBackgroundColor(Color.TRANSPARENT);setPadding(0,0,0,0)
            contentDescription="자비스 설정";minHeight=0;minimumHeight=0
        }
        gearRow.addView(gear,LinearLayout.LayoutParams(dp(48),dp(48)))
        bottom.addView(gearRow,LinearLayout.LayoutParams(-1,-2))
        root.addView(bottom,android.widget.FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM))
        setContentView(root)
        root.setOnApplyWindowInsetsListener { view,insets ->
            val b=insets.getInsets(android.view.WindowInsets.Type.systemBars())
            top.setPadding(dp(18),dp(22)+b.top,dp(18),0)
            bottom.setPadding(dp(28),0,dp(28),dp(18)+b.bottom);insets
        }
        root.requestApplyInsets()
        QwenBrain.check(this)
        val prefs=getSharedPreferences("permission_review",MODE_PRIVATE)
        if(!AssistantSettings.isSelected(this) && !prefs.getBoolean("settings_shown",false)) {
            prefs.edit().putBoolean("settings_shown",true).apply()
            startActivity(Intent(this,BrainSettingsActivity::class.java))
        }
    }

    private fun showStartupPrompt() {
        if (exitCommitted || isFinishing || isDestroyed || startupDialog?.isShowing == true || exitDialog?.isShowing == true) return
        if (!accessPromptShown && JarvisAccessibilityService.instance == null) {
            accessPromptShown = true
            startupDialog = HudUi.dialog(this, "화면제어 권한 필요",
                "화면 읽기·제어·터치를 쓰려면 접근성에서 자비스 화면제어를 켜야 합니다.") { box, dialog ->
                box.addView(HudUi.button(this, "접근성 설정 열기", true) {
                    dialog.dismiss()
                    val component = android.content.ComponentName(
                        this@MainActivity, JarvisAccessibilityService::class.java)
                    val detail = Intent("android.settings.ACCESSIBILITY_DETAILS_SETTINGS").apply {
                        putExtra("android.provider.extra.ACCESSIBILITY_SERVICE_COMPONENT_NAME",
                            component.flattenToString())
                    }
                    runCatching { startActivity(detail) }.onFailure {
                        runCatching {
                            startActivity(Intent(
                                android.provider.Settings.ACTION_ACCESSIBILITY_SETTINGS))
                        }
                    }
                }, HudUi.buttonParams(this))
                box.addView(HudUi.button(this, "나중에") { dialog.dismiss() }, HudUi.buttonParams(this))
            }
            startupDialog?.setOnDismissListener {
                startupDialog = null
                main.postDelayed({ showStartupPrompt() }, 500L)
            }
            return
        }
        if (!modelPromptShown && !QwenBrain.available) {
            modelPromptShown = true
            startupDialog = HudUi.dialog(this, "무료 AI 설치",
                "Qwen3-0.6B 무료 AI 모델(약 330MB)이 아직 없습니다. 모바일 데이터로도 받을 수 있고, 설치하면 인터넷 없이 답합니다.") { box, dialog ->
                box.addView(HudUi.button(this, "지금 설치", true) {
                    QwenBrain.download(this@MainActivity); dialog.dismiss()
                }, HudUi.buttonParams(this))
                box.addView(HudUi.button(this, "나중에") { dialog.dismiss() }, HudUi.buttonParams(this))
            }
            startupDialog?.setOnDismissListener { startupDialog = null }
        }
    }
    override fun onStart() { super.onStart(); HudPresentation.screenStarted() }
    override fun onStop() { HudPresentation.screenStopped(); super.onStop() }
    override fun onResume() {
        super.onResume()
        refreshStatus()
        main.postDelayed({ showStartupPrompt() }, 800L)
        main.postDelayed(object : Runnable {
            override fun run() {
                if(isDestroyed||isFinishing) return
                refreshStatus()
                main.postDelayed(this, 500L)
            }
        }, 500L)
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
        if(::modeButton.isInitialized && modeImageActive != VoiceWakeService.active){
            modeImageActive=VoiceWakeService.active
            modeButton.reactorActive=VoiceWakeService.active
            modeButton.setImageResource(if(VoiceWakeService.active)R.drawable.jarvis_mode_stop else R.drawable.jarvis_mode_start)
            modeButton.contentDescription=if(VoiceWakeService.active)"자비스 모드 중지" else "자비스 모드 시작"
        }
        status.text = status.text.toString() + "\n무료 AI: " + QwenBrain.status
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
        if (exitCommitted || exitDialog?.isShowing == true || isFinishing || isDestroyed ||
            SystemClock.uptimeMillis()-lastExitDismissedAt < 650L) return
        exitDialog = HudUi.dialog(this,"자비스 종료",if(VoiceWakeService.active) "음성 대기를 계속 켜둘 수 있어요." else "앱을 닫을까요?") { box, dialog ->
            val row=LinearLayout(this).apply{orientation=LinearLayout.HORIZONTAL;gravity=Gravity.CENTER_VERTICAL}
            if(VoiceWakeService.active) row.addView(HudUi.button(this,"계속",true){
                exitCommitted=true;dialog.dismiss();finishAffinity()
            },LinearLayout.LayoutParams(0,dp(48),1f).apply{marginEnd=dp(6)})
            row.addView(HudUi.button(this,"종료",!VoiceWakeService.active){
                exitCommitted=true
                if(VoiceWakeService.active) startService(Intent(this,VoiceWakeService::class.java).setAction(VoiceWakeService.STOP))
                dialog.dismiss();finishAffinity()
            },LinearLayout.LayoutParams(0,dp(48),1f).apply{marginEnd=dp(6)})
            row.addView(HudUi.button(this,"취소"){dialog.dismiss()},LinearLayout.LayoutParams(0,dp(48),1f))
            box.addView(row,LinearLayout.LayoutParams(-1,-2).apply{topMargin=dp(16)})
        }
        exitDialog?.window?.setLayout((resources.displayMetrics.widthPixels*.84f).toInt().coerceAtMost(dp(400)),-2)
        exitDialog?.setOnDismissListener { exitDialog = null;lastExitDismissedAt=SystemClock.uptimeMillis() }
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
        startupDialog?.dismiss()
        startupDialog = null
        exitDialog?.dismiss()
        exitDialog = null
        main.removeCallbacksAndMessages(null);super.onDestroy()
    }
}
