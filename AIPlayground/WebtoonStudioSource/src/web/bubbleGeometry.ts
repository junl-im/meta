import type {BubbleElement} from '@core/types'

type Point={x:number;y:number}

export function bubbleTailPoint(e:Pick<BubbleElement,'w'|'h'|'tailX'|'tailY'>):Point{
  const x=Number.isFinite(e.tailX)?e.tailX!:e.w*.65
  const y=Number.isFinite(e.tailY)?e.tailY!:e.h+35
  // Keep the tip outside the bubble, including its top and side edges.
  if(x>=0&&x<=e.w&&y>=0&&y<=e.h)return{x,y:e.h+12}
  if(y<0)return{x:Math.max(0,Math.min(e.w,x)),y:Math.min(-12,y)}
  if(x<0)return{x:Math.min(-12,x),y:Math.max(0,Math.min(e.h,y))}
  if(x>e.w)return{x:Math.max(e.w+12,x),y:Math.max(0,Math.min(e.h,y))}
  return{x:Math.max(0,Math.min(e.w,x)),y:Math.max(e.h+12,y)}
}

export function resizedBubbleTail(e:Pick<BubbleElement,'w'|'h'|'tailX'|'tailY'>,w:number,h:number):Point{
  const tail=bubbleTailPoint(e)
  return{
    x:tail.x<0?Math.min(-12,tail.x*w/e.w):tail.x>e.w?Math.max(w+12,tail.x*w/e.w):tail.x*w/e.w,
    y:tail.y<0?Math.min(-12,tail.y*h/e.h):tail.y>e.h?Math.max(h+12,tail.y*h/e.h):tail.y*h/e.h
  }
}

export function bubbleTailLength(e:Pick<BubbleElement,'w'|'h'|'tailX'|'tailY'>):number{
  const tip=bubbleTailPoint(e)
  if(tip.y<0)return -tip.y
  if(tip.x<0)return -tip.x
  if(tip.x>e.w)return tip.x-e.w
  return tip.y-e.h
}

export function resizedBubbleTailLength(e:Pick<BubbleElement,'w'|'h'|'tailX'|'tailY'>,length:number):Point{
  const tip=bubbleTailPoint(e),next=Math.max(12,Math.min(300,Math.round(length)))
  if(tip.y<0)return{x:tip.x,y:-next}
  if(tip.x<0)return{x:-next,y:tip.y}
  if(tip.x>e.w)return{x:e.w+next,y:tip.y}
  return{x:tip.x,y:e.h+next}
}
