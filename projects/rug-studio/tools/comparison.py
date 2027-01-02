"""Matched Cycles views for the conversation, with a draggable split and two choices."""
from pathlib import Path
import json,sys,html
root=Path(__file__).resolve().parents[1]
folder=(Path(sys.argv[1]) if len(sys.argv)>1 else root/'rug-studio/dist').resolve()
catalog=json.loads((folder/'catalog.json').read_text())
names={'lahjarred':['Lahjar','Red'],'lahjarnavy':['Lahjar','Navy'],'lahjargold':['Lahjar','Gold'],
       'molly':['Molly','Brick'],'waville':['Waville','Terra'],'aevry':['Aevry','Tan'],'current':['Current','rug']}
lights=['sunny','overcast','evening']
def length(d):
    f,i=divmod(round(12*d),12)
    return f'{f}′'+(f'{i}″' if i else '')
choices={k:dict(name=' '.join(labels),size=' × '.join(map(length,catalog[k]['size_ft']))) for k,labels in names.items()}
choices['molly']['name']='Molly Brick / Bark'
photos=[]
for angle in ['windows','plan']:
  for light in lights:
    for key,labels in names.items():
        path=folder/f'images/{key}__{angle}__{light}.jpg'
        assert path.is_file(),path
        photos.append(f'<img class="view" id="{key}-{light}-{angle}" alt="{" ".join(labels)} in {light} light, {angle} view" src="{html.escape(str(path))}" draggable="false" hidden>')
swatches=''.join(f'<button data-rug="{k}" aria-label="{" ".join(labels)}"><img src="{folder}/swatches/{k}.jpg" alt=""><span>{labels[1]}<small>{labels[0]}</small></span></button>' for k,labels in names.items() if k!='current')
icons={'sunny':'<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>','overcast':'<path d="M6 18h12a4.25 4.25 0 0 0 .5-8.47 6.4 6.4 0 0 0-12.66 1A3.74 3.74 0 0 0 6 18Z"/>','evening':'<path d="M20.6 14.2A9 9 0 0 1 9.8 3.4a9 9 0 1 0 10.8 10.8ZM18 3v5m-2.5-2.5h5"/>'}
controls=''.join(f'<button data-light="{l}"><svg viewBox="0 0 24 24" aria-hidden="true">{icons[l]}</svg>{l.title()}</button>' for l in lights)
content="""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Compare dining room rugs</title>
<style>
*{box-sizing:border-box}body{margin:0;font:14px var(--font-sans);color:var(--foreground)}
main{display:grid;gap:10px;min-width:0}
button{display:flex;align-items:center;justify-content:center;gap:7px;white-space:nowrap;background:transparent;border:1px solid var(--border);color:var(--foreground);font:inherit;line-height:1.1;font-weight:520;border-radius:var(--radius);padding:8px 5px;cursor:pointer;min-height:39px}
button:hover{background:var(--muted)}
button[aria-pressed=true]{background:var(--secondary);border-color:var(--foreground);box-shadow:inset 0 0 0 .45px var(--foreground)}
button:focus-visible,.label:focus-within,.image:has(input:focus-visible){outline:2px solid var(--ring);outline-offset:2px}
svg{width:19px;height:19px;stroke:currentcolor;fill:none;stroke-linecap:round;stroke-width:1.65;stroke-linejoin:round}
.group{display:grid;gap:8px;grid-template-columns:repeat(3,minmax(0,1fr))}
.rugs{grid-template-columns:repeat(6,minmax(0,1fr))}
.rugs img{width:34px;height:35px;border-radius:calc(var(--radius)*.65);object-fit:cover}
.rugs span{text-align:left;display:grid;gap:3px}
small{color:var(--muted-foreground);font-weight:450;font-size:12px}
.image{position:relative;aspect-ratio:4/3;overflow:hidden;border-radius:var(--radius);touch-action:pan-y;user-select:none;-webkit-user-select:none;--split:49%}
.view{display:block;width:100%;height:100%;position:absolute;inset:0;pointer-events:none}
.image.plan .view{object-fit:cover;object-position:center 40%}
.view.left{z-index:1;clip-path:inset(0 calc(100% - var(--split)) 0 0)}
.view[hidden]{display:none}
.line{position:absolute;top:0;bottom:0;left:var(--split);z-index:2;width:2px;transform:translateX(-50%);background:var(--background);box-shadow:0 0 3px #0005;pointer-events:none}
.grip{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:37px;height:37px;background:var(--background);color:var(--foreground);box-shadow:0 2px 10px #0002;border-radius:50%;display:grid;place-items:center}
.label{display:flex;align-items:center;position:absolute;top:13px;left:13px;padding:8px 11px;border-radius:var(--radius);background:var(--background);box-shadow:0 1px 10px #0002;gap:12px;font-size:14px;font-weight:600;z-index:5}
.label.right{left:auto;right:13px}.label span{display:grid;gap:2px}.label svg{width:15px}
select{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:pointer;font-size:16px}
input{position:absolute;inset:0;opacity:0;z-index:4;margin:0;width:100%;height:100%;cursor:ew-resize;touch-action:pan-y}
@media(max-width:655px){.rugs{grid-template-columns:repeat(3,minmax(0,1fr))}.rugs img{width:36px}}
@media(max-width:490px){main{gap:8px}.group{gap:6px}button{font-size:13px;gap:5px}.label{font-size:12px;left:8px;top:8px;padding:5px 8px;gap:7px}.label small{font-size:10.5px}.label.right{right:8px}.rugs img{width:30px;height:32px}.rugs button{gap:7px;padding:7px 2px}.grip{width:31px;height:31px}}
@media(max-width:320px){button{font-size:11px;gap:3px}.rugs img{width:22px;height:27px}.label{font-size:11px;gap:3px;padding:4px}.label svg{width:12px}.rugs button{gap:4px}.rugs small{font-size:10px}}
.controls{display:grid;grid-template-columns:3fr 1.1fr;gap:14px}
.camera{border:1px solid var(--border);position:relative;display:flex;justify-content:center;align-items:center;gap:8px;border-radius:var(--radius);font-weight:550;cursor:pointer}
.camera:hover{background:var(--muted)}
.camera:focus-within{outline:2px solid var(--ring);outline-offset:2px}
.camera svg:last-of-type{width:14px}
@media(max-width:540px){
.controls{gap:8px;grid-template-columns:3fr 1.3fr;font-size:12px}
.controls button{font-size:12px;padding:6px 1px;min-height:35px}
.controls svg:first-child{display:none}.camera{gap:4px}
.image.plan .view{object-position:center 36%}
.image.plan .label{top:5px;padding:4px 7px}
.label span{max-width:116px}
}
@media(max-width:340px){.controls,.controls button{font-size:11px}.controls{gap:5px}.group{gap:4px}}
</style></head><body><main>
<div class="controls"><div class="group" role="group" aria-label="Lighting">LIGHT_CONTROLS</div>
<div class="camera"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h3l2-3h6l2 3h3a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2Z"/><circle cx="12" cy="13" r="4"/></svg><span>Room</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg><select id="angle" aria-label="Camera"><option value="windows">Room</option><option value="plan">Overhead</option></select></div></div>
<div class="image">
ALL_PHOTOS
<div class="line"><span class="grip"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 8l-4 4 4 4m8-8 4 4-4 4M12 5v14"/></svg></span></div>
<div class="label" id="left"><span></span><svg viewBox="0 0 24 24"><path d="m6 9 6 6 6-6"/></svg><select aria-label="Left rug"></select></div>
<div class="label right" id="right"><span></span><svg viewBox="0 0 24 24"><path d="m6 9 6 6 6-6"/></svg><select aria-label="Right rug"></select></div>
<input aria-label="Move comparison divider" type="range" min="2" max="98" value="49" step=".25">
</div>
<div class="group rugs" role="group" aria-label="Rug on the right">RUG_BUTTONS</div>
</main>
<script>
const options=OPTIONS,chosen={left:'lahjarnavy',right:'lahjargold'};
let light='overcast';
const camera=document.getElementById('angle');
camera.onchange=draw;
const stage=document.querySelector('.image'),slider=document.querySelector('input');
function draw(){
 const suffix='-'+light+'-'+camera.value;
 document.querySelector('.camera span').textContent=camera.selectedOptions[0].textContent;
 stage.classList.toggle('plan',camera.value==='plan');
 for(const im of document.querySelectorAll('.view')){
   const left=im.id===chosen.left+suffix;
   im.classList.toggle('left',left);
   im.hidden=!left&&im.id!==chosen.right+suffix;
 }
 for(const b of document.querySelectorAll('button'))b.setAttribute('aria-pressed',String(b.dataset.light===light||b.dataset.rug===chosen.right));
 for(const side of ['left','right']){
   const el=document.getElementById(side),k=chosen[side],r=options[k];
   el.querySelector('span').innerHTML=r.name+'<small>'+r.size+'</small>';
   el.querySelector('select').value=k;
 }
}
function setRug(side,k){
 const other=side==='left'?'right':'left';
 if(chosen[other]===k)chosen[other]=chosen[side];
 chosen[side]=k;
 draw();
}
for(const side of ['left','right']){
 const list=document.querySelector('#'+side+' select');
 for(const [key,r] of Object.entries(options))list.add(new Option(r.name+' · '+r.size,key));
 list.onchange=()=>setRug(side,list.value);
}
for(const b of document.querySelectorAll('button')){
 b.onclick=()=>{if(b.dataset.rug)setRug('right',b.dataset.rug);else{light=b.dataset.light;draw()}};
}
const move=()=>stage.style.setProperty('--split',slider.value+'%');
slider.addEventListener('input',move);
function drag(e){const rect=stage.getBoundingClientRect();slider.value=(e.clientX-rect.left)*100/rect.width;move()}
slider.onpointerdown=e=>{e.preventDefault();slider.focus({preventScroll:true});slider.setPointerCapture(e.pointerId);drag(e)};
slider.onpointermove=e=>{if(slider.hasPointerCapture(e.pointerId))drag(e)};
draw();
</script></body></html>"""
content=content.replace('LIGHT_CONTROLS',controls).replace('RUG_BUTTONS',swatches).replace('ALL_PHOTOS','\n'.join(photos)).replace('OPTIONS',json.dumps(choices,ensure_ascii=False))
(root/'checks/comparison.html').write_text(content)
