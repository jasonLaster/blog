// Validate the dimensions against the Blender plan and the Wayfair size variants.
const {baseUrl,launch,checks}=require('./browser.cjs');
const assert=require('node:assert/strict'),path=require('node:path');
const engine=process.env.TEST_BROWSER||'chromium';
const options={
  current:['5′ × 8′','11″','12″'],
  molly:['6′7″ × 9′2″','20½″','19″'],
  standard:['7′6″ × 9′6″','26″','21″']
};
const test=async(mobile)=>{
  const {page,browser,errors}=await launch({width:mobile?375:1360,height:mobile?812:816,touch:mobile,mobile,engine});
  const q=selector=>page.locator(selector);
  const click=async selector=>mobile?q(selector).tap():q(selector).click();
  const ready=()=>page.waitForSelector('#stage[data-ready=gallery][aria-busy=false]');
  try{
    page.setDefaultTimeout(25000);
    const pairs=[['current','lahjarred'],['lahjarnavy','molly'],['molly','current']];
    if(!process.env.PARTIAL)pairs.push(['molly','waville'],['aevry','lahjargold'],['current','charcoal']);
    let i=0;
    for(const [left,right] of pairs){
      const hash='#mode=gallery&rug='+right+'&light=overcast&view=windows'+(i?'&left='+left+'&compare=1':'');
      await page.goto(baseUrl+hash);await ready();
      await page.waitForFunction(key=>document.querySelector('#rugs [aria-pressed=true]')?.dataset.rug===key,right);
      await click('#checkFit');await q('#fitDialog[open]').waitFor();
      assert.deepEqual(await q('#fitPlans figure').evaluateAll(list=>list.map(el=>el.dataset.key)),[left,right]);
      for(const key of [left,right]){
        const el=q('#fitPlans [data-key='+key+']');
        const values=await el.locator('small,.sideMeasure,.endMeasure').allTextContents();
        assert.deepEqual(values,options[key]||options.standard,key);
        const img=await el.locator('img').evaluate(async img=>{await img.decode();return [img.naturalWidth,img.naturalHeight,img.src]});
        assert.deepEqual(img.slice(0,2),[1200,1400]);assert(img[2].endsWith(key+'__plan__overcast.jpg?room=3'));
        assert(await el.locator('.footprint').evaluate(el=>{
          const b=el.getBoundingClientRect();
          return [...el.querySelectorAll('span')].every(node=>{
            const r=node.getBoundingClientRect();
            return r.x>=b.x && r.right<=b.right && r.top>=b.top && r.bottom<=b.bottom;
          });
        }));
      }
      assert.equal(await q('#fringeNote').isVisible(),[left,right].some(k=>['molly','waville'].includes(k)));
      assert(await q('#fitDialog').evaluate(d=>d.scrollWidth<=d.clientWidth));
      await page.screenshot({path:path.join(checks,'fit-'+engine+'-'+(mobile?'phone':'desktop')+'-'+left+'-'+right+'.png')});
      await click('#overheadPair');await ready();
      await page.waitForFunction(()=>location.hash.includes('view=plan')&&location.hash.includes('compare=1'));
      for(const [id,key] of [['Left',left],['Right',right]])assert((await q('#frame'+id).getAttribute('src')).endsWith(key+'__plan__overcast.jpg?room=3'));
      i++;
    }
    assert.deepEqual(errors,[]);
    console.log(engine,mobile?'phone':'desktop',pairs.length,'fit comparisons, both sizes and overhead handoff passed');
  }finally{await browser.close()}
};
(async()=>{await test(false);await test(true)})().catch(e=>{console.error(e);process.exitCode=1});
