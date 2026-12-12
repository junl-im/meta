import React,{useRef,useState} from 'react'

const DEFAULT_COLORS=['#172b36','#ffffff','#000000','#e94658','#ffae35','#ffe13b','#279b83','#477ec7']

export function QuickColorPicker({value,onChange,label,colors=DEFAULT_COLORS,disabled=false}:{value:string;onChange:(color:string)=>void;label:string;colors?:string[];disabled?:boolean}){
  const trigger=useRef<HTMLButtonElement>(null),panel=useRef<HTMLDivElement>(null)
  const [open,setOpen]=useState(false),[hex,setHex]=useState(value)
  const close=()=>{if(panel.current?.matches(':popover-open'))panel.current.hidePopover();setOpen(false)}
  const show=()=>{
    const rect=trigger.current?.getBoundingClientRect(),popup=panel.current
    if(!rect||!popup)return
    const width=Math.min(188,window.innerWidth-16),height=156
    popup.style.left=`${Math.max(8,Math.min(rect.left,window.innerWidth-width-8))}px`
    popup.style.top=`${rect.bottom+height+6>window.innerHeight&&rect.top>height?rect.top-height-5:rect.bottom+5}px`
    popup.style.width=`${width}px`
    setHex(value);popup.showPopover();setOpen(true)
  }
  const pick=(color:string)=>{onChange(color);setHex(color);close()}
  const valid=/^#[0-9a-f]{6}$/i.test(hex)
  return <span className="web-quick-color">
    <button ref={trigger} type="button" className="web-quick-color__trigger" aria-label={label} aria-expanded={open} aria-haspopup="dialog" disabled={disabled} title={value} onClick={()=>open?close():show()}><span style={{background:value}}/></button>
    <div ref={panel} popover="auto" className="web-quick-color__panel" role="dialog" aria-label="색상 선택" onToggle={event=>setOpen((event.currentTarget as HTMLElement).matches(':popover-open'))}>
      <strong>색상 선택</strong><div className="web-quick-color__swatches">{[...new Set([value,...colors,...DEFAULT_COLORS].filter(color=>/^#[0-9a-f]{6}$/i.test(color)))].slice(0,10).map(color=><button type="button" key={color} title={color} aria-label={`색상 ${color}`} aria-pressed={value.toLowerCase()===color.toLowerCase()} style={{background:color}} onClick={()=>pick(color)}/>)}</div>
      <div className="web-quick-color__custom"><input aria-label="색상 코드" value={hex} maxLength={7} onChange={event=>setHex(event.target.value)} onKeyDown={event=>{if(event.key==='Enter'&&valid)pick(hex)}}/><button type="button" disabled={!valid} onClick={()=>pick(hex)}>적용</button></div>
    </div>
  </span>
}
