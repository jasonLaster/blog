import {inches} from './construction-units.js';
import {mountBuilderWorkspace} from './builder-workspace.js';
export async function mountBuild(){
 document.querySelectorAll('[data-construction-image]').forEach(b=>b.addEventListener('click',()=>{const key=b.dataset.constructionImage,img=document.querySelector('#lightbox-image');document.querySelector('#lightbox-title').textContent=key.replaceAll('-',' ')+' / Native Blender';img.src='assets/cabinet-build/fabrication/'+key+'.webp';img.alt=b.querySelector('img').alt;document.querySelector('#lightbox-caption').textContent=b.closest('figure').querySelector('figcaption').textContent;document.querySelector('#lightbox-download').href=img.src;document.querySelector('#lightbox').showModal();document.body.style.overflow='hidden';}));
 const [data,boardData]=await Promise.all([fetch('assets/cabinet-build/cut_list.json').then(r=>r.json()),fetch('assets/cabinet-build/fabrication/parts.json').then(r=>r.json())]);
 const workspace=await mountBuilderWorkspace(boardData);
 function ensureFabrication(){return Promise.resolve(workspace);}
 const body=document.querySelector('#cut-rows'),count=document.querySelector('#cut-count'),more=document.querySelector('#more-cuts');
 let run='all',category='all',expanded=false;
 const stock={ 'oak-ply':'Oak plywood','back-ply':'Back / bottom plywood','drawer-ply':'Drawer plywood','utility-ply':'Utility plywood','solid-oak':'Solid oak'};
 function cell(row,s,cls){const td=document.createElement('td');td.textContent=s;if(cls)td.className=cls;row.append(td);return td;}
 function render(){
  const parts=data.parts.filter(p=>((run==='all'&&!['entry','upper'].includes(p.run))||p.run===run)&&(category==='all'||p.category===category));
  body.replaceChildren();for(const p of (expanded?parts:parts.slice(0,14))){const tr=document.createElement('tr');
   const title=cell(tr,p.id+' / '+p.part);const sub=document.createElement('small');sub.textContent=p.edge_band==='None'?p.grain:p.grain+' · Edge '+p.edge_band;title.append(sub);const inspect=document.createElement('button');inspect.className='text-link inspect-cut';inspect.textContent='Inspect this board in 3D';inspect.addEventListener('click',async()=>{try{(await ensureFabrication()).inspect(p.physical_part_ids[0]);}catch{}});title.append(inspect);
   cell(tr,String(p.qty));cell(tr,inches(p.thickness)+' '+stock[p.material]);cell(tr,p.finished_length_label+' × '+p.finished_width_label);cell(tr,p.core_length_label+' × '+p.core_width_label,'core-cut');
   const routing=p.routing?.find(x=>x.features.length)?.features;const summary=routing?routing.map(f=>f.name+' '+(f.kind==='through-notch'?inches(f.u_end_inches-f.u_start_inches)+' high × '+inches(f.v_end_inches-f.v_start_inches)+' rear relief × '+inches(f.depth_inches)+' through stock':inches(f.width_inches)+' wide × '+inches(f.depth_inches)+' deep')).join('; ')+'. Exact positions in the 3D inspector.':p.joinery;const note=cell(tr,summary);if(p.status!=='Nominal proposal'){const badge=document.createElement('small');badge.className='fit-badge';badge.textContent=p.status;note.append(badge);}body.append(tr);
  }
  count.textContent=parts.length+' labeled rows · '+parts.reduce((a,p)=>a+p.qty,0)+' pieces'+(!expanded&&parts.length>14?' · Showing first 14 rows':'');more.hidden=parts.length<=14;more.textContent=expanded?'Show fewer cuts':'Show all matching cuts';
 }
 document.querySelectorAll('[data-cut-run]').forEach(b=>b.addEventListener('click',()=>{run=b.dataset.cutRun;expanded=false;document.querySelectorAll('[data-cut-run]').forEach(x=>{const on=x===b;x.classList.toggle('active',on);x.setAttribute('aria-pressed',String(on));});render();}));
 document.querySelector('#cut-category').addEventListener('change',e=>{category=e.target.value;expanded=false;render();});more.addEventListener('click',()=>{expanded=!expanded;render();});render();
}
