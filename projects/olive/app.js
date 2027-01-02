const images=await fetch('images.json').then(r=>r.json());
const modal=document.querySelector('#lightbox');
for(const b of document.querySelectorAll('[data-image]'))b.addEventListener('click',()=>{
 const im=images[Number(b.dataset.image)];
 document.querySelector('#lightbox-title').textContent=im.title;
 const img=document.querySelector('#lightbox-image');img.src=im.src;img.alt=im.title;
 document.querySelector('#lightbox-caption').textContent=im.meta+' — '+im.caption;
 const link=document.querySelector('#lightbox-download');link.href=im.src;link.download=im.src.split('/').pop();
 modal.showModal();document.body.style.overflow='hidden';
});
document.querySelector('#close-lightbox').addEventListener('click',()=>modal.close());
modal.addEventListener('close',()=>document.body.style.overflow='');
modal.addEventListener('click',e=>{if(e.target===modal){const r=modal.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)modal.close();}});
const sections=[...document.querySelectorAll('.spec-chapter')];
const expand=document.querySelector('#expand-spec');
expand?.addEventListener('click',()=>{const open=sections.some(s=>!s.open);sections.forEach(s=>s.open=open);expand.textContent=open?'Collapse all sections':'Expand all sections';});
let printState;
document.querySelector('#print-spec')?.addEventListener('click',()=>window.print());
window.addEventListener('beforeprint',()=>{printState=sections.map(s=>s.open);sections.forEach(s=>s.open=true);});
window.addEventListener('afterprint',()=>sections.forEach((s,i)=>s.open=printState?.[i]??false));
const model=document.querySelector('#viewer');
let loading=false;
const observer=new IntersectionObserver(async entries=>{if(!loading&&entries.some(e=>e.isIntersecting)){
 loading=true;observer.disconnect();try{const {mountViewer}=await import('./viewer.js');await mountViewer(model);}catch(e){document.querySelector('#model-status').textContent='The interactive view could not load here. You can still use the measured plan or download the model.';model.classList.add('model-error');console.error(e);}
}},{rootMargin:'250px'});if(model)observer.observe(model);

if(document.querySelector('#build'))import('./construction.js').then(m=>m.mountBuild()).catch(err=>{document.querySelector('#cut-count').textContent='Use the CSV download to inspect the cut list.';console.error(err);});

const lightScenes={work:{src:'assets/track-lighting/ceiling-work-4k.webp',title:'Focused work track lighting study',note:'Focused work · More ceiling light for the desk and upper display; a quieter shelf glow.'},evening:{src:'assets/track-lighting/ceiling-evening-4k.webp',title:'Evening track lighting study',note:'Evening · Softer ceiling light, with the shelves and sconces carrying the warmth.'}};let lightScene='evening';
for(const b of document.querySelectorAll('[data-light-scene]'))b.addEventListener('click',()=>{lightScene=b.dataset.lightScene;document.querySelector('#lighting-image').src=lightScenes[lightScene].src;document.querySelector('#lighting-image').alt=lightScenes[lightScene].title+' with six aimed ceiling track heads, brass sconces and concealed shelf light';document.querySelector('#lighting-scene-note').textContent=lightScenes[lightScene].note;document.querySelector('#enlarge-lighting').setAttribute('aria-label','Enlarge '+lightScenes[lightScene].title);document.querySelectorAll('[data-light-scene]').forEach(x=>{const active=x===b;x.classList.toggle('active',active);x.setAttribute('aria-pressed',String(active));});});
document.querySelector('#enlarge-lighting')?.addEventListener('click',()=>{const src=lightScenes[lightScene].src;document.querySelector('#lightbox-title').textContent=lightScenes[lightScene].title;const img=document.querySelector('#lightbox-image');img.src=src;img.alt=lightScenes[lightScene].title;document.querySelector('#lightbox-caption').textContent='3840 × 2400 · Native Blender concept; illustrative light balance, not a photometric calculation.';document.querySelector('#lightbox-download').href=src;document.querySelector('#lightbox-download').download=lightScene+'-lighting.webp';modal.showModal();document.body.style.overflow='hidden';});

const prototypes=document.querySelector('.prototype-section');
if(prototypes){let started=false;const io=new IntersectionObserver(async entries=>{if(started||!entries.some(e=>e.isIntersecting))return;started=true;io.disconnect();try{const {mountPrototypes}=await import('./prototype-viewer.js');await mountPrototypes(prototypes);}catch(error){prototypes.querySelector('.prototype-status').textContent='Use the Blender and component schedule downloads to inspect these studies.';console.error(error);}},{rootMargin:'250px'});io.observe(prototypes);}

const header=document.querySelector('.topbar');
if(header){
 const sectionLinks=[...header.querySelectorAll('.page-jumps a')];
 const targets=sectionLinks.map(link=>({link,target:document.getElementById(link.hash.slice(1))})).filter(item=>item.target);
 let frame=0;
 function markSection(){
  frame=0;const offset=header.getBoundingClientRect().height+40;
  const current=targets.filter(item=>item.target.getBoundingClientRect().top<=offset).at(-1)||targets[0];
  for(const item of targets){if(item===current)item.link.setAttribute('aria-current','location');else item.link.removeAttribute('aria-current');}
 }
 function scheduleSection(){if(!frame)frame=requestAnimationFrame(markSection);}
 new ResizeObserver(()=>{document.documentElement.style.setProperty('--header-height',header.getBoundingClientRect().height+'px');scheduleSection();}).observe(header);
 let navigationTarget=null,settled=false,settleTimer=0,expires=0;
 function alignNavigation(){
  if(!navigationTarget||Date.now()>expires){navigationTarget=null;return;}
  const delta=navigationTarget.getBoundingClientRect().top-header.getBoundingClientRect().height-20;
  if(Math.abs(delta)>2){settled=false;window.scrollTo({top:Math.max(0,scrollY+delta),behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});}
 }
 window.addEventListener('scroll',()=>{scheduleSection();clearTimeout(settleTimer);settleTimer=setTimeout(()=>{settled=true;alignNavigation();},140);},{passive:true});markSection();
 new ResizeObserver(()=>{if(settled)alignNavigation();}).observe(document.querySelector('main'));
 for(const type of ['wheel','touchstart','pointerdown','keydown'])window.addEventListener(type,()=>{navigationTarget=null;},{passive:true});
 for(const link of document.querySelectorAll('a[href^="#"]'))link.addEventListener('click',event=>{
  if(event.defaultPrevented||event.button!==0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
  const target=document.getElementById(link.hash.slice(1));if(!target)return;
  event.preventDefault();history.pushState(null,'',link.hash);navigationTarget=target;settled=false;expires=Date.now()+5000;
  const top=Math.max(0,scrollY+target.getBoundingClientRect().top-header.getBoundingClientRect().height-20);
  window.scrollTo({top,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
  scheduleSection();
 });
}

if(document.querySelector('#entry-model'))import('./entry-viewer.js').then(m=>m.mountEntry()).catch(error=>{document.querySelector('#entry-model-status').textContent='The model could not load. Use the native images and downloads below.';console.error(error);});

// Chapter buttons seek without starting playback unexpectedly.
for (const button of document.querySelectorAll('[data-film-seek]')) {
  button.addEventListener('click', () => {
    const film = document.getElementById('cabinet-installation-video');
    if (!film) return;
    film.currentTime = Number(button.dataset.filmSeek);
    for (const sibling of document.querySelectorAll('[data-film-seek]')) sibling.setAttribute('aria-pressed', String(sibling === button));
  });
}

// Review dates and generation dates are distinct. Never infer generation time.
fetch('image-audit.json').then(r=>r.json()).then(audit=>{
 for(const img of document.querySelectorAll('img[src]')){
  const src=img.getAttribute('src');const record=audit.images.find(x=>x.src===src);
  if(!record||img.id==='lightbox-image')continue;
  const note=document.createElement('small');note.className='image-audit-note';
  const reviewed=new Date(record.reviewed_at).toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'});
  note.textContent=(record.status==='current'?'Current design':record.status==='historical'?'Historical study':record.status==='proposed'?'Separate proposal':'Reference image')+' · Reviewed '+reviewed+(record.kind==='imagegen'?' · '+(record.generated_at?'Generated '+new Date(record.generated_at).toLocaleDateString():'Generation date unrecorded'):'');
  note.title=record.scope; const figure=img.closest('figure'); if(figure)figure.append(note); else img.parentElement.insertAdjacentElement('afterend',note);
 }
}).catch(()=>{});

for(const button of document.querySelectorAll('[data-budget-view]'))button.addEventListener('click',()=>{const view=button.dataset.budgetView;for(const b of document.querySelectorAll('[data-budget-view]'))b.setAttribute('aria-pressed',String(b===button));document.querySelector('#budget-category').hidden=view!=='category';document.querySelector('#budget-use').hidden=view!=='use';document.querySelector('.budget-view-description').textContent=view==='category'?'Grouped by material and purchase category.':'Grouped by use in the room. Shared supplies are counted once.';});
