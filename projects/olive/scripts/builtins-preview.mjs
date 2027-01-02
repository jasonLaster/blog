import {readFileSync,writeFileSync} from 'node:fs';
// Keep native Blender cabinet geometry/materials; discard unrelated room assets.
export function buildBuiltinsPreview(input,output){
 const file=readFileSync(input),jsonLength=file.readUInt32LE(12),doc=JSON.parse(file.subarray(20,20+jsonLength)),binOffset=20+jsonLength,bin=file.subarray(binOffset+8,binOffset+8+file.readUInt32LE(binOffset));
 const names=['BUILD UNIT / Back wall sideboard','BUILD UNIT / Right wall sideboard','BUILD UNIT / Window bench and joining infill'];
 const roots=names.map(name=>{const i=doc.nodes.findIndex(n=>n.name===name);if(i<0)throw Error('Missing cabinet run '+name);return i;});
 const sets=Object.fromEntries(['nodes','meshes','accessors','materials','textures','images','samplers','bufferViews'].map(k=>[k,new Set()]));
 function keepNode(i){if(sets.nodes.has(i))return;sets.nodes.add(i);const n=doc.nodes[i];if(n.skin!==undefined)throw Error('Skinned cabinet export needs animation support');if(n.mesh!==undefined)sets.meshes.add(n.mesh);(n.children||[]).forEach(keepNode);}
 roots.forEach(keepNode);
 // Cabinet units are scene roots in the current native export, preserving their transforms.
 if(doc.nodes.some(n=>(n.children||[]).some(i=>roots.includes(i))))throw Error('Cabinet roots gained ancestors; preserve world transforms before extracting');
 for(const i of sets.meshes)for(const p of doc.meshes[i].primitives){Object.values(p.attributes).forEach(i=>sets.accessors.add(i));if(p.indices!==undefined)sets.accessors.add(p.indices);if(p.material!==undefined)sets.materials.add(p.material);for(const target of p.targets||[])Object.values(target).forEach(i=>sets.accessors.add(i));}
 function textureRefs(o,remap){for(const [k,v] of Object.entries(o||{})){if(v&&typeof v==='object'){if(/texture$/i.test(k)&&v.index!==undefined){if(remap)v.index=remap[v.index];else sets.textures.add(v.index);}textureRefs(v,remap);}}}
 for(const i of sets.materials)textureRefs(doc.materials[i]);
 for(const i of sets.textures){const t=doc.textures[i];if(t.source!==undefined)sets.images.add(t.source);if(t.sampler!==undefined)sets.samplers.add(t.sampler);if(t.extensions)throw Error('Compressed texture extension requires explicit remapping');}
 for(const i of sets.accessors){const a=doc.accessors[i];if(a.bufferView!==undefined)sets.bufferViews.add(a.bufferView);if(a.sparse){sets.bufferViews.add(a.sparse.indices.bufferView);sets.bufferViews.add(a.sparse.values.bufferView);}}
 for(const i of sets.images){const v=doc.images[i].bufferView;if(v===undefined)throw Error('Preview must use embedded images');sets.bufferViews.add(v);}
 const maps={},out={asset:doc.asset,scene:0,scenes:[{nodes:roots}]};for(const [key,set] of Object.entries(sets)){const ids=[...set].sort((a,b)=>a-b);maps[key]=Object.fromEntries(ids.map((id,i)=>[id,i]));out[key]=ids.map(id=>structuredClone(doc[key][id]));}
 out.scenes[0].nodes=roots.map(i=>maps.nodes[i]);for(const n of out.nodes){if(n.children)n.children=n.children.map(i=>maps.nodes[i]);if(n.mesh!==undefined)n.mesh=maps.meshes[n.mesh];delete n.camera;}
 for(const m of out.meshes)for(const p of m.primitives){for(const k of Object.keys(p.attributes))p.attributes[k]=maps.accessors[p.attributes[k]];if(p.indices!==undefined)p.indices=maps.accessors[p.indices];if(p.material!==undefined)p.material=maps.materials[p.material];for(const t of p.targets||[])for(const k of Object.keys(t))t[k]=maps.accessors[t[k]];}
 for(const m of out.materials)textureRefs(m,maps.textures);
 for(const t of out.textures){if(t.source!==undefined)t.source=maps.images[t.source];if(t.sampler!==undefined)t.sampler=maps.samplers[t.sampler];}
 for(const a of out.accessors){if(a.bufferView!==undefined)a.bufferView=maps.bufferViews[a.bufferView];if(a.sparse){a.sparse.indices.bufferView=maps.bufferViews[a.sparse.indices.bufferView];a.sparse.values.bufferView=maps.bufferViews[a.sparse.values.bufferView];}}
 for(const i of out.images)i.bufferView=maps.bufferViews[i.bufferView];
 let length=0;const chunks=[];for(const v of out.bufferViews){const bytes=bin.subarray(v.byteOffset||0,(v.byteOffset||0)+v.byteLength);const padding=Buffer.alloc((4-bytes.length%4)%4);v.byteOffset=length;v.buffer=0;chunks.push(bytes,padding);length+=bytes.length+padding.length;}
 out.buffers=[{byteLength:length}];out.extensionsUsed=doc.extensionsUsed;const raw=Buffer.from(JSON.stringify(out)),json=Buffer.concat([raw,Buffer.alloc((4-raw.length%4)%4,32)]),body=Buffer.concat(chunks),header=Buffer.alloc(20);header.writeUInt32LE(0x46546c67,0);header.writeUInt32LE(2,4);header.writeUInt32LE(28+json.length+body.length,8);header.writeUInt32LE(json.length,12);header.writeUInt32LE(0x4e4f534a,16);const bh=Buffer.alloc(8);bh.writeUInt32LE(body.length,0);bh.writeUInt32LE(0x004e4942,4);writeFileSync(output,Buffer.concat([header,json,bh,body]));
 const report={original_bytes:file.length,preview_bytes:28+json.length+body.length,retained_nodes:out.nodes.length,retained_meshes:out.meshes.length,units:names};console.log('Built-ins preview',report);return report;
}
