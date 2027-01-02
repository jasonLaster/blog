const {baseUrl,launch,checks,root}=require('./browser.cjs');
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const catalog=JSON.parse(fs.readFileSync(path.join(root,'catalog.json')));
const engine=process.env.TEST_BROWSER||'chromium';
(async()=>{
  const {browser,page,errors}=await launch({engine});
  try{
    await page.goto(baseUrl+'#rug=molly&left=charcoal&mode=gallery&compare=1&light=overcast&view=windows');
    await page.waitForSelector('#stage[data-ready=gallery][aria-busy=false]');
    await page.evaluate(()=>document.fonts.ready);
    let reports=[];
    const sizes=[[320,568],[360,740],[375,812],[390,844],[430,932],[768,1024],[820,1180],[740,390],[844,390],[980,720],[1024,768],[1080,740],[1152,768],[1200,800],[1280,720],[1366,768],[1376,825],[1440,856],[1440,900],[1600,950],[1920,1080]];
    for(const [width,height] of sizes){
      await page.setViewportSize({width,height});
      const report=await page.evaluate(async (keys)=>{
        const get=id=>document.getElementById(id);
        const box=id=>get(id).getBoundingClientRect();
        const overlap=(a,b)=>a.left<b.right&&a.right>b.left&&a.top<b.bottom&&a.bottom>b.top;
        const issues=[];
        for(const key of keys){
          document.querySelector('#rugs [data-rug="'+key+'"]').click();
          await new Promise(r=>requestAnimationFrame(r));
          if(document.documentElement.scrollWidth>innerWidth+1)issues.push('page too wide');
          if(get('options').scrollWidth>get('options').clientWidth+1)issues.push('panel too wide');
          if(overlap(box('leftLabel'),box('rightLabel')))issues.push('names touch '+key);
          if(box('leftLabel').left<0||box('rightLabel').right>box('stage').right+.5)issues.push('label clipped '+key);
          if(!get('listing').hidden&&innerWidth>=980&&innerHeight>=720&&box('listing').bottom>innerHeight+1)issues.push('link needs scroll '+key+' '+Math.round(box('listing').bottom-innerHeight));
          if(overlap(box('product'),box('price')))issues.push('price touches '+key);
          if(get('product').scrollWidth>get('product').clientWidth+2)issues.push('product too wide '+key);
          const captions=[...document.querySelectorAll('#rugs .choice')].map(el=>el.getBoundingClientRect());
          if(captions.some((a,i)=>captions.slice(i+1).some(b=>overlap(a,b))))issues.push('swatch captions touch');
        }
        return [...new Set(issues)];
      },Object.keys(catalog));
      if(report.length)reports.push({width,height,report});
      if(process.env.SNAPSHOTS&&[320,375,980,1366].includes(width)){
        await page.waitForSelector('#stage[data-ready=gallery][aria-busy=false]');
        await page.screenshot({path:path.join(checks,'choices-'+engine+'-'+width+'.png'),fullPage:true});
      }
    }
    console.log(JSON.stringify(reports));
    assert.deepEqual(reports,[]);assert.deepEqual(errors,[]);
    console.log(engine,Object.keys(catalog).length,'choices,',sizes.length,'screen sizes, all bounds passed');
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
