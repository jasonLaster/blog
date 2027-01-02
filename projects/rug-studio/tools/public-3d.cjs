// Unauthenticated production smoke checks for all requested rugs in a light.
const {launch}=require('./browser.cjs'),assert=require('node:assert/strict');
const url='https://rug.jlast.io/';
const lights=process.argv.slice(2);
const engine=process.env.TEST_BROWSER||'chromium';
(async()=>{
 const phone=!!process.env.MOBILE;
 const {browser,page,errors}=await launch({width:phone?390:960,height:phone?844:725,mobile:phone,touch:phone,engine,local:true});
 const bad=[];
 page.on('response',r=>{if(r.status()>=400)bad.push(r.url())});
 const q=s=>page.locator(s);
 const ready=async ()=>{
    await page.waitForSelector('#stage[aria-busy=false][data-ready=live][data-furniture=updated]',{timeout:60000});
    assert.equal(await q('#problem').isVisible(),false);
    assert(!await q('#frames').isVisible());
    assert(await q('#model').isVisible());
    assert.equal(await q('#model').evaluate(c=>c.getContext('webgl2').getError()),0);
 };
 try{
   await page.goto(url+'#rug=current&light='+lights[0]+'&view=toward_kitchen');
   await ready();
   assert(await q('meta[name=robots]').getAttribute('content').then(s=>s.includes('noindex')));
   const catalog=await page.evaluate(()=>fetch('catalog.json').then(r=>r.json()));
   assert.equal(Object.keys(catalog).length,11);
   for(const light of lights){
     await q('#lights [data-light='+light+']').click();await ready();
     for(const [key,rug] of Object.entries(catalog)){
       await q('#rugs [data-rug='+key+']').click();await ready();
       const actual=await q('#rugs [aria-pressed=true]').getAttribute('data-rug');
       assert.equal(actual,key);
       if(rug.url)assert.equal(await q('#listing').getAttribute('href'),rug.url);
       if(key.startsWith('lahjar'))assert.equal(await q('#dim span').innerText(),'7′6″ × 9′6″');
       assert.equal(await q('#lights [aria-pressed=true]').getAttribute('data-light'),light);
       console.log(engine,light,key,'OK');
     }
   }
   await q('#camera').click();assert.equal(await q('#picker [data-view]').count(),10);
   await q('#picker [data-view=sidehall]').click();await ready();
   assert.equal(await q('#camera span').innerText(),'Side hall');
   assert.deepEqual(errors,[]);assert.deepEqual(bad,[]);
   console.log('PASS anonymous public 3D',lights.join(', '));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
