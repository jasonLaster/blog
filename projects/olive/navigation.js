import {MOUSE, TOUCH} from 'three';

// macOS three-finger drag supplies the primary-button drag stream.
// Browsers do not expose the finger count of a trackpad wheel gesture.
export function mountNavigation({controls, camera, canvas, root}) {
 // Touch gestures stay available even if a mouse or trackpad changes mode.
 controls.touches.ONE=TOUCH.ROTATE;
 controls.touches.TWO=TOUCH.DOLLY_PAN;
 // Use the paired touch sample so a parallel drag never looks like two
 // separate rotations as the browser dispatches each pointer move.
 let angle=null;
 function twist({type,targetTouches}){
  if(type!=='touchmove')angle=null;
  if(targetTouches.length!==2||!controls.enabled||!controls.enableRotate){
   angle=null;
   return;
  }
  const [a,b]=Array.from(targetTouches).sort((a,b)=>a.identifier-b.identifier);
  const x=b.clientX-a.clientX,y=b.clientY-a.clientY;
  if(Math.hypot(x,y)<20){angle=null;return;}
  const next=Math.atan2(y,x);
  if(angle!==null){
   const delta=Math.atan2(Math.sin(next-angle),Math.cos(next-angle));
   // Accumulate small turns but ignore normal fingertip jitter.
   if(Math.abs(delta)<.025)return;
   controls.rotateLeft(-delta);
  }
  angle=next;
 }
 for(const type of ['touchstart','touchmove','touchend','touchcancel']){
  canvas.addEventListener(type,twist,{passive:true});
 }
 let mode='pan';
 const buttons=root.querySelectorAll('[data-navigation]');
 function record(){
  root.dataset.cameraPosition=JSON.stringify(camera.position.toArray());
  root.dataset.cameraTarget=JSON.stringify(controls.target.toArray());
 }
 function setMode(next){
  mode=next;
  controls.mouseButtons.LEFT=mode==='pan'?MOUSE.PAN:MOUSE.ROTATE;
  root.dataset.navigationMode=mode;
  for(const button of buttons){const active=button.dataset.navigation===mode;button.classList.toggle('active',active);button.setAttribute('aria-pressed',String(active));}
  const help=root.querySelector('.model-help');
  if(help)help.textContent=mode==='pan'?'Drag or scroll to pan · Pinch to zoom':'Drag to orbit · Scroll or pinch to zoom';
 }
 function wheel(event){
  if(mode!=='pan'||event.ctrlKey||event.metaKey||!controls.enabled)return;
  const unit=event.deltaMode===1?16:event.deltaMode===2?canvas.clientHeight:1;
  let x=event.deltaX*unit, y=event.deltaY*unit;
  if(event.shiftKey&&!x){x=y;y=0;}
  event.preventDefault();event.stopImmediatePropagation();
  controls.pan(x,y);
 }
 for(const button of buttons)button.addEventListener('click',()=>setMode(button.dataset.navigation));
 canvas.addEventListener('wheel',wheel,{capture:true,passive:false});
 controls.addEventListener('change',record);
 controls.listenToKeyEvents(canvas);
 setMode('pan');record();
 return {setMode,wheel};
}
