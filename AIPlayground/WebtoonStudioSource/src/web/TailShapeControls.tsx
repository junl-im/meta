import type {BubbleElement} from '@core/types'
import {bubbleHasTail} from '@core/bubbleTail'
import {RangeDial} from './RangeDial'

export function TailShapeControls({bubble,onChange}:{bubble:BubbleElement;onChange:(key:'tailWidth'|'tailCurve',value:number)=>void}){
  if(bubble.kind==='thought'||!bubbleHasTail(bubble.kind))return null
  const limit=Math.max(12,Math.round(Math.min(bubble.w*.35,Math.max(12,(bubble.tailY??bubble.h+35)-bubble.h)*.65)))
  return <div className="web-tail-shape" aria-label="말풍선 꼬리 모양">
    <RangeDial key={bubble.id+'tail-width'} label="꼬리 폭" display={Math.round(bubble.tailWidth??48)+'px'} rangeText={`8–${Math.max(120,Math.ceil(bubble.w/2))}px`} min={8} max={Math.max(120,Math.ceil(bubble.w/2))} step={2} disabled={bubble.locked} value={bubble.tailWidth??48} onChange={value=>onChange('tailWidth',value)}/>
    <RangeDial key={bubble.id+'tail-curve'} label="꼬리 휘어짐" display={String(Math.round(bubble.tailCurve??0))} rangeText={`${-limit}–${limit}`} min={-limit} max={limit} step={2} disabled={bubble.locked} value={Math.max(-limit,Math.min(limit,bubble.tailCurve??0))} onChange={value=>onChange('tailCurve',value)}/>
  </div>
}
