package dev.jarvis.voicelite

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RadialGradient
import android.graphics.RectF
import android.graphics.Shader
import android.os.SystemClock
import android.view.View
import kotlin.math.cos
import kotlin.math.sin

/**
 * Iron-Man style arc-reactor HUD core, purely procedural Canvas.
 * Segmented outer rings, tick dial, counter-rotating arc segments,
 * inner reactor with triangular core. Tempo/brightness follow [mode].
 */
class OrbitView(context: Context) : View(context) {

    enum class Mode { IDLE, LISTENING, SPEAKING }

    var mode: Mode = Mode.IDLE
        set(value) {
            if (field != value) { field = value; invalidate() }
        }

    private val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val rect = RectF()
    private val cyan = 0xFF5FE8FF.toInt()
    private val deepCyan = 0xFF1E9FD8.toInt()
    private val pale = 0xFFDFF9FF.toInt()

    private fun arc(canvas: Canvas, cx: Float, cy: Float, radius: Float,
                    start: Float, sweep: Float, width: Float, color: Int, alpha: Int) {
        paint.style = Paint.Style.STROKE
        paint.strokeWidth = width
        paint.strokeCap = Paint.Cap.BUTT
        paint.color = color
        paint.alpha = alpha
        rect.set(cx - radius, cy - radius, cx + radius, cy + radius)
        canvas.drawArc(rect, start, sweep, false, paint)
    }

    private fun ring(canvas: Canvas, cx: Float, cy: Float, radius: Float,
                     width: Float, color: Int, alpha: Int) =
        arc(canvas, cx, cy, radius, 0f, 360f, width, color, alpha)

    override fun onDraw(canvas: Canvas) {
        val cx = width / 2f
        val cy = height / 2f
        val r = minOf(cx, cy) * 0.92f
        if (r <= 0f) return
        val t = (SystemClock.uptimeMillis() % 120_000L) / 1000f
        val energy = when (mode) {
            Mode.IDLE -> 0.6f
            Mode.LISTENING -> 1f
            Mode.SPEAKING -> 1.25f
        }
        val breathe = 1f + 0.02f * sin(t * (1.6f + energy)).toFloat()

        paint.style = Paint.Style.FILL
        paint.shader = RadialGradient(cx, cy, r * 1.05f,
            intArrayOf(0x5538C8F0, 0x221E7FB8, 0x00000000),
            floatArrayOf(0f, 0.55f, 1f), Shader.TileMode.CLAMP)
        paint.alpha = (200 * energy).toInt().coerceAtMost(255)
        canvas.drawCircle(cx, cy, r * 1.05f, paint)
        paint.shader = null

        val outerRot = t * 6f * energy
        val blocks = floatArrayOf(28f, 14f, 46f, 10f, 20f, 60f, 12f, 34f)
        var a = outerRot
        for (i in blocks.indices) {
            val sweep = blocks[i]
            arc(canvas, cx, cy, r * 0.97f, a, sweep, r * 0.045f,
                if (i % 3 == 0) pale else cyan,
                (150 + 80 * energy).toInt().coerceAtMost(255))
            a += sweep + 16f
        }
        ring(canvas, cx, cy, r * 0.90f, r * 0.006f, deepCyan, 160)
        ring(canvas, cx, cy, r * 0.74f, r * 0.005f, deepCyan, 130)

        paint.style = Paint.Style.STROKE
        paint.strokeCap = Paint.Cap.BUTT
        for (i in 0 until 72) {
            val ang = Math.toRadians((i * 5f - t * 3f * energy).toDouble())
            val major = i % 6 == 0
            val r1 = r * 0.86f
            val r2 = r * if (major) 0.815f else 0.84f
            paint.color = cyan
            paint.alpha = if (major) 220 else 110
            paint.strokeWidth = r * if (major) 0.008f else 0.004f
            canvas.drawLine(
                cx + (cos(ang) * r1).toFloat(), cy + (sin(ang) * r1).toFloat(),
                cx + (cos(ang) * r2).toFloat(), cy + (sin(ang) * r2).toFloat(), paint)
        }

        val midRot = -t * 14f * energy
        for (i in 0 until 5) {
            arc(canvas, cx, cy, r * 0.79f, midRot + i * 72f, 42f,
                r * 0.02f, cyan, 230)
        }
        val innerRot = t * 22f * energy
        for (i in 0 until 3) {
            arc(canvas, cx, cy, r * 0.66f, innerRot + i * 120f, 70f,
                r * 0.028f, pale, 240)
        }
        for (i in 0 until 12) {
            arc(canvas, cx, cy, r * 0.58f, -t * 8f * energy + i * 30f, 18f,
                r * 0.035f, deepCyan, 200)
        }
        ring(canvas, cx, cy, r * 0.50f, r * 0.008f, cyan, 220)

        paint.style = Paint.Style.FILL
        paint.shader = RadialGradient(cx, cy, r * 0.48f * breathe,
            intArrayOf(0xFFBFF4FF.toInt(), 0xFF3FC4EE.toInt(), 0xFF0B3A5E.toInt()),
            floatArrayOf(0f, 0.45f, 1f), Shader.TileMode.CLAMP)
        paint.alpha = 255
        canvas.drawCircle(cx, cy, r * 0.48f * breathe, paint)
        paint.shader = null

        val coreR = r * 0.30f * breathe
        val path = Path()
        for (i in 0 until 3) {
            val ang = Math.toRadians((-90f + i * 120f + t * 4f * energy).toDouble())
            val x = cx + (cos(ang) * coreR).toFloat()
            val y = cy + (sin(ang) * coreR).toFloat()
            if (i == 0) path.moveTo(x, y) else path.lineTo(x, y)
        }
        path.close()
        paint.style = Paint.Style.STROKE
        paint.color = pale
        paint.alpha = 245
        paint.strokeWidth = r * 0.02f
        paint.strokeJoin = Paint.Join.ROUND
        canvas.drawPath(path, paint)

        // Fine detail layers (dense HUD like reference)
        for (i in 0 until 120) {
            val ang = Math.toRadians((i * 3f + t * 2f * energy).toDouble())
            val major = i % 10 == 0
            val r1 = r * 0.705f
            val r2 = r * if (major) 0.675f else 0.69f
            paint.style = Paint.Style.STROKE
            paint.color = cyan
            paint.alpha = if (major) 200 else 90
            paint.strokeWidth = r * 0.003f
            canvas.drawLine(
                cx + (cos(ang) * r1).toFloat(), cy + (sin(ang) * r1).toFloat(),
                cx + (cos(ang) * r2).toFloat(), cy + (sin(ang) * r2).toFloat(), paint)
        }
        for (i in 0 until 24) {
            arc(canvas, cx, cy, r * 0.635f, t * 10f * energy + i * 15f, 9f,
                r * 0.012f, deepCyan, 170)
        }
        for (i in 0 until 8) {
            arc(canvas, cx, cy, r * 0.83f, -t * 5f * energy + i * 45f, 26f,
                r * 0.008f, pale, 150)
        }
        ring(canvas, cx, cy, r * 0.545f, r * 0.004f, cyan, 180)
        ring(canvas, cx, cy, r * 0.42f, r * 0.005f, deepCyan, 200)
        // Energy smoke particles inside chamber
        paint.style = Paint.Style.FILL
        for (i in 0 until 46) {
            val seed = (i * 2654435761L) and 0xFFFFFFFFL
            val ang = (seed % 628) / 100f + t * (0.25f + (seed % 50) / 120f) * energy
            val rad = r * (0.18f + ((seed / 1000) % 100) / 100f * 0.27f)
            val x = cx + (cos(ang.toDouble()) * rad).toFloat()
            val y = cy + (sin(ang.toDouble()) * rad).toFloat()
            paint.color = pale
            paint.alpha = 60 + (seed % 140).toInt()
            canvas.drawCircle(x, y, r * (0.004f + (seed % 10) / 900f), paint)
        }
        // Inner mini reactor ring
        for (i in 0 until 6) {
            arc(canvas, cx, cy, r * 0.20f, -t * 26f * energy + i * 60f, 38f,
                r * 0.016f, pale, 235)
        }

        paint.style = Paint.Style.FILL
        paint.shader = RadialGradient(cx, cy, r * 0.16f,
            intArrayOf(0xFFFFFFFF.toInt(), 0xFF9FEFFF.toInt(), 0x0038C8F0),
            floatArrayOf(0f, 0.5f, 1f), Shader.TileMode.CLAMP)
        canvas.drawCircle(cx, cy, r * 0.16f * breathe, paint)
        paint.shader = null

        postInvalidateDelayed(33L)
    }
}
