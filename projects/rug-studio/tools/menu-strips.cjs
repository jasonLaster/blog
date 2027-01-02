// Build the tiny ten-camera menu directly from the interactive room. The
// five full-size Blender images for each scene stay separate from this menu.
const {launch,baseUrl,root}=require('./browser.cjs');
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict'),{createHash}=require('node:crypto');
const {execFileSync}=require('node:child_process');
const folder=path.join(root,'thumbs');
const selected=process.argv.slice(2);
const sandbox=`<!doctype html><canvas></canvas><script type="module">
import {distances,camera,frameKeys} from './space.js?room=3';
import {Studio} from './renderer.js?room=3';
const src=document.querySelector('canvas'), viewer=new Studio(src);
viewer.resize(288,200);
window.renderMenu=async ([key,light])=>{
  if(!await viewer.choose(light,key,null))throw Error('Did not load '+key);
  const out=document.createElement('canvas');
  out.width=144;out.height=100*frameKeys.length;
  const ctx=out.getContext('2d',{alpha:false});
  ctx.imageSmoothingQuality='high';
  for(const [i,view] of frameKeys.entries()){
    viewer.draw(camera({...distances[view],plan:view==='plan'},1.44));
    if(viewer.gl.isContextLost()||viewer.gl.getError())throw Error('Menu camera failed '+view);
    ctx.drawImage(src,0,100*i,144,100);
    const pixels=ctx.getImageData(0,100*i,144,100).data;
    let low=255,high=0;
    for(let j=0;j<pixels.length;j+=4){low=Math.min(low,pixels[j]);high=Math.max(high,pixels[j])}
    if(high-low<45)throw Error('Blank view '+key+' '+view+' '+light);
  }
  return out.toDataURL('image/png').split(',')[1];
};
</script>`;
(async()=>{
 fs.mkdirSync(folder,{recursive:true});
 const {browser,page,errors}=await launch({width:1024,height:780,sandbox});
 try{
  await page.goto(baseUrl);await page.waitForFunction(()=>!!window.renderMenu,null,{timeout:45000});
  const catalog=JSON.parse(fs.readFileSync(path.join(root,'catalog.json'),'utf8'));
  let made=0;
  const digest=new Set();
  for(const light of ['overcast','sunny','evening'])for(const key of Object.keys(catalog)){
    const slug=key+'-'+light;
    if(selected.length&&!selected.includes(slug))continue;
    const b64=await page.evaluate(args=>window.renderMenu(args),[key,light]);
    const tmp=path.join(folder,slug+'.tmp');
    execFileSync('cwebp',['-quiet','-q','87','-m','5','-o',tmp,'--','-'],{input:Buffer.from(b64,'base64')});
    const hash=createHash('sha256').update(fs.readFileSync(tmp)).digest('hex');
    assert(!digest.has(hash),'Repeated menu image '+slug);
    digest.add(hash);fs.renameSync(tmp,path.join(folder,slug+'.webp'));made++;
    console.log('Verified 10 camera thumbnails for',slug);
  }
  assert.equal(made,selected.length||33);assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
