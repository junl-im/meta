import {zipSync} from 'fflate'
import type {EditorElement,ProjectV4,TextEffect} from '@core/types'
import {artworkBounds} from '@core/artworkBounds'
import {imageFilterCss} from './imageFilter'
import {drawBubbleShape} from './bubbleShape'
import {tracePolygon,tracePanelStroke,panelInnerInset} from './panelShapes'
import {paintDrawing} from './drawingPaint'
import {paintLayerStrokes} from './paintLayer'
import {paintErasures} from './erasureMask'

const loadImage=(src:string)=>new Promise<HTMLImageElement>((resolve,reject)=>{const image=new Image();image.onload=()=>resolve(image);image.onerror=()=>reject(Error('이미지를 읽지 못했습니다.'));image.src=src})
const canvasBlob=(canvas:HTMLCanvasElement)=>new Promise<Uint8Array>((resolve,reject)=>canvas.toBlob(async blob=>blob?resolve(new Uint8Array(await blob.arrayBuffer())):reject(Error('PNG를 만들지 못했습니다.')),'image/png'))
function drawTextLine(ctx:CanvasRenderingContext2D,text:string,x:number,y:number,effect?:TextEffect){
  ctx.save()
  const outline=Math.min(12,Math.max(0,effect?.outlineWidth||0)),shadow=Math.min(24,Math.max(0,effect?.shadowSize||0))
  if(effect?.letterSpacing&&'letterSpacing'in ctx)ctx.letterSpacing=`${effect.letterSpacing}px`
  if(outline){ctx.lineJoin='round';ctx.lineWidth=outline;ctx.strokeStyle=effect?.outlineColor||'#111111';ctx.strokeText(text,x,y)}
  if(shadow){ctx.shadowColor=effect?.shadowColor||'#222222';ctx.shadowBlur=shadow;ctx.shadowOffsetY=effect?.glow?0:Math.max(1,shadow*.25)}
  ctx.fillText(text,x,y)
  ctx.restore()
}
function textLines(ctx:CanvasRenderingContext2D,text:string,width:number,effect?:TextEffect){
  ctx.save()
  if(effect?.letterSpacing&&'letterSpacing'in ctx)ctx.letterSpacing=`${effect.letterSpacing}px`
  const lines:string[]=[]
  for(const paragraph of text.split('\n')){
    let line=''
    for(const char of paragraph){if(ctx.measureText(line+char).width>width&&line){lines.push(line);line=''}line+=char}
    lines.push(line)
  }
  ctx.restore()
  return lines
}
function wrap(ctx:CanvasRenderingContext2D,text:string,x:number,y:number,width:number,lineHeight:number,effect?:TextEffect){
  textLines(ctx,text,width,effect).forEach((line,index)=>drawTextLine(ctx,line,x,y+index*lineHeight,effect))
}
function panelPath(ctx:CanvasRenderingContext2D,e:Extract<EditorElement,{type:'panel'}>){
  const w=e.w,h=e.h
  if(tracePolygon(ctx,e,Math.max(0,e.strokeWidth??3)/2))return
  ctx.beginPath()
  if(e.shape==='ellipse'){ctx.ellipse(w/2,h/2,w/2,h/2,0,0,Math.PI*2);ctx.closePath();return}
  if(e.shape==='rounded'){
    const r=Math.min(24,w/2,h/2)
    ctx.moveTo(r,0);ctx.lineTo(w-r,0);ctx.quadraticCurveTo(w,0,w,r)
    ctx.lineTo(w,h-r);ctx.quadraticCurveTo(w,h,w-r,h);ctx.lineTo(r,h)
    ctx.quadraticCurveTo(0,h,0,h-r);ctx.lineTo(0,r);ctx.quadraticCurveTo(0,0,r,0)
    ctx.closePath();return
  }
  ctx.rect(0,0,w,h)
}
function drawElement(ctx:CanvasRenderingContext2D,e:EditorElement,images:Map<string,HTMLImageElement>){
  ctx.save();ctx.translate(e.x+e.w/2,e.y+e.h/2);ctx.rotate((e.rotation||0)*Math.PI/180);ctx.translate(-e.w/2,-e.h/2)
  if(e.type==='panel'){
    ctx.fillStyle=e.fill||'#fff';panelPath(ctx,e);ctx.fill()
    const image=e.image?images.get(e.image):null
    if(image){ctx.save();if(e.frameStyle==='double'&&e.frameImageGapHidden)tracePanelStroke(ctx,e,panelInnerInset(e));else panelPath(ctx,e);ctx.clip();const fit=e.imageFit==='contain'?Math.min(e.w/image.width,e.h/image.height):Math.max(e.w/image.width,e.h/image.height),zoom=e.imageTransform?.zoom||1,w=image.width*fit*zoom,h=image.height*fit*zoom;ctx.translate(e.w/2+(e.imageTransform?.offsetX||0),e.h/2+(e.imageTransform?.offsetY||0));if(e.imageTransform?.flipX)ctx.scale(-1,1);ctx.filter=imageFilterCss(e.imageFilter);ctx.drawImage(image,-w/2,-h/2,w,h);ctx.restore()}
    if((e.strokeWidth??3)>0){ctx.strokeStyle=e.stroke||'#262b36';ctx.lineWidth=e.strokeWidth??3;ctx.globalAlpha=e.strokeOpacity??1;ctx.lineJoin='round';panelPath(ctx,e);ctx.stroke();if(e.frameStyle==='double'){const outerWidth=ctx.lineWidth,innerWidth=Math.max(1,Math.min(20,e.frameInnerWidth??outerWidth));const inset=Math.min(Math.max(4,e.frameGap??12)+outerWidth/2,Math.max(1,Math.min(e.w,e.h)/2-innerWidth/2));ctx.lineWidth=innerWidth;ctx.strokeStyle=e.frameInnerColor||e.stroke||'#262b36';tracePanelStroke(ctx,e,inset);ctx.stroke()}}
  }else if(e.type==='bubble'){
    drawBubbleShape(ctx,e)
    ctx.fillStyle=e.color||'#1a2331';ctx.font=`${e.fontWeight||'600'} ${e.fontSize||24}px ${e.fontFamily||'sans-serif'}`;ctx.textBaseline='top';ctx.textAlign=e.align||'center';const lineHeight=(e.fontSize||24)*(e.textEffect?.lineHeight??1.3),lines=textLines(ctx,e.text,e.w-28,e.textEffect),textHeight=(lines.length-1)*lineHeight+(e.fontSize||24);wrap(ctx,e.text,e.align==='left'?14:e.align==='right'?e.w-14:e.w/2,Math.max(12,(e.h-textHeight)/2),e.w-28,lineHeight,e.textEffect)
  }else if(e.type==='text'){ctx.fillStyle=e.color||'#1a2331';ctx.font=`${e.fontWeight||'700'} ${e.fontSize||36}px ${e.fontFamily||'sans-serif'}`;ctx.textBaseline='top';ctx.textAlign=e.align||'left';wrap(ctx,e.text,e.align==='center'?e.w/2:e.align==='right'?e.w-4:4,4,e.w-8,(e.fontSize||36)*(e.textEffect?.lineHeight??1.3),e.textEffect)}
  else if(e.type==='drawing'){const transform=ctx.getTransform(),scale=Math.hypot(transform.a,transform.b);if(e.paintLayer)paintLayerStrokes(ctx,e,scale);else paintDrawing(ctx,e.points,e.stroke,e.strokeWidth,e.brush||'pen',e.opacity??1,scale)}
  ctx.restore()
}
export async function* renderDraftPages(project:ProjectV4,signal?:AbortSignal,trimEmpty=false){
  const images=new Map<string,HTMLImageElement>()
  for(const src of new Set(project.elements.filter(e=>e.type==='panel'&&e.image).map(e=>(e as {image:string}).image)))images.set(src,await loadImage(src))
  const scale=690/project.canvas.width,sourceHeight=Math.max(1,Math.floor(2000/scale)),elements=project.elements.filter(e=>e.visible!==false&&e.type!=='scene'&&!(e.type==='drawing'&&e.paintLayer&&!e.points.length&&!e.strokes?.length)).sort((a,b)=>a.z-b.z).map(element=>{const bounds=artworkBounds(element),stroke=element.type==='drawing'?element.strokeWidth:element.type==='panel'||element.type==='bubble'?(element.strokeWidth??3):0,pad=Math.max(2,Number.isFinite(stroke)?Math.max(0,stroke)/2:0)+(element.type==='drawing'&&element.brush==='watercolor'?4:0);return{element,top:bounds.top-pad,bottom:bounds.bottom+pad}})
  const exportHeight=trimEmpty&&elements.length?Math.min(project.canvas.height,Math.max(1,Math.ceil(Math.max(...elements.map(item=>item.bottom))+20))):project.canvas.height
  let part=0
  for(let start=0;start<exportHeight;start+=sourceHeight){if(signal?.aborted)return;if(start>0)await new Promise<void>(resolve=>setTimeout(resolve,0));if(signal?.aborted)return;const end=Math.min(exportHeight,start+sourceHeight),canvas=document.createElement('canvas');canvas.width=690;canvas.height=Math.ceil((end-start)*scale);const ctx=canvas.getContext('2d');if(!ctx)throw Error('브라우저 캔버스를 사용할 수 없습니다.');ctx.fillStyle=project.canvas.background;ctx.fillRect(0,0,canvas.width,canvas.height);ctx.setTransform(scale,0,0,scale,0,-start*scale);for(const item of elements){if(item.bottom<start||item.top>end)continue;const e=item.element
    if(!(e.type==='drawing'&&e.paintLayer)&&!e.erasures?.length&&(e.layerOpacity??1)>=1&&(!e.blendMode||e.blendMode==='normal')){drawElement(ctx,e,images);continue}
    // Render this element separately so erasing never affects the background or another layer.
    const isolated=document.createElement('canvas');isolated.width=canvas.width;isolated.height=canvas.height
    const artwork=isolated.getContext('2d');if(!artwork)throw Error('지우개 효과를 적용하지 못했습니다.')
    artwork.setTransform(scale,0,0,scale,0,-start*scale);drawElement(artwork,e,images)
    if(e.type==='drawing'&&e.clipPanelId){const panel=project.elements.find(item=>item.type==='panel'&&item.id===e.clipPanelId);if(panel?.type==='panel'){artwork.save();artwork.setTransform(scale,0,0,scale,0,-start*scale);artwork.globalCompositeOperation='destination-in';artwork.translate(panel.x,panel.y);panelPath(artwork,panel);artwork.fillStyle='#fff';artwork.fill();artwork.restore()}else{artwork.setTransform(1,0,0,1,0,0);artwork.clearRect(0,0,isolated.width,isolated.height)}}
    if(e.erasures?.length){
      const mask=document.createElement('canvas');mask.width=canvas.width;mask.height=canvas.height
      const maskCtx=mask.getContext('2d');if(!maskCtx)throw Error('지우개 효과를 적용하지 못했습니다.')
      maskCtx.fillStyle='#fff';maskCtx.fillRect(0,0,mask.width,mask.height)
      maskCtx.setTransform(scale,0,0,scale,0,-start*scale);maskCtx.translate(e.x+e.w/2,e.y+e.h/2);maskCtx.rotate((e.rotation||0)*Math.PI/180);maskCtx.translate(-e.w/2,-e.h/2)
      paintErasures(maskCtx,e,scale)
      artwork.setTransform(1,0,0,1,0,0);artwork.globalCompositeOperation='destination-in';artwork.drawImage(mask,0,0)
    }
    ctx.save();ctx.setTransform(1,0,0,1,0,0);ctx.globalAlpha=e.layerOpacity??1;ctx.globalCompositeOperation=e.blendMode&&e.blendMode!=='normal'?e.blendMode:'source-over';ctx.drawImage(isolated,0,0);ctx.restore()
  }const bytes=await canvasBlob(canvas);if(signal?.aborted)return;yield {name:`${String(++part).padStart(3,'0')}.png`,bytes}}
}

export async function exportDraftPng(project:ProjectV4){
  const files:Record<string,Uint8Array>={};for await(const page of renderDraftPages(project))files[page.name]=page.bytes
  return zipSync(files,{level:6})
}
