// Keep a real clipboard untouched. Check both permission outcomes, immediate
// copying before the URL debounce, and restoration in a clean page.
const {baseUrl,launch,checks}=require('./browser.cjs');
const path=require('node:path'),assert=require('node:assert/strict');
const engine=process.env.TEST_BROWSER||'chromium',partial=!!process.env.PARTIAL;
async function run(mobile){
  const w=mobile?390:1320,h=mobile?844:822;
  const {browser,page,errors}=await launch({width:w,height:h,engine,mobile,touch:mobile});
  page.setDefaultTimeout(60000);
  const click=s=>mobile?page.locator(s).tap():page.locator(s).click();
  const ready=async mode=>{await page.waitForSelector('#stage[aria-busy=false][data-ready='+mode+']');assert(!await page.locator('#problem').isVisible())};
  const layouts=async comparing=>{
    const cases=mobile?[[320,670],[350,748],[360,812],[371,790],[375,800],[390,844],[401,870],[428,926]]:
        [[705,370],[815,468],[821,696],[865,706],[900,740],[990,768],[1024,750],[1280,800],[1440,900]];
    for(const [width,height] of cases){
      await page.setViewportSize({width,height});
      const bad=await page.evaluate(()=>{
        const header=document.querySelector('#mast'),top=header.getBoundingClientRect();
        const rects=[...header.querySelectorAll('.brand,button')].map(b=>[b.id||b.className,b.getBoundingClientRect()]).filter(([k,r])=>r.width>0);
        const issues=[];
        for(const [i,[key,r]] of rects.entries()){
          if(r.left<-.1||r.right>innerWidth+.1)issues.push([key,'outside',r.left,r.right]);
          for(const [k,other] of rects.slice(i+1)){
            if(r.right>other.left+.1&&other.right>r.left+.1&&r.bottom>other.top+.1&&other.bottom>r.top+.1)issues.push([key,k,'overlap']);
          }
        }
        if(header.scrollWidth>top.width+.5)issues.push(['overflow',header.scrollWidth-top.width]);
        return issues;
      });
      if(bad.length)console.log('Layout',width,height,comparing,bad);
      assert.deepEqual(bad,[]);
    }
    await page.setViewportSize({width:w,height:h});
  };
  try{
    await page.addInitScript(()=>{
      Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async value=>{
        if(window.refuse)throw Error('clipboard blocked');
        window.copied=value;
      }}});
    });
    await page.goto(baseUrl+'?ignore=example#rug=lahjargold&light=overcast&view=sidehall&az=-3.25&z=1.34&zoom=1.22');
    await ready('live');
    await click('#in');await click('#copyView');
    const href=await page.evaluate(()=>window.copied);
    assert.equal(href,'https://rug.jlast.io/#rug=lahjargold&light=overcast&view=sidehall&az=-3.25&z=1.34&zoom=1.4884');
    await page.screenshot({path:path.join(checks,'copied-'+engine+'-'+w+'.png')});
    await click('[data-mode=gallery]');await ready('gallery');await layouts(false);
    assert.equal(await page.locator('#camera span').innerText(),'Entry');
    assert((await page.locator('#frameRight').getAttribute('src')).endsWith('__toward_kitchen__overcast.jpg?room=3'));
    await click('[data-mode=live]');await ready('live');await click('#copyView');
    assert.equal(await page.evaluate(()=>window.copied),href,'3D detail pose changed after a gallery visit');
    await click('[data-mode=gallery]');await ready('gallery');
    await click('#camera');await click('#picker [data-view=windows]');await ready('gallery');
    await click('#compare');await ready('gallery');await layouts(true);
    await click('#in');await click('#in');await click('#in');
    await page.locator('#surface').focus();await page.keyboard.press('ArrowRight');
    await page.locator('#split').focus();await page.keyboard.press('ArrowRight');
    await page.evaluate(()=>{window.refuse=true});
    await click('#copyView');
    await page.locator('#linkDialog[open]').waitFor();
    const input=page.locator('#viewURL'),fallback=await input.inputValue();
    assert(fallback.startsWith('https://rug.jlast.io/#'));
    const params=new URL(fallback).hash.slice(1),query=new URLSearchParams(params);
    assert.equal(query.get('rug'),'lahjargold');assert.equal(query.get('view'),'windows');
    assert.equal(query.get('mode'),'gallery');assert.equal(query.get('left'),'current');assert.equal(query.get('compare'),'1');
    assert(+query.get('split')>.5);assert(+query.get('crop')>1.8);assert(+query.get('px')>0);
    assert(!query.has('ignore'));
    await page.screenshot({path:path.join(checks,'manual-copy-'+engine+'-'+w+'.png')});
    await page.keyboard.press('Escape');
    await page.goto(baseUrl+'#'+params);await page.reload();await ready('gallery');
    await click('#copyView');
    const restored=await page.evaluate(()=>window.copied);
    assert.equal(restored,fallback);
    if(!partial){
      await click('[data-mode=live]');await ready('live');
      await click('#copyView');
      const live=new URLSearchParams(new URL(await page.evaluate(()=>window.copied)).hash.slice(1));
      for(const name of ['left','rug','view','light','split','az','z','zoom'])assert.equal(live.get(name),query.get(name));
      for(const name of ['crop','mode','px','py'])assert(!live.has(name));
    }
    assert.deepEqual(errors,[]);
    console.log(engine,w,'link, fallback, reload and responsive controls passed');
  }finally{await browser.close()}
}
(async()=>{await run(true);await run(false)})().catch(e=>{console.error(e);process.exitCode=1});
