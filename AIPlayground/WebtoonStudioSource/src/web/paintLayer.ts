import type {DrawingElement} from '@core/types'
import {paintDrawing} from './drawingPaint'

// A paint layer must be drawn on its own transparent surface. source-atop then
// confines an alpha-locked stroke to pixels already painted on that layer.
export function paintLayerStrokes(ctx:CanvasRenderingContext2D,layer:DrawingElement,scale:number){
  if(layer.points.length)paintDrawing(ctx,layer.points,layer.stroke,layer.strokeWidth,layer.brush||'pen',layer.opacity??1,scale)
  for(const stroke of layer.strokes||[]){
    ctx.save()
    if(stroke.alphaLocked)ctx.globalCompositeOperation='source-atop'
    paintDrawing(ctx,stroke.points,stroke.stroke,stroke.strokeWidth,stroke.brush,stroke.opacity,scale)
    ctx.restore()
  }
}

export function drawPaintLayer(canvas:HTMLCanvasElement,layer:DrawingElement,zoom:number){
  const width=layer.w*zoom,height=layer.h*zoom
  const dpr=Math.min(devicePixelRatio||1,2,8192/Math.max(1,width),8192/Math.max(1,height),Math.sqrt(4000000/Math.max(1,width*height)))
  canvas.style.width=width+'px';canvas.style.height=height+'px'
  canvas.width=Math.max(1,Math.ceil(width*dpr));canvas.height=Math.max(1,Math.ceil(height*dpr))
  const ctx=canvas.getContext('2d');if(!ctx)return
  ctx.setTransform(zoom*dpr,0,0,zoom*dpr,0,0)
  paintLayerStrokes(ctx,layer,zoom*dpr)
}
