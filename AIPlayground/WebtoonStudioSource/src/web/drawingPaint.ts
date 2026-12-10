import type {DrawingElement,DrawingPoint} from '@core/types'
import {getStroke} from 'perfect-freehand'
export type BrushKind=NonNullable<DrawingElement['brush']>
export function brushPadding(width:number,brush:BrushKind):number{
  return brush==='watercolor'?width*2.2+2:brush==='marker'?width+2:width/2+2
}
export function paintDrawing(ctx:CanvasRenderingContext2D,points:DrawingPoint[],stroke:string,width:number,brush:BrushKind='pen',opacity=1,scale=1){
  if(!points.length)return
  ctx.save();ctx.strokeStyle=stroke;ctx.fillStyle=stroke;ctx.lineWidth=width;ctx.lineCap='round';ctx.lineJoin='round'
  const alpha=Math.max(0,Math.min(1,Number.isFinite(opacity)?opacity:1))
  ctx.globalAlpha=alpha
  if(brush==='ink'){
    const outline=getStroke(points.map(p=>[p.x,p.y]),{size:width,thinning:.55,smoothing:.7,streamline:.4,simulatePressure:true,last:true,start:{taper:width*1.8},end:{taper:width*1.8}})
    if(outline.length){ctx.beginPath();outline.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.closePath();ctx.fill()}
    ctx.restore();return
  }
  const trace=()=>{ctx.beginPath();points.forEach((p,i)=>i?ctx.lineTo(p.x,p.y):ctx.moveTo(p.x,p.y))}
  if(brush==='pencil'){
    ctx.globalAlpha=alpha*.72;ctx.lineWidth=Math.max(.8,width*.68);ctx.setLineDash([Math.max(1,width*.65),Math.max(.8,width*.28)])
    if(points.length===1){ctx.beginPath();ctx.arc(points[0].x,points[0].y,Math.max(.5,width*.32),0,Math.PI*2);ctx.fill()}else{trace();ctx.stroke()}
    ctx.setLineDash([]);ctx.globalAlpha=alpha*.25;ctx.lineWidth=Math.max(.5,width*.22)
    if(points.length>1){ctx.translate(.45,-.35);trace();ctx.stroke()}
  }else if(brush==='marker'){
    ctx.globalAlpha=alpha*.5;ctx.lineWidth=width*1.8;ctx.lineCap='square'
    if(points.length===1)ctx.fillRect(points[0].x-width*.9,points[0].y-width*.9,width*1.8,width*1.8)
    else{trace();ctx.stroke()}
  }else if(brush==='watercolor'){
    ctx.globalAlpha=alpha*.18;ctx.lineWidth=width*2.1;ctx.shadowColor=stroke;ctx.shadowBlur=Math.max(1.5,width*.8*scale)
    if(points.length===1){ctx.beginPath();ctx.arc(points[0].x,points[0].y,width,0,Math.PI*2);ctx.fill()}else{trace();ctx.stroke()}
    ctx.shadowBlur=0;ctx.globalAlpha=alpha*.3;ctx.lineWidth=width*1.15
    if(points.length===1){ctx.beginPath();ctx.arc(points[0].x,points[0].y,width*.56,0,Math.PI*2);ctx.fill()}else{trace();ctx.stroke()}
  }else if(points.length===1){ctx.beginPath();ctx.arc(points[0].x,points[0].y,width/2,0,Math.PI*2);ctx.fill()}
  else{trace();ctx.stroke()}
  ctx.restore()
}
