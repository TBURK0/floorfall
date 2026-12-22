const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const root=path.resolve(__dirname,'../public');
const source=fs.readFileSync(path.join(root,'template-loot.js'),'utf8').replaceAll('export ','');
const {createFeatures,takeLoot,featureInReach,placeTemplateSlots}=Function(source+';return {createFeatures,takeLoot,featureInReach,placeTemplateSlots}')();
const manifest=JSON.parse(fs.readFileSync(path.join(root,'assets/floorfall-buildings/manifest.json'))),slots=manifest.slots;
for(const building of manifest.buildings){
 const placed=placeTemplateSlots(building,building.x,building.z,'test-instance');
 assert.deepEqual(placed.map(s=>s.position),slots.filter(s=>s.buildingId===building.templateId).map(s=>s.position),'local template anchors reproduce placements');
 assert(placed.every(s=>s.id.startsWith('test-instance:')),'instance IDs prevent shared crate state');
}
const a=createFeatures(slots,'floorfall-templates-1'),b=createFeatures(slots,'floorfall-templates-1');
assert.deepEqual(a,b,'seed reproduces features and contents');
const chest=a.find(f=>f.kind==='loot'),inventory={};
assert(chest.items.length>0);assert(takeLoot(chest,inventory));const once={...inventory};assert(!takeLoot(chest,inventory));assert.deepEqual(inventory,once,'no duplicate loot');
assert.throws(()=>createFeatures([{...slots[0],spawnChance:2}],'x'));
assert.throws(()=>createFeatures([slots[0],slots[0]],'x'));
const f={...b[0],active:true,position:[0,0,0]};
const player={x:0,y:1.7,z:2},direction={x:0,y:-.2,z:-1};
assert.equal(featureInReach(player,direction,[f],[]),f);
assert.equal(featureInReach(player,direction,[f],[{x:0,z:1,w:2,d:.1,yMin:0,yMax:3}]),null,'no through-wall opening');
assert.equal(featureInReach({...player,y:5.1},direction,[f],[]),null,'no cross-floor opening');
const rolls=Array.from({length:100},(_,i)=>createFeatures(slots,String(i)).find(f=>f.kind==='respawn').active);
assert(rolls.includes(true)&&rolls.includes(false),'optional chamber presence varies');
const catalog=fs.readFileSync(path.join(root,'building-catalog.js'),'utf8').replaceAll('export ','');
const {BUILDING_CATALOG}=Function(catalog+';return {BUILDING_CATALOG}')();
const templates=fs.readFileSync(path.join(root,'building-templates.js'),'utf8').replace(/^import .*;\r?\n/,'').replaceAll('export ','');
const list=Function('BUILDING_CATALOG',templates+';return BUILDING_TEMPLATES')(BUILDING_CATALOG);
assert.equal(list.length,Object.keys(BUILDING_CATALOG).length);assert(list.every(t=>t.purpose&&t.reservations.loot>0));
console.log('Template loot passed: deterministic rolls, one-time collection, access boundaries, optional features and full catalog queue.');
