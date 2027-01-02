import test from 'node:test';
import assert from 'node:assert/strict';
import {PerspectiveCamera,Vector3,TOUCH} from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {mountNavigation} from './navigation.js';

function setup(plan=false){
 const listeners={};
 const canvas={clientHeight:570,clientWidth:1100,addEventListener(type,fn){listeners[type]=fn;},removeEventListener(){}};
 const camera=new PerspectiveCamera(49,1100/570,.02,80);
 camera.position.set(3,1.5,4);
 if(plan){camera.up.set(0,0,-1);camera.position.set(0,7,0);}
 const controls=new OrbitControls(camera,null);controls.domElement=canvas;controls.target.set(0,0,0);controls.screenSpacePanning=plan;controls.update();
 const root={dataset:{},querySelectorAll:()=>[],querySelector:()=>null};
 return {camera,controls,listeners,nav:mountNavigation({controls,camera,canvas,root})};
}
function wheel(x,y,other={}){return {deltaX:x,deltaY:y,deltaMode:0,ctrlKey:false,metaKey:false,shiftKey:false,preventDefault(){this.prevented=true;},stopImmediatePropagation(){this.stopped=true;},...other};}
function near(a,b){assert.ok(a.distanceTo(b)<1e-9,`${a.toArray()} != ${b.toArray()}`);}

test('forward and sideways pan translate camera and target equally on the floor',()=>{
 const {camera,controls,nav}=setup();const start=camera.position.clone(),target=controls.target.clone(),direction=camera.getWorldDirection(new Vector3());
 const e=wheel(80,60);nav.wheel(e);
 const displacement=camera.position.clone().sub(start);assert.ok(displacement.length()>.1);assert.ok(Math.abs(displacement.y)<1e-9);
 near(displacement,controls.target.clone().sub(target));near(direction,camera.getWorldDirection(new Vector3()));assert.ok(e.prevented&&e.stopped);
 nav.wheel(wheel(-80,-60));near(camera.position,start);near(controls.target,target);
});
test('line scroll and pixel scroll have the same movement after normalization',()=>{
 const a=setup(),b=setup();a.nav.wheel(wheel(2,3,{deltaMode:1}));b.nav.wheel(wheel(32,48));near(a.camera.position,b.camera.position);
});
test('top-view panning stays in the horizontal plan',()=>{
 const {camera,controls,nav}=setup(true);const y=camera.position.y,target=controls.target.clone();nav.wheel(wheel(90,75));assert.ok(Math.abs(camera.position.y-y)<1e-9);assert.ok(Math.abs(controls.target.y-target.y)<1e-9);assert.ok(controls.target.clone().sub(target).length()>.1);
});
test('pinch and modified scroll are left to the native zoom handler',()=>{
 for(const key of ['ctrlKey','metaKey']){const {camera,nav}=setup();const start=camera.position.clone();const e=wheel(0,60,{[key]:true});nav.wheel(e);near(start,camera.position);assert.equal(e.prevented,undefined);assert.equal(e.stopped,undefined);}
});
test('Orbit mode restores normal wheel zoom handling',()=>{
 const {camera,nav}=setup();nav.setMode('orbit');const start=camera.position.clone(),e=wheel(0,50);nav.wheel(e);near(camera.position,start);assert.equal(e.stopped,undefined);
});

test('one finger orbits and two pan and zoom in either mouse mode',()=>{
 const {controls,nav}=setup();
 for(const mode of ['pan','orbit','pan']){
  nav.setMode(mode);
  assert.equal(controls.touches.ONE,TOUCH.ROTATE);
  assert.equal(controls.touches.TWO,TOUCH.DOLLY_PAN);
 }
});

test('paired touches rotate around the target without changing distance or tilt',()=>{
 const {controls,listeners}=setup();
 const touch=(type,angle,shift=0,r=60)=>{
  const targetTouches=[-1,1].map((d,identifier)=>({identifier,clientX:shift+d*r*Math.cos(angle),clientY:d*r*Math.sin(angle)}));
  listeners[type]({type,targetTouches:type==='touchmove'?targetTouches.reverse():targetTouches});
 };
 const start=controls.getAzimuthalAngle(),tilt=controls.getPolarAngle(),radius=controls.getDistance();
 touch('touchstart',3);
 touch('touchmove',3.01,40,90);
 assert.equal(controls.getAzimuthalAngle(),start);
 touch('touchmove',3.5,60,100);
 assert.ok(Math.abs(controls.getAzimuthalAngle()-start-.5)<1e-8);
 assert.ok(Math.abs(controls.getDistance()-radius)<1e-8);
 assert.ok(Math.abs(controls.getPolarAngle()-tilt)<1e-8);
 near(controls.target,new Vector3());
 listeners.touchcancel({type:'touchcancel',targetTouches:[]});
 touch('touchstart',0);
 touch('touchmove',0,50);
 assert.ok(Math.abs(controls.getAzimuthalAngle()-start-.5)<1e-8);
});
