// Read the uploaded geometry and check dimensions against Blender's objects.
const {baseUrl,launch,checks}=require('./browser.cjs');
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const sandbox=`<!doctype html><canvas></canvas><script type="module">
import {Studio} from './renderer.js?room=3';
import {asset} from './assets.js?room=3';
const viewer=new Studio(document.querySelector('canvas'));
await viewer.geometry;
const gl=viewer.gl,all={},scene={};
for(const name of ['room','dining']){
  const model=viewer[name];
  const path=asset('model/'+name+'.bin');
  const raw=await (await fetch(path)).arrayBuffer();
  const [n,...counts]=new Uint32Array(raw,0,8);
  const coords=new Float32Array(raw,32,n*5),indices=new Uint32Array(raw,32+n*20);
  gl.bindVertexArray(model.vao);
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.getVertexAttrib(0,gl.VERTEX_ATTRIB_ARRAY_BUFFER_BINDING));
  const points=new Float32Array(gl.getBufferParameter(gl.ARRAY_BUFFER,gl.BUFFER_SIZE)/4);
  const faces=new Uint32Array(gl.getBufferParameter(gl.ELEMENT_ARRAY_BUFFER,gl.BUFFER_SIZE)/4);
  gl.getBufferSubData(gl.ARRAY_BUFFER,0,points);
  gl.getBufferSubData(gl.ELEMENT_ARRAY_BUFFER,0,faces);
  let mismatches=0,trimmed=0;
  for(let i=0;i<points.length;i++){
    if(points[i]===coords[i])continue;
    const j=i-i%5;
    // The renderer shortens only the buried ends of doorway and window
    // reveals. No furniture, floor or side passage coordinates may change.
    if(name==='room' && i%5>=2 && (coords[j]<=.0001||coords[j+1]<=.0001)
       &&Number.isFinite(points[i]))trimmed++;
    else mismatches++;
  }
  scene[name]={vertices:n,triangles:indices.length/3,counts,layers:model.layers.map(x=>x.count),
    dimensions:coords.length===points.length&&indices.length===faces.length,
    indices:faces.every((value,i)=>value===indices[i]),mismatches,trimmed,mirrorX:model.mirrorX,path};
}
for(const [name,model] of Object.entries(viewer.mat)){
  gl.bindVertexArray(model.vao);
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.getVertexAttrib(0,gl.VERTEX_ATTRIB_ARRAY_BUFFER_BINDING));
  const points=new Float32Array(gl.getBufferParameter(gl.ARRAY_BUFFER,gl.BUFFER_SIZE)/4);
  gl.getBufferSubData(gl.ARRAY_BUFFER,0,points);
  const axes=Array.from({length:5},(_,i)=>Array.from(points).filter((v,j)=>j%5===i));
  const bounds=axes.map(a=>[Math.min(...a),Math.max(...a)]);
  all[name]={bounds,layers:model.layers.map(x=>x.count)};
}
window.result={all,scene,error:gl.getError()};
</script>`;
(async()=>{
  const {browser,page,errors}=await launch({sandbox,engine:process.env.TEST_BROWSER||'chromium'});
  try{
    const requests=[];
    page.on('request',r=>requests.push(new URL(r.url()).pathname));
    if(process.env.RAW_MESH)await page.addInitScript(()=>Object.defineProperty(globalThis,'DecompressionStream',{value:undefined}));
    await page.goto(baseUrl);await page.waitForFunction(()=>window.result);
    const compressed=await page.evaluate(()=>typeof DecompressionStream==='function');
    for(const key of ['room','dining']){
      assert.equal(requests.filter(p=>p==='/model/compressed/'+key+'.bin').length,compressed?1:0);
      assert.equal(requests.filter(p=>p==='/model/'+key+'.bin').length,compressed?1:2);
    }
    console.log(compressed?'Streamed gzip mesh verified':'Uncompressed fallback verified');
    const {all,error,scene}=await page.evaluate(()=>window.result);
    const shapes=JSON.parse(fs.readFileSync(path.join(checks,'footprints.json')));
    assert.equal(error,0);assert.deepEqual(Object.keys(shapes).sort(),Object.keys(all).sort());
    for(const [key,s] of Object.entries(scene)){
      assert(s.dimensions&&s.indices,key+' indices and buffer sizes');
      assert.equal(s.path,'model/'+key+'.bin?room=3');
      assert.deepEqual(s.layers,s.counts);
      assert.equal(s.mismatches,0,key+' vertex data');
      assert.equal(s.trimmed,key==='room'?184:0,key+' wall trim');
      assert.equal(s.counts.reduce((a,b)=>a+b),s.triangles*3);
      assert(s.vertices>50000&&s.triangles>80000);
    }
    assert(scene.room.counts[6]>0&&Math.abs(scene.room.mirrorX-3.935)<.0001);
    assert.equal(scene.dining.trimmed,0);
    fs.writeFileSync(path.join(checks,'webgl-room.json'),JSON.stringify(scene,null,2)+'\n');
    console.log('Blender room, mirror, dining set and floor match the WebGL buffers.');
    for(const [key,shape] of Object.entries(shapes)){
      const {bounds,layers}=all[key];
      for(const i of [0,1]){
        const [lo,hi]=bounds[i];
        assert(Math.abs((lo+hi)/2-[1.98,2.30][i])<1e-6,key+' center');
        assert(Math.abs((hi-lo)-shape.size_in[i]*.0254)<1e-6,key+' nominal size');
        assert(Math.abs((hi-lo)-shape.envelope_m[i])<(shape.fringe_per_end_m?.003:.00001),key+' Blender bounds');
        assert(Math.abs(bounds[i+3][0])<1e-6&&Math.abs(bounds[i+3][1]-1)<1e-6,key+' UVs');
      }
      assert(Math.abs(bounds[2][1]-shape.pile_m)<1e-6,key+' thickness');
      assert.deepEqual(layers,[6,72,shape.fringe_per_end_m?24:0]);
    }
    assert.deepEqual(errors,[]);
    console.log(Object.keys(all).length,'WebGL footprints, heights, UVs and fringe layers match Blender');
    fs.writeFileSync(path.join(checks,'webgl-bounds.json'),JSON.stringify(all,null,2)+'\n');
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
