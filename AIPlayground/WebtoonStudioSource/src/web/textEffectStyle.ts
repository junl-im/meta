import type {CSSProperties} from 'react'
import type {TextEffect} from '@core/types'

export function textEffectStyle(effect:TextEffect|undefined,zoom:number):CSSProperties{
  if(!effect)return{}
  const outline=Math.min(12,Math.max(0,effect.outlineWidth||0))
  const shadow=Math.min(24,Math.max(0,effect.shadowSize||0))
  // CSS text strokes cover the fill of small Hangul glyphs at editor zoom.
  // Text shadows paint behind the glyph, like the PNG renderer's stroke-then-fill order.
  const radius=outline*zoom/2,color=effect.outlineColor||'#111111'
  const edge=radius?[[1,0],[-1,0],[0,1],[0,-1],[.707,.707],[-.707,.707],[.707,-.707],[-.707,-.707]].map(([x,y])=>`${x*radius}px ${y*radius}px 0 ${color}`):[]
  if(shadow)edge.push(`0 ${effect.glow?0:Math.max(1,shadow*.25)*zoom}px ${shadow*zoom}px ${effect.shadowColor||'#222222'}`)
  return{
    textShadow:edge.length?edge.join(', '):undefined,
    letterSpacing:effect.letterSpacing?`${effect.letterSpacing*zoom}px`:undefined,
    fontStyle:effect.slant?'italic':undefined
  }
}
