package dev.jarvis.voicelite

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.BlendMode
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RadialGradient
import android.graphics.Rect
import android.graphics.RectF
import android.graphics.Shader
import android.os.SystemClock
import android.view.View
import kotlin.math.cos
import kotlin.math.sin

/**
 * Reactor HUD: the selected 16-frame cyberpunk artwork is the core, not a
 * decorative placeholder. Interpolated frames and independent emissive layers
 * respond to the actual voice-engine state. No audio capture is made here.
 */
class OrbitView(context: Context) : View(context) {
    enum class Mode { IDLE, LISTENING, PROCESSING, SPEAKING }

    var mode: Mode = Mode.IDLE
        set(value) { if (field != value) { field = value; invalidate() } }

    private val imagePaint = Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG).apply {
        blendMode = BlendMode.SCREEN
    }
    private val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val src = Rect()
    private val dest = RectF()
    private val arcBounds = RectF()
    private val atlas: Bitmap? = runCatching {
        context.assets.open("hud/reactor_atlas.webp").use { stream ->
            BitmapFactory.decodeStream(stream, null, BitmapFactory.Options().apply { inScaled = false })
        }
    }.getOrNull()
    private var glow: RadialGradient? = null
    private var coreGlow: RadialGradient? = null
    private var phase = 0f
    private var orbit = 0f
    private var energy = 0.52f
    private var amplitude = 0f
    private var lastFrame = 0L
    private val cyan = 0xFF58D9FF.toInt()
    private val ice = 0xFFE2F9FF.toInt()

    override fun onSizeChanged(w: Int, h: Int, oldw: Int, oldh: Int) {
        super.onSizeChanged(w, h, oldw, oldh)
        val r = minOf(w, h) * 0.49f
        if (r <= 0f) return
        glow = RadialGradient(w / 2f, h / 2f, r,
            intArrayOf(0x5039BAFF, 0x20186DA8, 0x00000000),
            floatArrayOf(0f, 0.52f, 1f), Shader.TileMode.CLAMP)
        coreGlow = RadialGradient(w / 2f, h / 2f, r * 0.23f,
            intArrayOf(0xCCDEF9FF.toInt(), 0x7536CAFF, 0x00000000),
            floatArrayOf(0f, 0.28f, 1f), Shader.TileMode.CLAMP)
    }

    private fun drawFrame(canvas: Canvas, bitmap: Bitmap, index: Int, alpha: Int) {
        val w = bitmap.width / 4
        val h = bitmap.height / 4
        val i = index and 15
        src.set((i % 4) * w, (i / 4) * h, (i % 4 + 1) * w, (i / 4 + 1) * h)
        imagePaint.alpha = alpha.coerceIn(0, 255)
        canvas.drawBitmap(bitmap, src, dest, imagePaint)
    }

    private fun arc(canvas: Canvas, cx: Float, cy: Float, r: Float, start: Float,
                    sweep: Float, width: Float, color: Int, alpha: Int) {
        paint.shader = null
        paint.style = Paint.Style.STROKE
        paint.color = color
        paint.alpha = alpha.coerceIn(0, 255)
        paint.strokeWidth = width
        paint.strokeCap = Paint.Cap.ROUND
        arcBounds.set(cx - r, cy - r, cx + r, cy + r)
        canvas.drawArc(arcBounds, start, sweep, false, paint)
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val cx = width / 2f
        val cy = height / 2f
        val r = minOf(cx, cy) * 0.99f
        if (r < 1f) return
        // Display state only: source is the existing voice service; no extra mic.
        val actualMode = when {
            !VoiceWakeService.active -> Mode.IDLE
            VoiceWakeService.speaking -> Mode.SPEAKING
            VoiceWakeService.thinking -> Mode.PROCESSING
            else -> Mode.LISTENING
        }
        val now = SystemClock.uptimeMillis()
        val dt = if (lastFrame == 0L) 0f else ((now - lastFrame) / 1000f).coerceIn(0f, 0.08f)
        lastFrame = now
        val targetAmp = if (actualMode == Mode.LISTENING) VoiceWakeService.hudMicLevel else 0f
        amplitude += (targetAmp - amplitude) * (dt * 8f).coerceIn(0f, 1f)
        val target = when (actualMode) {
            Mode.IDLE -> 0.52f
            Mode.LISTENING -> 0.86f + amplitude * 0.30f
            Mode.PROCESSING -> 1.20f
            Mode.SPEAKING -> 1.06f
        }
        energy += (target - energy) * (dt * 4f).coerceIn(0f, 1f)
        val speed = when (actualMode) {
            Mode.IDLE -> 6f
            Mode.LISTENING -> 11.1f + amplitude * 4f
            Mode.PROCESSING -> 19f
            Mode.SPEAKING -> 14f
        }
        phase = (phase + dt * speed) % 16f
        orbit = (orbit + dt * (10f + 25f * energy)) % 360f
        val pulse = 0.5f + 0.5f * sin(orbit * Math.PI / 45.0).toFloat()

        // Subtle ambient bloom behind transparent artwork.
        paint.style = Paint.Style.FILL
        paint.shader = glow
        paint.alpha = (70f + 95f * energy).toInt().coerceIn(0, 255)
        canvas.drawCircle(cx, cy, r, paint)
        paint.shader = null

        val radius = r * (0.91f + 0.012f * pulse + amplitude * 0.018f)
        dest.set(cx - radius, cy - radius, cx + radius, cy + radius)
        val bitmap = atlas
        if (bitmap != null) {
            val i = phase.toInt()
            val mix = phase - i
            val opacity = (185 + 60 * energy).toInt().coerceAtMost(255)
            // Cross-fade across the final/first frame as well, with original
            // frames are composited using SCREEN, preserving emitted light.
            drawFrame(canvas, bitmap, i, ((1f - mix) * opacity).toInt())
            if (mix > 0.015f) drawFrame(canvas, bitmap, i + 1, (mix * opacity).toInt())
        } else {
            // Asset failure must never make the core invisible.
            for (i in 0..6) {
                arc(canvas, cx, cy, radius * (0.18f + i * 0.11f),
                    orbit * if (i % 2 == 0) 1f else -1f, 300f, r * 0.009f, cyan, 180)
            }
        }

        // Independent fine annulus, indicator arcs and subtle travelling sparks.
        arc(canvas, cx, cy, r * 0.955f, orbit, 58f, r * 0.0045f, cyan, (60 + 80 * energy).toInt())
        arc(canvas, cx, cy, r * 0.955f, orbit + 183f, 34f, r * 0.006f, ice, 130)
        arc(canvas, cx, cy, r * 0.89f, -orbit * 1.6f + 45f, 27f, r * 0.006f, cyan, 160)
        for (i in 0 until 28) {
            val a = Math.toRadians(orbit.toDouble() * (if (i % 2 == 0) 1.0 else -0.7) + i * 137.508)
            val rr = r * (0.34f + (i * 17 % 57) / 100f)
            paint.style = Paint.Style.FILL
            paint.color = if (i % 4 == 0) ice else cyan
            paint.alpha = (32 + (i * 7 % 75) * energy).toInt().coerceAtMost(170)
            canvas.drawCircle(cx + cos(a).toFloat() * rr, cy + sin(a).toFloat() * rr,
                r * if (i % 4 == 0) 0.005f else 0.0033f, paint)
        }
        paint.shader = coreGlow
        paint.alpha = (30 + 38 * energy + 32 * pulse + 65 * amplitude).toInt().coerceAtMost(160)
        canvas.drawCircle(cx, cy, r * 0.23f, paint)
        paint.shader = null

        // Sound level is a true live measurement; speaking/processing pulse has
        // no claim to be actual TTS amplitude. Stop rendering when not visible.
        if (isShown && windowVisibility == VISIBLE) {
            if (actualMode == Mode.IDLE) postInvalidateDelayed(33L) else postInvalidateOnAnimation()
        }
    }

    override fun onWindowVisibilityChanged(visibility: Int) {
        super.onWindowVisibilityChanged(visibility)
        lastFrame = 0L
        if (visibility == VISIBLE) invalidate()
    }
}
