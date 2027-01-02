const {spawnSync}=require('node:child_process');
const {checks}=require('./browser.cjs');
const path=require('node:path'),assert=require('node:assert/strict');
const keys=[];
for(const elevation of [1.65,2.47,1.05]){
 const angles=elevation===1.65?[-180,-165,-150,-135,-120,-105,-90,-75,-60,-45,-30,-18,-12,-9,0,9,12,18,30,45,60,75,90,105,120,135,150,165]:[-180,-149,-90,-45,-18,-9,0,9,18,45,90,144];
 for(const angle of angles){
    keys.push('sweep'+elevation+'-'+angle+',navy,overcast,'+angle+','+elevation+',1,0,0,480,360');
 }
}
const res=spawnSync(process.execPath,['tools/views.cjs',...keys],{encoding:'utf8',stdio:['ignore','pipe','inherit']});
assert.equal(res.status,0);
const samples=res.stdout.trim().split('\n').filter(l=>l.startsWith('sweep'));
assert.equal(samples.length,keys.length);
assert(samples.every(l=>l.endsWith(',0]')),'WebGL error while orbiting');
console.log('Views',keys.length,'passed');
for(const elevation of [1.65,2.47,1.05]){
 const rows=keys.filter(k=>k.startsWith('sweep'+elevation)).map(item=>path.join(checks,item.split(',')[0]+'.png'));
 const out=spawnSync(process.env.STUDIO_PY,['tools/sheet.py',path.join(checks,'sweep'+elevation+'.jpg'),elevation===1.65?'5':'4','242x181',...rows],{stdio:'inherit'});
 assert.equal(out.status,0);
}
