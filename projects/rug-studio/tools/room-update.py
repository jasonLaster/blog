"""Generate a local before-and-after comparison using the original Cycles JPEGs."""
from pathlib import Path
import html,sys

root=Path(__file__).resolve().parents[1]
before=root/'cache/edition2/site/dist/images'
after=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root/'rug-studio/dist/images'
views={'windows':'Windows','across_room':'Corner','toward_kitchen':'Entry',
       'table':'Table','piano':'Piano','credenza':'Credenza','lounge':'Lounge','sidehall':'Side hall'}
frames=[]
nav=[]
for i,(k,title) in enumerate(views.items()):
    jpg='current__'+k+'__overcast.jpg'
    old=(before/jpg)
    new=(after/jpg)
    assert new.is_file()
    if i<3:assert old.is_file() and new.read_bytes()!=old.read_bytes()
    def image(path,tag,label):
        return f'<img class="{tag}" alt="{html.escape(title)} · {label}" draggable="false" src="{html.escape(str(path))}">'
    earlier=image(old,'old','Earlier room') if i<3 else ''
    extra=' portrait' if k=='toward_kitchen' else ' detail' if i>2 else ''
    hide=' hidden' if i else ''
    frames.append(f'<div class="photo{extra}" data-camera="{k}"{hide}>'+image(new,'new','New model')+earlier+'</div>')
    nav.append(f'<button type="button" aria-pressed="{str(i==0).lower()}" value="{k}"><span>{title}</span></button>')

page="""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
*{box-sizing:border-box}body{margin:0;font:14px/1.35 var(--font-sans);color:var(--foreground)}
[hidden]{display:none!important}
#stage{position:relative;isolation:isolate;margin:0 auto;max-width:100%;aspect-ratio:4/3}
.photo{height:100%;margin:auto;position:relative;border-radius:var(--radius);overflow:hidden;
       width:100%;background:var(--muted);user-select:none;-webkit-user-select:none}
.photo.portrait{width:56.25%}.photo.detail{width:84.375%}
img{display:block;width:100%;height:100%;object-fit:cover;pointer-events:none}
.photo img{position:absolute;inset:0;object-fit:contain}
.old{clip-path:inset(0 calc(100% - var(--cut,36%)) 0 0)}
#handle{position:absolute;inset:0;touch-action:pan-y}
#handle input{position:absolute;inset:0;height:100%;width:100%;opacity:0;cursor:ew-resize;margin:0;z-index:3;touch-action:pan-y}
#handle i{width:2px;position:absolute;top:0;bottom:0;left:var(--cut,36%);transform:translateX(-50%);background:var(--background);
          box-shadow:0 0 0 .5px var(--foreground),0 0 6px #0007}
#handle svg{position:absolute;top:50%;left:var(--cut,36%);transform:translate(-50%,-50%);width:38px;height:38px;
            background:var(--background);color:var(--foreground);border-radius:50%;padding:7px;box-shadow:0 1px 5px #0005}
#handle:focus-within svg,button:focus-visible{outline:2px solid var(--ring);outline-offset:2px}
#handle span{position:absolute;top:11px;background:color-mix(in srgb,var(--background) 90%,transparent);
            color:var(--foreground);padding:5px 10px;border-radius:30px;font-size:12px;font-weight:550}
#left{left:11px}#right{right:11px}
#strip{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:7px;margin-top:12px}
button{font:inherit;font-size:12px;padding:3px 3px 5px;border:1px solid transparent;background:transparent;color:color-mix(in srgb,var(--foreground) 76%,var(--background));
       display:flex;gap:6px;align-items:center;flex-direction:column;min-width:0;cursor:pointer;border-radius:var(--radius)}
button img{aspect-ratio:1.65;height:auto;border-radius:calc(var(--radius)*.6)}
button[aria-pressed=true]{border-color:var(--foreground);color:var(--foreground);font-weight:600;background:var(--secondary)}
button:hover{background:var(--secondary)}
#note{display:flex;justify-content:space-between;align-items:baseline;gap:4px 8px;flex-wrap:wrap;margin-top:9px;
      font-size:12px;color:color-mix(in srgb,var(--foreground) 76%,var(--background))}
#note strong{color:var(--foreground);font-weight:550}
@media(max-width:580px){#strip{grid-template-columns:repeat(4,minmax(0,1fr));gap:5px}
 #handle span{font-size:10px;padding:3px 6px;top:6px}#left{left:6px}#right{right:6px}
 #handle svg{width:32px;height:32px}
 button{gap:4px;font-size:11px} #note{font-size:11px}}
</style></head><body>
<div id="stage">@@FRAMES@@</div>
<div id="handle"><span id="left">Earlier</span><span id="right">Updated</span><i></i>
<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8.5 6.5 3 12l5.5 5.5m7-11L21 12l-5.5 5.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
<input type="range" min="0" max="100" step="1" value="36" aria-label="Reveal the earlier room from the left">
</div>
<div id="note"><strong>Current rug · Overcast</strong><span id="hint" aria-live="polite">Drag to compare the two models</span></div>
<div id="strip" role="group" aria-label="Choose a camera">@@NAV@@</div>
<script>
const stage=document.querySelector('#stage'),handle=document.querySelector('#handle'),range=handle.querySelector('input');
const frames=[...document.querySelectorAll('.photo')],buttons=[...document.querySelectorAll('button')];
const move=()=>{
 const n=Number(range.value);
 stage.style.setProperty('--cut',n+'%');
 handle.querySelector('#left').hidden=n<24;
 handle.querySelector('#right').hidden=n>73;
 range.setAttribute('aria-valuetext',n+' percent earlier room, '+(100-n)+' percent updated room');
};
function show(i){
 const frame=frames[i],paired=!!frame.querySelector('.old');
 frames.forEach((f,k)=>{f.hidden=k!==i;buttons[k].setAttribute('aria-pressed',String(k===i))});
 handle.hidden=!paired;
 if(paired)frame.append(handle);
 document.querySelector('#hint').textContent=paired?'Drag to compare the two models':'Updated model · '+buttons[i].textContent;
 move();
}
buttons.forEach((button,i)=>{
 const thumb=frames[i].querySelector('.new').cloneNode(false);thumb.alt='';button.prepend(thumb);
 button.addEventListener('click',()=>show(i));
 button.addEventListener('keydown',e=>{
  const d=e.key==='ArrowRight'?1:e.key==='ArrowLeft'?-1:0;
  if(d){e.preventDefault();const k=(i+d+buttons.length)%buttons.length;buttons[k].focus();show(k)}
 });
});
range.addEventListener('input',move);show(0);
</script></body></html>"""
(root/'checks/upgrade.html').write_text(page.replace('@@FRAMES@@',''.join(frames)).replace('@@NAV@@',''.join(nav)))
