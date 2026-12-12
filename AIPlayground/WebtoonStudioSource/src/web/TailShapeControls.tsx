import type {BubbleElement} from '@core/types'
import {bubbleHasTail} from '@core/bubbleTail'
import {RangeDial} from './RangeDial'

export function TailShapeControls({bubble,onChange,onStyleChange}:{bubble:BubbleElement;onChange:(key:'tailWidth'|'tailCurve',value:number)=>void;onStyleChange:(style:NonNullable<BubbleElement['tailStyle']>)=>void}){
  if(bubble.kind==='thought'||!bubbleHasTail(bubble.kind))return null
  const limit=Math.max(12,Math.round(Math.min(bubble.w*.35,Math.max(12,(bubble.tailY??bubble.h+35)-bubble.h)*.65)))
  return <div className="web-tail-shape" aria-label="말풍선 꼬리 모양">
    <div className="web-tail-style" role="group" aria-label="말꼬리 선 모양">{(['straight','curved','kink'] as const).map(style=><button key={style} type="button" aria-pressed={(bubble.tailStyle||'curved')===style} disabled={bubble.locked} onClick={()=>onStyleChange(style)}>{style==='straight'?'직선':style==='curved'?'휘어짐':'꺾임'}</button>)}</div>
    <RangeDial key={bubble.id+'tail-width'} label="꼬리 폭" display={Math.round(bubble.tailWidth??48)+'px'} rangeText={`8–${Math.max(120,Math.ceil(bubble.w/2))}px`} min={8} max={Math.max(120,Math.ceil(bubble.w/2))} step={2} disabled={bubble.locked} value={bubble.tailWidth??48} onChange={value=>onChange('tailWidth',value)}/>
    {bubble.tailStyle!=='straight'&&<RangeDial key={bubble.id+'tail-curve'} label={bubble.tailStyle==='kink'?'꼬리 꺾임':'꼬리 휘어짐'} display={String(Math.round(bubble.tailCurve??0))} rangeText={`${-limit}–${limit}`} min={-limit} max={limit} step={2} disabled={bubble.locked} value={Math.max(-limit,Math.min(limit,bubble.tailCurve??0))} onChange={value=>onChange('tailCurve',value)}/>}
  </div>
}
