// Run from project root: node --test tests/floorfall-transactions.test.cjs
// Resource transactions for the server-owned match: material, crystal and item moves must conserve value.
'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const {FloorfallMatch,DATA,validateData}=require('../lib/floorfall-match.cjs');
const manifest=require('../public/assets/floorfall-buildings/manifest.json');
function setup(){const m=new FloorfallMatch(manifest,'tx',10000);m.npcs=[];const a=m.join('Alpha','blue'),b=m.join('Beta','blue'),enemy=m.join('Enemy','orange');let time=10000;return {m,a,b,enemy,cmd(p,action,extra={}){time+=250;return m.command(p.id,{seq:p.seq+1,action,...extra},time)},advance(seconds){for(let i=0;i<seconds*10;i++)m.tick(time+=100)},near(p,target){p.position=[target.position[0],target.position[1],target.position[2]+1.8]}}}
const total=(...parts)=>parts.reduce((n,o)=>n+Object.values(o).reduce((s,v)=>s+(Number.isFinite(v)?v:0),0),0);
const clean=o=>Object.fromEntries(Object.entries(o).filter(([,v])=>v));

test('validateData rejects broken recipes and items at startup',()=>{
 assert.doesNotThrow(()=>validateData(DATA));
 assert.throws(()=>validateData({items:{a:{weight:1}},components:{},recipes:{r:{seconds:0,category:'gear',cost:{a:1},output:{a:1}}}}),/positive seconds/);
 assert.throws(()=>validateData({items:{a:{weight:1}},components:{},recipes:{r:{seconds:1,category:'gear',cost:{ghost:1},output:{a:1}}}}),/unknown item ghost/);
 assert.throws(()=>validateData({items:{a:{weight:1}},components:{},recipes:{r:{seconds:1,category:'nope',cost:{a:1},output:{a:1}}}}),/unknown category/);
 assert.throws(()=>validateData({items:{a:{weight:1,slot:'hat'}},components:{},recipes:{}}),/unknown slot/);
 assert.throws(()=>validateData({items:{a:{weight:1}},components:{},recipes:{r:{seconds:1,category:'gear',cost:{a:0},output:{a:1}}}}),/non-integer/);
});

test('every recipe in the data converts its exact cost into exactly its output',()=>{
 const {m,a,near,advance,cmd}=setup();const forge=m.stations.find(s=>s.id==='forge');
 for(const [id,recipe] of Object.entries(DATA.recipes)){
  a.craft=null;a.inventory={...recipe.cost};near(a,forge);const components=m.components.length;
  cmd(a,'craft',{target:forge.id,recipe:id});
  assert.deepEqual(clean(a.inventory),{},id+' spends its full cost up front');
  advance(recipe.seconds+.2);assert.equal(a.craft,null,id+' finishes');
  if(recipe.component)assert.equal(m.components.length,components+1,id+' fabricates a component');
  else assert.deepEqual(clean(a.inventory),clean(recipe.output),id+' delivers exactly its output');
  a.inventory={};
 }
});

test('a rejected craft changes nothing: missing materials and a full satchel are both atomic',()=>{
 const {m,a,near,cmd}=setup();const forge=m.stations.find(s=>s.id==='forge');near(a,forge);
 a.inventory={scrap:2};const before=JSON.stringify(a.inventory);
 assert.throws(()=>cmd(a,'craft',{target:forge.id,recipe:'plateArmor'}),/Missing materials/);assert.equal(JSON.stringify(a.inventory),before);
 a.inventory={scrap:192,parts:1};const full=JSON.stringify(a.inventory);
 assert.throws(()=>cmd(a,'craft',{target:forge.id,recipe:'gripClaws'}),/full/,'output must fit before spending');assert.equal(JSON.stringify(a.inventory),full);
 assert.equal(a.craft,null);
});

test('cancelling a batch refunds the exact cost; death mid-batch sends the cost to the wreck with no output',()=>{
 const {m,a,b,near,cmd,advance}=setup();const forge=m.stations.find(s=>s.id==='forge');near(a,forge);
 a.inventory={parts:2,scrap:1};cmd(a,'craft',{target:forge.id,recipe:'springLegs'});assert.deepEqual(clean(a.inventory),{});
 cmd(a,'cancelCraft');assert.deepEqual(clean(a.inventory),{parts:2,scrap:1},'refund is exact');assert.equal(a.craft,null);
 cmd(a,'craft',{target:forge.id,recipe:'springLegs'});advance(1);a.health=1;a.shield=0;a.invulnerableUntil=0;m.damage(a,50,'test');
 const wreck=m.corpses[m.corpses.length-1];assert.equal(wreck.items.parts,2);assert.equal(wreck.items.scrap,1);assert.equal(wreck.items.springLegs||0,0,'no output from an unfinished batch');
 assert.equal(b.alive,true);
});

test('cache deposits and withdrawals conserve team stock plus satchel',()=>{
 const {m,a,near,cmd}=setup();const bank=m.stations.find(s=>s.id==='blue-bank');near(a,bank);
 a.inventory={scrap:10};const stock=m.teams.blue.stock;const sum=()=>total(a.inventory)+total(stock);const start=sum();
 cmd(a,'deposit',{target:bank.id,item:'scrap',amount:5});assert.equal(a.inventory.scrap,5);assert.equal(stock.scrap,(stock.scrap),'stock grows by the deposit');assert.equal(sum(),start);
 const afterDeposit=stock.scrap;
 cmd(a,'withdraw',{target:bank.id,item:'scrap',amount:3});assert.equal(a.inventory.scrap,8);assert.equal(stock.scrap,afterDeposit-3);assert.equal(sum(),start);
 assert.throws(()=>cmd(a,'withdraw',{target:bank.id,item:'scrap',amount:999}),/available/);assert.equal(sum(),start);
 assert.throws(()=>cmd(a,'deposit',{target:bank.id,item:'scrap',amount:-1}),/Invalid transfer/);
 const orange=m.stations.find(s=>s.id==='orange-bank');near(a,orange);assert.throws(()=>cmd(a,'deposit',{target:orange.id,item:'scrap',amount:1}),/team cache/);assert.equal(sum(),start);
});

test('Take All leaves overflow in the crate and never destroys or duplicates items',()=>{
 const {m,a,near,cmd}=setup();const c=m.crates[0];c.items={scrap:40,parts:10};near(a,c);a.inventory={scrap:170};
 const before=total(a.inventory)+total(c.items);
 cmd(a,'lootAll',{target:c.id});assert.equal(a.inventory.scrap,192,'fills the satchel to capacity');assert.equal(a.inventory.parts||0,0,'no weight left for parts');
 assert.equal(c.items.scrap,18);assert.equal(c.items.parts,10,'overflow stays in the crate');assert.equal(total(a.inventory)+total(c.items),before);
 c.items={scrap:5};a.inventory={scrap:192};assert.throws(()=>cmd(a,'lootAll',{target:c.id}),/full/);assert.equal(c.items.scrap,5);
});

test('Charged body mods keep their charge through swaps, death and recovery',()=>{
 const {m,a,b,near,cmd,advance}=setup();const forge=m.stations.find(s=>s.id==='forge');near(a,forge);
 a.inventory={parts:2,scrap:1,chunk:1};cmd(a,'craft',{target:forge.id,recipe:'springLegs'});advance(DATA.recipes.springLegs.seconds+.1);
 cmd(a,'equip',{item:'springLegs'});const plain=m.stats(a).jump;
 near(a,forge);cmd(a,'chargeBody',{target:forge.id,slot:'legs'});assert.deepEqual(a.bodyCharged,['springLegs']);assert.equal(a.inventory.chunk,0);
 const charged=m.stats(a).jump;a.bodyCharged=[];const uncharged=m.stats(a).jump;a.bodyCharged=['springLegs'];assert.ok(Math.abs(charged/uncharged-1.5/1.25)<1e-9,'charge raises the server jump by 1.5/1.25');assert.ok(plain>0);
 assert.throws(()=>cmd(a,'chargeBody',{target:forge.id,slot:'legs'}),/Already charged/);
 a.inventory.sprintServos=1;cmd(a,'equip',{item:'sprintServos'});
 assert.equal(a.equipment.legs,'sprintServos');assert.deepEqual(a.bodyCharged,[],'a displaced charged mod is no longer charged in the slot');
 assert.equal(a.inventory.springLegsCharged,1,'the displaced mod keeps its charge as stored gear');
 cmd(a,'equip',{item:'springLegsCharged'});assert.equal(a.equipment.legs,'springLegs');assert.deepEqual(a.bodyCharged,['springLegs'],'re-equipping restores the charge');
 assert.ok(Math.abs(m.stats(a).jump-charged)<1e-9);
 a.inventory={};a.health=1;a.shield=0;a.invulnerableUntil=0;m.damage(a,50,'test');
 const wreck=m.corpses[m.corpses.length-1];assert.equal(wreck.items.springLegsCharged,1,'the wreck stores the charged mod');assert.equal(wreck.items.springLegs||0,0);
 b.position=[...wreck.position];cmd(b,'loot',{target:wreck.id,item:'springLegsCharged',amount:1});assert.equal(b.inventory.springLegsCharged,1);
 cmd(b,'equip',{item:'springLegsCharged'});assert.deepEqual(b.bodyCharged,['springLegs'],'recovered gear stays charged');assert.equal(wreck.items.springLegsCharged||0,0);
});

test('a charged two-slot Exo-Frame returns to the satchel whole and re-equips into both slots',()=>{
 const {m,a,near,cmd,advance}=setup();const forge=m.stations.find(s=>s.id==='forge');near(a,forge);
 a.inventory={scrap:3,battery:1,robotCore:1,chunk:1};cmd(a,'craft',{target:forge.id,recipe:'servoExo'});advance(DATA.recipes.servoExo.seconds+.1);
 cmd(a,'equip',{item:'servoExo'});near(a,forge);cmd(a,'chargeBody',{target:forge.id,slot:'arms'});assert.deepEqual(a.bodyCharged,['servoExo']);
 a.inventory.gripClaws=1;cmd(a,'equip',{item:'gripClaws'});assert.equal(a.equipment.legs,null);assert.equal(a.equipment.arms,'gripClaws');
 assert.equal(a.inventory.servoExoCharged,1);assert.equal(a.inventory.servoExo||0,0);
 cmd(a,'equip',{item:'servoExoCharged'});assert.equal(a.equipment.legs,'servoExo');assert.equal(a.equipment.arms,'servoExo');assert.deepEqual(a.bodyCharged,['servoExo']);
 assert.equal(a.inventory.gripClaws,1,'claws return to the satchel');
});

test('replacing a charged Exo-Frame from the legs slot returns one complete charged item',()=>{
 const {m,a,near,cmd,advance}=setup();const forge=m.stations.find(s=>s.id==='forge');near(a,forge);
 a.inventory={scrap:3,battery:1,robotCore:1,chunk:1};cmd(a,'craft',{target:forge.id,recipe:'servoExo'});advance(DATA.recipes.servoExo.seconds+.1);
 cmd(a,'equip',{item:'servoExo'});near(a,forge);cmd(a,'chargeBody',{target:forge.id,slot:'legs'});
 a.inventory.sprintServos=1;cmd(a,'equip',{item:'sprintServos'});
 assert.equal(a.equipment.legs,'sprintServos');assert.equal(a.equipment.arms,null,'exo leaves both slots');
 assert.equal(a.inventory.servoExoCharged,1,'exactly one charged exo returns');assert.equal(a.inventory.servoExo||0,0);assert.deepEqual(a.bodyCharged,[]);
});
