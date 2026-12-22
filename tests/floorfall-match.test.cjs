const {test}=require('node:test');
const assert=require('node:assert/strict');
const {FloorfallMatch,DATA,crystal,weight}=require('../lib/floorfall-match.cjs');
const manifest=require('../public/assets/floorfall-buildings/manifest.json');
function setup(){const m=new FloorfallMatch(manifest,'test',10000);m.npcs=[];const a=m.join('Alpha','blue'),b=m.join('Beta','blue'),enemy=m.join('Enemy','orange');let time=10000;return {m,a,b,enemy,cmd(p,action,extra={}){time+=250;return m.command(p.id,{seq:p.seq+1,action,...extra},time)},advance(seconds){for(let i=0;i<seconds*10;i++)m.tick(time+=100)},near(p,target){p.position=[target.position[0],target.position[1],target.position[2]+1.8]}}}
function activate(f,p,station){p.yaw=0;p.pitch=-.22;f.cmd(p,'beginChamber',{target:station.id,yaw:p.yaw,pitch:p.pitch});for(let i=0;i<10;i++)f.cmd(p,'holdChamber',{target:station.id,yaw:p.yaw,pitch:p.pitch});}
test('all designated loot and active building stations have valid interaction approaches',()=>{
 const {m,a}=setup();
 for(const target of [...m.crates,...m.stations]){
  const slot=manifest.slots.find(s=>s.id===target.id||(target.id==='forge'&&s.id==='workshop-machine-control')||(target.id==='charger'&&s.id==='data_center-control')||(target.id==='beacon'&&s.id==='capitol_beacon-control'));
  a.position=slot?[...slot.approach]:target.approach||[target.position[0],target.position[1],target.position[2]+2];
  assert(m.canMove(a.position),target.id+' approach collides');assert.doesNotThrow(()=>m.near(a,target,target.kind==='objective'?5:4),target.id);
 }
});
test('finite shared loot, replay safety, capacity and trust boundaries',()=>{
 const {m,a,b,cmd}=setup();const c=m.crates[0];a.position=[...c.position];b.position=[...c.position];const count=c.items.scrap;
 cmd(a,'loot',{target:c.id,item:'scrap',amount:count});assert.equal(c.items.scrap,0);assert.equal(a.inventory.scrap,count);
 m.command(a.id,{seq:a.seq,action:'loot',target:c.id,item:'scrap',amount:count},m.now);assert.equal(a.inventory.scrap,count);
 assert.throws(()=>cmd(b,'loot',{target:c.id,item:'scrap',amount:1}),/available/);
 assert.throws(()=>cmd(a,'loot',{target:c.id,item:'parts',amount:-1}),/quantity/);
 a.position=[-170,0,340];assert.throws(()=>cmd(a,'loot',{target:c.id,item:'parts',amount:1}),/closer/);
 assert.throws(()=>cmd(a,'move',{position:[NaN,0,0],yaw:0}),/position/);
 assert.throws(()=>cmd(a,'move',{position:[9999,0,0],yaw:0}),/rejected/);
 a.position=[...c.position];a.inventory={scrap:192};const before=c.items.parts;assert.throws(()=>cmd(a,'loot',{target:c.id,item:'parts',amount:1}),/full/);assert.equal(c.items.parts,before);
 const slab=m.raySolids.find(s=>s.yMax===0&&s.w>2);assert.equal(m.clear([slab.x,2,slab.z],[slab.x,-2,slab.z]),false);
});
test('manual crystal sharing, refining conserves energy and crafting is atomic',()=>{
 const {m,a,b,cmd,near,advance}=setup();const pile=m.stations.find(s=>s.id==='blue-crystal');near(a,pile);const energy=m.teams.blue.crystal;
 cmd(a,'withdrawCrystal',{target:pile.id,amount:32});assert.equal(m.teams.blue.crystal,energy-32);assert.equal(a.inventory.dust,32);assert.equal(b.inventory.dust,undefined);assert(m.stats(a).speed>m.stats(b).speed);
 const forge=m.stations.find(s=>s.id==='forge');near(a,forge);const before=crystal(a.inventory);cmd(a,'craft',{target:forge.id,recipe:'fragment'});assert.equal(crystal(a.inventory)+crystal(DATA.recipes.fragment.cost),before);advance(DATA.recipes.fragment.seconds+.1);assert.equal(crystal(a.inventory),before);
 const stock=JSON.stringify(a.inventory);assert.throws(()=>cmd(a,'craft',{target:forge.id,recipe:'beaconHousing'}),/materials/);assert.equal(JSON.stringify(a.inventory),stock);
 a.inventory={...DATA.recipes.housing.cost};cmd(a,'craft',{target:forge.id,recipe:'housing'});assert.equal(m.components.length,0);advance(DATA.recipes.housing.seconds+.1);assert.equal(m.components.length,1);assert.equal(m.components[0].position[1],0);assert(weight(a.inventory)===0);
});
test('unique carried Core, owner tracking, death drops and two-person heavy transport',()=>{
 const {m,a,b,cmd,near}=setup();const core=m.teams.blue.core;near(a,core);near(b,core);cmd(a,'takeCore',{target:core.id});assert.equal(a.back,core.id);assert.throws(()=>cmd(b,'takeCore',{target:core.id}),/occupied/);
 b.position=[170,0,340];assert(m.snapshot(b.id).cores.some(c=>c.id===core.id));
 a.invulnerableUntil=0;m.damage(a,200,'test');assert.equal(core.carrier,null);assert.equal(a.back,null);assert.equal(a.alive,false);assert(m.corpses[0].items.rifle===1);
 a.alive=true;a.health=100;a.position=[-140,0,330];b.position=[-140,0,331];m.components.push({id:'big',type:'beaconHousing',kind:'component',name:'Housing',position:[-140,0,330],carriers:[]});
 cmd(a,'carry',{target:'big'});assert.equal(a.hands,'big');assert.throws(()=>cmd(a,'fire',{direction:[0,0,-1]}),/Hands/);cmd(b,'carry',{target:'big'});assert.equal(m.components[0].carriers.length,2);
 b.position[0]+=6;m.tick(m.now+100);assert.equal(a.hands,null);assert.equal(b.hands,null);assert.equal(m.components[0].carriers.length,0);
});
test('body reconstruction spends once, pauses under attack, and restores no equipment',()=>{
 const f=setup(),{m,a,b,enemy,cmd,near,advance}=f;b.invulnerableUntil=0;m.damage(b,200);const pod=m.stations.find(s=>s.id==='blue-fabricator');near(a,pod);const before={...m.teams.blue.stock};
 activate(f,a,pod);for(const [k,n]of Object.entries(DATA.bodyCost))assert.equal(m.teams.blue.stock[k],before[k]-n);
 assert.throws(()=>activate(f,a,pod),/busy/);
 enemy.position=[...pod.position];const remaining=m.pending[0].remaining;advance(2);assert.equal(b.alive,false);assert.equal(m.pending[0].remaining,remaining);
 enemy.position=[170,0,340];advance(6);assert.equal(b.alive,true);assert.equal(b.life,2);assert.equal(b.equipment.weapon,null);assert.equal(b.mag,0);
 b.invulnerableUntil=0;m.damage(b,200);m.teams.blue.stock={};assert.throws(()=>activate(f,a,pod),/materials/);assert.equal(m.pending.length,0);
});
test('pending viable body prevents attrition; destroyed or occupied chamber cannot stall defeat',()=>{
 for(const blocked of ['none','destroyed','occupied']){
  const f=setup(),{m,a,b,enemy,cmd,near,advance}=f,pod=m.stations.find(s=>s.id==='blue-fabricator');b.invulnerableUntil=0;m.damage(b,200);near(a,pod);activate(f,a,pod);a.invulnerableUntil=0;m.damage(a,200);
  if(blocked==='destroyed')pod.health=0;if(blocked==='occupied')enemy.position=[...pod.position];advance(.1);
  assert.equal(m.phase,blocked==='none'?'playing':'finished');if(blocked==='none'){advance(6);assert(b.alive)}else assert.equal(m.winner,'orange');
 }
});
for(const route of ['ascension','beacon'])test(route+' requires materials, component(s), charged Core and defended timer',()=>{
 const {m,a,b,enemy,cmd,near,advance}=setup(),s=m.stations.find(s=>s.id===route),core=m.teams.blue.core;
 near(a,s);assert.throws(()=>cmd(a,'activate',{target:s.id}),/required/);a.inventory={...DATA.objectives[route].cost};cmd(a,'buildObjective',{target:s.id});assert.equal(s.built,true);
 for(const type of DATA.objectives[route].components){m.components.push({id:type,type,position:[...s.position],carriers:[],name:type});near(a,s);cmd(a,'carry',{target:type});if(type==='beaconHousing'){assert.throws(()=>cmd(a,'installComponent',{target:s.id}),/Two/);near(b,s);cmd(b,'carry',{target:type})}cmd(a,'installComponent',{target:s.id})}
 core.position=[...s.position];near(a,core);cmd(a,'takeCore',{target:core.id});assert.throws(()=>cmd(a,'installCore',{target:s.id}),/75/);core.charge=75;cmd(a,'installCore',{target:s.id});cmd(a,'activate',{target:s.id});advance(2);assert(s.progress>1);
 near(enemy,s);advance(3);assert.equal(s.progress,0);enemy.position=[170,0,340];
 cmd(a,'takeCore',{target:core.id});assert.equal(s.active,false);assert.equal(s.progress,0);cmd(a,'installCore',{target:s.id});cmd(a,'activate',{target:s.id});advance(DATA.objectives[route].seconds+1);assert.equal(m.winner,'blue');assert.equal(m.reason,s.name);
});
test('rifle ammunition, neutral retaliation, robot chassis and shield/heat costs',()=>{
 const {m,a,cmd}=setup();a.position=[-150,0,330];m.npcs=[{id:'robot',name:'Robot',kind:'robot',health:50,maxHealth:50,position:[-150,0,325],home:[-150,0,325],hostile:false,attackAt:999999}];
 cmd(a,'fire',{direction:[0,0,-1]});cmd(a,'fire',{direction:[0,0,-1]});assert.equal(m.npcs[0].health,0);assert.equal(a.mag,10);assert.equal(m.corpses.at(-1).name,'Broken robot chassis');
 a.inventory={syringe:1,dust:8};a.equipment.utility='shield';a.health=50;cmd(a,'heat');assert.equal(a.inventory.syringe,0);assert.equal(a.health,75,'the syringe is a quick heal of 25');cmd(a,'rechargeShield');assert.equal(a.inventory.dust,4);assert.equal(a.shield,30);
});
test('Take All shares one transaction, leaves weight/slot overflow and cannot duplicate',()=>{
 const {m,a,b,cmd}=setup(),c=m.crates[0];c.items={scrap:4,parts:2,tool:3,ammo:10};a.position=[...c.position];b.position=[...c.position];a.inventory={scrap:180};
 cmd(a,'lootAll',{target:c.id});assert(weight(a.inventory)<=48);assert.equal(a.inventory.scrap,184);assert.equal(a.inventory.parts,2);assert.equal(c.items.tool,3);assert.equal(c.items.ammo,0);
 const before=JSON.stringify(a.inventory);m.command(a.id,{seq:a.seq,action:'lootAll',target:c.id},m.now);assert.equal(JSON.stringify(a.inventory),before);
 b.inventory={tool:2};b.classId='acrobat';assert.throws(()=>cmd(b,'lootAll',{target:c.id}),/full/);b.classId='crafter';cmd(b,'lootAll',{target:c.id});assert.equal(b.inventory.tool,5);assert.equal(c.items.tool,0);
});
test('class slots apply to loot, crafting, equipping and physical carry, and survive resume',()=>{
 const {m,a,cmd}=setup();assert.equal(m.join('Resume','orange',a.id,m.now,'crafter').classId,'basic');assert.throws(()=>m.join('Bad','blue',null,m.now,'unknown'),/class/);
 a.classId='acrobat';a.inventory={tool:2,scrap:6,parts:1};const before=JSON.stringify(a.inventory);assert.throws(()=>cmd(a,'quickCraft',{recipe:'tool'}),/slots/);assert.equal(JSON.stringify(a.inventory),before);
 cmd(a,'equip',{item:'tool'});assert.equal(m.largeUsed(a),2);a.equipment.tool=null;cmd(a,'equip',{item:'tool'});assert.equal(m.largeUsed(a),1);
 const core=m.teams.blue.core;a.position=[...core.position];cmd(a,'takeCore',{target:core.id});assert.equal(m.largeUsed(a),2);const c=m.crates[0];a.position=[...c.position];c.items={boots:1};assert.throws(()=>cmd(a,'loot',{target:c.id,item:'boots',amount:1}),/slots/);
 assert.equal(m.snapshot(a.id).me.largeSlots,2);assert.equal(m.snapshot(a.id).me.largeUsed,2);
});
test('quick crafts work away from forge, spend once and reject advanced recipes atomically',()=>{
 const {m,a,cmd,advance}=setup();a.position=[-150,0,330];a.inventory={scrap:8,dust:8,bioflesh:1};cmd(a,'quickCraft',{recipe:'ammo'});assert.equal(a.inventory.ammo,undefined);assert.equal(a.inventory.scrap,0);advance(DATA.recipes.ammo.seconds+.1);
 m.command(a.id,{seq:a.seq,action:'quickCraft',recipe:'ammo'},m.now);assert.equal(a.inventory.ammo,20);cmd(a,'quickCraft',{recipe:'syringe'});advance(DATA.recipes.syringe.seconds+.1);assert.equal(a.inventory.syringe,1);
 a.inventory={...DATA.recipes.rifle.cost};const before=JSON.stringify(a.inventory);assert.throws(()=>cmd(a,'quickCraft',{recipe:'rifle'}),/forge/);assert.equal(JSON.stringify(a.inventory),before);assert.throws(()=>cmd(a,'quickCraft',{recipe:'__proto__'}),/Unknown/);
});
test('chamber stops on release, leaving range or heartbeat timeout without spending',()=>{
 for(const interruption of ['release','move','timeout']){
  const {m,a,b,cmd,near,advance}=setup(),pod=m.stations.find(s=>s.id==='blue-fabricator');b.invulnerableUntil=0;m.damage(b,200);near(a,pod);const stock=JSON.stringify(m.teams.blue.stock);
  cmd(a,'beginChamber',{target:pod.id,yaw:0,pitch:-.22});assert(a.channel);assert.equal(m.pending.length,0);
  if(interruption==='release')cmd(a,'cancelChamber');
  if(interruption==='move')a.position[0]+=8;
  advance(3);assert.equal(a.channel,null,interruption);assert.equal(m.pending.length,0);assert.equal(JSON.stringify(m.teams.blue.stock),stock);
 }
});
test('chamber hold survives nearby movement, looking away, damage and other actions',()=>{
 const {m,a,b,cmd,near}=setup(),pod=m.stations.find(s=>s.id==='blue-fabricator');b.invulnerableUntil=0;m.damage(b,200);near(a,pod);a.yaw=Math.PI;a.pitch=.8;
 cmd(a,'beginChamber',{target:pod.id});a.position[0]+=1.2;a.invulnerableUntil=0;m.damage(a,1);a.mag=10;cmd(a,'reload');assert(a.channel);
 for(let i=0;i<10;i++){a.yaw+=.3;cmd(a,'holdChamber',{target:pod.id});}
 assert.equal(m.pending.length,1);assert.equal(m.pending[0].player,b.id);assert.equal(m.teams.blue.stock.scrap,8);
});
test('two simultaneous chamber holds can only spend for one body; legacy instant activation is rejected',()=>{
 const {m,a,b,cmd,near}=setup(),pod=m.stations.find(s=>s.id==='blue-fabricator'),ally=m.join('Helper','blue');b.invulnerableUntil=0;m.damage(b,200);near(a,pod);near(ally,pod);const stock={...m.teams.blue.stock};
 for(const p of [a,ally])cmd(p,'beginChamber',{target:pod.id,yaw:0,pitch:-.22});
 for(let i=0;i<7;i++)for(const p of [a,ally])cmd(p,'holdChamber',{target:pod.id,yaw:0,pitch:-.22});
 assert.equal(m.pending.length,1);for(const [id,n]of Object.entries(DATA.bodyCost))assert.equal(m.teams.blue.stock[id],stock[id]-n);assert.throws(()=>cmd(a,'fabricate',{target:pod.id,player:b.id}),/Unknown/);
});
test('claim and repair use the same timed chamber interaction and recheck costs at completion',()=>{
 const f=setup(),{m,a,cmd,near}=f,pod={id:'claim-test',kind:'fabricator',name:'Test chamber',position:[-150,0,330],approach:[-150,0,332],team:null,health:100};m.stations.push(pod);near(a,pod);a.inventory={boards:1,battery:1,scrap:5,parts:1};
 activate(f,a,pod);assert.equal(pod.team,'blue');assert.equal(a.inventory.boards,0);pod.health=50;activate(f,a,pod);assert.equal(pod.health,100);assert.equal(a.inventory.scrap,0);
 pod.health=50;a.inventory={scrap:5,parts:1};cmd(a,'beginChamber',{target:pod.id,yaw:0,pitch:-.22});a.inventory.scrap=0;for(let i=0;i<10;i++)cmd(a,'holdChamber',{target:pod.id,yaw:0,pitch:-.22});assert.equal(pod.health,50);assert.equal(a.inventory.parts,1);assert.equal(a.channel,null);
});
test('crafting runs one timed batch, rejects spam without spending, and never repeats automatically',()=>{
 const {m,a,cmd,advance}=setup();a.inventory={scrap:80,ammo:0};cmd(a,'quickCraft',{recipe:'ammo'});assert.equal(a.inventory.scrap,72);assert.equal(a.inventory.ammo,0);assert.equal(a.craft.duration,DATA.recipes.ammo.seconds);
 for(let i=0;i<3;i++)assert.throws(()=>cmd(a,'quickCraft',{recipe:'ammo'}),/current batch/);assert.equal(a.inventory.scrap,72);assert.equal(a.inventory.ammo,0);assert(a.craft.remaining>0);
 advance(2);assert.equal(a.inventory.ammo,20);assert.equal(a.craft,null);advance(10);assert.equal(a.inventory.ammo,20);assert.equal(a.inventory.scrap,72);
});
test('craft cancellation refunds once, reserves weight/slots, and death drops ingredients without output',()=>{
 const {m,a,cmd}=setup();a.classId='acrobat';a.inventory={tool:1,scrap:6,parts:1};cmd(a,'quickCraft',{recipe:'tool'});assert.equal(m.largeUsed(a),2);assert.equal(m.reservedWeight(a),2.25);
 const crate=m.crates[0];a.position=[...crate.position];crate.items={tool:1};assert.throws(()=>cmd(a,'loot',{target:crate.id,item:'tool',amount:1}),/slots/);
 cmd(a,'cancelCraft');assert.equal(a.inventory.scrap,6);assert.equal(a.inventory.parts,1);cmd(a,'cancelCraft');assert.equal(a.inventory.scrap,6);
 cmd(a,'quickCraft',{recipe:'tool'});a.invulnerableUntil=0;m.damage(a,200);assert.equal(a.craft,null);assert.equal(m.corpses.at(-1).items.scrap,6);assert.equal(m.corpses.at(-1).items.tool,2);
});
test('crafting slice 4 body mods are server-owned: one Core, forge crafting, two-slot Exo, charge, stats, damage and wreck',()=>{
 const {m,a,cmd,near,advance}=setup();const forge=m.stations.find(s=>s.id==='forge');near(a,forge);
 assert.equal(m.crates.filter(c=>c.items.robotCore===1).length,1,'exactly one Overclocked Robot Core per match');
 a.inventory={parts:3,scrap:1,battery:1,boards:1};cmd(a,'craft',{target:forge.id,recipe:'springLegs'});advance(DATA.recipes.springLegs.seconds+.1);assert.equal(a.inventory.springLegs,1);
 const base=m.stats(a).jump;cmd(a,'equip',{item:'springLegs'});assert.equal(a.equipment.legs,'springLegs');assert.ok(Math.abs(m.stats(a).jump-base*1.25)<1e-9,'spring legs multiply server jump');
 a.inventory={scrap:3,battery:1,robotCore:1};cmd(a,'craft',{target:forge.id,recipe:'servoExo'});advance(DATA.recipes.servoExo.seconds+.1);assert.equal(a.inventory.servoExo,1);
 cmd(a,'equip',{item:'servoExo'});assert.equal(a.equipment.legs,'servoExo');assert.equal(a.equipment.arms,'servoExo','exo covers arms');assert.equal(a.inventory.springLegs,1,'displaced legs mod returns to satchel');
 a.inventory.chunk=1;cmd(a,'chargeBody',{target:forge.id,slot:'arms'});assert.deepEqual(a.bodyCharged,['servoExo'],'charge applies once to the whole mod');assert.equal(a.inventory.chunk,0);
 assert.throws(()=>cmd(a,'chargeBody',{target:forge.id,slot:'legs'}),/Already charged/);
 assert.throws(()=>cmd(a,'chargeBody',{target:forge.id,slot:'torso'}),/Equip a body mod/);
  a.inventory.gripClaws=1;cmd(a,'equip',{item:'gripClaws'});assert.equal(a.equipment.legs,null,'claws displace the exo from both slots');assert.equal(a.equipment.arms,'gripClaws');assert.equal(a.inventory.servoExoCharged,1,'charged exo is stored as its variant');assert.equal(a.inventory.servoExo||0,0);assert.equal(a.bodyCharged.length,0,'charge leaves the slot with the mod');
 assert.equal(m.stats(a).cling,2);
 a.shield=0;a.invulnerableUntil=0;a.health=100;a.inventory.plateArmor=1;cmd(a,'equip',{item:'plateArmor'});m.damage(a,40,'test');assert.equal(a.health,100-40*.75,'plate armor reduces damage');
 a.inventory={};a.health=10;a.invulnerableUntil=0;a.equipment.legs='servoExo';a.equipment.arms='servoExo';a.bodyCharged=['servoExo'];m.damage(a,40,'test');
 const wreck=m.corpses[m.corpses.length-1];assert.equal(wreck.items.servoExoCharged,1,'two-slot charged mod drops once, still charged');assert.equal(wreck.items.servoExo||0,0);assert.equal(a.bodyCharged.length,0);assert.equal(a.equipment.legs,null);
});
test('crafting slice 5 rares: one Jet Turbine and Gravity Lens per match, Jet Pack and Grav Boots stats, back load grounds jets',()=>{
 const {m,a,cmd,near,advance}=setup();const forge=m.stations.find(s=>s.id==='forge');near(a,forge);
 for(const rare of ['jetTurbine','gravityLens'])assert.equal(m.crates.filter(c=>c.items[rare]===1).length,1,'exactly one '+rare+' per match');
 assert.equal(m.stats(a).jetBursts,0);assert.equal(m.stats(a).airJumps,0);
 a.inventory={jetTurbine:1,battery:2,gravityLens:1,parts:2};
 cmd(a,'craft',{target:forge.id,recipe:'jetPack'});advance(DATA.recipes.jetPack.seconds+.1);
 cmd(a,'craft',{target:forge.id,recipe:'gravBoots'});advance(DATA.recipes.gravBoots.seconds+.1);
 cmd(a,'equip',{item:'jetPack'});cmd(a,'equip',{item:'gravBoots'});
 assert.equal(a.equipment.mobility,'jetPack');assert.equal(a.equipment.legs,'gravBoots');
 assert.equal(m.stats(a).jetBursts,3);assert.equal(m.stats(a).airJumps,1);
 a.inventory.chunk=2;cmd(a,'chargeBody',{target:forge.id,slot:'mobility'});cmd(a,'chargeBody',{target:forge.id,slot:'legs'});
 assert.equal(m.stats(a).jetBursts,5);assert.equal(m.stats(a).airJumps,2);
 a.back='housing';assert.equal(m.stats(a).jetBursts,0,'a back load grounds the jet pack');a.back=null;
 a.inventory.springLegs=1;cmd(a,'equip',{item:'springLegs'});assert.equal(a.inventory.gravBootsCharged,1,'charged boots keep their charge in the satchel');assert.equal(m.stats(a).airJumps,0);
});
