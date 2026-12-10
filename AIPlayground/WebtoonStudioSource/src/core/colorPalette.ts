export const DEFAULT_PALETTE=['#263b47','#ffffff','#111111','#d94452','#f4aa42','#f5df80','#3c9c85','#507ec3']
const colorPattern=/^#[0-9a-fA-F]{6}$/
export function sanitizePalette(value:unknown,limit=8):string[]{
  if(!Array.isArray(value))return []
  return [...new Set(value.filter((item):item is string=>typeof item==='string'&&colorPattern.test(item)).map(item=>item.toLowerCase()))].slice(0,limit)
}
export function recentWithColor(colors:readonly string[],color:string):string[]{
  return sanitizePalette([color,...colors],8)
}
