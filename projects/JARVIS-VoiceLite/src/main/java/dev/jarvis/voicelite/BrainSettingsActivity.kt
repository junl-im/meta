package dev.jarvis.voicelite

import android.app.Activity
import android.content.Intent
import android.content.ClipData
import android.content.ClipboardManager
import android.content.res.ColorStateList
import android.graphics.Color
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.Gravity
import android.view.View
import android.widget.*

/** Compact, reactor-styled settings. Only the selected brain's controls are shown. */
class BrainSettingsActivity : Activity() {
    private val main=Handler(Looper.getMainLooper())
    private lateinit var body:LinearLayout
    private lateinit var assistant:Button
    private lateinit var note:TextView
    private lateinit var signIn:Button
    private lateinit var test:Button
    private lateinit var extra:Button
    private lateinit var providerRows:LinearLayout
    private var testing=false
    private var testResult=""
    private var selected=JarvisBrain.Provider.LOCAL
    private var lastState=""
    private fun dp(v:Int)=HudUi.dp(this,v)
    private val tick=object:Runnable{
        override fun run(){if(isFinishing||isDestroyed)return;refresh();main.postDelayed(this,500)}
    }
    override fun onCreate(savedInstanceState:Bundle?){
        super.onCreate(savedInstanceState)
        window.setBackgroundDrawable(android.graphics.drawable.ColorDrawable(Color.TRANSPARENT))
        body=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL;setPadding(dp(16),dp(15),dp(16),dp(14))}
        val header=LinearLayout(this).apply{gravity=Gravity.CENTER_VERTICAL;orientation=LinearLayout.HORIZONTAL}
        val title=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL}
        title.addView(HudUi.text(this,"자비스 설정",21f,HudUi.cyan,true))
        title.addView(HudUi.text(this,"GOMFOX  /  CONTROL",9f,HudUi.muted).apply{letterSpacing=.15f;setPadding(0,dp(4),0,0)})
        header.addView(title,LinearLayout.LayoutParams(0,-2,1f))
        header.addView(HudUi.button(this,"×"){finish()}.apply{background=null;textSize=24f;contentDescription="설정 닫기"},LinearLayout.LayoutParams(dp(40),dp(40)))
        body.addView(header)
        section("시스템")
        assistant=HudUi.button(this,"기본 어시스턴트 지정",true){AssistantSettings.open(this)}
        body.addView(assistant,HudUi.buttonParams(this))
        body.addView(Switch(this).apply{
            text="백그라운드 반응형 HUD";textSize=13f;setTextColor(HudUi.ice)
            thumbTintList=ColorStateList.valueOf(HudUi.cyan);isChecked=HudPresentation.enabled(this@BrainSettingsActivity)
            setOnCheckedChangeListener{_,on->HudPresentation.setEnabled(this@BrainSettingsActivity,on)}
        },LinearLayout.LayoutParams(-2,dp(42)).apply{gravity=Gravity.CENTER_HORIZONTAL})
        section("음성 이어말하기")
        body.addView(HudUi.text(this,"호출·응답 뒤 호출어 없이 듣는 시간",11f,HudUi.muted))
        val times=LinearLayout(this).apply{orientation=LinearLayout.HORIZONTAL}
        VoiceTiming.options.forEach{sec->
            val b=HudUi.button(this,"${sec}초",VoiceTiming.seconds(this)==sec){
                VoiceTiming.set(this,sec)
                for(i in 0 until times.childCount)(times.getChildAt(i) as Button).background=HudUi.surface(this,VoiceTiming.options[i]==sec)
            }
            times.addView(b,LinearLayout.LayoutParams(0,dp(40),1f).apply{marginEnd=dp(4);topMargin=dp(7)})
        }
        body.addView(times)
        section("개인 기억")
        body.addView(HudUi.button(this,"기억 관리",false){showMemory()},HudUi.buttonParams(this))
        section("두뇌 선택")
        selected=JarvisBrain.provider(this)
        providerRows=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL}
        body.addView(providerRows)
        drawProviders()
        note=HudUi.text(this,"",12f,HudUi.muted).apply{setPadding(0,dp(9),0,dp(3))}
        body.addView(note)
        signIn=HudUi.button(this,"",true){primaryAction()}
        test=HudUi.button(this,"",false){runTest()}
        extra=HudUi.button(this,"",false){extraAction()}
        listOf(signIn,test,extra).forEach{body.addView(it,HudUi.buttonParams(this))}
        val card=HudUi.CompactScroll(this).apply{addView(body);isFillViewport=false;background=HudUi.surface(this@BrainSettingsActivity,panel=true);clipToOutline=true}
        val outer=FrameLayout(this).apply{setBackgroundColor(0xA0020610.toInt());setOnClickListener{finish()}}
        card.setOnClickListener{}
        outer.addView(card,FrameLayout.LayoutParams((resources.displayMetrics.widthPixels*.84f).toInt().coerceAtMost(dp(430)),-2,Gravity.CENTER))
        setContentView(outer)
        outer.setOnApplyWindowInsetsListener{v,insets->val bars=insets.getInsets(android.view.WindowInsets.Type.systemBars());v.setPadding(0,bars.top,0,bars.bottom);insets}
        if(selected==JarvisBrain.Provider.NANO)QwenBrain.check(this)
        refresh()
    }
    private fun showMemory(){
        val store=JarvisMemoryStore(this)
        HudUi.dialog(this,"개인 기억","기기 안에만 저장됩니다. 앱을 기억시키려면 ‘음악은 앱 이름으로 기억해’라고 말하세요."){box,dialog->
            val entries=store.entries().filter { it.confirmed }
            box.addView(HudUi.text(this,if(entries.isEmpty())"기억한 앱이 없습니다." else entries.joinToString("\n") { "${it.category} · ${it.label} · 실행 ${it.frequency}회" },12f,HudUi.ice))
            entries.forEach { entry ->
                box.addView(HudUi.button(this,"${entry.label} 기억 삭제"){ store.forget(entry.category); dialog.dismiss(); showMemory() },HudUi.buttonParams(this))
            }
            store.candidates().forEach { candidate ->
                box.addView(HudUi.text(this,"자주 쓰는 앱: ${candidate.category} · ${candidate.label} (${candidate.frequency}회)",12f,HudUi.cyan))
                box.addView(HudUi.button(this,"${candidate.label}을(를) ${candidate.category} 앱으로 기억",true){
                    store.confirmCandidate(candidate.category, candidate.packageName); dialog.dismiss(); showMemory()
                },HudUi.buttonParams(this))
            }
            box.addView(HudUi.button(this,if(store.learningEnabled())"자동 학습 끄기" else "자동 학습 켜기"){
                store.setLearningEnabled(!store.learningEnabled()); dialog.dismiss(); showMemory()
            },HudUi.buttonParams(this))
            if(entries.isNotEmpty()) box.addView(HudUi.button(this,"모든 기억 삭제"){ dialog.dismiss()
                HudUi.dialog(this,"모든 기억 삭제","저장된 앱 선호를 모두 삭제할까요?"){confirm,ask->
                    confirm.addView(HudUi.button(this,"삭제",true){store.deleteAll();ask.dismiss()},HudUi.buttonParams(this))
                    confirm.addView(HudUi.button(this,"취소"){ask.dismiss()},HudUi.buttonParams(this))
                }
            },HudUi.buttonParams(this))
            box.addView(HudUi.button(this,"닫기"){dialog.dismiss()},HudUi.buttonParams(this))
        }
    }
    private fun section(value:String){
        body.addView(HudUi.divider(this),LinearLayout.LayoutParams(-1,dp(1)).apply{topMargin=dp(11);bottomMargin=dp(9)})
        body.addView(HudUi.text(this,value,13f,HudUi.cyan,true),LinearLayout.LayoutParams(-1,-2).apply{bottomMargin=dp(5)})
    }
    private fun drawProviders(){
        providerRows.removeAllViews()
        JarvisBrain.Provider.entries.forEach{provider->
            val row=LinearLayout(this).apply{
                orientation=LinearLayout.HORIZONTAL;gravity=Gravity.CENTER_VERTICAL
                setPadding(dp(10),dp(8),dp(10),dp(8));background=HudUi.surface(this@BrainSettingsActivity,selected==provider)
                isClickable=true;isFocusable=true
                setOnClickListener{selected=provider;JarvisBrain.setProvider(this@BrainSettingsActivity,provider);testResult="";lastState="";drawProviders();if(provider==JarvisBrain.Provider.NANO)QwenBrain.check(this@BrainSettingsActivity);refresh()}
            }
            row.addView(HudUi.text(this,if(provider==selected)"◉" else "○",16f,if(provider==selected)HudUi.cyan else HudUi.muted),LinearLayout.LayoutParams(dp(25),-2))
            row.addView(HudUi.text(this,provider.label,13f,HudUi.ice,provider==selected),LinearLayout.LayoutParams(0,-2,1f))
            val tag=when(provider){JarvisBrain.Provider.LOCAL->"즉시";JarvisBrain.Provider.NANO->"기기 내";JarvisBrain.Provider.CHATGPT->"구독";JarvisBrain.Provider.GEMINI_APP->"앱"}
            row.addView(HudUi.text(this,tag,10f,HudUi.muted))
            providerRows.addView(row,LinearLayout.LayoutParams(-1,-2).apply{topMargin=dp(5);marginStart=dp(14);marginEnd=dp(14)})
        }
    }
    private fun refresh(){
        if(!::note.isInitialized)return
        assistant.text=if(AssistantSettings.isSelected(this))"기본 어시스턴트 · 자비스 ✓" else "기본 어시스턴트로 지정"
        val signed=JarvisBrain.isChatGptSignedIn(this)
        val desc=when(selected){
            JarvisBrain.Provider.LOCAL->"준비 완료 · 다운로드 없음\n시간, 날짜, 배터리, 앱 실행, 타이머 등은 무료로 즉시 동작. 일반 AI 질문에는 답하지 않아요."
            JarvisBrain.Provider.NANO->QwenBrain.status+"\nQwen3-0.6B 약 330MB, 모바일 데이터로도 다운로드됩니다. 인터넷 없이 질문할 수 있어요."
            JarvisBrain.Provider.CHATGPT->(if(signed)"계정 인증 저장됨 · 실제 응답 테스트 필요" else "연결 필요")+"\nAPI 키 없이 ChatGPT 계정 사용량을 사용합니다. "+JarvisBrain.signInStatus
            JarvisBrain.Provider.GEMINI_APP->(if(GeminiHandoff.installed(this))"Gemini 앱 설치됨" else "Gemini 웹으로 열기")+"\n질문을 복사해 앱을 엽니다. 직접 붙여넣고 답변은 Gemini에서 확인합니다. 구독 직접 연결은 아닙니다."
        }+(if(testResult.isNotBlank())"\n"+testResult else "")
        if(desc!=lastState){note.text=desc;lastState=desc}
        signIn.visibility=if(selected==JarvisBrain.Provider.LOCAL)View.GONE else View.VISIBLE
        test.visibility=if(selected==JarvisBrain.Provider.CHATGPT||selected==JarvisBrain.Provider.NANO)View.VISIBLE else View.GONE
        extra.visibility=if(selected==JarvisBrain.Provider.CHATGPT&&signed)View.VISIBLE else View.GONE
        signIn.text=when(selected){
            JarvisBrain.Provider.CHATGPT->if(JarvisBrain.signInBusy)"브라우저 승인 처리 중" else if(signed)"계정 다시 연결" else "Continue with ChatGPT"
            JarvisBrain.Provider.NANO->if(QwenBrain.busy)"다운로드 중…" else if(QwenBrain.available)"모델 준비 완료" else "Qwen 모델 다운로드"
            JarvisBrain.Provider.GEMINI_APP->"Gemini 앱 열기 / 확인"
            else->""
        }
        signIn.isEnabled=!testing&&when(selected){JarvisBrain.Provider.CHATGPT->!JarvisBrain.signInBusy;JarvisBrain.Provider.NANO->!QwenBrain.busy;else->true}
        test.text=if(testing)"응답 확인 중…" else "실제 AI 응답 테스트"
        test.isEnabled=!testing&&when(selected){JarvisBrain.Provider.CHATGPT->signed&&!JarvisBrain.signInBusy;JarvisBrain.Provider.NANO->QwenBrain.available&&!QwenBrain.busy;else->false}
        extra.text="ChatGPT 계정 연결 해제";extra.isEnabled=!testing&&!JarvisBrain.signInBusy
    }
    private fun primaryAction(){
        testResult=""
        when(selected){
            JarvisBrain.Provider.CHATGPT->JarvisBrain.startSignIn(this)
            JarvisBrain.Provider.NANO->HudUi.dialog(this,"Qwen 모델 다운로드","약 330MB를 다운로드합니다. 모바일 데이터로도 받을 수 있고, 중단되면 이어받기 됩니다."){box,d->
                box.addView(HudUi.button(this,"다운로드",true){d.dismiss();QwenBrain.download(this)},HudUi.buttonParams(this))
                box.addView(HudUi.button(this,"취소"){d.dismiss()},HudUi.buttonParams(this))
            }
            JarvisBrain.Provider.GEMINI_APP->if(!GeminiHandoff.open(this)){testResult="Gemini를 열 수 없습니다."}
            else->Unit
        }
        refresh()
    }
    private fun extraAction(){
        testing=true;testResult="연결 해제 중…";refresh()
        Thread{JarvisBrain.signOutChatGpt(applicationContext);main.post{testing=false;testResult="";if(!isDestroyed)refresh()}}.start()
    }
    private fun runTest(){
        if(testing)return
        val provider=selected
        testing=true;testResult="실제 AI 응답을 요청하는 중…";refresh()
        Thread{
            val result=when(provider){
                JarvisBrain.Provider.CHATGPT->runCatching{JarvisBrain.decideWithChatGpt(applicationContext,"한국어로 '자비스 연결 테스트 성공'이라고만 답해줘.")?.reply}.getOrNull()
                JarvisBrain.Provider.NANO->QwenBrain.answer(this,"한국어로 '자비스 연결 테스트 성공'이라고만 답해줘.")
                else->null
            }
            val error=if(provider==JarvisBrain.Provider.CHATGPT)JarvisBrain.lastChatError else ""
            main.post{testing=false;if(selected==provider)testResult=if(!result.isNullOrBlank())"응답 수신: "+result.take(100) else "실패: "+error.ifBlank{"응답 없음"};if(!isDestroyed)refresh()}
        }.start()
    }
    override fun onStart(){super.onStart();HudPresentation.screenStarted()}
    override fun onStop(){main.removeCallbacks(tick);HudPresentation.screenStopped();super.onStop()}
    override fun onResume(){super.onResume();main.removeCallbacks(tick);main.post(tick)}
    override fun onPause(){main.removeCallbacks(tick);super.onPause()}
    override fun onDestroy(){main.removeCallbacksAndMessages(null);super.onDestroy()}
}
