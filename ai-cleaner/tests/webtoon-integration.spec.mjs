import {test,expect} from '@playwright/test';
import fs from 'node:fs';
import {inflateRawSync} from 'node:zlib';

const playground=process.env.AI_CLEANER_TEST_URL||'http://127.0.0.1:4173/ai-cleaner/';
const studio=new URL('../AIPlayground/WebtoonStudio/',playground).href;
function pngPagesFromZip(bytes){
  let offset=0;const pages=new Map();
  while(offset+30<=bytes.length&&bytes.readUInt32LE(offset)===0x04034b50){
    const method=bytes.readUInt16LE(offset+8),size=bytes.readUInt32LE(offset+18),nameSize=bytes.readUInt16LE(offset+26),extraSize=bytes.readUInt16LE(offset+28);
    const name=bytes.subarray(offset+30,offset+30+nameSize).toString(),start=offset+30+nameSize+extraSize,end=start+size;
    if(name.endsWith('.png'))pages.set(name,method===8?inflateRawSync(bytes.subarray(start,end)):bytes.subarray(start,end));
    offset=end;
  }
  if(!pages.size)throw Error('PNG page missing from export ZIP');
  return pages;
}
const firstPngFromZip=bytes=>pngPagesFromZip(bytes).values().next().value;
test('desktop sidebar toggles categories and reveals newly added artwork',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  const navigation=page.getByRole('navigation',{name:'스튜디오 도구'});
  const bubble=navigation.getByRole('button',{name:'말풍선'});
  await bubble.click();
  await expect(page.locator('.web-glass-detail')).toBeVisible();
  await bubble.click();
  await expect(page.locator('.web-glass-detail')).toBeHidden();
  await bubble.click();
  await page.locator('.web-bubble-types button').first().click();
  await expect(page.locator('.web-glass-detail')).toBeHidden();
  await expect(page.locator('.web-element.is-selected')).toBeVisible();
  await navigation.getByRole('button',{name:'그리기'}).click();
  await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  await expect(page.locator('.web-glass-detail')).toBeVisible();
  const center=await page.locator('.web-center').evaluate(node=>({radius:parseFloat(getComputedStyle(node).borderTopLeftRadius),margin:parseFloat(getComputedStyle(node).marginTop)}));
  expect(center.radius).toBeGreaterThanOrEqual(12);
  expect(center.margin).toBeGreaterThanOrEqual(6);
});
test('glass sidebar keeps editing categories and layer panels usable on desktop and mobile',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  const navigation=page.getByRole('navigation',{name:'스튜디오 도구'});
  await expect(navigation).toBeVisible();
  const desktopColumns=async()=>page.locator('.web-body').evaluate(node=>getComputedStyle(node).gridTemplateColumns.split(' ').map(parseFloat));
  const initialColumns=await desktopColumns();
  expect(initialColumns[0]).toBeGreaterThan(180);
  expect(initialColumns[2]).toBeGreaterThan(220);
  await expect(page.getByRole('button',{name:'말풍선 레이어 추가'})).toHaveCount(0);
  await navigation.getByRole('button',{name:'말풍선'}).click();
  await expect(page.locator('.web-glass-detail')).toBeVisible();
  await expect(page.locator('.web-glass-detail').getByRole('button',{name:/말풍선/}).first()).toBeVisible();
  await expect(page.getByRole('searchbox',{name:'도구 찾기'})).toHaveCount(0);
  await page.locator('.web-canvas-scroll').click({position:{x:500,y:400}});
  await expect(page.locator('.web-glass-detail')).toBeHidden();
  await page.getByRole('button',{name:'도구 패널'}).click();
  await expect(navigation).toBeHidden();
  expect((await desktopColumns())[0]).toBe(0);
  await page.getByRole('button',{name:'레이어 패널'}).click();
  await expect(page.locator('.web-glass-layers')).toBeHidden();
  expect((await desktopColumns())[2]).toBe(0);
  await expect(page.locator('.web-center')).toBeVisible();
  await page.getByRole('button',{name:'레이어 패널'}).click();
  await page.getByRole('button',{name:'도구 패널'}).click();
  await expect(navigation).toBeVisible();
  expect((await desktopColumns())[0]).toBeGreaterThan(180);
  await expect(page.getByRole('button',{name:'레이어 패널 닫기'})).toHaveCount(0);
  await page.getByRole('button',{name:'레이어 패널'}).click();
  await expect(page.locator('.web-glass-layers')).toBeHidden();
  expect((await desktopColumns())[2]).toBe(0);
  await page.getByRole('button',{name:'레이어 패널'}).click();
  await expect(page.locator('.web-glass-layers')).toBeVisible();
  expect((await desktopColumns())[2]).toBeGreaterThan(220);
  await page.setViewportSize({width:390,height:844});
  await expect(page.getByRole('button',{name:'도구 열기'})).toBeVisible();
  const toolY=(await page.getByRole('button',{name:'도구 열기'}).boundingBox()).y;
  await page.getByRole('button',{name:'도구 열기'}).click();
  await expect(navigation).toBeVisible();
  expect(Math.abs((await page.locator('.web-glass-tools').boundingBox()).y-toolY)).toBeLessThan(3);
  expect((await page.locator('.web-glass-tools').boundingBox()).width).toBeLessThanOrEqual(190);
  await expect(navigation.getByRole('button',{name:/AI 생성/})).toHaveCount(0);
  await navigation.getByRole('button',{name:'말풍선'}).click();
  expect((await page.locator('.web-glass-detail').boundingBox()).width).toBeLessThanOrEqual(235);
  await expect(page.locator('.web-center')).toBeVisible();
  await page.goBack();
  await expect(navigation).toBeVisible();
  await navigation.getByRole('button',{name:'말풍선'}).click();
  await page.locator('.web-glass-dismiss').click({position:{x:350,y:300}});
  await expect(page.locator('.web-glass-tools')).toBeHidden();
  const layerY=(await page.getByRole('button',{name:'레이어 열기'}).boundingBox()).y;
  await page.getByRole('button',{name:'레이어 열기'}).click();
  await expect(page.locator('.web-glass-layers')).toBeVisible();
  expect(Math.abs((await page.locator('.web-glass-layers').boundingBox()).y-layerY)).toBeLessThan(3);
  expect((await page.locator('.web-glass-layers').boundingBox()).width).toBeLessThanOrEqual(250);
  await expect(page.locator('.web-center')).toBeVisible();
  await page.locator('.web-glass-dismiss').click({position:{x:20,y:300}});
  await page.getByRole('button',{name:'도구 열기'}).click();
  await navigation.getByRole('button',{name:'미리보기'}).click();
  await expect(page.locator('.web-glass-tools')).toBeHidden();
  await expect(page.locator('.web-reader-overlay')).toBeVisible();
  await expect(page.locator('.web-glass-edge-actions')).toBeHidden();
  await expect(page.locator('.web-glass-swipe-hint')).toBeHidden();
  await expect(page.locator('.web-mobile-quick')).toBeHidden();
  await expect(page.locator('.web-mobile-workbench')).toBeHidden();
  await page.goBack();
  await expect(page.locator('.web-reader-overlay')).toBeHidden();
});
test('studio favicon and small tool icons load at desktop and mobile sizes',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  for(const size of ['16x16','32x32','48x48']){
    const href=await page.locator(`link[rel="icon"][sizes="${size}"]`).getAttribute('href');
    expect((await page.request.get(new URL(href,page.url()).href)).ok()).toBeTruthy();
  }
  expect(await page.locator('.web-mark').evaluate(node=>getComputedStyle(node).backgroundImage)).toContain('studio-small-brand');
  expect(await page.locator('.web-tool-icon--eraser').first().evaluate(node=>getComputedStyle(node).backgroundImage)).toContain('tool-eraser');
  expect(await page.locator('.web-tool-icon--soft-eraser').first().evaluate(node=>getComputedStyle(node).backgroundImage)).toContain('tool-soft-eraser');
  await page.setViewportSize({width:390,height:844});
  const quick=page.locator('.web-mobile-quick .web-tool-icon--eraser');
  await expect(quick).toBeVisible();
  expect(await quick.evaluate(node=>getComputedStyle(node).backgroundImage)).toContain('tool-eraser');
});
test('pen and eraser cursors center their target on the application point',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  await page.getByRole('navigation',{name:'스튜디오 도구'}).getByRole('button',{name:'그리기'}).click();
  expect(await page.locator('.web-glass-detail').evaluate(node=>node.scrollWidth<=node.clientWidth+1)).toBeTruthy();
  await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  expect(await page.locator('.web-glass-detail .web-pen-settings').evaluate(node=>node.scrollWidth<=node.clientWidth+1)).toBeTruthy();
  const surface=page.getByLabel('펜 그리기 영역');
  const box=await surface.boundingBox(),x=box.x+120,y=box.y+120;
  await page.mouse.move(x,y);
  const cursor=page.locator('.web-tool-cursor');await expect(cursor).toBeVisible();
  const point=await cursor.boundingBox();
  expect(Math.abs(point.x+point.width/2-x)).toBeLessThan(1);
  expect(Math.abs(point.y+point.height/2-y)).toBeLessThan(1);
  expect(await cursor.evaluate(node=>getComputedStyle(node,'::before').backgroundImage)).toContain('layer-drawing');
  expect(await cursor.evaluate(node=>getComputedStyle(node).backgroundColor)).toBe('rgba(0, 0, 0, 0)');
  await page.getByRole('button',{name:'지우개',exact:true}).click();
  await page.mouse.move(x+20,y+20);
  const erased=await cursor.boundingBox();
  expect(Math.abs(erased.x+erased.width/2-x-20)).toBeLessThan(1);
  expect(await cursor.evaluate(node=>getComputedStyle(node,'::before').backgroundImage)).toContain('tool-eraser');
});
async function setStudioColor(page,label,color){
  await page.getByRole('button',{name:label,exact:true}).click();
  const chooser=page.getByRole('dialog',{name:'색상 선택'});
  await chooser.getByRole('textbox',{name:'색상 코드'}).fill(color);
  await chooser.getByRole('button',{name:'적용'}).click();
}
async function countYellowPixels(page,locator){
  const png=(await locator.screenshot()).toString('base64');
  return page.evaluate(async encoded=>{
    const image=new Image();image.src=`data:image/png;base64,${encoded}`;await image.decode();
    const canvas=document.createElement('canvas');canvas.width=image.width;canvas.height=image.height;
    const context=canvas.getContext('2d');context.drawImage(image,0,0);
    const rgba=context.getImageData(0,0,canvas.width,canvas.height).data;let count=0;
    for(let i=0;i<rgba.length;i+=4)if(rgba[i]>220&&rgba[i+1]>165&&rgba[i+2]<125)count++;
    return count;
  },png);
}

test('bubble writing and pen settings share the same surface treatment',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  const brushBox=await page.locator('.web-brush-popover').boundingBox();
  expect(brushBox.width).toBeLessThanOrEqual(195);
  const brushSelect=await page.locator('.web-brush-popover .web-studio-select__trigger').first().boundingBox();
  expect(brushSelect.width).toBeLessThan(brushBox.width-25);
  const gauge=await page.getByRole('slider',{name:'빠른 도구 굵기'}).boundingBox();
  expect(gauge.width).toBeLessThanOrEqual(165);
  const brush=await page.locator('.web-brush-popover').evaluate(element=>{const css=getComputedStyle(element);return {background:css.backgroundColor,border:css.borderColor,radius:css.borderRadius,shadow:css.boxShadow,blur:css.backdropFilter,padding:css.padding}});
  await page.getByRole('button',{name:'펜 종료'}).first().click();
  await page.getByRole('button',{name:'◯ 말풍선',exact:true}).click();
  await page.locator('.web-text-trigger').click();
  const textBox=await page.locator('.web-text-popover').boundingBox();
  expect(textBox.width).toBeLessThanOrEqual(190);
  const writing=await page.locator('.web-text-popover').evaluate(element=>{const css=getComputedStyle(element);return {background:css.backgroundColor,border:css.borderColor,radius:css.borderRadius,shadow:css.boxShadow,blur:css.backdropFilter,padding:css.padding}});
  expect(writing).toEqual(brush);
});

test('text quick settings preview the font and disappear after deselection',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  await page.getByRole('button',{name:'＋ 글'}).click();
  await page.locator('.web-text-trigger').click();
  await page.getByLabel('빠른 글쓰기 내용').fill('새 글꼴 확인');
  await page.locator('.web-text-popover label').filter({hasText:'정렬'}).locator('.web-studio-select__trigger').click();
  await page.getByRole('listbox').getByRole('option',{name:'오른쪽',exact:true}).click();
  await expect(page.locator('.web-text-content')).toHaveCSS('text-align','right');
  await page.locator('.web-text-popover label').filter({hasText:'글꼴'}).locator('.web-studio-select__trigger').click();
  await page.getByRole('listbox').getByRole('option',{name:'주아',exact:true}).click();
  await expect(page.getByLabel('빠른 글쓰기 내용')).toHaveCSS('font-family',/Jua/);
  await expect(page.getByLabel('선택한 글꼴 미리보기')).toHaveCount(0);
  await page.getByRole('button',{name:'선택 해제'}).click();
  await expect(page.locator('.web-text-floating')).toHaveCount(0);
  await expect(page.locator('.web-layers>div.active')).toHaveCount(0);
});

test('short selection values open compact menus and font size uses choices',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();await page.getByRole('button',{name:'◯ 말풍선',exact:true}).click();
  await page.locator('.web-text-trigger').click();
  const spacing=page.locator('.web-text-popover label').filter({hasText:'줄 간격'}).locator('.web-studio-select__trigger');
  await spacing.click();
  const menu=await page.getByRole('listbox').boundingBox();expect(menu.width).toBeLessThan(120);expect(menu.x).toBeGreaterThanOrEqual(0);expect(menu.x+menu.width).toBeLessThanOrEqual(390);
  await page.getByRole('listbox').getByRole('option',{name:'1.5배'}).click();
  const size=page.getByLabel('빠른 글씨 크기');await expect(size).toHaveValue('24');
  await page.locator('.web-text-popover label').filter({hasText:'크기'}).locator('.web-studio-select__trigger').click();await page.getByRole('listbox').getByRole('option',{name:'8px',exact:true}).click();
  await expect(size).toHaveValue('8');await expect(page.getByLabel('빠른 글쓰기 내용')).toHaveCSS('font-size','12px');
});

test('mobile menus resist text selection while floating settings still move',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  const label=page.locator('.web-top-actions').getByRole('button',{name:'저장'});
  await expect(label).toHaveCSS('user-select','none');
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'◯ 말풍선',exact:true}).click();
  const trigger=page.locator('.web-text-trigger'),before=await trigger.boundingBox();
  await page.mouse.move(before.x+30,before.y+before.height/2);await page.mouse.down();
  await page.mouse.move(before.x-35,before.y+before.height/2+35,{steps:5});await page.mouse.up();
  const after=await trigger.boundingBox();
  expect(after.x).toBeLessThan(before.x-25);
  expect(after.y).toBeGreaterThan(before.y+20);
  await trigger.click();
  await expect(page.getByLabel('빠른 글쓰기 내용')).toHaveCSS('user-select','text');
});

test('empty guide and manuscript labels do not become drag-selected',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  const heading=page.locator('.web-empty-guide strong');
  await expect(heading).toHaveCSS('user-select','none');
  await expect(page.locator('.web-empty-guide p')).toHaveCSS('user-select','none');
  const guide=await heading.boundingBox();
  await page.mouse.move(guide.x+3,guide.y+guide.height/2);await page.mouse.down();
  await page.mouse.move(guide.x+guide.width-3,guide.y+guide.height/2,{steps:5});await page.mouse.up();
  expect(await page.evaluate(()=>window.getSelection()?.toString())).toBe('');
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await expect(page.locator('.web-manuscript label').first()).toHaveCSS('user-select','none');
  const title=page.locator('.web-manuscript input').first();
  await expect(title).toHaveCSS('user-select','text');
  await title.focus();await title.evaluate(input=>input.select());
  expect(await title.evaluate(input=>input.selectionEnd-input.selectionStart)).toBeGreaterThan(0);
});

test('layer lock symbol changes and empty layer art is shown',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  await expect(page.locator('.web-layer-empty-art')).toBeVisible();
  const empty=page.locator('.web-layer-empty');
  const message=empty.getByText('아직 레이어가 없습니다. 컷이나 그림을 추가해 보세요.');
  const emptyBox=await empty.boundingBox(),messageBox=await message.boundingBox();
  expect(messageBox.width).toBeGreaterThan(150);
  expect(messageBox.height).toBeLessThan(60);
  expect(messageBox.x).toBeGreaterThanOrEqual(emptyBox.x);
  expect(messageBox.x+messageBox.width).toBeLessThanOrEqual(emptyBox.x+emptyBox.width);
  await page.getByRole('button',{name:'＋ 컷'}).click();
  const lock=page.locator('.web-layers>div').first().getByTitle('잠금 전환');
  await expect(lock.locator('.web-lock-glyph')).toHaveAttribute('data-locked','false');
  await lock.click();
  await expect(lock.locator('.web-lock-glyph')).toHaveAttribute('data-locked','true');
  await lock.click();
  await expect(lock.locator('.web-lock-glyph')).toHaveAttribute('data-locked','false');
});

test('layer dock controls stay inside the sidebar and show artwork',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  await page.getByRole('button',{name:'＋ 컷'}).click();
  await page.getByRole('button',{name:'＋ 말풍선'}).click();
  await page.getByRole('button',{name:'＋ 글'}).click();
  await page.getByRole('button',{name:'＋ 그림 레이어'}).click();
  const rows=page.locator('.web-layers>div');
  await expect(rows).toHaveCount(4);
  for(const row of await rows.all()){
    const bounds=await row.boundingBox(),side=await page.locator('.web-right').boundingBox();
    expect(bounds.x).toBeGreaterThanOrEqual(side.x);
    expect(bounds.x+bounds.width).toBeLessThanOrEqual(side.x+side.width);
    await expect(row.locator('.web-layer-art,.web-layer-art-text')).toBeVisible();
  }
  await page.setViewportSize({width:390,height:844});
  await page.getByRole('button',{name:'레이어·속성'}).click();
  for(const row of await rows.all()){
    const bounds=await row.boundingBox();
    expect(bounds.x).toBeGreaterThanOrEqual(0);
    expect(bounds.x+bounds.width).toBeLessThanOrEqual(390);
  }
});

test('independent paint layer keeps strokes together and alpha lock protects transparent pixels',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  await page.getByRole('button',{name:'＋ 그림 레이어'}).click();
  const surface=page.getByLabel('펜 그리기 영역'),box=await surface.boundingBox();
  await setStudioColor(page,'펜 색','#123456');
  await page.mouse.move(box.x+100*.72,box.y+100*.72);await page.mouse.down();await page.mouse.move(box.x+220*.72,box.y+100*.72,{steps:8});await page.mouse.up();
  await expect(page.locator('.web-layers>div')).toHaveCount(1);
  await page.getByRole('button',{name:'투명 영역 잠금 꺼짐'}).click();
  await setStudioColor(page,'펜 색','#ee2222');
  await page.mouse.move(box.x+160*.72,box.y+50*.72);await page.mouse.down();await page.mouse.move(box.x+160*.72,box.y+150*.72,{steps:8});await page.mouse.up();
  await expect(page.locator('.web-layers>div')).toHaveCount(1);
  const samples=await page.locator('.web-drawing.is-paint-layer canvas').evaluate(canvas=>{
    const ctx=canvas.getContext('2d'),scale=canvas.width/Number.parseFloat(canvas.style.width);
    const at=(x,y)=>Array.from(ctx.getImageData(Math.round(x*.72*scale),Math.round(y*.72*scale),1,1).data);
    return{inside:at(160,100),outside:at(160,60)};
  });
  expect(samples.inside[0]).toBeGreaterThan(samples.inside[2]);
  expect(samples.outside[3]).toBe(0);
  const download=page.waitForEvent('download');await page.getByRole('button',{name:'PNG 초안 ZIP'}).click();
  const png=firstPngFromZip(fs.readFileSync(await (await download).path()));
  const exported=await page.evaluate(async encoded=>{
    const image=new Image();image.src='data:image/png;base64,'+encoded;await image.decode();
    const canvas=document.createElement('canvas');canvas.width=image.width;canvas.height=image.height;
    const ctx=canvas.getContext('2d');ctx.drawImage(image,0,0);
    return{inside:Array.from(ctx.getImageData(160,100,1,1).data),outside:Array.from(ctx.getImageData(160,60,1,1).data)};
  },png.toString('base64'));
  expect(exported.inside[0]).toBeGreaterThan(exported.inside[2]);
  expect(exported.outside.slice(0,3)).toEqual([255,255,255]);
  const savedDownload=page.waitForEvent('download');await page.getByRole('button',{name:'저장',exact:true}).click();
  const saved=fs.readFileSync(await (await savedDownload).path());
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'paint-layer.wtoon',mimeType:'application/octet-stream',buffer:saved});
  await expect(page.locator('.web-layers>div')).toHaveCount(1);
  await page.locator('.web-layers>div>button').first().click();
  await expect(page.getByRole('button',{name:'투명 영역 잠금 켜짐'})).toBeVisible();
  const restored=await page.locator('.web-drawing.is-paint-layer canvas').evaluate(canvas=>{
    const scale=canvas.width/Number.parseFloat(canvas.style.width);
    return Array.from(canvas.getContext('2d').getImageData(Math.round(160*.72*scale),Math.round(60*.72*scale),1,1).data);
  });
  expect(restored[3]).toBe(0);
});
test('mobile paint layer remains selected between canvas and layer tabs',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.getByRole('button',{name:'＋ 그림 레이어'}).click();
  const surface=page.getByLabel('펜 그리기 영역'),box=await surface.boundingBox();
  await page.mouse.move(box.x+50,box.y+60);await page.mouse.down();await page.mouse.move(box.x+115,box.y+60,{steps:5});await page.mouse.up();
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await expect(page.locator('.web-layers>div.active')).toHaveCount(1);
  await page.getByRole('button',{name:'투명 영역 잠금 꺼짐'}).click();
  await page.getByRole('button',{name:'캔버스',exact:true}).click();
  await expect(surface).toBeVisible();
  const again=await surface.boundingBox();
  await page.mouse.move(again.x+80,again.y+35);await page.mouse.down();await page.mouse.move(again.x+80,again.y+90,{steps:5});await page.mouse.up();
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await expect(page.locator('.web-layers>div')).toHaveCount(1);
  await expect(page.getByRole('button',{name:'투명 영역 잠금 켜짐'})).toBeVisible();
});
test('eraser removes paint from a grouped drawing layer without deleting it',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  await page.getByRole('button',{name:'＋ 그림 레이어'}).click();
  const surface=page.getByLabel('펜 그리기 영역'),box=await surface.boundingBox();
  await page.mouse.move(box.x+100*.72,box.y+100*.72);await page.mouse.down();await page.mouse.move(box.x+220*.72,box.y+100*.72,{steps:6});await page.mouse.up();
  await page.getByRole('button',{name:'지우개',exact:true}).click();
  const eraser=page.getByLabel('지우개 영역');
  await page.mouse.move(box.x+160*.72,box.y+70*.72);await page.mouse.down();await page.mouse.move(box.x+160*.72,box.y+130*.72,{steps:6});await page.mouse.up();
  await expect(page.locator('.web-layers>div')).toHaveCount(1);
  await expect(page.locator('.web-drawing.is-paint-layer .web-erased-artwork')).toBeVisible();
  await expect(eraser).toBeVisible();
  const download=page.waitForEvent('download');await page.getByRole('button',{name:'PNG 초안 ZIP'}).click();
  const png=firstPngFromZip(fs.readFileSync(await (await download).path()));
  const pixels=await page.evaluate(async encoded=>{
    const image=new Image();image.src='data:image/png;base64,'+encoded;await image.decode();
    const canvas=document.createElement('canvas');canvas.width=image.width;canvas.height=image.height;
    const ctx=canvas.getContext('2d');ctx.drawImage(image,0,0);
    return{erased:Array.from(ctx.getImageData(160,100,1,1).data),untouched:Array.from(ctx.getImageData(110,100,1,1).data)};
  },png.toString('base64'));
  expect(pixels.erased.slice(0,3)).toEqual([255,255,255]);
  expect(pixels.untouched.slice(0,3)).not.toEqual([255,255,255]);
});

test('layer stack quick actions add and duplicate while keeping selection and visibility',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'＋ 컷'}).click();
  await expect(page.locator('.web-layers>div')).toHaveCount(1);
  await page.getByRole('button',{name:'＋ 말풍선'}).click();
  await expect(page.locator('.web-layers>div')).toHaveCount(2);
  await page.locator('.web-layer-order-actions').getByRole('button',{name:'레이어 복제'}).click();
  await expect(page.locator('.web-layers>div')).toHaveCount(3);
  await expect(page.locator('.web-layers>div.active')).toHaveCount(1);
  const chosen=page.locator('.web-layers>div.active');
  await chosen.getByRole('button',{name:/숨기기/}).click();
  await expect(chosen).toHaveClass(/is-hidden/);
  await chosen.getByRole('button',{name:/표시/}).click();
  await expect(chosen).not.toHaveClass(/is-hidden/);
});

for(const width of [1280,390])test(`studio selection popup handles pointer and keyboard at ${width}px`,async({page})=>{
  await page.setViewportSize({width,height:844});
  await page.goto(studio);
  if(width<760)await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  if(width<760)await page.getByRole('button',{name:'도구',exact:true}).click();
  const picker=page.locator('.web-studio-select').filter({has:page.locator('select[aria-label="브러시 종류"]')});
  await picker.locator('.web-studio-select__trigger').click();
  const list=page.getByRole('listbox',{name:'선택 항목 목록'});
  await expect(list).toBeVisible();
  const visual=await list.evaluate(node=>({background:getComputedStyle(node).backgroundColor,box:node.getBoundingClientRect().toJSON()}));
  expect(visual.background).toMatch(/^rgba\(/);
  expect(visual.box.x).toBeGreaterThanOrEqual(0);
  expect(visual.box.x+visual.box.width).toBeLessThanOrEqual(width);
  await list.getByRole('option',{name:'매끈한 잉크 펜'}).click();
  await expect(picker.locator('select')).toHaveValue('ink');
  await picker.locator('.web-studio-select__trigger').focus();
  await page.keyboard.press('ArrowDown');
  await expect(list).toBeVisible();
  await page.keyboard.press('End');
  await expect(list.getByRole('option',{name:'부드러운 붓'})).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(picker.locator('select')).toHaveValue('watercolor');
  await expect(list).toBeHidden();
});

test('shared palette keeps picked colors and mobile quick brush controls work',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  await expect(page.getByRole('group',{name:'도구 굵기 조절'})).toBeVisible();
  await page.getByRole('combobox',{name:'빠른 붓 유형'}).selectOption('marker');
  await page.getByRole('slider',{name:'빠른 보정'}).fill('5');
  await page.getByRole('button',{name:'색상 더 보기'}).click();
  await page.getByRole('group',{name:'도구 굵기 조절'}).getByRole('button',{name:'원고 팔레트 #d94452'}).click();
  await expect(page.getByRole('group',{name:'도구 굵기 조절'}).getByRole('button',{name:'빠른 펜 색'}).locator('span')).toHaveCSS('background-color','rgb(217, 68, 82)');
  await expect(page.getByRole('group',{name:'도구 굵기 조절'}).getByRole('button',{name:'최근 사용 #d94452'})).toBeVisible();
  await expect(page.locator('.web-save-indicator')).toHaveAttribute('data-state','saved');
  await page.reload();
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  await page.getByRole('button',{name:'색상 더 보기'}).click();
  await expect(page.getByRole('group',{name:'도구 굵기 조절'}).getByRole('button',{name:'최근 사용 #d94452'})).toBeVisible();
});

test('brushes paint distinct marks and the compact settings panel can move',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  const popup=page.locator('.web-brush-floating'),before=await popup.boundingBox();
  expect(before.width).toBeLessThanOrEqual(240);
  const handle=await page.getByRole('button',{name:'펜 조절창 이동'}).boundingBox();
  await page.mouse.move(handle.x+30,handle.y+handle.height/2);await page.mouse.down();
  await page.mouse.move(handle.x-60,handle.y+handle.height/2+48,{steps:5});await page.mouse.up();
  const after=await popup.boundingBox();
  expect(after.x).toBeLessThan(before.x-50);expect(after.y).toBeGreaterThan(before.y+25);
  await page.getByRole('slider',{name:'빠른 도구 굵기'}).fill('24');
  const area=page.locator('.web-pen-surface'),box=await area.boundingBox(),images=[];
  for(const [index,brush] of ['pen','ink','pencil','marker','watercolor'].entries()){
    await page.getByLabel('브러시 종류').selectOption(brush);
    await page.mouse.move(box.x+100,box.y+140+index*45);await page.mouse.down();
    await page.mouse.move(box.x+240,box.y+140+index*45,{steps:12});await page.mouse.up();
    const canvas=page.locator('.web-drawing-canvas').last();
    images.push(await canvas.evaluate(node=>node.toDataURL()));
  }
  expect(new Set(images).size).toBe(5);
  await expect(page.locator('.web-drawing-canvas')).toHaveCount(5);
});

test('mobile brush settings stay inside the screen while moving',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  const panel=page.locator('.web-brush-popover'),before=await panel.boundingBox();
  expect(before.x).toBeGreaterThanOrEqual(0);expect(before.x+before.width).toBeLessThanOrEqual(390);
  const drag=await page.getByRole('button',{name:'펜 조절창 이동'}).boundingBox();
  await page.mouse.move(drag.x+25,drag.y+drag.height/2);await page.mouse.down();
  await page.mouse.move(drag.x-35,drag.y+drag.height/2+35,{steps:4});await page.mouse.up();
  const after=await panel.boundingBox();
  expect(after.x).toBeLessThan(before.x-30);expect(after.y).toBeGreaterThan(before.y+20);
  expect(after.x+after.width).toBeLessThanOrEqual(390);
});
test('floating tool and writing controls start beside the canvas toolbar',async({page})=>{
  for(const width of [320,390]){
    await page.setViewportSize({width,height:844});await page.goto(studio);
    await page.getByRole('button',{name:'도구',exact:true}).click();await page.getByRole('button',{name:'지우개',exact:true}).click();
    const check=async selector=>page.evaluate(selector=>{const toolbar=document.querySelector('.web-toolbar').getBoundingClientRect(),floating=document.querySelector(selector).getBoundingClientRect();return{gap:floating.top-toolbar.bottom,right:innerWidth-floating.right,inside:floating.left>=0&&floating.right<=innerWidth}},selector);
    await expect.poll(()=>check('.web-brush-floating')).toMatchObject({gap:8,right:8,inside:true});
    await page.getByRole('button',{name:'지우개 종료'}).click();await page.getByRole('button',{name:'도구',exact:true}).click();await page.getByRole('button',{name:'◯ 말풍선',exact:true}).click();
    await expect.poll(()=>check('.web-text-floating')).toMatchObject({gap:8,right:8,inside:true});
    await page.getByRole('button',{name:'도구 접기'}).click();
    await expect.poll(()=>check('.web-text-floating')).toMatchObject({gap:8,right:8,inside:true});
  }
});
test('mobile editor commands stay in one reachable row without covering the canvas',async({page})=>{
  for(const width of [320,390]){
    await page.setViewportSize({width,height:844});await page.goto(studio);
    const row=page.locator('.web-toolbar__controls');
    const layout=await row.evaluate(node=>{const box=node.getBoundingClientRect(),commands=[...node.querySelectorAll(':scope>button')].filter(button=>getComputedStyle(button).display!=='none'),zoom=node.querySelector('.web-zoom-control').getBoundingClientRect();return{height:box.height,scrolls:node.scrollWidth>node.clientWidth,firstTop:commands[0].getBoundingClientRect().top,lastTop:commands.at(-1).getBoundingClientRect().top,zoomFixed:getComputedStyle(node.querySelector('.web-zoom-control')).position==='fixed',pageFits:document.documentElement.scrollWidth<=innerWidth}});
    expect(layout.height).toBeLessThan(42);expect(layout.scrolls).toBe(true);expect(layout.firstTop).toBe(layout.lastTop);expect(layout.zoomFixed).toBe(true);expect(layout.pageFits).toBe(true);
    await page.getByRole('button',{name:'PNG 초안 ZIP'}).scrollIntoViewIfNeeded();
    await expect(page.getByRole('button',{name:'PNG 초안 ZIP'})).toBeInViewport();
  }
});
test('mobile quick tools collapse on tap and still move by dragging',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  const dock=page.getByLabel('요소 빠른 추가'),grip=page.getByRole('button',{name:'빠른 도구 위치 이동'});
  await grip.click();await expect(dock).toHaveClass(/is-collapsed/);await expect(dock.getByRole('button',{name:'이미지'})).toBeHidden();
  const before=await dock.boundingBox(),handle=await grip.boundingBox();
  await page.mouse.move(handle.x+handle.width/2,handle.y+handle.height/2);await page.mouse.down();await page.mouse.move(handle.x+handle.width/2,handle.y-70,{steps:5});await page.mouse.up();
  const after=await dock.boundingBox();expect(after.y).toBeLessThan(before.y-40);await expect(dock).toHaveClass(/is-collapsed/);
  await grip.click();await expect(dock.getByRole('button',{name:'이미지'})).toBeVisible();
});
test('mobile polygon handles remain clear while image adjustment stays reachable',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  const image=await page.evaluate(()=>{const canvas=document.createElement('canvas');canvas.width=12;canvas.height=12;canvas.getContext('2d').fillRect(0,0,12,12);return canvas.toDataURL()});
  const project={schemaVersion:4,title:'버튼 간격',episode:'1',canvas:{width:690,height:700,background:'#fff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[{id:'panel',type:'panel',shape:'polygon',clipPoints:[{x:0,y:0},{x:1,y:0},{x:1,y:1},{x:0,y:1}],x:110,y:130,w:300,h:240,z:1,image,stroke:'#253b48',strokeWidth:3}],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'image-controls.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
  await page.locator('[data-element-id="panel"]').click();
  const adjust=page.locator('[data-element-id="panel"] .web-image-adjust');await expect(adjust).toBeVisible();
  await expect(page.locator('[data-element-id="panel"] .web-vertex-handle').first()).toBeVisible();
  const separated=await page.evaluate(()=>{const button=document.querySelector('[data-element-id="panel"] .web-image-adjust').getBoundingClientRect(),handles=[...document.querySelectorAll('[data-element-id="panel"] .web-vertex-handle')].map(node=>node.getBoundingClientRect());return handles.every(handle=>button.right<=handle.left||button.left>=handle.right||button.bottom<=handle.top||button.top>=handle.bottom)});expect(separated).toBe(true);
  await adjust.click();await expect(adjust).toHaveAttribute('aria-pressed','true');
  const actions=page.getByLabel('선택 요소 빠른 작업');await expect(actions.getByRole('button',{name:'이미지 위치'})).toHaveCount(0);
  await adjust.click();await expect(adjust).toHaveAttribute('aria-pressed','false');
  const before=await adjust.boundingBox();await page.mouse.move(before.x+before.width/2,before.y+before.height/2);await page.mouse.down();await page.mouse.move(before.x+before.width/2-35,before.y+before.height/2+45,{steps:6});await page.mouse.up();
  const after=await adjust.boundingBox();expect(after.x).toBeLessThan(before.x-20);expect(after.y).toBeGreaterThan(before.y+25);await expect(adjust).toHaveAttribute('aria-pressed','false');
  await page.locator('.web-canvas').click({position:{x:20,y:20}});await page.locator('[data-element-id="panel"]').click({position:{x:130,y:90}});
  const restored=await adjust.boundingBox();expect(Math.abs(restored.x-after.x)).toBeLessThan(2);expect(Math.abs(restored.y-after.y)).toBeLessThan(2);
  const sizes=await actions.evaluate(node=>[...node.querySelectorAll('button')].map(button=>button.getBoundingClientRect().height));expect(Math.min(...sizes)).toBeGreaterThanOrEqual(30);
});
test('mobile writing settings rise when the bottom work area would cover them',async({page})=>{
  await page.setViewportSize({width:390,height:560});await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();await page.getByRole('button',{name:'◯ 말풍선',exact:true}).click();
  const floating=page.locator('.web-text-floating'),before=await floating.boundingBox();
  await floating.locator('.web-text-trigger').click();
  await expect(page.getByRole('group',{name:'글쓰기 설정'})).toBeVisible();
  await expect.poll(async()=>{const box=await floating.boundingBox();return box.y}).toBeLessThan(before.y);
  const placed=await page.evaluate(()=>{const box=document.querySelector('.web-text-floating').getBoundingClientRect(),nav=document.querySelector('.web-mobile-nav').getBoundingClientRect();return{bottom:box.bottom,limit:nav.top}});
  expect(placed.bottom).toBeLessThanOrEqual(placed.limit);
});
test('mobile brush settings also rise above the lower controls',async({page})=>{
  await page.setViewportSize({width:390,height:460});await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  const floating=page.locator('.web-brush-floating');await expect(page.getByRole('group',{name:'도구 굵기 조절'})).toBeVisible();
  await expect.poll(async()=>page.evaluate(()=>{const box=document.querySelector('.web-brush-floating').getBoundingClientRect(),nav=document.querySelector('.web-mobile-nav').getBoundingClientRect();return box.bottom<=nav.top})).toBe(true);
  const box=await floating.boundingBox();expect(box.x).toBeGreaterThanOrEqual(0);expect(box.x+box.width).toBeLessThanOrEqual(390);
});

test('layer names and bulk visibility survive save while locked layers can be hidden',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'▣ 2컷'}).click();
  const rows=page.locator('.web-layers>div');
  await expect(rows).toHaveCount(2);
  await rows.first().getByRole('button').first().click();
  await page.getByRole('textbox',{name:'레이어 이름'}).fill('도입 장면');
  await expect(rows.first()).toContainText('도입 장면');
  await rows.last().getByRole('button').first().click({modifiers:['Shift']});
  await expect(page.locator('.web-layer-batch')).toContainText('2개 선택');
  await page.locator('.web-layer-batch').getByRole('button',{name:'잠금',exact:true}).click();
  await page.locator('.web-layer-batch').getByRole('button',{name:'숨김'}).click();
  await expect(page.locator('.web-panel:visible')).toHaveCount(0);
  await page.locator('.web-layer-batch').getByRole('button',{name:'표시'}).click();
  await expect(page.locator('.web-panel:visible')).toHaveCount(2);
  await expect(page.locator('.web-save-indicator')).toHaveAttribute('data-state','saved');
  await page.reload();
  await expect(page.locator('.web-layers>div').first()).toContainText('도입 장면');
  await expect(page.locator('.web-panel:visible')).toHaveCount(2);
});
test('layer filters find named artwork and hidden layers can be reordered',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷',exact:true}).click();
  await page.getByRole('button',{name:'◯ 말풍선',exact:true}).click();
  await page.getByLabel('레이어 이름',{exact:true}).fill('첫 대사');
  await page.locator('.web-layer-filters').getByRole('button',{name:'말풍선'}).click();
  await expect(page.locator('.web-layers>div')).toHaveCount(1);
  await page.getByLabel('레이어 이름 검색').fill('없는 이름');
  await expect(page.locator('.web-layer-empty')).toBeVisible();
  await page.getByLabel('레이어 이름 검색').fill('첫 대사');
  await expect(page.locator('.web-layers>div')).toHaveCount(1);
  await page.locator('.web-layers>div').getByTitle('숨김 전환').click();
  await page.getByRole('button',{name:'맨 뒤로'}).click();
  await page.getByRole('button',{name:'전체',exact:true}).click();
  await expect(page.locator('.web-layers>div').last()).toContainText('첫 대사');
});

test('mobile panel context menu uploads into the long-pressed panel',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 2컷'}).click();
  await expect(page.locator('.web-panel')).toHaveCount(2);
  await page.locator('.web-panel').first().click();
  await page.locator('.web-panel').last().dispatchEvent('contextmenu',{button:2,clientX:180,clientY:380});
  await expect(page.getByRole('menuitem',{name:'이 컷에 이미지 등록'})).toBeVisible();
  const chooser=page.waitForEvent('filechooser');
  await page.getByRole('menuitem',{name:'이 컷에 이미지 등록'}).click();
  const fileChooser=await chooser;
  const icon=fs.readFileSync(new URL('../assets/music-play.png',import.meta.url));
  await fileChooser.setFiles({name:'mobile-panel.png',mimeType:'image/png',buffer:icon});
  await expect(page.locator('.web-panel')).toHaveCount(2);
  await expect(page.locator('.web-panel').last().locator('img')).toHaveCount(1);
  await expect(page.locator('.web-panel').first().locator('img')).toHaveCount(0);
});
for(const width of [1280,390])test(`browser back stays in the editor at ${width}px`,async({page})=>{
  await page.setViewportSize({width,height:844});
  await page.goto(studio);
  await expect.poll(()=>page.evaluate(()=>history.state?.webtoonStudioGuard)).toBe(true);
  await page.evaluate(()=>history.back());
  await expect(page).toHaveURL(studio);
  const confirm=page.getByRole('dialog',{name:'편집기를 나가시겠어요?'});
  await expect(confirm).toHaveCount(0);
  await expect(page.getByRole('button',{name:'미리보기'})).toBeVisible();
  await page.getByRole('link',{name:'놀이터 가기'}).click();
  await expect(confirm).toBeVisible();
  await expect(confirm.getByRole('button',{name:'계속 편집'})).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(page).toHaveURL(studio);
});

test('browser back undoes an edit without returning to the playground',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(playground);
  await page.locator('.homeWorldGrid a[href="../AIPlayground/WebtoonStudio/"]').click();
  await expect.poll(()=>page.evaluate(()=>history.state?.webtoonStudioGuard)).toBe(true);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await expect(page.locator('.web-panel')).toHaveCount(1);
  await page.evaluate(()=>history.back());
  await expect(page).toHaveURL(studio);
  await expect(page.locator('.web-panel')).toHaveCount(0);
  await expect(page.getByRole('dialog',{name:'편집기를 나가시겠어요?'})).toHaveCount(0);
});
test('preview centers speech text as the editor does',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  await page.getByLabel('말풍선에 바로 글쓰기').fill('가나다');
  await page.getByRole('button',{name:'미리보기'}).click();
  const image=page.getByRole('dialog',{name:'미리보기'}).getByRole('img',{name:'원고 1페이지'});
  await expect(image).toBeVisible();
  const counts=await image.evaluate(img=>{
    const canvas=document.createElement('canvas');canvas.width=img.naturalWidth;canvas.height=img.naturalHeight;
    const ctx=canvas.getContext('2d');ctx.drawImage(img,0,0);
    const count=(top,bottom)=>{let dark=0;const data=ctx.getImageData(75,top,165,bottom-top).data;for(let i=0;i<data.length;i+=4)if(data[i]<100&&data[i+1]<100&&data[i+2]<100)dark++;return dark};
    return {top:count(120,140),center:count(150,175)};
  });
  expect(counts.center).toBeGreaterThan(counts.top+25);
});
test('browser back closes preview and stays in the editor',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);

  await page.getByRole('button',{name:'미리보기'}).click();
  await expect(page.getByRole('dialog',{name:'미리보기'})).toBeVisible();
  await page.evaluate(()=>history.back());
  await expect(page.getByRole('dialog',{name:'미리보기'})).toHaveCount(0);
  await expect(page.getByRole('dialog',{name:'편집기를 나가시겠어요?'})).toHaveCount(0);
  await page.evaluate(()=>history.back());
  await expect(page).toHaveURL(studio);
  await expect(page.getByRole('dialog',{name:'편집기를 나가시겠어요?'})).toHaveCount(0);
});
test('range dial drags directly and mobile swipes switch only the workspace tabs',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷',exact:true}).click();
  await page.getByRole('button',{name:'레이어·속성'}).click();
  const dial=page.getByRole('button',{name:'레이어 불투명도 조절'});
  const box=await dial.boundingBox();
  await page.mouse.move(box.x+box.width/2,box.y+box.height/2);await page.mouse.down();
  await expect(dial.locator('xpath=../..')).toHaveAttribute('data-active','true');
  await page.mouse.move(box.x-70,box.y+box.height/2,{steps:5});await page.mouse.up();
  expect(await page.getByRole('slider',{name:'레이어 불투명도'}).inputValue(),JSON.stringify({box,active:await dial.locator('xpath=../..').getAttribute('data-active')})).not.toBe('1');
  await page.evaluate(()=>{const node=document.querySelector('.web-right');const touch=(x,y)=>new Touch({identifier:1,target:node,clientX:x,clientY:y});node.dispatchEvent(new TouchEvent('touchstart',{bubbles:true,touches:[touch(40,400)],changedTouches:[touch(40,400)]}));node.dispatchEvent(new TouchEvent('touchend',{bubbles:true,touches:[],changedTouches:[touch(180,402)]}))});
  await expect(page.locator('.web-app')).toHaveAttribute('data-mobile-tab','canvas');
  await page.evaluate(()=>{const node=document.querySelector('.web-canvas-scroll');const touch=(x,y)=>new Touch({identifier:2,target:node,clientX:x,clientY:y});node.dispatchEvent(new TouchEvent('touchstart',{bubbles:true,touches:[touch(250,600)],changedTouches:[touch(250,600)]}));node.dispatchEvent(new TouchEvent('touchend',{bubbles:true,touches:[],changedTouches:[touch(100,602)]}))});
  await expect(page.locator('.web-app')).toHaveAttribute('data-mobile-tab','properties');
});
test('mobile workspace swipe works over ordinary tool and layer menu buttons',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  const swipe=async(selector,start,end)=>page.evaluate(({selector,start,end})=>{const node=document.querySelector(selector),touch=(x)=>new Touch({identifier:3,target:node,clientX:x,clientY:420});node.dispatchEvent(new TouchEvent('touchstart',{bubbles:true,cancelable:true,touches:[touch(start)],changedTouches:[touch(start)]}));node.dispatchEvent(new TouchEvent('touchend',{bubbles:true,cancelable:true,touches:[],changedTouches:[touch(end)]}))},{selector,start,end});
  await swipe('.web-side .web-actions button',270,110);await expect(page.locator('.web-app')).toHaveAttribute('data-mobile-tab','canvas');
  await page.getByRole('button',{name:'도구',exact:true}).click();await page.getByRole('button',{name:'▣ 컷',exact:true}).click();await page.getByRole('button',{name:'레이어·속성'}).click();
  await swipe('.web-right .web-layers button',45,190);await expect(page.locator('.web-app')).toHaveAttribute('data-mobile-tab','canvas');
});
test('touch swipe across a creation button navigates without creating an element',async({browser})=>{
  const context=await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
  try{const page=await context.newPage();await page.goto(studio);await page.getByRole('button',{name:'도구',exact:true}).click();
    const {x,y}=await page.evaluate(()=>{const button=[...document.querySelectorAll('.web-actions button')].find(node=>node.getBoundingClientRect().left>180),box=button.getBoundingClientRect();return{x:box.x+box.width/2,y:box.y+box.height/2}}),cdp=await context.newCDPSession(page);
    await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});
    for(let i=1;i<=5;i++)await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x-i*24,y:y+1}]});
    await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
    await expect(page.locator('.web-app')).toHaveAttribute('data-mobile-tab','canvas');await expect(page.locator('.web-element')).toHaveCount(0);
  }finally{await context.close()}
});
test('pen size badge moves its settings window and still opens by tap',async({page})=>{
  await page.goto(studio);await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  const badge=page.locator('.web-brush-size-trigger');
  await expect(page.locator('.web-brush-popover')).toBeVisible();
  const before=await badge.boundingBox();
  await page.mouse.move(before.x+before.width/2,before.y+before.height/2);await page.mouse.down();
  await page.mouse.move(before.x+before.width/2-85,before.y+before.height/2+55,{steps:5});await page.mouse.up();
  const after=await badge.boundingBox();expect(after.x).toBeLessThan(before.x-60);expect(after.y).toBeGreaterThan(before.y+35);
  await expect(page.locator('.web-brush-popover')).toBeVisible();
  await badge.click();await expect(page.locator('.web-brush-popover')).toHaveCount(0);
  await badge.click();await expect(page.locator('.web-brush-popover')).toBeVisible();
});
test('mobile pen settings badge can move vertically with the long popup open',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  const badge=page.locator('.web-brush-size-trigger'),before=await badge.boundingBox();
  await page.mouse.move(before.x+before.width/2,before.y+before.height/2);await page.mouse.down();
  await page.mouse.move(before.x+before.width/2-65,before.y+before.height/2+95,{steps:8});await page.mouse.up();
  const after=await badge.boundingBox();expect(after.y).toBeGreaterThan(before.y+60);
  await expect(page.locator('.web-brush-popover')).toBeVisible();
});
test('touch dragging moves the pen settings badge on a phone',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  const badge=page.locator('.web-brush-size-trigger'),before=await badge.boundingBox(),session=await page.context().newCDPSession(page);
  const x=before.x+before.width/2,y=before.y+before.height/2;
  await session.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});
  for(let i=1;i<=5;i++)await session.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x-12*i,y:y+18*i}]});
  await session.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
  const after=await badge.boundingBox();expect(after.y).toBeGreaterThan(before.y+55);
});
test('speech and text have movable quick writing controls that edit the artwork',async({page})=>{
  await page.goto(studio);
  for(const [add,label] of [['◯ 말풍선','말풍선에 바로 글쓰기'],['T 텍스트','텍스트에 바로 글쓰기']]){
    await page.getByRole('button',{name:add,exact:true}).click();
    const trigger=page.locator('.web-text-trigger');await expect(trigger).toBeVisible();await trigger.click();
    await page.getByRole('textbox',{name:'빠른 글쓰기 내용'}).fill('새 대사');
    await page.locator('.web-text-popover label').filter({hasText:'크기'}).locator('.web-studio-select__trigger').click();
    await page.getByRole('listbox').getByRole('option',{name:'42px'}).click();
    await page.getByLabel('빠른 글자 효과').selectOption('yellow');
    await expect(page.getByRole('button',{name:'빠른 글자색'}).locator('span')).toHaveCSS('background-color','rgb(255, 225, 59)');
    await expect(page.getByRole('textbox',{name:label})).toHaveCSS('color','rgb(255, 225, 59)');
    await expect(page.getByRole('textbox',{name:'빠른 글쓰기 내용'})).toHaveCSS('color','rgb(255, 225, 59)');
    await expect(page.getByRole('textbox',{name:label})).not.toHaveCSS('text-shadow','none');
    await expect(page.getByRole('textbox',{name:label})).toHaveValue('새 대사');
    const before=await trigger.boundingBox();await page.mouse.move(before.x+before.width/2,before.y+before.height/2);await page.mouse.down();
    await page.mouse.move(before.x+before.width/2-55,before.y+before.height/2+50,{steps:5});await page.mouse.up();
    const after=await trigger.boundingBox();expect(after.y).toBeGreaterThan(before.y+30);
    await page.getByRole('button',{name:'글쓰기 설정 닫기'}).click();
  }
});
test('writing settings panel moves by its own title on desktop and phone',async({page})=>{
  for(const mobile of [false,true]){
    await page.setViewportSize(mobile?{width:390,height:844}:{width:1280,height:800});
    await page.goto(studio);
    if(mobile)await page.getByRole('button',{name:'도구',exact:true}).click();
    await page.getByRole('button',{name:'◯ 말풍선',exact:true}).click();
    await page.locator('.web-text-trigger').click();
    const panel=page.locator('.web-text-floating'),handle=page.getByRole('button',{name:'글쓰기 설정창 이동'});
    const before=await panel.boundingBox(),rect=await handle.boundingBox();
    const x=rect.x+rect.width/2,y=rect.y+rect.height/2;
    if(mobile){
      const session=await page.context().newCDPSession(page);
      await session.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});
      for(let step=1;step<=5;step++)await session.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x-9*step,y:y+11*step}]});
      await session.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
    }else{
      await page.mouse.move(x,y);await page.mouse.down();await page.mouse.move(x-45,y+55,{steps:5});await page.mouse.up();
    }
    const after=await panel.boundingBox();
    expect(after.y).toBeGreaterThan(before.y+30);
    await expect(page.getByRole('group',{name:'글쓰기 설정'})).toBeVisible();
  }
});
test('manual writing control position survives switching text elements',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  const project={schemaVersion:4,title:'글쓰기 위치',episode:'1',canvas:{width:690,height:600,background:'#fff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[{id:'first',type:'text',text:'첫째',x:80,y:100,w:150,h:65,z:1},{id:'second',type:'text',text:'둘째',x:80,y:230,w:150,h:65,z:2}],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'text-position.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
  await page.locator('[data-element-id="first"]').click();
  const trigger=page.locator('.web-text-trigger'),before=await trigger.boundingBox();
  await page.mouse.move(before.x+before.width/2,before.y+before.height/2);await page.mouse.down();await page.mouse.move(before.x+before.width/2-60,before.y+before.height/2+50,{steps:5});await page.mouse.up();
  const moved=await trigger.boundingBox();expect(moved.x).toBeLessThan(before.x-45);
  await page.locator('[data-element-id="second"]').click();
  const retained=await trigger.boundingBox();expect(Math.abs(retained.x-moved.x)).toBeLessThan(3);expect(Math.abs(retained.y-moved.y)).toBeLessThan(3);
});
test('all mobile creation tools show a small icon and readable label without overflow',async({page})=>{
  await page.setViewportSize({width:320,height:568});await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  const grid=page.locator('.web-actions');
  await expect(grid.locator('button')).toHaveCount(15);
  const presentation=await grid.evaluate(node=>({overflow:node.scrollWidth>node.clientWidth,items:[...node.querySelectorAll('button')].map(button=>({label:button.textContent?.trim(),icon:!!button.querySelector('.web-tool-icon')})),cuts:[1,2,3,4].map(count=>node.querySelector(`.web-tool-icon--cut-grid[data-count="${count}"]`)?.querySelectorAll('i').length)}));
  expect(presentation.overflow).toBe(false);
  expect(presentation.items.every(item=>item.icon&&item.label)).toBe(true);
  expect(presentation.cuts).toEqual([1,2,3,4]);
  const iconArt=await grid.evaluate(node=>['pen','eraser','soft-eraser','restore','image','paste'].map(name=>({name,art:getComputedStyle(node.querySelector(`.web-tool-icon--${name}`),'::before').content})));
  expect(iconArt.every(icon=>icon.art!=='none')).toBe(true);
  const ratio=await page.locator('.web-ratio-options').evaluate(node=>({overflow:node.scrollWidth>node.clientWidth,buttons:[...node.querySelectorAll('button')].map(button=>({width:button.getBoundingClientRect().width,label:button.textContent?.trim()}))}));
  expect(ratio.overflow).toBe(false);
  expect(ratio.buttons).toHaveLength(5);
  expect(ratio.buttons.every(button=>button.width>30&&button.label)).toBe(true);
});
test('four cut template places two panels above two and docks zoom above the layer tab',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  const cutIcon=page.locator('.web-tool-icon--cut-grid[data-count="4"]');
  await expect(cutIcon.locator('i')).toHaveCount(4);
  expect(await cutIcon.evaluate(node=>getComputedStyle(node).gridTemplateColumns.split(' ').length)).toBe(2);
  await page.getByRole('button',{name:'▣ 4컷'}).click();
  const boxes=await page.locator('.web-panel').evaluateAll(nodes=>nodes.map(node=>{const box=node.getBoundingClientRect();return {x:box.x,y:box.y}}));
  expect(boxes).toHaveLength(4);
  expect(Math.abs(boxes[0].y-boxes[1].y)).toBeLessThan(2);
  expect(Math.abs(boxes[2].y-boxes[3].y)).toBeLessThan(2);
  expect(boxes[2].y).toBeGreaterThan(boxes[0].y+20);
  const zoom=page.getByRole('group',{name:'캔버스 확대'});
  await expect(zoom).toBeVisible();
  const widget=await zoom.evaluate(node=>{const slider=node.querySelector('input').getBoundingClientRect(),percent=node.querySelector('output').getBoundingClientRect();return {position:getComputedStyle(node).position,zIndex:Number(getComputedStyle(node).zIndex),top:node.getBoundingClientRect().top,bottom:node.getBoundingClientRect().bottom,navTop:document.querySelector('.web-mobile-nav').getBoundingClientRect().top,buttonBackground:getComputedStyle(node.querySelector('button')).backgroundColor,percentBelow:percent.top>=slider.bottom}});
  expect(widget.position).toBe('fixed');
  expect(widget.zIndex).toBeGreaterThan(100);
  expect(widget.bottom).toBeLessThan(widget.navTop);
  expect(widget.buttonBackground).toBe('rgb(255, 255, 255)');
  expect(widget.percentBelow).toBe(true);
  const slider=page.getByRole('slider',{name:'캔버스 확대 슬라이더'});
  const before=Number(await slider.inputValue());
  await zoom.getByRole('button',{name:'10% 확대'}).click();
  expect(Number(await slider.inputValue())).toBeCloseTo(Math.min(1.25,before+.1),2);
  await zoom.getByRole('button',{name:'10% 축소'}).click();
  expect(Number(await slider.inputValue())).toBeCloseTo(before,2);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  await page.getByRole('button',{name:'캔버스',exact:true}).click();
  expect(await zoom.evaluate(node=>getComputedStyle(node).position)).toBe('fixed');
  expect((await zoom.boundingBox()).y).toBeGreaterThan(widget.top+25);
  expect(await zoom.evaluate(node=>{const button=node.querySelector('button'),box=button.getBoundingClientRect();return document.elementFromPoint(box.left+box.width/2,box.top+box.height/2)===button})).toBe(true);
  await page.getByRole('button',{name:'도구 접기'}).click();
  await expect(zoom).toBeVisible();
});
test('compact mobile bottom bars leave more room for the canvas',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  const bars=await page.evaluate(()=>({nav:document.querySelector('.web-mobile-nav').getBoundingClientRect().height,status:document.querySelector('.web-status').getBoundingClientRect().height}));
  expect(bars.nav).toBeLessThanOrEqual(46);
  expect(bars.status).toBeLessThanOrEqual(24);
});
test('narrow phone header keeps the brand and project actions apart',async({page})=>{
  await page.setViewportSize({width:320,height:568});await page.goto(studio);
  const top=await page.locator('.web-top').evaluate(node=>{const brand=node.querySelector('.web-brand').getBoundingClientRect(),actions=node.querySelector('.web-top-actions').getBoundingClientRect();return {brandRight:brand.right,actionsLeft:actions.left,actionsRight:actions.right,width:innerWidth}});
  expect(top.brandRight).toBeLessThanOrEqual(top.actionsLeft);
  expect(top.actionsRight).toBeLessThanOrEqual(top.width);
  await expect(page.getByRole('button',{name:'저장',exact:true})).toBeVisible();
});
test('quick text colors use a compact in-app picker and update the editing artwork',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'◯ 말풍선',exact:true}).click();
  await page.locator('.web-text-trigger').click();
  await expect(page.locator('.web-text-popover input[type=color]')).toHaveCount(0);
  await page.getByRole('button',{name:'빠른 글자색'}).click();
  const picker=page.getByRole('dialog',{name:'색상 선택'});
  await expect(picker).toBeVisible();
  expect((await picker.boundingBox()).width).toBeLessThanOrEqual(188);
  await picker.getByRole('textbox',{name:'색상 코드'}).fill('#a345de');
  await picker.getByRole('button',{name:'적용'}).click();
  await expect(page.getByRole('textbox',{name:'말풍선에 바로 글쓰기'})).toHaveCSS('color','rgb(163, 69, 222)');
  await expect(page.getByRole('textbox',{name:'빠른 글쓰기 내용'})).toHaveCSS('color','rgb(163, 69, 222)');
});
test('manuscript, tool, and layer colors all use the in-app chooser',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  await expect(page.locator('.web-app input[type=color]')).toHaveCount(0);
  await setStudioColor(page,'배경색','#f3e7cd');
  await expect(page.getByRole('button',{name:'배경색',exact:true})).toHaveAttribute('title','#f3e7cd');
  await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  await setStudioColor(page,'펜 색','#1988aa');
  await expect(page.getByRole('button',{name:'펜 색',exact:true})).toHaveAttribute('title','#1988aa');
  await page.getByRole('button',{name:'✎ 펜 종료'}).first().click();
  await page.getByRole('button',{name:'▣ 컷',exact:true}).click();
  await setStudioColor(page,'컷 테두리 색','#a432dc');
  await page.getByRole('combobox',{name:'컷 프레임'}).selectOption('double');
  await setStudioColor(page,'안쪽 선 색','#55a123');
  await expect(page.getByRole('button',{name:'안쪽 선 색',exact:true})).toHaveAttribute('title','#55a123');
  await page.getByRole('button',{name:'◯ 말풍선',exact:true}).click();
  await setStudioColor(page,'말풍선 배경','#eee7d1');
  await setStudioColor(page,'말풍선 선 색','#da4352');
  await setStudioColor(page,'글자색','#a032d2');
  await expect(page.getByRole('button',{name:'글자색',exact:true})).toHaveAttribute('title','#a032d2');
  await expect(page.locator('.web-app input[type=color]')).toHaveCount(0);
});
test('mobile layer rows and expanded toolbar keep compact readable labels',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷',exact:true}).click();
  await page.getByRole('button',{name:'레이어·속성'}).click();
  const row=page.locator('.web-layers>div').first(),bounds=await row.boundingBox();
  expect(bounds.height).toBeLessThanOrEqual(65);
  await expect(row.getByRole('button',{name:'레이어 앞으로'})).toBeVisible();
  await expect(page.locator('.web-selected-heading__kind')).toHaveText('컷');
  await page.getByRole('button',{name:'캔버스',exact:true}).click();
  if(await page.getByRole('button',{name:'도구 펼치기'}).count())await page.getByRole('button',{name:'도구 펼치기'}).click();
  const controls=page.locator('.web-toolbar__controls');
  await expect(page.locator('.web-toolbar__heading').getByRole('button',{name:'여러 개 선택',exact:true})).toBeVisible();
  for(const label of ['자석 정렬 켜짐','너비 맞춤'])await expect(controls.getByRole('button',{name:label,exact:true})).toBeVisible();
  await expect(page.locator('.web-toolbar__heading').getByRole('button',{name:'PNG 저장'})).toBeVisible();
  await expect(controls.getByRole('button',{name:'1컷 캔버스'})).toBeVisible();
  expect(await controls.evaluate(node=>getComputedStyle(node).overflowX)).toBe('auto');
  await controls.getByRole('button',{name:'1컷 캔버스'}).click();
  await expect(page.getByLabel('컷 바로 이동').getByRole('button',{name:'컷 추가'})).toBeVisible();
  await page.setViewportSize({width:320,height:568});
  const compact=await page.evaluate(()=>{const dock=document.querySelector('.web-mobile-quick'),zoom=document.querySelector('.web-zoom-control'),heading=document.querySelector('.web-toolbar__heading');return{dockWidth:dock.getBoundingClientRect().width,zoomWidth:zoom.getBoundingClientRect().width,dockColumns:getComputedStyle(dock).gridTemplateColumns.split(' ').length,headingFits:heading.scrollWidth<=heading.clientWidth,pageFits:document.documentElement.scrollWidth<=innerWidth}});
  expect(compact).toMatchObject({dockColumns:1,headingFits:true,pageFits:true});
  expect(compact.dockWidth).toBeLessThanOrEqual(38);
  expect(compact.zoomWidth).toBeLessThanOrEqual(21);
});
test('mobile workbench adds and navigates cuts without opening the tools panel',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  const quick=page.getByLabel('요소 빠른 추가');
  await expect(page.getByLabel('컷 바로 이동').getByRole('button',{name:'컷 추가'})).toBeVisible();
  await page.getByLabel('컷 바로 이동').getByRole('button',{name:'컷 추가'}).click();
  await expect(page.locator('.web-panel')).toHaveCount(1);
  await expect(page.getByLabel('선택 요소 빠른 작업').getByRole('button',{name:'이미지 넣기'})).toBeVisible();
  await quick.getByRole('button',{name:'말풍선',exact:true}).click();
  await expect(page.locator('.web-bubble')).toHaveCount(1);
  await expect(page.getByLabel('선택 요소 빠른 작업').getByRole('button',{name:'글쓰기'})).toBeVisible();
  await page.getByLabel('선택 요소 빠른 작업').getByRole('button',{name:'꼬리 모양'}).click();
  await expect(page.getByRole('group',{name:'캔버스 꼬리 설정'})).toBeVisible();
  await page.getByLabel('컷 바로 이동').getByRole('button',{name:'1컷'}).click();
  await expect(page.locator('.web-panel.is-selected')).toHaveCount(1);
  const chooser=page.waitForEvent('filechooser');
  await page.getByLabel('선택 요소 빠른 작업').getByRole('button',{name:'이미지 넣기'}).click();
  await (await chooser).setFiles({name:'cut-thumb.png',mimeType:'image/png',buffer:fs.readFileSync(new URL('../assets/music-play.png',import.meta.url))});
  await expect(page.getByLabel('컷 바로 이동').locator('img')).toHaveCount(1);
  await expect(page.locator('.web-panel.is-selected .web-image-adjust')).toBeVisible();
  await expect(page.getByLabel('선택 요소 빠른 작업').getByRole('button',{name:'이미지 위치'})).toHaveCount(0);
  await page.getByRole('button',{name:'레이어·속성'}).click();
  await expect(quick).toBeHidden();
  await page.getByRole('button',{name:'캔버스',exact:true}).click();
  await expect(quick).toBeVisible();
});
test('mobile side tools move and quick lock prevents deletion until unlocked',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  const rail=page.getByLabel('요소 빠른 추가');
  const before=await rail.boundingBox();
  const grip=rail.getByRole('button',{name:'빠른 도구 위치 이동'});
  const box=await grip.boundingBox();
  await page.mouse.move(box.x+box.width/2,box.y+box.height/2);
  await page.mouse.down();await page.mouse.move(box.x+box.width/2,box.y-60,{steps:5});await page.mouse.up();
  expect((await rail.boundingBox()).y).toBeLessThan(before.y-30);
  await page.getByLabel('컷 바로 이동').getByRole('button',{name:'컷 추가'}).click();
  const actions=page.getByLabel('선택 요소 빠른 작업');
  const layout=await page.evaluate(()=>{const actions=document.querySelector('.web-mobile-context').getBoundingClientRect(),zoom=document.querySelector('.web-zoom-control'),zoomBox=zoom.getBoundingClientRect(),plus=zoom.querySelector('button:last-child').getBoundingClientRect(),rail=document.querySelector('.web-mobile-quick').getBoundingClientRect(),slider=zoom.querySelector('input').getBoundingClientRect();return{oneRow:actions.height<42,plusAbove:plus.bottom<=actions.top,plusInside:plus.left>=zoomBox.left&&plus.right<=zoomBox.right,railAbove:rail.bottom<=actions.top,sliderWidth:slider.width,thumbWidth:getComputedStyle(zoom.querySelector('input'),'::-webkit-slider-thumb').width,vertexInToolbar:getComputedStyle(document.querySelector('.web-toolbar__controls>.web-vertex-toggle')).display}});
  expect(layout).toMatchObject({oneRow:true,plusAbove:true,plusInside:true,railAbove:true,vertexInToolbar:'none'});
  expect(layout.sliderWidth).toBeLessThanOrEqual(12);
  await actions.getByRole('button',{name:'고정'}).click();
  await expect(actions.getByRole('button',{name:'잠금 해제'})).toHaveAttribute('aria-pressed','true');
  await expect(actions.getByRole('button',{name:'선택 삭제'})).toBeDisabled();
  await actions.getByRole('button',{name:'잠금 해제'}).click();
  await actions.getByRole('button',{name:'선택 삭제'}).click();
  await expect(page.locator('.web-panel')).toHaveCount(0);
  await expect(page.getByLabel('컷 바로 이동').getByRole('button',{name:'컷 추가'})).toBeVisible();
});
test('selected layers form a movable group and can be ungrouped',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  const rows=page.locator('.web-layers>div');
  await rows.nth(0).getByRole('button',{name:/레이어 선택/}).click();
  await rows.nth(1).getByRole('button',{name:/레이어 선택/}).click({modifiers:['Shift']});
  await page.getByRole('button',{name:'선택 묶기'}).click();
  await expect(rows.nth(0).locator('.web-layer-title strong')).toContainText('▣');
  await rows.nth(0).getByRole('button',{name:/레이어 선택/}).click();
  await expect(page.locator('.web-layers>div.active')).toHaveCount(2);
  const panel=page.locator('.web-panel'),bubble=page.locator('.web-bubble');
  const panelBefore=await panel.boundingBox(),bubbleBefore=await bubble.boundingBox();
  await page.mouse.move(panelBefore.x+panelBefore.width-45,panelBefore.y+panelBefore.height-50);await page.mouse.down();await page.mouse.move(panelBefore.x+panelBefore.width-15,panelBefore.y+panelBefore.height-30,{steps:4});await page.mouse.up();
  expect((await panel.boundingBox()).x).toBeGreaterThan(panelBefore.x+10);
  expect((await bubble.boundingBox()).x).toBeGreaterThan(bubbleBefore.x+10);
  await page.getByRole('button',{name:'묶음 풀기'}).click();
  await expect(rows.nth(0).locator('.web-layer-title strong')).not.toContainText('▣');
});
test('a paint layer bound to a cut stays clipped in editor and PNG',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  const project={schemaVersion:4,title:'컷 그림',episode:'1',canvas:{width:690,height:700,background:'#ffffff'},scenes:[],elements:[
    {id:'panel',type:'panel',x:100,y:100,w:200,h:200,z:1,fill:'#ffffff',stroke:'#263b47',strokeWidth:2},
    {id:'paint',type:'drawing',paintLayer:true,clipPanelId:'panel',x:0,y:0,w:690,h:700,z:2,points:[],stroke:'#ff0000',strokeWidth:30,strokes:[{points:[{x:50,y:150},{x:350,y:150}],stroke:'#ff0000',strokeWidth:30,brush:'pen',opacity:1}]}
  ],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'bound.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
  await expect(page.locator('.web-drawing-canvas')).toHaveCSS('clip-path',/inset/);
  const download=page.waitForEvent('download');await page.getByRole('button',{name:'PNG 초안 ZIP'}).click();
  const png=firstPngFromZip(fs.readFileSync(await (await download).path()));
  const pixels=await page.evaluate(async encoded=>{const image=new Image();image.src='data:image/png;base64,'+encoded;await image.decode();const canvas=document.createElement('canvas');canvas.width=image.width;canvas.height=image.height;const ctx=canvas.getContext('2d');ctx.drawImage(image,0,0);return [ctx.getImageData(75,150,1,1).data,ctx.getImageData(150,150,1,1).data].map(p=>Array.from(p))},png.toString('base64'));
  expect(pixels[0][0]).toBeGreaterThan(220);expect(pixels[0][1]).toBeGreaterThan(220);
  expect(pixels[1][0]).toBeGreaterThan(180);expect(pixels[1][1]).toBeLessThan(80);
});
test('mobile cut action creates a bound paint layer',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  await page.getByLabel('컷 바로 이동').getByRole('button',{name:'컷 추가'}).click();
  await page.getByLabel('선택 요소 빠른 작업').getByRole('button',{name:'컷 그림'}).click();
  await expect(page.locator('.web-drawing.is-paint-layer')).toHaveCount(1);
  await expect(page.locator('.web-drawing-canvas')).toHaveCSS('clip-path',/inset/);
  await page.getByRole('button',{name:'레이어·속성'}).click();
  await expect(page.locator('.web-layers')).toContainText('컷 묶임');
});
test('pen settings can bind strokes to a cut without adding duplicate layers',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  await page.getByLabel('컷 바로 이동').getByRole('button',{name:'컷 추가'}).click();
  const panel=await page.locator('.web-panel').boundingBox();
  await page.getByLabel('요소 빠른 추가').getByRole('button',{name:'펜',exact:true}).click();
  const popup=page.getByRole('group',{name:'도구 굵기 조절'});
  await popup.getByRole('checkbox',{name:'컷 그림으로 그리기'}).check();
  for(const offset of [0,15]){await page.mouse.move(panel.x+panel.width/2+offset,panel.y+panel.height/2);await page.mouse.down();await page.mouse.move(panel.x+panel.width/2+offset+12,panel.y+panel.height/2+12);await page.mouse.up()}
  await expect(page.locator('.web-drawing.is-paint-layer')).toHaveCount(1);
  await expect(page.locator('.web-drawing-canvas')).toHaveCSS('clip-path',/inset/);
});
test('mobile canvas quick settings change cut frames and bubble kinds',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  await expect(page.getByLabel('컷 바로 이동').getByRole('button',{name:'컷 추가'})).toBeVisible();
  const quick=page.getByLabel('요소 빠른 추가');
  await page.getByLabel('컷 바로 이동').getByRole('button',{name:'컷 추가'}).click();
  await page.getByLabel('선택 요소 빠른 작업').getByRole('button',{name:'컷 모양'}).click();
  const cutSettings=page.getByRole('group',{name:'컷 빠른 설정'});
  await expect(cutSettings.locator('.web-mobile-shape-icon')).toHaveCount(8);
  await cutSettings.getByRole('button',{name:'원형'}).click();
  await expect(cutSettings.getByRole('button',{name:'원형'})).toHaveAttribute('aria-pressed','true');
  await cutSettings.getByRole('button',{name:'이중 프레임 꺼짐'}).click();
  await expect(cutSettings.getByRole('button',{name:'이중 프레임 켜짐'})).toHaveAttribute('aria-pressed','true');
  await quick.getByRole('button',{name:'말풍선',exact:true}).click();
  await expect(cutSettings).toHaveCount(0);
  await page.getByLabel('선택 요소 빠른 작업').getByRole('button',{name:'말풍선 종류'}).click();
  const bubbleSettings=page.getByRole('group',{name:'말풍선 빠른 설정'});
  await expect(bubbleSettings.locator('canvas')).toHaveCount(12);
  await bubbleSettings.getByRole('button',{name:'생각'}).click();
  await expect(bubbleSettings.getByRole('button',{name:'생각'})).toHaveAttribute('aria-pressed','true');
});
test('yellow text effect stays visibly yellow in mobile editing and quick content',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  for(const [add,inline] of [['◯ 말풍선','말풍선에 바로 글쓰기'],['T 텍스트','텍스트에 바로 글쓰기']]){
    await page.goto(studio);
    await page.getByRole('button',{name:'도구',exact:true}).click();
    await page.getByRole('button',{name:add,exact:true}).click();
    await page.locator('.web-text-trigger').click();
    await page.getByRole('textbox',{name:'빠른 글쓰기 내용'}).fill('응?');
    await page.getByLabel('빠른 글자 효과').selectOption('yellow');
    expect(await countYellowPixels(page,page.getByRole('textbox',{name:'빠른 글쓰기 내용'}))).toBeGreaterThan(10);
    expect(await countYellowPixels(page,page.getByRole('textbox',{name:inline}))).toBeGreaterThan(5);
  }
});
test('mobile tool switches clear incompatible modes and loading clears the old brush',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  await expect(page.getByLabel('펜 그리기 영역')).toBeVisible();
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await expect(page.getByLabel('펜 그리기 영역')).toHaveCount(0);
  await page.getByRole('button',{name:'여러 개 선택'}).first().click();
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'지우개',exact:true}).click();
  await expect(page.getByRole('button',{name:'선택 마침'})).toHaveCount(0);
  await expect(page.getByLabel('지우개 영역')).toBeVisible();
  const project={schemaVersion:4,title:'다시 불러온 원고',episode:'1화',canvas:{width:900,height:700,background:'#ffffff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[],assets:[],settings:{snap:true,guides:true,gridSize:10,smartSnapDistance:8}};
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'new.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
  await expect(page.getByLabel('지우개 영역')).toHaveCount(0);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await expect(page.getByLabel('작품명')).toHaveValue('다시 불러온 원고');
  await page.getByRole('button',{name:'지우개',exact:true}).click();
  page.once('dialog',dialog=>dialog.accept());
  await page.getByRole('button',{name:'새 원고'}).click();
  await expect(page.getByLabel('지우개 영역')).toHaveCount(0);
});

for(const width of [1280,390])test(`compact fields and separate move/rotate controls at ${width}px`,async({page})=>{
  await page.setViewportSize({width,height:844});
  await page.goto(studio);
  if(width<760)await page.getByRole('button',{name:'도구',exact:true}).click();
  const section=page.locator('.web-side:not(.web-right) .web-section').first();
  const episode=section.getByLabel('회차');
  const sectionBox=await section.boundingBox(),episodeBox=await episode.boundingBox();
  expect(episodeBox.width).toBeLessThan(sectionBox.width*.65);
  const fields=await Promise.all(['web-title-field','web-episode-field','web-background-field'].map(name=>section.locator('.'+name).boundingBox()));
  expect(Math.max(...fields.map(field=>field.y))-Math.min(...fields.map(field=>field.y))).toBeLessThanOrEqual(1);
  expect(fields[0].x+fields[0].width).toBeLessThanOrEqual(fields[1].x);
  expect(fields[1].x+fields[1].width).toBeLessThanOrEqual(fields[2].x);
  const titleBox=await section.getByLabel('작품명').boundingBox();
  expect(titleBox.width).toBeLessThan(sectionBox.width);
  await expect(page.locator('.web-return')).toHaveText('놀이터 가기');
  await expect(page.locator('.web-empty-mark')).toHaveCSS('background-image',/empty-story-fox(?:-[\w-]+)?\.png/);
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  const move=await page.getByRole('button',{name:'선택 요소 이동'}).boundingBox();
  const rotate=await page.getByRole('button',{name:'회전 조절'}).boundingBox();
  expect(move&&rotate).toBeTruthy();
  expect(move.x+move.width<=rotate.x||rotate.x+rotate.width<=move.x||move.y+move.height<=rotate.y||rotate.y+rotate.height<=move.y).toBe(true);
  const element=await page.locator('.web-element.is-selected').boundingBox();
  const corner=await page.getByRole('button',{name:'크기 조절 nw'}).boundingBox();
  expect(corner.width).toBe(width<760?28:24);
  const square=await page.getByRole('button',{name:'크기 조절 nw'}).evaluate(button=>{const style=getComputedStyle(button,'::after');return {width:parseFloat(style.width)+parseFloat(style.borderLeftWidth)+parseFloat(style.borderRightWidth),height:parseFloat(style.height)+parseFloat(style.borderTopWidth)+parseFloat(style.borderBottomWidth)}});
  expect(square).toEqual({width:width<760?14:12,height:width<760?14:12});
  expect(corner.x+corner.width).toBeLessThanOrEqual(element.x);
  expect(corner.y+corner.height).toBeLessThanOrEqual(element.y);
  const handle=page.getByRole('button',{name:'크기 조절 nw'});
  const beforeHover=await handle.evaluate(button=>({background:getComputedStyle(button).backgroundColor,transform:getComputedStyle(button).transform}));
  await page.mouse.move(corner.x+corner.width/2,corner.y+corner.height/2);
  await expect(handle).toHaveCSS('background-color',beforeHover.background);
  await expect(handle).toHaveCSS('transform',beforeHover.transform);
  const afterHover=await handle.boundingBox();
  expect(Math.abs(afterHover.x-corner.x)+Math.abs(afterHover.y-corner.y)).toBeLessThan(.5);
  const colors=await page.getByRole('button',{name:'선택 요소 이동'}).evaluate(button=>({foreground:getComputedStyle(button).color,background:getComputedStyle(button).backgroundColor}));
  expect(colors).toEqual({foreground:'rgb(255, 255, 255)',background:'rgb(7, 89, 102)'});
});

test('system and notice bubbles have distinct tailless shapes and survive save',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'시스템 창'}).click();
  await expect(page.locator('.web-bubble')).toHaveCount(1);
  await expect(page.getByRole('button',{name:'말풍선 꼬리 이동'})).toHaveCount(0);
  const systemArt=await page.locator('.web-bubble-canvas').evaluate(canvas=>canvas.toDataURL());
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'알림 창'}).click();
  expect(await page.locator('.web-bubble-canvas').evaluate(canvas=>canvas.toDataURL())).not.toBe(systemArt);
  await expect(page.locator('.web-bubble')).toHaveCount(1);
  await expect(page.getByRole('button',{name:'말풍선 꼬리 이동'})).toHaveCount(0);
  const download=page.waitForEvent('download');
  await page.getByRole('button',{name:'저장',exact:true}).click();
  const file=fs.readFileSync(await (await download).path());
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'shapes.wtoon',mimeType:'application/octet-stream',buffer:file});
  await page.getByRole('button',{name:'캔버스',exact:true}).click();
  await page.locator('.web-bubble').click();
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await expect(page.getByRole('combobox',{name:'말풍선 유형'})).toHaveValue('notice');
});
test('mobile toolbar can be folded for more canvas space without losing editing tools',async({page})=>{
  await page.setViewportSize({width:320,height:568});
  await page.goto(studio);
  await expect(page.getByText('첫 컷부터 시작해 보세요')).toBeVisible();
  const canvas=page.locator('.web-canvas-scroll');
  const before=await canvas.boundingBox();
  const toggle=page.getByRole('button',{name:'도구 접기'});
  await expect(toggle).toHaveAttribute('aria-expanded','true');
  await toggle.click();
  await expect(page.getByRole('button',{name:'도구 펼치기'})).toHaveAttribute('aria-expanded','false');
  await expect(page.getByRole('button',{name:'너비 맞춤'})).toBeHidden();
  const after=await canvas.boundingBox();
  expect(after.height).toBeGreaterThan(before.height+20);
  await page.getByRole('button',{name:'첫 컷 만들기'}).click();
  await expect(page.locator('.web-panel')).toHaveCount(1);
  await page.getByRole('button',{name:'도구 펼치기'}).click();
  await page.getByRole('button',{name:'너비 맞춤'}).click();
  await expect(page.locator('.web-panel')).toHaveCount(1);
  await page.setViewportSize({width:1280,height:800});
  await expect(page.getByRole('button',{name:'도구 접기'})).toBeHidden();
  await expect(page.getByRole('button',{name:'너비 맞춤'})).toBeVisible();
});

test('compact mobile toolbar keeps active drawing and selection exit buttons available',async({page})=>{
  await page.setViewportSize({width:320,height:568});
  await page.goto(studio);
  await page.getByRole('button',{name:'여러 개 선택'}).click();
  await page.getByRole('button',{name:'도구 접기'}).click();
  await page.getByRole('button',{name:'선택 마침'}).click();
  await expect(page.getByRole('button',{name:'선택 마침'})).toBeHidden();
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  await expect(page.getByLabel('펜 그리기 영역')).toBeVisible();
  await page.getByRole('button',{name:'✎ 펜 종료'}).click();
  await expect(page.getByLabel('펜 그리기 영역')).toBeHidden();
  await page.getByRole('button',{name:'도구 펼치기'}).click();
  await expect(page.getByRole('button',{name:'여러 개 선택'})).toHaveAttribute('aria-pressed','false');
});
async function dropImage(page,selector,buffer){
  await page.evaluate(({selector,bytes})=>{
    const file=new File([new Uint8Array(bytes)],'dropped.png',{type:'image/png'});
    const transfer=new DataTransfer();transfer.items.add(file);
    const target=document.querySelector(selector);
    target.dispatchEvent(new DragEvent('dragover',{bubbles:true,cancelable:true,dataTransfer:transfer}));
    target.dispatchEvent(new DragEvent('drop',{bubbles:true,cancelable:true,dataTransfer:transfer}));
  },{selector,bytes:[...buffer]});
}

test('dropping an image on a panel fills it while canvas drop creates another panel',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  const icon=fs.readFileSync(new URL('../assets/music-play.png',import.meta.url));
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await dropImage(page,'.web-panel',icon);
  await expect(page.locator('.web-panel img')).toHaveCount(1);
  await expect(page.locator('.web-panel')).toHaveCount(1);
  await dropImage(page,'.web-canvas',icon);
  await expect(page.locator('.web-panel img')).toHaveCount(2);
  await expect(page.locator('.web-panel')).toHaveCount(2);
});

test('dragging a library image replaces a panel or creates a new one',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  const icon=fs.readFileSync(new URL('../assets/music-play.png',import.meta.url));
  await page.locator('input[type=file][accept="image/*"]').setInputFiles({name:'library.png',mimeType:'image/png',buffer:icon});
  await expect(page.locator('.web-assets button')).toHaveCount(1);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.evaluate(()=>{
    const transfer=new DataTransfer();
    document.querySelector('.web-assets button').dispatchEvent(new DragEvent('dragstart',{bubbles:true,dataTransfer:transfer}));
    const panel=document.querySelector('.web-panel:last-child');
    panel.dispatchEvent(new DragEvent('dragover',{bubbles:true,cancelable:true,dataTransfer:transfer}));
    panel.dispatchEvent(new DragEvent('drop',{bubbles:true,cancelable:true,dataTransfer:transfer}));
  });
  await expect(page.locator('.web-panel img')).toHaveCount(2);
  await expect(page.locator('.web-panel')).toHaveCount(2);
  await page.evaluate(()=>{
    const transfer=new DataTransfer();
    document.querySelector('.web-assets button').dispatchEvent(new DragEvent('dragstart',{bubbles:true,dataTransfer:transfer}));
    const canvas=document.querySelector('.web-canvas');
    canvas.dispatchEvent(new DragEvent('drop',{bubbles:true,cancelable:true,dataTransfer:transfer}));
  });
  await expect(page.locator('.web-panel')).toHaveCount(3);
  await expect(page.locator('.web-assets button')).toHaveCount(1);
});

test('shift selection moves and deletes two panels together with undo',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  const layers=page.locator('.web-layers > div > button:first-child');
  await layers.first().click();
  await layers.nth(1).click({modifiers:['Shift']});
  await expect(page.locator('.web-panel.is-group-selected')).toHaveCount(2);
  const panels=page.locator('.web-panel');
  const before=await panels.evaluateAll(items=>items.map(item=>Number.parseFloat(item.style.left)));
  const zoom=await panels.first().evaluate(item=>Number.parseFloat(item.style.width)/580);
  await page.keyboard.press('ArrowRight');
  await expect.poll(async()=>(await panels.evaluateAll(items=>items.map(item=>Number.parseFloat(item.style.left)))).map((x,i)=>Math.round((x-before[i])/zoom))).toEqual([1,1]);
  await page.keyboard.press('Control+z');
  await expect.poll(async()=>panels.evaluateAll(items=>items.map(item=>Number.parseFloat(item.style.left)))).toEqual(before);
  await page.getByRole('button',{name:'왼쪽',exact:true}).click();
  await expect.poll(async()=>panels.evaluateAll(items=>items.map(item=>Number.parseFloat(item.style.left)))).toEqual([before[1],before[1]]);
  await page.keyboard.press('Control+z');
  await expect.poll(async()=>panels.evaluateAll(items=>items.map(item=>Number.parseFloat(item.style.left)))).toEqual(before);
  const top=await panels.last().boundingBox();
  await page.mouse.move(top.x+top.width/2,top.y+top.height/2);
  await page.mouse.down();
  await page.mouse.move(top.x+top.width/2+36,top.y+top.height/2+20,{steps:5});
  await page.mouse.up();
  const dragged=await panels.evaluateAll(items=>items.map(item=>Number.parseFloat(item.style.left)));
  expect(dragged[0]).toBeGreaterThan(before[0]);
  expect(Math.abs((dragged[0]-before[0])-(dragged[1]-before[1]))).toBeLessThan(0.1);
  await page.keyboard.press('Control+z');
  await expect.poll(async()=>panels.evaluateAll(items=>items.map(item=>Number.parseFloat(item.style.left)))).toEqual(before);
  await page.keyboard.press('Delete');
  await expect(panels).toHaveCount(0);
  await page.keyboard.press('Control+z');
  await expect(panels).toHaveCount(2);
});

test('mobile multi-select mode selects panels without a shift key',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:'레이어·속성'}).click();
  await page.getByRole('button',{name:'여러 개 선택'}).click();
  const layers=page.locator('.web-layers > div > button:first-child');
  await layers.nth(1).click();
  await expect(page.locator('.web-panel.is-group-selected')).toHaveCount(2);
  await page.getByRole('button',{name:'선택 마침'}).click();
  await expect(page.locator('.web-panel.is-group-selected')).toHaveCount(2);
});

test('dragging empty canvas selects intersecting panels in either direction',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  const canvas=page.locator('.web-canvas');
  const rect=await canvas.boundingBox();
  const zoom=rect.width/690;
  const near={x:rect.x+10*zoom,y:rect.y+10*zoom};
  const far={x:rect.x+660*zoom,y:rect.y+600*zoom};
  await page.mouse.move(near.x,near.y);await page.mouse.down();
  await page.mouse.move(far.x,far.y,{steps:7});
  await expect(page.locator('.web-selection-marquee')).toBeVisible();
  await page.mouse.up();
  await expect(page.locator('.web-panel.is-group-selected')).toHaveCount(2);
  await page.mouse.click(near.x,near.y);
  await expect(page.locator('.web-panel.is-group-selected')).toHaveCount(0);
  await page.mouse.move(far.x,far.y);await page.mouse.down();
  await page.mouse.move(near.x,near.y,{steps:7});await page.mouse.up();
  await expect(page.locator('.web-panel.is-group-selected')).toHaveCount(2);
  await page.getByRole('button',{name:'T 텍스트'}).click();
  await page.locator('.web-right .web-metrics label').filter({hasText:'위쪽'}).locator('input').first().fill('800');
  await page.keyboard.down('Shift');
  await page.mouse.move(near.x,near.y);await page.mouse.down();
  await page.mouse.move(far.x,far.y,{steps:7});await page.mouse.up();
  await page.keyboard.up('Shift');
  await expect(page.locator('.web-element.is-group-selected')).toHaveCount(3);
  await page.mouse.click(near.x,near.y);
  await expect(page.locator('.web-element.is-group-selected')).toHaveCount(0);
  await page.keyboard.press('Control+a');
  await expect(page.locator('.web-element.is-group-selected')).toHaveCount(3);
});

test('smart guides snap dragged panels and Alt temporarily bypasses snapping',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.locator('.web-right .web-metrics label').filter({hasText:'왼쪽'}).locator('input').first().fill('160');
  const panels=page.locator('.web-panel');
  const zoom=await panels.first().evaluate(item=>Number.parseFloat(item.style.width)/580);
  const left=()=>panels.evaluateAll(items=>items.map(item=>Number.parseFloat(item.style.left)));
  const near=await panels.nth(1).boundingBox();
  await page.mouse.move(near.x+near.width/2,near.y+near.height/2);await page.mouse.down();
  await page.mouse.move(near.x+near.width/2-90*zoom,near.y+near.height/2,{steps:6});
  await expect(page.locator('.web-near-guide.vertical')).toBeVisible();
  await page.mouse.up();
  await expect(page.locator('.web-near-guide')).toHaveCount(0);
  await page.keyboard.press('Control+z');
  const dragSecond=async(alt=false,expectGuide=true)=>{
    const box=await panels.nth(1).boundingBox();
    if(alt)await page.keyboard.down('Alt');
    await page.mouse.move(box.x+box.width/2,box.y+box.height/2);
    await page.mouse.down();
    await page.mouse.move(box.x+box.width/2-101*zoom,box.y+box.height/2,{steps:6});
    if(expectGuide)await expect(page.locator('.web-snap-guide.vertical')).toBeVisible();
    await page.mouse.up();
    if(alt)await page.keyboard.up('Alt');
  };
  await dragSecond();
  await expect.poll(async()=>{const x=await left();return Math.round((x[1]-x[0])/zoom)}).toBe(0);
  await page.keyboard.press('Control+z');
  await expect.poll(async()=>{const x=await left();return Math.round((x[1]-x[0])/zoom)}).toBe(105);
  await dragSecond(true,false);
  await expect.poll(async()=>{const x=await left();return Math.round((x[1]-x[0])/zoom)}).toBe(4);
  await page.keyboard.press('Control+z');
  await page.getByRole('button',{name:'자석 정렬 켜짐'}).click();
  await expect(page.getByRole('button',{name:'자석 정렬 꺼짐'})).toHaveAttribute('aria-pressed','false');
  await dragSecond(false,false);
  await expect.poll(async()=>{const x=await left();return Math.round((x[1]-x[0])/zoom)}).toBe(4);
});

test('smart snapping keeps a selected group together at the canvas edge',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  const layers=page.locator('.web-layers > div > button:first-child');
  await layers.first().click();
  await layers.nth(1).click({modifiers:['Shift']});
  const panels=page.locator('.web-panel');
  const zoom=await panels.first().evaluate(item=>Number.parseFloat(item.style.width)/580);
  const box=await panels.last().boundingBox();
  await page.mouse.move(box.x+box.width/2,box.y+box.height/2);
  await page.mouse.down();
  await page.mouse.move(box.x+box.width/2-51*zoom,box.y+box.height/2,{steps:6});
  await expect(page.locator('.web-snap-guide.vertical')).toBeVisible();
  await page.mouse.up();
  await expect.poll(async()=>panels.evaluateAll(items=>items.map(item=>Number.parseFloat(item.style.left)))).toEqual([0,0]);
  await page.keyboard.press('Control+z');
  await expect.poll(async()=>panels.evaluateAll((items,scale)=>items.map(item=>Math.round(Number.parseFloat(item.style.left)/scale)),zoom)).toEqual([55,55]);
});

test('mobile image import creates a panel and the library reuses it',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  const icon=fs.readFileSync(new URL('../assets/music-play.png',import.meta.url));
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.locator('input[type=file][accept="image/*"]').setInputFiles({name:'first.png',mimeType:'image/png',buffer:icon});
  const panel=page.locator('.web-panel');
  await expect(panel).toHaveCount(1);
  await expect(panel.locator('.web-panel-content img')).toBeVisible();
  await expect(page.locator('.web-app')).toHaveAttribute('data-mobile-tab','canvas');
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.locator('.web-assets button').first().click();
  await expect(panel).toHaveCount(1);
  await expect(panel.locator('.web-panel-content img')).toBeVisible();
});

test('imported portrait stays complete in its panel and PNG export',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  const imageData=await page.evaluate(()=>{
    const canvas=document.createElement('canvas');canvas.width=40;canvas.height=100;
    const ctx=canvas.getContext('2d');
    for(const [y,h,color] of [[0,34,'#ff0000'],[34,33,'#00ff00'],[67,33,'#0000ff']]){ctx.fillStyle=color;ctx.fillRect(0,y,40,h)}
    return canvas.toDataURL('image/png');
  });
  const portrait=Buffer.from(imageData.split(',')[1],'base64');
  await page.getByRole('button',{name:'▣ 컷'}).click();
  const upload=()=>page.locator('input[type=file][accept="image/*"]').setInputFiles({name:'portrait.png',mimeType:'image/png',buffer:portrait});
  await upload();
  const panel=page.locator('.web-panel');
  const image=panel.locator('.web-panel-content img');
  await expect(image).toHaveCSS('object-fit','contain');
  await expect(page.getByRole('button',{name:'원본 전체 보이기'})).toHaveAttribute('aria-pressed','true');
  const download=page.waitForEvent('download');
  await page.getByRole('button',{name:'PNG 초안'}).click();
  const zip=await (await download).createReadStream().then(async stream=>{const chunks=[];for await(const chunk of stream)chunks.push(chunk);return Buffer.concat(chunks)});
  const png=firstPngFromZip(zip);
  const colors=await page.evaluate(async base64=>{
    const image=new Image();image.src=`data:image/png;base64,${base64}`;await image.decode();
    const canvas=document.createElement('canvas');canvas.width=image.width;canvas.height=image.height;
    const ctx=canvas.getContext('2d');ctx.drawImage(image,0,0);
    return{top:[...ctx.getImageData(345,120,1,1).data],bottom:[...ctx.getImageData(345,520,1,1).data]};
  },png.toString('base64'));
  expect(colors.top[0]).toBeGreaterThan(200);
  expect(colors.bottom[2]).toBeGreaterThan(200);
  await page.getByRole('button',{name:'컷 채우기',exact:true}).click();
  await expect(image).toHaveCSS('object-fit','cover');
  await panel.getByRole('button',{name:'이미지 위치 조절'}).click();
  const guide=page.locator('.web-image-composition-guide');
  await expect(guide).toBeVisible();
  const guideBox=await guide.boundingBox(),panelBox=await panel.boundingBox();
  expect(guideBox.height).toBeGreaterThan(panelBox.height);
  await panel.getByRole('button',{name:'위치 조절 끝'}).click();
  await expect(guide).toHaveCount(0);
  await page.locator('.web-right .web-metrics label').filter({hasText:'이미지 좌우'}).locator('input').first().fill('55');
  await page.getByRole('button',{name:'원본 전체 보이기'}).click();
  await expect(image).toHaveCSS('object-fit','contain');
  await expect(image).toHaveCSS('transform','matrix(1, 0, 0, 1, 0, 0)');
  await page.getByRole('button',{name:'컷 채우기',exact:true}).click();
  await upload();
  await expect(image).toHaveCSS('object-fit','contain');
});

test('mobile image properties expose full-image and fill choices',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  const icon=fs.readFileSync(new URL('../assets/music-play.png',import.meta.url));
  await page.locator('input[type=file][accept="image/*"]').setInputFiles({name:'mobile.png',mimeType:'image/png',buffer:icon});
  await page.getByRole('button',{name:'레이어·속성'}).click();
  await expect(page.getByRole('button',{name:'원본 전체 보이기'})).toBeVisible();
  await expect(page.getByRole('button',{name:'컷 채우기',exact:true})).toBeVisible();
  await expect(page.getByRole('button',{name:'원본 전체 보이기'})).toHaveAttribute('aria-pressed','true');
  await page.getByRole('button',{name:'컷 채우기',exact:true}).click();
  await expect(page.getByRole('button',{name:'컷 채우기',exact:true})).toHaveAttribute('aria-pressed','true');
  await page.getByRole('button',{name:'원본 전체 보이기'}).click();
  await expect(page.locator('.web-panel img')).toHaveCSS('object-fit','contain');
});

test('several images become separate panels and extend the canvas',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  const icon=fs.readFileSync(new URL('../assets/music-play.png',import.meta.url));
  await page.locator('input[type=file][accept="image/*"]').setInputFiles(['one.png','two.png','three.png'].map(name=>({name,mimeType:'image/png',buffer:icon})));
  const panels=page.locator('.web-panel');
  await expect(panels).toHaveCount(3);
  await expect(panels.locator('img')).toHaveCount(3);
  const boxes=await panels.evaluateAll(nodes=>nodes.map(node=>({top:Number.parseFloat(node.style.top),height:Number.parseFloat(node.style.height)})));
  expect(boxes[1].top).toBeGreaterThan(boxes[0].top+boxes[0].height);
  expect(boxes[2].top).toBeGreaterThan(boxes[1].top+boxes[1].height);
  const canvasHeight=await page.locator('.web-canvas').evaluate(node=>Number.parseFloat(node.style.height));
  expect(canvasHeight).toBeGreaterThan(boxes[2].top+boxes[2].height);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await expect(page.locator('.web-assets button')).toHaveCount(3);
});

test('mobile panel can split left and right and undo restores the original',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.getByRole('button',{name:'좌우로 나누기'}).click();
  const panels=page.locator('.web-panel');
  await expect(panels).toHaveCount(2);
  const boxes=await panels.evaluateAll(nodes=>nodes.map(node=>({left:Number.parseFloat(node.style.left),width:Number.parseFloat(node.style.width)})));
  expect(boxes[1].left).toBeGreaterThan(boxes[0].left+boxes[0].width);
  await page.getByRole('button',{name:'되돌리기'}).click();
  await expect(panels).toHaveCount(1);
  await panels.first().click();
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.getByRole('button',{name:'위아래로 나누기'}).click();
  await expect(panels).toHaveCount(2);
  const rows=await panels.evaluateAll(nodes=>nodes.map(node=>({top:Number.parseFloat(node.style.top),height:Number.parseFloat(node.style.height)})));
  expect(rows[1].top).toBeGreaterThan(rows[0].top+rows[0].height);
});

test('splitting an illustrated panel keeps the original image composition in PNG',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  const image=await page.evaluate(()=>{const canvas=document.createElement('canvas');canvas.width=20;canvas.height=10;const ctx=canvas.getContext('2d');ctx.fillStyle='#f00';ctx.fillRect(0,0,10,10);ctx.fillStyle='#00f';ctx.fillRect(10,0,10,10);return canvas.toDataURL('image/png').split(',')[1]});
  await page.locator('input[type=file][accept="image/*"]').setInputFiles({name:'halves.png',mimeType:'image/png',buffer:Buffer.from(image,'base64')});
  await page.getByRole('button',{name:'좌우로 나누기'}).click();
  await expect(page.locator('.web-panel img')).toHaveCount(2);
  const download=page.waitForEvent('download');
  await page.getByRole('button',{name:'PNG 초안'}).click();
  const png=firstPngFromZip(await (await download).createReadStream().then(async stream=>{const chunks=[];for await(const chunk of stream)chunks.push(chunk);return Buffer.concat(chunks)}));
  const colors=await page.evaluate(async encoded=>{const image=new Image();image.src='data:image/png;base64,'+encoded;await image.decode();const canvas=document.createElement('canvas');canvas.width=image.width;canvas.height=image.height;const ctx=canvas.getContext('2d');ctx.drawImage(image,0,0);return {left:[...ctx.getImageData(200,300,1,1).data],right:[...ctx.getImageData(500,300,1,1).data]}},png.toString('base64'));
  expect(colors.left[0]).toBeGreaterThan(200);expect(colors.left[2]).toBeLessThan(50);
  expect(colors.right[2]).toBeGreaterThan(200);expect(colors.right[0]).toBeLessThan(50);
});

test('touch-sized image adjustment moves artwork inside a panel without moving the panel',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  const icon=fs.readFileSync(new URL('../assets/music-play.png',import.meta.url));
  await page.locator('input[type=file][accept="image/*"]').setInputFiles({name:'art.png',mimeType:'image/png',buffer:icon});
  const panel=page.locator('.web-panel');
  const before=await panel.boundingBox();
  await panel.getByRole('button',{name:'이미지 위치 조절'}).click();
  const point={x:before.x+before.width*.4,y:before.y+before.height*.5};
  await page.mouse.move(point.x,point.y);await page.mouse.down();
  await page.mouse.move(point.x+38,point.y+22,{steps:5});await page.mouse.up();
  const after=await panel.boundingBox();
  expect(after.x).toBeCloseTo(before.x,0);
  expect(after.y).toBeCloseTo(before.y,0);
  const transform=await panel.locator('.web-panel-content img').evaluate(node=>getComputedStyle(node).transform);
  const [,x,y]=transform.match(/matrix\(1, 0, 0, 1, ([\d.]+), ([\d.]+)\)/)||[];
  expect(Number(x)).toBeGreaterThan(30);
  expect(Number(y)).toBeGreaterThan(15);
  await panel.getByRole('button',{name:'위치 조절 끝'}).click();
});

test('image adjustment responds to a phone touch gesture',async({browser})=>{
  const context=await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
  const page=await context.newPage();
  try{
    await page.goto(studio);
    const icon=fs.readFileSync(new URL('../assets/music-play.png',import.meta.url));
    await page.locator('input[type=file][accept="image/*"]').setInputFiles({name:'touch.png',mimeType:'image/png',buffer:icon});
    const panel=page.locator('.web-panel'),before=await panel.boundingBox();
    await panel.getByRole('button',{name:'이미지 위치 조절'}).click();
    const x=before.x+before.width*.4,y=before.y+before.height*.5,cdp=await context.newCDPSession(page);
    await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});
    await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x+32,y:y+24}]});
    await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
    const transform=await panel.locator('.web-panel-content img').evaluate(node=>getComputedStyle(node).transform);
    expect(Number(transform.match(/matrix\(1, 0, 0, 1, ([\d.]+),/)?.[1])).toBeGreaterThan(20);
    expect((await panel.boundingBox()).x).toBeCloseTo(before.x,0);
  }finally{await context.close()}
});

test('two-finger image pinch zooms artwork without resizing its panel and undo restores it',async({browser})=>{
  const context=await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
  const page=await context.newPage();
  try{
    await page.goto(studio);
    const icon=fs.readFileSync(new URL('../assets/music-play.png',import.meta.url));
    await page.locator('input[type=file][accept="image/*"]').setInputFiles({name:'pinch.png',mimeType:'image/png',buffer:icon});
    const panel=page.locator('.web-panel'),before=await panel.boundingBox();
    await panel.getByRole('button',{name:'이미지 위치 조절'}).click();
    const x=before.x+before.width*.5,y=before.y+before.height*.5,cdp=await context.newCDPSession(page);
    await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:x-25,y},{x:x+25,y}]});
    await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x-55,y:y-10},{x:x+55,y:y+10}]});
    await expect.poll(()=>panel.locator('.web-panel-content img').evaluate(node=>getComputedStyle(node).transform)).toMatch(/matrix\((?:2|1\.[5-9])/);
    await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
    await expect.poll(()=>panel.locator('.web-panel-content img').evaluate(node=>getComputedStyle(node).transform)).toMatch(/matrix\((?:2|1\.[5-9])/);
    expect((await panel.boundingBox()).width).toBeCloseTo(before.width,0);
    await page.getByRole('button',{name:'↶ 되돌리기'}).click();
    await expect.poll(()=>panel.locator('.web-panel-content img').evaluate(node=>getComputedStyle(node).transform)).toMatch(/matrix\(1, 0, 0, 1,/);
  }finally{await context.close()}
});
test('two-finger canvas pinch changes only the mobile viewing zoom',async({browser})=>{
  const context=await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
  const page=await context.newPage();
  try{
    await page.goto(studio);
    const canvas=page.locator('.web-canvas'),before=await canvas.boundingBox();
    const x=before.x+before.width*.5,y=before.y+180,cdp=await context.newCDPSession(page);
    await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:x-25,y},{x:x+25,y}]});
    await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x-60,y},{x:x+60,y}]});
    await expect.poll(async()=>(await canvas.boundingBox()).width).toBeGreaterThan(before.width*1.25);
    await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
    await expect(canvas).toHaveCSS('background-color','rgb(255, 255, 255)');
    await expect(page.locator('.web-panel')).toHaveCount(0);
  }finally{await context.close()}
});
test('mobile first-use guide starts a panel and a typed bubble can still be dragged',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  const guide=page.locator('.web-empty-guide');
  await expect(guide).toBeVisible();
  await guide.getByRole('button',{name:'첫 컷 만들기'}).click();
  await expect(guide).toHaveCount(0);
  await expect(page.locator('.web-panel')).toHaveCount(1);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  const bubble=page.locator('.web-bubble');
  await page.getByRole('textbox',{name:'말풍선에 바로 글쓰기'}).fill('이동 테스트');
  const before=await bubble.boundingBox();
  const handle=bubble.getByRole('button',{name:'선택 요소 이동'});
  const point=await handle.boundingBox();
  await page.mouse.move(point.x+point.width/2,point.y+point.height/2);
  await page.mouse.down();await page.mouse.move(point.x+point.width/2+32,point.y+point.height/2+24,{steps:5});await page.mouse.up();
  const after=await bubble.boundingBox();
  expect(after.x).toBeGreaterThan(before.x+20);
  expect(after.y).toBeGreaterThan(before.y+12);
  await expect(bubble).toContainText('이동 테스트');
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
});

test('canvas alignment controls center and edge-place a panel without moving a locked one',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.getByRole('button',{name:'가로 가운데'}).click();
  await page.getByRole('button',{name:'위쪽'}).click();
  await expect(page.getByLabel('왼쪽', {exact:true})).toHaveValue('55');
  await expect(page.getByLabel('위쪽',{exact:true})).toHaveValue('0');
  await page.getByRole('button',{name:'오른쪽',exact:true}).click();
  await expect(page.getByLabel('왼쪽',{exact:true})).toHaveValue('110');
  await page.locator('.web-layers .active button[title="잠금 전환"]').click();
  await expect(page.getByRole('button',{name:'왼쪽',exact:true})).toBeDisabled();
});

test('web editor reorders layers and keeps rotation, image filter and text alignment through save',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.locator('.web-layers>div').last().locator('button').first().click();
  const first=page.locator('.web-panel.is-selected');
  const before=Number(await first.evaluate(el=>getComputedStyle(el).zIndex));
  await page.locator('.web-layers .active').getByRole('button',{name:'레이어 앞으로'}).click();
  expect(Number(await first.evaluate(el=>getComputedStyle(el).zIndex))).toBeGreaterThan(before);
  await page.getByLabel('회전 각도').fill('18');
  await expect(first).toHaveCSS('transform',/matrix/);
  const icon=fs.readFileSync(new URL('../assets/music-play.png',import.meta.url));
  await page.locator('input[type=file][accept="image/*"]').setInputFiles({name:'color.png',mimeType:'image/png',buffer:icon});
  await page.getByLabel('이미지 필터').selectOption('bw');
  await expect(first.locator('img')).toHaveCSS('filter','grayscale(1)');
  await page.getByRole('button',{name:'T 텍스트'}).click();
  await page.locator('.web-right textarea').fill('정렬 검사');
  await page.getByLabel('글 정렬').selectOption('right');
  await page.getByLabel('글꼴').selectOption('serif');
  await page.getByLabel('굵기').selectOption('900');
  await page.getByLabel('줄 간격').selectOption('1.8');
  await expect(page.locator('.web-text-content')).toHaveCSS('text-align','right');
  await expect(page.locator('.web-text-content')).toHaveCSS('font-family','serif');
  await expect(page.locator('.web-text-content')).toHaveCSS('font-weight','900');
  expect(await page.locator('.web-text-content').evaluate(node=>node.style.lineHeight)).toBe('1.8');
  const savePromise=page.waitForEvent('download');
  await page.getByRole('button',{name:'저장',exact:true}).click();
  const saved=await savePromise;
  const bytes=await saved.createReadStream().then(async stream=>{const chunks=[];for await(const chunk of stream)chunks.push(chunk);return Buffer.concat(chunks)});
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'styles.wtoon',mimeType:'application/octet-stream',buffer:bytes});
  await expect(page.locator('.web-text-content')).toHaveCSS('text-align','right');
  await expect(page.locator('.web-text-content')).toHaveCSS('font-family','serif');
  await expect(page.locator('.web-text-content')).toHaveCSS('font-weight','900');
  await page.locator('.web-text').click();
  await expect(page.getByLabel('줄 간격')).toHaveValue('1.8');
  await expect(page.locator('.web-panel img')).toHaveCSS('filter','grayscale(1)');
  const pngPromise=page.waitForEvent('download');
  await page.getByRole('button',{name:'PNG 초안'}).click();
  const png=await pngPromise;
  expect(png.suggestedFilename()).toMatch(/\.zip$/);
});

test('mobile bubble typography edits the canvas and exports a PNG draft',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.locator('.web-right textarea').fill('첫 줄\n둘째 줄');
  await page.getByLabel('글꼴').selectOption('monospace');
  await page.locator('.web-typography-controls select').nth(1).selectOption('400');
  await page.getByLabel('줄 간격').selectOption('2');
  await page.getByRole('button',{name:'캔버스',exact:true}).click();
  const bubble=page.locator('.web-bubble-content');
  await expect(bubble).toHaveCSS('font-family','monospace');
  await expect(bubble).toHaveCSS('font-weight','400');
  expect(await bubble.evaluate(node=>node.style.lineHeight)).toBe('2');
  const download=page.waitForEvent('download');

  await page.getByRole('button',{name:'PNG 초안'}).click();
  const first=await (await download).createReadStream().then(async stream=>{const chunks=[];for await(const chunk of stream)chunks.push(chunk);return Buffer.concat(chunks)});
  const widePng=firstPngFromZip(first);
  expect(widePng.length).toBeGreaterThan(100);
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.getByLabel('줄 간격').selectOption('1');
  await page.getByRole('button',{name:'캔버스',exact:true}).click();
  const nextDownload=page.waitForEvent('download');

  await page.getByRole('button',{name:'PNG 초안'}).click();
  const second=await (await nextDownload).createReadStream().then(async stream=>{const chunks=[];for await(const chunk of stream)chunks.push(chunk);return Buffer.concat(chunks)});
  expect(firstPngFromZip(second).equals(widePng)).toBe(false);
});

test('text effect presets survive save and change the PNG artwork',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'T 텍스트'}).click();
  await page.locator('.web-right textarea').fill('효과 검사');
  await page.getByRole('combobox',{name:'글자 효과'}).selectOption('ink');
  await expect(page.locator('.web-text-content')).not.toHaveCSS('text-shadow','none');
  const savedDownload=page.waitForEvent('download');
  await page.getByRole('button',{name:'저장',exact:true}).click();
  const saved=await (await savedDownload).createReadStream().then(async stream=>{const chunks=[];for await(const chunk of stream)chunks.push(chunk);return Buffer.concat(chunks)});
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'effects.wtoon',mimeType:'application/octet-stream',buffer:saved});
  await page.locator('.web-text').click();
  await expect(page.getByRole('combobox',{name:'글자 효과'})).toHaveValue('ink');
  const inkDownload=page.waitForEvent('download');
  await page.getByRole('button',{name:'PNG 초안'}).click();
  const ink=await (await inkDownload).createReadStream().then(async stream=>{const chunks=[];for await(const chunk of stream)chunks.push(chunk);return Buffer.concat(chunks)});
  await page.getByRole('combobox',{name:'글자 효과'}).selectOption('plain');
  const plainDownload=page.waitForEvent('download');
  await page.getByRole('button',{name:'PNG 초안'}).click();
  const plain=await (await plainDownload).createReadStream().then(async stream=>{const chunks=[];for await(const chunk of stream)chunks.push(chunk);return Buffer.concat(chunks)});
  expect(firstPngFromZip(ink).equals(firstPngFromZip(plain))).toBe(false);
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  await page.getByRole('combobox',{name:'글자 효과'}).selectOption('neon');
  await expect(page.locator('.web-bubble-content')).not.toHaveCSS('text-shadow','none');
});

test('canvas resize handles and editing shortcuts work without hijacking text input',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  const panel=page.locator('.web-panel');
  const before=await panel.boundingBox();
  const handle=panel.getByRole('button',{name:'크기 조절 se'});
  const point=await handle.boundingBox();
  await page.mouse.move(point.x+point.width/2,point.y+point.height/2);
  await page.mouse.down();await page.mouse.move(point.x+point.width/2+60,point.y+point.height/2+40,{steps:5});await page.mouse.up();
  const after=await panel.boundingBox();
  expect(after.width).toBeGreaterThan(before.width+30);
  expect(after.height).toBeGreaterThan(before.height+20);
  await page.locator('.web-toolbar__heading strong').click();
  await page.keyboard.press('Control+d');
  await expect(page.locator('.web-panel')).toHaveCount(2);
  await page.keyboard.press('Delete');
  await expect(page.locator('.web-panel')).toHaveCount(1);
  await page.locator('.web-panel').click({button:'right'});
  await expect(page.getByRole('menu')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(page.getByRole('menu')).toHaveCount(0);
  await page.locator('.web-canvas').click({button:'right',position:{x:5,y:5}});
  await expect(page.getByRole('menu',{name:'캔버스 메뉴'})).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(page.getByRole('menu')).toHaveCount(0);
});

test('bubble size can be changed with a touch-sized handle on mobile',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  const bubble=page.locator('.web-bubble');
  const before=await bubble.boundingBox();
  const handle=bubble.getByRole('button',{name:'크기 조절 se'});
  const point=await handle.boundingBox();
  await page.mouse.move(point.x+point.width/2,point.y+point.height/2);
  await page.mouse.down();await page.mouse.move(point.x+point.width/2+50,point.y+point.height/2+30,{steps:4});await page.mouse.up();
  const after=await bubble.boundingBox();
  expect(after.width).toBeGreaterThan(before.width+20);
  expect(after.height).toBeGreaterThan(before.height+10);
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
});

test('bubble variants, inline text, context actions and sidebar scroll work',async({page})=>{
  await page.setViewportSize({width:1280,height:650});
  await page.goto(studio);
  await page.getByRole('button',{name:'생각',exact:true}).click();
  await expect(page.locator('.web-bubble')).toHaveCount(1);
  await page.getByRole('textbox',{name:'말풍선에 바로 글쓰기'}).fill('캔버스에서 바로 쓴 대사');
  await expect(page.locator('.web-bubble')).toContainText('캔버스에서 바로 쓴 대사');
  await page.locator('.web-bubble').click({button:'right',position:{x:5,y:5}});
  await expect(page.getByRole('menu')).toBeVisible();
  await page.getByRole('menuitem',{name:'복제'}).click();
  await expect(page.locator('.web-bubble')).toHaveCount(2);
  const sidebar=await page.locator('.web-right').evaluate(el=>({height:el.clientHeight,content:el.scrollHeight,overflow:getComputedStyle(el).overflowY,track:getComputedStyle(el).scrollbarColor}));
  expect(sidebar.content).toBeGreaterThan(sidebar.height);
  expect(sidebar.overflow).toBe('auto');
  expect(sidebar.track).toContain('rgb');
  await page.locator('.web-right').evaluate(el=>el.scrollTop=el.scrollHeight);
  expect(await page.locator('.web-right').evaluate(el=>el.scrollTop)).toBeGreaterThan(0);
});

test('blank canvas right-click places elements at the chosen point',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  const canvas=page.locator('.web-canvas');
  await canvas.click({button:'right',position:{x:280,y:340}});
  await expect(page.getByRole('menu',{name:'캔버스 메뉴'})).toBeVisible();
  await page.getByRole('menuitem',{name:'말풍선 추가'}).click();
  const canvasBox=await canvas.boundingBox(),bubbleBox=await page.locator('.web-bubble').boundingBox();
  expect(Math.abs(bubbleBox.x-canvasBox.x-280)).toBeLessThan(3);
  expect(Math.abs(bubbleBox.y-canvasBox.y-340)).toBeLessThan(3);
});

test('selected bubble changes kind in place from thumbnails and right-click',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  await page.getByRole('textbox',{name:'말풍선에 바로 글쓰기'}).fill('같은 말풍선 유지');
  await page.getByRole('button',{name:'구름',exact:true}).click();
  await expect(page.getByLabel('말풍선 유형')).toHaveValue('cloud');
  await expect(page.locator('.web-bubble')).toHaveCount(1);
  await page.locator('.web-bubble').click({button:'right',position:{x:5,y:5}});
  await page.getByRole('menuitem',{name:'외침'}).click();
  await expect(page.getByLabel('말풍선 유형')).toHaveValue('shout');
  await expect(page.locator('.web-bubble')).toHaveCount(1);
  await expect(page.locator('.web-bubble')).toContainText('같은 말풍선 유지');
});

test('element copy, cut and paste work from canvas menu and keyboard',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.locator('.web-panel').click({button:'right',position:{x:5,y:5}});
  await page.getByRole('menuitem',{name:'요소 복사'}).click();
  await page.locator('.web-canvas').click({button:'right',position:{x:5,y:5}});
  await page.getByRole('menuitem',{name:'여기에 붙여넣기'}).click();
  await expect(page.locator('.web-panel')).toHaveCount(2);
  await page.keyboard.press('Control+x');
  await expect(page.locator('.web-panel')).toHaveCount(1);
  await page.keyboard.press('Control+v');
  await expect(page.locator('.web-panel')).toHaveCount(2);
  await page.keyboard.press('Control+z');
  await expect(page.locator('.web-panel')).toHaveCount(1);
});

test('mobile tools can paste a copied bubble without intercepting dialogue editing',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.getByRole('button',{name:'요소 복사'}).click();
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▤ 붙여넣기'}).click();
  await expect(page.locator('.web-bubble')).toHaveCount(2);
  const dialogue=page.getByRole('textbox',{name:'말풍선에 바로 글쓰기'});
  await dialogue.fill('대사는 편집 중');
  await dialogue.press('Control+v');
  await expect(page.locator('.web-bubble')).toHaveCount(2);
});

test('copying an illustrated panel preserves its image and undo history',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  const icon=fs.readFileSync(new URL('../assets/music-play.png',import.meta.url));
  await page.locator('input[type=file][accept="image/*"]').setInputFiles({name:'art.png',mimeType:'image/png',buffer:icon});
  await expect(page.locator('.web-panel img')).toHaveCount(1);
  // Image rendering can precede the selection state and its shortcut handler.
  await expect(page.locator('.web-panel.is-selected')).toHaveCount(1);
  await expect(page.getByText('이미지 1장을 원본 전체가 보이게 새 컷에 배치했습니다.')).toBeVisible();
  await page.keyboard.press('Control+c');
  await page.keyboard.press('Control+v');
  await expect(page.locator('.web-panel img')).toHaveCount(2);
  const sources=await page.locator('.web-panel img').evaluateAll(images=>images.map(image=>image.getAttribute('src')));
  expect(sources[0]).toBe(sources[1]);
  await page.keyboard.press('Control+z');
  await expect(page.locator('.web-panel img')).toHaveCount(1);
});

test('mobile rotation handle turns a bubble and undo restores its angle',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  const bubble=page.locator('.web-bubble'),handle=bubble.getByRole('button',{name:'회전 조절'});
  const before=await handle.boundingBox();
  await page.mouse.move(before.x+before.width/2,before.y+before.height/2);
  await page.mouse.down();
  await page.mouse.move(before.x+before.width/2+85,before.y+before.height/2+70,{steps:6});
  await page.mouse.up();
  await expect(bubble).not.toHaveCSS('transform','matrix(1, 0, 0, 1, 0, 0)');
  await page.getByRole('button',{name:/레이어·속성/}).click();
  const angle=Number(await page.getByLabel('회전 각도').inputValue());
  expect(Math.abs(angle)).toBeGreaterThan(5);
  await page.locator('.web-right h2').filter({hasText:'선택 요소'}).click();
  await page.keyboard.press('Control+z');
  await expect(page.getByLabel('회전 각도')).toHaveValue('0');
});

test('all twelve bubble kinds draw distinct outlines in the editor',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  const thumbnails=await page.locator('.web-bubble-types canvas').evaluateAll(nodes=>nodes.map(canvas=>canvas.toDataURL()));
  expect(new Set(thumbnails).size).toBe(12);
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  const kinds=['speech','thought','shout','whisper','narration','cloud','burst','tremble','radio','rounded','system','notice'];
  const images=[];
  for(const kind of kinds){
    await page.getByLabel('말풍선 유형').selectOption(kind);
    images.push(await page.locator('.web-bubble-canvas').evaluate(canvas=>canvas.toDataURL()));
  }
  expect(new Set(images).size).toBe(kinds.length);
});

test('narrow bubble variants keep their tails attached after resizing and reopening',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  const metrics=page.locator('.web-right .web-metrics input');
  await metrics.nth(2).fill('40');
  await metrics.nth(3).fill('40');
  await page.getByLabel('꼬리 좌우').fill('999');
  await expect(page.getByLabel('꼬리 좌우')).toHaveValue('999');
  await page.getByLabel('꼬리 좌우').fill('40');
  await page.getByLabel('꼬리 상하').fill('0');
  await expect(page.getByLabel('꼬리 상하')).toHaveValue('52');
  for(const kind of ['speech','whisper','rounded','radio','cloud','burst','shout','tremble','thought']){
    await page.getByLabel('말풍선 유형').selectOption(kind);
    const bounds=await page.locator('.web-bubble').boundingBox();
    const tip=await page.getByRole('button',{name:'말풍선 꼬리 이동'}).boundingBox();
    expect(tip.x+tip.width/2,kind).toBeGreaterThanOrEqual(bounds.x);
    expect(tip.x+tip.width/2,kind).toBeLessThanOrEqual(bounds.x+bounds.width);
    const canvas=await page.locator('.web-bubble-canvas').evaluate(node=>({width:node.width,height:node.height,alpha:node.getContext('2d').getImageData(Math.floor(node.width/2),Math.floor(node.height/2),1,1).data[3]}));
    expect(canvas.width,kind).toBeGreaterThan(0);
    expect(canvas.height,kind).toBeGreaterThan(canvas.width);
    expect(canvas.alpha,kind).toBeGreaterThan(0);
  }
  await expect(page.locator('.web-status')).toContainText('임시 원고 저장됨');
  await page.reload();
  await expect(page.locator('.web-bubble')).toHaveCount(1);
  await page.locator('.web-bubble').click();
  const bounds=await page.locator('.web-bubble').boundingBox();
  const tip=await page.getByRole('button',{name:'말풍선 꼬리 이동'}).boundingBox();
  expect(tip.x+tip.width/2).toBeLessThanOrEqual(bounds.x+bounds.width);
  const handle=await page.getByRole('button',{name:'크기 조절 se'}).boundingBox();
  await page.mouse.move(handle.x+handle.width/2,handle.y+handle.height/2);
  await page.mouse.down();
  await page.mouse.move(handle.x+handle.width/2+60,handle.y+handle.height/2+40,{steps:5});
  await page.mouse.up();
  const grown=await page.locator('.web-bubble').boundingBox();
  const movedTip=await page.getByRole('button',{name:'말풍선 꼬리 이동'}).boundingBox();
  expect(grown.width).toBeGreaterThan(bounds.width);
  expect(movedTip.x+movedTip.width/2).toBeLessThanOrEqual(grown.x+grown.width);
});

test('bubble tail width and bend survive save and change preview and PNG',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  await page.getByLabel('말풍선 유형').selectOption('radio');
  const before=await page.locator('.web-bubble-canvas').evaluate(canvas=>canvas.toDataURL());
  const baselineDownload=page.waitForEvent('download');
  await page.getByRole('button',{name:'PNG 초안'}).click();
  const baseline=await (await baselineDownload).createReadStream().then(async stream=>{const chunks=[];for await(const chunk of stream)chunks.push(chunk);return Buffer.concat(chunks)});
  await expect(page.getByRole('slider',{name:'꼬리 폭'})).toBeDisabled();
  await page.getByRole('button',{name:'꼬리 폭 조절'}).click();
  await page.getByRole('slider',{name:'꼬리 폭'}).fill('110');
  await expect(page.locator('.web-tail-shape')).toContainText('110px');
  await page.getByRole('button',{name:'꼬리 휘어짐 조절'}).click();
  await page.getByRole('slider',{name:'꼬리 휘어짐'}).fill('36');
  await expect(page.getByRole('slider',{name:'꼬리 휘어짐'})).toHaveValue('36');
  expect(await page.locator('.web-bubble-canvas').evaluate(canvas=>canvas.toDataURL())).not.toBe(before);
  const changedDownload=page.waitForEvent('download');
  await page.getByRole('button',{name:'PNG 초안'}).click();
  const changed=await (await changedDownload).createReadStream().then(async stream=>{const chunks=[];for await(const chunk of stream)chunks.push(chunk);return Buffer.concat(chunks)});
  expect(firstPngFromZip(changed).equals(firstPngFromZip(baseline))).toBe(false);
  const savedDownload=page.waitForEvent('download');
  await page.getByRole('button',{name:'저장',exact:true}).click();
  const saved=await (await savedDownload).createReadStream().then(async stream=>{const chunks=[];for await(const chunk of stream)chunks.push(chunk);return Buffer.concat(chunks)});
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'tail-shape.wtoon',mimeType:'application/octet-stream',buffer:saved});
  await page.locator('.web-bubble').click();
  await page.getByRole('button',{name:'꼬리 폭 조절'}).click();
  await expect(page.getByRole('slider',{name:'꼬리 폭'})).toHaveValue('110');
  await page.getByRole('button',{name:'꼬리 휘어짐 조절'}).click();
  await expect(page.getByRole('slider',{name:'꼬리 휘어짐'})).toHaveValue('36');
});

test('new project clears the restored draft',async({page})=>{
  await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await expect(page.locator('.web-status')).toContainText('임시 원고 저장됨');
  page.once('dialog',dialog=>dialog.accept());
  await page.getByRole('button',{name:'새 원고'}).click();
  await expect(page.locator('.web-panel')).toHaveCount(0);
  await page.reload();
  await expect(page.locator('.web-panel')).toHaveCount(0);
});

test('illustrated playground card opens the isolated webtoon studio and returns home',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(playground);
  const card=page.locator('.homeWorldGrid a[href="../AIPlayground/WebtoonStudio/"]');
  await expect(card).toBeVisible();
  await expect(card.locator('img')).toHaveJSProperty('naturalWidth',320);
  await card.click();
  await expect(page).toHaveURL(studio);
  await expect(page.locator('.web-app')).toBeVisible();
  await expect(page.locator('.web-mark')).toHaveCSS('background-image',/home-icon-webtoon(?:-[\w-]+)?\.png/);
  await page.locator('.web-return').click();
  await page.getByRole('dialog',{name:'편집기를 나가시겠어요?'}).getByRole('button',{name:'나가기'}).click();
  await expect(page).toHaveURL(/\/ai-cleaner\/(?:\?.*)?$/);
  await expect(page.locator('#homeTool')).toBeVisible();
});

test('webtoon studio edits, saves and exports on a narrow mobile screen',async({page})=>{
  const errors=[];page.on('pageerror',error=>errors.push(error.message));
  await page.setViewportSize({width:320,height:568});
  await page.goto(studio);
  await expect(page.locator('.web-app')).toBeVisible();
  await expect(page.locator('.web-mobile-nav')).toBeVisible();
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(320);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  await expect(page.locator('.web-panel')).toHaveCount(1);
  await expect(page.locator('.web-bubble')).toHaveCount(1);
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.locator('.web-right textarea').fill('웹툰 편집 검사');
  const savePromise=page.waitForEvent('download');
  await page.getByRole('button',{name:'저장',exact:true}).click();
  const saved=await savePromise;
  expect(saved.suggestedFilename()).toMatch(/\.wtoon$/);
  const bytes=await saved.createReadStream().then(async stream=>{const chunks=[];for await(const chunk of stream)chunks.push(chunk);return Buffer.concat(chunks)});
  expect(bytes.subarray(0,2).toString()).toBe('PK');
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'roundtrip.wtoon',mimeType:'application/octet-stream',buffer:bytes});
  await expect(page.locator('.web-status')).toContainText('열기 완료');
  await page.getByRole('button',{name:'캔버스',exact:true}).click();
  await expect(page.locator('.web-bubble')).toHaveCount(1);
  const pngPromise=page.waitForEvent('download');

  await page.getByRole('button',{name:'PNG 초안'}).click();
  const png=await pngPromise;
  expect(png.suggestedFilename()).toMatch(/\.zip$/);
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(320);
  expect(errors).toEqual([]);
});

test('webtoon draft and imported panel image survive reload and file round trip',async({page})=>{
  const errors=[];page.on('pageerror',error=>errors.push(error.message));
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  const icon=fs.readFileSync(new URL('../assets/music-play.png',import.meta.url));
  await page.locator('input[type=file][accept="image/*"]').setInputFiles({name:'panel.png',mimeType:'image/png',buffer:icon});
  await expect(page.locator('.web-assets img')).toHaveCount(1);
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await expect(page.locator('.web-right .web-layers')).toContainText('컷');
  await expect(page.locator('.web-status')).toContainText('임시 원고 저장됨');
  await page.reload();
  await expect(page.locator('.web-status')).toContainText('임시 원고를 복원했습니다.');
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await expect(page.locator('.web-assets img')).toHaveCount(1);
  await page.getByRole('button',{name:'캔버스',exact:true}).click();
  await expect(page.locator('.web-panel img')).toHaveCount(1);
  const downloadPromise=page.waitForEvent('download');
  await page.getByRole('button',{name:'저장',exact:true}).click();
  const saved=await downloadPromise;
  const bytes=await saved.createReadStream().then(async stream=>{const chunks=[];for await(const chunk of stream)chunks.push(chunk);return Buffer.concat(chunks)});
  expect(bytes.includes(Buffer.from('project.json'))).toBe(true);
  expect(bytes.includes(Buffer.from('assets/0001.png'))).toBe(true);
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'image-roundtrip.wtoon',mimeType:'application/octet-stream',buffer:bytes});
  await expect(page.locator('.web-status')).toContainText('열기 완료');
  await expect(page.locator('.web-panel img')).toHaveCount(1);
  expect(errors).toEqual([]);
});

test('mobile cut image action and recovery history keep an earlier manuscript',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  const choose=page.waitForEvent('filechooser');
  await page.getByRole('button',{name:'▧ 이미지 넣기'}).click();
  await (await choose).setFiles({name:'panel.png',mimeType:'image/png',buffer:fs.readFileSync(new URL('../assets/music-play.png',import.meta.url))});
  await expect(page.locator('.web-panel img')).toHaveCount(1);
  await expect(page.locator('.web-save-indicator')).toHaveText('자동 저장됨');
  await page.getByRole('button',{name:'기록복구'}).click();
  const recovery=page.getByRole('dialog',{name:'복구 기록'});
  await recovery.getByRole('button',{name:'현재 원고 복구본 저장'}).click();
  await expect(recovery.getByRole('button',{name:'이 버전 복원'})).toHaveCount(1);
  await recovery.getByRole('button',{name:'미리보기'}).click();
  await expect(page.getByRole('dialog',{name:'미리보기'})).toBeVisible();
  await expect(page.getByRole('dialog',{name:'미리보기'}).getByRole('button',{name:'이 컷 편집'})).toHaveCount(0);
  await page.getByRole('dialog',{name:'미리보기'}).getByRole('button',{name:'편집으로 돌아가기'}).click();
  await recovery.getByRole('button',{name:'닫기'}).click();
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('textbox',{name:'작품명'}).fill('두 번째 원고');
  await expect(page.locator('.web-save-indicator')).toHaveText('자동 저장됨');
  await page.getByRole('button',{name:'기록복구'}).click();
  await page.getByRole('dialog',{name:'복구 기록'}).getByRole('button',{name:'이 버전 복원'}).click();
  await expect(page.getByRole('textbox',{name:'작품명'})).toHaveValue('새 웹툰');
  await expect(page.locator('.web-panel img')).toHaveCount(1);
});

test('webtoon edit history, layer visibility and damaged-file handling work without losing the draft',async({page})=>{
  const errors=[];page.on('pageerror',error=>errors.push(error.message));
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'T 텍스트'}).click();
  await expect(page.locator('.web-text')).toHaveCount(1);
  await page.getByRole('button',{name:'레이어·속성 ●'}).click();
  await page.locator('.web-right textarea').fill('되돌릴 대사');
  await page.getByRole('button',{name:'캔버스',exact:true}).click();
  await expect(page.locator('.web-text')).toContainText('되돌릴 대사');
  await page.getByRole('button',{name:'↶ 되돌리기'}).click();
  await expect(page.locator('.web-text')).not.toContainText('되돌릴 대사');
  await page.getByRole('button',{name:'↷ 다시'}).click();
  await expect(page.locator('.web-text')).toContainText('되돌릴 대사');
  await page.getByRole('button',{name:'레이어·속성 ●'}).click();
  await page.getByTitle('숨김 전환').first().click();
  await page.getByRole('button',{name:'캔버스',exact:true}).click();
  await expect(page.locator('.web-text')).toHaveCount(0);
  await page.getByRole('button',{name:'레이어·속성 ●'}).click();
  await page.getByTitle('숨김 전환').first().click();
  await page.getByRole('button',{name:'캔버스',exact:true}).click();
  await expect(page.locator('.web-text')).toContainText('되돌릴 대사');
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'broken.wtoon',mimeType:'application/octet-stream',buffer:Buffer.from('not-a-zip')});
  await expect(page.locator('.web-status')).not.toContainText('열기 완료');
  await expect(page.locator('.web-text')).toContainText('되돌릴 대사');
  expect(errors).toEqual([]);
});

test('bubble tail moves by touch-sized handle and coordinates survive save and reopen',async({page})=>{
  const errors=[];page.on('pageerror',error=>errors.push(error.message));
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  const handle=page.getByRole('button',{name:'말풍선 꼬리 이동'});
  await expect(handle).toBeVisible();
  const before=await handle.boundingBox();
  await page.mouse.move(before.x+20,before.y+20);
  await page.mouse.down();
  await page.mouse.move(before.x+48,before.y+55,{steps:5});
  await page.mouse.up();
  const after=await handle.boundingBox();
  expect(after.x).toBeGreaterThan(before.x+15);
  expect(after.y).toBeGreaterThan(before.y+15);
  await page.getByRole('button',{name:/레이어·속성/}).click();
  const tailX=page.getByRole('spinbutton',{name:'꼬리 좌우'}),tailY=page.getByRole('spinbutton',{name:'꼬리 상하'});
  await expect(tailX).not.toHaveValue('210');
  await tailX.fill('130');await tailY.fill('190');
  const savePromise=page.waitForEvent('download');
  await page.getByRole('button',{name:'저장',exact:true}).click();
  const saved=await savePromise;
  const bytes=await saved.createReadStream().then(async stream=>{const chunks=[];for await(const chunk of stream)chunks.push(chunk);return Buffer.concat(chunks)});
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'tail.wtoon',mimeType:'application/octet-stream',buffer:bytes});
  await expect(page.locator('.web-status')).toContainText('열기 완료');
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.locator('.web-layers button').first().click();
  await expect(tailX).toHaveValue('130');await expect(tailY).toHaveValue('190');
  await page.getByRole('button',{name:'캔버스',exact:true}).click();
  const pngPromise=page.waitForEvent('download');

  await page.getByRole('button',{name:'PNG 초안'}).click();
  const pngZip=await pngPromise;
  const zipBytes=await pngZip.createReadStream().then(async stream=>{const chunks=[];for await(const chunk of stream)chunks.push(chunk);return Buffer.concat(chunks)});
  const png=firstPngFromZip(zipBytes);
  expect(png.subarray(0,8).toString('hex')).toBe('89504e470d0a1a0a');
  const tailPixels=await page.evaluate(async encoded=>{
    const image=new Image();image.src='data:image/png;base64,'+encoded;await image.decode();const canvas=document.createElement('canvas');canvas.width=image.width;canvas.height=image.height;const ctx=canvas.getContext('2d');ctx.drawImage(image,0,0);
    let count=0;for(let y=245;y<285;y++)for(let x=170;x<200;x++){const pixel=ctx.getImageData(x,y,1,1).data;if(pixel[0]<200||pixel[1]<200||pixel[2]<200)count++}return count;
  },png.toString('base64'));
  expect(tailPixels).toBeGreaterThan(0);
  expect(errors).toEqual([]);
});

test('mobile canvas fit stays available after manual zoom and rotation',async({page})=>{
  const errors=[];page.on('pageerror',error=>errors.push(error.message));
  await page.setViewportSize({width:320,height:568});
  await page.goto(studio);
  const fit=page.getByRole('button',{name:'너비 맞춤'}),slider=page.locator('.web-toolbar input[type=range]');
  await expect(fit).toBeVisible();await expect(slider).toBeVisible();
  await slider.fill('1.25');
  await expect(page.locator('.web-canvas')).toHaveCSS('width','862.5px');
  await fit.click();
  expect(await page.locator('.web-canvas').evaluate(el=>el.getBoundingClientRect().width)).toBeLessThanOrEqual(290);
  await page.setViewportSize({width:430,height:900});
  await expect.poll(()=>page.locator('.web-canvas').evaluate(el=>el.getBoundingClientRect().width)).toBeGreaterThan(300);
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(430);
  expect(errors).toEqual([]);
});

test('image-heavy edit history keeps the imported artwork through repeated metadata edits',async({page})=>{
  const errors=[];page.on('pageerror',error=>errors.push(error.message));
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  const image=fs.readFileSync(new URL('../assets/icon-v66-512.png',import.meta.url));
  await page.locator('input[type=file][accept="image/*"]').setInputFiles({name:'art.png',mimeType:'image/png',buffer:image});
  await expect(page.locator('.web-assets img')).toHaveCount(1);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  const title=page.locator('.web-side label').filter({hasText:'작품명'}).locator('input');
  for(let index=0;index<10;index++)await title.fill(`원고 ${index}`);
  await page.getByRole('button',{name:'캔버스',exact:true}).click();
  await expect(page.locator('.web-panel img')).toHaveCount(1);
  await page.getByRole('button',{name:'↶ 되돌리기'}).click();
  await expect(page.locator('.web-panel img')).toHaveCount(1);
  await page.getByRole('button',{name:'↷ 다시'}).click();
  await expect(page.locator('.web-panel img')).toHaveCount(1);
  expect(errors).toEqual([]);
});

test('locked bubble resists property edits and deletion, and narration hides the tail controls',async({page})=>{
  const errors=[];page.on('pageerror',error=>errors.push(error.message));
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.locator('.web-right textarea').fill('잠금 전 대사');
  await page.getByTitle('잠금 전환').first().click();
  await page.locator('.web-right textarea').fill('잠금 후 대사');
  await page.getByRole('button',{name:'선택 요소 삭제'}).click();
  await page.getByRole('button',{name:'캔버스',exact:true}).click();
  await expect(page.locator('.web-bubble')).toContainText('잠금 전 대사');
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.getByTitle('잠금 전환').first().click();
  await page.locator('.web-right select').filter({has:page.locator('option[value="narration"]')}).selectOption('narration');
  await expect(page.locator('.web-tail-controls')).toHaveCount(0);
  await page.getByRole('button',{name:'캔버스',exact:true}).click();
  await expect(page.locator('.web-tail-handle')).toHaveCount(0);
  expect(errors).toEqual([]);
});

test('touch drag adjusts the bubble tail on an emulated phone',async({browser})=>{
  const context=await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
  const page=await context.newPage(),errors=[];page.on('pageerror',error=>errors.push(error.message));
  try{
    await page.goto(studio);
    await page.getByRole('button',{name:'도구',exact:true}).click();
    await page.getByRole('button',{name:'◯ 말풍선'}).click();
    const handle=page.getByRole('button',{name:'말풍선 꼬리 이동'}),before=await handle.boundingBox();
    const x=before.x+20,y=before.y+20,cdp=await context.newCDPSession(page);
    await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});
    await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x+35,y:y+45}]});
    await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
    const after=await handle.boundingBox();
    expect(after.x).toBeGreaterThan(before.x+10);
    await page.getByRole('button',{name:/레이어·속성/}).click();
    await expect(page.getByRole('spinbutton',{name:'꼬리 좌우'})).not.toHaveValue('210');
    expect(errors).toEqual([]);
  }finally{await context.close()}
});

test('PNG split keeps a bubble tail crossing the page boundary',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.locator('.web-right .web-metrics label').filter({hasText:'위쪽'}).locator('input').first().fill('1850');
  await page.getByRole('button',{name:'캔버스',exact:true}).click();
  const downloadPromise=page.waitForEvent('download');

  await page.getByRole('button',{name:'PNG 초안'}).click();
  const saved=await downloadPromise;
  const bytes=await saved.createReadStream().then(async stream=>{const chunks=[];for await(const chunk of stream)chunks.push(chunk);return Buffer.concat(chunks)});
  const pages=pngPagesFromZip(bytes);
  const second=pages.get('002.png');expect(second).toBeTruthy();
  const count=await page.evaluate(async encoded=>{
    const image=new Image();image.src='data:image/png;base64,'+encoded;await image.decode();const canvas=document.createElement('canvas');canvas.width=image.width;canvas.height=image.height;const ctx=canvas.getContext('2d');ctx.drawImage(image,0,0);
    let count=0;for(let y=1;y<55;y++)for(let x=210;x<280;x++){const data=ctx.getImageData(x,y,1,1).data;if(data[0]<200||data[1]<200||data[2]<200)count++}return count;
  },second.toString('base64'));
  expect(count).toBeGreaterThan(0);
});

test('speech bubble fill stays continuous from body to tail tip',async({page})=>{
  await page.setViewportSize({width:390,height:568});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  await expect(page.locator('.web-bubble-canvas')).toBeVisible();
  const sample=await page.locator('.web-bubble-canvas').evaluate(canvas=>{
    const ctx=canvas.getContext('2d'),pixels=[],scale=canvas.width/310;
    for(let y=125;y<=190;y+=5)pixels.push(ctx.getImageData(Math.round(215*scale),Math.round((y+5)*scale),1,1).data[3]);
    const seam=[...ctx.getImageData(Math.round(215*scale),Math.round(135*scale),1,1).data].slice(0,3);
    return{pixels,seam};
  });
  expect(sample.pixels.every(alpha=>alpha>0)).toBe(true);
  expect(sample.seam.every(channel=>channel>240)).toBe(true);
});

test('decorative bubble tails have no dark join line inside the shape',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  for(const kind of ['cloud','burst','shout','tremble']){
    await page.getByLabel('말풍선 유형').selectOption(kind);
    const seam=await page.locator('.web-bubble-canvas').evaluate(canvas=>{
      const ctx=canvas.getContext('2d'),scale=canvas.width/310;
      return [115,120,125,130,135,140,145,150].map(y=>[...ctx.getImageData(Math.round(185*scale),Math.round((y+5)*scale),1,1).data]);
    });
    expect(seam.every(([red,green,blue,alpha])=>alpha===255&&red>240&&green>240&&blue>240),kind).toBe(true);
  }
});

for(const [width,height] of [[320,360],[320,568],[390,568],[430,900]])test(`mobile bottom navigation remains within ${width}x${height}`,async({page})=>{
  await page.setViewportSize({width,height});
  await page.goto(studio);
  const bounds=await page.evaluate(()=>({nav:document.querySelector('.web-mobile-nav').getBoundingClientRect().toJSON(),status:document.querySelector('.web-status').getBoundingClientRect().toJSON(),viewport:visualViewport?.height||innerHeight}));
  expect(bounds.nav.top).toBeGreaterThanOrEqual(0);
  expect(bounds.nav.bottom).toBeLessThanOrEqual(bounds.viewport+1);
  expect(bounds.status.bottom).toBeLessThanOrEqual(bounds.viewport+1);
});

for(const [width,height] of [[320,568],[360,740],[390,844],[768,1024],[1280,800]])test(`webtoon workspace fits ${width}x${height}`,async({page})=>{
  await page.setViewportSize({width,height});
  await page.goto(studio);
  await expect(page.locator('.web-app')).toBeVisible();
  expect(await page.evaluate(()=>document.documentElement.scrollWidth)).toBeLessThanOrEqual(width);
  await expect(page.locator('.web-return')).toBeVisible();
  if(width<=760){await expect(page.locator('.web-mobile-nav')).toBeVisible();await page.getByRole('button',{name:'도구',exact:true}).click();await expect(page.locator('.web-side:not(.web-right)')).toBeVisible();}
});


test('desktop shortcuts save and undo without stealing text field undo',async({page})=>{
  await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await expect(page.locator('.web-panel')).toHaveCount(1);
  await page.keyboard.press('Control+z');
  await expect(page.locator('.web-panel')).toHaveCount(0);
  await page.keyboard.press('Control+Shift+z');
  await expect(page.locator('.web-panel')).toHaveCount(1);
  const title=page.getByLabel('작품명');
  await title.fill('바뀐 제목');
  await title.press('Control+z');
  await expect(page.locator('.web-panel')).toHaveCount(1);
  const download=page.waitForEvent('download');
  await page.keyboard.press('Control+s');
  expect((await download).suggestedFilename()).toMatch(/\.wtoon$/);
});

test('panel shape preview matches rounded and ellipse PNG outlines',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  const panel=page.locator('.web-panel-content');
  const shape=page.locator('.web-right label').filter({hasText:'컷 모양'}).locator('select');
  await shape.selectOption('ellipse');
  await expect(panel).toHaveCSS('border-radius','50%');
  const download=page.waitForEvent('download');
  await page.getByRole('button',{name:'PNG 초안'}).click();
  const file=await download;
  const bytes=await file.createReadStream().then(async stream=>{const chunks=[];for await(const chunk of stream)chunks.push(chunk);return Buffer.concat(chunks)});
  const first=pngPagesFromZip(bytes).get('001.png');
  const pixels=await page.evaluate(async data=>{
    const image=new Image();image.src='data:image/png;base64,'+data;await image.decode();
    const canvas=document.createElement('canvas');canvas.width=image.width;canvas.height=image.height;
    const ctx=canvas.getContext('2d');ctx.drawImage(image,0,0);
    const at=(x,y)=>[...ctx.getImageData(Math.round(x*image.width/690),Math.round(y*image.width/690),1,1).data].slice(0,3);
    return {corner:at(57,102),top:at(345,100),side:at(55,320)};
  },first.toString('base64'));
  expect(pixels.corner.every(value=>value>245)).toBe(true);
  expect(pixels.top.some(value=>value<150)).toBe(true);
  expect(pixels.side.some(value=>value<150)).toBe(true);
  await shape.selectOption('rounded');
  await expect(panel).toHaveCSS('border-radius',/px/);
});

test('panel image flip is editable and survives file round trip',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  const image=await page.evaluate(()=>{const canvas=document.createElement('canvas');canvas.width=20;canvas.height=10;const ctx=canvas.getContext('2d');ctx.fillStyle='#f00';ctx.fillRect(0,0,10,10);ctx.fillStyle='#00f';ctx.fillRect(10,0,10,10);return canvas.toDataURL('image/png').split(',')[1]});
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.locator('input[type=file][accept="image/*"]').setInputFiles({name:'halves.png',mimeType:'image/png',buffer:Buffer.from(image,'base64')});
  const flip=page.getByRole('button',{name:/이미지 좌우 반전/});
  await expect(flip).toBeVisible();
  await flip.click();
  await expect(flip).toHaveAttribute('aria-pressed','true');
  const download=page.waitForEvent('download');await page.getByRole('button',{name:'저장',exact:true}).click();
  const saved=await download;const bytes=await saved.createReadStream().then(async stream=>{const chunks=[];for await(const chunk of stream)chunks.push(chunk);return Buffer.concat(chunks)});
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'flipped.wtoon',mimeType:'application/octet-stream',buffer:bytes});
  await page.locator('.web-layers button').first().click();
  await expect(flip).toHaveAttribute('aria-pressed','true');
  const pngDownload=page.waitForEvent('download');
  await page.getByRole('button',{name:'캔버스',exact:true}).click();

  await page.getByRole('button',{name:'PNG 초안'}).click();
  const png=firstPngFromZip(await (await pngDownload).createReadStream().then(async stream=>{const chunks=[];for await(const chunk of stream)chunks.push(chunk);return Buffer.concat(chunks)}));
  const colors=await page.evaluate(async encoded=>{const image=new Image();image.src='data:image/png;base64,'+encoded;await image.decode();const canvas=document.createElement('canvas');canvas.width=image.width;canvas.height=image.height;const ctx=canvas.getContext('2d');ctx.drawImage(image,0,0);return {left:[...ctx.getImageData(100,300,1,1).data],right:[...ctx.getImageData(580,300,1,1).data]}},png.toString('base64'));
  expect(colors.left[2]).toBeGreaterThan(colors.left[0]);
  expect(colors.right[0]).toBeGreaterThan(colors.right[2]);
});


test('pen strokes render, survive reload, undo and export on desktop and mobile',async({page})=>{
  for(const width of [1280,390]){
    await page.setViewportSize({width,height:800});
    await page.goto(studio);
    if(width<760)await page.getByRole('button',{name:'도구',exact:true}).click();
    await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
    const surface=page.getByLabel('펜 그리기 영역'),box=await surface.boundingBox();
    expect(box).toBeTruthy();
    await page.mouse.move(box.x+35,box.y+45);
    await page.mouse.down();
    await page.mouse.move(box.x+75,box.y+85,{steps:5});
    await page.mouse.up();
    await expect(page.locator('.web-drawing')).toHaveCount(1);
    await expect(page.locator('.web-drawing-canvas')).toHaveCount(1);
    await page.getByRole('button',{name:'↶ 되돌리기'}).click();
    await expect(page.locator('.web-drawing')).toHaveCount(0);
    await page.getByRole('button',{name:'↷ 다시'}).click();
    await expect(page.locator('.web-drawing')).toHaveCount(1);
    await expect(page.locator('.web-status')).toContainText('브라우저 임시 원고 저장됨');
    await page.reload();
    await expect(page.locator('.web-drawing')).toHaveCount(1);
    if(width===1280){
      const download=page.waitForEvent('download');
      await page.getByRole('button',{name:'PNG 초안'}).click();
      expect((await download).suggestedFilename()).toMatch(/\.zip$/);
    }
    if(width<760)await page.getByRole('button',{name:'도구',exact:true}).click();
    page.once('dialog',dialog=>dialog.accept());
    await page.getByRole('button',{name:'새 원고'}).click();
    await expect(page.locator('.web-drawing')).toHaveCount(0);
  }
});


test('long pen strokes retain the final segment through draft and PNG export',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  const surface=page.getByLabel('펜 그리기 영역'),box=await surface.boundingBox();
  await page.mouse.move(box.x+30,box.y+40);await page.mouse.down();
  await surface.evaluate((node,{x,y})=>{for(let i=0;i<2700;i++)node.dispatchEvent(new PointerEvent('pointermove',{bubbles:true,pointerId:1,pointerType:'mouse',clientX:x+(i%2?100:30),clientY:y+40+(i%80)}))},{x:box.x,y:box.y});
  await page.mouse.move(box.x+200,box.y+150);await page.mouse.up();
  await expect(page.locator('.web-drawing')).toHaveCount(1);
  await expect(page.locator('.web-status')).toContainText('브라우저 임시 원고 저장됨');
  const drawing=await page.evaluate(()=>new Promise((resolve,reject)=>{const request=indexedDB.open('webtoon-studio-web');request.onerror=()=>reject(request.error);request.onsuccess=()=>{const db=request.result,read=db.transaction('drafts').objectStore('drafts').get('current');read.onsuccess=()=>{resolve(read.result.elements.find(e=>e.type==='drawing'));db.close()};read.onerror=()=>reject(read.error)}}));
  expect(drawing.points.length).toBeGreaterThan(1200);
  expect(drawing.points.length).toBeLessThanOrEqual(2500);
  expect(drawing.x+drawing.points.at(-1).x).toBeGreaterThan(250);
  expect(drawing.y+drawing.points.at(-1).y).toBeGreaterThan(180);
  await page.reload();
  await expect(page.locator('.web-drawing')).toHaveCount(1);
  const download=page.waitForEvent('download');await page.getByRole('button',{name:'PNG 초안'}).click();
  const png=firstPngFromZip(fs.readFileSync(await (await download).path()));
  const visible=await page.evaluate(async ({data,x,y})=>{const image=new Image();image.src='data:image/png;base64,'+data;await image.decode();const canvas=document.createElement('canvas');canvas.width=image.width;canvas.height=image.height;const ctx=canvas.getContext('2d');ctx.drawImage(image,0,0);const pixels=ctx.getImageData(Math.floor(x)-5,Math.floor(y)-5,10,10).data;let count=0;for(let i=0;i<pixels.length;i+=4)if(pixels[i]<100&&pixels[i+1]<120&&pixels[i+2]<130)count++;return count},{data:png.toString('base64'),x:drawing.x+drawing.points.at(-1).x,y:drawing.y+drawing.points.at(-1).y});
  expect(visible).toBeGreaterThan(0);
});

test('pen draws with a real emulated phone touch gesture',async({browser})=>{
  const context=await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
  try{const page=await context.newPage();await page.goto(studio);
    await page.getByRole('button',{name:'도구',exact:true}).click();
    await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
    const box=await page.getByLabel('펜 그리기 영역').boundingBox(),x=box.x+40,y=box.y+55,cdp=await context.newCDPSession(page);
    await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});
    await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x+45,y:y+45}]});
    await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
    await expect(page.locator('.web-drawing')).toHaveCount(1);
    await page.getByRole('button',{name:'✎ 펜 종료'}).click();
    await expect(page.getByLabel('펜 그리기 영역')).toHaveCount(0);
    await expect(page.locator('.web-status')).toContainText('브라우저 임시 원고 저장됨');
    await page.reload();await expect(page.locator('.web-drawing')).toHaveCount(1);
  }finally{await context.close()}
});


test('eraser removes imported panel artwork and frame in editor and PNG',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  const image=await page.evaluate(()=>{const c=document.createElement('canvas');c.width=20;c.height=20;const ctx=c.getContext('2d');ctx.fillStyle='#1256ea';ctx.fillRect(0,0,20,20);return c.toDataURL('image/png')});
  const project={schemaVersion:4,title:'이미지 지우개',episode:'1화',canvas:{width:690,height:600,background:'#ffffff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[{id:'picture',type:'panel',x:100,y:100,w:240,h:180,z:1,image,fill:'#1256ea',stroke:'#111111',strokeWidth:6}],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'erase-image.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
  await page.getByRole('button',{name:'지우개',exact:true}).click();
  await expect(page.getByLabel('지우기 대상')).toHaveValue('all');
  const surface=await page.getByLabel('지우개 영역').boundingBox(),scale=surface.width/690;
  await page.mouse.move(surface.x+90*scale,surface.y+170*scale);
  await page.mouse.down();await page.mouse.move(surface.x+300*scale,surface.y+170*scale,{steps:10});await page.mouse.up();
  await expect(page.locator('[data-element-id="picture"] .web-erased-artwork')).toHaveCount(1);
  const download=page.waitForEvent('download');await page.getByRole('button',{name:'PNG 초안 ZIP'}).click();
  const png=firstPngFromZip(fs.readFileSync(await (await download).path()));
  const pixels=await page.evaluate(async data=>{const img=new Image();img.src='data:image/png;base64,'+data;await img.decode();const c=document.createElement('canvas');c.width=img.width;c.height=img.height;const ctx=c.getContext('2d');ctx.drawImage(img,0,0);return [[100,170],[200,170],[200,125]].map(([x,y])=>[...ctx.getImageData(x,y,1,1).data])},png.toString('base64'));
  expect(pixels[0][0]).toBeGreaterThan(230);
  expect(pixels[1][0]).toBeGreaterThan(230);
  expect(pixels[2][2]).toBeGreaterThan(180);
});
test('rectangle eraser previews its area, erases artwork, and supports undo',async({page},testInfo)=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  const project={schemaVersion:4,title:'영역 지우기',episode:'1화',canvas:{width:690,height:600,background:'#ffffff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[{id:'picture',type:'panel',x:100,y:100,w:300,h:250,z:1,fill:'#1256ea',stroke:'#111111',strokeWidth:4}],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'rectangle-erase.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
  await page.getByRole('button',{name:'도구',exact:true}).click();await page.getByRole('button',{name:'지우개',exact:true}).click();
  const end=page.getByRole('button',{name:'지우개 종료'});
  await expect(end).toHaveCount(1);
  const layout=await page.evaluate(()=>{const heading=document.querySelector('.web-toolbar__heading').getBoundingClientRect(),button=document.querySelector('.web-toolbar__heading .web-pen-toggle').getBoundingClientRect(),other=document.querySelector('.web-toolbar__heading .web-toolbar__secondary').getBoundingClientRect();return{sameRow:Math.abs(button.y-other.y)<2,compact:button.height<=other.height+3,headingFits:document.querySelector('.web-toolbar__heading').scrollWidth<=document.querySelector('.web-toolbar__heading').clientWidth}});
  expect(layout).toEqual({sameRow:true,compact:true,headingFits:true});
  await page.locator('.web-zoom-control').screenshot({path:testInfo.outputPath('zoom-control.png')});
  if(!await page.locator('.web-brush-popover').isVisible())await page.locator('.web-brush-size-trigger').click();
  await page.locator('.web-brush-popover').getByRole('button',{name:'선택 지우기'}).click();
  const surface=page.getByLabel('지우개 영역'),box=await surface.boundingBox(),scale=box.width/690;
  await page.mouse.move(box.x+145*scale,box.y+145*scale);await page.mouse.down();await page.mouse.move(box.x+245*scale,box.y+245*scale,{steps:4});
  await expect(surface.locator('.web-eraser-selection')).toBeVisible();await page.mouse.up();
  await expect(surface.locator('.web-eraser-selection')).toHaveCount(0);
  await expect(page.locator('[data-element-id="picture"] .web-erased-artwork')).toHaveCount(1);
  const download=page.waitForEvent('download');await page.getByRole('button',{name:'PNG 초안 ZIP'}).click();
  const png=firstPngFromZip(fs.readFileSync(await (await download).path()));
  const pixels=await page.evaluate(async data=>{const image=new Image();image.src='data:image/png;base64,'+data;await image.decode();const canvas=document.createElement('canvas');canvas.width=image.width;canvas.height=image.height;const context=canvas.getContext('2d');context.drawImage(image,0,0);return[[190,190],[300,300]].map(([x,y])=>[...context.getImageData(x,y,1,1).data])},png.toString('base64'));
  expect(pixels[0][0]).toBeGreaterThan(230);expect(pixels[1][2]).toBeGreaterThan(180);
  await page.getByRole('button',{name:/되돌리기/}).click();
  await expect(page.locator('[data-element-id="picture"] .web-erased-artwork')).toHaveCount(0);
});
test('bubble tails reach every edge and tool feedback clears after erasing',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  const project={schemaVersion:4,title:'말풍선 방향',episode:'1화',canvas:{width:690,height:600,background:'#ffffff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[
    {id:'top',type:'bubble',kind:'speech',text:'위',x:80,y:140,w:140,h:90,z:1,tailX:70,tailY:-35},
    {id:'left',type:'bubble',kind:'speech',text:'왼쪽',x:260,y:140,w:140,h:90,z:2,tailX:-35,tailY:45},
    {id:'right',type:'bubble',kind:'speech',text:'오른쪽',x:440,y:140,w:140,h:90,z:3,tailX:175,tailY:45},
  ],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'tails.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
  for(const id of ['top','left','right'])await expect(page.locator(`[data-element-id="${id}"] .web-bubble-canvas`)).toBeVisible();
  await page.locator('[data-element-id="left"]').click();
  await expect(page.getByRole('spinbutton',{name:'꼬리 좌우'})).toHaveValue('-35');
  await expect(page.locator('[data-element-id="left"] .web-resize-handle').first()).toHaveCSS('transform',/matrix/);
  await page.getByRole('button',{name:'지우개',exact:true}).click();
  const surface=page.getByLabel('지우개 영역'),box=await surface.boundingBox();
  await page.mouse.move(box.x+100,box.y+160);await expect(surface.locator('.web-tool-cursor')).toBeVisible();
  await page.mouse.down();await page.mouse.move(box.x+200,box.y+160);await page.mouse.up();
  await expect(surface.locator('.web-pen-preview')).toBeHidden();
});
test('shaped panels deform by dragging vertices and box lines preview their resize',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  await page.getByRole('button',{name:'△ 삼각 컷'}).click();
  const panel=page.locator('.web-panel.is-selected');
  await expect(panel.locator('.web-vertex-handle')).toHaveCount(3);
  const before=await panel.locator('.web-panel-content').evaluate(node=>getComputedStyle(node).clipPath);
  const handle=await panel.getByRole('button',{name:'컷 꼭짓점 1 이동'}).boundingBox();
  await page.mouse.move(handle.x+handle.width/2,handle.y+handle.height/2);await page.mouse.down();
  await page.mouse.move(handle.x+handle.width/2+45,handle.y+handle.height/2+30,{steps:5});
  const during=await panel.locator('.web-panel-content').evaluate(node=>getComputedStyle(node).clipPath);
  expect(during).not.toBe(before);
  await page.mouse.up();
  await expect(panel.locator('.web-panel-content')).toHaveCSS('clip-path',during);
  const paintOrder=await panel.evaluate(node=>{
    const fill=node.querySelector('.web-panel-content'),outline=node.querySelector('.web-panel-outline');
    return {fill:Number(getComputedStyle(fill).zIndex),outline:Number(getComputedStyle(outline).zIndex),visible:outline.getContext('2d').getImageData(0,0,outline.width,outline.height).data.some((value,index)=>index%4===3&&value>160)};
  });
  expect(paintOrder.outline).toBeGreaterThan(paintOrder.fill);
  expect(paintOrder.visible).toBe(true);
  await page.getByRole('button',{name:'◯ 원형 컷'}).click();
  await page.getByRole('button',{name:'◇ 꼭짓점 편집 켜기'}).last().click();
  await expect(page.locator('.web-panel.is-selected .web-vertex-handle')).toHaveCount(12);
  await page.getByRole('button',{name:'◆ 꼭짓점 편집 끄기'}).last().click();
  await expect(page.locator('.web-panel.is-selected .web-vertex-handle')).toHaveCount(0);
  await page.getByRole('button',{name:'◇ 꼭짓점 편집 켜기'}).last().click();
  await expect(page.locator('.web-panel.is-selected .web-vertex-handle')).toHaveCount(12);
  await page.getByRole('button',{name:'▣ 컷',exact:true}).click();
  const rect=page.locator('.web-panel.is-selected'),line=rect.locator('.web-panel-content'),initial=await line.boundingBox();
  const corner=await rect.getByRole('button',{name:'크기 조절 se'}).boundingBox();
  await page.mouse.move(corner.x+corner.width/2,corner.y+corner.height/2);await page.mouse.down();await page.mouse.move(corner.x+corner.width/2+60,corner.y+corner.height/2+30,{steps:4});
  expect((await line.boundingBox()).width).toBeGreaterThan(initial.width+25);
  await page.mouse.up();
});
test('bubble defaults agree across styles and custom outline survives a kind change',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  await page.getByRole('button',{name:'◯ 말풍선',exact:true}).click();
  const fill=page.getByRole('button',{name:'말풍선 배경',exact:true}),stroke=page.getByRole('button',{name:'말풍선 선 색',exact:true});
  for(const kind of ['일반','생각','외침','속삭임','내레이션','구름','폭발','떨림','통신','둥근형','시스템 창','알림 창']){
    await page.locator('.web-bubble-types').getByRole('button',{name:kind,exact:true}).click();
    await expect(fill).toHaveAttribute('title','#ffffff');await expect(stroke).toHaveAttribute('title','#263b47');
  }
  await setStudioColor(page,'말풍선 선 색','#bb2255');
  await page.locator('.web-bubble-types').getByRole('button',{name:'시스템 창'}).click();
  await expect(stroke).toHaveAttribute('title','#bb2255');
  await expect(page.locator('.web-bubble.is-selected canvas.web-bubble-canvas')).toHaveCount(1);
  await expect(page.locator('.web-status')).toContainText('브라우저 임시 원고 저장됨');
  await page.reload();
  await page.locator('.web-bubble').click();
  await expect(page.getByRole('button',{name:'말풍선 선 색',exact:true})).toHaveAttribute('title','#bb2255');
});
test('layer opacity matches the editor, PNG and restored manuscript',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  await page.getByRole('button',{name:'◯ 말풍선',exact:true}).click();
  await setStudioColor(page,'말풍선 배경','#000000');
  await expect(page.getByRole('slider',{name:'레이어 불투명도'})).toBeDisabled();
  await page.getByRole('button',{name:'레이어 불투명도 조절'}).click();
  await page.getByRole('slider',{name:'레이어 불투명도'}).fill('0.5');
  await expect(page.locator('.web-bubble.is-selected .web-artwork-layer')).toHaveCSS('opacity','0.5');
  const download=page.waitForEvent('download');await page.getByRole('button',{name:'PNG 초안'}).click();
  const png=firstPngFromZip(fs.readFileSync(await (await download).path()));
  const pixel=await page.evaluate(async data=>{const image=new Image();image.src='data:image/png;base64,'+data;await image.decode();const canvas=document.createElement('canvas');canvas.width=image.width;canvas.height=image.height;const ctx=canvas.getContext('2d');ctx.drawImage(image,0,0);return [...ctx.getImageData(205,165,1,1).data]},png.toString('base64'));
  expect(pixel[0]).toBeGreaterThan(100);expect(pixel[0]).toBeLessThan(155);
  await expect(page.locator('.web-status')).toContainText('브라우저 임시 원고 저장됨');
  await page.reload();await page.locator('.web-bubble').click();
  await page.getByRole('button',{name:'레이어 불투명도 조절'}).click();
  await expect(page.getByRole('slider',{name:'레이어 불투명도'})).toHaveValue('0.5');
});
test('mobile property dials keep sliders closed while scrolling and open on demand',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'◯ 말풍선',exact:true}).click();
  await page.getByRole('button',{name:/레이어·속성/}).click();
  const control=page.locator('.web-layer-opacity'),area=page.locator('.web-right');
  await expect(page.getByRole('slider',{name:'레이어 불투명도'})).toBeVisible();
  await expect(page.getByRole('slider',{name:'레이어 불투명도'})).toBeDisabled();
  const track=await control.locator('.web-range-track').boundingBox();
  await page.mouse.click(track.x+track.width*.2,track.y+track.height/2);
  await expect(control.locator('output')).toHaveText('100%');
  const before=await area.evaluate(node=>node.scrollTop),box=await control.boundingBox();
  await page.mouse.move(box.x+box.width/2,box.y+box.height/2);await page.mouse.wheel(0,280);
  await expect.poll(()=>area.evaluate(node=>node.scrollTop)).toBeGreaterThan(before);
  await expect(control.locator('output')).toHaveText('100%');
  await page.getByRole('button',{name:'레이어 불투명도 조절'}).click();
  await page.getByRole('slider',{name:'레이어 불투명도'}).fill('0.4');
  await expect(control.locator('output')).toHaveText('40%');
  await page.locator('.web-right h2').first().click();
  await expect(page.getByRole('slider',{name:'레이어 불투명도'})).toBeDisabled();
  const trackAfter=await control.locator('.web-range-track').boundingBox(),knob=await control.getByRole('button',{name:'레이어 불투명도 조절'}).boundingBox();
  expect(Math.abs(knob.x+knob.width/2-(trackAfter.x+12.5+(trackAfter.width-25)*.4))).toBeLessThan(3);
});
test('mobile pen settings keep their values while the tools sidebar scrolls',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  await page.getByRole('button',{name:'도구',exact:true}).click();
  const control=page.locator('.web-pen-settings .web-range-control').filter({hasText:'펜 불투명도'});
  await expect(page.getByRole('slider',{name:'펜 불투명도'})).toBeDisabled();
  await control.scrollIntoViewIfNeeded();
  const area=page.locator('.web-body>.web-side').first(),before=await area.evaluate(node=>node.scrollTop),box=await control.boundingBox();
  await page.mouse.move(box.x+box.width/2,box.y+box.height/2);await page.mouse.wheel(0,before>0?-280:280);
  await expect.poll(()=>area.evaluate(node=>node.scrollTop)).not.toBe(before);
  await expect(control.locator('output')).toHaveText('100%');
  await page.getByRole('button',{name:'펜 불투명도 조절'}).click();
  await page.getByRole('slider',{name:'펜 불투명도'}).fill('0.45');
  await expect(control.locator('output')).toHaveText('45%');
});
test('layer blend mode is visible in the list and matches PNG after reload',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  await page.getByRole('button',{name:'◯ 말풍선',exact:true}).click();
  await setStudioColor(page,'말풍선 배경','#000000');
  const picker=page.locator('.web-studio-select').filter({has:page.locator('select[aria-label="레이어 혼합 방식"]')});
  await picker.locator('.web-studio-select__trigger').click();
  await page.getByRole('listbox',{name:'선택 항목 목록'}).getByRole('option',{name:/스크린/}).click();
  await expect(page.locator('.web-bubble.is-selected')).toHaveCSS('mix-blend-mode','screen');
  await expect(page.locator('.web-layers>div.active')).toContainText('100% · 스크린');
  const download=page.waitForEvent('download');await page.getByRole('button',{name:'PNG 초안'}).click();
  const png=firstPngFromZip(fs.readFileSync(await (await download).path()));
  const pixel=await page.evaluate(async data=>{const image=new Image();image.src='data:image/png;base64,'+data;await image.decode();const canvas=document.createElement('canvas');canvas.width=image.width;canvas.height=image.height;const ctx=canvas.getContext('2d');ctx.drawImage(image,0,0);return [...ctx.getImageData(205,165,1,1).data]},png.toString('base64'));
  expect(pixel[0]).toBeGreaterThan(245);
  await expect(page.locator('.web-save-indicator')).toHaveAttribute('data-state','saved');
  await page.reload();await page.locator('.web-bubble').click();
  await expect(page.locator('.web-bubble.is-selected')).toHaveCSS('mix-blend-mode','screen');
});
test('mobile canvas keeps zoom and scroll after visiting layers during resize',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷',exact:true}).click();
  const area=page.locator('.web-canvas-scroll'),zoom=page.locator('.web-toolbar input[type=range]');
  await area.evaluate(node=>{node.scrollTop=380});
  const before={zoom:await zoom.inputValue(),top:await area.evaluate(node=>node.scrollTop)};
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.setViewportSize({width:391,height:844});
  await page.getByRole('button',{name:'캔버스',exact:true}).click();
  expect(Number(await zoom.inputValue())).toBeGreaterThan(.4);
  expect(Math.abs(Number(await zoom.inputValue())-Number(before.zoom))).toBeLessThan(.03);
  expect(Math.abs((await area.evaluate(node=>node.scrollTop))-before.top)).toBeLessThan(5);
});
test('double panel frame follows rectangular and polygon cuts into PNG',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  for(const name of ['▣ 컷','△ 삼각 컷']){
    await page.getByRole('button',{name,exact:true}).click();
    const panel=page.locator('.web-panel.is-selected');
    await page.getByLabel('컷 프레임').selectOption('double');
    await page.getByRole('button',{name:'프레임 사이 간격 조절'}).click();
    await page.getByRole('slider',{name:'프레임 사이 간격'}).fill('18');
    const outline=panel.locator('.web-panel-outline');await expect(outline).toHaveCount(1);
    const original=await outline.evaluate(node=>node.width);
    const corner=await panel.getByRole('button',{name:'크기 조절 se'}).boundingBox();
    await page.mouse.move(corner.x+corner.width/2,corner.y+corner.height/2);await page.mouse.down();
    await page.mouse.move(corner.x+corner.width/2+60,corner.y+corner.height/2+25,{steps:4});
    expect(await outline.evaluate(node=>node.width)).toBeGreaterThan(original+20);
    await page.mouse.up();
  }
  const download=page.waitForEvent('download');await page.getByRole('button',{name:'PNG 초안'}).click();
  expect(firstPngFromZip(fs.readFileSync(await (await download).path())).length).toBeGreaterThan(1000);
});
test('ink brush is available alongside existing pens',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  await page.getByLabel('브러시 종류').selectOption('ink');
  const area=page.locator('.web-pen-surface'),box=await area.boundingBox();
  await page.mouse.move(box.x+80,box.y+90);await page.mouse.down();await page.mouse.move(box.x+220,box.y+140,{steps:8});await page.mouse.up();
  await expect(page.locator('.web-drawing')).toHaveCount(1);
  const ink=await page.locator('.web-drawing-canvas').evaluate(canvas=>canvas.toDataURL());
  await expect(page.locator('.web-status')).toContainText('브라우저 임시 원고 저장됨');
  await page.reload();
  await expect(page.locator('.web-drawing')).toHaveCount(1);
  expect(await page.locator('.web-drawing-canvas').evaluate(canvas=>canvas.toDataURL())).toBe(ink);
});
test('circle, triangle and pentagon outlines follow the resize handles before release',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  for(const name of ['◯ 원형 컷','△ 삼각 컷','⬠ 오각 컷']){
    await page.getByRole('button',{name}).click();
    const panel=page.locator('.web-panel.is-selected');
    const outline=panel.locator('.web-panel-outline');
    await expect(outline).toHaveCount(1);
    const original=await outline.evaluate(node=>({width:node.width,height:node.height}));
    const corner=await panel.getByRole('button',{name:'크기 조절 se'}).boundingBox();
    await page.mouse.move(corner.x+corner.width/2,corner.y+corner.height/2);await page.mouse.down();
    await page.mouse.move(corner.x+corner.width/2+70,corner.y+corner.height/2+40,{steps:5});
    const preview=await outline.evaluate(node=>({width:node.width,height:node.height,cssWidth:node.getBoundingClientRect().width}));
    expect(preview.width).toBeGreaterThan(original.width+30);
    expect(preview.height).toBeGreaterThan(original.height+15);
    expect(preview.cssWidth).toBeGreaterThan(0);
    await page.mouse.up();
    await expect.poll(()=>outline.evaluate(node=>node.width)).toBe(preview.width);
  }
});
test('brush size popup and bundled comic fonts are available',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  await page.getByRole('button',{name:'선보정 조절'}).click();
  await page.getByRole('slider',{name:'선보정'}).fill('6');
  await expect(page.getByRole('slider',{name:'선보정'})).toHaveValue('6');
  await page.locator('.web-brush-size-trigger').click();
  await expect(page.getByRole('group',{name:'도구 굵기 조절'})).toBeVisible();
  await page.getByRole('slider',{name:'빠른 도구 굵기'}).fill('27');
  await expect(page.getByRole('button',{name:'펜 굵기 27px'})).toBeVisible();
  await page.locator('.web-canvas').click({position:{x:10,y:10}});
  await expect(page.getByRole('group',{name:'도구 굵기 조절'})).toHaveCount(0);
  await page.getByRole('button',{name:'펜 굵기 27px'}).click();
  await expect(page.getByRole('group',{name:'도구 굵기 조절'})).toBeVisible();
  await page.getByRole('button',{name:'✎ 펜 종료'}).first().click();
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  await page.getByLabel('글꼴').selectOption('Jua');
  await expect(page.locator('.web-bubble-content')).toHaveCSS('font-family',/Jua/);
});
test('PC erasure and restore records mask only their own layer in editor and PNG',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  const project={schemaVersion:4,title:'마스크 검사',episode:'1화',canvas:{width:690,height:700,background:'#ffffff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[
    {id:'under',type:'panel',x:100,y:100,w:200,h:150,z:1,fill:'#0000ff',strokeWidth:0},
    {id:'above',type:'panel',x:100,y:100,w:200,h:150,z:2,fill:'#ff0000',strokeWidth:0,erasures:[{points:[{x:100,y:30},{x:100,y:120}],width:40,soft:false},{points:[{x:80,y:75},{x:120,y:75}],width:12,soft:false,restore:true}]},
  ],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'pc-project.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
  await expect(page.locator('.web-erased-artwork')).toHaveCount(1);
  const surface=await page.locator('.web-canvas').boundingBox(),scale=surface.width/690;
  const screenshot=await page.screenshot({clip:{x:Math.round(surface.x+100*scale),y:Math.round(surface.y+100*scale),width:Math.round(200*scale),height:Math.round(150*scale)}});
  const sample=async(buffer,points)=>page.evaluate(async({data,points})=>{const image=new Image();image.src='data:image/png;base64,'+data;await image.decode();const c=document.createElement('canvas');c.width=image.width;c.height=image.height;const ctx=c.getContext('2d');ctx.drawImage(image,0,0);return points.map(([x,y])=>Array.from(ctx.getImageData(Math.round(x),Math.round(y),1,1).data))},{data:buffer.toString('base64'),points});
  const [erased,restored,solid]=await sample(screenshot,[[100*scale,55*scale],[100*scale,75*scale],[40*scale,55*scale]]);
  expect(erased[2]).toBeGreaterThan(200);expect(erased[0]).toBeLessThan(50);
  expect(restored[0]).toBeGreaterThan(200);expect(restored[2]).toBeLessThan(50);
  expect(solid[0]).toBeGreaterThan(200);
  const download=page.waitForEvent('download');await page.getByRole('button',{name:'PNG 초안'}).click();
  const png=firstPngFromZip(fs.readFileSync(await (await download).path()));
  const [outErased,outRestored,outSolid]=await sample(png,[[200,155],[200,175],[140,155]]);
  expect(outErased[2]).toBeGreaterThan(200);expect(outErased[0]).toBeLessThan(50);
  expect(outRestored[0]).toBeGreaterThan(200);expect(outRestored[2]).toBeLessThan(50);expect(outSolid[0]).toBeGreaterThan(200);
  await page.locator('[data-element-id=\"above\"]').click();
  await page.getByRole('button',{name:'이 요소의 지운 영역 복원'}).click();
  await expect(page.locator('.web-erased-artwork')).toHaveCount(0);
  await page.getByRole('button',{name:'↶ 되돌리기'}).click();
  await expect(page.locator('.web-erased-artwork')).toHaveCount(1);
});


test('PC masked bubble and drawing retain controls and survive a project file round trip',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  const project={schemaVersion:4,title:'마스크 저장',episode:'1화',canvas:{width:690,height:700,background:'#ffffff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[
    {id:'bubble',type:'bubble',kind:'speech',text:'대사',x:100,y:80,w:260,h:120,z:1,fill:'#ffffff',stroke:'#000000',tailX:150,tailY:180,erasures:[{points:[{x:130,y:20},{x:130,y:110}],width:28,soft:true}]},
    {id:'line',type:'drawing',x:100,y:350,w:250,h:60,z:2,points:[{x:10,y:30},{x:230,y:30}],stroke:'#000000',strokeWidth:12,erasures:[{points:[{x:100,y:0},{x:100,y:60}],width:20,soft:false}]},
  ],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'desktop.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
  await expect(page.locator('.web-erased-artwork')).toHaveCount(2);
  await page.locator('[data-element-id="bubble"]').click();
  await expect(page.getByRole('button',{name:'말풍선 꼬리 이동'})).toBeVisible();
  await expect(page.getByRole('button',{name:'크기 조절 se'})).toBeVisible();
  const save=page.waitForEvent('download');await page.getByRole('button',{name:'저장',exact:true}).click();const bytes=fs.readFileSync(await (await save).path());
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'again.wtoon',mimeType:'application/octet-stream',buffer:bytes});
  await expect(page.locator('.web-erased-artwork')).toHaveCount(2);
  await page.locator('[data-element-id="bubble"]').click();await expect(page.getByRole('button',{name:'말풍선 꼬리 이동'})).toBeVisible();
});


test('web eraser removes parts of pen strokes and single dots, with undo and reload',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
  let surface=page.getByLabel('펜 그리기 영역'),box=await surface.boundingBox();
  await page.mouse.move(box.x+45,box.y+60);await page.mouse.down();await page.mouse.move(box.x+200,box.y+60,{steps:8});await page.mouse.up();
  await page.mouse.click(box.x+150,box.y+125);
  await expect(page.locator('.web-drawing')).toHaveCount(2);
  await page.getByRole('button',{name:'지우개',exact:true}).click();
  surface=page.getByLabel('지우개 영역');box=await surface.boundingBox();
  await page.mouse.move(box.x+90,box.y+35);await page.mouse.down();await page.mouse.move(box.x+90,box.y+85,{steps:5});await page.mouse.up();
  await expect(page.locator('.web-erased-artwork')).toHaveCount(1);
  await page.mouse.click(box.x+150,box.y+125);
  await expect(page.locator('.web-erased-artwork')).toHaveCount(2);
  await page.getByRole('button',{name:'↶ 되돌리기'}).click();await expect(page.locator('.web-erased-artwork')).toHaveCount(1);
  await page.getByRole('button',{name:'↷ 다시'}).click();await expect(page.locator('.web-erased-artwork')).toHaveCount(2);
  await expect(page.locator('.web-status')).toContainText('브라우저 임시 원고 저장됨');
  await page.reload();await expect(page.locator('.web-erased-artwork')).toHaveCount(2);
});

test('mobile eraser respects selected scope and locked layers',async({browser})=>{
 const context=await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
 try{const page=await context.newPage();await page.goto(studio);
 const project={schemaVersion:4,title:'지우개 범위',episode:'1',canvas:{width:690,height:700,background:'#fff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[{id:'target',type:'panel',x:80,y:80,w:300,h:250,z:2,fill:'#ff0000',strokeWidth:0},{id:'locked',type:'panel',x:80,y:80,w:300,h:250,z:1,fill:'#0000ff',strokeWidth:0,locked:true}],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
 await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'erase.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
 await page.locator('[data-element-id="target"]').click();
 await page.getByRole('button',{name:'도구',exact:true}).click();await page.getByRole('button',{name:'지우개',exact:true}).click();
 await page.getByRole('button',{name:'도구',exact:true}).click();await page.getByLabel('지우기 대상').selectOption('selected');await page.getByRole('button',{name:'캔버스',exact:true}).click();
 const surface=page.getByLabel('지우개 영역'),box=await surface.boundingBox(),x=box.x+110,y=box.y+90,cdp=await context.newCDPSession(page);
 await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x+35,y:y+30}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
 await expect(page.locator('[data-element-id="target"] .web-erased-artwork')).toHaveCount(1);
 await expect(page.locator('[data-element-id="locked"] .web-erased-artwork')).toHaveCount(0);
 await page.getByRole('button',{name:'지우개 종료'}).click();await expect(surface).toHaveCount(0);
 }finally{await context.close()}
});


test('soft eraser and restore brush preserve a panel through PNG and file round trip',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  const project={schemaVersion:4,title:'부분 복원',episode:'1',canvas:{width:690,height:700,background:'#ffffff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[{id:'target',type:'panel',x:80,y:80,w:300,h:250,z:1,fill:'#ff0000',strokeWidth:0}],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'restore.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
  await page.locator('[data-element-id="target"]').click();
  await page.getByRole('button',{name:'부드러운 지우개',exact:true}).click();
  await page.getByLabel('지우기 대상').selectOption('selected');
  const surface=page.getByLabel('부드러운 지우개 영역'),box=await surface.boundingBox(),scale=box.width/690;
  await page.mouse.move(box.x+200*scale,box.y+120*scale);await page.mouse.down();await page.mouse.move(box.x+200*scale,box.y+190*scale,{steps:6});await page.mouse.up();
  await expect(page.locator('.web-erased-artwork')).toHaveCount(1);
  const pixel=async()=>{const d=page.waitForEvent('download');await page.getByRole('button',{name:'PNG 초안'}).click();const png=firstPngFromZip(fs.readFileSync(await (await d).path()));return page.evaluate(async data=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const ctx=c.getContext('2d');ctx.drawImage(i,0,0);return Array.from(ctx.getImageData(200,150,1,1).data)},png.toString('base64'))};
  const erased=await pixel();expect(erased[1]).toBeGreaterThan(100);
  await page.getByRole('button',{name:'복원 붓',exact:true}).click();
  const restore=page.getByLabel('복원 붓 영역'),b=await restore.boundingBox();
  await page.mouse.move(b.x+180*scale,b.y+150*scale);await page.mouse.down();await page.mouse.move(b.x+220*scale,b.y+150*scale,{steps:5});await page.mouse.up();
  const restored=await pixel();expect(restored[0]).toBeGreaterThan(200);expect(restored[1]).toBeLessThan(erased[1]-50);
  await page.getByRole('button',{name:'↶ 되돌리기'}).click();const undone=await pixel();expect(undone[1]).toBeGreaterThan(100);
  await page.getByRole('button',{name:'↷ 다시'}).click();
  const save=page.waitForEvent('download');await page.getByRole('button',{name:'저장',exact:true}).click();const bytes=fs.readFileSync(await (await save).path());
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'restore.wtoon',mimeType:'application/octet-stream',buffer:bytes});
  const reopened=await pixel();expect(reopened[1]).toBeLessThan(erased[1]-50);
});

test('mobile restore brush responds to touch and preserves locked overlapping elements',async({browser})=>{
 const context=await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
 try{const page=await context.newPage();await page.goto(studio);
 const project={schemaVersion:4,title:'모바일 복원',episode:'1',canvas:{width:690,height:700,background:'#ffffff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[{id:'target',type:'panel',x:80,y:80,w:300,h:250,z:2,fill:'#ff0000',strokeWidth:0,erasures:[{points:[{x:100,y:20},{x:100,y:200}],width:60,soft:false}]},{id:'locked',type:'panel',x:80,y:80,w:300,h:250,z:1,fill:'#0000ff',strokeWidth:0,locked:true,erasures:[{points:[{x:100,y:20},{x:100,y:200}],width:60,soft:false}]}],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
 await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'touch-restore.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
 await page.locator('[data-element-id="target"]').click();await page.getByRole('button',{name:'도구',exact:true}).click();await page.getByRole('button',{name:'복원 붓',exact:true}).click();
 await page.getByRole('button',{name:'도구',exact:true}).click();await page.getByLabel('복원 대상').selectOption('selected');await page.getByRole('button',{name:'캔버스',exact:true}).click();
 const surface=page.getByLabel('복원 붓 영역'),box=await surface.boundingBox(),scale=box.width/690,x=box.x+180*scale,y=box.y+150*scale,cdp=await context.newCDPSession(page);
 await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x+25,y}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
 await expect(page.locator('.web-status')).toContainText('요소의 지운 부분을 복원');
 await expect(page.locator('[data-element-id="locked"] .web-erased-artwork')).toHaveCount(1);
 await page.getByRole('button',{name:'복원 붓 종료'}).click();await expect(surface).toHaveCount(0);
 }finally{await context.close()}
});


test('PC brush opacity survives web preview, PNG and project round trip',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  const project={schemaVersion:4,title:'브러시 원고',episode:'1',canvas:{width:690,height:700,background:'#ffffff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[{id:'line',type:'drawing',x:100,y:100,w:200,h:50,z:1,brush:'watercolor',opacity:.25,points:[{x:20,y:25},{x:180,y:25}],stroke:'#000000',strokeWidth:12}],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'pc-brush.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
  const canvas=page.locator('.web-drawing-canvas');await expect(canvas).toHaveCount(1);
  const alpha=await canvas.evaluate(c=>c.getContext('2d').getImageData(Math.floor(c.width/2),Math.floor(c.height/2),1,1).data[3]);expect(alpha).toBeGreaterThan(35);expect(alpha).toBeLessThan(85);
  const out=page.waitForEvent('download');await page.getByRole('button',{name:'PNG 초안'}).click();const png=firstPngFromZip(fs.readFileSync(await (await out).path()));
  const shade=await page.evaluate(async data=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return x.getImageData(200,125,1,1).data[0]},png.toString('base64'));expect(shade).toBeGreaterThan(165);expect(shade).toBeLessThan(220);
  await page.locator('[data-element-id="line"]').click();await expect(page.getByLabel('선 브러시 종류')).toHaveValue('watercolor');await page.getByRole('button',{name:'선 불투명도 조절'}).click();await expect(page.getByLabel('선 불투명도',{exact:true})).toHaveValue('0.25');
  await page.getByLabel('선 브러시 종류').selectOption('pencil');await page.getByLabel('선 불투명도',{exact:true}).fill('0.5');
  const save=page.waitForEvent('download');await page.getByRole('button',{name:'저장',exact:true}).click();const bytes=fs.readFileSync(await (await save).path());
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'brush.wtoon',mimeType:'application/octet-stream',buffer:bytes});
  await page.locator('[data-element-id="line"]').click();await expect(page.getByLabel('선 브러시 종류')).toHaveValue('pencil');await page.getByRole('button',{name:'선 불투명도 조절'}).click();await expect(page.getByLabel('선 불투명도',{exact:true})).toHaveValue('0.5');
});

test('mobile touch creates a stroke with the chosen brush and opacity',async({browser})=>{
 const context=await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
 try{const page=await context.newPage();await page.goto(studio);await page.getByRole('button',{name:'도구',exact:true}).click();await page.getByRole('button',{name:'✎ 펜 그리기'}).click();
 await page.getByRole('button',{name:'도구',exact:true}).click();await page.getByLabel('브러시 종류').selectOption('marker');await page.getByRole('button',{name:'펜 불투명도 조절'}).click();await page.getByLabel('펜 불투명도',{exact:true}).fill('0.4');await page.getByRole('button',{name:'캔버스',exact:true}).click();
 const box=await page.getByLabel('펜 그리기 영역').boundingBox(),x=box.x+45,y=box.y+55,cdp=await context.newCDPSession(page);
 await cdp.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x+45,y:y+35}]});await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
 await expect(page.locator('.web-drawing')).toHaveCount(1);await expect(page.locator('.web-status')).toContainText('브라우저 임시 원고 저장됨');
 const stroke=await page.evaluate(()=>new Promise((resolve,reject)=>{const req=indexedDB.open('webtoon-studio-web');req.onerror=()=>reject(req.error);req.onsuccess=()=>{const db=req.result,read=db.transaction('drafts').objectStore('drafts').get('current');read.onsuccess=()=>{resolve(read.result.elements.find(e=>e.type==='drawing'));db.close()};read.onerror=()=>reject(read.error)}}));
 expect(stroke.brush).toBe('marker');expect(stroke.opacity).toBeCloseTo(.4);
 }finally{await context.close()}
});


test('double frame can hide artwork in its gap in editor and PNG',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  const red=await page.evaluate(()=>{const c=document.createElement('canvas');c.width=8;c.height=8;const x=c.getContext('2d');x.fillStyle='#ff0000';x.fillRect(0,0,8,8);return c.toDataURL()});
  const project={schemaVersion:4,title:'이중 프레임',episode:'1',canvas:{width:690,height:700,background:'#ffffff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[{id:'panel',type:'panel',x:100,y:100,w:200,h:150,z:1,fill:'#ffffff',stroke:'#000000',strokeWidth:4,frameStyle:'double',frameGap:20,frameImageGapHidden:true,image:red,imageFit:'cover'}],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'frame.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
  const panel=page.locator('[data-element-id="panel"]');await expect(panel.locator('.web-panel-image-window')).toHaveCSS('clip-path',/inset/);
  const download=page.waitForEvent('download');await page.getByRole('button',{name:'PNG 초안'}).click();const png=firstPngFromZip(fs.readFileSync(await (await download).path()));
  const pixels=await page.evaluate(async data=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return [[112,112],[200,175]].map(([a,b])=>[...x.getImageData(a,b,1,1).data])},png.toString('base64'));
  expect(pixels[0][0]).toBeGreaterThan(220);expect(pixels[0][1]).toBeGreaterThan(220);expect(pixels[1][0]).toBeGreaterThan(220);expect(pixels[1][1]).toBeLessThan(40);
  await panel.click({position:{x:100,y:70}});await expect(page.getByRole('button',{name:/프레임 사이 이미지 숨김/})).toHaveAttribute('aria-pressed','true');
  await page.getByRole('button',{name:/프레임 사이 이미지 숨김/}).click();await expect(panel.locator('.web-panel-image-window')).toHaveCSS('clip-path','none');
});

test('bubble vertices, tail bend, lock marker and direct delete work with undo',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  const project={schemaVersion:4,title:'말풍선',episode:'1',canvas:{width:690,height:700,background:'#ffffff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[{id:'bubble',type:'bubble',x:100,y:100,w:220,h:120,z:1,kind:'speech',text:'안녕',tailX:160,tailY:155,fill:'#ffffff',stroke:'#222222',locked:false}],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'bubble.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
  const bubble=page.locator('[data-element-id="bubble"]');await bubble.click({position:{x:80,y:50}});
  await page.getByRole('button',{name:'◇ 꼭짓점 편집 켜기'}).last().click();await expect(bubble.getByRole('button',{name:'말풍선 꼭짓점 1 이동'})).toBeVisible();
  await page.getByRole('button',{name:'꺾임',exact:true}).click();await expect(page.getByRole('button',{name:'꺾임',exact:true})).toHaveAttribute('aria-pressed','true');
  await page.getByTitle('잠금 전환').first().click();await expect(bubble.getByLabel('잠긴 요소')).toBeVisible();
  await page.getByTitle('잠금 전환').first().click();await expect(bubble.getByLabel('잠긴 요소')).toHaveCount(0);
  await bubble.getByRole('button',{name:'선택 요소 삭제'}).click();await expect(bubble).toHaveCount(0);
  await page.getByRole('button',{name:/되돌리기/}).click();await expect(bubble).toHaveCount(1);
  const saved=page.waitForEvent('download');await page.getByRole('button',{name:'저장',exact:true}).click();const bytes=fs.readFileSync(await (await saved).path());
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'bubble.wtoon',mimeType:'application/octet-stream',buffer:bytes});
  await expect(bubble).toHaveCount(1);await bubble.click({position:{x:80,y:50}});await expect(bubble.getByRole('button',{name:'말풍선 꼭짓점 1 이동'})).toBeVisible();await expect(page.getByRole('button',{name:'꺾임',exact:true})).toHaveAttribute('aria-pressed','true');
});

test('mobile bubble tail modes can be adjusted on the canvas',async({page})=>{
  await page.setViewportSize({width:390,height:844});await page.goto(studio);
  const project={schemaVersion:4,title:'꼬리 빠른 설정',episode:'1',canvas:{width:690,height:800,background:'#ffffff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[{id:'bubble',type:'bubble',x:80,y:100,w:340,h:150,z:1,kind:'speech',text:'안녕',tailX:260,tailY:190,fill:'#ffffff',stroke:'#222222'}],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'tail.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
  const bubble=page.locator('[data-element-id="bubble"]');await bubble.click({position:{x:50,y:30}});
  const trigger=bubble.getByRole('button',{name:'캔버스 꼬리 모양'}),handle=bubble.getByRole('button',{name:'말풍선 꼬리 이동'});await expect(trigger).toBeVisible();
  const a=await trigger.boundingBox(),b=await handle.boundingBox();expect(a.x>=b.x+b.width+4||a.x+a.width<=b.x-4||a.y>=b.y+b.height+4||a.y+a.height<=b.y-4).toBe(true);
  await page.mouse.move(b.x+b.width/2,b.y+b.height/2);await page.mouse.down();await page.mouse.move(b.x+b.width/2+20,b.y+b.height/2+12,{steps:4});await page.mouse.up();
  await expect.poll(async()=>{const moved=await handle.boundingBox();return Math.round(moved.x-b.x)}).toBeGreaterThan(5);await trigger.click();
  const openHandle=await handle.boundingBox();await page.mouse.move(openHandle.x+openHandle.width/2,openHandle.y+openHandle.height/2);await page.mouse.down();await page.mouse.move(openHandle.x+openHandle.width/2+12,openHandle.y+openHandle.height/2+10,{steps:3});await page.mouse.up();
  await expect.poll(async()=>{const moved=await handle.boundingBox();return Math.round(moved.x-openHandle.x)}).toBeGreaterThan(3);
  await expect(trigger).toHaveAttribute('aria-expanded','false');await trigger.click();
  await expect(bubble.getByRole('group',{name:'캔버스 꼬리 설정'})).toBeVisible();await bubble.getByRole('button',{name:'꺾임',exact:true}).click();
  await expect(bubble.getByRole('button',{name:'꺾임',exact:true})).toHaveAttribute('aria-pressed','true');await bubble.getByRole('slider',{name:'캔버스 꼬리 굽힘'}).fill('20');
  await bubble.getByRole('slider',{name:'캔버스 꼬리 길이'}).fill('80');await bubble.getByRole('slider',{name:'캔버스 꼬리 폭'}).fill('70');
  await expect(bubble.getByRole('group',{name:'캔버스 꼬리 설정'})).toContainText('80px');await expect(bubble.getByRole('group',{name:'캔버스 꼬리 설정'})).toContainText('70px');
  const widthSlider=bubble.getByRole('slider',{name:'캔버스 꼬리 폭'});await widthSlider.dispatchEvent('pointerdown',{pointerId:99,button:0});await widthSlider.fill('72');await widthSlider.fill('74');await widthSlider.dispatchEvent('pointerup',{pointerId:99,button:0});
  await page.getByRole('button',{name:/되돌리기/}).click();await trigger.click();await expect(widthSlider).toHaveValue('70');
  await page.locator('.web-toolbar__heading').click();await expect(trigger).toHaveAttribute('aria-expanded','false');await expect(bubble).toHaveClass(/is-selected/);
  await trigger.click();await page.keyboard.press('Escape');await expect(trigger).toHaveAttribute('aria-expanded','false');await expect(bubble).toHaveClass(/is-selected/);
  await trigger.click();await page.goBack();await expect(trigger).toHaveAttribute('aria-expanded','false');await expect(bubble).toHaveCount(1);
  await trigger.click();await bubble.getByRole('button',{name:'꼬리 기본값'}).click();await expect(bubble.getByRole('group',{name:'캔버스 꼬리 설정'})).toContainText('35px');
  await bubble.getByRole('button',{name:'꺾임',exact:true}).click();
  await page.getByRole('button',{name:/레이어·속성/}).click();await expect(page.getByRole('button',{name:'꺾임',exact:true})).toHaveAttribute('aria-pressed','true');
});

test('PC polygon panels clip artwork consistently in editor and PNG and survive saving',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  const red=await page.evaluate(()=>{const c=document.createElement('canvas');c.width=10;c.height=10;const x=c.getContext('2d');x.fillStyle='#ff0000';x.fillRect(0,0,10,10);return c.toDataURL()});
  const project={schemaVersion:4,title:'컷 모양',episode:'1',canvas:{width:690,height:700,background:'#ffffff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[{id:'panel',type:'panel',x:100,y:100,w:200,h:150,z:1,fill:'#ffffff',stroke:'#000000',strokeWidth:4,shape:'slant-left',image:red,imageFit:'cover'}],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'pc-panel.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
  const panel=page.locator('[data-element-id="panel"]');await expect(panel.locator('.web-panel-outline')).toHaveCount(1);
  await page.addStyleTag({content:'.web-resize-handle,.web-rotate-handle,.web-image-adjust{visibility:hidden!important}'});
  const sample=async(buffer,points)=>page.evaluate(async({data,points})=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return points.map(([a,b])=>Array.from(x.getImageData(Math.round(a),Math.round(b),1,1).data))},{data:buffer.toString('base64'),points});
  const verify=async()=>{await panel.locator("img").evaluate(image=>image.decode());const b=await panel.boundingBox(),scale=b.width/200,shot=await panel.screenshot();const [outside,inside]=await sample(shot,[[4*scale,4*scale],[100*scale,75*scale]]);expect(outside[0]).toBeGreaterThan(220);expect(outside[1]).toBeGreaterThan(220);expect(inside[0]).toBeGreaterThan(200);expect(inside[1]).toBeLessThan(40);const download=page.waitForEvent('download');await page.getByRole('button',{name:'PNG 초안'}).click();const png=firstPngFromZip(fs.readFileSync(await (await download).path()));const [out,inset]=await sample(png,[[104,104],[200,175]]);expect(out[1]).toBeGreaterThan(220);expect(inset[0]).toBeGreaterThan(200);expect(inset[1]).toBeLessThan(40)};
  await verify();await panel.click({position:{x:100,y:70}});await expect(page.getByLabel('컷 모양')).toHaveValue('slant-left');
  await page.getByLabel('컷 모양').selectOption('diamond');await verify();
  await page.getByLabel('컷 모양').selectOption('polygon');await page.getByLabel('컷 다각형 꼭짓점').fill('50,0 100,100 0,100');await page.getByLabel('컷 다각형 꼭짓점').blur();await verify();
  const save=page.waitForEvent('download');await page.getByRole('button',{name:'저장',exact:true}).click();const bytes=fs.readFileSync(await (await save).path());
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'polygon.wtoon',mimeType:'application/octet-stream',buffer:bytes});
  await panel.click({position:{x:100,y:70}});await expect(page.getByLabel('컷 모양')).toHaveValue('polygon');await expect(page.getByLabel('컷 다각형 꼭짓점')).toHaveValue('50,0 100,100 0,100');await verify();
});

test('mobile lets a user choose a hexagonal panel shape',async({browser})=>{
 const context=await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
 try{const page=await context.newPage();await page.goto(studio);await page.getByRole('button',{name:'도구',exact:true}).click();await page.getByRole('button',{name:'▣ 컷'}).click();await page.getByRole('button',{name:/레이어·속성/}).click();await page.getByLabel('컷 모양').selectOption('hexagon');await page.getByRole('button',{name:'캔버스',exact:true}).click();await expect(page.locator('.web-panel-outline')).toHaveCount(1);await expect(page.locator('.web-panel-content')).toHaveCSS('clip-path',/polygon/)}finally{await context.close()}
});


test('asymmetric split preserves image composition and erasure positions',async({page})=>{
 await page.setViewportSize({width:1280,height:800});await page.goto(studio);
 const red=await page.evaluate(()=>{const c=document.createElement('canvas');c.width=10;c.height=10;const x=c.getContext('2d');x.fillStyle='#ff0000';x.fillRect(0,0,10,10);return c.toDataURL()});
 const project={schemaVersion:4,title:'분할 보존',episode:'1',canvas:{width:690,height:700,background:'#ffffff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[{id:'original',type:'panel',x:80,y:80,w:300,h:250,z:1,fill:'#ffffff',strokeWidth:0,image:red,imageFit:'cover',erasures:[{points:[{x:240,y:20},{x:240,y:180}],width:30,soft:false}]}],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
 await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'split.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
 const original=page.locator('[data-element-id="original"]');await original.click({position:{x:50,y:50}});
 await page.getByRole('button',{name:'컷 분할 위치 조절'}).click();await page.getByLabel('컷 분할 위치',{exact:true}).fill('0.3');await page.getByLabel('컷 사이 간격').fill('20');await page.getByRole('button',{name:'좌우로 나누기'}).click();
 await expect(page.locator('.web-panel')).toHaveCount(2);await expect(page.locator('.web-status')).toContainText('컷을 좌우로 나눴습니다');
 const data=await page.locator('.web-panel').evaluateAll(nodes=>nodes.map(n=>({left:parseFloat(n.style.left),width:parseFloat(n.style.width)})));const zoom=await page.locator('.web-canvas').evaluate(n=>parseFloat(n.style.width)/690);
 expect(data[0].width/zoom).toBeCloseTo(80,0);expect((data[1].left-data[0].left-data[0].width)/zoom).toBeCloseTo(20,0);expect(data[1].width/zoom).toBeCloseTo(200,0);
 const out=page.waitForEvent('download');await page.getByRole('button',{name:'PNG 초안'}).click();const png=firstPngFromZip(fs.readFileSync(await (await out).path()));
 const colors=await page.evaluate(async data=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return [[320,160],[290,160],[170,160]].map(([a,b])=>Array.from(x.getImageData(a,b,1,1).data))},png.toString('base64'));
 expect(colors[0][1]).toBeGreaterThan(220);expect(colors[1][0]).toBeGreaterThan(220);expect(colors[1][1]).toBeLessThan(40);expect(colors[2][1]).toBeGreaterThan(220);
 await page.getByRole('button',{name:'↶ 되돌리기'}).click();await expect(page.locator('.web-panel')).toHaveCount(1);
});

test('mobile diagonal split keeps both parts and exports the gap',async({browser})=>{
 const context=await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true});
 try{const page=await context.newPage();await page.goto(studio);
 const project={schemaVersion:4,title:'사선 분할',episode:'1',canvas:{width:690,height:700,background:'#ffffff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[{id:'original',type:'panel',x:80,y:80,w:300,h:250,z:1,fill:'#ff0000',strokeWidth:0}],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
 await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'diagonal.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
 await page.locator('[data-element-id="original"]').click();await page.getByRole('button',{name:/레이어·속성/}).click();await page.getByLabel('컷 사이 간격').fill('20');await page.getByRole('button',{name:'사선으로 나누기'}).click();
 await expect(page.locator('.web-panel')).toHaveCount(2);await expect(page.locator('.web-panel-outline')).toHaveCount(2);
 await page.getByRole('button',{name:'캔버스',exact:true}).click();
 const out=page.waitForEvent('download');await page.getByRole('button',{name:'PNG 초안'}).click();const png=firstPngFromZip(fs.readFileSync(await (await out).path()));
 const colors=await page.evaluate(async data=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return [[120,100],[350,300],[230,205]].map(([a,b])=>Array.from(x.getImageData(a,b,1,1).data))},png.toString('base64'));
 expect(colors[0][1]).toBeLessThan(40);expect(colors[1][1]).toBeLessThan(40);expect(colors[2][1]).toBeGreaterThan(220);
 await page.getByRole('button',{name:'↶ 되돌리기'}).click();await expect(page.locator('.web-panel')).toHaveCount(1);
 }finally{await context.close()}
});


test('PNG pages keep rotated cuts, erased portions and brush strokes across page boundaries',async({page})=>{
  await page.setViewportSize({width:1280,height:800});await page.goto(studio);
  const project={schemaVersion:4,title:'회전 경계',episode:'1',canvas:{width:690,height:2400,background:'#ffffff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[
    {id:'masked',type:'panel',x:100,y:2020,w:200,h:30,rotation:90,z:1,fill:'#ff0000',strokeWidth:0,erasures:[{points:[{x:45,y:0},{x:45,y:30}],width:20,soft:false}]},
    {id:'lower',type:'panel',x:350,y:1950,w:200,h:30,rotation:90,z:2,fill:'#00aa00',strokeWidth:0},
    {id:'stroke',type:'drawing',x:570,y:2010,w:80,h:20,rotation:90,z:3,stroke:'#0000ff',strokeWidth:8,points:[{x:0,y:10},{x:80,y:10}]}
  ],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'rotated.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
  const download=page.waitForEvent('download');await page.getByRole('button',{name:'PNG 초안'}).click();const pages=pngPagesFromZip(fs.readFileSync(await (await download).path()));
  const sample=async(buffer,points)=>page.evaluate(async({data,points})=>{const i=new Image();i.src='data:image/png;base64,'+data;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);return points.map(([a,b])=>Array.from(x.getImageData(a,b,1,1).data))},{data:buffer.toString('base64'),points});
  const [red,erased,blue]=await sample(pages.get('001.png'),[[200,1955],[200,1980],[610,1990]]);
  expect(red[0]).toBeGreaterThan(200);expect(red[1]).toBeLessThan(50);expect(erased[1]).toBeGreaterThan(220);expect(blue[2]).toBeGreaterThan(200);expect(blue[0]).toBeLessThan(50);
  const [redNext,greenNext]=await sample(pages.get('002.png'),[[200,30],[450,30]]);
  expect(redNext[0]).toBeGreaterThan(200);expect(redNext[1]).toBeLessThan(50);expect(greenNext[1]).toBeGreaterThan(100);expect(greenNext[0]).toBeLessThan(50);
});


test('opening a slow file never overwrites edits made during loading',async({page})=>{
 await page.addInitScript(()=>{const original=File.prototype.arrayBuffer;File.prototype.arrayBuffer=function(){return this.name==='slow.json'?new Promise((resolve,reject)=>setTimeout(()=>original.call(this).then(resolve,reject),1000)):original.call(this)}});
 await page.setViewportSize({width:1280,height:800});await page.goto(studio);
 await expect(page.getByRole('textbox',{name:'작품명'})).toBeVisible();
 const project={schemaVersion:4,title:'불러온 이전 원고',canvas:{width:690,height:700,background:'#ffffff'},elements:[],assets:[]};
 await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'slow.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
 await page.getByRole('textbox',{name:'작품명'}).fill('읽는 중 새로 수정한 원고');
 await expect(page.locator('.web-status')).toContainText('여는 동안 편집 내용이 바뀌어 현재 원고를 유지했습니다');
 await expect(page.getByRole('textbox',{name:'작품명'})).toHaveValue('읽는 중 새로 수정한 원고');
 await page.getByRole('textbox',{name:'작품명'}).fill('읽는 중 새로 수정한 원고!');
 await expect(page.locator('.web-status')).toContainText('브라우저 임시 원고 저장됨');await page.reload();
 await expect(page.getByRole('textbox',{name:'작품명'})).toHaveValue('읽는 중 새로 수정한 원고!');
});

test('oversized declared ZIP entry is rejected while keeping the current draft',async({page})=>{
 await page.setViewportSize({width:1280,height:800});await page.goto(studio);await page.getByRole('textbox',{name:'작품명'}).fill('안전하게 유지');
 const saved=page.waitForEvent('download');await page.getByRole('button',{name:'저장',exact:true}).click();const bytes=fs.readFileSync(await (await saved).path());
 const central=bytes.indexOf(Buffer.from([0x50,0x4b,0x01,0x02]));expect(central).toBeGreaterThan(0);bytes.writeUInt32LE(301*1024*1024,central+24);
 await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'large.wtoon',mimeType:'application/octet-stream',buffer:bytes});
 await expect(page.locator('.web-status')).toContainText('압축을 푼 작품이 300MB를 넘습니다');
 await expect(page.getByRole('textbox',{name:'작품명'})).toHaveValue('안전하게 유지');
});

test('new project waits for an earlier slow autosave before clearing the draft',async({page})=>{
 await page.addInitScript(()=>{const open=indexedDB.open.bind(indexedDB);let calls=0;window.__webtoonDraftOpenCalls=0;indexedDB.open=(...args)=>{const native=open(...args),number=++calls;window.__webtoonDraftOpenCalls=calls;const fake={get result(){return native.result},get error(){return native.error},onupgradeneeded:null,onsuccess:null,onerror:null};native.onupgradeneeded=e=>fake.onupgradeneeded?.(e);native.onerror=e=>fake.onerror?.(e);native.onsuccess=e=>setTimeout(()=>fake.onsuccess?.(e),number===2?1800:0);return fake}});
 await page.setViewportSize({width:1280,height:800});await page.goto(studio);
 await page.getByRole('textbox',{name:'작품명'}).fill('이전 원고');await page.getByRole('button',{name:'▣ 컷'}).click();
 await page.waitForFunction(()=>window.__webtoonDraftOpenCalls>=2);
 page.once('dialog',dialog=>dialog.accept());await page.getByRole('button',{name:'새 원고'}).click();
 await expect(page.locator('.web-panel')).toHaveCount(0);await expect(page.getByRole('textbox',{name:'작품명'})).not.toHaveValue('이전 원고');
 await page.reload();await expect(page.locator('.web-panel')).toHaveCount(0);await expect(page.getByRole('textbox',{name:'작품명'})).not.toHaveValue('이전 원고');
});


test('initial draft restore does not replace edits made while loading',async({page})=>{
 await page.setViewportSize({width:1280,height:800});await page.goto(studio);
 await page.getByRole('textbox',{name:'작품명'}).fill('복원 전 원고');await expect(page.locator('.web-status')).toContainText('브라우저 임시 원고 저장됨');
 await page.addInitScript(()=>{const open=indexedDB.open.bind(indexedDB);let count=0;indexedDB.open=(...args)=>{const native=open(...args),number=++count;const fake={get result(){return native.result},get error(){return native.error},onupgradeneeded:null,onsuccess:null,onerror:null};native.onupgradeneeded=e=>fake.onupgradeneeded?.(e);native.onerror=e=>fake.onerror?.(e);native.onsuccess=e=>setTimeout(()=>fake.onsuccess?.(e),number===1?1200:0);return fake}});
 await page.reload();await page.getByRole('textbox',{name:'작품명'}).fill('복원 도중 새 편집');
 await expect(page.locator('.web-status')).toContainText('현재 편집 내용을 유지했습니다');await expect(page.getByRole('textbox',{name:'작품명'})).toHaveValue('복원 도중 새 편집');
 await expect(page.locator('.web-status')).toContainText('브라우저 임시 원고 저장됨');await page.reload();await expect(page.getByRole('textbox',{name:'작품명'})).toHaveValue('복원 도중 새 편집');
});

test('new project keeps edits made while its draft clear is pending',async({page})=>{
 await page.addInitScript(()=>{const open=indexedDB.open.bind(indexedDB);let count=0;indexedDB.open=(...args)=>{const native=open(...args),number=++count;const fake={get result(){return native.result},get error(){return native.error},onupgradeneeded:null,onsuccess:null,onerror:null};native.onupgradeneeded=e=>fake.onupgradeneeded?.(e);native.onerror=e=>fake.onerror?.(e);native.onsuccess=e=>setTimeout(()=>fake.onsuccess?.(e),number===3?1300:0);return fake}});
 await page.setViewportSize({width:1280,height:800});await page.goto(studio);await page.getByRole('textbox',{name:'작품명'}).fill('기존 원고');await expect(page.locator('.web-status')).toContainText('브라우저 임시 원고 저장됨');
 page.once('dialog',dialog=>dialog.accept());await page.getByRole('button',{name:'새 원고'}).click();
 await page.getByRole('textbox',{name:'작품명'}).fill('새 원고 준비 중 편집');
 await expect(page.locator('.web-status')).toContainText('새 원고 준비 중 편집 내용이 바뀌어 현재 원고를 유지했습니다');
 await expect(page.getByRole('textbox',{name:'작품명'})).toHaveValue('새 원고 준비 중 편집');await page.reload();
 await expect(page.getByRole('textbox',{name:'작품명'})).toHaveValue('새 원고 준비 중 편집');
});

test('saving keeps the starting title and episode when edits happen during packaging',async({page})=>{
  await page.goto(studio);
  await page.getByLabel('작품명').fill('저장 전 제목');
  await page.getByLabel('회차').fill('1화');
  await page.evaluate(()=>{
    const original=crypto.subtle.digest.bind(crypto.subtle);
    crypto.subtle.digest=async(...args)=>{crypto.subtle.digest=original;await new Promise(resolve=>{window.releaseDigest=resolve});return original(...args)};
  });
  const download=page.waitForEvent('download');
  await page.getByRole('button',{name:'저장',exact:true}).click();
  await expect.poll(()=>page.evaluate(()=>typeof window.releaseDigest)).toBe('function');
  await page.getByLabel('작품명').fill('바뀐 제목');
  await page.getByLabel('회차').fill('2화');
  await page.evaluate(()=>window.releaseDigest());
  const file=await download;
  expect(file.suggestedFilename()).toBe('저장 전 제목_1화.wtoon');
  expect(await page.getByLabel('작품명').inputValue()).toBe('바뀐 제목');
});
test('slow image import cannot overwrite a newer image in the same panel',async({page})=>{
  await page.goto(studio);
  const first=fs.readFileSync(new URL('../assets/music-play.png',import.meta.url));
  const second=fs.readFileSync(new URL('../../AIPlayground/WebtoonStudioSource/src/web/assets/home-icon-webtoon.png',import.meta.url));
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.evaluate(()=>{
    const original=FileReader.prototype.readAsDataURL;
    FileReader.prototype.readAsDataURL=function(file){FileReader.prototype.readAsDataURL=original;window.releaseImageRead=()=>original.call(this,file)};
  });
  const input=page.locator('input[type=file][accept="image/*"]');
  await input.setInputFiles({name:'slow.png',mimeType:'image/png',buffer:first});
  await expect.poll(()=>page.evaluate(()=>typeof window.releaseImageRead)).toBe('function');
  await input.setInputFiles({name:'new.png',mimeType:'image/png',buffer:second});
  await expect(page.locator('.web-panel img')).toHaveCount(1);
  const newer=await page.locator('.web-panel img').getAttribute('src');
  await expect(page.getByRole('button',{name:'새 원고'})).toBeDisabled();
  await expect(page.getByRole('button',{name:'저장',exact:true})).toBeDisabled();
  await page.evaluate(()=>window.releaseImageRead());
  await expect(page.getByText('이미지를 읽는 동안 컷이 바뀌어 기존 이미지를 유지했습니다.')).toBeVisible();
  await expect(page.locator('.web-panel img')).toHaveAttribute('src',newer);
  await expect(page.locator('.web-assets button')).toHaveCount(1);
  await expect(page.getByRole('button',{name:'새 원고'})).toBeEnabled();
  await expect(page.getByRole('button',{name:'저장',exact:true})).toBeEnabled();
});
test('multiple selected elements copy and cut together with relative positions and undo',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  const layers=page.locator('.web-layers > div > button:first-child');
  await layers.first().click();
  await layers.nth(1).click({modifiers:['Shift']});
  await expect(page.locator('.web-element.is-group-selected')).toHaveCount(2);
  const originals=await page.locator('.web-element').evaluateAll(items=>items.map(e=>({x:parseFloat(e.style.left),y:parseFloat(e.style.top)})));
  await page.keyboard.press('Control+c');
  await page.keyboard.press('Control+v');
  await expect(page.locator('.web-element')).toHaveCount(4);
  await expect(page.locator('.web-element.is-group-selected')).toHaveCount(2);
  const copies=await page.locator('.web-element.is-group-selected').evaluateAll(items=>items.map(e=>({x:parseFloat(e.style.left),y:parseFloat(e.style.top)})));
  expect(Math.abs((copies[1].x-copies[0].x)-(originals[1].x-originals[0].x))).toBeLessThan(.1);
  expect(Math.abs((copies[1].y-copies[0].y)-(originals[1].y-originals[0].y))).toBeLessThan(.1);
  await page.keyboard.press('Control+x');
  await expect(page.locator('.web-element')).toHaveCount(2);
  await page.keyboard.press('Control+z');
  await expect(page.locator('.web-element')).toHaveCount(4);
});
test('right-click preserves multi-selection and group menu copies and deletes together',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  const layers=page.locator('.web-layers > div > button:first-child');
  await layers.first().click();
  await layers.nth(1).click({modifiers:['Shift']});
  const panels=page.locator('.web-panel');
  await panels.last().click({button:'right',position:{x:5,y:5}});
  await expect(page.locator('.web-panel.is-group-selected')).toHaveCount(2);
  await page.getByRole('menuitem',{name:'선택 요소 복사'}).click();
  await page.locator('.web-canvas').click({button:'right',position:{x:5,y:5}});
  await page.getByRole('menuitem',{name:'여기에 붙여넣기'}).click();
  await expect(panels).toHaveCount(4);
  await panels.last().click({button:'right',position:{x:5,y:5}});
  await page.getByRole('menuitem',{name:'선택 요소 삭제'}).click();
  await expect(panels).toHaveCount(2);
  await page.keyboard.press('Control+z');
  await expect(panels).toHaveCount(4);
});

test('mobile multi-selection can copy several elements from the properties panel',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.locator('.web-layer-select-mode').click();
  const layers=page.locator('.web-layers > div > button:first-child');
  await layers.nth(1).click();
  await page.getByRole('button',{name:'요소 복사'}).click();
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▤ 붙여넣기'}).click();
  await expect(page.locator('.web-panel')).toHaveCount(4);
});
test('group duplicate keeps relative positions, clipboard, and undo',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  const layers=page.locator('.web-layers > div > button:first-child');
  await layers.first().click();
  await page.keyboard.press('Control+c');
  await layers.nth(1).click({modifiers:['Shift']});
  const originals=await page.locator('.web-element').evaluateAll(items=>items.map(e=>({x:parseFloat(e.style.left),y:parseFloat(e.style.top)})));
  await page.keyboard.press('Control+d');
  await expect(page.locator('.web-element')).toHaveCount(4);
  await expect(page.locator('.web-element.is-group-selected')).toHaveCount(2);
  const copies=await page.locator('.web-element.is-group-selected').evaluateAll(items=>items.map(e=>({x:parseFloat(e.style.left),y:parseFloat(e.style.top)})));
  expect(Math.abs((copies[1].x-copies[0].x)-(originals[1].x-originals[0].x))).toBeLessThan(.1);
  expect(Math.abs((copies[1].y-copies[0].y)-(originals[1].y-originals[0].y))).toBeLessThan(.1);
  await page.keyboard.press('Control+z');
  await expect(page.locator('.web-element')).toHaveCount(2);
  await page.keyboard.press('Control+v');
  await expect(page.locator('.web-element')).toHaveCount(3);
});

test('mobile multiple selection duplicates from properties',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.locator('.web-layer-select-mode').click();
  await page.locator('.web-layers > div > button:first-child').nth(1).click();
  await page.getByRole('button',{name:'선택 복제'}).click();
  await expect(page.locator('.web-panel')).toHaveCount(4);
});
test('group context menu duplicates all selected panels',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  const layers=page.locator('.web-layers > div > button:first-child');
  await layers.first().click();
  await layers.nth(1).click({modifiers:['Shift']});
  await page.locator('.web-panel').last().click({button:'right',position:{x:5,y:5}});
  await page.getByRole('menuitem',{name:'선택 요소 복제'}).click();
  await expect(page.locator('.web-panel')).toHaveCount(4);
  await expect(page.locator('.web-panel.is-group-selected')).toHaveCount(2);
});
test('panel spacing shifts following artwork and canvas with undo and overlap protection',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByLabel('위쪽',{exact:true}).fill('700');
  const panels=page.locator('.web-panel');
  const initialHeight=Number(await page.getByLabel('캔버스 높이').inputValue());
  await page.locator('.web-layers > div > button:first-child').last().click();
  const secondY=await panels.nth(1).evaluate(e=>parseFloat(e.style.top));
  await page.getByRole('button',{name:'여백 늘리기'}).click();
  expect(Number(await page.getByLabel('캔버스 높이').inputValue())).toBe(initialHeight+100);
  const zoom=await panels.first().evaluate(e=>parseFloat(e.style.width)/580);
  expect(await panels.nth(1).evaluate(e=>parseFloat(e.style.top))).toBeCloseTo(secondY+100*zoom,1);
  await page.keyboard.press('Control+z');
  expect(Number(await page.getByLabel('캔버스 높이').inputValue())).toBe(initialHeight);
  await expect.poll(()=>panels.nth(1).evaluate(e=>parseFloat(e.style.top))).toBeCloseTo(secondY,1);
  await page.getByRole('button',{name:'여백 줄이기'}).click();
  expect(Number(await page.getByLabel('캔버스 높이').inputValue())).toBe(initialHeight-100);
  await page.keyboard.press('Control+z');
  await page.locator('.web-layers > div > button:first-child').first().click();
  await page.getByLabel('위쪽',{exact:true}).fill('200');
  await page.locator('.web-layers > div > button:first-child').last().click();
  await page.getByRole('button',{name:'여백 늘리기'}).click();
  await expect(page.getByText(/경계에 걸친/)).toBeVisible();
  expect(Number(await page.getByLabel('캔버스 높이').inputValue())).toBe(initialHeight);
});
test('mobile panel spacing can be adjusted from selected panel properties',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.getByRole('button',{name:'여백 늘리기'}).click();
  await expect(page.getByText('컷 아래 여백을 100px 늘렸습니다.')).toBeVisible();
  await page.getByRole('button',{name:'여백 줄이기'}).click();
  await expect(page.getByText('컷 아래 여백을 100px 줄였습니다.')).toBeVisible();
});
test('custom panel spacing validates input and preserves web canvas height limits',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  const spacing=page.getByLabel('조절할 여백');
  await spacing.fill('35');
  const height=page.getByLabel('캔버스 높이');
  const initial=Number(await height.inputValue());
  await page.getByRole('button',{name:'여백 늘리기'}).click();
  expect(Number(await height.inputValue())).toBe(initial+35);
  await page.keyboard.press('Control+z');
  expect(Number(await height.inputValue())).toBe(initial);
  await spacing.fill('0');
  await expect(page.getByRole('button',{name:'여백 늘리기'})).toBeDisabled();
  await spacing.fill('5001');
  await expect(page.getByRole('button',{name:'여백 줄이기'})).toBeDisabled();
  await page.getByLabel('세로',{exact:true}).fill('100');
  await height.fill('500');
  await spacing.fill('101');
  await page.getByRole('button',{name:'여백 줄이기'}).click();
  await expect(page.getByText(/400px 이상 유지/)).toBeVisible();
  expect(await height.inputValue()).toBe('500');
});
for(const viewport of [{width:1280,height:800},{width:390,height:844}])test(`reader preview renders and returns to editor at ${viewport.width}px`,async({page})=>{
  await page.setViewportSize(viewport);
  await page.goto(studio);
  if(viewport.width<760)await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:'미리보기'}).click();
  const dialog=page.getByRole('dialog',{name:'미리보기'});
  await expect(dialog).toBeVisible();
  await expect(dialog.getByRole('img',{name:'원고 1페이지'})).toBeVisible();
  await expect.poll(()=>dialog.getByRole('img',{name:'원고 1페이지'}).evaluate(img=>img.complete&&img.naturalWidth)).toBe(690);
  await expect(dialog.getByRole('button',{name:'편집으로 돌아가기'})).toBeFocused();
  await page.keyboard.press('Delete');
  await expect(page.locator('.web-panel')).toHaveCount(1);
  await page.keyboard.press('Escape');
  await expect(dialog).toHaveCount(0);
  await expect(page.locator('.web-panel')).toHaveCount(1);
});
test('reader preview shows first page while later pages render and stops after close',async({page})=>{
  await page.setViewportSize({width:390,height:844});
  await page.goto(studio);
  await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByLabel('캔버스 높이').fill('6000');
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.evaluate(()=>{const original=HTMLCanvasElement.prototype.toBlob;window.previewBlobCalls=0;HTMLCanvasElement.prototype.toBlob=function(...args){window.previewBlobCalls++;if(window.previewBlobCalls===2){window.releasePreviewBlob=()=>original.apply(this,args);return}return original.apply(this,args)}});

  await page.getByRole('button',{name:'미리보기'}).click();
  const dialog=page.getByRole('dialog',{name:'미리보기'});
  await expect(dialog.getByRole('img',{name:'원고 1페이지'})).toBeVisible();
  await expect(dialog.getByRole('status')).toBeVisible();
  await expect.poll(()=>page.evaluate(()=>typeof window.releasePreviewBlob)).toBe('function');
  await dialog.getByRole('button',{name:'편집으로 돌아가기'}).click();
  await page.evaluate(()=>window.releasePreviewBlob());
  await expect(dialog).toHaveCount(0);
  await expect.poll(()=>page.evaluate(()=>window.previewBlobCalls)).toBe(2);
});
test('reader preview switches phone widths and keeps keyboard focus inside',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByRole('button',{name:'▣ 컷'}).click();
  const open=page.getByRole('button',{name:'미리보기'});
  await open.click();
  const dialog=page.getByRole('dialog',{name:'미리보기'});
  const scroll=dialog.getByLabel('원고 미리보기 스크롤');
  await expect(dialog.getByRole('img',{name:'원고 1페이지'})).toBeVisible();
  const size=dialog.getByLabel('독자 화면 너비');
  await size.selectOption('compact');
  await expect.poll(()=>scroll.evaluate(e=>Math.round(e.getBoundingClientRect().width))).toBe(360);
  await size.selectOption('large');
  await expect.poll(()=>scroll.evaluate(e=>Math.round(e.getBoundingClientRect().width))).toBe(430);
  await scroll.focus();
  await page.keyboard.press('Tab');
  await expect(dialog.getByRole('button',{name:'편집으로 돌아가기'})).toBeFocused();
  await page.keyboard.press('Shift+Tab');
  await expect(scroll).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(dialog).toHaveCount(0);
  await expect(open).toBeFocused();
});
for(const viewport of [{width:1280,height:800},{width:390,height:844}])test(`reader cut navigation follows the selected cut at ${viewport.width}px`,async({page})=>{
  await page.setViewportSize(viewport);
  await page.goto(studio);
  if(viewport.width<760)await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  if(viewport.width<760)await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  if(viewport.width<760)await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.getByLabel('위쪽',{exact:true}).fill('2500');
  if(viewport.width<760)await page.getByRole('button',{name:'캔버스',exact:true}).click();
  await page.getByRole('button',{name:'미리보기'}).click();
  const dialog=page.getByRole('dialog',{name:'미리보기'}),next=dialog.getByRole('button',{name:'다음 컷'}),previous=dialog.getByRole('button',{name:'이전 컷'}),scroll=dialog.getByLabel('원고 미리보기 스크롤');
  await expect(next).toBeEnabled();
  await expect(previous).toBeDisabled();
  await next.click();
  await expect(dialog.getByText('2 / 2 컷')).toBeVisible();
  await expect.poll(()=>scroll.evaluate(e=>e.scrollTop)).toBeGreaterThan(500);
  await previous.click();
  await expect(dialog.getByText('1 / 2 컷')).toBeVisible();
  await expect.poll(()=>scroll.evaluate(e=>e.scrollTop)).toBeLessThan(200);
});
test('reader navigation retains the chosen cut for shared rows and the page end',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  await page.getByLabel('캔버스 높이').fill('4000');
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByLabel('위쪽',{exact:true}).fill('100');
  await page.getByRole('button',{name:'▣ 컷'}).click();
  await page.getByLabel('위쪽',{exact:true}).fill('3900');
  await page.getByRole('button',{name:'미리보기'}).click();
  const dialog=page.getByRole('dialog',{name:'미리보기'}),next=dialog.getByRole('button',{name:'다음 컷'}),previous=dialog.getByRole('button',{name:'이전 컷'});
  await expect(next).toBeEnabled();
  await next.click();
  await expect(dialog.getByText('2 / 3 컷')).toBeVisible();
  await next.click();
  await expect(dialog.getByText('3 / 3 컷')).toBeVisible();
  await expect(next).toBeDisabled();
  await previous.click();
  await expect(dialog.getByText('2 / 3 컷')).toBeVisible();
  await previous.click();
  await expect(dialog.getByText('1 / 3 컷')).toBeVisible();
});
for(const viewport of [{width:1280,height:800},{width:390,height:844}])test(`reader jumps to the chosen cut in editor at ${viewport.width}px`,async({page})=>{
  await page.setViewportSize(viewport);
  await page.goto(studio);
  if(viewport.width<760)await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  if(viewport.width<760)await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'▣ 컷'}).click();
  if(viewport.width<760)await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.getByLabel('위쪽',{exact:true}).fill('2500');
  const targetId=await page.locator('.web-panel').last().getAttribute('data-element-id');
  if(viewport.width<760)await page.getByRole('button',{name:'캔버스',exact:true}).click();
  await page.getByRole('button',{name:'미리보기'}).click();
  const dialog=page.getByRole('dialog',{name:'미리보기'});
  await expect(dialog.getByRole('button',{name:'다음 컷'})).toBeEnabled();
  await dialog.getByRole('button',{name:'다음 컷'}).click();
  await dialog.getByRole('button',{name:'이 컷 편집'}).click();
  await expect(dialog).toHaveCount(0);
  await expect(page.locator('.web-panel.is-selected')).toHaveAttribute('data-element-id',targetId);
  await expect.poll(()=>page.locator('.web-canvas-scroll').evaluate(e=>e.scrollTop)).toBeGreaterThan(500);
  const rects=await page.locator('.web-panel.is-selected').evaluate(e=>{const r=e.getBoundingClientRect(),v=e.closest('.web-canvas-scroll').getBoundingClientRect();return {top:r.top,viewTop:v.top,viewBottom:v.bottom}});
  expect(rects.top).toBeGreaterThanOrEqual(rects.viewTop-5);
  expect(rects.top).toBeLessThan(rects.viewBottom);
});
for(const viewport of [{width:1280,height:800},{width:390,height:844}])test(`quality warning reveals its element on canvas at ${viewport.width}px`,async({page})=>{
  await page.setViewportSize(viewport);
  await page.goto(studio);
  if(viewport.width<760)await page.getByRole('button',{name:'도구',exact:true}).click();
  await page.getByRole('button',{name:'◯ 말풍선'}).click();
  if(viewport.width<760)await page.getByRole('button',{name:/레이어·속성/}).click();
  await page.getByLabel('위쪽',{exact:true}).fill('2500');
  const id=await page.locator('.web-bubble').getAttribute('data-element-id');
  await page.locator('.web-issues button').filter({hasText:'대사가 비어 있습니다'}).click();
  await expect(page.locator('.web-bubble.is-selected')).toHaveAttribute('data-element-id',id);
  await expect.poll(()=>page.locator('.web-canvas-scroll').evaluate(e=>e.scrollTop)).toBeGreaterThan(500);
  const rects=await page.locator('.web-bubble.is-selected').evaluate(e=>{const r=e.getBoundingClientRect(),v=e.closest('.web-canvas-scroll').getBoundingClientRect();return {top:r.top,viewTop:v.top,viewBottom:v.bottom}});
  expect(rects.top).toBeGreaterThanOrEqual(rects.viewTop-5);
  expect(rects.top).toBeLessThan(rects.viewBottom);
});
test('quality checks reveal warnings beyond the first thirty',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  const add=page.getByRole('button',{name:'◯ 말풍선'});
  for(let i=0;i<31;i++)await add.click();
  const warnings=page.locator('.web-issues button').filter({hasText:'대사가 비어 있습니다'});
  await expect(warnings).toHaveCount(30);
  await page.getByRole('button',{name:/경고 더 보기/}).click();
  await expect(warnings).toHaveCount(31);
  await expect(page.getByRole('button',{name:/경고 더 보기/})).toHaveCount(0);
  await warnings.last().click();
  await expect(page.locator('.web-bubble.is-selected')).toHaveAttribute('data-element-id',await page.locator('.web-bubble').last().getAttribute('data-element-id'));
});
test('quality checks show important errors before many advisory warnings',async({page})=>{
  await page.setViewportSize({width:1280,height:800});
  await page.goto(studio);
  const warnings=Array.from({length:31},(_,i)=>({id:`bubble_${i}`,type:'bubble',kind:'speech',text:'',x:40,y:50+i*100,w:300,h:80,z:i+1,fontSize:24}));
  const project={schemaVersion:4,title:'검수 순서',episode:'1',canvas:{width:690,height:6000,background:'#ffffff'},scenes:[{id:'scene_root',name:'장면',startY:0,collapsed:false}],elements:[...warnings,{id:'missing_font',type:'text',text:'글꼴 확인',fontFamily:'wtoon_font_missing',x:40,y:3500,w:300,h:100,z:50,fontSize:24}],assets:[],settings:{snap:false,guides:true,gridSize:10,smartSnapDistance:8}};
  await page.locator('input[type=file][accept=".wtoon,.json"]').setInputFiles({name:'quality.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(project))});
  const first=page.locator('.web-issues button').first();
  await expect(first).toContainText('사용 중인 가져온 글꼴');
  await expect(first).toContainText('확인 필요');
  await expect(page.locator('.web-issue-summary')).toContainText('확인 필요 1');
  await first.click();
  await expect(page.locator('.web-text.is-selected')).toHaveAttribute('data-element-id','missing_font');
});
