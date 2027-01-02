const {chromium}=require('playwright')
const assert = require('node:assert/strict')
const prod = process.argv.includes('--prod')
const base=prod?'https://office.jlast.io':'http://127.0.0.1:43567'
;(async()=>{
 const browser=await chromium.launch()
 try {
 const ctx=await browser.newContext({permissions:['clipboard-write','clipboard-read']})
 const p=await ctx.newPage()
 p.setDefaultTimeout(10000)
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 p.on('response',r=>{if(r.status()>=400)errors.push([r.url(),r.status()])})
 let prompt
 for(const name of ['index','finishes']){
  await p.goto(base+(prod?(name==='index'?'/':'/finishes'):'/office/'+name+'.html'))
  const root=p.locator('#project-prompt')
  const copy=root.locator('button'),body=root.locator('blockquote')
  await copy.click()
  await p.waitForFunction(()=>document.querySelector('#project-prompt button span').textContent==='Copied')
  assert.equal(await body.isVisible(),false)
  const value=await p.evaluate(()=>navigator.clipboard.readText())
  assert.equal(value,await body.textContent())
  if(prompt)assert.equal(value,prompt)
  prompt=value
  assert.ok(prompt.includes('https://github.com/jasonLaster/blog'))
  assert.ok(!prompt.includes('/Users/'))
  await root.locator('summary').press('Enter')
  assert.ok(await body.isVisible())
  for(const width of [1280,728,390,320]){
    await p.setViewportSize({width,height:844})
    assert.ok(await p.evaluate(()=>{
     const box=sel=>document.querySelector('#project-prompt '+sel).getBoundingClientRect()
     return document.documentElement.scrollWidth===innerWidth&&box('summary').right<box('button').left&&box('button').bottom<box('p').top
    }))
    if(width===390||width===1280)await root.screenshot({path:__dirname+'/check-'+name+'-'+width+'.png'})
  }
  await root.locator('summary').click()
  if(name==='index'){
    await p.setViewportSize({width:1280,height:910})
    await p.locator('button[aria-label="Fullscreen"]').click()
    await root.waitFor({state:'hidden'})
    await p.locator('button[aria-label="Exit fullscreen"]').click()
    await root.waitFor({state:'visible'})
  }
  await p.evaluate(()=>Object.defineProperty(navigator,'clipboard',{value:undefined}))
  await copy.click()
  assert.ok(await body.isVisible())
  assert.equal(await p.evaluate(()=>window.getSelection().toString()),prompt)
  console.log(name,'clipboard, keyboard, narrow screens, manual fallback passed')
 }
 assert.deepEqual(errors,[])
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
