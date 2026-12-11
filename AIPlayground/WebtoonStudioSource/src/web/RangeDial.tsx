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
  const [open,setOpen]=useState(false)
  const root=useRef<HTMLDivElement>(null)
  useEffect(()=>{
    if(!open)return
    const closeOutside=(event:MouseEvent)=>{if(!root.current?.contains(event.target as Node))setOpen(false)}
    const closeEscape=(event:KeyboardEvent)=>{if(event.key==='Escape'){setOpen(false);root.current?.querySelector<HTMLButtonElement>('.web-range-dial')?.focus()}}
    document.addEventListener('click',closeOutside)
    document.addEventListener('keydown',closeEscape)
    return()=>{document.removeEventListener('click',closeOutside);document.removeEventListener('keydown',closeEscape)}
  },[open])
  return <div ref={root} className={`web-range-control ${className}`}>
    <span className="web-range-name">{label}</span><output>{display}</output>
    <button type="button" className="web-range-dial" aria-label={`${label} 조절`} aria-expanded={open} disabled={disabled} onClick={()=>setOpen(current=>!current)}><span aria-hidden="true">◉</span></button>
    {open&&<div className="web-range-panel"><input type="range" aria-label={label} min={min} max={max} step={step} value={value} disabled={disabled} onChange={event=>onChange(Number(event.target.value))}/><span>{rangeText||`${min}–${max}`}</span></div>}
  </div>
}
