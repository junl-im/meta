import React,{useEffect,useRef,useState} from 'react'
import type {BubbleElement,TextElement} from '@core/types'
import {StudioSelect} from './StudioSelect'
import {WEB_TEXT_EFFECTS} from './TextEffectControls'
import {QuickColorPicker} from './QuickColorPicker'
import {textEffectStyle} from './textEffectStyle'

type TextItem=BubbleElement|TextElement
type Setting='text'|'fontSize'|'color'|'fontFamily'|'fontWeight'|'align'|'lineHeight'|'effect'

export function TextQuickPanel({element,onChange,position,onPositionChange}:{element:TextItem;onChange:(setting:Setting,value:string|number)=>void;position:{x:number;y:number}|null;onPositionChange:(position:{x:number;y:number})=>void}){
  const [open,setOpen]=useState(false)
  const root=useRef<HTMLDivElement>(null),drag=useRef<{id:number;x:number;y:number;startX:number;startY:number}|null>(null),moved=useRef(false)
  useEffect(()=>{
    const focus=(event:FocusEvent)=>{if(event.target instanceof HTMLElement&&event.target.closest('.web-element.is-selected .web-inline-text'))setOpen(true)}
    document.addEventListener('focusin',focus)
    return()=>document.removeEventListener('focusin',focus)
  },[])
  useEffect(()=>{
    const floating=root.current
    if(!floating)return
    const update=()=>{
      floating.style.setProperty('--floating-lift','0px')
      if(!open||position)return
      const limit=Math.min(window.visualViewport?.height??innerHeight,document.querySelector('.web-mobile-context')?.getBoundingClientRect().top??innerHeight,document.querySelector('.web-mobile-cutstrip')?.getBoundingClientRect().top??innerHeight,document.querySelector('.web-mobile-nav')?.getBoundingClientRect().top??innerHeight)-8
      floating.style.setProperty('--floating-lift',`${Math.min(0,limit-floating.getBoundingClientRect().bottom)}px`)
    }
    const frame=requestAnimationFrame(update),observer=new ResizeObserver(update)
    observer.observe(floating)
    window.visualViewport?.addEventListener('resize',update);window.addEventListener('resize',update)
    return()=>{cancelAnimationFrame(frame);observer.disconnect();window.visualViewport?.removeEventListener('resize',update);window.removeEventListener('resize',update)}
  },[open,position])
  const down=(event:React.PointerEvent<HTMLButtonElement>)=>{
    if(event.button!==0)return
    const floating=root.current,parent=floating?.parentElement
    if(!floating||!parent)return
    event.preventDefault();moved.current=false
    const a=floating.getBoundingClientRect(),b=parent.getBoundingClientRect()
    drag.current={id:event.pointerId,x:a.left-b.left,y:a.top-b.top,startX:event.clientX,startY:event.clientY}
    event.currentTarget.setPointerCapture(event.pointerId)
  }
  const move=(event:React.PointerEvent<HTMLButtonElement>)=>{
    const d=drag.current,floating=root.current,parent=floating?.parentElement
    if(!d||d.id!==event.pointerId||!floating||!parent)return
    const dx=event.clientX-d.startX,dy=event.clientY-d.startY
    if(Math.hypot(dx,dy)>5)moved.current=true
    if(!moved.current)return
    onPositionChange({x:Math.max(8,Math.min(parent.clientWidth-floating.offsetWidth-8,d.x+dx)),y:Math.max(8,Math.min(parent.clientHeight-floating.offsetHeight-8,d.y+dy))})
  }
  const up=(event:React.PointerEvent<HTMLButtonElement>)=>{if(drag.current?.id===event.pointerId)drag.current=null}
  return <div ref={root} className="web-text-floating" style={position?{left:position.x,top:position.y,right:'auto'}:undefined}>
    <button type="button" className="web-text-trigger" aria-expanded={open} title="눌러 글쓰기 설정 · 끌어서 위치 이동" onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={up} onClick={()=>{if(moved.current){moved.current=false;return}setOpen(value=>!value)}}>✎ {element.type==='bubble'?'말풍선':'텍스트'} 글쓰기</button>
    {open&&<div className="web-text-popover" role="group" aria-label="글쓰기 설정">
      <div className="web-text-head"><button type="button" className="web-text-drag" aria-label="글쓰기 설정창 이동" title="끌어서 위치 이동" onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={up}>⋮⋮ 글쓰기 설정</button><button type="button" aria-label="글쓰기 설정 닫기" onClick={()=>setOpen(false)}>×</button></div>
      <label>내용<textarea aria-label="빠른 글쓰기 내용" style={{fontFamily:element.fontFamily||'sans-serif',fontWeight:element.fontWeight||'600',color:element.color||'#172b36',fontSize:Math.min(18,Math.max(12,(element.fontSize||24)*.65)),textAlign:element.align||(element.type==='bubble'?'center':'left'),lineHeight:element.textEffect?.lineHeight??1.3,...textEffectStyle(element.textEffect,.65)}} value={element.text} onChange={event=>onChange('text',event.target.value)} placeholder="글을 입력하세요"/></label>
      <div className="web-text-row web-text-row--three"><label>크기<input type="number" aria-label="빠른 글씨 크기" min="8" max="200" value={element.fontSize||24} onChange={event=>onChange('fontSize',Math.max(8,Math.min(200,Number(event.target.value)||8)))}/></label><span className="web-text-color-field">글자색<QuickColorPicker label="빠른 글자색" value={element.color||'#172b36'} onChange={color=>onChange('color',color)}/></span><label>줄 간격<StudioSelect aria-label="빠른 줄 간격" value={element.textEffect?.lineHeight??1.3} onChange={event=>onChange('lineHeight',Number(event.target.value))}>{[1,1.2,1.3,1.5,1.8,2].map(value=><option key={value} value={value}>{value}배</option>)}</StudioSelect></label></div>
      <div className="web-text-row"><label>글꼴<StudioSelect aria-label="빠른 글꼴" fontPreview value={element.fontFamily||'sans-serif'} onChange={event=>onChange('fontFamily',event.target.value)}><option value="sans-serif">기본 고딕</option><option value="Jua">주아</option><option value="Poor Story">푸어 스토리</option><option value="Gowun Batang">고운바탕</option><option value="serif">기본 명조</option></StudioSelect></label><label>정렬<StudioSelect aria-label="빠른 글 정렬" value={element.align||(element.type==='bubble'?'center':'left')} onChange={event=>onChange('align',event.target.value)}><option value="left">왼쪽</option><option value="center">가운데</option><option value="right">오른쪽</option></StudioSelect></label></div>
      <div className="web-text-row"><label>글자 효과<StudioSelect aria-label="빠른 글자 효과" value={element.textEffect?.preset||'plain'} onChange={event=>onChange('effect',event.target.value)}>{WEB_TEXT_EFFECTS.map(effect=><option key={effect.id} value={effect.id}>{effect.label}</option>)}</StudioSelect></label><label>굵기<StudioSelect aria-label="빠른 글씨 굵기" value={element.fontWeight||(element.type==='bubble'?'600':'700')} onChange={event=>onChange('fontWeight',event.target.value)}><option value="400">보통</option><option value="600">약간 굵게</option><option value="700">굵게</option><option value="900">아주 굵게</option></StudioSelect></label></div>
    </div>}
  </div>
}
