// Test-only inventories: run the production HTTP/model code with deterministic gear near the actual forge.
const {FloorfallMatch}=require('../../lib/floorfall-match.cjs'),join=FloorfallMatch.prototype.join;
FloorfallMatch.prototype.join=function(...args){
 const p=join.apply(this,args);if(['UI QA','UI Ally'].includes(args[0])&&!p.uiPlaced){p.uiPlaced=true;p.position=[...this.manifest.slots.find(s=>s.id==='workshop-machine-control').approach];}if(args[0]==='UI QA'&&!p.uiFixture){
  p.uiFixture=true;this.npcs=[];p.position=[...this.manifest.slots.find(s=>s.id==='workshop-machine-control').approach];
  p.inventory={ammo:18,springLegs:1,sprintServos:1,plateArmor:1,gripClaws:1,servoExo:1,chunk:8,scrap:16,parts:4};
  const target=this.crates.find(c=>c.id===this.manifest.slots.find(s=>s.buildingId==='workshop'&&s.kind==='loot').id);for(const c of this.crates)delete c.items.robotCore;target.items.robotCore=1;
 }
 return p;
};
require('../../server.js');
