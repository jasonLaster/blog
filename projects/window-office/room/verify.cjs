const {chromium}=require("playwright");
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const path=require('node:path');
(async()=>{
 const browser=await chromium.launch({args:['--disable-gpu']});
 try {
  const p=await browser.newPage();
  const problems=[];
  p.on("pageerror",e=>problems.push(e.message));
  p.on("request",r=>{if(!/^(data|file|blob):/.test(r.url()))problems.push(r.url())})
  p.setDefaultTimeout(120000)
  await p.goto(pathToFileURL(path.resolve(process.argv[2]||'Office-360.html')).href);
  await p.waitForFunction(()=>activeShot===0);
  const actual=await p.evaluate(()=>[...document.images].map(i=>i.naturalWidth));
  console.log('Panorama sizes',actual);
  if(!process.argv[2])assert.deepEqual(actual,[3584,3584,3584,3584]);
  const choose=async(sel,i)=>p.locator(sel+' button').nth(i).click()
  for(let i=0;i<actual.length;i++){
   await choose('.views',i);await p.waitForFunction(n=>activeShot===n&&raf===0,i)
   assert.ok(await p.evaluate(()=>scenePixels.width>=1440))
  }
  const drag=async()=>{
   const a=await p.locator('canvas').boundingBox();
   await p.mouse.move(a.x+a.width*.2,a.y+a.height*.43);
   await p.mouse.down();await p.mouse.move(a.x+a.width*.82,a.y+a.height*.63,{steps:3});await p.mouse.up()
  }
  let v=await p.evaluate(()=>yaw);await drag();assert.notEqual(await p.evaluate(()=>yaw),v);
  await choose('.tools',1);assert.ok(await p.evaluate(()=>zoom>1));
  await choose('.tools',2);assert.equal(await p.evaluate(()=>zoom),1);
  await choose('nav',1);await p.waitForFunction(()=>mesh&&raf===0)
  v=await p.evaluate(()=>yaw);await drag();assert.notEqual(await p.evaluate(()=>yaw),v);
  for(let i=0;i<4;i++){
   await choose('.palette',i);
   assert.equal(await p.evaluate(()=>finish),i);
  }
  await choose('.tools',3);await p.waitForFunction(()=>!!document.fullscreenElement||main.classList.contains('expanded'));
  await choose('.tools',3);await p.waitForFunction(()=>!document.fullscreenElement&&!main.classList.contains('expanded'));
  await choose('nav',2);
  for (const i of [1,2,0,3]){
    await choose('#walls',i);
    await p.waitForFunction(n=>wall===n&&mode===2&&raf===0,i)
  }
  assert.equal(await p.evaluate(()=>pitch),-Math.PI/2);console.log('Wall elevations and plan passed')
  console.log('Tour, orbit, finish buttons, fullscreen and zoom passed');
  for(const width of [1280,728,670,390,320]){
   await p.setViewportSize({width,height:850});
   for(let i of [2,1,0]){
    await p.evaluate(i=>change(i,0),i);
    const widths=await p.evaluate(()=>[document.documentElement.scrollWidth,innerWidth,...[...document.querySelectorAll('button')].filter(b=>b.offsetWidth&&b.scrollWidth>b.clientWidth+1).map(b=>b.textContent)]);
    if(widths[0]!==widths[1]||widths.length>2)problems.push([width,i,widths])
   }
  }
  console.log('layout and console',problems);
  assert.equal(problems.length,0)
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
