const {launch,checks,baseUrl}=require('./browser.cjs');
const path=require('node:path');
const sandbox=`<!doctype html><style>body {margin:0}canvas{width:100%;display:block}</style><canvas></canvas>
<script type="module">
import {Studio} from './renderer.js?room=3';
import {distances,camera,project} from './space.js?room=3';
const viewer=new Studio(document.querySelector('canvas'));
window.studio=viewer;
window.shot=async(rug,light,a,z,zoom=1,v=0,u=0,kitchen=0)=>{
  if (viewer.active?.rug!==rug||viewer.active?.light!==light)await viewer.choose(light,rug);
  const state=Object.hasOwn(distances,a)?{...distances[a],plan:a==='plan'}:{a,z,zoom,u,v,plan:z===0,kitchen};
  const c=camera(state,innerWidth/innerHeight);
  viewer.resize(innerWidth,innerHeight);viewer.draw(c);
  return [c,viewer.gl.getError()];
};
window.original=async(key,rug,light)=>{
  if (viewer.active?.rug!==rug||viewer.active?.light!==light)await viewer.choose(light,rug);
  const [eye,tgt,t]=key==='entry'?[[2.05,-.75,1.55],[1.85,4.2,.55],18/22]:[[.75,4.40,1.60],[2.6,1.6,.35],.5625];
  let f=tgt.map((n,i)=>n-eye[i]);const d=Math.hypot(...f);f=f.map(x=>x/d);
  const h=Math.hypot(f[0],f[1]),right=[f[1]/h,-f[0]/h,0],up=[-f[0]*f[2]/h,-f[1]*f[2]/h,h];
  const c={eye,forward:f,up,right,t,aspect:innerWidth/innerHeight,u:0,v:0,plan:false};
  viewer.resize(innerWidth,innerHeight);viewer.draw(c);
  return [c,viewer.gl.getError()];
};
</script>`;
(async()=>{
 const {browser,page,errors}=await launch({sandbox,touch:!!process.env.COMPACT});
 try{
   await page.goto(baseUrl);await page.waitForFunction(()=>window.shot!==undefined);
   const file=key=>path.join(checks,key+'.png');
   for (const args of process.argv.slice(2)){
    const [key,rug,light,a,z,zoom='1',v='0',u='0',w='1000',h='750']=args.split(',');
    await page.setViewportSize({width:+w,height:+h});
    const data=await page.evaluate(async ([r,l,az,el,f,y,x])=>{
      if(az==='entry'||az==='corner')return window.original(az,r,l);
      const n=Number(az.replace(/^k/,''));
      return window.shot(r,l,Number.isNaN(n)?az:n,+el,+f,+y,+x,az.startsWith('k')?1:0);
    },[rug,light,a,z,zoom,v,u]);
    console.log(key,JSON.stringify(data));
    await page.screenshot({path:file(key)});
   }
   if(errors.length)throw Error(errors.join(', '));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
