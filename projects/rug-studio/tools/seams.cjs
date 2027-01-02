const {baseUrl,launch,root,checks}=require('./browser.cjs');
const fs=require('node:fs'),path=require('node:path');
const sandbox='<style>html,body{margin:0}canvas{width:100%;display:block}</style><canvas></canvas>';
(async()=>{
 const {browser,page,errors}=await launch({width:1000,height:750,sandbox,handler:async(route,url)=>{
  if(url.pathname!=='/tuned.js')return false;
  let src=fs.readFileSync(path.join(root,'renderer.js'),'utf8');
  if(url.search.includes('centroid'))src=src.replace('out vec2 st;','centroid out vec2 st;').replace('in vec2 st;','centroid in vec2 st;');
  if(url.search.includes('cull'))src=src.replace('gl.enable(gl.DEPTH_TEST);','gl.enable(gl.DEPTH_TEST);gl.enable(gl.CULL_FACE);')
   .replace('gl.uniform1i(this.refl,2);','gl.uniform1i(this.refl,2);gl.frontFace(gl.CW);')
   .replace('gl.uniform1i(this.refl,reflected?1:0);','gl.uniform1i(this.refl,reflected?1:0);gl.frontFace(reflected?gl.CW:gl.CCW);');
  if(url.search.includes('ss'))src=src.replace('devicePixelRatio||1','1.75');
  if(url.search.includes('debug'))src=src.replace('vec3 c=texture(surface,st).rgb;',`
  vec3 n=normalize(cross(dFdx(world),dFdy(world)));
  vec3 c=abs(n);`);
  if(url.search.includes('flat'))src=src.replace('vec3 c=texture(surface,st).rgb;','vec3 c=vec3(.50);');
  if(url.search.includes('ray'))src=src.replace('vec3 c=texture(surface,st).rgb;',`
  if(world.x<0. && world.x>-.12001 && world.z>2.22)discard;
  if(world.y<-.000001 && world.y>-.12001 && world.z>2.18)discard;
  vec3 c=texture(surface,st).rgb;`);
  if(url.search.includes('nomip'))src=src.replace('texture(surface,st)','textureLod(surface,st,0.)');
  if(url.search.includes('float'))src=src.replace('gl_Position=camera*vec4(p,1.);',`
  if(abs(position.y)<.00001 && position.z>=2.1799 && (abs(position.x-1.15)<.001||abs(position.x-2.8)<.001)){
    if(position.z<2.2)p.x+=position.x<2.?-.01:.01;
  }
  gl_Position=camera*vec4(p,1.);`);
  if(url.search.includes('bias'))src=src.replace('gl.enable(gl.DEPTH_TEST);','gl.enable(gl.DEPTH_TEST);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(.36,0);');
  if(url.search.includes('depth'))src=src.replace('gl.enable(gl.DEPTH_TEST);','gl.enable(gl.DEPTH_TEST);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset('+(url.search.includes('full')?1.4:.62)+',0);');
  if(url.search.includes('walls'))src=src.replace('vec3 c=texture(surface,st).rgb;',`
    if(world.z>2.18 && abs(world.y)<.25 && (abs(world.x-1.15)<.00015||abs(world.x-2.8)<.00015) && abs(dFdx(world.x))+abs(dFdy(world.x))<.00001)discard;
    if(abs(world.x)<.25 && abs(dFdx(world.y))+abs(dFdy(world.y))<.00001) {
      if((abs(world.y-1.05)<.00015||abs(world.y-1.85)<.00015||abs(world.y-3.3)<.00015||abs(world.y-4.1)<.00015)&&(world.z>2.22||world.z<.80))discard;
      if((abs(world.y-2.1)<.00015||abs(world.y-3.1)<.00015)&&(world.z>2.15||world.z<1.55))discard;
    }
    vec3 c=texture(surface,st).rgb;`);
  if(url.search.includes('bevel'))src=src.replace('vec3 c=texture(surface,st).rgb;',`
  vec3 n=normalize(cross(dFdx(world),dFdy(world)));
  if(abs(n.x)>.995 && (abs(world.x-1.15)<.001||abs(world.x-2.8)<.001) && world.z>=2.18 && world.y <.0001 && world.y>-.1201)discard;
  if(abs(n.y)>.995 && world.x<=.00001 && world.x>=-.1201){
    if(world.z>2.22||world.z<.8) discard;
    if(world.y>2.07&&world.y<3.12&&(world.z>2.15||world.z<1.55))discard;
  }
  vec3 c=texture(surface,st).rgb;`);
  await route.fulfill({contentType:'text/javascript',body:src});return true;
 }});
 try{
  for(const mode of process.argv.slice(2)){
   await page.goto(baseUrl);
   const result=await page.evaluate(async mode=>{
     const {Studio}=await import('./tuned.js?'+mode);
     const {distances,camera}=await import('./space.js');
     const viewer=new Studio(document.querySelector('canvas'));
     await viewer.choose('overcast','navy');
     viewer.resize(innerWidth,innerHeight);viewer.draw(camera(distances.windows,4/3));
     return [viewer.gl.getParameter(viewer.gl.SAMPLES),viewer.gl.getError()];
   },mode);
   console.log(mode,result);
   await page.screenshot({path:path.join(checks,'seams-'+mode+'.png')});
  }
  if(errors.length)throw Error(errors.join(' | '));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
