const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const root=path.resolve(__dirname,'../public');
const code=fs.readFileSync(path.join(root,'building-playtest-physics.js'),'utf8').replaceAll('export ','');
const {canStand,walk,floorAt}=Function(code+';return {canStand,walk,floorAt}')();
const m=JSON.parse(fs.readFileSync(path.join(root,'assets/floorfall-buildings/manifest.json')));
const data=fs.readFileSync(path.join(root,'assets/floorfall-buildings/buildings.glb'));
assert.equal(data.toString('ascii',0,4),'glTF');assert.equal(data.readUInt32LE(8),data.length);
const gltf=JSON.parse(data.subarray(20,20+data.readUInt32LE(12)).toString());
assert(gltf.images.length===14&&gltf.images.every(i=>i.bufferView!==undefined),'textures embedded');
assert(m.fixtures.length>=37);assert.equal(m.fixtures.filter(f=>f.kind==='street').length,18);
assert(gltf.materials.some(m=>m.name==='cladding')&&!gltf.materials.some(m=>m.name==='brick'),'future-city cladding replaces masonry');
assert.equal(m.buildings.length,18);
const catalog=Function(fs.readFileSync(path.join(root,'building-catalog.js'),'utf8').replaceAll('export ','')+';return BUILDING_CATALOG')();
for(const b of m.buildings){
 assert(b.floorHeight-.24>2.05+100/48+.25,'normal jump envelope fits '+b.name);
 if(b.gridSpan){
  assert.deepEqual(b.gridSpan,catalog[b.templateId].templateTiles||catalog[b.templateId].tiles,'official grid footprint');
  assert.equal(b.width,b.gridSpan[0]*24);assert.equal(b.depth,b.gridSpan[1]*24);
  assert(b.width>=48&&b.depth>=48&&b.entranceWidth>=12);
  const lane={x:b.x,z:b.z+b.depth/2-3};walk(lane,0,-(b.depth-9),m.colliders);
  assert(lane.z<b.z-b.depth/2+7,'long central route stays clear '+b.name);
 }
}
const warehouse=m.buildings.find(b=>b.name==='Warehouse');
assert(warehouse.height>=7&&warehouse.entranceWidth>=5&&warehouse.entranceHeight>=4.5,'freight-scale warehouse');
assert(gltf.materials.some(m=>m.name==='concrete'),'industrial floor material');
for(const b of m.buildings){
 assert(canStand(b.spawn[0],b.spawn[2],m.colliders),'spawn clear');
 const pos={x:b.spawn[0],z:b.z+b.depth/2+3};
 walk(pos,0,-4,m.colliders);assert(pos.z<b.z+b.depth/2,'front door enterable');
 const back={x:b.x,z:b.z-b.depth/2-3};
 walk(back,0,4,m.colliders);assert(back.z>b.z-b.depth/2,'back door enterable');
 const solid={x:b.x+b.width/2+2,z:b.z};walk(solid,-4,0,m.colliders);
 assert(solid.x>b.x+b.width/2,'thin wall blocks swept motion');
 // Reach all room centers from the front door on a 0.4m walkability grid.
 const step=.4,origin={x:b.x-b.width/2-2,z:b.z-b.depth/2-2};
 const toKey=(x,z)=>[Math.round((x-origin.x)/step),Math.round((z-origin.z)/step)].join(',');
 const start=toKey(b.spawn[0],b.spawn[2]),seen=new Set([start]),queue=[start];
 for(let i=0;i<queue.length;i++){
  const [ix,iz]=queue[i].split(',').map(Number);
  for(const [dx,dz] of [[1,0],[-1,0],[0,1],[0,-1]]){
   const xx=ix+dx,zz=iz+dz,x=origin.x+xx*step,z=origin.z+zz*step,k=xx+','+zz;
   if(xx<0||zz<0||xx>(b.width+4)/step||zz>(b.depth+6)/step||seen.has(k)||!canStand(x,z,m.colliders))continue;
   seen.add(k);queue.push(k);
  }
 }
 const targets=b.featureSlots.filter(s=>s.position[1]===0).map(s=>[b.x+s.approach[0],b.z+s.approach[2]]);
 for(const [x,z] of targets)assert(seen.has(toKey(x,z)),'reachable room '+b.name+' '+x+','+z);
}
assert(!canStand(m.bounds.maxX+1,0,m.colliders),'play area contained');
for(const r of m.navigation.ramps){
 const p={x:r.x,y:r.y0+1.7,z:r.z0+.5};
 const distance=Math.abs(r.z1-r.z0)+1;
 walk(p,0,-distance,m.colliders,m.navigation);
 assert(Math.abs(p.y-(r.y1+1.7))<.1,'ramp reaches target level '+JSON.stringify(p));
 walk(p,0,distance,m.colliders,m.navigation);
 assert(Math.abs(p.y-(r.y0+1.7))<.1,'ramp returns to ground');
}
assert.equal(floorAt(m.navigation.holes[0].x,0,0,m.navigation),null,'no invisible ground across basement opening');
for(const s of m.slots){
 assert(!m.colliders.some(c=>c.yMax>s.position[1]+.02&&c.yMin<s.position[1]+s.reservedSize[1]-.02&&Math.abs(s.position[0]-c.x)<(s.reservedSize[0]+c.w)/2-.02&&Math.abs(s.position[2]-c.z)<(s.reservedSize[2]+c.d)/2-.02),'reserved volume clear '+s.id);
 assert(canStand(s.approach[0],s.approach[2],m.colliders,.3,s.approach[1]),'clear feature access '+s.id);
 assert.equal(floorAt(s.approach[0],s.approach[2],s.approach[1],m.navigation),s.approach[1],'supported feature access '+s.id);
}
const triangles=gltf.meshes.reduce((n,m)=>n+m.primitives.reduce((s,p)=>s+gltf.accessors[p.indices].count/3,0),0);
assert(triangles<150000);assert(data.length<16000000);
console.log('Building playtest passed:',triangles,'triangles,',data.length,'bytes,',m.buildings.length,'traversable buildings');
