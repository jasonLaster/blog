// Check the active, anonymous hostname via its actual gallery controls.
const {launch}=require('./browser.cjs');
const assert=require('node:assert/strict');
const dims={across_room:[1600,1200],windows:[1600,1200],toward_entry:[1200,1600],toward_kitchen:[1200,1600],plan:[1200,1400]};
const lights=process.argv.slice(2);
const mobile=!!process.env.MOBILE;
(async()=>{
 const {page,browser,errors}=await launch({local:true,width:mobile?390:1040,height:mobile?844:755,mobile,touch:mobile});
 const q=s=>page.locator(s),click=async s=>mobile?q(s).tap():q(s).click();
 const visited=new Set();
 page.on('response',r=>{if(r.status()>=400)errors.push(r.url())});
 try{
   await page.goto('https://rug.jlast.io/#rug=current&view=toward_kitchen&light='+lights[0]+'&mode=gallery');
   const ready=()=>page.waitForSelector('#stage[data-ready=gallery][data-furniture=updated][aria-busy=false]',{timeout:30000});
   await ready();
   const choices=await page.locator('#rugs [data-rug]').evaluateAll(buttons=>buttons.map(b=>b.dataset.rug));
   assert.equal(new Set(choices).size,11);
   for(const light of lights){
     await click('#lights [data-light='+light+']');await ready();
     for(const [view,size] of Object.entries(dims)){
       await click('#camera');
       assert.equal(await q('#picker [data-view]').count(),5);
       await click('#picker [data-view='+view+']');await ready();
       for(const rug of choices){
         const key=rug+'__'+view+'__'+light;
         await click('#rugs [data-rug='+rug+']');await ready();
         const [src,w,h,done]=await q('#frameRight').evaluate(el=>[el.getAttribute('src'),el.naturalWidth,el.naturalHeight,el.complete]);
         assert(done&&src.endsWith('images/'+key+'.jpg?room=3'),[key,src]);
         assert.equal(src.startsWith('update/'),await page.evaluate(()=>!!window.roomRelease));
         assert.deepEqual([w,h],size);visited.add(key);
       }
       console.log(light,view,choices.length,'full-resolution gallery images verified');
     }
   }
   assert.equal(visited.size,55*lights.length);
   assert.deepEqual(errors,[]);
   console.log('PASS',visited.size,'public gallery selections');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
