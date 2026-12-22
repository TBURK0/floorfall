// Run from project root: node --test tests/combat-receipts.test.cjs
// Authoritative combat receipts (combatEvents) and the NPC home-leash acquisition fix.
'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const {FloorfallMatch}=require('../lib/floorfall-match.cjs');
const manifest=require('../public/assets/floorfall-buildings/manifest.json');

// Open ground: no buildings, so line of sight and movement are controlled by the test.
function arena(){
 const m=new FloorfallMatch(manifest,'receipts',10000);m.npcs=[];m.solids=[];m.raySolids=[];
 const a=m.join('Alpha','blue'),b=m.join('Beta','blue'),e=m.join('Enemy','orange');
 for(const p of [a,b,e]){p.invulnerableUntil=0;p.shield=0;p.health=100}
 a.position=[0,0,0];b.position=[2,0,0];e.position=[0,0,-10];
 let now=10000,seq=1;
 const fire=(p,direction)=>{now+=500;return m.command(p.id,{seq:p.seq+1,action:'fire',direction},now)};
 const tick=seconds=>{for(let i=0;i<seconds*10;i++){now+=100;m.tick(now)}};
 return {m,a,b,e,fire,tick,now:()=>now,wall:on=>{m.raySolids=on?[{x:0,z:-5,w:40,d:2,yMin:-1,yMax:6}]:[]}};
}

test('an accepted rifle hit is recorded once with attribution and the real damage',()=>{
 const {m,a,e,fire}=arena();
 fire(a,[0,0,-1]);
 const events=m.combatEventsFor(a.id);
 assert.equal(events.length,1);
 assert.deepEqual({kind:events[0].kind,sourceId:events[0].sourceId,targetId:events[0].targetId,damage:events[0].damage},{kind:'hit',sourceId:a.id,targetId:e.id,damage:26});
 assert.equal(e.health,74);
});

test('the target sees the same receipt, and a distant bystander does not',()=>{
 const {m,a,e,fire}=arena();
 fire(a,[0,0,-1]);
 assert.equal(m.combatEventsFor(e.id).length,1,'the target sees the hit');
 const far=m.join('Far','orange');far.position=[200,0,200];far.invulnerableUntil=0;far.health=100;
 assert.equal(m.combatEventsFor(far.id).length,0,'nearby-or-involved filter hides it');
});

test('a blocked shot, a friendly shot and an invulnerable target produce no receipt',()=>{
 const {m,a,b,e,fire,wall}=arena();
 wall(true);fire(a,[0,0,-1]);assert.equal(m.combatEvents.length,0,'wall blocks the shot');wall(false);
 const healthBefore=b.health;fire(a,[1,0,0]);assert.equal(b.health,healthBefore);assert.equal(m.combatEvents.length,0,'no friendly shots land');
 e.invulnerableUntil=m.now+5000;fire(a,[0,0,-1]);assert.equal(e.health,100);assert.equal(m.combatEvents.length,0,'invulnerable damage is not accepted');
});

test('shield absorbs before health and the receipt reports the total accepted damage',()=>{
 const {m,a,e}=arena();e.shield=10;
 m.damage(e,18,'Alpha',a);
 assert.equal(e.shield,0);assert.equal(e.health,92);
 assert.equal(m.combatEvents.at(-1).damage,18);
});

test('a lethal hit is a death receipt, and replayed snapshots do not replay effects',()=>{
 const {m,a,e}=arena();e.health=10;
 m.damage(e,50,'Alpha',a);
 assert.equal(m.combatEvents.at(-1).kind,'death');
 const first=m.snapshot(a.id).combatEvents;const again=m.snapshot(a.id).combatEvents;
 assert.deepEqual(first.map(x=>x.id),again.map(x=>x.id),'ids are stable across polls');
 const ids=m.combatEvents.map(x=>x.id);assert.deepEqual(ids,[...ids].sort((x,y)=>x-y),'ids increase monotonically');
});

test('NPC shots and NPC damage taken carry attribution to the NPC and the player',()=>{
 const {m,a,e,fire}=arena();
 const npc={id:'npc-test',name:'Gang',kind:'gang',position:[0,0,-12],home:[0,0,-12],health:80,maxHealth:80,attackAt:0,hostile:true,state:'idle',targetId:null,lastAttackAt:0,lostFor:0};
 npc.position=[6,0,-12];npc.home=[6,0,-12];m.npcs.push(npc);
 m.tick(m.now+100);m.tick(m.now+200);
 const shot=m.combatEvents.find(x=>x.sourceId===npc.id);
 assert.ok(shot,'the gang shot is recorded');assert.ok([a.id,e.id].includes(shot.targetId),'it targets a player');assert.equal(shot.damage,9);
 fire(a,[6/Math.hypot(6,12),0,-12/Math.hypot(6,12)]);
 const hit=m.combatEvents.filter(x=>x.targetId===npc.id).at(-1);
 assert.ok(hit,'the player hit on the NPC is recorded');assert.equal(hit.sourceId,a.id);assert.equal(hit.damage,26);
 assert.equal(npc.maxHealth,80,'max health is data for the presentation');
});

test('a blocked NPC shot produces no receipt',()=>{
 const {m,a,b,e}=arena();
 b.position=[300,0,300];e.position=[300,0,-300];
 m.raySolids=[{x:0,z:2,w:40,d:2,yMin:-1,yMax:6}];
 m.npcs.push({id:'npc-wall',name:'Gang',kind:'gang',position:[0,0,4],home:[0,0,4],health:80,maxHealth:80,attackAt:0,hostile:true,state:'idle',targetId:null,lastAttackAt:0,lostFor:0});
 for(let i=0;i<30;i++)m.tick(m.now+100*(i+1));
 assert.equal(m.combatEvents.filter(x=>x.sourceId==='npc-wall').length,0,'the wall blocks the NPC shot');assert.equal(a.health,100);
});

test('an NPC does not acquire a player outside its home leash, even when that player is inside aggro range',()=>{
 const {m,a,b,e}=arena();
 b.position=[300,0,300];e.position=[300,0,-300];
 a.position=[-28,0,0];
 const npc={id:'npc-leash',name:'Gang',kind:'gang',position:[-9,0,0],home:[0,0,0],health:80,maxHealth:80,attackAt:0,hostile:true,state:'idle',targetId:a.id,lastAttackAt:0,lostFor:0};
 m.npcs.push(npc);
 m.tick(m.now+100);
 assert.equal(npc.targetId,null,'the existing target is dropped outside the 26 m leash');
 assert.notEqual(npc.state,'chase');
 m.tick(m.now+200);assert.equal(npc.targetId,null,'and not reacquired from inside aggro range');
 assert.equal(npc.state,'return');
});
