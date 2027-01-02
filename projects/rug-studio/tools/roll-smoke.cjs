const {launch,checks,baseUrl}=require('./browser.cjs'),assert=require('node:assert/strict'),path=require('node:path');
const online=process.argv.includes('--public'),mobile=process.argv.includes('--mobile');
const url=online?'https://rug.jlast.io/':baseUrl;
(async()=>{
 const {browser,page,errors}=await launch({width:mobile?390:1150,height:mobile?844:818,local:online,mobile,touch:mobile});
 page.on('response',r=>{if(r.status()>=400)console.log('HTTP problem',r.url(),r.status())});
 try{
 const shot=which=>page.screenshot({path:path.join(checks,(online?'public':'rolling')+(mobile?'-mobile-':'-')+which+'.png')});
 async function check(rug,light,view,extra='',capture=''){
   const hash='rug='+rug+'&light='+light+'&view='+view+extra;
   const prev=await page.locator('#announcer').count()?await page.locator('#announcer').textContent():'';
   await page.goto(url+'#'+hash,{waitUntil:'domcontentloaded'});
   const mode=extra.includes('mode=gallery')?'gallery':'live';
   await page.waitForFunction(({prev,mode})=>{const s=document.querySelector('#stage');return s&&s.dataset.ready===mode&&s.getAttribute('aria-busy')==='false'&&document.querySelector('#announcer').textContent!==prev},{prev,mode},{timeout:35000});
   const ready=await page.evaluate(({rug,view,mode,light,extra})=>[rug,...(extra.includes('compare=1')?['current']:[])].every(k=>mode==='live'?roomRelease.live.includes(k+'-'+light):roomRelease.stills.includes(k+'__'+view+'__'+light)),{rug,view,light,mode,extra});
   const version=await page.locator('#stage').getAttribute('data-furniture');
   const label=await page.locator('#roomVersion').innerText();
   console.log(hash,version,label);
   assert.equal(version,ready?'updated':'previous');
   assert.match(label,ready?/Updated furniture/:/Previous furniture/);
   assert(await page.locator('#roomVersion').isVisible());
   if(capture)await shot(capture);
 }
 await check('current','overcast','toward_kitchen','','entry');
 await page.locator('#roomVersion').click();await page.waitForSelector('#progressDialog[open]');
 assert.equal(await page.locator('.statusRow').count(),33);await shot('progress');await page.keyboard.press('Escape');
 await check('navy','overcast','sidehall','','hall');
 await check('navy','overcast','windows','&compare=1&left=current','compare');
 await check('navy','sunny','toward_kitchen','','sunny');
 await check('current','overcast','across_room','&mode=gallery','gallery');
 await check('navy','overcast','plan');
 assert.deepEqual(errors,[]);
 console.log('PASS',url);
 }catch(e){
 console.log(await page.evaluate(()=>[document.querySelector('#stage')?.dataset,document.querySelector('#problem')?.textContent,document.querySelector('#announcer')?.textContent,location.hash,document.getElementById('notice')?.textContent]));
 throw e
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
