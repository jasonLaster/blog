// Delay all models, issue overlapping material changes, and compare with
// a clean navigation to the same view. No site code exposed for testing.
const {launch,checks,baseUrl}=require('./browser.cjs');
const assert=require('node:assert/strict');
const path=require('node:path');
const key=process.argv[2]||'desktop',mobile=key==='mobile';
const engine=process.env.TEST_BROWSER||'chromium';
const file=n=>path.join(checks,key+'-'+engine+'-'+n+'.png');
(async()=>{
 const srcs=[];
 let release;
 const hold=new Promise(r=>release=r);
 const {page,browser,errors}=await launch({engine,width:mobile?390:1360,height:mobile?844:840,touch:mobile,mobile,
    handler:async(route,url)=>{
      if(!url.pathname.startsWith('/model/'))return false;
      srcs.push(url.pathname);
      await hold;
      if(url.pathname.includes('gray-')||url.pathname.includes('lahjargold-evening'))await new Promise(r=>setTimeout(r,220));
      return false;
    }
 });
 try{
   page.setDefaultTimeout(90000);
   const active=async type=>{
     await page.waitForSelector('#stage[data-ready='+type+'][aria-busy=false]');
     await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
     assert.equal(await page.locator('#problem').isVisible(),false);
     assert.equal(await page.locator('#save').isEnabled(),true);
   };
   const shot=async n=>page.locator('#surface').screenshot({path:file(n),style:'#waiting,#hint,#toolbar,#renderAction,#pair,#modes{visibility:hidden!important}'});
   const signal=step=>{if(process.env.DIAGNOSE)console.log(step,srcs.length)};
   signal('Navigating');
   await page.goto(baseUrl,{waitUntil:'domcontentloaded'});
   signal('DOM ready');
   await page.waitForSelector('#frameRight[data-cover]');
   signal('Cover visible');
   await page.waitForSelector('#waiting');
   signal('Spinner visible');
   // WebKit's document.fonts.ready waits for the page load event. The
   // fixture is holding image requests until we photograph the first paint.
   // Capture that paint as-is. Check the font after releasing the requests.
   const saved=process.env.PW_TEST_SCREENSHOT_NO_FONTS_READY;
   if(engine==='webkit')process.env.PW_TEST_SCREENSHOT_NO_FONTS_READY='1';
   try{await shot('cover')}
   finally{
     if(saved===undefined)delete process.env.PW_TEST_SCREENSHOT_NO_FONTS_READY;
     else process.env.PW_TEST_SCREENSHOT_NO_FONTS_READY=saved;
   }
   signal('Cover captured');
   release();await active('live');
   assert(await page.evaluate(async()=>{
      await document.fonts.ready;return document.fonts.check('14px Geist');
   }));
   await shot('ready');
   assert.equal(await page.locator('#frames').isVisible(),false);
   console.log('First frame handoff',srcs.length,'requests');
   const start=Date.now(),firstLoad=srcs.length;
   const state=()=>page.evaluate(()=>({
     hash:location.hash,
     mode:document.getElementById('stage').dataset.ready,
     busy:document.getElementById('stage').getAttribute('aria-busy'),
     status:document.getElementById('problem').innerText,
     right:document.querySelector('#rugs [aria-pressed=true]')?.dataset.rug,
     left:document.getElementById('leftLabel').innerText,
     light:document.querySelector('#lights [aria-pressed=true]')?.dataset.light
   }));
   await page.evaluate((rugs)=>{
     const tap=selector=>document.querySelector(selector).click();
     tap('#compare');
     for (const light of ['overcast','sunny','evening']){
       tap('#lights [data-light='+light+']');
       for(const rug of rugs)tap('#rugs [data-rug='+rug+']');
     }
     tap('#lights [data-light=sunny]');tap('#rugs [data-rug=gray]');
   },['gray','current','charcoal','navy','tan','lahjarred','lahjarnavy','lahjargold','aevry','molly','waville']);
   console.log('After rapid input',Date.now()-start,srcs.length,await state());
   try{
     await active('live');
     console.log('After loading',Date.now()-start,srcs.length,await state());
     await page.waitForFunction(()=>location.hash.includes('light=sunny')&&location.hash.includes('rug=gray'));
   }catch(err){
     console.log('After failure',Date.now()-start,srcs.length,await state());
     throw err;
   }
   await page.waitForTimeout(550);
   assert(srcs.length-firstLoad<=5,'Only the visible pair of materials and room should load for a burst within one frame');
   await shot('rapid');
   const hash=page.url().split('#')[1];
   assert(hash.includes('compare=1'));
   console.log('Rapid switching',hash);
   assert(await page.locator('#rightLabel').innerText().then(s=>s.includes('Gray')));
   if(await page.locator('#handoff').isVisible()){
      await page.locator('#handoff').click();
      assert.equal(await page.locator('#transferLink').getAttribute('href'),'diningrugstudio://view?'+hash);
      assert.equal(await page.locator('#nextAction').textContent(),'Render both rugs');
      await page.locator('#transferGallery').click();await active('gallery');
      await page.waitForFunction(()=>location.hash.includes('mode=gallery'));
      await page.locator('[data-mode=live]').click();await active('live');
      await page.waitForFunction(()=>!location.hash.includes('mode=gallery'));
   }
   await page.reload();await active('live');
   await shot('reload');
   const difference=(first,second)=>page.evaluate(async ([a,b])=>{
     const imgs=await Promise.all([a,b].map(async s=>{let img=new Image();img.src='data:image/png;base64,'+s;await img.decode();return img}));
     const canvas=document.createElement('canvas');canvas.width=imgs[0].width;canvas.height=imgs[0].height;
     const ctx=canvas.getContext('2d',{willReadFrequently:true});
     const [u,v]=imgs.map(img=>{ctx.drawImage(img,0,0);return ctx.getImageData(0,0,canvas.width,canvas.height).data});
     let d=0; for(let i=0;i<u.length;i++)d+=Math.abs(u[i]-v[i]);
     return d*4/(3*u.length);
   },[first,second].map(s=>require('node:fs').readFileSync(file(s)).toString('base64')));
   const diff=await difference('rapid','reload');
   assert(diff<.4,'Unexpected redraw after reload, average channel difference '+diff);
   // Deliberately let the browser start, cancel and re-request a delayed
   // texture. A completed old request must not replace the new material.
   const before=srcs.length;
   await page.evaluate(async()=>{
     const tap=sel=>document.querySelector(sel).click();
     const frame=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
     for(const [light,rug] of [
       ['evening','lahjargold'],['overcast','lahjarred'],['sunny','lahjarnavy'],
       ['evening','molly'],['overcast','waville'],['evening','lahjargold']
     ]){
       tap('#lights [data-light='+light+']');tap('#rugs [data-rug='+rug+']');
       await frame();
     }
   });
   await active('live');
   await page.waitForFunction(()=>location.hash.includes('light=evening')&&location.hash.includes('rug=lahjargold'));
   assert(srcs.slice(before).some(path=>path.includes('lahjarred-overcast')));
   assert(srcs.slice(before).some(path=>path.includes('lahjargold-evening')));
   assert((await state()).left.includes('Aevry'));
   await page.waitForTimeout(550);await shot('overlap');
   await page.reload();await active('live');await shot('overlap-fresh');
   const overlap=await difference('overlap','overlap-fresh');
   assert(overlap<.4,'Stale or incorrect material after repeated requests, average channel difference '+overlap);
   console.log('Overlapping transfers vs clean load mean RGB error',overlap);
   const glError=await page.evaluate(()=>document.querySelector('#model').getContext('webgl2').getError());
   assert.equal(glError,0);
   assert.deepEqual(errors,[]);
   console.log(key,engine,'passed, rapid vs fresh load mean RGB error',diff);
 }finally{release();await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
