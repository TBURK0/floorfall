// Run from project root: node --test tests/npc-combat.test.cjs
// Deterministic NPC combat: sight, cooldowns, bursts, leash, disengagement and the snapshot contract.
'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const {FloorfallMatch}=require('../lib/floorfall-match.cjs');
const manifest=require('../public/assets/floorfall-buildings/manifest.json');

// Builds a match with no generated NPCs, one blue player and one hand-placed NPC in open ground.
function arena(kind,{hostile=true,npcAt=[10,0,0],playerAt=[-10,0,0]}={}){
 const m=new FloorfallMatch(manifest,'npc-test',10000);m.npcs=[];m.solids=[];m.raySolids=[];// open ground; tests add walls explicitly
 const p=m.join('Alpha','blue');p.position=[...playerAt];p.invulnerableUntil=0;p.shield=0;p.health=100;
 const npc={id:'test-'+kind,name:kind,kind,position:[...npcAt],home:[...npcAt],health:100,attackAt:0,hostile,state:'idle',targetId:null,lastAttackAt:0,lostFor:0};
 m.npcs.push(npc);
 let now=10000;
 const run=seconds=>{const log=[];for(let i=0;i<seconds*10;i++){now+=100;m.tick(now);if(npc.lastAttackAt&&log.at(-1)!==npc.lastAttackAt)log.push(npc.lastAttackAt)}return log};
 const wallBox={x:0,z:0,w:2,d:40,yMin:-1,yMax:6};return {m,p,npc,run,wall:on=>{m.raySolids=on?[wallBox]:[]}};
}

test('a wall blocks both pursuit and fire; removing it lets the attack resume',()=>{
 const {p,npc,run,wall}=arena('gang',{npcAt:[10,0,0],playerAt:[-10,0,0]});
 wall(true);run(4);assert.equal(p.health,100,'no shot through the wall');assert.equal(npc.targetId,null,'no sighted target, no pursuit');
 wall(false);run(2);assert.ok(p.health<100,'a clear line allows fire');
});

test('gangs fire on a fixed cooldown and their damage matches the rule',()=>{
 const {p,run}=arena('gang',{npcAt:[10,0,0],playerAt:[-2,0,0]});
 const shots=run(4);assert.ok(shots.length>=3,'several shots');
 for(let i=1;i<shots.length;i++)assert.equal(shots[i]-shots[i-1],1400,'gang cooldown is 1400 ms');
 assert.equal(p.health,100-9*shots.length,'each shot deals the gang damage once');
});

test('robots fire in three-shot bursts with a reload pause',()=>{
 const {run}=arena('robot',{npcAt:[10,0,0],playerAt:[-2,0,0]});
 const shots=run(7);const gaps=shots.slice(1).map((t,i)=>t-shots[i]);
 assert.deepEqual(gaps.slice(0,4),[500,500,2200,500],'burst of three, reload, then the next burst');
});

test('zombies are melee-only and must close the distance to attack',()=>{
 const {p,npc,run}=arena('zombie',{npcAt:[6,0,0],playerAt:[-2,0,0]});
 const shots=run(1);assert.equal(shots.length,0,'out of melee range');assert.equal(npc.state,'chase');
 p.position=[npc.position[0]-1,0,0];const hits=run(2);assert.ok(hits.length>=1,'melee lands at 1 m');assert.equal(p.health,100-18*hits.length);
});

test('a leashed NPC drops a target that runs far from home and returns to its post',()=>{
 const {m,p,npc,run}=arena('gang',{npcAt:[0,0,0],playerAt:[-20,0,0]});
 run(3);assert.equal(npc.targetId,p.id,'acquires a sighted target');assert.ok(npc.position[0]<-1,'it advanced toward the target');
 p.position=[-40,0,0];run(0.2);assert.equal(npc.targetId,null,'leash broken');
 assert.equal(npc.state,'return');run(10);assert.equal(npc.state,'idle');assert.ok(Math.hypot(npc.position[0]-npc.home[0],npc.position[2]-npc.home[2])<=.8,'back at home');
 assert.ok(m.npcs.includes(npc));
});

test('an NPC gives up a target it can no longer see after its patience runs out',()=>{
 const {p,npc,run,wall}=arena('gang',{npcAt:[10,0,0],playerAt:[-2,0,0]});
 run(0.5);assert.equal(npc.targetId,p.id);
 wall(true);run(2);assert.equal(npc.targetId,p.id,'still within patience');
 run(3);assert.equal(npc.targetId,null,'dropped after the patience window');
 wall(false);
});

test('survivors stay neutral until attacked and never fire on their own',()=>{
 const {p,npc,run}=arena('human',{hostile:false,npcAt:[10,0,0],playerAt:[-2,0,0]});
 assert.equal(run(6).length,0);assert.equal(p.health,100);assert.equal(npc.state,'idle');
 npc.hostile=true;assert.ok(run(3).length>0,'retaliates once hostile');
});

test('dead NPCs stop acting and report a dead state',()=>{
 const {p,npc,run}=arena('gang',{npcAt:[10,0,0],playerAt:[-2,0,0]});
 run(0.5);npc.health=0;run(1);assert.equal(npc.state,'dead');assert.equal(npc.targetId,null);
 const before=p.health;run(3);assert.equal(p.health,before,'no shots after death');
});

test('the snapshot exposes state and targetId as JSON-safe values',()=>{
 const {m,p,npc,run}=arena('gang',{npcAt:[10,0,0],playerAt:[-2,0,0]});
 run(0.5);const snap=JSON.parse(JSON.stringify(m.snapshot(p.id)));const n=snap.npcs.find(x=>x.id===npc.id);
 assert.ok(['idle','chase','attack','return','dead'].includes(n.state));
 assert.equal(n.targetId,p.id);assert.ok(Number.isFinite(n.attackAt));
});
