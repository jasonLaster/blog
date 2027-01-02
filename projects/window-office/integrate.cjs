const fs = require('fs')
const path = require('path')
const S=__dirname
const read = filename=>fs.readFileSync(path.join(S,filename),'utf8')
const save = (file,contents)=>fs.writeFileSync('public/office/'+file,contents)
const {build,images}=require('./studio.cjs')
let cfg=fs.readFileSync('next.config.ts','utf8')
if(!cfg.includes('office.jlast.io')){
 cfg=cfg.replace('beforeFiles: [',`beforeFiles: [
        {
          source: '/',
          has: [{ type: 'host' as const, value: 'office.jlast.io' }],
          destination: '/office/index.html',
        },
        {
          source: '/finishes',
          has: [{ type: 'host' as const, value: 'office.jlast.io' }],
          destination: '/office/finishes.html',
        },`)
 fs.writeFileSync('next.config.ts',cfg)
}
const palette=read('swatches.json').trim()
const tour=read('room/template.html')
 .replace('PALETTE',palette).replace('<!--DATA-->','')
 .replace('</title>',`</title>
 <meta name="description" content="Explore a window-lined home office in a 360° tour, rotate the 3D model and compare four desk finishes in different light.">
 <link rel="preload" as="image" href="/office/panoramas/window-Maple.jpg">`)
 .replace('/*OFFLINE*/',`body{background:#f8f7f4;padding:clamp(10px,2vw,26px)}
 main{max-width:min(1330px,calc((100svh - 202px)*1.52));min-width:min(650px,100%)}
 .title{display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;gap:10px}
 h1{font-size:clamp(18px,2vw,23px);font-weight:600;letter-spacing:-.03em;margin:0}
 .title a{color:inherit;display:flex;align-items:center;gap:6px;font-size:14px;font-weight:500;text-decoration:none;padding:6px 0}
 .title a:hover{text-decoration:underline}
 main.expanded .title,main:fullscreen .title{display:none}
 @media(max-width:420px){.title a{font-size:12px}.title{margin-bottom:8px}}`)
 .replace('<header><nav',`<div class="title"><h1>Window office</h1><a href="/finishes">Desk finishes <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M4 12h16m-6-6 6 6-6 6"/></svg></a></div>
 <header><nav`)
 .replace("if(m===0&&activeShot!==place)loadPhoto(place);",`if(m===0&&activeShot!==place)loadPhoto(place).catch(()=>showError(m,i));`)
 .replace('if(m!==0&&!mesh)loadModel();',`if(m!==0&&!mesh)loadModel().catch(()=>showError(m,i));`)
 .replace('async function loadPhoto(i){',`function showError(m,i){
  if(mode!==m||place!==i)return;
  statusTag.hidden=false;
  statusTag.textContent="Couldn’t load this view. Select it again to retry.";
 }
 async function loadPhoto(i){`)
 .replace("const id=++loading,im=$('#p'+i);",`const id=++loading,im=new Image();
 im.src='/office/panoramas/'+shots[i][0]+'-Maple.jpg';`)
 .replace(/const bytes=Uint8Array.from[^]*?const buf=await new Response\(stream\).arrayBuffer\(\);/,`const response=await fetch('/office/geometry.bin');
 if(!response.ok)throw Error('Room geometry unavailable');
 const stream=response.body.pipeThrough(new DecompressionStream('gzip'));
 const buf=await new Response(stream).arrayBuffer();`)
save('index.html',tour)
let studio=build(false)
 .replace('</style>',`body{background:#f8f7f4;padding:clamp(10px,2vw,26px)}
 main{max-width:min(1200px,calc((100svh - 255px)*4/3));min-width:min(100%,540px)}
 header{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:12px}
 a{display:flex;align-items:center;gap:6px;color:inherit;text-decoration:none;font-size:14px;font-weight:500;padding:8px 0}
 a:hover{text-decoration:underline}
 footer{color:#656565;margin-top:12px;font-size:12px}
 figure{background:#dedbd4}
 </style>`)
 .replace('<body><main>',`<body><main>
 <header><a href="/">← Window office</a><a id="save" download>Save full image ↓</a></header>`)
 .replace('</main>',`<footer>These renders simulate matte finishes under different lighting. Check physical samples by the window before choosing a color.</footer></main>`)
 .replace('if(current!==next)',"if(!next.hasAttribute('src'))next.src=next.dataset.src; if(current!==next)")
for(const [i,{file}] of images.entries()){
 studio=studio.replace('src="'+file+'"',(i?'data-src':'src')+'="/office/finishes/'+path.basename(file)+'"')
}
if(studio.includes('/Users/'))throw Error('local path')
save('finishes.html',studio)
