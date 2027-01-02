const path=require('node:path'),fs=require('node:fs');
const playwright=require(process.env.PLAYWRIGHT||path.join(require('node:os').homedir(),'src/projects/oncobase-cli/node_modules/playwright'));
const root=process.env.STUDIO_TEST_DIST||path.resolve(__dirname,'..','rug-studio','dist');
const checks=process.env.STUDIO_TEST_CHECKS||path.resolve(__dirname,'..','checks');
const baseUrl='https://rugstudio.test/';
async function launch(opts={}){
  const browser=await playwright[opts.engine||'chromium'].launch({headless:true,args:opts.engine==='webkit'||opts.engine==='firefox'?[]:['--enable-unsafe-swiftshader','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});
  const page=await browser.newPage({viewport:{width:opts.width||1100,height:opts.height||825},hasTouch:!!opts.touch,isMobile:!!opts.mobile,deviceScaleFactor:opts.dpr||1,reducedMotion:opts.motion||'reduce'});
  const errors=[];
  page.on('pageerror',err=>{errors.push(err.message);console.log('page error',err.stack)});
  page.on('console',msg=>{if(msg.type()==='error'){errors.push(msg.text());console.log(msg.text())}else if(msg.type()==='log')console.log(msg.text())});
  if(!opts.local)await page.route('**/*',async route=>{
    const url=new URL(route.request().url());
    if(url.origin!==new URL(baseUrl).origin){await route.abort();return}
    const file=path.resolve(root,'.'+(url.pathname==='/'?'/index.html':url.pathname));
    if(opts.handler && await opts.handler(route,url))return;
    if(opts.sandbox&&url.pathname==='/'){await route.fulfill({contentType:'text/html',body:opts.sandbox});return}
    if(!file.startsWith(root+'/')||!fs.existsSync(file)){console.log('missing',url.pathname);await route.fulfill({status:404,body:'Not found'});return}
    await route.fulfill({path:file});
  });
  return {browser,page,errors};
}
module.exports={launch,checks,baseUrl,root};
