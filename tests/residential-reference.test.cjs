// Run: node tests/residential-reference.test.cjs
// Standalone deterministic contracts for the FIRST curated reference house.
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const base=path.resolve(__dirname,'..','public');
function moduleFrom(file,deps,names){
 const source=fs.readFileSync(path.join(base,file),'utf8')
  .replace(/^import .*$/gm,'').replace(/\bexport\s+(?=(?:const|function|class)\b)/g,'');
 return Function(...Object.keys(deps),source+'\nreturn {'+names.join(',')+'};')(...Object.values(deps));
}
const generator=moduleFrom('map-generator.js',{},['generateMap','seededRandom']);
const catalog=moduleFrom('building-catalog.js',{},['buildingSpec','OPEN_SITE_TYPES','STYLE_PALETTE']);
const layouts=moduleFrom('world-layout.js',{seededRandom:generator.seededRandom,...catalog},['buildWorldLayout']);
const house=moduleFrom('residential-reference.js',{},['makeReferenceHouse','makeReferenceHouseExterior','referenceGableTriangles','referenceHouseRoomSpec']);
const plan=moduleFrom('building-interiors.js',{makeReferenceHouse:house.makeReferenceHouse},['createInteriorPlan','rampSurfaceAt','platformAt']);
const physics=moduleFrom('world-physics.js',{},['sweepHorizontal','horizontalOverlap','verticalOverlap','ceilingHit']);
const schema=JSON.parse(fs.readFileSync(path.join(base,'map-schema.json'),'utf8'));
const transform=(b,u,v)=>{
 switch(b.entrance.side){
  case 'south':return{x:b.worldX+u,z:b.worldZ+v};
  case 'north':return{x:b.worldX-u,z:b.worldZ-v};
  case 'east':return{x:b.worldX-v,z:b.worldZ+u};
  case 'west':return{x:b.worldX+v,z:b.worldZ-u};
  default:throw Error('Unexpected orientation');
 }
};
function reaches(b,interior,target){
 const side=b.entrance.side,W=['east','west'].includes(side)?b.depth:b.width,
  D=['east','west'].includes(side)?b.width:b.depth,step=.4;
 const start={u:0,v:-D/2+1.3},end={u:(target==='upstairs'?1:-1)*(W/2-1.45),v:-D/2+2.28};
 const grid=p=>[Math.round(p.u/step),Math.round(p.v/step)];
 const a=grid(start),finish=grid(end),seen=new Set([a.join(',')]),queue=[[...a]];
 const wall=(ix,iz)=>{
  const u=ix*step,v=iz*step;
  if(Math.abs(u)>W/2-.4||Math.abs(v)>D/2-.4)return true;
  const point=transform(b,u,v);
  return interior.colliders.some(o=>physics.horizontalOverlap(point.x,point.z,.36,o)&&physics.verticalOverlap(0,2.05,o));
 };
 assert.ok(!wall(...a),'foyer must be traversable');
 assert.ok(!wall(...finish),'both stair entry points must be traversable');
 for(let i=0;i<queue.length;i++){
  const [u,v]=queue[i];
  if(Math.hypot(u-finish[0],v-finish[1])*step<.56)return true;
  for(const [du,dv] of [[1,0],[-1,0],[0,1],[0,-1]]){
   const x=u+du,z=v+dv,k=x+','+z;
   if(!seen.has(k)&&!wall(x,z)){seen.add(k);queue.push([x,z])}
  }
 }
 return false;
}
let buildings=0,rooms=0,stairs=0,doorways=0;
const orientations=new Set(),assets=new Set();
let decorativeColliders=0,totalFurniture=0;
for(let i=0;i<80;i++){
 const seed='house-contract-'+i,m=generator.generateMap(schema,seed),world=layouts.buildWorldLayout(m,seed);
 assert.equal(world.critical.length,18);
 const references=world.buildings.filter(b=>b.referenceHouse);
 assert.equal(references.length,1,'exactly one reference house per generated city');
 const b=references[0],h=plan.createInteriorPlan(b),facade=house.makeReferenceHouseExterior(b);
 const triangle=house.referenceGableTriangles(b);
 assert.equal(world.referenceHouseId,b.id);
 assert.equal(b.floors,2);
 assert.equal(b.basements,1);
 assert.ok(b.width>=14&&b.depth>=14);
 assert.ok(world.sites.find(s=>s.id===b.siteId)?.referenceHouse);
 assert.equal(h.house,true);assert.equal(h.reference,true);
 assert.equal(h.platforms.length,10);
 assert.equal(h.ramps.length,4);
 assert.equal(triangle.length,2,'real roof-end triangles');
 for(const tri of triangle){
  assert.ok(tri.every(p=>[p.x,p.y,p.z].every(Number.isFinite)));
  // Gable end triangles must be parallel to the actual roof pitch (V),
  // not rotated 90 degrees from the roof and stair collision surfaces.
  const localU=p=>{
   const dx=p.x-b.worldX,dz=p.z-b.worldZ;
   return b.entrance.side==='south'?dx:b.entrance.side==='north'?-dx:
    b.entrance.side==='east'?dz:-dz;
  };
  const localV=p=>{
   const dx=p.x-b.worldX,dz=p.z-b.worldZ;
   return b.entrance.side==='south'?dz:b.entrance.side==='north'?-dz:
    b.entrance.side==='east'?-dx:dx;
  };
  assert.ok(Math.abs(localU(tri[0])-localU(tri[1]))<.001,'gable must be at constant U');
  assert.ok(Math.abs(localU(tri[1])-localU(tri[2]))<.001,'ridge and endwall must align');
  assert.ok(localV(tri[0])*localV(tri[1])<0,'gable base spans roof pitch');
  assert.ok(Math.abs(localV(tri[2]))<.001,'gable ridge is centered');
 }
 assert.ok(facade.siding.length>20&&facade.roof.length>8,'house has layered siding and roof details');
 assert.ok(facade.masonry.length>0&&facade.accent.length>0);
 assert.ok(h.parts.length>300&&h.colliders.length>90);
 assert.ok(h.parts.every(p=>[p.x,p.y,p.z,p.w,p.h,p.d].every(Number.isFinite)));
 assert.ok(h.colliders.every(p=>p.h>p.yMin));
 const roomSpec=house.referenceHouseRoomSpec(b);
 assert.equal(roomSpec.rooms.length,6,'six spacious connected zones, not a maze of rooms');
 assert.ok(roomSpec.requestedClearHall>=3.35,'central corridor must be generous');
 assert.equal(roomSpec.decorativeCollision,false,'furniture is not gameplay collision');
 assert.ok(roomSpec.furnishings.length<=8,'reference house clutter limit');
 for(const p of h.parts){
  if(!p.furniture)continue;
  totalFurniture++;
  assets.add(p.furniture);
  assert.equal(p.decorative,true,'visual props are marked nonphysical');
  // Decorations intentionally pass through player capsule; no collision volume
  // may reuse a prop's bounding shape.
  const same=h.colliders.filter(c=>Math.abs(c.x-p.x)<.005&&Math.abs(c.z-p.z)<.005&&
   Math.abs(c.w-p.w)<.005&&Math.abs(c.d-p.d)<.005);
  decorativeColliders+=same.length;
  assert.equal(same.length,0,'furniture cannot block fast traversal');
 }
 // Hall / threshold centerline across every floor is a no-prop corridor.
 for(const p of h.parts.filter(q=>q.furniture)){
  const local=transform(b,0,0),center={x:p.x-local.x,z:p.z-local.z};
  const u=b.entrance.side==='south'?center.x:b.entrance.side==='north'?-center.x:
   b.entrance.side==='east'?center.z:-center.z;
  assert.ok(Math.abs(u)>roomSpec.requestedClearHall/2+.15,
   'all furniture is outside the central movement lane');
 }
 const D=['east','west'].includes(b.entrance.side)?b.width:b.depth;
 const start=transform(b,0,-D/2-1.8),end=transform(b,0,-D/2+1.2);
 const moved=physics.sweepHorizontal({x:start.x,y:0,z:start.z},
  {x:end.x-start.x,z:end.z-start.z},h.colliders);
 assert.ok(Math.hypot(moved.x-end.x,moved.z-end.z)<.08,'front door and porch are clear');
 doorways++;
 for(const r of h.ramps){
  for(let j=0;j<=10;j++){
   const t=j/10,coord=r.coord0+(r.coord1-r.coord0)*t;
   const x=r.axis==='x'?coord:r.cross,z=r.axis==='z'?coord:r.cross;
   const y=plan.rampSurfaceAt(r,x,z);
   assert.ok(Math.abs(y-(r.y0+(r.y1-r.y0)*t))<.001,'stair and roof heights agree');
   const blocker=h.colliders.find(o=>physics.horizontalOverlap(x,z,.36,o)&&physics.verticalOverlap(y,2.05,o));
   assert.ok(!blocker,'no collider intersects a flight/roof centerline');
  }
  if(r.kind!=='roof')stairs++;
 }
 assert.ok(reaches(b,h,'upstairs'),'foyer reaches ground-to-first flight');
 assert.ok(reaches(b,h,'cellar'),'foyer reaches cellar flight');
 const porch=h.colliders.filter(c=>c.kind==='porch');
 assert.equal(porch.length,3,'porch canopy and posts have physical volumes');
 const outside=transform(b,0,-D/2-1.25);
 const hit=physics.ceilingHit(0,2.7,outside.x,outside.z,h.colliders,h.platforms,h.ramps,plan.rampSurfaceAt);
 assert.ok(hit!==null&&hit>1,'jump must hit porch canopy underside');
 orientations.add(b.entrance.side);buildings++;rooms+=h.parts.length;
}
assert.equal(orientations.size,4,'all facing directions were exercised');
for(const key of ['sofa','doubleBed','cabinet','singleBed','kitchenCabinet','electricStove','kitchenFridge'])
 assert.ok(assets.has(key),'sparse wall-side furnishing '+key);
assert.equal(decorativeColliders,0,'zero furniture collision across 80 seeds');
console.log('PASS reference house QA: '+JSON.stringify({
 seeds:80,buildings,roomPieces:rooms,stairFlights:stairs,doors:doorways,
 orientations:[...orientations],furnitureSlots:[...assets],totalFurniture,decorativeColliders
}));
