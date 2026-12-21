package dev.jarvis.voicelite

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.BlendMode
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RadialGradient
import android.graphics.Rect
import android.graphics.RectF
import android.graphics.Shader
import android.os.SystemClock
import android.view.View
import kotlin.math.cos
import kotlin.math.sin
import kotlin.random.Random

/**
 * Original cyberpunk artwork with transparent pixels, layered at runtime with
 * native high-density micro-particles, subpixel dials and emissive arcs.
 * The assistant window uses normal alpha compositing; no background bitmap.
 */
class OrbitView(context: Context, private val transparentHud: Boolean = false) : View(context) {
    enum class Mode { IDLE, LISTENING, PROCESSING, SPEAKING }
    var mode: Mode = Mode.IDLE
        set(value) { if (field != value) { field = value; invalidate() } }

    companion object {
        @Volatile private var sharedAtlas: Bitmap? = null
        private fun loadAtlas(context: Context): Bitmap? = synchronized(this) {
            sharedAtlas ?: runCatching {
                context.assets.open("hud/reactor_atlas.webp").use { stream ->
                    BitmapFactory.decodeStream(stream, null, BitmapFactory.Options().apply { inScaled = false })
                }
            }.getOrNull()?.also { sharedAtlas = it }
        }
    }

    private data class Particle(val angle: Float, val radius: Float, val velocity: Float,
        val size: Float, val brightness: Float, val phase: Float, val hue: Int)
    private val particles: List<Particle> = Random(4104).let { rng ->
        List(if (transparentHud) 148 else 288) { i ->
            val band = when (i % 4) { 0 -> 0.25f; 1 -> 0.50f; 2 -> 0.73f; else -> 0.91f }
            Particle(rng.nextFloat()*360f, (band+(rng.nextFloat()-0.5f)*0.20f).coerceIn(0.14f,0.99f),
                (if(i%3==0) -1f else 1f)*(8f+rng.nextFloat()*37f),
                0.0015f+rng.nextFloat()*0.0040f, 0.28f+rng.nextFloat()*0.72f,
                rng.nextFloat()*6.28318f, i%3)
        }
    }
    private val imagePaint = Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG).apply {
        blendMode = BlendMode.SRC_OVER
    }
    private val paint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val src = Rect()
    private val dest = RectF()
    private val arcBounds = RectF()
    private val minorTicks = Path()
    private val majorTicks = Path()
    private val innerTicks = Path()
    private val atlas = loadAtlas(context)
    private var backdrop: RadialGradient? = null
    private var glow: RadialGradient? = null
    private var coreGlow: RadialGradient? = null
    private var phase = 0f
    private var orbit = 0f
    private var elapsed = 0f
    private var energy = 0.52f
    private var amplitude = 0f
    private var lastFrame = 0L
    private val cyan = 0xFF58D9FF.toInt()
    private val azure = 0xFF187CCB.toInt()
    private val ice = 0xFFE2F9FF.toInt()

    override fun onSizeChanged(w: Int, h: Int, oldw: Int, oldh: Int) {
        super.onSizeChanged(w, h, oldw, oldh)
        val r = minOf(w, h) * 0.495f
        if (r <= 0f) return
        val centerY = if(transparentHud) h/2f else h*0.46f
        if(!transparentHud) backdrop=RadialGradient(w/2f, centerY, maxOf(w,h)*0.83f, intArrayOf(0xFF0B2338.toInt(),0xFF050F1D.toInt(),0xFF020811.toInt()),floatArrayOf(0f,0.44f,1f),Shader.TileMode.CLAMP)
        glow = RadialGradient(w/2f,centerY,r,
            intArrayOf(0x2C39BAFF,0x10186DA8,0x00000000),floatArrayOf(0f,0.52f,1f),Shader.TileMode.CLAMP)
        coreGlow = RadialGradient(w/2f,centerY,r*0.26f,
            intArrayOf(0xCCDEF9FF.toInt(),0x7536CAFF,0x00000000),floatArrayOf(0f,0.28f,1f),Shader.TileMode.CLAMP)
        minorTicks.reset(); majorTicks.reset(); innerTicks.reset()
        for(i in 0 until 144) {
            val a=i*2.5*Math.PI/180.0
            val x=cos(a).toFloat(); val y=sin(a).toFloat()
            val path=if(i%12==0) majorTicks else minorTicks
            val inward=if(i%12==0) 0.952f else if(i%4==0) 0.968f else 0.982f
            path.moveTo(x*r*0.992f,y*r*0.992f); path.lineTo(x*r*inward,y*r*inward)
        }
        for(i in 0 until 96) {
            val a=i*3.75*Math.PI/180.0
            val x=cos(a).toFloat(); val y=sin(a).toFloat()
            innerTicks.moveTo(x*r*0.61f,y*r*0.61f)
            innerTicks.lineTo(x*r*(if(i%8==0) 0.579f else 0.597f),y*r*(if(i%8==0) 0.579f else 0.597f))
        }
    }

    private fun drawFrame(canvas: Canvas, bitmap: Bitmap, index: Int, alpha: Int) {
        val w = bitmap.width / 4; val h = bitmap.height / 4; val i = index and 15
        src.set(i%4*w,i/4*h,(i%4+1)*w,(i/4+1)*h)
        imagePaint.alpha = alpha.coerceIn(0,255)
        canvas.drawBitmap(bitmap,src,dest,imagePaint)
    }

    private fun arc(canvas: Canvas, cx: Float, cy: Float, r: Float, start: Float,
                    sweep: Float, width: Float, color: Int, alpha: Int) {
        paint.shader = null; paint.style = Paint.Style.STROKE; paint.color = color
        paint.alpha=alpha.coerceIn(0,255); paint.strokeWidth=width.coerceAtLeast(0.55f)
        paint.strokeCap=Paint.Cap.ROUND
        arcBounds.set(cx-r,cy-r,cx+r,cy+r)
        canvas.drawArc(arcBounds,start,sweep,false,paint)
    }
    private fun dial(canvas: Canvas, cx: Float, cy: Float, r: Float, rotation: Float) {
        canvas.save(); canvas.translate(cx,cy); canvas.rotate(rotation*0.32f)
        paint.shader=null; paint.style=Paint.Style.STROKE; paint.strokeCap=Paint.Cap.BUTT
        paint.color=cyan; paint.alpha=85; paint.strokeWidth=(r*0.0022f).coerceAtLeast(0.55f)
        canvas.drawPath(minorTicks,paint)
        paint.color=ice; paint.alpha=185; paint.strokeWidth=(r*0.0048f).coerceAtLeast(0.8f)
        canvas.drawPath(majorTicks,paint)
        canvas.rotate(-rotation*1.13f)
        paint.color=cyan; paint.alpha=96; paint.strokeWidth=(r*0.0025f).coerceAtLeast(0.55f)
        canvas.drawPath(innerTicks,paint); canvas.restore()
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val cx=width/2f; val cy=if(transparentHud) height/2f else height*0.46f; val r=minOf(width,height)*0.495f
        if(!transparentHud){
            paint.style=Paint.Style.FILL;paint.color=0xFF020811.toInt();paint.alpha=255;paint.shader=backdrop
            canvas.drawRect(0f,0f,width.toFloat(),height.toFloat(),paint);paint.shader=null
            // The canvas is the whole app. Soft radial lighting and peripheral particles extend past the core, never a square image panel.
            for(i in 0 until 130){
                val x=((i*151+43)%997)/997f*width;val y=((i*431+37)%991)/991f*height
                paint.color=if(i%8==0) 0xFF5BBBE6.toInt() else 0xFF386784.toInt();paint.alpha=22+(i%4)*9
                canvas.drawCircle(x,y,(0.55f+ (i%3)*0.24f)*resources.displayMetrics.density,paint)
            }
            arc(canvas,cx,cy,r*1.08f,-110f,220f,0.8f,cyan,40)
            arc(canvas,cx,cy,r*1.19f,75f,190f,0.8f,azure,30)
        }
        if(r<1f)return
        val actualMode=when {
            !VoiceWakeService.active -> Mode.IDLE
            VoiceWakeService.speaking -> Mode.SPEAKING
            VoiceWakeService.thinking -> Mode.PROCESSING
            else -> Mode.LISTENING
        }
        val now=SystemClock.uptimeMillis()
        val dt=if(lastFrame==0L) 0f else ((now-lastFrame)/1000f).coerceIn(0f,0.08f)
        lastFrame=now; elapsed += dt
        val targetAmp=if(actualMode==Mode.LISTENING) (VoiceWakeService.hudMicLevel.takeIf{it.isFinite()}?:0f) else 0f
        amplitude+=(targetAmp-amplitude)*(dt*9f).coerceIn(0f,1f)
        val target=when(actualMode) {
            Mode.IDLE -> 0.57f
            Mode.LISTENING -> 0.90f+amplitude*0.38f
            Mode.PROCESSING -> 1.27f
            Mode.SPEAKING -> 1.5f + pulseSpeak(elapsed)
        }
        energy+=(target-energy)*(dt*5f).coerceIn(0f,1f)
        val speed=when(actualMode){Mode.IDLE->6f;Mode.LISTENING->11.1f+amplitude*5f;Mode.PROCESSING->19f;Mode.SPEAKING->14f}
        phase=(phase+dt*speed)%16f; orbit=(orbit+dt*(11f+29f*energy))%360f
        val pulse=0.5f+0.5f*sin(orbit*Math.PI/45.0).toFloat()
        paint.style=Paint.Style.FILL;paint.shader=glow;paint.alpha=(75+100*energy).toInt().coerceIn(0,255)
        canvas.drawCircle(cx,cy,r,paint);paint.shader=null

        val radius=r*(0.920f+0.012f*pulse+amplitude*0.018f)
        dest.set(cx-radius,cy-radius,cx+radius,cy+radius)
        val bitmap=atlas
        if(bitmap!=null) {
            val i=phase.toInt(); val mix=phase-i
            val opacity=(205+40*energy).toInt().coerceAtMost(255)
            drawFrame(canvas,bitmap,i,((1f-mix)*opacity).toInt())
            if(mix>0.015f)drawFrame(canvas,bitmap,i+1,(mix*opacity).toInt())
        } else {
            for(i in 0..6)arc(canvas,cx,cy,radius*(0.18f+i*0.11f),orbit*if(i%2==0) 1f else -1f,300f,r*0.009f,cyan,180)
        }
        // Micro-mechanical precision: 144 outer ticks, 96 inner ticks,
        // counter-rotating multi-layer emitters and paired spectral edges.
        dial(canvas,cx,cy,r,orbit)
        for(i in 0 until 12) {
            val a=orbit*0.64f+i*30f
            arc(canvas,cx,cy,r*0.935f,a,6.5f,r*0.0050f,azure,100)
            if(i%3==0) {
                arc(canvas,cx,cy,r*0.948f,a,19f,r*0.0045f,cyan,165)
                arc(canvas,cx,cy,r*0.948f,a+5f,2.2f,r*0.007f,ice,220)
            }
        }
        for(i in 0 until 8) {
            val a= -orbit*1.4f+i*45f
            arc(canvas,cx,cy,r*0.708f,a,13f,r*0.0038f,cyan,135)
            arc(canvas,cx,cy,r*0.693f,a+3f,4f,r*0.003f,ice,110)
        }
        arc(canvas,cx,cy,r*0.888f,-orbit*1.7f,32f,r*0.006f,ice,(80+80*energy).toInt())
        arc(canvas,cx,cy,r*0.887f,-orbit*1.7f+160f,17f,r*0.009f,cyan,170)

        // Reference arc-reactor: bold outer segment blocks, chamber rings.
        for (i in 0 until 10) {
            val a = orbit * 0.35f + i * 36f
            arc(canvas, cx, cy, r * 1.02f, a, 16f, r * 0.028f, cyan,
                (120 + 90 * energy).toInt().coerceAtMost(255))
            arc(canvas, cx, cy, r * 1.09f, -orbit * 0.5f + i * 36f + 10f, 9f,
                r * 0.016f, azure, (90 + 70 * energy).toInt().coerceAtMost(255))
        }
        for (i in 0 until 3) {
            arc(canvas, cx, cy, r * (0.34f + i * 0.07f),
                orbit * (if (i % 2 == 0) 1.2f else -1.2f), 240f,
                r * 0.006f, ice, (100 + 80 * energy).toInt().coerceAtMost(255))
        }
        // A restrained telemetry sweep makes the active state legible without
        // covering the app beneath the transparent assistant HUD.
        if (actualMode != Mode.IDLE) {
            val sweepColor = when (actualMode) {
                Mode.LISTENING -> cyan
                Mode.PROCESSING -> azure
                Mode.SPEAKING -> ice
                Mode.IDLE -> cyan
            }
            val sweepLength = when (actualMode) {
                Mode.LISTENING -> 22f + amplitude * 34f
                Mode.PROCESSING -> 42f
                Mode.SPEAKING -> 58f
                Mode.IDLE -> 0f
            }
            for (trail in 0..3) {
                arc(canvas, cx, cy, r * 0.80f, orbit * 1.8f - trail * 9f,
                    sweepLength, r * (0.006f - trail * 0.001f), sweepColor,
                    (180 - trail * 37).coerceAtLeast(35))
            }
            for (segment in 0..2) {
                arc(canvas, cx, cy, r * 0.57f, -orbit * 0.9f + segment * 120f,
                    5f + amplitude * 6f, r * 0.012f, sweepColor, 110 + segment * 30)
            }
        }
        if (actualMode == Mode.SPEAKING) {
            paint.style = Paint.Style.FILL; paint.shader = coreGlow
            paint.alpha = (150 + 80 * pulse).toInt().coerceAtMost(255)
            canvas.drawCircle(cx, cy, r * 0.34f, paint); paint.shader = null
        }
        // Deterministic micro-particles in four depth planes. Spark tails
        // are sparse, with alpha and radius driven by actual recognition RMS.
        for((i,p) in particles.withIndex()) {
            val a=(p.angle+elapsed*p.velocity*(0.7f+energy))*Math.PI/180.0
            val twinkle=(0.5f+0.5f*sin(elapsed*(2.4+p.brightness*4)+p.phase)).toFloat()
            val rr=r*(p.radius+sin(elapsed*1.8f+p.phase)*0.012f)
            val x=cx+cos(a).toFloat()*rr; val y=cy+sin(a).toFloat()*rr
            val s=(r*p.size*(0.86f+energy*0.22f)).coerceAtLeast(0.42f)
            paint.style=Paint.Style.FILL; paint.color=when(p.hue){0->ice;1->cyan;else->azure}
            paint.alpha=((32+118*twinkle)*p.brightness*energy).toInt().coerceIn(0,210)
            canvas.drawCircle(x,y,s,paint)
            if(i%21==0 && twinkle>0.62f) {
                paint.alpha=(75+80*energy).toInt().coerceIn(0,185)
                paint.strokeWidth=(s*0.9f).coerceAtLeast(0.5f);paint.strokeCap=Paint.Cap.ROUND
                val tail=r*(0.012f+0.013f*energy);val sign=if(p.velocity>0f)1f else -1f
                canvas.drawLine(x,y,x+sin(a).toFloat()*tail*sign,y-cos(a).toFloat()*tail*sign,paint)
            }
        }
        // Small outward energy packets, strongest on an actual heard utterance.
        if(actualMode!=Mode.IDLE){
            for(i in 0..2){
                val q=(elapsed*(0.48f+amplitude*0.4f)+i/3f)%1f
                val pr=r*(0.19f+q*0.72f)
                arc(canvas,cx,cy,pr,orbit+i*121f,30f+amplitude*40f,r*(0.004f+amplitude*0.003f),cyan,
                    ((1f-q)*(42f+66f*energy+50f*amplitude)).toInt())
            }
        }
        paint.style=Paint.Style.FILL;paint.shader=coreGlow
        paint.alpha=(26+45*energy+42*pulse+75*amplitude).toInt().coerceAtMost(180)
        canvas.drawCircle(cx,cy,r*0.26f,paint);paint.shader=null

        if(isShown&&windowVisibility==VISIBLE){
            if(actualMode==Mode.IDLE)postInvalidateDelayed(33L) else postInvalidateOnAnimation()
        }
    }
    private fun pulseSpeak(t: Float): Float =
        (0.5f + 0.5f * sin(t * 9.0).toFloat()) * 0.22f
    override fun onWindowVisibilityChanged(visibility:Int){
        super.onWindowVisibilityChanged(visibility);lastFrame=0L
        if(visibility==VISIBLE)invalidate()
    }
}
