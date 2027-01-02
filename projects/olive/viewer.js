import {mountRoomFullscreen} from './room-fullscreen.js';
import * as THREE from 'three';
import {mountMeasurements} from './measurements.js';
import {mountNavigation} from './navigation.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
export async function mountViewer(el){
 const renderer=new THREE.WebGLRenderer({antialias:true,alpha:false});renderer.setPixelRatio(Math.min(devicePixelRatio,2));
 renderer.setClearColor('#e9e5db');renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.0;
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFShadowMap;
 renderer.domElement.setAttribute('aria-label','Office model. One finger orbits, two fingers drag to pan, twist to rotate or pinch to zoom. Mouse drag uses the selected mode.');renderer.domElement.setAttribute('role','img');renderer.domElement.tabIndex=0;
 const scene=new THREE.Scene();const pmrem=new THREE.PMREMGenerator(renderer);const envRoom=new RoomEnvironment();const env=pmrem.fromScene(envRoom,.04);scene.environment=env.texture;scene.environmentIntensity=.5;envRoom.dispose();pmrem.dispose();const camera=new THREE.PerspectiveCamera(49,1,.02,80);
 const controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=true;controls.dampingFactor=.09;controls.minDistance=.45;controls.maxDistance=16;controls.maxPolarAngle=Math.PI*.92;
 mountNavigation({controls,camera,canvas:renderer.domElement,root:el.closest('.model-stage')});
 scene.add(new THREE.HemisphereLight(0xffffff,0x756446,1.2));
 const sun=new THREE.DirectionalLight(0xfff2db,2.2);sun.position.set(3,7,1);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.camera.left=-7;sun.shadow.camera.right=7;sun.shadow.camera.top=7;sun.shadow.camera.bottom=-7;sun.shadow.bias=-.0004;sun.shadow.normalBias=.015;scene.add(sun);
 const fill=new THREE.DirectionalLight(0xcddbea,.7);fill.position.set(-4,3,-5);scene.add(fill);
 const gltf=await new GLTFLoader().loadAsync('assets/office.glb?v=cream-desk-no-entry-20261004');const room=gltf.scene;scene.add(room);
 const front=[],wallArt=[],roof=[],ceilingFixture=[],motion=[];let meshes=0;
 room.traverse(o=>{
  const key=o.name.toLowerCase().replace(/[^a-z0-9]/g,'');
  if(key.startsWith('frontentrance')||key.startsWith('entranceangle'))front.push(o);
  if(key.startsWith('entryartwork')||key.startsWith('entryswitch'))wallArt.push(o);
  if(key.includes('roomceiling'))roof.push(o);
  if(key.startsWith('lightingceiling'))ceilingFixture.push(o);
  if(o.userData.interactive_type)motion.push({node:o,type:o.userData.interactive_type,q:o.quaternion.clone(),p:o.position.clone()});
  if(o.isMesh){meshes++;o.castShadow=true;o.receiveShadow=true;const ms=Array.isArray(o.material)?o.material:[o.material];for(const m of ms){if(m.name.includes('window glass')){m.transparent=true;m.opacity=.18;m.depthWrite=false;m.color.set('#ccd8d3');}}}
 });
 const ceilingCheck=document.querySelector('#show-ceiling');
 function enclosure(show){roof.forEach(o=>o.visible=show);ceilingCheck.checked=show;el.dataset.ceilingVisible=String(show);}
 enclosure(false);
 const doorControl=document.querySelector('#room-doors'),drawerControl=document.querySelector('#room-drawers');
 function moveCabinetry(){for(const m of motion){if(m.type==='door'){const r=new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0),Number(m.node.userData.open_angle_radians)*Number(doorControl.value)/100);m.node.quaternion.copy(m.q).multiply(r);}else m.node.position.copy(m.p).add(new THREE.Vector3(0,0,Number(m.node.userData.web_open_translation_z_meters)*Number(drawerControl?.value || 0)/100));}el.dataset.interactiveNodes=String(motion.length);}
 doorControl.addEventListener('input',moveCabinetry);drawerControl?.addEventListener('input',moveCabinetry);moveCabinetry();
 const fixtureCheck=document.querySelector('#show-ceiling-light');const showFixture=()=>{ceilingFixture.forEach(o=>o.visible=fixtureCheck.checked);el.dataset.ceilingFixtureVisible=String(fixtureCheck.checked);};showFixture();fixtureCheck.addEventListener('change',showFixture);
 const check=document.querySelector('#show-walls');
 function walls(show){front.forEach(o=>o.visible=show);wallArt.forEach(o=>o.visible=show);check.checked=show;}
 const inch=.0254;const point=(x,y,z)=>new THREE.Vector3(x*inch,z*inch,-y*inch);
 const presets={room:{p:point(237,-160,185),t:point(83,67,30),walls:false},entry:{p:point(112,112,65),t:point(12,58,44),walls:true},cabinet:{p:point(38,14,64),t:point(116,98,37),walls:true},plan:{p:point(84,65,285),t:point(84,65,0),walls:false},lighting:{p:point(118,8,49),t:point(78,87,61),walls:true}};
 let current='room';
 function setView(key){current=key;const v=presets[key];camera.up.set(...(key==='plan'?[0,0,-1]:[0,1,0]));controls.screenSpacePanning=key==='plan';camera.fov=key==='lighting'?74:49;camera.updateProjectionMatrix();camera.position.copy(v.p);controls.target.copy(v.t);walls(v.walls);if(key==='lighting'){enclosure(true);fixtureCheck.checked=true;showFixture();}else if(key==='room'||key==='plan'){enclosure(false);}el.dataset.cameraView=key;controls.update();document.querySelectorAll('[data-view]').forEach(b=>{const selected=b.dataset.view===key;b.classList.toggle('active',selected);b.setAttribute('aria-pressed',String(selected));});}
 ceilingCheck.addEventListener('change',()=>{if(ceilingCheck.checked&&(current==='room'||current==='plan'))setView('lighting');else enclosure(ceilingCheck.checked);});
 check.addEventListener('change',()=>walls(check.checked));
 document.querySelectorAll('[data-view]').forEach(b=>b.addEventListener('click',()=>setView(b.dataset.view)));
 document.querySelector('#reset-view').addEventListener('click',()=>setView(current));
 const ro=new ResizeObserver(()=>{const w=el.clientWidth,h=el.clientHeight;if(!w||!h)return;renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();});ro.observe(el);
 el.appendChild(renderer.domElement);mountRoomFullscreen(el);el.querySelector('.model-poster').hidden=true;document.querySelector('#model-status').hidden=true;
 setView('room');el.dataset.ready='true';el.dataset.meshes=String(meshes);
 let updateDimensions=()=>{};if(el.dataset.measured==='true'){updateDimensions=await mountMeasurements({el,scene,camera,point,setView,controls});updateDimensions();}
 let inView=true;new IntersectionObserver(es=>inView=es[0].isIntersecting).observe(el);
 renderer.setAnimationLoop(()=>{if(inView){controls.update();updateDimensions();renderer.render(scene,camera);}});
 renderer.domElement.addEventListener('keydown',e=>{if(e.key==='Home'){setView(current);e.preventDefault();}if(e.key==='+'||e.key==='='){camera.position.sub(controls.target).multiplyScalar(.9).add(controls.target);controls.update();e.preventDefault();}if(e.key==='-'){camera.position.sub(controls.target).multiplyScalar(1.1).add(controls.target);controls.update();e.preventDefault();}});
}
