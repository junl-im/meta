import React from 'react'
import {sanitizePalette} from '@core/colorPalette'

type Props={current:string;pinned:readonly string[];recent:readonly string[];documentColors:readonly string[];onPick:(color:string)=>void;onPin:()=>void;onMessage:(message:string)=>void}
export function ColorPalette({current,pinned,recent,documentColors,onPick,onPin,onMessage}:Props){
  const canSample=typeof window!=='undefined'&&'EyeDropper' in window
  const groups=[['원고 팔레트',pinned],['최근 사용',recent],['원고에서 사용',documentColors]] as const
  const sample=async()=>{
    if(!canSample)return
    try{
      const EyeDropper=(window as unknown as {EyeDropper:new()=>{open:()=>Promise<{sRGBHex:string}>}}).EyeDropper
      const result=await new EyeDropper().open()
      onPick(result.sRGBHex)
    }catch(error){if(!(error instanceof DOMException&&error.name==='AbortError'))onMessage('화면에서 색을 고르지 못했습니다. 원고 색상 버튼을 사용해 주세요.')}
  }
  return <div className="web-color-palette" aria-label="공통 색상 팔레트">
    <div className="web-color-palette__heading"><strong>색상 팔레트</strong><button type="button" onClick={onPin} title="현재 색을 원고 팔레트에 저장">현재 색 저장</button><button type="button" disabled={!canSample} title={canSample?'화면에서 색 고르기':'이 브라우저는 화면 스포이드를 지원하지 않습니다'} onClick={sample}>스포이드</button></div>
    {groups.map(([label,colors])=>{const values=sanitizePalette(colors,8);return values.length?<div className="web-color-palette__group" key={label}><span>{label}</span><div>{values.map(color=><button key={color} type="button" className="web-color-swatch" aria-label={`${label} ${color}`} aria-pressed={current.toLowerCase()===color} title={color} style={{background:color}} onClick={()=>onPick(color)}/>)}</div></div>:null})}
  </div>
}
