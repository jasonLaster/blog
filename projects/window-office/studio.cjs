const fs = require('node:fs');
const path = require('node:path');
const palette = Object.fromEntries(Object.entries(require('./swatches.json')).map(([name,hex])=>[name,'#'+hex]));
const finishes = Object.keys(palette);
const times = ['Overcast','Sunny','Evening'];
const views = ['Window','Gallery'];
const images = finishes.flatMap((finish,f)=>views.flatMap((view,v)=>times.map((time,t)=>({
  label: [finish+' desktop',view+' view',time].join(' · '),
  file: path.join(__dirname,'room/finishes', (f ? finish.toLowerCase()+'-' : '') +v+'-'+time.toLowerCase()+'.jpg'),
  filename: [finish,view,time].join('-')+'.jpg',
  key: [f,v,t].join('-')
}))));

function group(labels, name){
  return '<div class="'+name+'" role="group" aria-label="'+name+'">'+labels.map((label,i)=>{
    const swatch = palette[label] ? '<i aria-hidden="true" style="--ink:'+palette[label]+'"></i>' : '';
    return '<button type="button" aria-pressed="'+(i===0)+'">'+swatch+label+'</button>';
  }).join('')+'</div>';
}

function build(offline){
  const pictures=images.map(({label,file,filename,key},i)=>{
    const src=offline?'data:image/jpeg;base64,'+fs.readFileSync(file,'base64'):file;
    return '<img '+(i?'hidden ':'')+'alt="'+label+'" data-key="'+key+'" data-file="'+filename+'" src="'+src+'">';
  }).join('\n');
  return `<!doctype html>
<html lang="en"><head><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta charset="utf-8"><title>Window office · Desk finishes</title>
<style>
*{box-sizing:border-box}
body{margin:0;font:14px/1.3 var(--font-sans,system-ui);color:var(--foreground,#282828)}
main{max-width:1200px;margin:auto}
figure{margin:0;aspect-ratio:4/3;position:relative;overflow:hidden;border-radius:var(--radius,12px);isolation:isolate}
figure img{cursor:zoom-in}
figure.detail img{cursor:zoom-out;transform-origin:0 0;transform:translate(50%,50%) scale(2.14) translate(-41%,-59%)}
figure.detail[data-view="1"] img{transform:translate(50%,50%) scale(2.06) translate(-36%,-64%)}
#detail{position:absolute;bottom:12px;right:12px;min-height:36px;padding:0 12px;gap:7px;background:rgba(20,20,20,.8);font-size:13px;color:white;border:1px solid #fff4;border-radius:20px;box-shadow:0 1px 5px #0002}
#detail:focus-visible{outline:2px solid white}
#detail:hover{background:#131313}
#detail[aria-pressed=true] .plus{display:none}
@media(max-width:540px){#detail{bottom:8px;right:8px;min-height:32px;font-size:12px}}
img{display:block;width:100%;height:auto;border-radius:var(--radius,12px)}
[hidden]{display:none}
nav{display:grid;grid-template-columns:3fr 2fr;gap:10px 16px;margin-top:12px}
[role=group]{display:flex;min-width:0;border-radius:12px}
button{font:inherit;font-weight:500;color:inherit;cursor:pointer;background:transparent;border:0;padding:0 4px;min-width:0;flex:1;min-height:38px;border-radius:9px;display:flex;align-items:center;justify-content:center;gap:9px}
button:focus-visible{outline:2px solid var(--ring,currentColor);outline-offset:2px}
button:hover{background:color-mix(in srgb,currentColor 5%,transparent)}
.Finish{grid-column:1/-1;gap:8px}
.Finish button{border:1px solid var(--border,#d2d2d2);min-height:50px}
i{width:36px;height:26px;display:grid;place-items:center;border-radius:6px;background:var(--ink);box-shadow:inset 0 0 0 1px #0001,0 0 0 1px #ffffff26}
[aria-pressed=true] i:after{content:"";width:9px;height:5px;border:solid white;border-width:0 0 2px 2px;transform:translateY(-1px) rotate(-45deg)}
.Finish [aria-pressed=true]{border-color:currentColor;box-shadow:inset 0 0 0 1px currentColor;font-weight:650}
.Camera,.Lighting{padding:3px;background:var(--secondary,#e5e5e5);gap:2px}
.Camera [aria-pressed=true],.Lighting [aria-pressed=true]{background:var(--card,#fff);box-shadow:0 1px 4px #0002,inset 0 0 0 1px color-mix(in srgb,currentColor 26%,transparent);font-weight:600}
@media(max-width:540px){
 nav{gap:8px 6px;margin-top:9px}
 .Finish{gap:5px}.Finish button{flex-direction:column;gap:4px;padding:8px 0;font-size:13px}
 button{font-size:12px;padding:0;min-height:38px}
}
@media(max-width:345px){nav{grid-template-columns:1fr}.Finish button{font-size:12px}}
${offline?`body{background:#f5f5f5;padding:clamp(10px,2vw,26px)}
main{max-width:min(1200px,calc((100svh - 242px) * 4 / 3));min-width:min(100%,540px)}
header{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:12px;font-weight:600;font-size:18px;letter-spacing:-.02em}
a{display:flex;align-items:center;gap:6px;color:inherit;text-decoration:none;font-size:13px;letter-spacing:0;font-weight:500;padding:7px 2px}a:hover{text-decoration:underline}
footer{color:#656565;margin-top:12px;font-size:12px}`:''}
</style></head>
<body><main>
${offline?'<header>Window office<a id="save" download="Maple-Window-Overcast.jpg"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4"/></svg>Save full image</a></header>':''}
<figure aria-live="polite">${pictures}<button id="detail" aria-pressed="false" type="button"><svg width="16" height="16" aria-hidden="true" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="8" cy="8" r="6.3"/><path d="m13 13 5 5M5 8h6"/><path class="plus" d="M8 5v6"/></svg><span>Desk detail</span></button></figure>
<nav aria-label="Desk preview">${group(finishes,'Finish')}${group(times,'Lighting')}${group(views,'Camera')}</nav>
${offline?'<footer>Swatches show the original digital colors. The renders simulate a matte top in changing light. Check a physical sample before choosing a finish.</footer>':''}
</main>
<script>
const save=document.getElementById('save');
const figure=document.querySelector('figure'),detail=document.getElementById('detail');
function toggleDetail(){
  const zoomed=figure.classList.toggle('detail');
  detail.setAttribute('aria-pressed',String(zoomed));
  detail.querySelector('span').textContent=zoomed?'Full room':'Desk detail';
}
detail.onclick=toggleDetail;
figure.addEventListener('click',e=>{if(e.target.tagName==='IMG')toggleDetail()});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&figure.classList.contains('detail'))toggleDetail()});
const groups=['Finish','Camera','Lighting'].map(name=>document.querySelector('.'+name));
const selection=[0,0,0];
let current=document.querySelector('img');
function select(g,i){
  selection[g]=i;
  figure.dataset.view=selection[1];
  Array.from(groups[g].children).forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));
  const next=document.querySelector('img[data-key="'+selection.join('-')+'"]');
  if(current!==next){current.hidden=true;next.hidden=false;current=next}
  if(save){save.href=next.src;save.download=next.dataset.file}
}
groups.forEach((group,g)=>{
  const buttons=Array.from(group.children);
  buttons.forEach((button,i)=>{
    button.onclick=()=>select(g,i);
    button.onkeydown=e=>{
      if(e.altKey||e.ctrlKey||e.metaKey||!['ArrowLeft','ArrowRight'].includes(e.key))return;
      e.preventDefault();
      const j=(i+(e.key==='ArrowLeft'?-1:1)+buttons.length)%buttons.length;
      buttons[j].focus();select(g,j);
    };
  });
});
select(0,0);
</script></body></html>`;
}
if(require.main===module){
  const offline=build(true);
  fs.writeFileSync(path.join(__dirname,'Maple-Studio.html'),offline);
  fs.writeFileSync(path.join(__dirname,'inline.html'),build(false).replace('select(0,0);','select(0,0);toggleDetail();'));
}
module.exports={build,images};
