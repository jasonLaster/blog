// Test the center and limits of the five local camera tracks. The optional
// sheet is just for checking occlusion at chairs, door casings and the pendant.
const {baseUrl,launch,checks}=require('./browser.cjs');
const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
const {spawnSync}=require('node:child_process');
const rig=require('./details.json');
const sandbox=`<!doctype html><style>body{margin:0}canvas{display:block;width:100%}</style><canvas></canvas>
<script type="module">
import {distances,camera} from './space.js?room=3';
import {Studio} from './renderer.js?room=3';
const viewer=new Studio(document.querySelector('canvas'));
viewer.resize(innerWidth,innerHeight);
await viewer.choose('overcast','lahjargold');
window.probe=(k,a,z,stencil=true)=>{
  const c=camera({...distances[k],a,z},innerWidth/innerHeight);
  const orig=viewer.haveStencil;
  viewer.haveStencil=orig&&stencil;
  viewer.draw(c);
  viewer.haveStencil=orig;
  return {c,error:viewer.gl.getError(),stencil:orig};
};
window.testCameras=()=>{
  const jobs=[];
  for(const [k,s] of Object.entries(distances).filter(([k,s])=>s.focus)){
    for(const aspect of [.48,.75,.89,1,1.125,1.42,1.83,2.64])
      for(const zoom of [.76,1,4.5])
        jobs.push({rug:'lahjargold',light:'overcast',camera:camera({...s,zoom},aspect)});
  }
  return jobs;
};
window.hallClearance=()=>{
  let count=0; const eyes=[];
  // Cover the doorway at waist and eye height. The shade sits in a
  // 53.4 cm diameter cylinder from 1.751 to 2.079 metres off the floor.
  for(let a=-18;a<=14;a+=.25)for(const z of [1.05,1.442,1.57,1.75,1.9,2.16]){
    const {eye}=camera({...distances.sidehall,a,z},1.125);
    if(Number.isInteger(a)&&[1.05,1.442,2.16].includes(z))eyes.push(eye);
    for(const x of [3.78,3.905,4.03])for(const h of [.912,1.55,1.85]){
      for(let i=0;i<=200;i++){
        const p=i/200,w=(1-p)*eye[2]+p*h;
        if(w<1.746||w>2.084)continue;
        const d=Math.hypot((1-p)*eye[0]+p*x-1.98,(1-p)*eye[1]+p*4.26-2.30);
        if(d<.272)throw Error('blocked hall path '+[a,z,x,h]);
      }
      count++;
    }
  }
  return {count,eyes};
};
</script>`;
(async()=>{
  const engine=process.env.TEST_BROWSER||'chromium';
  const {browser,page,errors}=await launch({width:450,height:400,engine,sandbox});
  try{
    await page.goto(baseUrl);await page.waitForFunction(()=>window.probe!==undefined,null,{timeout:60000});
    const jobs=await page.evaluate(()=>window.testCameras());
    assert.equal(jobs.length,120);
    const {count:lines,eyes}=await page.evaluate(()=>window.hallClearance());
    assert.equal(lines,6966);assert.equal(eyes.length,99);
    const files=[];
    for(const [key,s] of Object.entries(rig)){
      const list=[s.eye[2],1.05,s.top].flatMap(z=>[0,...s.arc].map(a=>[a,z]));
      for(const [i,[a,z]] of list.entries()){
        const {c,error}=await page.evaluate(([k,a,z])=>window.probe(k,a,z),[key,a,z]);
        assert.equal(error,0);
        assert(!c.plan&&c.aspect===1.125&&c.t===s.t);
        if(i===0)assert(Math.hypot(...s.eye.map((v,i)=>c.eye[i]-v))<1e-6);
        const dir=s.target.map((val,idx)=>val-c.eye[idx]),d=Math.hypot(...dir);
        assert(c.forward.every((v,j)=>Math.abs(v-dir[j]/d)<1e-6),key+' target');
        jobs.push({camera:c,rug:'lahjargold',light:'overcast'});
        const dest=path.join(checks,'arc-'+key+'-'+i+'.png');files.push(dest);
        await page.screenshot({path:dest});
      }
    }
    const result=await page.evaluate(()=>window.probe('credenza',0,1.36,false));
    assert.equal(result.error,0);
    await page.screenshot({path:path.join(checks,'mirror-fallback.png')});
    assert.deepEqual(errors,[]);
    const verify=spawnSync('/usr/bin/python3',['-B','-c',
      'import json,sys,server; jobs=json.load(sys.stdin); [server.checked_job(job) for job in jobs]; print(len(jobs),"cameras in range for the Mac renderer")'
    ],{input:JSON.stringify(jobs),encoding:'utf-8'});
    assert.equal(verify.status,0,verify.stderr);console.log(verify.stdout);
    fs.writeFileSync(path.join(checks,'camera-validation.json'),JSON.stringify({rig,jobs:jobs.length,pixels:[450,400],views:files.length,hall_rays:lines,hall_eyes:eyes,gl_error:result.error},null,2)+'\n');
    if(process.env.STUDIO_PY){
      const result=spawnSync(process.env.STUDIO_PY,['tools/sheet.py',path.join(checks,'detail-sweep.jpg'),'9','180x160',...files],{stdio:'inherit'});
      assert.equal(result.status,0);
    }
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
