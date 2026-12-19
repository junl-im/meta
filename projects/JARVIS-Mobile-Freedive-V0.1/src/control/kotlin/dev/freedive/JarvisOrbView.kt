package dev.freedive

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RectF
import android.os.SystemClock
import android.view.View
import kotlin.math.cos
import kotlin.math.sin

/**
 * Lightweight native Canvas orb. It is visual only, never captures touches
 * or impersonates the Accessibility Stop control.
 */
internal class JarvisOrbView(context: Context) : View(context) {
    private val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val ring = RectF()
    private val cyan = 0xFF5CEBFC.toInt()
    private val white = 0xFFE6FFFF.toInt()

    init {
        importantForAccessibility = IMPORTANT_FOR_ACCESSIBILITY_NO
        contentDescription = null
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val cx = width / 2f
        val cy = height / 2f
        val r = minOf(width, height) * 0.35f
        if (r < 2f) return
        val seconds = (SystemClock.uptimeMillis() % 20000L) / 1000f
        val pulse = (sin(seconds * 2.4) + 1.0) / 2.0

        paint.style = Paint.Style.FILL
        paint.color = 0x1428BDF1
        canvas.drawCircle(cx, cy, r * (1.23f + 0.08f * pulse.toFloat()), paint)
        paint.color = 0x3538BDE8
        canvas.drawCircle(cx, cy, r * 0.88f, paint)

        paint.style = Paint.Style.STROKE
        paint.strokeCap = Paint.Cap.ROUND
        ring.set(cx - r, cy - r, cx + r, cy + r)
        paint.color = 0x4C5CEBFC
        paint.strokeWidth = r * 0.035f
        canvas.drawCircle(cx, cy, r, paint)

        paint.color = cyan
        paint.strokeWidth = r * 0.09f
        canvas.drawArc(ring, seconds * 45f, 84f, false, paint)
        canvas.drawArc(ring, seconds * -29f + 135f, 47f, false, paint)

        val inner = r * 0.72f
        ring.set(cx - inner, cy - inner, cx + inner, cy + inner)
        paint.color = 0x9C9AE9FF.toInt()
        paint.strokeWidth = r * 0.022f
        canvas.drawArc(ring, -seconds * 33f, 215f, false, paint)
        paint.style = Paint.Style.FILL
        paint.color = 0xFF0E587B.toInt()
        canvas.drawCircle(cx, cy, r * 0.48f, paint)
        paint.color = white
        canvas.drawCircle(cx, cy, r * (0.19f + 0.035f * pulse.toFloat()), paint)

        for (i in 0..11) {
            val angle = (i * Math.PI / 6f + seconds * 0.22).toFloat()
            paint.color = if (i % 3 == 0) cyan else 0x6682E9FC
            canvas.drawCircle(cx + (cos(angle) * r * 1.10f).toFloat(),
                cy + (sin(angle) * r * 1.10f).toFloat(), r * 0.026f, paint)
        }
        postInvalidateDelayed(45L)
    }
}
