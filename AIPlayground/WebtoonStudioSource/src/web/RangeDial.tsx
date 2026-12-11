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
      {!active&&<button type="button" className="web-range-dial" aria-label={`${label} 조절`} disabled={disabled} style={{left:`calc(12.5px + ${progress}% - ${progress*0.25}px)`}} onClick={()=>{setActive(true);requestAnimationFrame(()=>root.current?.querySelector<HTMLInputElement>('input[type=range]')?.focus())}}><span aria-hidden="true">|||</span></button>}
    </div>
  </div>
}
