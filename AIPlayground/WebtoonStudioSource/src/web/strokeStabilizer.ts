import type {DrawingPoint} from '@core/types'

/** A trailing brush tip. Level zero preserves every raw pointer position. */
export function stabilizeStrokePoint(previous:DrawingPoint,target:DrawingPoint,level:number):DrawingPoint{
  if(level<=0)return target
  const follow=1/(1+Math.min(10,level)*.42)
  return {x:previous.x+(target.x-previous.x)*follow,y:previous.y+(target.y-previous.y)*follow}
}
