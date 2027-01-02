import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const IN=.0254, $=s=>document.querySelector(s), vec=a=>new THREE.Vector3(a[0]*IN,a[2]*IN,-a[1]*IN);
import {inches} from './construction-units.js';
export async function mountFabrication(el){
 const [data,gltf]=await Promise.all([fetch('assets/cabinet-build/fabrication/parts.json').then(r=>r.json()),new GLTFLoader().loadAsync('assets/cabinet-build/fabrication/fabrication.glb')]);
 const templates=Object.fromEntries(data.templates.map(t=>[t.id,t])),partById=Object.fromEntries(data.parts.map(p=>[p.id,p]));
 const renderer=new THREE.WebGLRenderer({antialias:true});renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.setClearColor('#eeeae2');renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;
 renderer.domElement.tabIndex=0;renderer.domElement.setAttribute('aria-label','Routed cabinet parts. Drag to orbit, scroll to zoom, Home to reset.');renderer.domElement.setAttribute('role','img');
 const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(38,1,.001,100),controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=true;controls.minDistance=.035;controls.maxDistance=25;scene.add(new THREE.HemisphereLight(0xffffff,0x857152,2.5));
 for(const [a,p] of [[[-2,4,3],3],[[3,2,-3],1.5]]){const l=new THREE.DirectionalLight(0xffffff,p);l.position.fromArray(a);scene.add(l);}
 const layer=new THREE.Group();scene.add(layer);const overlay=$('#fab-measurements'),moduleSelect=$('#fab-module'),partSelect=$('#fab-part'),jointSelect=$('#fab-joint');
 const raycaster=new THREE.Raycaster(),pointer=new THREE.Vector2();let pressPoint=null;
 let mode='assembly',module='B1',selected='B1-01-L',joint=3,active,measurements=[],annotations=[],highlight,visible=true;
 const moduleLabel={B1:'B1 · Back / prototype',B2:'B2 · Back / middle',B3:'B3 · Back / corner',R1:'R1 · Right / corner',R2:'R2 · Right / bench end',N1:'N1 · Window bench',E1:'E1 · Earlier entry proposal',OTHER:'Counters, bases & upper shelves'};
 for(const [value,label] of Object.entries(moduleLabel)){const o=new Option(label,value);moduleSelect.add(o);}
 const node=name=>{const o=gltf.scene.getObjectByName(name);if(!o)throw Error('Missing fabrication node '+name);return o;};
 function groupParts(){return data.parts.filter(p=>module==='OTHER'?!p.assembly_group:p.module===module);}
 function populateParts(){partSelect.replaceChildren();for(const p of groupParts())partSelect.add(new Option(p.id+' / '+p.part+' '+p.suffix,p.id));if(!groupParts().some(p=>p.id===selected))selected=groupParts()[0].id;partSelect.value=selected;}
 function populateJoints(){const p=partById[selected];jointSelect.replaceChildren();p.features.forEach((f,i)=>jointSelect.add(new Option(f.name+' · '+(f.kind==='through-notch'?inches(f.u_end_inches-f.u_start_inches)+' high × '+inches(f.v_end_inches-f.v_start_inches)+' rear relief · through stock':inches(f.width_inches)+' × '+inches(f.depth_inches)),i)));joint=Math.min(joint,Math.max(p.features.length-1,0));jointSelect.value=String(joint);jointSelect.disabled=!p.features.length;}
 function measure(a,b,label,color='#304d50',offset=[0,-13]){measurements.push({a:vec(a),b:vec(b),label,color,offset});const g=new THREE.BufferGeometry().setFromPoints([vec(a),vec(b)]);const l=new THREE.Line(g,new THREE.LineBasicMaterial({color,depthTest:false}));l.renderOrder=10;layer.add(l);}
 function dimensions(p,bounds){
  const [L,W,T]=p.dimensions_inches,face=p.inspection_face==='B'?0:T,lower=bounds?.[0]||[0,0,0],upper=bounds?.[1]||[L,W,T];
  if(mode==='board'){measure([0,-1,face],[L,-1,face],inches(L)+' length / U');measure([L+1,0,face],[L+1,W,face],inches(W)+' width / V');measure([L+1,W+1,0],[L+1,W+1,T],inches(T)+' stock');}
  const f=p.features[joint];if(!f)return;
  if(mode==='joint'){
   const isU=f.width_axis==='u',z=f.face==='A'?T:0, floor=f.face==='A'?T-f.depth_inches:f.depth_inches;
   const a=isU?[f.u_start_inches,lower[1],z]:[upper[0],f.v_start_inches,z],b=isU?[f.u_end_inches,lower[1],z]:[upper[0],f.v_end_inches,z];
   if(f.kind==='through-notch'){measure([f.u_start_inches,f.v_start_inches,z],[f.u_end_inches,f.v_start_inches,z],inches(f.u_end_inches-f.u_start_inches)+' high','#304d50',[-22,-24]);measure([f.u_start_inches,f.v_start_inches,z],[f.u_start_inches,f.v_end_inches,z],inches(f.v_end_inches-f.v_start_inches)+' rear relief','#876329',[56,10]);measure([f.u_end_inches,f.v_start_inches,0],[f.u_end_inches,f.v_start_inches,T],inches(T)+' through stock','#304d50',[50,36]);}else{measure(a,b,inches(f.width_inches)+' wide','#304d50',[-22,-24]);measure(b,[b[0],b[1],floor],inches(f.depth_inches)+' deep','#876329',[56,10]);}
  }else{
   const edges=new THREE.EdgesGeometry(new THREE.BoxGeometry((f.hi[0]-f.lo[0])*IN,(f.hi[2]-f.lo[2])*IN,(f.hi[1]-f.lo[1])*IN));highlight=new THREE.LineSegments(edges,new THREE.LineBasicMaterial({color:'#765024',depthTest:false}));highlight.position.copy(vec(f.lo.map((v,i)=>(v+f.hi[i])/2)));highlight.renderOrder=8;layer.add(highlight);
  }
 }
 function clear(){for(const o of [...layer.children]){layer.remove(o);if(o.isLine||o.isLineSegments){o.geometry.dispose();o.material.dispose();}}measurements=[];annotations=[];highlight=null;}
 function frame(){if(!active)return;const box=new THREE.Box3().setFromObject(active),center=box.getCenter(new THREE.Vector3()),size=box.getSize(new THREE.Vector3()),radius=size.length()/2;const angle=Math.min(THREE.MathUtils.degToRad(camera.fov)/2,Math.atan(Math.tan(THREE.MathUtils.degToRad(camera.fov)/2)*camera.aspect));const distance=radius/Math.sin(angle)*1.38;
  const p=partById[selected],f=p.features[joint];const direction=(mode==='board'||mode==='joint')?new THREE.Vector3(.28,(mode==='joint'?f?.face:p.inspection_face)==='B'?-1.5:1.5,1.1):new THREE.Vector3(1.2,.95,1.7);
  camera.position.copy(center).add(direction.normalize().multiplyScalar(distance));camera.near=Math.max(radius/500,.001);camera.far=Math.max(distance*10,10);camera.updateProjectionMatrix();controls.target.copy(center);controls.update();
 }
 function text(el,s){el.textContent=s;}
 function details(){const p=partById[selected],t=templates[p.template];text($('#fab-part-title'),p.id+' / '+p.part);text($('#fab-size'),p.dimensions_inches.map(inches).join(' × '));text($('#fab-core'),'Core blank: '+p.core_dimensions_inches.map(inches).join(' × '));text($('#fab-grain'),p.datum_note+' Grain: '+(p.grain||'along length')+'.');
  const body=$('#routing-rows');body.replaceChildren();for(const [i,f] of p.features.entries()){
   const tr=document.createElement('tr');for(const value of [f.name+' / face '+f.face,inches(f.width_inches),inches(f.depth_inches),inches(f.u_start_inches)+' → '+inches(f.u_end_inches),inches(f.v_start_inches)+' → '+inches(f.v_end_inches)]){const td=document.createElement('td');td.textContent=value;tr.append(td);}
   const td=document.createElement('td'),b=document.createElement('button');b.className='text-link';b.textContent='Inspect joint';b.addEventListener('click',()=>{joint=i;mode='joint';update();});td.append(b);tr.append(td);body.append(tr);
  }
  $('#routing-table').hidden=!p.features.length;$('#fab-unmachined').hidden=!!p.features.length;
  text($('#fab-unmachined'),p.material==='solid-oak'?'Unrouted solid-oak blank. Concealed carriers, anchors and light channels determine bores; this earlier upper blank is superseded by the floating shelf study.':'Unrouted blank. Hardware bores and site-fit cuts are specified after selecting the hardware and measuring actual stock.');
  const f=p.features[joint];text($('#fab-datum'),f?(f.kind==='through-notch'?'Through-cut: '+inches(f.u_end_inches-f.u_start_inches)+' high × '+inches(f.v_end_inches-f.v_start_inches)+' rear relief; '+inches(p.dimensions_inches[2])+' stock. ':'')+f.datum:'');text($('#fab-slice'),mode==='joint'?'This is a finite section cut from the actual machined Blender board, shown at its true proportions.':'Teal surfaces are the floors and walls of actual routed cuts. Oak edging is modeled separately from the plywood core.');
 }
 function update(){if(module==='OTHER'&&(mode==='assembly'||mode==='exploded'))mode='board';populateParts();populateJoints();if(mode==='joint'&&!partById[selected].features.length)mode='board';clear();const p=partById[selected],t=templates[p.template];
  if(mode==='assembly'||mode==='exploded'){
   active=node('MODULE__'+module).clone(true);active.position.set(0,0,0);layer.add(active);const explosion=mode==='exploded'?Number($('#fab-explode').value)/100:0;for(const pp of groupParts()){
    const o=active.getObjectByName(pp.node);if(!o)continue;o.userData.physicalId=pp.id;o.position.add(vec(pp.explode_inches).multiplyScalar(explosion));const front=['Door','Bench door','Drawer face'].includes(pp.part);o.visible=$('#fab-fronts').checked||!front;
    if(o.visible&&mode==='exploded'){const b=new THREE.Box3().setFromObject(o);annotations.push({p:b.getCenter(new THREE.Vector3()),label:pp.id});}
   }
   const selectedObject=active.getObjectByName(p.node);if(selectedObject&&selectedObject.visible){const box=new THREE.BoxHelper(selectedObject,0x476f70);box.material.depthTest=false;box.renderOrder=7;layer.add(box);}
   const m=data.modules.find(m=>m.id===module);if(mode==='assembly'){measure([-m.w/2,-1,0],[m.w/2,-1,0],inches(m.w)+' W');measure([m.w/2+1,0,0],[m.w/2+1,0,m.h],inches(m.h)+' H');measure([-m.w/2-1,0,0],[-m.w/2-1,m.d,0],inches(m.d)+' D');}
  }else{const key=mode==='joint'?t.sections[joint].node:t.node;active=node(key).clone(true);layer.add(active);dimensions(p,mode==='joint'?t.sections[joint].bounds_inches:null);}
  el.dataset.mode=mode;document.dispatchEvent(new CustomEvent('fab-part-change',{detail:{id:selected,module,mode}}));el.dataset.part=selected;el.dataset.joint=String(joint);el.dataset.module=module;details();frame();
  renderer.render(scene,camera);drawOverlay();
  const ret=$('#fab-return-unit');if(ret)ret.hidden=!p.assembly_group||['assembly','exploded'].includes(mode);
  document.querySelectorAll('[data-fab-mode]').forEach(b=>{b.disabled=(module==='OTHER'&&['assembly','exploded'].includes(b.dataset.fabMode))||(b.dataset.fabMode==='joint'&&!p.features.length);const on=b.dataset.fabMode===mode;b.classList.toggle('active',on);b.setAttribute('aria-pressed',String(on));});$('#fab-explode-label').hidden=mode!=='exploded';$('#fab-labels-label').hidden=mode!=='exploded';$('#fab-fronts-label').hidden=!['assembly','exploded'].includes(mode);$('#fab-joint-label').hidden=mode!=='joint';$('#fab-caption').textContent=mode==='assembly'?module+' / assembled case · nominal fit':mode==='exploded'?module+' / controlled exploded view · drag the spread slider':mode==='board'?selected+' / full board · '+p.inspection_face+' face toward camera':selected+' / '+p.features[joint].name+' · face '+p.features[joint].face;
 }
 const ns='http://www.w3.org/2000/svg';function svg(tag,attrs){const o=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))o.setAttribute(k,v);overlay.append(o);return o;}
 function drawOverlay(){overlay.replaceChildren();const w=el.clientWidth,h=el.clientHeight;overlay.setAttribute('viewBox',`0 0 ${w} ${h}`);
  function point(p){const v=p.clone().project(camera);return [(v.x/2+.5)*w,(-v.y/2+.5)*h,v.z];}
  const labels=[];for(const {a,b,label,color,offset} of measurements){const p=point(a),q=point(b);if(p[2]>1||q[2]>1)continue;svg('line',{x1:p[0],y1:p[1],x2:q[0],y2:q[1],stroke:color,'stroke-width':1.4});const dx=q[0]-p[0],dy=q[1]-p[1],len=Math.hypot(dx,dy)||1;for(const e of [p,q])svg('line',{x1:e[0]-dy/len*5,y1:e[1]+dx/len*5,x2:e[0]+dy/len*5,y2:e[1]-dx/len*5,stroke:color,'stroke-width':1.4});const x=Math.max(65,Math.min(w-65,(p[0]+q[0])/2+offset[0]));let y=Math.max(22,Math.min(h-18,(p[1]+q[1])/2+offset[1]));const half=label.length*3.5;while(labels.some(l=>Math.abs(y-l.y)<19&&Math.abs(x-l.x)<half+l.half+8)&&y<h-40)y+=21;labels.push({x,y,half});if(offset[0])svg('line',{x1:(p[0]+q[0])/2,y1:(p[1]+q[1])/2,x2:x,y2:y-5,stroke:color,'stroke-width':.8,'stroke-dasharray':'2 3'});const t=svg('text',{x,y,'text-anchor':'middle',fill:color,'font-size':13,'font-family':'system-ui','paint-order':'stroke',stroke:'#eeeae2','stroke-width':5,'stroke-linejoin':'round'});t.textContent=label;}
  if($('#fab-labels').checked)for(const a of annotations){const p=point(a.p);if(p[2]>1)continue;const t=svg('text',{x:p[0],y:p[1],'text-anchor':'middle',fill:'#314033','font-size':10,'font-family':'system-ui','paint-order':'stroke',stroke:'#eeeae2','stroke-width':4});t.textContent=a.label;}
 }
 document.querySelectorAll('[data-fab-mode],#fab-module,#fab-part,#fab-joint').forEach(b=>b.disabled=false);
 moduleSelect.addEventListener('change',()=>{module=moduleSelect.value;joint=0;update();});partSelect.addEventListener('change',()=>{selected=partSelect.value;joint=0;mode='board';update();});jointSelect.addEventListener('change',()=>{joint=Number(jointSelect.value);update();});
 document.querySelectorAll('[data-fab-mode]').forEach(b=>b.addEventListener('click',()=>{mode=b.dataset.fabMode;update();}));$('#fab-explode').addEventListener('input',update);$('#fab-fronts').addEventListener('change',update);$('#fab-reset').addEventListener('click',frame);renderer.domElement.addEventListener('keydown',e=>{if(e.key==='Home'){frame();e.preventDefault();}});
 new ResizeObserver(()=>{renderer.setSize(el.clientWidth,el.clientHeight);camera.aspect=el.clientWidth/el.clientHeight;camera.updateProjectionMatrix();frame();}).observe(el);
 controls.addEventListener('change',()=>{renderer.render(scene,camera);drawOverlay();});
 el.prepend(renderer.domElement);$('#fab-poster').hidden=true;$('#fab-loading').hidden=true;el.dataset.ready='true';new IntersectionObserver(es=>visible=es[0].isIntersecting).observe(el);renderer.setAnimationLoop(()=>{if(visible){controls.update();renderer.render(scene,camera);drawOverlay();}});populateParts();update();
 function inspect(id,scroll=true){const p=partById[id];if(!p)return;module=p.assembly_group?p.module:'OTHER';moduleSelect.value=module;selected=id;joint=0;mode='board';update();if(scroll)el.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'center'});}
 const returnButton=$('#fab-return-unit');returnButton?.addEventListener('click',()=>{mode='assembly';update();});
 renderer.domElement.addEventListener('pointerdown',e=>{pressPoint=[e.clientX,e.clientY];});
 renderer.domElement.addEventListener('pointerup',e=>{if(!pressPoint)return;const moved=Math.hypot(e.clientX-pressPoint[0],e.clientY-pressPoint[1]);pressPoint=null;if(moved>5||!['assembly','exploded'].includes(mode))return;const rect=renderer.domElement.getBoundingClientRect();pointer.set((e.clientX-rect.left)/rect.width*2-1,-(e.clientY-rect.top)/rect.height*2+1);raycaster.setFromCamera(pointer,camera);for(const hit of raycaster.intersectObjects(active.children,true)){let o=hit.object;while(o&&!o.userData.physicalId)o=o.parent;if(o?.userData.physicalId){let visible=true;for(let p=hit.object;p;p=p.parent)if(!p.visible)visible=false;if(visible){inspect(o.userData.physicalId,false);break;}}}});
 return {inspect};
}
