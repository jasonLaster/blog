// The portable edition has the same code, full JPEG gallery and product photos.
// Only the 3D material atlases use the lightweight phone resolution throughout.
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const esbuild=require(process.env.ESBUILD||path.join(require('node:os').homedir(),'src/projects/oncobase-cli/node_modules/esbuild'));
const root=process.env.STUDIO_TEST_DIST||path.resolve(__dirname,'..','rug-studio','dist');
const out=path.resolve(process.argv[2]||'cache/Rug Studio Offline.html');
const read=name=>fs.readFileSync(path.join(root,name));
const mime={jpg:'image/jpeg',webp:'image/webp',woff2:'font/woff2',svg:'image/svg+xml',json:'application/json',bin:'application/octet-stream'};
const data=name=>'data:'+mime[name.split('.').pop()]+';base64,'+read(name).toString('base64');
const assets=['catalog.json','model/room.bin','model/dining.bin','cover.webp'];
for (const sub of ['products','swatches','images','model/compact','thumbs']){
 for(const name of fs.readdirSync(path.join(root,sub)).sort()){
   if(/\.(jpg|webp)$/.test(name))assets.push(sub+'/'+name);
 }
}
if(!process.env.PARTIAL){
 assert.equal(assets.filter(v=>v.startsWith('images/')).length,165);
 assert.equal(assets.filter(v=>v.startsWith('thumbs/')).length,33);
 assert.equal(assets.filter(v=>v.startsWith('model/compact/')).length,69);
 assert.equal(assets.filter(v=>v.startsWith('products/')).length,30);
 assert.equal(assets.filter(v=>v.startsWith('swatches/')).length,11);
}
const reader=`
const cache=new Map();
export function asset(path){
  const id=path.replace("model/compact/","model/");
  if(cache.has(id))return cache.get(id);
  const node=document.getElementById("data-"+id);
  if(!node)throw Error("No embedded file for "+id);
  let bytes;
  if(Uint8Array.fromBase64)bytes=Uint8Array.fromBase64(node.textContent);
  else{
    const binary=atob(node.textContent);
    bytes=new Uint8Array(binary.length);
    for(let i=0;i<bytes.length;i++)bytes[i]=binary.charCodeAt(i);
  }
  const url=URL.createObjectURL(new Blob([bytes],{type:node.dataset.mime}));
  cache.set(id,url);node.remove();
  return url;
}
`;
(async()=>{
 const built=await esbuild.build({
   entryPoints:[path.join(root,'studio.js')],bundle:true,write:false,format:'iife',target:['safari16','chrome110'],
   plugins:[{name:'embedded-files',setup(build){
     build.onLoad({filter:/\/assets\.js$/},()=>({contents:reader,loader:'js'}));
   }}]
 });
 let html=read('index.html').toString();
 const font=data('geist.woff2'),mark=data('mark.svg');
 html=html.replace('<title>Dining room · Rug Studio</title>','<title>Dining room · Rug Studio offline</title>')
  .replaceAll('"mark.svg"','"'+mark+'"')
  .replace(/  <link rel="preload"[^>]+>/,'')
  .replace('  <link rel="stylesheet" href="studio.css?room=3">',()=>
    '<style>'+read('studio.css').toString().replace("url(geist.woff2)","url("+font+")")+'</style>')
  .replace(/  <script type="module" src="studio\.js(?:\?room=\d+)?"><\/script>/,'')
  .replace(/<noscript>[\s\S]*?<\/noscript>/,'<noscript>Turn on JavaScript to view the dining room.</noscript>')
  .replace('</body>','');
 html=html.replace('</html>','');
 fs.writeFileSync(out,html);
 for(const file of assets){
   const id=file.replace('model/compact/','model/');
   const src=read(file).toString('base64');
   fs.appendFileSync(out,'\n<script type="application/octet-stream" data-mime="'+mime[id.split('.').pop()]+'" id="data-'+id+'">'+src+'</script>');
 }
 fs.appendFileSync(out,'\n<!-- '+read('font-license.txt').toString().replaceAll('--','- -')+' -->\n');
 fs.appendFileSync(out,'<script>'+built.outputFiles[0].text.replace(/<\/script/gi,'<\\/script')+'</script>\n</body>\n</html>\n');
 console.log(assets.length,'assets in',out,Math.round(fs.statSync(out).size/1048576*10)/10+' MiB');
})().catch(e=>{console.error(e);process.exitCode=1});
