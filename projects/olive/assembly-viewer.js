import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
export async function mountAssembly(el){
 const renderer=new THREE.WebGLRenderer({antialias:true});renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.setClearColor('#ede7dc');renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.05;
 renderer.domElement.tabIndex=0;renderer.domElement.setAttribute('role','img');renderer.domElement.setAttribute('aria-label','Individual furniture model: drag to orbit and scroll to zoom');
 const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(40,1,.02,60),controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=true;controls.minDistance=.3;controls.maxDistance=12;
 scene.add(new THREE.HemisphereLight(0xffffff,0x806747,2.2));for(const [x,y,z,power] of [[-3,5,5,3],[4,3,-2,1.2]]){const l=new THREE.DirectionalLight(0xfff1dc,power);l.position.set(x,y,z);scene.add(l);}
 const {scene:model}=await new GLTFLoader().loadAsync('assets/earlier-custom-office.glb?v=fbb280daff28');const units={};const normalize=s=>s.toLowerCase().replace(/[^a-z0-9]/g,'');
 model.traverse(o=>{const name=normalize(o.name);if(name==='buildunitbackwallsideboard')units.back=o;if(name==='buildunitrightwallsideboard')units.right=o;if(name==='buildunitwindowbenchandjoininginfill')units.bench=o;});
 if(Object.keys(units).length!==3)throw Error('Missing furniture build unit');
 // Reparent the already exported build units without the room shell.
 for(const u of Object.values(units)){scene.attach(u);u.visible=false;}
 const captions={back:'Back sideboard · B1–B3 plus shared corner support · 94″ counter.',right:'Right sideboard · R1–R2 · 53″ physical return top, 72″ composition with corner.',bench:'Window bench · N1 plus 2″ low bridge · Four doors, no drawers.'};
 let current='back';
 function setUnit(key){current=key;for(const [k,u] of Object.entries(units))u.visible=k===key;
  const box=new THREE.Box3().setFromObject(units[key]),center=box.getCenter(new THREE.Vector3()),size=box.getSize(new THREE.Vector3());
  const vfov=THREE.MathUtils.degToRad(camera.fov),hfov=2*Math.atan(Math.tan(vfov/2)*camera.aspect);const distance=Math.max(size.length()/2/Math.sin(vfov/2),size.length()/2/Math.sin(hfov/2))*1.1;
  camera.position.copy(center).add(new THREE.Vector3(key==='back'?1:-1.6,.9,1.8).normalize().multiplyScalar(distance));controls.target.copy(center);controls.update();
  document.querySelector('#assembly-caption').textContent=captions[key]+' Drag to orbit, scroll to zoom.';el.dataset.unit=key;
  document.querySelectorAll('.assembly-stage [data-assembly]').forEach(b=>{const on=b.dataset.assembly===key;b.classList.toggle('active',on);b.setAttribute('aria-pressed',String(on));});
 }
 const ro=new ResizeObserver(()=>{renderer.setSize(el.clientWidth,el.clientHeight);camera.aspect=el.clientWidth/el.clientHeight;camera.updateProjectionMatrix();setUnit(current);});ro.observe(el);
 el.append(renderer.domElement);el.querySelector('.assembly-poster').hidden=true;document.querySelector('#assembly-status').hidden=true;el.dataset.ready='true';
 document.querySelector('#reset-assembly').addEventListener('click',()=>setUnit(current));renderer.domElement.addEventListener('keydown',e=>{if(e.key==='Home'){setUnit(current);e.preventDefault();}if(['+','=','-'].includes(e.key)){camera.position.sub(controls.target).multiplyScalar(e.key==='-'?1.1:.9).add(controls.target);controls.update();e.preventDefault();}});
 let visible=true;new IntersectionObserver(es=>visible=es[0].isIntersecting).observe(el);renderer.setAnimationLoop(()=>{if(visible){controls.update();renderer.render(scene,camera);}});setUnit('back');return {setUnit};
}
