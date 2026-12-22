// Run from project root: node tests/world-quality.test.cjs
// Deterministic gameplay contract tests; no renderer, GPU or external packages.
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const base=path.resolve(__dirname,'..','public');
function load(file,imports,names){
 const source=fs.readFileSync(path.join(base,file),'utf8')
  .replace(/^import .*;\s*$/gm,'')
  .replace(/\bexport\s+(?=(?:const|function|class)\b)/g,'');
 const fn=Function(...Object.keys(imports),source+'\nreturn {'+names.join(',')+'};');
 return fn(...Object.values(imports));
}
const gen=load('map-generator.js',{},['generateMap','seededRandom']);
const catalog=load('building-catalog.js',{},['buildingSpec','OPEN_SITE_TYPES','STYLE_PALETTE']);
const layout=load('world-layout.js',{seededRandom:gen.seededRandom,...catalog},['buildWorldLayout']);
const reference=load('residential-reference.js',{},['makeReferenceHouse','makeReferenceHouseExterior','referenceGableTriangles']);
const interior=load('building-interiors.js',reference,['createInteriorPlan','platformAt','rampSurfaceAt']);
const arch=load('building-architecture.js',reference,['createFacadeParts']);
const physics=load('world-physics.js',{},['sweepHorizontal','ceilingHit','cameraSurfaceFraction','horizontalOverlap']);
const schema=JSON.parse(fs.readFileSync(path.join(base,'map-schema.json'),'utf8'));
const finite=x=>Number.isFinite(x);
let inspected=0,interiors=0,roofed=0,hospitals=0,glass=0;
for(let s=0;s<25;s++){
 const seed='quality-contract-'+s,m=gen.generateMap(schema,seed),w=layout.buildWorldLayout(m,seed);
 assert.equal(w.critical.length,18,'essential POIs remain guaranteed');
 assert.equal(w.undersizedPOIs.length,0,'no undersized hospital/compound');
 assert.ok(w.terrainStats.road>0||w.terrainStats.roads>0);
 assert.ok(w.terrainStats.park>0&&w.terrainStats.water>0,'open spaces and river');
 assert.deepEqual(layout.buildWorldLayout(m,seed).terrainStats,w.terrainStats,'repeatable terrain');
 const ids=new Set();
 for(const b of w.buildings){
  inspected++;
  assert.ok(!ids.has(b.id),'unique building IDs');ids.add(b.id);
  assert.ok(b.width>=8&&b.depth>=9,'minimum interior dimensions');
  const facade=arch.createFacadeParts(b);
  for(const p of Object.values(facade).flat())
   assert.ok([p.x,p.y,p.z,p.w,p.h,p.d].every(finite)&&p.w>0&&p.h>0&&p.d>0,'valid facade');
  if(!b.enterable)continue;
  const i=interior.createInteriorPlan(b);interiors++;
  assert.ok(i.parts.length>0&&i.colliders.length>0,'actual rooms and collision');
  for(const p of i.parts)assert.ok([p.x,p.y,p.z,p.w,p.h,p.d].every(finite),'valid interior');
  for(const c of i.colliders)assert.ok(c.yMin<c.h,'ordered collider');
  glass+=i.parts.filter(p=>p.kind==='window').length;
  if(b.style==='medical'){hospitals++;assert.ok(i.parts.some(p=>p.kind==='fixture'),'medical furniture')}
  if(b.style==='residential'){
   roofed++;assert.equal(i.ramps.filter(x=>x.roof).length,2,'physical two-plane gable roof');
  }
  if(b.entrance?.side){
   const side=b.entrance.side,dx=side==='east'?1:side==='west'?-1:0,
    dz=side==='north'?1:side==='south'?-1:0,door=b.entrance;
   const start={x:door.x+dx*1.5,y:0,z:door.z+dz*1.5};
   const delta={x:-dx*2.2,z:-dz*2.2};
   const moved=physics.sweepHorizontal(start,delta,i.colliders);
   assert.ok(Math.hypot(moved.x-start.x,moved.z-start.z)>2.0,'front entrance stays traversable '+b.type+' '+side);
  }
 }
}
assert.ok(inspected>1000&&interiors>900&&roofed>100&&hospitals>0&&glass>0);
const wall={x:3,z:0,w:.2,d:7,yMin:0,h:4};
const toward=physics.sweepHorizontal({x:0,y:0,z:0},{x:16,z:0},[wall]);
assert.ok(toward.hitX&&toward.x<3&&toward.x>2,'high-speed wall cannot be tunneled');
const back=physics.sweepHorizontal({x:7,y:0,z:0},{x:-16,z:0},[wall]);
assert.ok(back.hitX&&back.x>3,'wall blocks from both sides');
assert.equal(physics.sweepHorizontal({x:0,y:7,z:0},{x:16,z:0},[wall]).hitX,false,'wall does not extend to sky');
assert.equal(physics.sweepHorizontal({x:0,y:0,z:8},{x:16,z:0},[wall]).hitX,false,'solid only within actual depth');
const diagonalPost={x:3,z:3,w:.24,d:.24,yMin:0,h:4};
const diagonal=physics.sweepHorizontal({x:0,y:0,z:0},{x:10,z:10},[diagonalPost]);
assert.ok(diagonal.hitX||diagonal.hitZ,'diagonal high-speed dash collides with small post');
assert.ok(diagonal.x<3.5||diagonal.z<3.5,'diagonal sweep must not end beyond both corner faces');
const slab={x:0,z:0,w:10,d:10,y:3.55,thickness:.22};
const ceiling=physics.ceilingHit(0,2,0,0,[],[slab]);
assert.ok(ceiling!==null&&ceiling>1.20&&ceiling<1.31,'upward jump hits slab underside');
const camera=physics.cameraSurfaceFraction({x:0,y:2.2,z:0},{x:0,y:5,z:0},[slab]);
assert.ok(camera>0&&camera<1,'camera cannot phase through floors');
const result={seeds:25,inspected,interiors,roofed,hospitals,glass,wallSweep:'pass',doorPassages:'pass',ceilings:'pass',cameraPlanes:'pass'};
console.log('PASS — world quality contracts\n'+JSON.stringify(result,null,2));
