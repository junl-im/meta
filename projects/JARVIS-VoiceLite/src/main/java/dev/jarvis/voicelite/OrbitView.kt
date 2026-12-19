package dev.jarvis.voicelite

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RectF
import android.os.SystemClock
import android.view.View
import kotlin.math.cos
import kotlin.math.sin

/** Pure Android Canvas visualization; no permissions or floating windows. */
class OrbitView(context: Context) : View(context) {
    private val p = Paint(Paint.ANTI_ALIAS_FLAG)
    private val ring = RectF()
    override fun onDraw(canvas: Canvas) {
        val x = width / 2f
        val y = height / 2f
        val r = minOf(x, y) * .75f
        if (r <= 0) return
        val t = (SystemClock.uptimeMillis() % 24000L) / 1000f
        val pulse = (sin(t * 2.5f) + 1f) / 2f
        p.style = Paint.Style.FILL
        p.color = 0x1939DFFF
        canvas.drawCircle(x, y, r * (1.15f + .06f * pulse), p)
        p.color = 0x294BDAFF
        canvas.drawCircle(x, y, r * .83f, p)
        p.style = Paint.Style.STROKE
        p.strokeWidth = 5f * resources.displayMetrics.density
        p.strokeCap = Paint.Cap.ROUND
        p.color = 0xFF55DDFB.toInt()
        ring.set(x-r, y-r, x+r, y+r)
        canvas.drawArc(ring, t * 47f, 82f, false, p)
        canvas.drawArc(ring, 175f - t * 33f, 43f, false, p)
        p.strokeWidth = 2f * resources.displayMetrics.density
        p.color = 0xFF9DDFF3.toInt()
        canvas.drawCircle(x,y,r*.72f,p)
        p.style = Paint.Style.FILL
        p.color = 0xFF052A43.toInt()
        canvas.drawCircle(x,y,r*.48f,p)
        p.color = 0xFFEFFFFF.toInt()
        canvas.drawCircle(x,y,r*(.19f+.025f*pulse),p)
        for(i in 0..11) {
            val a = i * Math.PI.toFloat()/6f + t*.15f
            p.color = if (i%3==0) 0xFF55DDFB.toInt() else 0xFF458B9D.toInt()
            canvas.drawCircle(x + cos(a)*r*1.09f,y + sin(a)*r*1.09f,2.3f*resources.displayMetrics.density,p)
        }
        postInvalidateDelayed(50L)
    }
}
