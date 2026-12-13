import React,{useRef,useState} from 'react'

type Props=Omit<React.SelectHTMLAttributes<HTMLSelectElement>,'onChange'|'children'> & {
  children:React.ReactNode
  fontPreview?:boolean
  onChange:(event:React.ChangeEvent<HTMLSelectElement>)=>void
}
type Choice={value:string;label:string;disabled:boolean}

function choicesFrom(children:React.ReactNode):Choice[]{
  return React.Children.toArray(children).flatMap(child=>{
    if(!React.isValidElement(child))return []
    if(child.type===React.Fragment)return choicesFrom((child.props as {children:React.ReactNode}).children)
    if(child.type!=='option')return []
    const option=child.props as React.OptionHTMLAttributes<HTMLOptionElement>
    const childText=React.Children.toArray(option.children).map(part=>typeof part==='string'||typeof part==='number'?String(part):'').join('')
    const label=String(option.label||childText||option.value||'')
    return [{value:String(option.value??label),label,disabled:!!option.disabled}]
  })
}

export function StudioSelect({children,value,onChange,disabled,className,style,fontPreview=false,...nativeProps}:Props){
  const trigger=useRef<HTMLButtonElement>(null),menu=useRef<HTMLDivElement>(null)
  const [open,setOpen]=useState(false)
  const options=choicesFrom(children),selected=options.find(option=>option.value===String(value))||options[0]
  const close=()=>{if(menu.current?.matches(':popover-open'))menu.current.hidePopover();setOpen(false)}
  const focusOption=(index:number)=>{const items=Array.from(menu.current?.querySelectorAll<HTMLButtonElement>('[role="option"]:not(:disabled)')||[]);items[Math.max(0,Math.min(items.length-1,index))]?.focus()}
  const show=()=>{
    if(disabled)return
    if(open){close();return}
    const rect=trigger.current?.getBoundingClientRect(),panel=menu.current
    if(!rect||!panel)return
    const measure=document.createElement('canvas').getContext('2d')
    const contentWidth=Math.max(0,...options.map(option=>{if(measure)measure.font=`650 12px ${fontPreview?option.value:'Pretendard, "Noto Sans KR", sans-serif'}`;return Math.ceil(measure?.measureText(option.label).width??[...option.label].length*12)}))
    const width=Math.min(window.innerWidth-16,Math.max(54,Math.min(contentWidth+38,254)))
    const below=window.innerHeight-rect.bottom-8,above=rect.top-8
    const desiredHeight=Math.min(300,options.length*40+12)
    const placeAbove=below<Math.min(desiredHeight,180)&&above>below
    const height=Math.min(desiredHeight,Math.max(70,placeAbove?above:below))
    panel.style.width=`${width}px`
    panel.style.maxHeight=`${height}px`
    panel.style.left=`${Math.max(8,Math.min(rect.left,window.innerWidth-width-8))}px`
    panel.style.top=`${placeAbove?Math.max(8,rect.top-height-5):rect.bottom+5}px`
    panel.showPopover();setOpen(true)
    focusOption(Math.max(0,options.findIndex(item=>item.value===String(value))))
  }
  const pick=(option:Choice)=>{
    if(option.disabled)return
    onChange({target:{value:option.value}} as React.ChangeEvent<HTMLSelectElement>)
    close();trigger.current?.focus()
  }
  return <span className={`web-studio-select ${className||''}`} style={style}>
    <select {...nativeProps} value={value} onChange={onChange} disabled={disabled} tabIndex={-1} className="web-studio-select__native">{children}</select>
    <button ref={trigger} type="button" className="web-studio-select__trigger" style={fontPreview?{fontFamily:String(value||'sans-serif')}:undefined} disabled={disabled} aria-haspopup="listbox" aria-expanded={open} aria-label="선택 목록 열기" onClick={show} onKeyDown={event=>{if(['ArrowDown','ArrowUp','Home','End'].includes(event.key)){event.preventDefault();if(!open)show();if(event.key==='Home'||event.key==='End')focusOption(event.key==='Home'?0:options.length-1)}}}><span>{selected?.label||'선택'}</span><i aria-hidden="true"/></button>
    <div ref={menu} popover="auto" className="web-studio-select__menu" role="listbox" aria-label="선택 항목 목록" onToggle={event=>setOpen((event.currentTarget as HTMLElement).matches(':popover-open'))} onKeyDown={event=>{
      const items=Array.from(menu.current?.querySelectorAll<HTMLButtonElement>('[role="option"]:not(:disabled)')||[]),index=items.indexOf(document.activeElement as HTMLButtonElement)
      if(event.key==='ArrowDown'||event.key==='ArrowUp'){event.preventDefault();focusOption(index+(event.key==='ArrowDown'?1:-1))}
      else if(event.key==='Home'||event.key==='End'){event.preventDefault();focusOption(event.key==='Home'?0:items.length-1)}
      else if(event.key==='Escape'){close();trigger.current?.focus()}
    }}>{options.map(option=><button key={option.value} type="button" role="option" style={fontPreview?{fontFamily:option.value}:undefined} aria-selected={option.value===String(value)} disabled={option.disabled} onClick={()=>pick(option)}><span>{option.label}</span></button>)}</div>
  </span>
}
