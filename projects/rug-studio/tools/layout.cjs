const {baseUrl,checks,launch}=require('./browser.cjs');
const path=require('node:path');
(async()=>{
 const {page,browser,errors}=await launch({width:1440,height:900,engine:process.env.TEST_BROWSER||'chromium',dpr:+process.env.DPR||1});
 try{
   await page.goto(baseUrl+(process.env.HASH||''));
   await page.waitForSelector('#stage[data-ready]:not([aria-busy="true"])',{timeout:30000});
   await page.evaluate(()=>Promise.all([document.fonts.ready,document.getElementById('sample').decode()]));
   console.log('mode',await page.locator('#stage').getAttribute('data-ready'));
   for(const dims of process.argv.slice(2)){
     const [w,h]=dims.split('x').map(Number);
     await page.setViewportSize({width:w,height:h});
     await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
     const report=await page.evaluate(()=>{
        const dim=id=>{const el=document.getElementById(id);const r=el.getBoundingClientRect();return [r.x,r.y,r.width,r.height,el.scrollWidth-el.clientWidth,el.scrollHeight-el.clientHeight].map(Math.round)};
        return {win:[innerWidth,innerHeight],body:[document.documentElement.scrollWidth,document.documentElement.scrollHeight],panel:dim('options'),caption:dim('caption'),rugs:dim('rugs'),stage:dim('stage'),btn:dim('listing')};
     });
     console.log(report);
     if(!process.env.SIZE_ONLY)await page.screenshot({path:path.join(checks,(process.env.LABEL||'ui-')+dims+'.png'),fullPage:true});
   }
   if(errors.length)throw Error(errors.join(','));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
