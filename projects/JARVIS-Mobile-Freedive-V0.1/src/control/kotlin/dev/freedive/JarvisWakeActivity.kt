package dev.freedive

import android.Manifest
import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Color
import android.graphics.Typeface
import android.os.Bundle
import android.view.Gravity
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView

/** Explicit user-initiated microphone activation. */
class JarvisWakeActivity : Activity() {
    private lateinit var status: TextView
    private val micCode = 901

    override fun onCreate(state: Bundle?) {
        super.onCreate(state)
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            setPadding(40, 48, 40, 48)
            setBackgroundColor(Color.rgb(9, 17, 33))
        }
        fun label(s: String, size: Float, bold: Boolean = false) = TextView(this).apply {
            text = s; textSize = size; setTextColor(Color.WHITE); gravity = Gravity.CENTER
            if (bold) setTypeface(null, Typeface.BOLD)
            setPadding(0, 12, 0, 12)
        }
        root.addView(label("J A R V I S", 34f, true))
        root.addView(label("Freedive 기반 한국어 음성 호출", 16f))
        root.addView(Button(this).apply {
            text = "AI 엔진 설정 · 무료 / ChatGPT / Gemini Nano / GGUF"
            setOnClickListener {
                startActivity(Intent(this@JarvisWakeActivity, JarvisModelsActivity::class.java))
            }
        })
        status = label("대기 꺼짐", 15f)
        root.addView(status)
        root.addView(Button(this).apply {
            text = "자비스 호출 대기 시작"
            setOnClickListener {
                if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED)
                    requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), micCode)
                else startWake()
            }
        })
        root.addView(Button(this).apply {
            text = "대기 중지"
            setOnClickListener {
                startService(Intent(this@JarvisWakeActivity, JarvisWakeService::class.java)
                    .setAction(JarvisWakeService.ACTION_STOP))
                status.text = "대기 중지 요청됨"
            }
        })
        root.addView(label("화면이 꺼지면 대기는 중지됩니다.", 13f))
        setContentView(root)
    }

    override fun onResume() {
        super.onResume()
        status.text = if (JarvisWakeService.active) "호출 대기 중" else "호출 대기 꺼짐"
    }

    private fun startWake() {
        try {
            startForegroundService(Intent(this, JarvisWakeService::class.java))
            status.text = "호출 대기 시작 요청됨"
        } catch (_: Exception) {
            status.text = "권한 또는 Android 서비스 오류"
        }
    }

    override fun onRequestPermissionsResult(code: Int, permissions: Array<out String>, results: IntArray) {
        super.onRequestPermissionsResult(code, permissions, results)
        if (code == micCode) {
            if (results.firstOrNull() == PackageManager.PERMISSION_GRANTED) startWake()
            else status.text = "마이크 권한이 필요합니다"
        }
    }
}
