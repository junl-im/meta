import type {PanelElement} from '@core/types'
type Point={x:number;y:number}
export function panelPolygon(panel:PanelElement):Point[]|null{
  const shapes:Record<string,number[][]>={diamond:[[.5,0],[1,.5],[.5,1],[0,.5]],hexagon:[[.2,0],[.8,0],[1,.5],[.8,1],[.2,1],[0,.5]],'slant-left':[[.1,0],[1,0],[.9,1],[0,1]],'slant-right':[[0,0],[.9,0],[1,1],[.1,1]],trapezoid:[[.1,0],[.9,0],[1,1],[0,1]]}
  if(panel.shape==='polygon'){
    const points=panel.clipPoints
    return Array.isArray(points)&&points.length>=3&&points.length<=16&&points.every(p=>p&&Number.isFinite(p.x)&&Number.isFinite(p.y))?points.map(p=>({x:Math.max(0,Math.min(1,p.x)),y:Math.max(0,Math.min(1,p.y))})):null
  }
  return shapes[panel.shape||'']?.map(([x,y])=>({x,y}))||null
}
export function editablePanelPoints(panel:PanelElement):Point[]{
  const points=panelPolygon(panel)
  if(points)return points
  if(panel.shape==='ellipse')return Array.from({length:12},(_,i)=>({x:.5+Math.cos(-Math.PI/2+i*Math.PI/6)*.5,y:.5+Math.sin(-Math.PI/2+i*Math.PI/6)*.5}))
  return [{x:0,y:0},{x:1,y:0},{x:1,y:1},{x:0,y:1}]
}
export function panelClip(panel:PanelElement):string|undefined{
  if(panel.shape==='ellipse')return 'ellipse(50% 50% at 50% 50%)'
  const points=panelPolygon(panel);return points?`polygon(${points.map(p=>`${p.x*100}% ${p.y*100}%`).join(',')})`:undefined
}
export function panelCanvasClip(panel:PanelElement,canvasWidth:number,canvasHeight:number):string{
  const left=panel.x/canvasWidth*100,top=panel.y/canvasHeight*100,right=(canvasWidth-panel.x-panel.w)/canvasWidth*100,bottom=(canvasHeight-panel.y-panel.h)/canvasHeight*100
  if(panel.shape==='ellipse')return `ellipse(${panel.w/canvasWidth*50}% ${panel.h/canvasHeight*50}% at ${(panel.x+panel.w/2)/canvasWidth*100}% ${(panel.y+panel.h/2)/canvasHeight*100}%)`
  const points=panelPolygon(panel)
  if(points)return `polygon(${points.map(p=>`${(panel.x+p.x*panel.w)/canvasWidth*100}% ${(panel.y+p.y*panel.h)/canvasHeight*100}%`).join(',')})`
  return `inset(${top}% ${right}% ${bottom}% ${left}% round ${panel.shape==='rounded'?24:0}px)`
}
export function panelContainsPoint(panel:PanelElement,x:number,y:number):boolean{
  const localX=(x-panel.x)/panel.w,localY=(y-panel.y)/panel.h
  if(localX<0||localX>1||localY<0||localY>1)return false
  if(panel.shape==='ellipse')return ((localX-.5)/.5)**2+((localY-.5)/.5)**2<=1
  const points=panelPolygon(panel)
  if(!points)return true
  let inside=false
  for(let i=0,j=points.length-1;i<points.length;j=i++){
    const a=points[i],b=points[j]
    if((a.y>localY)!==(b.y>localY)&&localX<(b.x-a.x)*(localY-a.y)/(b.y-a.y)+a.x)inside=!inside
  }
  return inside
}
export function panelInnerInset(panel:PanelElement):number{
  const stroke=Math.max(0,panel.strokeWidth??3),inner=Math.max(1,Math.min(20,panel.frameInnerWidth??stroke))
  return Math.min(Math.max(4,panel.frameGap??12)+stroke/2,Math.max(1,Math.min(panel.w,panel.h)/2-inner/2))
}
export function panelImageClip(panel:PanelElement,zoom:number):string|undefined{
  if(panel.frameStyle!=='double'||!panel.frameImageGapHidden)return undefined
  const inset=panelInnerInset(panel),points=panelPolygon(panel)
  if(points)return `polygon(${points.map(p=>`${(inset+p.x*(panel.w-2*inset))/panel.w*100}% ${(inset+p.y*(panel.h-2*inset))/panel.h*100}%`).join(',')})`
  if(panel.shape==='ellipse')return `ellipse(${Math.max(0,(panel.w/2-inset)/panel.w*100)}% ${Math.max(0,(panel.h/2-inset)/panel.h*100)}% at 50% 50%)`
  return `inset(${inset*zoom}px round ${panel.shape==='rounded'?Math.max(0,24-inset)*zoom:0}px)`
}
export function tracePolygon(ctx:CanvasRenderingContext2D,panel:PanelElement,inset=0):boolean{
  const points=panelPolygon(panel);if(!points)return false
  const w=Math.max(1,panel.w-inset*2),h=Math.max(1,panel.h-inset*2)
  ctx.beginPath();points.forEach((p,i)=>i?ctx.lineTo(inset+p.x*w,inset+p.y*h):ctx.moveTo(inset+p.x*w,inset+p.y*h));ctx.closePath();return true
}
export function tracePanelStroke(ctx:CanvasRenderingContext2D,panel:PanelElement,inset:number){
  if(tracePolygon(ctx,panel,inset))return
  const w=Math.max(1,panel.w-inset*2),h=Math.max(1,panel.h-inset*2)
  ctx.beginPath()
  if(panel.shape==='ellipse')ctx.ellipse(panel.w/2,panel.h/2,w/2,h/2,0,0,Math.PI*2)
  else if(panel.shape==='rounded')ctx.roundRect(inset,inset,w,h,Math.max(0,24-inset))
  else ctx.rect(inset,inset,w,h)
  ctx.closePath()
}
export function drawPanelOutline(canvas:HTMLCanvasElement,panel:PanelElement,zoom:number){
  const width=panel.w*zoom,height=panel.h*zoom,dpr=Math.min(devicePixelRatio||1,2,8192/Math.max(1,width),8192/Math.max(1,height),Math.sqrt(4000000/Math.max(1,width*height)))
  canvas.style.width=width+'px';canvas.style.height=height+'px';canvas.width=Math.max(1,Math.ceil(width*dpr));canvas.height=Math.max(1,Math.ceil(height*dpr))
  const ctx=canvas.getContext('2d'),stroke=Math.max(0,panel.strokeWidth??3);if(!ctx||!stroke)return
  ctx.setTransform(zoom*dpr,0,0,zoom*dpr,0,0);ctx.lineJoin='round';ctx.lineWidth=stroke;ctx.strokeStyle=panel.stroke||'#263b47';ctx.globalAlpha=panel.strokeOpacity??1
  if(panelClip(panel)){tracePanelStroke(ctx,panel,stroke/2);ctx.stroke()}
  if(panel.frameStyle==='double'){
    const innerWidth=Math.max(1,Math.min(20,panel.frameInnerWidth??stroke))
    const inset=Math.min(Math.max(4,panel.frameGap??12)+stroke/2,Math.max(1,Math.min(panel.w,panel.h)/2-innerWidth/2))
    ctx.lineWidth=innerWidth;ctx.strokeStyle=panel.frameInnerColor||panel.stroke||'#263b47'
    tracePanelStroke(ctx,panel,inset);ctx.stroke()
  }
}
