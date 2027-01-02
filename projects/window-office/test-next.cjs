const {chromium}=require('playwright')
const fs=require('fs'),assert=require('node:assert/strict')
const base='http://office.jlast.io:43567'
const publicDir='/Users/jasonlaster/src/projects/blog/public'
const local=process.argv.includes('--local')
;(async()=>{
 const browser=await chromium.launch({args:['--disable-gpu','--host-resolver-rules=MAP office.jlast.io 127.0.0.1','--no-proxy-server']})
 try{
 const p=await browser.newPage({viewport:{width:1280,height:940}})
 const errors=[],fetched=[]
 p.setDefaultTimeout(18000)
 p.on('pageerror',e=>errors.push(e.message))
 p.on('response',r=>{if(r.status()>=400)errors.push([r.url(),r.status()]);fetched.push(r.url())})
 if(local)await p.route('**/*',async route=>{
 const {origin,pathname}=new URL(route.request().url())
 if(origin!==base)throw Error('Unexpected request')
 const file=publicDir+({'/':'/office/index.html','/finishes':'/office/finishes.html'}[pathname]||pathname)
 await route.fulfill({path:file})})
 const choose=async(sel,i)=>p.locator(sel+' button').nth(i).click()
 const shot=async name=>p.screenshot({path:__dirname+'/blog-'+name+'.png',fullPage:true})
 const fit=async()=>assert.deepEqual(await p.evaluate(()=>[document.documentElement.scrollWidth-innerWidth,...[...document.querySelectorAll('button')].filter(b=>b.offsetWidth&&b.scrollWidth>b.clientWidth+1).map(b=>b.textContent)]),[0])
 await p.goto(base)
 console.log('Loaded',await p.title())
 await p.waitForFunction(()=>activeShot===0&&raf===0)
 await shot('tour')
 assert.equal(fetched.filter(r=>r.endsWith('.jpg')).length,1)
 for(let i=0;i<4;i++){
  await choose('.views',i);await p.waitForFunction(n=>activeShot===n&&raf===0,i)
  assert.equal(await p.evaluate(()=>scenePixels.width),3584)
 }
 console.log('4 panoramas loaded')
 await choose('nav',1);await p.waitForFunction(()=>mesh&&raf===0)
 for(let i=0;i<4;i++){
    await choose('.palette',i)
    assert.equal(await p.evaluate(()=>finish),i)
 }
 await choose('.tools',1);assert.ok(await p.evaluate(()=>zoom>1))
 await choose('.tools',2);assert.equal(await p.evaluate(()=>zoom),1)
 await choose('.tools',3);await p.waitForFunction(()=>document.fullscreenElement||main.classList.contains('expanded'))
 await choose('.tools',3);await p.waitForFunction(()=>!document.fullscreenElement&&!main.classList.contains('expanded'))
 await choose('nav',2)
 for(const i of [1,2,0,3]){
  await choose('#walls',i);await p.waitForFunction(n=>wall===n&&mode===2&&raf===0,i)
 }
 console.log('Model, palette, fullscreen and walls passed')
 for(const width of [1280,728,670,390,320]){
  await p.setViewportSize({width,height:844})
  for(let i of [2,1,0]){
   await choose('nav',i);await fit()
   if(width===390&&i===2)await shot('plan')
  }
 }
 await p.click('.title a')
 await p.waitForURL(base+'/finishes')
 await p.locator('img:visible').evaluate(im=>im.decode())
 assert.equal(fetched.filter(r=>r.includes('/finishes/')).length,1)
 await p.click('#detail')
 for(let t=0;t<3;t++)for(let v=0;v<2;v++)for(let f=0;f<4;f++){
  await p.evaluate(async([t,v,f])=>{
    select(2,t);select(1,v);select(0,f);await current.decode()
    if(current.naturalWidth!==1760||current.naturalHeight!==1320||current.src!==save.href||current.dataset.key!==[f,v,t].join('-')||current.hidden)throw Error('Invalid render')
  },[t,v,f])
 }
 await p.keyboard.press('Escape')
 for(const width of [320,390,1280]){
   await p.setViewportSize({width,height:844});await fit()
   if(width===390)await shot('finishes')
 }
 const [dl]=await Promise.all([p.waitForEvent('download'),p.click('#save')])
 assert.equal(dl.suggestedFilename(),'Marine-Gallery-Evening.jpg')
 assert.ok(fs.readFileSync(await dl.path()).equals(fs.readFileSync(publicDir+'/office/finishes/Marine-Gallery-Evening.jpg')))
 await p.click('header a:first-child');await p.waitForURL(base+'/')
 await p.waitForFunction(()=>activeShot===0)
 assert.deepEqual(errors,[])
 console.log('24 combinations and JPEG download verified, no page errors or overflow')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
