// Exercise the two-column camera selector and the detail cameras in the public UI.
const {baseUrl,launch,checks}=require('./browser.cjs');
const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
const engine=process.env.TEST_BROWSER||'chromium';
const detail=require('./details.json');
const partial=Boolean(process.env.PARTIAL);
const rug=partial?'navy':'lahjargold';
const prefix=process.env.ROLLING?'update/':'';
async function run(width,height,mobile){
  const {browser,page,errors}=await launch({width,height,mobile,touch:mobile,engine});
  const q=s=>page.locator(s);
  const shot=tag=>page.screenshot({path:path.join(checks,'detail-'+engine+'-'+width+'-'+tag+'.png')});
  const click=async s=>mobile?await q(s).tap():await q(s).click();
  const wait=async mode=>{
    await page.waitForSelector('#stage[aria-busy=false][data-ready='+mode+']');
    await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
    assert(!await q('#problem').isVisible());
  };
  const requests=[];
  page.on('request',r=>requests.push(new URL(r.url()).pathname));
  try{
    page.setDefaultTimeout(65000);
    await page.goto(baseUrl+'#rug='+rug+'&light=overcast&view=sidehall');
    await wait('live');
    assert.equal(await q('#camera span').innerText(),'Side hall');
    await shot('initial');
    const from=requests.length;
    await click('#camera');await page.waitForSelector('#picker [data-view=sidehall]:focus');
    await page.waitForFunction(()=>performance.getEntriesByType('resource').some(e=>e.name.includes('thumbs/')));
    assert.equal(await q('#picker button').count(),10);
    assert.equal(await q('#picker [aria-pressed=true]').getAttribute('data-view'),'sidehall');
    const report=await page.evaluate(()=>{
      const list=document.querySelector('#picker'),stage=document.querySelector('#stage').getBoundingClientRect(),box=list.getBoundingClientRect();
      return {slack:Math.min(box.x-stage.x,stage.right-box.right,box.y-stage.y,stage.bottom-box.bottom),
        overflow:list.scrollWidth-list.clientWidth,
        text:[...list.querySelectorAll('button')].filter(b=>b.scrollWidth>b.clientWidth+1).map(b=>b.textContent),
        thumb:getComputedStyle(list.querySelector('.viewThumb')).backgroundImage};
    });
    await shot('menu');
    console.log('Menu',width,report);
    assert(report.slack>=0&&report.overflow<=1&&!report.text.length);
    assert(report.thumb.includes('/thumbs/'+rug+'-overcast.webp?room=3'));
    await page.keyboard.press('ArrowLeft');
    assert.equal(await q('#picker button:focus').getAttribute('data-view'),'plan');
    await page.keyboard.press('ArrowUp');
    assert.equal(await q('#picker button:focus').getAttribute('data-view'),'toward_entry');
    await page.keyboard.press('ArrowRight');
    assert.equal(await q('#picker button:focus').getAttribute('data-view'),'lounge');
    assert.equal(requests.slice(from).filter(p=>p.startsWith('/images/')).length,0,'opening the menu downloaded full renders');
    if(width<=345||height<445)return;
    await page.keyboard.press('Escape');
    for(const [key,cfg] of Object.entries(detail)){
      await click('#camera');await click('#picker [data-view='+key+']');
      await wait('live');
      assert.equal(await q('#camera span').innerText(),cfg.label);
      await page.waitForFunction(k=>new URLSearchParams(location.hash.slice(1)).get('view')===k,key);
      await shot(key);
      await click('[data-mode=gallery]');await wait('gallery');
      const gallery=await q('#frameRight').evaluate(el=>[el.getAttribute('src'),el.naturalWidth,el.naturalHeight]);
      const room=key==='lounge'?'windows':'toward_kitchen';
      assert.equal(gallery[0],prefix+'images/'+rug+'__'+room+'__overcast.jpg?room=3');
      assert.deepEqual(gallery.slice(1),room==='windows'?[1600,1200]:[1200,1600]);
      await click('#camera');
      assert.equal(await q('#picker [data-view]').count(),5);
      await page.keyboard.press('ArrowRight');
      assert.equal(await q('#picker [data-view]:focus').getAttribute('data-view'),room);
      await page.keyboard.press('Escape');
      await click('[data-mode=live]');await wait('live');
      assert.equal(await q('#camera span').innerText(),cfg.label);
    }
    await click('#in');
    const box=await q('#surface').boundingBox(),x=box.x+box.width*.29,y=box.y+box.height*.5;
    await page.mouse.move(x,y);await page.mouse.down();await page.mouse.move(x+box.width*.11,y-10,{steps:2});await page.mouse.up();
    await page.waitForFunction(()=>location.hash.includes('az=')&&location.hash.includes('zoom='));
    const saved=new URL(page.url()).hash;
    const state=new URLSearchParams(saved.slice(1));
    assert.equal(state.get('view'),'sidehall');assert(+state.get('az')>0&&+state.get('az')<=detail.sidehall.arc[1]);
    await page.reload();await wait('live');
    await page.waitForTimeout(300);assert.equal(new URL(page.url()).hash,saved);
    await click('#reset');await page.waitForFunction(()=>!location.hash.includes('az=')&&!location.hash.includes('zoom='));
    if(!partial){
      await click('#compare');await wait('live');await click('#lights [data-light=sunny]');await wait('live');
      await click('#camera');await click('#picker [data-view=piano]');await wait('live');
      await shot('compare');
      await click('[data-mode=gallery]');await wait('gallery');
      for(const side of ['Left','Right'])assert((await q('#frame'+side).getAttribute('src')).includes('__toward_kitchen__sunny.jpg'));
      for(const k of ['across_room','toward_kitchen','windows','toward_entry','plan']){
        await click('#camera');await click('#picker [data-view='+k+']');await wait('gallery');
        const src=await q('#frameRight').getAttribute('src');
        assert(src.endsWith('__'+k+'__sunny.jpg?room=3'),src);
      }
      await click('[data-mode=live]');await wait('live');
      assert.equal(await q('#camera span').innerText(),'Overhead');
    }
    assert.deepEqual(errors,[]);
    console.log('Passed detail views',width,height,engine);
  } finally {await browser.close()}
}
(async()=>{
 const sizes=process.argv.length>2?process.argv.slice(2):['1360x864','390x844','320x640','844x390'];
 for(const s of sizes){const [w,h]=s.split('x').map(Number);await run(w,h,w<900)}
})().catch(e=>{console.error(e);process.exitCode=1});
