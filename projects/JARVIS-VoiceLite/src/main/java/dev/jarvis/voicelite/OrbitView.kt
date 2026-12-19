package dev.jarvis.voicelite

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RadialGradient
import android.graphics.RectF
import android.graphics.Shader
import android.graphics.SweepGradient
import android.os.SystemClock
import android.view.View
import kotlin.math.cos
import kotlin.math.sin

/**
 * GomFox Jarvis core visualization.
 *
 * Layered, purely procedural Canvas rendering (no image assets):
 * nebula glow, star dust, three counter-rotating orbit rings with energy
 * arcs, orbiting particles with trails, expanding pulse waves, a breathing
 * plasma core and a bright nucleus. The palette and tempo shift with
 * [mode]: calm cyan while idle, vivid cyan-violet while listening,
 * warm white-cyan while speaking.
 */
class OrbitView(context: Context) : View(context) {

    enum class Mode { IDLE, LISTENING, SPEAKING }

    var mode: Mode = Mode.IDLE
        set(value) {
            if (field != value) {
                field = value
                invalidate()
            }
        }

    private val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val ring = RectF()
    private val density = resources.displayMetrics.density

    // Deterministic star dust so the field does not flicker between frames.
    private val stars = Array(70) { i ->
        val seed = (i * 2654435761L) and 0xFFFFFFFFL
        floatArrayOf(
            (seed % 1000) / 1000f,                 // angle fraction
            0.55f + ((seed / 1000) % 1000) / 1000f * 0.75f, // radius fraction
            0.6f + ((seed / 1000000) % 100) / 100f * 1.5f,   // size
            ((seed / 100000) % 100) / 100f          // twinkle phase
        )
    }

    override fun onDraw(canvas: Canvas) {
        val cx = width / 2f
        val cy = height / 2f
        val r = minOf(cx, cy) * 0.78f
        if (r <= 0f) return

        val t = (SystemClock.uptimeMillis() % 120_000L) / 1000f
        val energy = when (mode) {
            Mode.IDLE -> 0.55f
            Mode.LISTENING -> 1.0f
            Mode.SPEAKING -> 0.85f
        }
        val breath = (sin(t * (1.6f + energy)) + 1f) / 2f
        val corePulse = 1f + (breath - 0.5f) * 0.10f * energy

        drawNebula(canvas, cx, cy, r, t, energy)
        drawStars(canvas, cx, cy, r, t)
        drawPulseWaves(canvas, cx, cy, r, t, energy)
        drawOrbitRing(canvas, cx, cy, r * 1.02f, t * 14f, 0xFF3EC6E8.toInt(), 1.4f, dashed = true)
        drawOrbitRing(canvas, cx, cy, r * 0.88f, -t * 22f, 0xFF55DDFB.toInt(), 2.2f, dashed = false)
        drawOrbitRing(canvas, cx, cy, r * 0.74f, t * 31f, 0xFF8B7CFF.toInt(), 1.6f, dashed = true)
        drawEnergyArcs(canvas, cx, cy, r, t, energy)
        drawParticles(canvas, cx, cy, r, t, energy)
        drawCore(canvas, cx, cy, r * corePulse, t, energy)

        // ~30fps is plenty for a breathing core and saves battery.
        postInvalidateDelayed(33L)
    }

    private fun drawNebula(canvas: Canvas, cx: Float, cy: Float, r: Float, t: Float, energy: Float) {
        val glowRadius = r * (1.35f + 0.05f * sin(t * 1.3f))
        paint.style = Paint.Style.FILL
        paint.shader = RadialGradient(
            cx, cy, glowRadius,
            intArrayOf(
                withAlpha(0x2E9BD8, (70 + 60 * energy).toInt()),
                withAlpha(0x1B4E8A, 42),
                withAlpha(0x3B2E7A, 20),
                0x00000000
            ),
            floatArrayOf(0f, 0.45f, 0.75f, 1f),
            Shader.TileMode.CLAMP
        )
        canvas.drawCircle(cx, cy, glowRadius, paint)
        paint.shader = null

        // Slow violet nebula lobe drifting behind the core.
        val lobeX = cx + cos(t * 0.21f) * r * 0.42f
        val lobeY = cy + sin(t * 0.17f) * r * 0.34f
        paint.shader = RadialGradient(
            lobeX, lobeY, r * 0.85f,
            intArrayOf(withAlpha(0x7A5CFF, 34), 0x00000000),
            floatArrayOf(0f, 1f),
            Shader.TileMode.CLAMP
        )
        canvas.drawCircle(lobeX, lobeY, r * 0.85f, paint)
        paint.shader = null
    }

    private fun drawStars(canvas: Canvas, cx: Float, cy: Float, r: Float, t: Float) {
        paint.style = Paint.Style.FILL
        for (star in stars) {
            val angle = star[0] * 6.28318f + t * 0.012f
            val radius = r * star[1]
            val twinkle = (sin(t * 1.8f + star[3] * 6.28f) + 1f) / 2f
            paint.color = withAlpha(0xBFEFFF, (36 + 120 * twinkle).toInt())
            canvas.drawCircle(
                cx + cos(angle) * radius,
                cy + sin(angle) * radius,
                star[2] * density * 0.7f,
                paint
            )
        }
    }

    private fun drawPulseWaves(canvas: Canvas, cx: Float, cy: Float, r: Float, t: Float, energy: Float) {
        paint.style = Paint.Style.STROKE
        paint.strokeCap = Paint.Cap.ROUND
        for (i in 0..2) {
            val phase = ((t * 0.22f * (0.7f + energy)) + i / 3f) % 1f
            val radius = r * (0.52f + phase * 0.62f)
            val alpha = ((1f - phase) * 90 * energy).toInt()
            paint.color = withAlpha(0x55DDFB, alpha)
            paint.strokeWidth = (2.4f - phase * 1.6f) * density
            canvas.drawCircle(cx, cy, radius, paint)
        }
    }

    private fun drawOrbitRing(
        canvas: Canvas, cx: Float, cy: Float, radius: Float,
        rotation: Float, color: Int, widthDp: Float, dashed: Boolean
    ) {
        paint.style = Paint.Style.STROKE
        paint.strokeCap = Paint.Cap.ROUND
        paint.strokeWidth = widthDp * density
        paint.shader = SweepGradient(
            cx, cy,
            intArrayOf(
                withAlpha(color and 0xFFFFFF, 0),
                withAlpha(color and 0xFFFFFF, 190),
                withAlpha(0xFFFFFF, 235),
                withAlpha(color and 0xFFFFFF, 190),
                withAlpha(color and 0xFFFFFF, 0)
            ),
            floatArrayOf(0f, 0.32f, 0.5f, 0.68f, 1f)
        )
        ring.set(cx - radius, cy - radius, cx + radius, cy + radius)
        canvas.save()
        canvas.rotate(rotation, cx, cy)
        if (dashed) {
            var start = 0f
            while (start < 360f) {
                canvas.drawArc(ring, start, 14f, false, paint)
                start += 24f
            }
        } else {
            canvas.drawArc(ring, 0f, 360f, false, paint)
        }
        canvas.restore()
        paint.shader = null
    }

    private fun drawEnergyArcs(canvas: Canvas, cx: Float, cy: Float, r: Float, t: Float, energy: Float) {
        paint.style = Paint.Style.STROKE
        paint.strokeCap = Paint.Cap.ROUND
        // Bright comet arcs racing around the core.
        val arcs = arrayOf(
            floatArrayOf(0.88f, 52f, 58f, 3.2f),
            floatArrayOf(0.88f, -38f, 34f, 2.4f),
            floatArrayOf(0.74f, 74f, 44f, 2.6f),
            floatArrayOf(1.02f, 26f, 66f, 2.0f)
        )
        for ((index, arc) in arcs.withIndex()) {
            val radius = r * arc[0]
            ring.set(cx - radius, cy - radius, cx + radius, cy + radius)
            paint.color = withAlpha(
                if (index % 2 == 0) 0x8FF2FF else 0xB7A8FF,
                (150 + 90 * energy).toInt().coerceAtMost(255)
            )
            paint.strokeWidth = arc[3] * density
            canvas.drawArc(ring, t * arc[1] + index * 97f, arc[2], false, paint)
        }
    }

    private fun drawParticles(canvas: Canvas, cx: Float, cy: Float, r: Float, t: Float, energy: Float) {
        paint.style = Paint.Style.FILL
        val count = 26
        for (i in 0 until count) {
            val lane = i % 3
            val radius = r * when (lane) { 0 -> 1.02f; 1 -> 0.88f; else -> 0.74f }
            val speed = when (lane) { 0 -> 0.24f; 1 -> -0.38f; else -> 0.54f } * (0.7f + energy * 0.6f)
            val angle = i * 2.39996f + t * speed
            val x = cx + cos(angle) * radius
            val y = cy + sin(angle) * radius
            // Short trail behind each particle.
            for (trail in 3 downTo 1) {
                val trailAngle = angle - speed * trail * 0.055f
                paint.color = withAlpha(0x55DDFB, 26 * (4 - trail))
                canvas.drawCircle(
                    cx + cos(trailAngle) * radius,
                    cy + sin(trailAngle) * radius,
                    (2.6f - trail * 0.55f) * density,
                    paint
                )
            }
            paint.color = if (i % 5 == 0) 0xFFFFFFFF.toInt() else 0xFF9DF1FF.toInt()
            canvas.drawCircle(x, y, (1.7f + (i % 4) * 0.45f) * density, paint)
        }
    }

    private fun drawCore(canvas: Canvas, cx: Float, cy: Float, r: Float, t: Float, energy: Float) {
        // Plasma shell.
        paint.style = Paint.Style.FILL
        paint.shader = RadialGradient(
            cx - r * 0.12f, cy - r * 0.14f, r * 0.62f,
            intArrayOf(0xFF123E5E.toInt(), 0xFF0A2745.toInt(), 0xFF06182E.toInt()),
            floatArrayOf(0f, 0.62f, 1f),
            Shader.TileMode.CLAMP
        )
        canvas.drawCircle(cx, cy, r * 0.60f, paint)
        paint.shader = null

        // Inner rotating filaments.
        paint.style = Paint.Style.STROKE
        paint.strokeCap = Paint.Cap.ROUND
        for (i in 0..5) {
            val radius = r * (0.34f + i * 0.045f)
            ring.set(cx - radius, cy - radius, cx + radius, cy + radius)
            paint.color = withAlpha(if (i % 2 == 0) 0x55DDFB else 0x8B7CFF, 70 + i * 16)
            paint.strokeWidth = 1.5f * density
            val direction = if (i % 2 == 0) 1f else -1f
            canvas.drawArc(ring, t * 36f * direction + i * 61f, 96f, false, paint)
        }

        // Nucleus glow + bright heart.
        val nucleus = r * (0.20f + 0.025f * sin(t * (2.2f + energy)))
        paint.style = Paint.Style.FILL
        paint.shader = RadialGradient(
            cx, cy, nucleus * 2.6f,
            intArrayOf(
                withAlpha(0xFFFFFF, 235),
                withAlpha(0x9DF1FF, 150),
                withAlpha(0x2E9BD8, 0)
            ),
            floatArrayOf(0f, 0.38f, 1f),
            Shader.TileMode.CLAMP
        )
        canvas.drawCircle(cx, cy, nucleus * 2.6f, paint)
        paint.shader = null
        paint.color = 0xFFFFFFFF.toInt()
        canvas.drawCircle(cx, cy, nucleus * 0.72f, paint)

        // Specular highlight for a glassy, mysterious finish.
        paint.color = withAlpha(0xFFFFFF, 34)
        canvas.drawCircle(cx - r * 0.22f, cy - r * 0.26f, r * 0.07f, paint)
    }

    private fun withAlpha(rgb: Int, alpha: Int): Int =
        (alpha.coerceIn(0, 255) shl 24) or (rgb and 0xFFFFFF)
}
