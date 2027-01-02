const {launch,checks}=require('./browser.cjs');
const path=require('node:path'), fs=require('node:fs');
const assert=require('node:assert/strict');
const url=process.argv[2], testCase=process.argv[3]||'custom';
const hashes={
  fringed:'#rug=waville&left=molly&compare=1&split=.53&light=overcast&view=windows&az=138&z=1.84&zoom=1.18&u=-.04&v=.058',
  lahjar:'#rug=lahjargold&left=lahjarnavy&compare=1&split=.49&light=sunny&view=windows&az=149&z=1.78&zoom=1.08',
  fit:'#rug=molly&left=lahjarred&compare=1&split=.5&light=evening&view=plan&zoom=1.12',
  jute:'#rug=aevry&light=sunny&view=toward_entry&zoom=1.16',
  hall:'#rug=current&light=overcast&view=sidehall',
  detail:'#rug=lahjarred&light=sunny&view=credenza&az=-6&z=1.41&zoom=1.06',
  custom:'#rug=navy&light=overcast&view=windows&az=142&z=1.94&zoom=1.12&u=-.062&v=.108',
  pair:'#rug=navy&left=current&compare=1&split=.61&light=overcast&view=windows&az=142&z=1.94&zoom=1.12&u=-.062&v=.108',
  plan:'#rug=tan&light=evening&view=plan&zoom=1.17&u=.072&v=-.097',
  portrait:'#rug=current&light=sunny&view=toward_kitchen&zoom=1.12&u=.062&v=.102'
};
assert(Object.hasOwn(hashes,testCase));
const params=new URLSearchParams(hashes[testCase].slice(1)),pair=params.has('compare');
(async()=>{
 const {browser,page,errors}=await launch({width:testCase==='portrait'?960:1320,height:testCase==='portrait'?1050:800,local:true});
 try{
   page.setDefaultTimeout(65000);
   page.on('response',res=>{if(res.status()>=400)console.log('Check response',res.url(),res.status())});
   const jobs=[];
   page.on('request',req=>{if(req.url().endsWith('/api/render'))jobs.push(req.postDataJSON())});
   await page.goto(url+hashes[testCase]);
   await page.waitForSelector('#stage[data-ready=live][aria-busy=false]');
   await page.waitForSelector('#renderNow:visible:enabled');
   const prefix=path.join(checks,'native-'+testCase);
   await page.screenshot({path:prefix+'-ui.png'});
   await page.locator('#model').screenshot({path:prefix+'-web.png',style:'#hint,#toolbar,#renderAction,#pair{visibility:hidden!important}'});
   const req=page.waitForRequest(r=>r.url().endsWith('/api/render'));
   const response=page.waitForResponse(r=>r.url().endsWith('/api/render'),{timeout:1250000});
   await page.click('#renderNow');
   const sent=(await req).postDataJSON();
   fs.writeFileSync(prefix+'-job.json',JSON.stringify(sent,null,2));
   console.log('Request',sent);
   const start=Date.now();
   const res=await response;
   console.log('Seconds',(Date.now()-start)/1000,'status',res.status());
   assert.equal(res.status(),200);
   assert.equal(res.headers()['content-type'],'image/jpeg');
   await page.waitForSelector('#original[open]',{timeout:1250000});
   assert.equal(jobs[0].rug,params.get('rug'));
   assert.equal(jobs[0].light,params.get('light'));
   assert.equal(jobs.length,pair?2:1);
   if(pair){
     assert.equal(jobs[1].rug,params.get('left'));
     assert.deepEqual(jobs[0].camera,jobs[1].camera);
     assert.equal(jobs[0].light,jobs[1].light);
     console.log('Both finished after',(Date.now()-start)/1000,'seconds');
   }
   assert.equal(await page.locator('#result').evaluate(img=>Math.max(img.naturalWidth,img.naturalHeight)),1800);
   const saved=page.waitForEvent('download');
   await page.click('#saveResult');
   const dl=await saved;
   await dl.saveAs(prefix+(pair?'-cycles.png':'-cycles.jpg'));
   console.log('Downloaded',dl.suggestedFilename());
   await page.screenshot({path:prefix+'-finished.png'});
   await page.keyboard.press('Escape');
   await page.waitForSelector('#renderNow:visible:enabled');
   assert.deepEqual(errors,[]);
 } finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
