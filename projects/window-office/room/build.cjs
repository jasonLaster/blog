const fs=require('fs');process.chdir(__dirname)
let test=process.argv.includes('--test')
const template=fs.readFileSync('template.html','utf8').replace('PALETTE',fs.readFileSync('../swatches.json','utf8').trim());
const data='<script type="application/octet-stream" id="geo">'+fs.readFileSync('geometry.gz','base64')+'</script>'+['window','entry','desk','corner'].map((s,i)=>{
 const jpg=test?'check-new/'+(i%2?'corner':'window')+'-Maple.jpg':'final-jpg/'+s+'-Maple.jpg'
 return '<img id="p'+i+'" hidden alt="" src="data:image/jpeg;base64,'+fs.readFileSync(jpg,'base64')+'">'
}).join('');
const html=template.replace('<!--DATA-->',()=>data)
fs.writeFileSync(test?'test.html':'inline.html',html);
if(!test)fs.writeFileSync('plan.html',html.replace('\nchange(0);','\nchange(2);'));
if(!test)fs.writeFileSync('../Office-360.html',html.replace('/*OFFLINE*/','body{background:#f8f7f4;padding:clamp(8px,2vw,28px)} main{max-width:min(1330px,calc((100svh - 150px)*1.52));min-width:min(650px,100%)}'));
