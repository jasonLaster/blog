import {budgetGroups,costRange} from './scripts/budget-view.mjs';
import {auditImages} from './scripts/audit-images.mjs';
import {readFileSync,writeFileSync,copyFileSync as nativeCopyFileSync,existsSync,mkdirSync,readdirSync,unlinkSync} from 'node:fs';
import {resolve,dirname,relative} from 'node:path';
import {marked} from 'marked';
import {build} from 'esbuild';
import {buildBuiltinsPreview} from './scripts/builtins-preview.mjs';
const out=resolve('dist'), source=resolve('..');
const currentBudget=JSON.parse(readFileSync('project-budget.json','utf8'));
const budgetRange=(values,decimals=0)=>'$'+values.map(n=>n.toLocaleString('en-US',{minimumFractionDigits:decimals,maximumFractionDigits:decimals})).join('–');
const budgetSection=readFileSync('budget.section.html','utf8').replace('{{ROOM_TOTAL}}',costRange(currentBudget.materials)).replace('{{LIGHTING_TOTAL}}',costRange(currentBudget.category_totals['Lighting & controls'])).replace('{{PLYWOOD_TOTAL}}',costRange(currentBudget.category_totals.Plywood)).replace('{{BUDGET_CATEGORIES}}',budgetGroups(currentBudget,'category')).replace('{{BUDGET_USES}}',budgetGroups(currentBudget,'use'));

const copyOrigins=new Map();
function copyFileSync(a,b){nativeCopyFileSync(a,b);copyOrigins.set(resolve(b),resolve(a));}
mkdirSync(out+'/assets/floating-shelves',{recursive:true});
for(const file of readdirSync(source+'/floating_shelves'))if(/\.(md|json)$/.test(file))copyFileSync(source+'/floating_shelves/'+file,out+'/assets/floating-shelves/'+file);
mkdirSync(out+'/assets/tapered-side-table',{recursive:true});
for(const file of readdirSync(source+'/tapered_side_table'))if(/\.(webp|blend|json|md|csv)$/.test(file))copyFileSync(source+'/tapered_side_table/'+file,out+'/assets/tapered-side-table/'+file);
mkdirSync(out+'/assets/track-lighting',{recursive:true});
for(const file of readdirSync(source+'/track_lighting'))if(file!=='office_track_lighting.blend'&&/\.(webp|blend|json|md|svg)$/.test(file))copyFileSync(source+'/track_lighting/'+file,out+'/assets/track-lighting/'+file);
mkdirSync(out+'/assets/lighting-disc',{recursive:true});
copyFileSync('project-budget.json',out+'/assets/project-budget.json');
copyFileSync('project-budget.csv',out+'/assets/project-budget.csv');
copyFileSync('proposal-catalog.json',out+'/assets/lighting-disc/proposal-catalog.json');
copyFileSync('proposal-tutorials.json',out+'/assets/lighting-disc/proposal-tutorials.json');
for(const file of ['office-context-pendant-disc.webp','office-context-l-track-short-disc.webp','pendant_specification.md','shelf_lighting_proposal.md','shelf_lighting_proposal.json','flush-disc-four-spots.png','shallow-pendant-three-spots.png'])copyFileSync(source+'/lighting_disc_options/'+file,out+'/assets/lighting-disc/'+file);
mkdirSync(out+'/assets/ceiling-view',{recursive:true});
for(const file of readdirSync(source+'/ceiling_view'))if(/\.(webp|json|md)$/.test(file))copyFileSync(source+'/ceiling_view/'+file,out+'/assets/ceiling-view/'+file);
mkdirSync(out+'/assets/bench-comfort',{recursive:true});
for(const file of readdirSync(source+'/bench_comfort'))if(/\.(webp|json|md)$/.test(file))copyFileSync(source+'/bench_comfort/'+file,out+'/assets/bench-comfort/'+file);
mkdirSync(out+'/assets/paint-scheme',{recursive:true});
for(const file of readdirSync(source+'/paint_scheme'))if(/\.(json|md)$/.test(file))copyFileSync(source+'/paint_scheme/'+file,out+'/assets/paint-scheme/'+file);
mkdirSync(out+'/assets/full-height-olive',{recursive:true});
for(const file of readdirSync(source+'/full_height_olive'))if(/\.(webp|blend|json|md)$/.test(file))copyFileSync(source+'/full_height_olive/'+file,out+'/assets/full-height-olive/'+file);
mkdirSync(out+'/assets/side-table',{recursive:true});
for(const file of readdirSync(source+'/side_table_study'))if(/\.(webp|blend|json|md|csv|svg)$/.test(file))copyFileSync(source+'/side_table_study/'+file,out+'/assets/side-table/'+file);
mkdirSync(out+'/assets/side-table-e3',{recursive:true});
for(const file of readdirSync(source+'/side_table_e3'))if(file!=='office_side_table_e3.blend'&&/\.(webp|blend|json|md|csv)$/.test(file))copyFileSync(source+'/side_table_e3/'+file,out+'/assets/side-table-e3/'+file);
mkdirSync(out+'/assets/baseboard-revision',{recursive:true});
for(const file of readdirSync(source+'/baseboard_revision'))if((['baseboard_details.blend'].includes(file)||/\.(webp|json|md)$/.test(file)))copyFileSync(source+'/baseboard_revision/'+file,out+'/assets/baseboard-revision/'+file);
mkdirSync(out+'/assets/builder-workspace',{recursive:true});
for(const file of readdirSync(source+'/builder_workspace'))if(file!=='publication.json'&&/\.(json|csv|md)$/.test(file))copyFileSync(source+'/builder_workspace/'+file,out+'/assets/builder-workspace/'+file);
mkdirSync(out+'/assets/builder/thumbnails',{recursive:true});
for(const file of readdirSync(out+'/assets/builder/thumbnails'))if(file.endsWith('.webp')&&!existsSync(source+'/design_revision/builder/thumbnails/'+file))unlinkSync(out+'/assets/builder/thumbnails/'+file);
for(const file of readdirSync(source+'/design_revision/builder/thumbnails'))if(file.endsWith('.webp'))copyFileSync(source+'/design_revision/builder/thumbnails/'+file,out+'/assets/builder/thumbnails/'+file);
mkdirSync(out+'/assets/revision/desk',{recursive:true});
const deskImages=['finished-slab.webp', 'corner-closeup.webp', 'underside-profile.webp'];
for(const file of readdirSync(source+'/design_revision/desk'))if(!deskImages.includes(file) && file!=='desk_stage.blend'&&/\.(webp|blend|json|md)$/.test(file))copyFileSync(source+'/design_revision/desk/'+file,out+'/assets/revision/desk/'+file);
for(const file of deskImages)copyFileSync('rendering/'+file,out+'/assets/revision/desk/'+file);
mkdirSync(out+'/assets/revision/spec',{recursive:true});
for(const file of readdirSync(source+'/design_revision/spec'))if(/\.(md|json|csv)$/.test(file))copyFileSync(source+'/design_revision/spec/'+file,out+'/assets/revision/spec/'+file);
mkdirSync(out+'/assets/revision/shelves',{recursive:true});
for(const file of readdirSync(source+'/design_revision'))if(/\.(webp|md|json|csv)$/.test(file)||['office_current.blend','office_measured_floor_plan.blend'].includes(file))copyFileSync(source+'/design_revision/'+file,out+'/assets/revision/'+file);
for(const file of readdirSync(source+'/design_revision/shelves'))if(/\.(webp|md|json|csv)$/.test(file))copyFileSync(source+'/design_revision/shelves/'+file,out+'/assets/revision/shelves/'+file);
mkdirSync(out+'/assets/fidelity',{recursive:true});
for(const file of readdirSync(source+'/fidelity'))if(/\.(webp|blend|json|md)$/.test(file))copyFileSync(source+'/fidelity/'+file,out+'/assets/fidelity/'+file);
mkdirSync(out+'/assets/cabinet-build',{recursive:true});
for(const file of readdirSync(out+'/assets/cabinet-build'))if(file.endsWith('.svg'))unlinkSync(out+'/assets/cabinet-build/'+file);
for(const file of readdirSync(source+'/cabinet_build'))if(/\.(json|csv|md|py)$/.test(file))copyFileSync(source+'/cabinet_build/'+file,out+'/assets/cabinet-build/'+file);
mkdirSync(out+'/assets/cabinet-build/fabrication',{recursive:true});
for(const file of readdirSync(source+'/cabinet_build/fabrication'))if(/\.(glb|blend|json|csv|md|py|webp)$/.test(file))copyFileSync(source+'/cabinet_build/fabrication/'+file,out+'/assets/cabinet-build/fabrication/'+file);
mkdirSync(out+'/assets/lighting',{recursive:true});
for(const file of readdirSync(source+'/lighting'))if(/\.(svg|json|md)$/.test(file))copyFileSync(source+'/lighting/'+file,out+'/assets/lighting/'+file);
copyFileSync(source+'/desk_trapezoid.svg',out+'/assets/desk-trapezoid.svg');

copyFileSync(source+'/design_revision/office_measured_floor_plan.webp',out+'/assets/floor-plan.webp');
copyFileSync(source+'/assertion_report.md',out+'/assets/assertion-report.md');
for(const [folder,target] of [['floating_shelves/prototype','floating-shelf-prototype'],['tapered_side_table/fabrication','taper-joinery']]){
 mkdirSync(out+'/assets/'+target,{recursive:true});
 for(const file of readdirSync(source+'/'+folder))if(/\.(glb|blend|json|csv|md|webp)$/.test(file))copyFileSync(source+'/'+folder+'/'+file,out+'/assets/'+target+'/'+file);
}
const thumbFolder=source+'/tapered_side_table/fabrication/thumbnails';
if(existsSync(thumbFolder)){mkdirSync(out+'/assets/taper-joinery/thumbnails',{recursive:true});for(const file of readdirSync(thumbFolder))if(file.endsWith('.webp'))copyFileSync(thumbFolder+'/'+file,out+'/assets/taper-joinery/thumbnails/'+file);}
// The lighting study is byte-identical to the current room; serve one native download.
if(existsSync(out+'/assets/track-lighting/office_track_lighting.blend'))unlinkSync(out+'/assets/track-lighting/office_track_lighting.blend');

mkdirSync(out+'/assets/bench-depth',{recursive:true});
for(const file of ['checks.json','render_checks.json'])copyFileSync(source+'/bench_depth/'+file,out+'/assets/bench-depth/'+file);
mkdirSync(out+'/assets/shallow-sideboards',{recursive:true});
copyFileSync(source+'/shallow_sideboards/checks.json',out+'/assets/shallow-sideboards/checks.json');
copyFileSync(source+'/open_back_sideboards/office.glb',out+'/assets/earlier-custom-office.glb');
buildBuiltinsPreview(out+'/assets/earlier-custom-office.glb',out+'/assets/earlier-custom-builtins-preview.glb');
mkdirSync(out+'/assets/ikea-room',{recursive:true});
const roomImages=['desk-context.webp', 'open-bench.webp', 'counter-underside.webp'];
for(const file of readdirSync(source+'/ikea_room'))if(!roomImages.includes(file) && file!=='cabinet-room.webp' && /\.(webp|svg|json|md|blend)$/.test(file))copyFileSync(source+'/ikea_room/'+file,out+'/assets/ikea-room/'+file);
for(const file of roomImages)copyFileSync('rendering/'+file,out+'/assets/ikea-room/'+file);
copyFileSync('rendering/cabinet-studio.webp',out+'/assets/ikea-room/cabinet-studio.webp');
const legacyView=out+'/assets/ikea-room/cabinet-room.webp';
if(existsSync(legacyView))unlinkSync(legacyView);
copyFileSync(source+'/ikea_room/office.glb',out+'/assets/office.glb');
copyFileSync(source+'/ikea_room/model-provenance.json',out+'/assets/model-provenance.json');
copyFileSync(source+'/ikea_room/floor-plan.webp',out+'/assets/floor-plan.webp');
mkdirSync(out+'/assets/laminated-shelves/prototype',{recursive:true});
for(const file of readdirSync(source+'/laminated_shelves'))if(file!=='office_laminated_shelves.blend'&&/\.(webp|md|json|csv|blend)$/.test(file))copyFileSync(source+'/laminated_shelves/'+file,out+'/assets/laminated-shelves/'+file);
for(const file of readdirSync(source+'/laminated_shelves/prototype'))if(/\.(webp|md|json|csv|blend|glb)$/.test(file))copyFileSync(source+'/laminated_shelves/prototype/'+file,out+'/assets/laminated-shelves/prototype/'+file);
if(existsSync(out+'/assets/baseboard-revision/office_baseboard_room.blend'))unlinkSync(out+'/assets/baseboard-revision/office_baseboard_room.blend');
mkdirSync(out+'/assets/open-back-sideboards',{recursive:true});
for(const file of readdirSync(source+'/open_back_sideboards'))if(/\.(webp|md|json|csv|blend)$/.test(file))copyFileSync(source+'/open_back_sideboards/'+file,out+'/assets/open-back-sideboards/'+file);
if(existsSync(out+'/assets/laminated-shelves/office_laminated_shelves.blend'))unlinkSync(out+'/assets/laminated-shelves/office_laminated_shelves.blend');
mkdirSync(out+'/assets/desk-page',{recursive:true});
for(const file of readdirSync(source+'/desk_page'))if(/\.(jpg|webp|md|json)$/.test(file)&&!['standing-base.webp','publication.json','website-checks.json'].includes(file))copyFileSync(source+'/desk_page/'+file,out+'/assets/desk-page/'+file);
const images=[
 ['The oak L and window bench','shelving-finish','Finish interpretation','Earlier material study; native model defines current dimensions.'],
 ['A table shaped for the entry','tapered-side-table/finished-cabinet','Native Blender · proposed design','13 inches beside the desk, 17 toward the door; restored chair print.'],
 ['One slab, finished','revision/desk/finished-slab','1600 × 1000 · Mitsuba','Supplied slab figure interpreted with satin polyurethane.'],
 ['Oak, linen and aligned fronts','open-back-sideboards/finished-room','1800 × 1350 · Native Blender','The bench and sideboards now share a 16½-inch finished depth.'],
 ['The room after daylight','revision/evening-4k','4096 × 2304 · Native Blender','Warm shelf, sconce and ceiling layers; slim brass runners reveal the plug-in sconce routing.'],
 ['Light through the oak structure','revision/shelves/shelf-wiring-detail','Native Blender · routing detail','LED routing study; revised floating carriers and final body thickness remain to be coordinated.'],
 ['The tailored side table','tapered-side-table/finished-cabinet','Native Blender · proposed design','Whole faceted cabinet, with tapered drawers and angled doors.'],
 ['The olive workstation','revision/workstation-4k','4096 × 2304 · Native Blender','Rectangular 72 × 36 slab, roundovers and five-inch underside chamfer.'],
 ['The measured room plan','floor-plan','Measured bird’s-eye plan','Reported wall chains, solved entrance geometry and revised furniture footprint.'],
 ['The desktop edge section','revision/desk/dimensioned-section','Native Blender · section','⅜ top radius, ½ straight edge, ⅛ lower blend, five-inch total inset.'],
 ['Corner and finished figure','revision/desk/corner-closeup','1600 × 1000 · Mitsuba','One-inch plan radius and photo-guided finished slab.'],
 ['Inside the built-ins','revision/built-ins-open','3200 × 1800 · Native Blender','Doors and drawers shown open. Motion is a hardware planning preview.'],
 ['The fully tapered cabinet','tapered-side-table/finished-cabinet','2400 × 1800 · Native Blender','The 13-to-17-inch silhouette runs through the whole cabinet.'],
 ['Tapered drawers, opened','tapered-side-table/open-cabinet','2400 × 1800 · Native Blender','Actual tapered boxes on parallel guides; hardware mounting remains a prototype task.'],
 ['The faceted cabinet, piece by piece','tapered-side-table/exploded-cabinet','2400 × 1800 · Native Blender','Forty wooden stock pieces; joinery and guide drilling are proposed.'],
 ['The proposed paint palette — daylight','full-height-olive/daylight-4k','3840 × 2400 · Native Blender','Full-height olive workstation; light cream walls and matching rails; warm white ceiling and casings.'],
 ['The proposed paint palette — evening','full-height-olive/evening-4k','3840 × 2400 · Native Blender','Matching enclosed evening camera, exposure and lighting to the accepted reference room; paint materials alone change.'],
 ['The softer window seat','bench-comfort/bench-detail','3000 × 2200 · Native Blender','Crowned oatmeal seat cushion, full olive and oatmeal pillows, and a woven flax lumbar. Finished seat stays at 19½ inches.'],
 ['Under the ceiling, all three light layers','ceiling-view/lighting-enclosed','3840 × 2400 · Native Blender','Enclosed 95-inch ceiling with six aimed track heads, desk sconces and recessed shelf light. Illustrative evening scene.'],
 ['The longer entry cabinet — E3 study','side-table-e3/finished-room','Native Blender · Proposed E3 design','A 40-inch rear span with a 13-to-17-inch tapered top, two drawers, two doors and a recessed paper band.'],
 ['The E3 cabinet, opened','side-table-e3/open-cabinet','Native Blender · Proposed E3 design','Open doors and drawers reveal the shaped storage. This is a design study; hardware and fabrication remain to be resolved.'],
 ['The E3 edge and shadow reveal','side-table-e3/detail','Native Blender · Proposed E3 design','One-inch oak top, a 3/16-inch shadow reveal and a softened clipped corner at the door end.'],
 ['Retaining the 8-inch baseboard','baseboard-revision/baseboard-section','Native Blender · v3 construction','Actual routed side, shortened bottom and captured back; supporting base shown separately.'],
 ['The rear through-notch','baseboard-revision/notch-detail','Native Blender · v3 dimensions','5⅛ inches high above the 3-inch plinth, ⅞ rear relief, through ¾ stock.'],
 ['The retained trim in the room','baseboard-revision/room-context','Native Blender · updated room','8-inch-high trim around the room; revised rear case envelopes retain the accepted fronts.'],
 ['Laminated oak, visible brass','laminated-shelves/finished-room','Native Blender · current shelves','Two plywood layers, banded fronts and ends, sculpted brass brackets.'],
 ['The banded edge and brass support','laminated-shelves/shelf-detail','Native Blender · current detail','Solid oak edges, laminated panel and recessed light.'],
 ['The simpler sideboard system','open-back-sideboards/finished-room','Native Blender · current cases','Five open-top, open-back sideboards under shared counters; exposed room trim retained.'],
 ['The rear mounting rails','open-back-sideboards/open-back-detail','Native Blender · current construction','Upper and lower rails give access to wall fixings; shared counter installed last.']
].map(([title,file,meta,caption])=>({title,src:`assets/${file}.webp`,meta,caption}));
images.push({title:'The original live slab',src:'assets/desk-page/original-slab.jpg',meta:'Supplied photograph · untouched',caption:'The rough timber reference, before shaping and finishing.'},{title:'The sculpted underside',src:'assets/revision/desk/underside-profile.webp',meta:'1600 × 1000 · Mitsuba',caption:'Five-inch overall inset, with a one-eighth-inch rounded lower transition.'},{title:'The desk and standing base',src:'assets/desk-page/desk-and-base.webp',meta:'Sculta + Mitsuba · cream frame',caption:'Current slab profile with matte-black standing base. Actual frame hardware remains unselected.'});
copyFileSync('rendering/standing-base.webp',out+'/assets/desk-page/standing-base.webp');
images.push({title:'The cream standing frame',src:'assets/desk-page/standing-base.webp',meta:'1600 × 1000 · Mitsuba',caption:'Two columns, long feet and a crossbeam; actual hardware selection remains open.'});
const pendantImageIndex=images.length;
images.push({title:'An L-track and close ceiling disc',src:'assets/lighting-disc/office-context-l-track-short-disc.webp',meta:'ImageGen · selected ceiling direction',caption:'Short-drop pendant concept with a four-head L-track. Approximate fixture scale and lighting; existing Blender model retains the earlier L-track.'});
const ikeaImageIndex=images.length;
images.push({title:'The selected IKEA room',src:'assets/ikea-room/cabinet-studio.webp',meta:'1600 × 1200 · Sculta + Mitsuba',caption:'Five white door-only cases, 17-inch-deep oak L top with offcut edge build-up, open-cubby bench and four unlit floating shelves.'},{title:'Olive desk and close ceiling pendant',src:'assets/ikea-room/desk-context.webp',meta:'1600 × 1200 · Sculta + Mitsuba',caption:'Warm cream desk frame, no entry cabinet, retained live slab, olive wall and painted rail, plug-in sconces and the short-drop disc pendant.'});
images[8].src='assets/ikea-room/floor-plan.svg';
images[1]={title:'The rectangular entry console',src:'assets/entry-console/assembled.webp',meta:'Native Blender · selected lower-shelf design',caption:'40 × 15 × 29½ inches. Rectangular oak top, two shallow drawers, slim tapered legs and an open lower shelf.'};
// Image scope matters: old room studies cannot represent the accepted IKEA room.
for(let i=0;i<images.length;i++){
 const currentRoom=i>=34; const detail=[2,8,9,10,29,30,32].includes(i);
 images[i].status=currentRoom?'current':detail?'reference':'historical';
 if(!currentRoom&&!detail){images[i].meta='Historical study · '+images[i].meta.replace(/current /g,'earlier ');images[i].caption='Superseded room/construction study; not the current purchase or fabrication plan. '+images[i].caption;}
}
writeFileSync(out+'/images.json',JSON.stringify(images));
let spec=readFileSync(source+'/room_specification.md','utf8');
const mapped={
 ...Object.fromEntries(["specification.md","console.blend","checks.json"].map(n=>["entry_console_rectangular/"+n,"entry-console/"+n])),
 ...Object.fromEntries(['office_ikea.blend','office_floor_plan.blend','dimensions-and-checks.json','measurements.json','model-provenance.json','earlier-custom-room-specification.md'].map(n=>['ikea_room/'+n,'ikea-room/'+n])),
 'lighting_installation/specification.md':'lighting-build-spec.md',
 'lighting_disc_options/pendant_specification.md':'lighting-disc/pendant_specification.md',
 'lighting_disc_options/office-context-pendant-disc.webp':'lighting-disc/office-context-pendant-disc.webp',
 'lighting_disc_options/office-context-l-track-short-disc.webp':'lighting-disc/office-context-l-track-short-disc.webp',
 ...Object.fromEntries(['specification.md','office_open_back.blend'].map(n=>['open_back_sideboards/'+n,'open-back-sideboards/'+n])),
 'baseboard_revision/office_baseboard_room.blend':'open-back-sideboards/office_open_back.blend',
 ...Object.fromEntries(['specification.md','cut_schedule.csv','office_laminated_shelves.blend','prototype/study.blend'].map(n=>['laminated_shelves/'+n,'laminated-shelves/'+n])),
 ...Object.fromEntries(['specification.md','room_scope.md','room_parameters.json','room_checks.json'].map(n=>['baseboard_revision/'+n,'baseboard-revision/'+n])),
 ...Object.fromEntries(['specification.md','parameters.json','checks.json','side_table_e3.blend','preservation.json','compact_export.json'].map(n=>['side_table_e3/'+n,'side-table-e3/'+n])),
 'paint_scheme/paint_specification.md':'paint-scheme/paint_specification.md',
 'paint_scheme/paint_surface_schedule.json':'paint-scheme/paint_surface_schedule.json',
 'track_lighting/office_track_lighting.blend':'revision/office_current.blend',
 ...Object.fromEntries(['lighting_specification.md','ceiling-plan.svg','parameters.json','native_checks.json'].map(n=>['track_lighting/'+n,'track-lighting/'+n])),
 ...Object.fromEntries(['ceiling-evening-4k','ceiling-work-4k','desk-evening-4k','room-daylight-4k','room-evening-4k'].map(n=>['track_lighting/'+n+'.png','track-lighting/'+n+'.webp'])),
 ...Object.fromEntries(['office_full_height_olive.blend','specification.md','checks.json'].map(n=>['full_height_olive/'+n,'full-height-olive/'+n])),
 ...Object.fromEntries(['construction.md','cut_schedule.csv','faceted_cabinet.blend','native_checks.json','parameters.json'].map(n=>['tapered_side_table/'+n,'tapered-side-table/'+n])),
 'fidelity/office_fidelity.blend':'fidelity/office_fidelity.blend',
 'fidelity/daylight-4k.png':'fidelity/daylight-4k.webp','fidelity/evening-4k.png':'fidelity/evening-4k.webp','fidelity/workstation-4k.png':'fidelity/workstation-4k.webp','fidelity/oak-detail-4k.png':'fidelity/oak-detail-4k.webp',
 'design_revision/office_current.blend':'revision/office_current.blend','design_revision/office_measured_floor_plan.blend':'revision/office_measured_floor_plan.blend','office_floor_plan.blend':'office.blend','office_measured_floor_plan.png':'floor-plan.webp',
 'entry_wall/angled_wall_4k.png':'entry-4k.webp','entry_wall/desk_and_entry_4k.png':'desk-entry-4k.webp',
 'entry_wall/finish_study.png':'entry-finish.webp',
 ...Object.fromEntries(['daylight-4k','evening-4k','workstation-4k','side-table-native','side-table-concept','built-ins-open'].map(n=>['design_revision/'+n+'.png','revision/'+n+'.webp'])),
 ...Object.fromEntries(['finished-slab','dimensioned-section','corner-closeup','underside-profile'].map(n=>['design_revision/desk/'+n+'.png','revision/desk/'+n+'.webp'])),
 'design_revision/shelves/shelf-wiring-detail.png':'revision/shelves/shelf-wiring-detail.webp',
 'design_revision/office_measured_floor_plan.png':'floor-plan.webp',
 ...Object.fromEntries(['quiet-12-16','balanced-13-17','expressive-13-18','comparison','chair-artwork'].map(n=>['side_table_study/'+n+'.png','side-table/'+n+'.webp'])),
 'side_table_study/side_table_options.blend':'side-table/side_table_options.blend',
 'side_table_study/parameters.json':'side-table/parameters.json',
 'side_table_study/comparison.svg':'side-table/comparison.svg',
 'side_table_study/README.md':'side-table/README.md'
};
spec=spec.replace(/\]\(([^)]+)\)/g,(m,path)=>{
 if(/^https?:/.test(path))return m;
 let file=mapped[path];
 if(!file){file=path.replaceAll('/','-');if(!existsSync(resolve(source,path)))throw new Error(`Missing specification asset: ${path}`);copyFileSync(resolve(source,path),out+'/assets/'+file);}
 return `](assets/${file})`;
});
writeFileSync(out+'/assets/room-specification.md',spec.replaceAll('](assets/','](').trimEnd()+'\n');

mkdirSync(out+'/assets/ikea-plan',{recursive:true});
for(const file of readdirSync('ikea-plan'))copyFileSync('ikea-plan/'+file,out+'/assets/ikea-plan/'+file);
let ikeaGuide=readFileSync('ikea-plan/purchase-and-install-guide.md','utf8').replace(/^# .*\n/,'').replace(/!\[Accepted connected-bench concept\]\([^)]*\)/,'');
const ikeaAnchors={'What we are building':'ikea-layout','IKEA shopping list':'ikea-shopping','Lumber, finish and bench shopping list':'ikea-materials','Why oak plywood makes sense':'ikea-top','Counter cutting strategy — verify before releasing cuts':'ikea-cuts','Installation sequence':'ikea-install','Practical order of purchases':'ikea-order','Final checks':'ikea-checks'};
let ikeaHtml=marked(ikeaGuide).replaceAll('href="counter-offcut-', 'href="assets/ikea-plan/counter-offcut-');
for(const [label,id] of Object.entries(ikeaAnchors))ikeaHtml=ikeaHtml.replace('<h2>'+label+'</h2>','<h2 id="'+id+'">'+label+'</h2>');
mkdirSync(out+'/assets/cabinet-video',{recursive:true});
for(const file of ['cabinet-installation.mp4','poster.webp','chapters.json','README.md'])copyFileSync(source+'/cabinet_video/'+file,out+'/assets/cabinet-video/'+file);
const installationChapters=JSON.parse(readFileSync(source+'/cabinet_video/chapters.json','utf8')).chapters;
const installationVideo=`<section id="installation-video" class="installation-film"><div class="section-heading"><div><p class="eyebrow">NATIVE BLENDER · 50 SECONDS</p><h2>How the connected L comes together.</h2></div><p>From a level reference to five fitted cases, an independently supported bench and the finished oak top. Choose a chapter to see that part of the build.</p></div><video id="cabinet-installation-video" controls playsinline preload="metadata" poster="assets/cabinet-video/poster.webp" aria-label="Blender cabinet installation animation"><source src="assets/cabinet-video/cabinet-installation.mp4" type="video/mp4">Your browser cannot play this video. <a href="assets/cabinet-video/cabinet-installation.mp4">Download the film</a>.</video><div class="film-chapters" aria-label="Video chapters">${installationChapters.map(c=>`<button type="button" data-film-seek="${c.start}" aria-controls="cabinet-installation-video"><span>0:${String(c.start).padStart(2,'0')}</span>${c.title.replace(/^\d+\s*\/\s*/, '').toLowerCase()}</button>`).join('')}</div><p class="film-note">We level the cabinet installation with adjustable feet and level rails. The animation shows the sequence; confirm the actual wall structure, product hardware and countertop thickness before installation. Top layers are shown exploded; fabrication and finishing happen off-site.</p><div class="spec-actions"><a class="text-link" href="assets/cabinet-video/cabinet-installation.mp4" download>Download video</a><a class="text-link" href="assets/cabinet-video/README.md" download>Sequence & installation notes</a></div></section>`;
const ikeaSection=`<section class="ikea-plan" id="ikea-plan"><div class="section-heading"><div><p class="eyebrow">SELECTED PLAN · 04 OCTOBER 2026</p><h1>Simple cases.<br>One connected oak top.</h1></div><p>White IKEA base cabinets, a oak-plywood L counter with underside offcut buildup and a connected lower open-cubby window bench, with IKEA FÖRBÄTTRA matte-white toe kicks (purchase update: 17 October). The current purchasing plan replaces the custom case-and-post system.</p></div><figure class="ikea-concept"><a href="assets/ikea-room/cabinet-studio.webp" target="_blank" rel="noopener"><img src="assets/ikea-room/cabinet-studio.webp" width="1600" height="1200" loading="lazy" alt="Room with five white IKEA cases, connected oak L counter, low bench and floating shelves"></a><figcaption>Sculta + Mitsuba · 17-inch counter and bench depth · three open bench cubbies · matte-white toe kicks</figcaption></figure><figure class="ikea-concept"><a href="assets/ikea-room/open-bench.webp" target="_blank" rel="noopener"><img src="assets/ikea-room/open-bench.webp" width="1600" height="1120" loading="lazy" alt="Detail of the connected window bench with three open cubbies, cushion and recessed white toe kick"></a><figcaption>Open bench · retain the independent floor-supported frame and three cubbies; no doors, hinges or pulls. The purchase list specifies FÖRBÄTTRA matte-white toe kicks with removable attachments.</figcaption></figure><details class="earlier-plan"><summary>Earlier concept image</summary><figure class="ikea-concept"><a href="assets/ikea-plan/white-oak-connected-bench-concept.jpg" target="_blank" rel="noopener"><img src="assets/ikea-plan/white-oak-connected-bench-concept.jpg" width="1536" height="1024" alt="White shallow cabinets with connected oak L top, matching toe kicks and a low cushioned window bench"></a><figcaption>Earlier ImageGen concept with bench doors · compare the selected room; measurements control the design.</figcaption></figure></details><div class="spec-actions"><a class="text-link" href="index.html#model">Explore the current room in 3D</a><a class="text-link" href="assets/ikea-room/office_ikea.blend" download>Download current Blender room</a><a class="text-link" href="assets/ikea-room/office_floor_plan.blend" download>Download separate floor plan</a><a class="text-link" href="assets/ikea-room/dimensions-and-checks.json" download>108 passing checks</a></div><div class="lighting-summary"><article><strong>$1,722–2,077</strong><span>Cabinets, top, bench, cushion and shelves · before tax/delivery</span></article><article><strong>Oak + its offcuts</strong><span>¾-inch face · built-up 1½-inch edge</span></article><article><strong>17-inch finished depth</strong><span>Aligned counter and bench edges</span></article></div><div class="spec-actions"><a class="text-link" href="assets/ikea-plan/purchase-list.csv" download>Download purchase list</a><a class="text-link" href="assets/ikea-plan/purchase-and-install-guide.md" download>Download installation guide</a><a class="text-link" href="specification.html#budget">Room budget</a></div>${installationVideo}<figure class="ikea-concept"><img src="assets/ikea-room/counter-underside.webp" width="1600" height="1066" loading="lazy" alt="Underside of the L countertop showing perimeter offcut strips and eight fixing blocks"><figcaption>Underside · four 2½-inch-wide offcut strips, eight fixing blocks and solid oak edging. The open center is a single ¾-inch face; fix only through reinforced locations. Corner wall supports are omitted from this isolated detail.</figcaption></figure><figure class="ikea-concept"><img src="assets/ikea-plan/counter-offcut-layout.svg" width="1200" height="730" loading="lazy" alt="One oak plywood sheet nesting two countertop faces, four underside buildup strips, eight fixing blocks and one reserved toe-kick strip"><figcaption>One oak sheet · separate underside buildup pieces, no full substrate sheet. Confirm actual sheet size, kerf and scribing before cutting.</figcaption></figure><div class="ikea-guide">${ikeaHtml}</div></section>`;

const parts=spec.split(/(?=^## )/m).filter(p=>p.startsWith('## ')&&!p.startsWith('## Project budget'));
const chapters=parts.map((p,i)=>{const [title,...body]=p.split('\n');const name=title.replace(/^## (?:\d+[A-Z]?\. )?/,'');return `<details class="spec-chapter"><summary><span class="chapter-number">${String(i+1).padStart(2,'0')}</span><span>${name}</span><span class="chapter-plus" aria-hidden="true">+</span></summary><div class="spec-content">${marked(body.join('\n'))}</div></details>`}).join('\n');
const gallery=[ikeaImageIndex,ikeaImageIndex+1,2,9,10].map(j=>{const im=images[j];return `<figure><button class="image-button" data-image="${j}" aria-label="Enlarge ${im.title}"><img src="${im.src}" alt="${im.title}" width="4096" height="2304" loading="lazy"><span class="enlarge-label">View image</span></button><figcaption><strong>${im.title}</strong><span>${im.meta}</span></figcaption></figure>`}).join('');
const pages=[
 ['entry','entry.html','Entry cabinet','The tapered oak entry cabinet: design image, native 3D model, dimensions and construction.'],
 ['room','index.html','The room','An office designed around oak, olive and quiet light. Explore the room renders and measured plan.'],
 ['desk','desk.html','The desk','The original live slab, finished tabletop, measured edge profile and proposed standing base.'],
 ['model','model.html','Explore in 3D','Explore the measured room, cabinet interiors, ceiling and lighting in the interactive Blender model.'],
 ['proposal-flush','proposal-flush.html','Integrated flush disc','A central flush diffuser and four adjustable heads in one straight fixture.'],
 ['proposal-pendant','proposal-pendant.html','Pendant & straight track','The first hanging-disc study, with a separate straight three-head track.'],
 ['proposal-l-track','proposal-l-track.html','Close disc & L-track','A shorter pendant drop, four heads on an L, and the IKEA/Matter control direction.'],
 ['proposal-shelves','proposal-shelves.html','Two-zone shelf lighting','Ten continuous warm-white strips, two independently dimmable controllers and one shared supply.'],
 ['proposals','proposals.html','Proposals','Compare design proposals, selected directions and earlier alternatives, with measurements and review notes.'],
 ['lighting','lighting.html','Lighting','Ceiling, sconce and shelf lighting, with concealed plug-in routing and proposed controls.'],
 ['finishes','finishes.html','Finishes','Compare below-rail olive and floor-to-ceiling olive with the painted picture rail retained.'],
 ['build','build.html','Built-ins','The selected IKEA cabinet plan, laminated oak L top, connected bench, purchase list and installation guide.'],
 ['specification','specification.html','Room specification','The complete room dimensions, furniture, finishes and unresolved design decisions.']
];
const tutorialCatalog=JSON.parse(readFileSync('proposal-tutorials.json','utf8'));
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
function tutorialSection(key){
 const ids=tutorialCatalog.proposals[key];if(!ids)return '';
 const cards=ids.map(id=>{const r=tutorialCatalog.resources[id];return `<article class="tutorial-card">${r.thumbnail?`<a class="tutorial-preview" href="${esc(r.url)}" target="_blank" rel="noopener"><img src="${esc(r.thumbnail)}" alt="${esc(r.title)} — video thumbnail" loading="lazy"><span>Watch on YouTube ↗</span></a>`:''}<div class="tutorial-copy"><p class="eyebrow">${esc(r.publisher)} · ${esc(r.type)}</p><h3><a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.title)} ↗</a></h3><p>${esc(r.description)}</p><p class="tutorial-scope">${esc(r.note)}</p></div></article>`}).join('');
 return `<section class="proposal-tutorials" id="proposal-tutorials"><p class="eyebrow">WATCH / READ / TRY</p><h2>See how it comes together.</h2><p class="tutorial-intro">Start with the videos, then use the product manuals for the actual parts. General techniques and exact product references are labeled below.</p>${key==='proposal-flush'?'<p class="tutorial-intro">This earlier one-piece fixture has no separate track to assemble. The video explains adjustable lighting and aiming; the ceiling-fixture guide is the relevant installation overview.</p>':''}${key==='proposal-shelves'?'<p class="tutorial-intro">Suggested sequence: cut and connect one strip, test the longest cable run with one controller, then commission both zones. Our concealed post chase and shelf groove are custom details shown in the <a href="build.html#laminated-shelves">shelf construction drawings</a>.</p>':''}<div class="tutorial-grid">${cards}</div><p class="tutorial-footnote">Publisher links checked 03 October 2026. Videos illustrate the technique; they are not a verification of our complete lighting system.</p></section>`;
}
mkdirSync(out+'/assets/entry-console',{recursive:true});
for(const file of ['concept.webp','assembled.webp','console.blend','console.glb','web-parts.json','part-envelopes.csv','checks.json','specification.md','imagegen-prompt.txt'])copyFileSync(source+'/entry_console_rectangular/'+file,out+'/assets/entry-console/'+file);
mkdirSync(out+'/assets/entry-cabinet',{recursive:true});
for(const file of ['entry.glb','parts.json','part-envelope-schedule.csv','checks.json','construction.md','concept.webp','imagegen-prompt.txt'])copyFileSync(source+'/entry_cabinet/'+file,out+'/assets/entry-cabinet/'+file);
const measuredRoom=readFileSync('model.template.html','utf8').split('</section>')[0]+'</section>';
const measuredSection=measuredRoom.replace('id="model"','id="measured-room"').replace('See how it all fits.','Every distance, in context.').replace('02 / EXPLORE THE SPACE','MEASURED BLENDER ROOM').replace('Explore the selected IKEA room: white shallow cases, a connected oak L counter, matching lower bench and simple floating shelves.','Choose a dimension group, then pan or orbit the current room. The measurement lines move with the model.').replace('id="viewer"','id="viewer" data-measured="true"').replace('<div class="model-toolbar">','<div class="dimension-toolbar" role="group" aria-label="Measurement groups">'+[['shelves','Shelves & clearances'],['cabinets','Cabinets & counters'],['bench','Bench'],['desk','Desk'],['room','Room'],['windows','Windows & rail']].map(([id,label])=>'<button data-measure-group="'+id+'" aria-pressed="false">'+label+'</button>').join('')+'</div><p class="dimension-summary" aria-live="polite"></p><div class="model-toolbar">').replace('<div class="model-footnote">','<div class="model-footnote"><p>Measurements follow the current Blender geometry and reported room dimensions. Clear gaps stop at shelf undersides. Nominal IKEA sizes, rail stand-off, wall scribing and final hardware need an on-site check. <a href="assets/ikea-room/measurements.json" download>Download measurement data</a></p>');
const layout=readFileSync('layout.template.html','utf8');
for(const [key,file,title,description] of pages){
 if(key==='model'||key==='finishes')continue;
 let sectionNav='';
 let content=readFileSync(key+'.template.html','utf8').replace('{{LIGHTING_TUTORIALS}}',tutorialSection('lighting')).replace('{{ROOM_EXPLORER}}',readFileSync('model.template.html','utf8')).replace('{{PROPOSAL_TUTORIALS}}',tutorialSection(key)).replaceAll('{{PENDANT_IMAGE_INDEX}}',String(pendantImageIndex)).replace('{{SHELF_PROPOSAL}}',marked(readFileSync(source+'/lighting_disc_options/shelf_lighting_proposal.md','utf8').replace(/^# .*\n/, '').replace(/^## /gm,'### '))).replace('{{MEASURED_ROOM}}',measuredSection).replace('{{SPECIFICATION}}',chapters).replace('{{NATIVE_GALLERY}}',gallery).replace('{{LIGHTING_SECTION}}',readFileSync(source+'/lighting/section.html','utf8')).replace('{{LAMINATED_SECTION}}',readFileSync('laminated.section.html','utf8')).replace('{{OPENBACK_SECTION}}',readFileSync('openback.section.html','utf8')).replace('{{BASEBOARD_SECTION}}',readFileSync('baseboard.section.html','utf8')).replace('{{IKEA_PLAN}}',ikeaSection).replace('{{BUILD_SECTION}}',readFileSync('cabinet-build.section.html','utf8').replace('<div class="cut-heading">',readFileSync(source+'/build_queue/section.html','utf8')+'<div class="cut-heading" id="cut-list">'));
 if(key==='build')content=content.replace('<div id="builtins-system-view"></div>','<div id="builtins-system-view" aria-busy="true" data-loading-label="Loading 3D built-ins…"></div>');
 if(key==='specification')content+=budgetSection+readFileSync('finishes.template.html','utf8');
 if(key!=='room'){
  if(key!=='entry'&&!/<h1[ >]/.test(content))content=content.replace(/<h2([^>]*)>([\s\S]*?)<\/h2>/,'<h1$1>$2</h1>');
  const jumps={...Object.fromEntries(['proposal-flush','proposal-pendant','proposal-l-track','proposal-shelves'].map(k=>[k,[['proposal-overview','The proposal'],['proposal-products','Products & links'],['proposal-tutorials','Watch & implement'],['proposal-details','Technical notes']]])),entry:[['entry-design','The design'],['entry-model-section','Explore in 3D'],['entry-pattern','Dimensions'],['entry-assembly','Construction'],['entry-boards','Parts'],['entry-downloads','Downloads']],proposals:[['proposal-library','Chronology']],desk:[['desk','The top'],['original','Original slab'],['profile','Edge & finish'],['base','Standing base'],['in-room','In the room']],build:[['ikea-plan','The plan'],['installation-video','Build video'],['ikea-layout','Layout'],['ikea-shopping','IKEA list'],['ikea-materials','Materials'],['ikea-top','Oak top'],['ikea-install','Installation'],['earlier-custom-build','Earlier custom design']],model:[['model','Interactive room']],lighting:[['pendant-lighting','The room'],['matter-controls','Layers & controls'],['pendant-budget','Budget & installation']],finishes:[['finish-variant','Paint direction'],['paint-schedule','Every wall'],['paint-details','Transitions & sheen']],specification:[['measured-room','Measured room'],['specification','Room reference'],['budget','Budget'],['finish-variant','Finishes'],['paint-schedule','Every wall'],['paint-details','Transitions & sheen']]}[key];
  sectionNav='<nav class="page-jumps" aria-label="On this page">'+jumps.map(([id,label])=>'<a href="#'+id+'">'+label+'</a>').join('')+'</nav>';
  content='<div class="page-context"><a href="index.html">The room</a><span aria-hidden="true"> / </span><span>'+title+'</span></div>'+content;
 }
 if(key==='room')sectionNav='<nav class="page-jumps" aria-label="On this page"><a href="#images">The space</a><a href="#model">Explore in 3D</a><a href="#design-feed">Design feed</a><a href="#design-guides">Design guides</a><a href="#renders">Room renders</a><a href="#measured-plan">Measured plan</a><a href="#materials">Materials</a></nav>';
 let html=layout.replace('{{PAGE_CONTENT}}',content).replace('{{SECTION_NAV}}',sectionNav).replace('<title>Oak & Olive — An office study</title>','<title>'+title+' — Oak & Olive</title>').replace(/<meta name="description" content="[^"]*">/,'<meta name="description" content="'+description+'">').replace('data-page="'+(key.startsWith('proposal-')?'proposals':key)+'"','data-page="'+(key.startsWith('proposal-')?'proposals':key)+'" aria-current="page"').replace('<body>','<body class="page-'+key+'">');
 if(key==='entry')html=html.replace('</head>','<link rel="stylesheet" href="entry.css"></head>');
 if(key==='room')html=html.replace('<main id="main">','<script>const oldPages={lighting:"lighting.html","finish-variant":"specification.html",build:"build.html","board-library":"build.html",fabrication:"build.html","construction-studies":"build.html","cut-list":"build.html","side-table":"build.html",specification:"specification.html"};const destination=oldPages[location.hash.slice(1)];if(destination)location.replace(destination+location.hash);</script><main id="main">');
 html=html.replace(/model\.html(?:#([A-Za-z0-9_-]+))?/g,(_,hash)=>'index.html#'+(hash||'model')).replace(/finishes\.html(?:#([A-Za-z0-9_-]+))?/g,(_,hash)=>'specification.html#'+(hash||'finish-variant'));
 writeFileSync(out+'/'+file,html);
}
for(const [legacy,target,fallback] of [['model.html','index.html','model'],['finishes.html','specification.html','finish-variant']])writeFileSync(out+'/'+legacy,`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Oak & Olive — moved</title><script>location.replace('${target}'+(location.hash||'#${fallback}'))</script></head><body><p>This section is now part of <a href="${target}#${fallback}">the ${target==='index.html'?'Room':'Specification'} page</a>.</p></body></html>`);
copyFileSync('lighting-build-spec.md',out+'/assets/lighting-build-spec.md');
copyFileSync('lighting-build-spec-historical.md',out+'/assets/lighting-build-spec-historical.md');
copyFileSync('styles.css',out+'/styles.css');
copyFileSync('entry.css',out+'/entry.css');
// Downloaded Markdown must use asset-relative links, just like rendered HTML.
const exportedFiles=new Map([...copyOrigins].map(([dest,src])=>[src,dest]));
const aliases={'open_back_sideboards':'open-back-sideboards','laminated_shelves':'laminated-shelves','baseboard_revision':'baseboard-revision','side_table_e3':'side-table-e3','paint_scheme':'paint-scheme','track_lighting':'track-lighting','design_revision':'revision','floating_shelves':'floating-shelves','tapered_side_table':'tapered-side-table','cabinet_build':'cabinet-build','ceiling_view':'ceiling-view','bench_comfort':'bench-comfort','full_height_olive':'full-height-olive','side_table_study':'side-table'};
for(const [dest,origin] of copyOrigins){if(!dest.endsWith('.md'))continue;let md=readFileSync(origin,'utf8');md=md.replace(/\]\(([^)]+)\)/g,(match,href)=>{if(/^(https?:|#|mailto:)/.test(href))return match;const [path,hash]=href.split('#');const absolute=resolve(dirname(origin),path);let target=exportedFiles.get(absolute);const local=relative(source,absolute);if(!target&&mapped[local])target=out+'/assets/'+mapped[local];if(!target){const segments=local.split('/');segments[0]=aliases[segments[0]]||segments[0];const assetRelative=segments.join('/').replace('floating-shelves/prototype/','floating-shelf-prototype/').replace('tapered-side-table/fabrication/','taper-joinery/');target=out+'/assets/'+assetRelative;if(!existsSync(target)&&target.endsWith('.png')&&existsSync(target.slice(0,-4)+'.webp'))target=target.slice(0,-4)+'.webp';}if(!existsSync(target))return match;return ']('+relative(dirname(dest),target)+(hash?'#'+hash:'')+')';});writeFileSync(dest,md);}
// Keep original studies locally; publish the current room and the retained custom baseline.
const localArchiveOnly=['assets/office.blend','assets/fidelity/office_fidelity.blend','assets/side-table/side_table_options.blend'];
for(const file of localArchiveOnly)if(existsSync(out+'/'+file))unlinkSync(out+'/'+file);
for(const [dest] of copyOrigins){if(!dest.endsWith('.md'))continue;let md=readFileSync(dest,'utf8');md=md.replace(/\[([^\]]+)\]\(([^)]+)\)/g,(match,label,href)=>localArchiveOnly.some(p=>resolve(dirname(dest),href)===resolve(out,p))?label+' (original native study archived locally)':match);writeFileSync(dest,md);}
const compiled=await build({metafile:true,entryPoints:['app.js','viewer.js'],bundle:true,splitting:true,format:'esm',target:'es2022',minify:true,outdir:out,chunkNames:'chunks/[name]-[hash]'});
const produced=new Set(Object.keys(compiled.metafile.outputs).map(p=>resolve(p)));
for(const file of readdirSync(out+'/chunks'))if(file.endsWith('.js')&&!produced.has(resolve(out+'/chunks/'+file)))unlinkSync(out+'/chunks/'+file);
console.log(`Built ${pages.filter(([key])=>key!=='model'&&key!=='finishes').length+2} pages: ${parts.length} full specification chapters; ${images.length} gallery images.`);

await auditImages({review:process.argv.includes('--review-images')});
