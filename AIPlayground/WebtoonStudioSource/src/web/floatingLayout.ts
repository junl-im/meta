const LOWER_CONTROLS=['.web-mobile-context','.web-mobile-cutstrip','.web-mobile-nav']

export function fitFloatingPanel(floating:HTMLElement){
  floating.style.setProperty('--floating-lift','0px')
  const visibleControls=LOWER_CONTROLS.map(selector=>document.querySelector<HTMLElement>(selector)).filter((element):element is HTMLElement=>!!element&&element.getClientRects().length>0)
  const limit=Math.min(window.visualViewport?.height??innerHeight,...visibleControls.map(element=>element.getBoundingClientRect().top))-8
  const box=floating.getBoundingClientRect()
  const lift=Math.max(8-box.top,Math.min(0,limit-box.bottom))
  floating.style.setProperty('--floating-lift',`${lift}px`)
}
