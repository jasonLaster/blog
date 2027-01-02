// Compare the live pass with bare glazing. Verify the five apertures in
// world space and ensure furniture, mullions and walls stay in front.
const {launch,baseUrl,checks}=require('./browser.cjs');
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const sandbox=`<!doctype html><style>body{margin:0}canvas{display:block;width:100%}</style><canvas></canvas>
<script type="module">
import {Studio} from './renderer.js?room=3';
const canvas=document.querySelector('canvas'),viewer=new Studio(canvas),gl=viewer.gl;
viewer.resize(innerWidth,innerHeight);
const w=canvas.width,h=canvas.height;
const sashes=[[1.05,1.85,.8,2.22],[2.10,3.10,1.55,2.15],[3.30,4.10,.80,2.22],[5.30,5.75,1.05,2.05],[5.85,6.30,1.05,2.05]];
window.check=async(light,station,compare)=>{
  await viewer.choose(light,'lahjargold',compare?'current':null);
  const eye=station==='dining'?[2.66,2.57,1.58]:[2.11,5.81,1.54];
  const c={eye,forward:[-1,0,0],right:[0,1,0],up:[0,0,1],aspect:innerWidth/innerHeight,t:.52,u:0,v:0,plan:false};
  const read=()=>{
    viewer.draw(c,.48);
    const pixels=new Uint8Array(4*w*h);
    gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
    return pixels;
  };
  if(!viewer.panes)throw Error('No reflection framebuffer');
  const panes=viewer.panes;viewer.panes=null;
  const clear=read();
  viewer.panes=panes;
  const glass=read(),counts=sashes.map(()=>0);
  let outside=0,changed=0,energy=0;
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const off=4*(y*w+x),delta=Math.abs(glass[off]-clear[off])+Math.abs(glass[off+1]-clear[off+1])+Math.abs(glass[off+2]-clear[off+2]);
    if(delta<4)continue;
    const yM=eye[1]+((2*x+1)/w-1)*c.aspect*c.t*(eye[0]+.04);
    const zM=eye[2]+((2*y+1)/h-1)*c.t*(eye[0]+.04);
    const i=sashes.findIndex(([a,b,lo,hi])=>yM>=a-.009&&yM<=b+.009&&zM>=lo-.009&&zM<=hi+.009);
    if(i===-1)outside++;
    else {counts[i]++;energy+=delta;changed++}
  }
  return {station,light,compare,counts,outside,mean_delta:Math.round(10*energy/(3*changed))/10,error:gl.getError()};
};
</script>`;
(async()=>{
  const engine=process.env.TEST_BROWSER||'chromium',partial=!!process.env.PARTIAL;
  const {page,browser,errors}=await launch({width:690,height:460,engine,sandbox});
  try{
    await page.goto(baseUrl);await page.waitForFunction(()=>typeof window.check==='function');
    const results=[];
    for(const light of (partial?['overcast']:['sunny','overcast','evening'])){
      for(const room of ['dining','sink']){
        const r=await page.evaluate(args=>window.check(...args),[light,room,!partial&&light==='evening']);
        console.log(r.station,r.light,r.counts,r.mean_delta,'outside',r.outside);
        assert.equal(r.error,0);assert.equal(r.outside,0);
        for(const i of room==='dining'?[0,1,2]:[3,4])assert(r.counts[i]>500,'No reflection in window '+i);
        results.push(r);
        await page.screenshot({path:path.join(checks,'windows-'+engine+'-'+room+'-'+light+'.png')});
      }
    }
    assert.deepEqual(errors,[]);
    fs.writeFileSync(path.join(checks,'glazing-'+engine+'.json'),JSON.stringify(results,null,2)+'\n');
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
