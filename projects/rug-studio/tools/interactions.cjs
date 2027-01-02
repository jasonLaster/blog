const {launch,checks,baseUrl,root}=require('./browser.cjs');
const assert=require('node:assert/strict');
const path=require('node:path'),fs=require('node:fs');
const key=process.argv[2]||'gallery',engine=process.env.TEST_BROWSER||'chromium';
const mobile=key.includes('phone');
const noGL=key.includes('fallback');
const gallery=key.includes('gallery')||noGL;
const brief=key.includes('first');
const available=key.includes('partial');
const all=key.split('-').includes('all');
const w=mobile?390:1376,h=mobile?844:825;
const catalog=JSON.parse(fs.readFileSync(path.join(root,'catalog.json')));
const screens=[];
const captures=new Set();
(async()=>{
 const opts={width:w,height:h,touch:mobile,mobile,engine,dpr:1};
 const {page,browser,errors}=await launch(opts);
 try{
  page.setDefaultTimeout(60000);
  if(noGL)await page.addInitScript(()=>{const original=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(name,...args){return name==='webgl2'?null:original.call(this,name,...args)}});
  const q=s=>page.locator(s);
  const capture=async label=>{
    const file=path.join(checks,key+'-'+engine+'-'+label+'.png');
    await page.screenshot({path:file});
    screens.push(file);
  };
  const click=async s=>mobile?await q(s).tap():await q(s).click();
  const ready=async (mode=gallery?'gallery':'live')=>{
    await page.waitForSelector('#stage[data-ready][aria-busy=false]');
    await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
    assert.equal(await q('#stage').getAttribute('data-ready'),mode,await q('#toast').textContent());
    assert.equal(await q('#problem').isVisible(),false);
    assert.equal(await q('#save').isEnabled(),true);
  };
  const change=async (s,mode)=>{await click(s);await ready(mode)};
  const rug=async r=>change('#rugs [data-rug='+r+']');
  const light=async l=>change('#lights [data-light='+l+']');
  const choose=async (b,title)=>{
    await click('#'+b);
    const item=q('#picker button').filter({hasText:title});
    if(mobile)await item.tap();else await item.click();
    assert(!await q('#picker').isVisible());
    await ready();
  };
  const img=async (side,expected)=>{
    const val=await q('#frame'+side).evaluate(e=>[e.naturalWidth,e.naturalHeight,e.getAttribute('src'),e.hidden,e.complete]);
    assert(val[0]>600&&val[1]>600,JSON.stringify(val));assert.equal(val[2],'images/'+expected+'.jpg?room=3');assert(!val[3]&&val[4]);
    captures.add(val[2]);
  };
  const download=async (label,suffix)=>{
    const promise=page.waitForEvent('download');
    await click('#save');
    const dl=await promise;
    const file=path.join(checks,key+'-'+engine+'-'+label+suffix);
    assert(dl.suggestedFilename().endsWith(suffix),dl.suggestedFilename());
    await dl.saveAs(file);assert(fs.statSync(file).size>2048);
    return file;
  };
  const drag=async (x,y,toX,toY,n=3)=>{
    if(mobile&&engine==='chromium'){
      const cdp=await page.context().newCDPSession(page);
      for(const [type,points] of [['touchStart',[{x,y}]],['touchMove',[{x:toX,y:toY}]],['touchEnd',[]]]){
        await cdp.send('Input.dispatchTouchEvent',{type,touchPoints:points});
      }
      await cdp.detach();
    }else{
      await page.mouse.move(x,y);await page.mouse.down();
      await page.mouse.move(toX,toY,{steps:n});await page.mouse.up();
    }
  };
  const state=async k=>{await page.waitForTimeout(260);return new URLSearchParams(new URL(page.url()).hash.slice(1)).get(k)};
  await page.goto(baseUrl+(gallery&&!noGL?'#mode=gallery':''));
  await ready();
  assert(!await q('#renderNow').isVisible());
  const mac=await page.evaluate(()=>/Mac/.test(navigator.platform)&&navigator.maxTouchPoints<=1);
  assert.equal(await q('#handoff').isVisible(),mac&&!gallery);
  if(mac&&!gallery){
    await click('#handoff');assert(await q('#transfer[open]').isVisible());
    assert.equal(await q('#transferLink').getAttribute('href'),'diningrugstudio://view?rug=navy&light=overcast&view=across_room');
    await capture('mac');await page.keyboard.press('Escape');
  }
  if(noGL)assert(await q('[data-mode=live]').isDisabled());
  await page.evaluate(()=>Promise.all([document.fonts.ready,document.getElementById('sample').decode()]));
  assert.equal(await q('#listing').getAttribute('href'),catalog.navy.url);
  assert.equal(await q('#price').innerText(),catalog.navy.price);
  await capture('start');
  await click('#help');assert(await q('#info[open]').isVisible());
  if(await q('#macNote').isVisible())assert((await q('#openMac').getAttribute('href')).startsWith('diningrugstudio://view?rug=navy'));
  await page.keyboard.press('Escape');assert(!await q('#info').isVisible());
  await click('#photo');await page.waitForSelector('#photos[open]');
  await click('#thumbnails button:nth-child(2)');
  await q('#largeProduct').evaluate(e=>e.decode());
  assert((await q('#largeProduct').getAttribute('src')).endsWith('-1.webp'));
  await page.keyboard.press('ArrowRight');
  await q('#largeProduct').evaluate(e=>e.decode());
  assert((await q('#largeProduct').getAttribute('src')).endsWith('-0.webp'));
  await capture('product');await click('#photos [data-close]');
  await page.evaluate(()=>scrollTo(0,0));
  if(brief){
    await click('#in');await ready();
    await click('#reset');await ready();
    await choose('camera','Windows');await capture('windows');
    await choose('camera','Overhead');await capture('plan');
    await choose('camera','Corner');
    await download('download','.png');
    console.log('Basic camera and export tests passed',key,engine,errors);
    assert.deepEqual(errors,[]);return;
  }
  if(gallery){
    const file=await download('exact','.jpg');
    assert(fs.readFileSync(file).equals(fs.readFileSync(path.join(root,'images/navy__across_room__overcast.jpg'))));
  }
  await change('#compare');
  await capture('compare');
  assert.match(await q('#leftLabel').textContent(),/Current/);
  if(available||gallery){
    await choose('rightLabel','Elfriede Navy');
  }else{await choose('rightLabel','Helton Tan');assert.match(await q('#rightLabel').textContent(),/Tan/)}
  await choose('camera','Entry');
  if(gallery){
    await img('Left','current__toward_kitchen__overcast');
    await img('Right','navy__toward_kitchen__overcast');
  }
  const area=await q('#stage').boundingBox();
  const screen=gallery?await q('#frameRight').boundingBox():area;
  const start=await q('#divider').boundingBox();
  const y=area.y+area.height*.52;
  await drag(start.x+1,y,screen.x+screen.width*.73,y);
  const frac=+await q('#split').inputValue();
  assert(Math.abs(frac-73)<1,'Split initial '+frac);
  await q('#split').focus();await page.keyboard.press('ArrowLeft');
  assert(Math.abs(+await q('#split').inputValue()-70)<1);
  await capture('dragged');
  await download('split','.png');
  await click('#in');await ready();
  const z=await state('zoom');
  if(!gallery)assert(+z>1);
  await click('#reset');await ready();
  await change('#expand');assert(await q('#quick').isVisible());
  await capture('expanded');
  const quick=available?'current':'gray';
  await change('#quickRugs [data-rug='+quick+']');
  assert.match((await q('#rightLabel').textContent()).toLowerCase(),new RegExp(quick));
  await page.keyboard.press('Escape');
  assert(!await q('#quick').isVisible());await ready();
  await change('#compare');
  assert(!await q('#pair').isVisible());
  await rug('current');
  assert(!await q('#listing').isVisible());
  await click('#photo');await ready();assert.equal(await q('#camera span').innerText(),'Overhead');
  await page.evaluate(()=>scrollTo(0,0));await capture('overhead');
  await change('#fit');
  assert.match(await q('#leftLabel').textContent(),/Current/);
  await change('#compare');
  await choose('camera','Corner');
  if(!gallery){
    const rect=await q('#surface').boundingBox();
    const x=rect.x+rect.width*.35,y=rect.y+rect.height*.5;
    await drag(x,y,x+rect.width*.11,y+16);
    const az=await state('az');
    assert(az!==null && Math.abs(Number(az)+149)>8,'orbit did not change');
    if(!mobile){
      await page.keyboard.down('Shift');await drag(x,y,x+45,y-8);
      await page.keyboard.up('Shift');assert(Math.abs(+await state('u'))>.02);
    }
    await capture('moved');await click('#reset');await ready();assert.equal(await state('az'),null);
    if(!available){await light('sunny');await capture('sunny');await light('evening');await capture('evening')}
  }
  if(!available){
    await rug('tan');await rug('current');await change('#fit');
    assert.match(await q('#rightLabel').textContent(),/Tan/);
    await choose('leftLabel','Charcoal');await light('sunny');
    assert.equal(await state('left'),'charcoal');
    await page.reload();await ready();
    assert.match(await q('#leftLabel').textContent(),/Charcoal/);assert.match(await q('#rightLabel').textContent(),/Tan/);
    await capture('reloaded');await change('#compare');
  }
  if(all){
    for(const [view,label] of [['across_room','Corner'],['windows','Windows'],['toward_entry','Kitchen'],['toward_kitchen','Entry'],['plan','Overhead'],
        ['table','Table & chairs'],['piano','Piano'],['credenza','Credenza'],['lounge','Lounge'],['sidehall','Side hall']]){
      if(gallery&&Object.hasOwn(require('./details.json'),view))continue;
      await choose('camera',label);
      for(const l of ['overcast','sunny','evening']){
        await light(l);
        assert.equal(Object.keys(catalog).length,11);
        for(const r of Object.keys(catalog)){
          await rug(r);
          if(gallery)await img('Right',r+'__'+view+'__'+l);
          else{
            const frame=await page.evaluate(()=>{
              const canvas=document.getElementById('model'),gl=canvas.getContext('webgl2');
              return {camera:document.querySelector('#camera span').textContent,
                light:document.querySelector('#lights [aria-pressed=true]').dataset.light,
                drawn:canvas.width>0&&canvas.height>0&&!canvas.hidden&&!gl.isContextLost(),
                error:gl.getError()};
            });
            assert.deepEqual(frame,{camera:view==='table'?'Table':label,light:l,drawn:true,error:0});
            captures.add([r,view,l].join('/'));
          }
          const size=r==='molly'?'6′7″ × 9′2″':r==='current'?'5′ × 8′':'7′6″ × 9′6″';
          assert.equal(await q('#dim span').innerText(),size,r);
          assert.equal(await q('#rugs button[aria-pressed=true]').getAttribute('data-rug'),r);
          if(r!=='current'){
            assert.equal(await q('#listing').getAttribute('href'),catalog[r].url);
            assert.equal(await q('#price').innerText(),catalog[r].price);
            if(l==='overcast'&&view==='across_room'){
              await click('#photo');
              assert.equal(await q('#thumbnails button').count(),3);
              for(const thumb of await q('#thumbnails button').all()){
                await thumb.click();
                const src=await q('#largeProduct').evaluate(async img=>{await img.decode();return img.src});
                assert(src.includes('/products/'+r+'-'));
              }
              await page.keyboard.press('Escape');
            }
          }
        }
      }
    }
    assert.equal(captures.size,gallery?165:330);
    await change('#compare');
    await choose('leftLabel','Lahjar Gold');
    await choose('rightLabel','Lahjar Navy');
    assert.equal(await state('left'),'lahjargold');
    assert.equal(await state('rug'),'lahjarnavy');
    await choose('camera','Windows');await light('overcast');
    await capture('lahjar');
    await choose('leftLabel','Molly Brick / Bark');await choose('rightLabel','Waville Terra');
    assert.equal(await q('#leftLabel small').textContent(),'6′7″ × 9′2″');
    assert.equal(await q('#rightLabel small').textContent(),'7′6″ × 9′6″');
    await choose('camera','Overhead');await capture('fringed');
    await download('fringed-pair','.png');
    await change('#compare');
  }
  if(!noGL&&!available){
    const mode=gallery?'live':'gallery';
    await change('[data-mode='+mode+']',mode);await capture('mode-changed');
    await change('[data-mode='+(gallery?'gallery':'live')+']');
  }
  assert.deepEqual(errors,[]);
  const matrix=all?' and '+captures.size+(gallery?' verified full Cycles frames':' verified 3D combinations'):'';
  console.log(key,engine,'passed with',screens.length,'screenshots'+matrix);
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
