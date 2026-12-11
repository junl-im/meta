import React,{useEffect,useRef,useState} from 'react'

type Props={
  label:string
  value:number
  display:string
  rangeText?:string
  min:number
  max:number
  step?:number
  disabled?:boolean
  className?:string
  onChange:(value:number)=>void
}

export function RangeDial({label,value,display,rangeText,min,max,step=1,disabled,className='',onChange}:Props){
  const [active,setActive]=useState(false)
  const root=useRef<HTMLDivElement>(null)
  const progress=Math.max(0,Math.min(100,(value-min)/(max-min||1)*100))
  const drag=useRef<number|null>(null)
  const updateFromPointer=(clientX:number)=>{
    const track=root.current?.querySelector<HTMLElement>('.web-range-track')
    if(!track)return
    const rect=track.getBoundingClientRect(),ratio=Math.max(0,Math.min(1,(clientX-rect.left-12.5)/Math.max(1,rect.width-25)))
    onChange(Math.max(min,Math.min(max,Math.round((min+ratio*(max-min))/step)*step)))
  }
  useEffect(()=>{
    if(!active)return
    const closeOutside=(event:PointerEvent)=>{if(!root.current?.contains(event.target as Node))setActive(false)}
    const closeEscape=(event:KeyboardEvent)=>{if(event.key==='Escape')setActive(false)}
    document.addEventListener('pointerdown',closeOutside)
    document.addEventListener('keydown',closeEscape)
    return()=>{document.removeEventListener('pointerdown',closeOutside);document.removeEventListener('keydown',closeEscape)}
  },[active])
  return <div ref={root} className={`web-range-control ${className}`} data-active={active}>
    <span className="web-range-name">{label}</span><output>{display}</output><small>{rangeText||`${min}–${max}`}</small>
    <div className="web-range-track" style={{'--range-progress':`${progress}%`} as React.CSSProperties}>
      <input type="range" aria-label={label} min={min} max={max} step={step} value={value} disabled={disabled||!active} onChange={event=>onChange(Number(event.target.value))}/>
      <button type="button" className="web-range-dial" aria-label={`${label} 조절`} aria-pressed={active} disabled={disabled} style={{left:`calc(12.5px + ${progress}% - ${progress*0.25}px)`}} onPointerDown={event=>{if(event.button!==0)return;event.preventDefault();drag.current=event.pointerId;event.currentTarget.setPointerCapture(event.pointerId);setActive(true)}} onPointerMove={event=>{if(drag.current===event.pointerId)updateFromPointer(event.clientX)}} onPointerUp={event=>{if(drag.current!==event.pointerId)return;drag.current=null;updateFromPointer(event.clientX)}} onPointerCancel={()=>{drag.current=null}} onClick={()=>setActive(true)}><span aria-hidden="true">|||</span></button>
    </div>
  </div>
}
