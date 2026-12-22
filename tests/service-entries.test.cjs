const {test}=require('node:test'),assert=require('node:assert/strict'),{FloorfallMatch,DATA,validateData}=require('../lib/floorfall-match.cjs'),manifest=require('../public/assets/floorfall-buildings/manifest.json');
function setup(){const m=new FloorfallMatch(manifest,'ENTRIES',10000);m.npcs=[];const a=m.join('Alpha','blue'),b=m.join('Beta','blue');a.inventory={scrap:8,battery:2,parts:2};let now=10000;return {m,a,b,cmd(p,action,extra={}){return m.command(p.id,{seq:p.seq+1,action,...extra},now+=10)}}}
test('invalid entry IDs, dimensions and costs fail before serving a match',()=>{for(const change of [d=>d.entries.push({...d.entries[0]}),d=>d.entries[0].box.w=0,d=>d.entries[0].cost={missing:1}]){const d=structuredClone(DATA);change(d);assert.throws(()=>validateData(d),/floorfall-data/)} });
test('entry blockers fit existing ground-level Boolean apertures and preserve side walls/headroom',()=>{
 assert.equal(DATA.entries.length,3);assert.equal(new Set(DATA.entries.map(e=>e.box.id)).size,3);
 for(const e of DATA.entries){const b=e.box,building=manifest.buildings.find(q=>q.templateId===e.building);assert.equal(b.z,building.z-building.depth/2);assert(b.w>=2.4&&b.yMax>=4.8);
  for(const x of [b.x-b.w/2+.05,b.x,b.x+b.w/2-.05])for(const y of [.1,2,4.7])assert(!manifest.colliders.some(c=>x>c.x-c.w/2+.01&&x<c.x+c.w/2-.01&&b.z>c.z-c.d/2-.01&&b.z<c.z+c.d/2+.01&&y>c.yMin+.01&&y<c.yMax-.01),'opening clear in exported collision: '+e.id);
  assert(manifest.colliders.some(c=>Math.abs(c.z-b.z)<.01&&c.yMin>=4.79&&Math.abs(c.x-b.x)<.01),'lintel remains solid');
 }
});
test('each service opening changes shared movement/sight once and late joiners see it open',()=>{
 const {m,a,b,cmd}=setup();for(const e of m.entries){a.position=[e.box.x,0,e.box.z-2];const left=[e.box.x,1.4,e.box.z-1],right=[e.box.x,1.4,e.box.z+1];assert(!m.canMove([e.box.x,0,e.box.z]));assert(!m.clear(left,right));const before={...a.inventory};cmd(a,'openEntry',{target:e.id});assert(e.opened);assert(m.canMove([e.box.x,0,e.box.z]));assert(m.clear(left,right));for(const [id,n]of Object.entries(e.cost))assert.equal(a.inventory[id],before[id]-n);
  assert(m.snapshot(b.id).entries.find(q=>q.id===e.id).opened);const paid={...a.inventory};assert.throws(()=>cmd(b,'openEntry',{target:e.id}),/Already open/);assert.deepEqual(a.inventory,paid);
 }const late=m.join('Late','orange');assert(m.snapshot(late.id).entries.every(e=>e.opened));
});
test('reach, equipped tools, line of sight and missing material checks reject before charging',()=>{
 const {m,a,cmd}=setup(),e=m.entries[0];a.position=[e.box.x,0,e.box.z-2];a.equipment.tool=null;const before={...a.inventory};assert.throws(()=>cmd(a,'openEntry',{target:e.id}),/salvage tool/);a.equipment.tool='tool';a.position[1]=5.6;assert.throws(()=>cmd(a,'openEntry',{target:e.id}),/within/);a.position[1]=0;const wall={x:e.box.x,z:e.box.z-1,w:4,d:.3,yMin:0,yMax:4};m.raySolids.push(wall);assert.throws(()=>cmd(a,'openEntry',{target:e.id}),/Blocked/);m.raySolids=m.raySolids.filter(c=>c!==wall);assert.deepEqual(a.inventory,before);a.inventory.scrap=0;assert.throws(()=>cmd(a,'openEntry',{target:e.id}),/Missing/);assert(!e.opened);assert.equal(m.snapshot(a.id).entries[0].shortage.scrap,2);
});
test('opposing simultaneous attempts charge once; a rejected replay cannot reopen or reclose',()=>{
 const {m,a,b,cmd}=setup(),e=m.entries[1];for(const p of [a,b]){p.position=[e.box.x,0,e.box.z-2];p.inventory={battery:1}}cmd(a,'openEntry',{target:e.id});assert.throws(()=>cmd(b,'openEntry',{target:e.id}),/Already open/);assert.equal(a.inventory.battery,0);assert.equal(b.inventory.battery,1);const seq=a.seq;m.command(a.id,{seq,action:'openEntry',target:e.id},m.now);assert.equal(a.inventory.battery,0);assert(e.opened);
});
