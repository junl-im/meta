package dev.freedive

import android.Manifest
import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.Gravity
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView

/**
 * Full-screen configuration only. Starting voice is an explicit gesture;
 * after foreground microphone service actually starts, we minimize the task.
 */
class JarvisWakeActivity : Activity() {
    private lateinit var status: TextView
    private val micCode = 901
    private val main = Handler(Looper.getMainLooper())
    private val navy = Color.rgb(8, 17, 32)
    private val panel = Color.rgb(20, 38, 57)
    private val cyan = Color.rgb(103, 232, 249)

    private fun px(dp: Int) = (resources.displayMetrics.density * dp).toInt()

    private fun rounded(fill: Int, radius: Float): GradientDrawable =
        GradientDrawable().apply { setColor(fill); cornerRadius = px(radius.toInt()).toFloat() }

    private fun label(s: String, size: Float, tint: Int = Color.WHITE, bold: Boolean = false) =
        TextView(this).apply {
            text = s
            textSize = size
            setTextColor(tint)
            gravity = Gravity.CENTER
            setLineSpacing(px(2).toFloat(), 1.08f)
            if (bold) setTypeface(null, Typeface.BOLD)
        }

    private fun button(text: String, emphasis: Boolean = false, pressed: () -> Unit) =
        Button(this).apply {
            this.text = text
            textSize = 15f
            isAllCaps = false
            minHeight = px(56)
            setTextColor(if (emphasis) navy else Color.WHITE)
            background = rounded(if (emphasis) cyan else panel, 15f)
            setOnClickListener { pressed() }
        }

    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        window.statusBarColor = navy
        window.navigationBarColor = navy

        val content = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
            setPadding(px(22), px(26), px(22), px(28))
            setBackgroundColor(navy)
        }
        content.addView(label("J A R V I S", 34f, cyan, true))
        content.addView(label("PERSONAL MOBILE ASSISTANT", 11f, 0xFFA4BFD5.toInt()).apply {
            setPadding(0, px(6), 0, 0)
        })
        content.addView(JarvisOrbView(this), LinearLayout.LayoutParams(px(196), px(196)).apply {
            topMargin = px(18)
        })
        status = label("현재 상태 확인 중", 17f, Color.WHITE, true)
        content.addView(status)
        content.addView(label("한 번 켜고 화면을 내려도 호출을 들을 수 있습니다.\n화면이 꺼지면 대기는 중지됩니다.",
            13f, 0xFF9ABACE.toInt()).apply {
            setPadding(0, px(8), 0, px(18))
        })

        val start = button("자비스 호출 대기 시작 · 자동 최소화", true) { startWake() }
        content.addView(start, LinearLayout.LayoutParams(-1, px(56)).apply { bottomMargin = px(10) })
        val stop = button("호출 대기 중지") {
            startService(Intent(this, JarvisWakeService::class.java)
                .setAction(JarvisWakeService.ACTION_STOP))
            status.text = "호출 중지 요청됨"
        }
        content.addView(stop, LinearLayout.LayoutParams(-1, px(54)).apply { bottomMargin = px(16) })

        val config = button("AI 엔진 선택 · 무료 / ChatGPT / Gemini Nano / GGUF") {
            startActivity(Intent(this, JarvisModelsActivity::class.java))
        }
        content.addView(config, LinearLayout.LayoutParams(-1, px(56)).apply { bottomMargin = px(9) })
        content.addView(button("Freedive 접근성 · 화면 조작 설정") {
            startActivity(Intent(this, ControlActivity::class.java))
        }, LinearLayout.LayoutParams(-1, px(55)))
        content.addView(label(
            "마이크 사용 중에는 안드로이드 표시와 알림이 남습니다.\n잠금 우회 · 몰래 녹음 · 자동 결제는 지원하지 않습니다.",
            12f, 0xFF96A9BA.toInt()).apply { setPadding(0, px(20), 0, px(4)) })

        setContentView(ScrollView(this).apply {
            isFillViewport = true
            addView(content)
        })
    }

    override fun onResume() {
        super.onResume()
        status.text = if (JarvisWakeService.active) JarvisWakeService.phase else "대기 꺼짐"
    }

    private fun startWake() {
        if (ControlService.connected == null) {
            status.text = "먼저 Freedive 접근성 서비스를 활성화하세요"
            return
        }
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), micCode)
            return
        }
        try {
            if (!JarvisWakeService.active) startForegroundService(
                Intent(this, JarvisWakeService::class.java))
            status.text = "마이크 시작 확인 중"
            minimizeWhenReady(10)
        } catch (_: Exception) {
            status.text = "Android 마이크 서비스 시작 실패"
        }
    }

    /** Wait until startForeground completed before moving app to the background. */
    private fun minimizeWhenReady(attempts: Int) {
        if (isFinishing || isDestroyed) return
        if (JarvisWakeService.active) {
            status.text = "호출 대기 중 · 백그라운드로 전환"
            main.postDelayed({ if (!isFinishing) moveTaskToBack(true) }, 300L)
        } else if (attempts > 0) {
            main.postDelayed({ minimizeWhenReady(attempts - 1) }, 200L)
        } else {
            status.text = "서비스가 시작되지 않았습니다. 권한과 음성 엔진을 확인하세요"
        }
    }

    override fun onRequestPermissionsResult(code: Int, permissions: Array<out String>, results: IntArray) {
        super.onRequestPermissionsResult(code, permissions, results)
        if (code == micCode) {
            if (results.firstOrNull() == PackageManager.PERMISSION_GRANTED) startWake()
            else status.text = "마이크 권한을 허용해야 음성 호출을 사용할 수 있습니다"
        }
    }

    override fun onDestroy() {
        main.removeCallbacksAndMessages(null)
        super.onDestroy()
    }
}
