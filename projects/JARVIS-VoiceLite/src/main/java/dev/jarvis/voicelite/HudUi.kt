package dev.jarvis.voicelite

import android.app.Activity
import android.app.Dialog
import android.content.Context
import android.content.res.ColorStateList
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.ColorDrawable
import android.graphics.drawable.GradientDrawable
import android.graphics.drawable.RippleDrawable
import android.view.Gravity
import android.view.View
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.ScrollView

/** Unified native reactor UI. Wrap content, no fixed-height settings panels. */
internal object HudUi {
    val ice=0xFFDBF6FF.toInt()
    val cyan=0xFF6EE7FF.toInt()
    val muted=0xFF8DAFC7.toInt()
    fun dp(c:Context,v:Int)=(c.resources.displayMetrics.density*v).toInt()
    fun surface(c:Context, selected:Boolean=false, panel:Boolean=false)=GradientDrawable(
        GradientDrawable.Orientation.TL_BR,
        if(panel) intArrayOf(0xFF0A1C2C.toInt(),0xFF050D18.toInt())
        else if(selected) intArrayOf(0xFF123B4B.toInt(),0xFF0A2237.toInt())
        else intArrayOf(0xFF102233.toInt(),0xFF081522.toInt())
    ).apply{
        cornerRadius=dp(c,if(panel)22 else 14).toFloat()
        setStroke(dp(c,if(panel)2 else 1),if(panel)0xFF43E4FF.toInt() else if(selected)0xFF5AD9EF.toInt() else 0xFF203C51.toInt())
    }
    fun text(c:Context,value:String,size:Float=13f,color:Int=ice,bold:Boolean=false)=TextView(c).apply{
        text=value;textSize=size;setTextColor(color);includeFontPadding=false
        setLineSpacing(dp(c,3).toFloat(),1.0f)
        if(bold)typeface=Typeface.create("sans-serif-medium",Typeface.NORMAL)
    }
    fun button(c:Context,value:String,strong:Boolean=false,click:()->Unit)=Button(c).apply{
        text=value;textSize=13f;isAllCaps=false;setTextColor(if(strong)ice else 0xFFB9D9E9.toInt())
        minHeight=0;minimumHeight=0;minWidth=0;minimumWidth=0
        setPadding(dp(c,16),dp(c,8),dp(c,16),dp(c,8));stateListAnimator=null
        background=RippleDrawable(ColorStateList.valueOf(0x3343E4FF),surface(c,strong),null)
        setOnClickListener{click()}
    }
    fun buttonParams(c:Context)=LinearLayout.LayoutParams(-2,-2).apply{topMargin=dp(c,8);gravity=Gravity.CENTER_HORIZONTAL}
    fun divider(c:Context)=View(c).apply{setBackgroundColor(0xFF1B3C50.toInt())}
    fun dialog(a:Activity,title:String,message:String,contents:(LinearLayout,Dialog)->Unit){
        val d=Dialog(a)
        val box=LinearLayout(a).apply{orientation=LinearLayout.VERTICAL;setPadding(dp(a,17),dp(a,17),dp(a,17),dp(a,14));background=surface(a,panel=true)}
        box.addView(text(a,"◉  "+title,19f,cyan,true))
        if(message.isNotBlank())box.addView(text(a,message,13f,muted).apply{setPadding(0,dp(a,9),0,dp(a,5))})
        contents(box,d)
        d.setContentView(box);d.setCanceledOnTouchOutside(true)
        d.window?.setBackgroundDrawable(ColorDrawable(Color.TRANSPARENT))
        d.window?.setDimAmount(.58f)
        if(!a.isFinishing&&!a.isDestroyed){d.show();d.window?.setLayout((a.resources.displayMetrics.widthPixels*.82f).toInt().coerceAtMost(dp(a,420)),-2);d.window?.setGravity(Gravity.CENTER)}
    }
    class CompactScroll(c:Context):ScrollView(c){
        override fun onMeasure(w:Int,h:Int){
            val cap=(resources.displayMetrics.heightPixels*.86f).toInt()
            super.onMeasure(w,MeasureSpec.makeMeasureSpec(minOf(cap,MeasureSpec.getSize(h).takeIf{it>0}?:cap),MeasureSpec.AT_MOST))
        }
    }
}
