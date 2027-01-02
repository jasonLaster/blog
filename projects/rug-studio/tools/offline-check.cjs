const {launch,checks,root}=require('./browser.cjs');
const path=require('node:path'),fs=require('node:fs');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const file=path.resolve(process.argv[2]||'cache/Rug Studio Offline.html');
const engine=process.env.TEST_BROWSER||'chromium';
(async()=>{
 const {browser,page,errors}=await launch({width:1250,height:820,local:true,engine});
 let external=[];
 page.on('request',r=>{if(r.url().startsWith('http'))external.push(r.url())});
 // WebKit's offline emulation also rejects a local file:// navigation,
 // even for an empty HTML document. Block outbound requests individually.
 await page.context().route(/^https?:/i,r=>r.abort('internetdisconnected'));
 if(engine!=='webkit')await page.context().setOffline(true);
 page.setDefaultTimeout(85000);
 const click=selector=>page.locator(selector).click();
 const ready=async mode=>{
   await page.waitForSelector('#stage[data-ready='+mode+'][aria-busy=false]');
   assert(!await page.locator('#problem').isVisible());
 };
 try{
   await page.goto(pathToFileURL(file).href);
   await ready('live');
   assert(await page.locator('#renderNow').isHidden());
   const mac=await page.evaluate(()=>/Mac/.test(navigator.platform)&&navigator.maxTouchPoints<=1);
   assert.equal(await page.locator('#handoff').isVisible(),mac);
   assert((await page.locator('#listing').getAttribute('href')).includes('wayfair.com'));
   await click('#compare');await ready('live');
   await page.screenshot({path:path.join(checks,'portable-'+engine+'.png')});
   const matrix=process.env.PARTIAL?['navy','current']:['current','tan','gray','navy','charcoal','aevry','molly','waville','lahjarred','lahjarnavy','lahjargold'];
   for(const rug of matrix){
      await click('#rugs [data-rug='+rug+']');await ready('live');
      if(!process.env.PARTIAL){
        for(const light of ['sunny','evening','overcast']){
          await click('#lights [data-light='+light+']');await ready('live');
        }
      }
   }
   await click('[data-mode=gallery]');await ready('gallery');
   await click('#lights [data-light=evening]');await ready('gallery');
   await click('#camera');await page.locator('#picker button').filter({hasText:'Overhead'}).click();await ready('gallery');
   const save=page.waitForEvent('download');await click('#save');const dl=await save;
   await dl.saveAs(path.join(checks,'portable-split-'+engine+'.png'));
   await click('#compare');await ready('gallery');
   const saveJpg=page.waitForEvent('download');await click('#save');const jpg=await saveJpg;
   const output=path.join(checks,'portable-exact-'+engine+'.jpg');
   await jpg.saveAs(output);
   const expected=path.join(root,'images/'+matrix.at(-1)+'__plan__evening.jpg');
   assert(fs.readFileSync(output).equals(fs.readFileSync(expected)));
   if(!process.env.PARTIAL){
     const main={across_room:[1600,1200],windows:[1600,1200],toward_kitchen:[1200,1600],toward_entry:[1200,1600],plan:[1200,1400]};
     for(const [key,dims] of Object.entries(main)){
       await click('#camera');await click('#picker [data-view='+key+']');await ready('gallery');
       assert.deepEqual(await page.locator('#frameRight').evaluate(el=>[el.naturalWidth,el.naturalHeight]),dims);
     }
     await click('[data-mode=live]');await ready('live');
     for(const [key,detail] of Object.entries(require('./details.json'))){
       await click('#camera');await click('#picker [data-view='+key+']');await ready('live');
       assert.equal(await page.locator('#camera span').innerText(),detail.label);
     }
     assert.equal(await page.locator('#camera span').innerText(),'Side hall');
   }
   assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
   console.log(engine,'offline pass',matrix.length,'rugs tested and JPEG download byte-identical. No network requests.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
