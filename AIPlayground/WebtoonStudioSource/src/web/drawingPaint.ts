import type {DrawingElement,DrawingPoint} from '@core/types'
import {getStroke} from 'perfect-freehand'
export type BrushKind=NonNullable<DrawingElement['brush']>
export function paintDrawing(ctx:CanvasRenderingContext2D,points:DrawingPoint[],stroke:string,width:number,brush:BrushKind='pen',opacity=1,scale=1){
  if(!points.length)return
  ctx.save();ctx.strokeStyle=stroke;ctx.fillStyle=stroke;ctx.lineWidth=width;ctx.lineCap='round';ctx.lineJoin='round'
  ctx.globalAlpha=Math.max(0,Math.min(1,Number.isFinite(opacity)?opacity:1))
  if(brush==='ink'){
    const outline=getStroke(points.map(p=>[p.x,p.y]),{size:width,thinning:0,smoothing:.65,streamline:.35,simulatePressure:false,last:true})
    if(outline.length){ctx.beginPath();outline.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.closePath();ctx.fill()}
    ctx.restore();return
  }
  if(brush==='pencil')ctx.setLineDash([2,1])
  if(brush==='watercolor')ctx.filter=`blur(${1.2*scale}px)`
  if(points.length===1){ctx.beginPath();ctx.arc(points[0].x,points[0].y,width/2,0,Math.PI*2);ctx.fill()}
  else{ctx.beginPath();points.forEach((p,i)=>i?ctx.lineTo(p.x,p.y):ctx.moveTo(p.x,p.y));ctx.stroke()}
  ctx.restore()
}
