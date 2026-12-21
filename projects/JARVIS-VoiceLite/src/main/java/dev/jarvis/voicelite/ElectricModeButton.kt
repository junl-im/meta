package dev.jarvis.voicelite

import android.animation.ValueAnimator
import android.content.Context
import android.graphics.Canvas
import android.graphics.ColorMatrix
import android.graphics.ColorMatrixColorFilter
import android.graphics.Paint
import android.graphics.RectF
import android.os.SystemClock
import android.view.View
import android.widget.ImageButton
import kotlin.math.sin

/** Thin live arcs around the reactor artwork; the labelled bitmap stays stable. */
internal class ElectricModeButton(context: Context) : ImageButton(context) {
    init {
        // Match the button artwork's green-cyan emission to OrbitView's blue-cyan reactor.
        // Preserve bright white highlights and the image's transparent pixels.
        colorFilter = ColorMatrixColorFilter(ColorMatrix(floatArrayOf(
            1f, 0.30f, 0f, 0f, 0f,
            0.13f, 0.87f, 0f, 0f, 0f,
            0f, 0f, 1f, 0f, 0f,
            0f, 0f, 0f, 1f, 0f
        )))
    }
    var reactorActive = false
        set(value) { field = value; invalidate() }

    private val arcPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeCap = Paint.Cap.ROUND
    }
    private val bounds = RectF()

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        if (width == 0 || height == 0) return
        val density = resources.displayMetrics.density
        val cx = width * 0.158f
        val cy = height * 0.50f
        val radius = height * 0.27f
        val moving = ValueAnimator.areAnimatorsEnabled()
        val seconds = if (moving) SystemClock.uptimeMillis() / 1000f else 0f
        val angle = seconds * if (reactorActive) 42f else 29f
        val pulse = if (moving) (0.5f + 0.5f * sin(seconds * 5.2f)) else 0.5f

        for (ring in 0..2) {
            val r = radius + ring * 3.5f * density
            bounds.set(cx-r, cy-r, cx+r, cy+r)
            arcPaint.color = if (ring == 1) 0xFFE2F9FF.toInt() else 0xFF58D9FF.toInt()
            arcPaint.alpha = (125 + pulse * 65 - ring * 24).toInt().coerceIn(0, 255)
            arcPaint.strokeWidth = (if (ring == 1) 1.0f else 1.4f) * density
            canvas.drawArc(bounds, (if (ring % 2 == 0) angle else -angle) + ring * 82f,
                if (reactorActive) 54f else 38f, false, arcPaint)
        }

        // Two faint filaments travel along the artwork, clear of the lettering.
        arcPaint.strokeWidth = 0.8f * density
        for (lane in 0..1) {
            val travel = ((seconds * (if (reactorActive) 0.62f else 0.38f) + lane * 0.48f) % 1f)
            val x = width * (0.27f + travel * 0.60f)
            val y = height * (if (lane == 0) 0.20f else 0.80f)
            arcPaint.color = 0xFF98E4FF.toInt()
            arcPaint.alpha = ((1f - kotlin.math.abs(travel - 0.5f) * 1.5f) * 145f).toInt().coerceIn(0, 160)
            canvas.drawLine(x, y, x + 7f * density, y, arcPaint)
        }
        if (moving && isShown && windowVisibility == View.VISIBLE) postInvalidateDelayed(33L)
    }

    override fun onAttachedToWindow() { super.onAttachedToWindow(); invalidate() }
    override fun onWindowVisibilityChanged(visibility: Int) {
        super.onWindowVisibilityChanged(visibility)
        if (visibility == View.VISIBLE) invalidate()
    }
}
