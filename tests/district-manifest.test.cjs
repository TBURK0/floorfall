const {test}=require('node:test'),assert=require('node:assert/strict'),{buildDistrictManifest}=require('../lib/floorfall-district.cjs'),yard=require('../public/assets/floorfall-buildings/manifest.json');
test('room manifests are deterministic, seed-specific, bounded and contain all18 unique templates',()=>{
 const a=buildDistrictManifest('DIST01'),b=buildDistrictManifest('DIST01'),c=buildDistrictManifest('DIST02');assert.deepEqual(a,b);assert.notEqual(a.manifestId,c.manifestId);assert.notDeepEqual(a.buildings.map(b=>[b.id,b.x,b.z]),c.buildings.map(b=>[b.id,b.x,b.z]));assert.equal(a.buildings.length,18);assert.equal(new Set(a.buildings.map(b=>b.id)).size,18);assert.equal(a.streets.width,24);assert.equal(a.colliders.filter(c=>!c.infill).length,yard.colliders.length);assert(a.infill.length>20);assert.equal(a.slots.length,yard.slots.length);assert.equal(a.fixtures.length,yard.fixtures.length);
 for(const b of a.buildings){assert(Math.abs(b.x)+b.width/2<180&&Math.abs(b.z)+b.depth/2<180);for(const q of a.buildings.filter(q=>q.id!==b.id))assert(Math.abs(b.x-q.x)>(b.width+q.width)/2+4||Math.abs(b.z-q.z)>(b.depth+q.depth)/2+4,'separate lots for '+b.id+' and '+q.id)}
 for(const seed of ['lower','TOOLONG99','../','',null])assert.throws(()=>buildDistrictManifest(seed),/seed/);
});
test('every collision, feature, entry and floor is transformed by its owning building exactly once',()=>{
 const m=buildDistrictManifest('MOVE01');assert.equal(new Set(m.colliders.map(c=>c.id)).size,m.colliders.length);
 for(const b of m.buildings){const old=yard.buildings.find(q=>q.templateId===b.id);for(const s of m.slots.filter(s=>s.buildingId===b.id)){const src=yard.slots.find(q=>q.id===s.id);assert.equal(s.position[0]-b.x,src.position[0]-old.x);assert.equal(s.position[1],src.position[1]);assert.equal(s.position[2]-b.z,src.position[2]-old.z);assert.equal(s.approach[1],src.approach[1])}}
 assert.equal(m.entries.length,3);for(const e of m.entries){const b=m.buildings.find(b=>b.id===e.buildingId);assert.equal(e.box.z,b.z-b.depth/2);assert(e.colliderIds.includes(e.box.id));assert(!m.colliders.some(c=>c.yMin<2&&c.yMax>2&&Math.abs(c.x-e.box.x)<c.w/2-.01&&Math.abs(c.z-e.box.z)<c.d/2-.01),'real service aperture stays clear')}
 const w=m.buildings.find(b=>b.id==='small_warehouse');for(const r of m.navigation.roofs)assert(Math.abs(r.cross-w.z)<1&&r.coord0>=w.x-w.width/2-.1&&r.coord1<=w.x+w.width/2+.1);assert(Math.hypot(...m.anchors.blueSpawn.map((v,i)=>v-m.anchors.orangeSpawn[i]))>300);
});
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),catalog=require('../public/assets/floorfall-buildings/district-templates/catalog.json');
test('pinned local assets match their hashes and first four exports contain only their own footprints',()=>{
 const root=path.resolve(__dirname,'../public/assets/floorfall-buildings');
 for(const [id,t]of Object.entries(catalog.templates)){
  const bytes=fs.readFileSync(path.join(root,t.asset));assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),t.assetHash,id+' asset hash');
  if(!t.asset.startsWith('district-templates/'))continue;
  assert.equal(bytes.toString('utf8',0,4),'glTF');const gltf=JSON.parse(bytes.subarray(20,20+bytes.readUInt32LE(12)));assert(gltf.meshes.length<=15);assert(gltf.nodes.every(n=>n.name?.startsWith(id+' ')),id+' contains another building');
  const min=[Infinity,Infinity,Infinity],max=[-Infinity,-Infinity,-Infinity];
  for(const mesh of gltf.meshes)for(const p of mesh.primitives){const a=gltf.accessors[p.attributes.POSITION];for(let i=0;i<3;i++){min[i]=Math.min(min[i],a.min[i]);max[i]=Math.max(max[i],a.max[i])}}
  assert(max[0]<t.width/2+4&&min[0]>-t.width/2-4,id+' local x bounds');assert(min[2]>-t.depth/2-4&&max[2]<(id==='small_warehouse'?16.3:t.depth/2+4),id+' local z bounds');
  if(id==='small_warehouse'){assert(min[1]<-5.5);assert(max[1]>13);assert(max[2]>16,'freight apron retained')}
 }
});
