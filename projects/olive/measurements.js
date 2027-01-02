import * as THREE from 'three';
export async function mountMeasurements({el,scene,camera,point,setView,controls}){
 const data=await fetch('assets/ikea-room/measurements.json').then(r=>{if(!r.ok)throw new Error('Measurements unavailable');return r.json()});
 const stage=el.closest('.model-stage'),overlay=document.createElement('div');overlay.className='dimension-overlay';overlay.setAttribute('aria-hidden','true');el.append(overlay);const leaderLayer=document.createElementNS('http://www.w3.org/2000/svg','svg');leaderLayer.classList.add('dimension-leaders');overlay.prepend(leaderLayer);
 const material=new THREE.LineBasicMaterial({color:0x7a5429,depthTest:false,transparent:true,opacity:.9});const layers=new Map(),labels=[];
 for(const d of data.dimensions){
  let layer=layers.get(d.group);if(!layer){layer=new THREE.Group();layers.set(d.group,layer);scene.add(layer)}
  const a=point(...d.a),b=point(...d.b),la=point(...d.lineA),lb=point(...d.lineB),axis=lb.clone().sub(la).normalize();
  const tick=axis.clone().cross(new THREE.Vector3(0,1,0));if(tick.length()<.1)tick.set(1,0,0);tick.normalize().multiplyScalar(.0254*.9);
  const points=[a,la,b,lb,la,lb,la.clone().sub(tick),la.clone().add(tick),lb.clone().sub(tick),lb.clone().add(tick)];
  const line=new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(points),material);line.renderOrder=10;layer.add(line);
  const label=document.createElement('span');label.className='dimension-label';label.textContent=d.label;overlay.append(label);labels.push({group:d.group,anchor:la.clone().add(lb).multiplyScalar(.5),label});
 }
 const summaries={shelves:'12″ clear from the 36″ counter to the lower shelf underside at 48″. Lower shelf top: 50″ AFF; upper underside: 65″; upper top: 67″. Both shelf lengths: 43¼″; depth: 10¼″; thickness: 2″.',cabinets:'Back cases: 78″ (30 + 30 + 18); back counter: 96″. Right cases: 54″ (30 + 24); right counter: 55″. Counter depth: 17″; top: 36″ AFF. White corner fillers close the blind void.',windows:'Both openings: 41 × 52″; casing width: 51″; sill: 25¾″ AFF; casing bottom: 21½″. Back wall after casing: 100″; right wall before casing: 75″. Rail datum: 78″; ceiling: 95″.',room:'Back wall: 169″; right wall: 131″; desk wall: 76″. Both window openings: 41 × 52″; sill: 25¾″ AFF. Rail datum: 78″; ceiling: 95″. The wall above the rail datum is 17″.',desk:'The desktop is 72 × 36″ with a 2″ finished slab and 1″ plan corner radii. Top: 29½″ AFF. Edge: ⅜″ top roundover, ½″ straight edge, ⅛″ lower blend and 5″ underside inset.',bench:'The connected low span is 54½″: 51″ under the window plus a 3½″ fixed transition. Depth: 17″. Platform: 17½″ AFF; cushioned seat: 19½″. Casing bottom: 21½″, leaving 2″ above the cushion.'};
 let current='shelves';
 function select(group){current=group;for(const [g,l]of layers)l.visible=g===group;stage.querySelectorAll('[data-measure-group]').forEach(b=>{const active=b.dataset.measureGroup===group;b.classList.toggle('active',active);b.setAttribute('aria-pressed',String(active))});stage.querySelector('.dimension-summary').textContent=summaries[group];el.dataset.measureGroup=group;setView(group==='room'?'room':group==='desk'?'entry':'cabinet');const mobile=el.clientWidth/el.clientHeight<1;
 if(group==='windows'||group==='bench'||(mobile&&group!=='room')){
  camera.position.copy(point(...(group==='desk'?[153,20,82]:group==='bench'?(mobile?[76,-44,80]:[91,-4,52]):mobile?[78,-60,104]:[64,-12,72])));controls.target.copy(point(...(group==='desk'?[18,88,40]:group==='bench'?[161,32,20]:mobile?[122,100,44]:[106,104,55])));
  const walls=stage.querySelector('#show-walls');walls.checked=false;walls.dispatchEvent(new Event('change'));controls.update();
 }else if(mobile){camera.position.sub(controls.target).multiplyScalar(1.15).add(controls.target);controls.update();}
}
 for(const b of stage.querySelectorAll('[data-measure-group]'))b.addEventListener('click',()=>select(b.dataset.measureGroup));select('shelves');
 el.dataset.dimensionCount=String(data.dimensions.length);
 const v=new THREE.Vector3();
 return ()=>{
  const w=el.clientWidth,h=el.clientHeight,placed=[];leaderLayer.replaceChildren();labels.sort((a,b)=>b.anchor.clone().project(camera).y-a.anchor.clone().project(camera).y);
  for(const {group,anchor,label}of labels){v.copy(anchor).project(camera);const visible=group===current&&v.z>-1&&v.z<1&&Math.abs(v.x)<1.15&&Math.abs(v.y)<1.15;label.hidden=!visible;if(!visible)continue;
   const lw=label.offsetWidth,lh=label.offsetHeight;let x=Math.max(lw/2+5,Math.min(w-lw/2-5,(v.x+1)*w/2)),y=Math.max(lh/2+5,Math.min(h-lh/2-5,(1-v.y)*h/2));
   const ax=(v.x+1)*w/2,ay=(1-v.y)*h/2,base=y;
   for(let n=0;n<12&&placed.some(p=>Math.abs(p.x-x)<(p.w+lw)/2+5&&Math.abs(p.y-y)<(p.h+lh)/2+4);n++)y=Math.max(lh/2+5,Math.min(h-lh/2-5,base+(n%2?-1:1)*Math.ceil((n+1)/2)*(lh+5)));
   if(Math.hypot(x-ax,y-ay)>12){const line=document.createElementNS('http://www.w3.org/2000/svg','line');line.setAttribute('x1',ax);line.setAttribute('y1',ay);line.setAttribute('x2',x);line.setAttribute('y2',y);leaderLayer.append(line);}

   label.style.left=x+'px';label.style.top=Math.min(h-lh/2-5,y)+'px';placed.push({x,y,w:lw,h:lh});
  }
 };
}
