import {readFileSync,writeFileSync,existsSync,readdirSync,statSync} from 'node:fs';
import {resolve} from 'node:path';
import {createHash} from 'node:crypto';
const hash=x=>createHash('sha256').update(x).digest('hex');
export async function auditImages({review=false}={}) {
 const dist=resolve('dist'), ledger=resolve('image-audit.json');
 const revision=hash(readFileSync('../room_specification.md'));
 const modelRevision=hash(readFileSync('../ikea_room/model-provenance.json')); 
 const gallery=JSON.parse(readFileSync(dist+'/images.json','utf8'));
 const refs=new Map();
 const add=(src,page)=>{if(!src||src.startsWith('data:'))return; const pages=refs.get(src)||new Set();pages.add(page);refs.set(src,pages);};
 for(const file of readdirSync(dist).filter(x=>x.endsWith('.html'))){const html=readFileSync(dist+'/'+file,'utf8');for(const m of html.matchAll(/<img\b[^>]*\bsrc=["']([^"']+)["']/g))add(m[1],file);for(const m of html.matchAll(/\bposter=["']([^"']+)["']/g))add(m[1],file);}
 gallery.forEach(x=>add(x.src,'gallery/lightbox'));
 const previous=existsSync(ledger)?JSON.parse(readFileSync(ledger,'utf8')):null;
 if(!review&&(!previous||previous.specification_sha256!==revision||previous.model_provenance_sha256!==modelRevision))throw Error('Image review required: specification changed or image ledger missing. Inspect the images, then run node build.mjs --review-images.');
 const rows=[];const failures=[];
 for(const [src,pages] of refs){
  const remote=/^https?:/.test(src); const path=resolve(dist,src.split(/[?#]/)[0]);
  if(!remote&&!existsSync(path)){failures.push('Missing image: '+src);continue;}
  const sha=remote?null:hash(readFileSync(path));
  const old=previous?.images.find(x=>x.src===src);
  if(!review&&(!old||old.sha256!==sha))failures.push('New or changed image requires visual review: '+src);
  const g=gallery.find(x=>x.src===src);
  let status=g?.status||'historical',scope='Earlier room / construction study';
  if(src.startsWith('assets/ikea-room/')){status='current';scope='Current IKEA room';}
  else if(src.includes('counter-offcut')||src.includes('cabinet-installation')||src.includes('cabinet-video/')||src.includes('ikea-plan/')&&!/concept|white-oak/.test(src)){status='current';scope='Current IKEA construction';}
  else if(src.includes('original-slab')){status='reference';scope='Supplied rough slab photograph';}
  else if(src.includes('entry-console/')){status='historical';scope='Entry console removed from current room on 4 October 2026';}
  else if(src.includes('entry-cabinet/')||src.includes('side-table-e3/')){status='historical';scope='Superseded polygonal entry cabinet';}
  else if(remote||src.includes('lighting-products/')||src.includes('source-images/')){status='reference';scope='Product / tutorial reference';}
  else if(g?.status==='reference'){scope='Desk detail or measured plan only; not a current full-room view';}
  const studio=/^assets\/ikea-room\/(cabinet-studio|desk-context|open-bench)\.webp$/.test(src);
  const detail=/^assets\/(desk-page\/standing-base|ikea-room\/counter-underside|revision\/desk\/(finished-slab|corner-closeup|underside-profile))\.webp$/.test(src);
  if(src.endsWith('/cabinet-studio.webp'))scope='Current IKEA cabinet wall and bench under studio lighting';
  const kind=studio?'sculta-mitsuba':detail?'mitsuba':src.includes('concept')||src.includes('lighting-disc/office-context')||src.includes('shelving-finish')?'imagegen':remote?'external-reference':/\.svg$/.test(src)?'technical-diagram':src.includes('original-slab')?'supplied-photo':'render-or-reference';
  rows.push({src,status,scope,kind,generated_at:old?.generated_at??null,generation_timestamp_evidence:old?.generation_timestamp_evidence??'Not recorded; filesystem dates are not generation dates',reviewed_at:review?new Date().toISOString():old.reviewed_at,sha256:sha,design_revision:status==='current'?revision:null,referenced_pages:[...pages].sort()});
 }
 if(failures.length)throw Error(failures.join('\n'));
 const manifest={schema_version:1,specification_sha256:revision,model_provenance_sha256:modelRevision,reviewed_at:review?new Date().toISOString():previous.reviewed_at,notes:'Current means visually aligned within the stated scope. Unknown generation times remain null. Historical concepts are not fabrication or purchase authority.',images:rows};
 if(review)writeFileSync(ledger,JSON.stringify(manifest,null,2)+'\n');
 writeFileSync(dist+'/image-audit.json',JSON.stringify(manifest,null,2)+'\n');
 console.log(`Image audit: ${rows.length} images; ${rows.filter(x=>x.status==='current').length} current; ${rows.filter(x=>x.status==='historical').length} historical. Hash and specification checks passed.`);
 return manifest;
}
