const {chromium} = require('playwright');
const {images}=require('./studio.cjs');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
(async()=>{
 const browser=await chromium.launch();
 try{
 const page=await browser.newPage();
 const errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 page.on('request',r=>{if(!r.url().startsWith('file:')&&!r.url().startsWith('data:'))errors.push('Unexpected external request')});
 await page.goto(pathToFileURL(path.join(__dirname,'Maple-Studio.html')).href);
 const sources=await page.evaluate(()=>Array.from(document.images,i=>i.src));
 assert.equal(sources.length,24);
 images.forEach(({file},i)=>assert.ok(sources[i]==='data:image/jpeg;base64,'+fs.readFileSync(file,'base64'),file));
 for(const [width,height] of [[390,844],[1280,960],[320,568]]){
  await page.setViewportSize({width,height});
  await page.locator('#detail').click();
  assert.equal(await page.locator('figure.detail img:visible').count(),1);
  const result=await page.evaluate(async()=>{
   const report=[];
   for(const button of document.querySelectorAll('button'))if(button.scrollWidth>button.clientWidth+1)throw Error(button.textContent+' overflow');
   if(document.documentElement.scrollWidth>innerWidth)throw Error('Page overflow');
   const blocks=['Finish','Camera','Lighting'].map(k=>document.querySelector('.'+k));
   const pick=(g,i)=>blocks[g].children[i].click();
   for(let t of [2,0,1]){
    pick(2,t);
    for(let v of [1,0]){
     pick(1,v);
     for(let f of [3,1,0,2]){
      pick(0,f);
      const selected=blocks.map(b=>[...b.children].indexOf(b.querySelector('[aria-pressed=true]')));
      const shown=document.querySelectorAll('img:not([hidden])');
      const img=shown[0], link=document.getElementById('save');
      if(shown.length!==1||img.dataset.key!==[f,v,t].join('-')||selected.join()!==[f,v,t].join())throw Error('Selection mismatch');
      if(img.naturalWidth!==1760||img.naturalHeight!==1320)throw Error('Dimensions');
      if(img.src!==link.href||link.download!==img.dataset.file)throw Error('Save mismatch');
      const rect=img.getBoundingClientRect(),box=document.querySelector('figure').getBoundingClientRect();
      if(rect.width<box.width*2 || rect.left>box.left || rect.right<box.right ||rect.top>box.top ||rect.bottom<box.bottom) throw Error('Detail coverage');
      if(Number(document.querySelector('figure').dataset.view)!==v)throw Error('Detail framing');
      report.push(img.alt);
     }
    }
   }
   return new Set(report).size
  });
  assert.equal(result,24);
  await page.keyboard.press('Escape');
  assert.equal(await page.locator('#detail').getAttribute('aria-pressed'),'false');
  console.log(width,'px •',result,'combinations passed');
 }
 await page.locator('.Finish button').last().focus();
 await page.keyboard.press('ArrowRight');
 assert.equal(await page.locator('img:not([hidden])').getAttribute('data-key'),'0-0-1');
 const [download]=await Promise.all([page.waitForEvent('download'),page.locator('#save').click()]);
 assert.equal(download.suggestedFilename(),'Maple-Window-Sunny.jpg');
 assert.ok(fs.readFileSync(await download.path()).equals(fs.readFileSync('room/finishes/0-sunny.jpg')));
 assert.deepEqual(errors,[]);
 console.log('Keyboard, offline images and full-resolution download OK');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
