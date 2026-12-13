import React from 'react'
import {StudioSelect} from './StudioSelect'

const PRESETS=[8,10,12,14,16,18,20,22,24,26,28,32,36,40,42,44,48,56,64,72,80,96,120,144,160,200]

export function FontSizeSelect({value,onChange,label}:{value:number;onChange:(value:number)=>void;label:string}){
  const sizes=PRESETS.includes(value)?PRESETS:[...PRESETS,value].sort((a,b)=>a-b)
  return <StudioSelect aria-label={label} value={value} onChange={event=>onChange(Number(event.target.value))}>{sizes.map(size=><option key={size} value={size}>{size}px</option>)}</StudioSelect>
}
