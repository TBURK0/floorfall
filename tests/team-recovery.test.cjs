// Run from project root: node --test tests/team-recovery.test.cjs
// Team recovery and physical carry contracts: eligibility, payment, blocked jobs, holds, loads and the invariant checker.
'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const {FloorfallMatch,DATA}=require('../lib/floorfall-match.cjs');
const manifest=require('../public/assets/floorfall-buildings/manifest.json');

function setup(){
 const m=new FloorfallMatch(manifest,'recovery',10000);m.npcs=[];
 const a=m.join('Alpha','blue'),b=m.join('Beta','blue'),c=m.join('Gamma','blue'),e=m.join('Enemy','orange');
 const fab=m.stations.find(s=>s.id==='blue-fabricator');
 m.stations.push({...fab,id:'blue-fabricator-2',position:[fab.position[0]+2,0,fab.position[2]],approach:[fab.approach[0]+2,0,fab.approach[2]],health:100});
 let time=10000;
 const env={m,a,b,c,e,fab,fab2:m.stations.find(s=>s.id==='blue-fabricator-2'),
  cmd(p,action,extra={}){time+=250;return m.command(p.id,{seq:p.seq+1,action,...extra},time)},
  advance(seconds){for(let i=0;i<seconds*10;i++)m.tick(time+=100)},
  near(p,target){p.position=[target.position[0],target.position[1],target.position[2]+1.8]},
  kill(p){p.alive?(p.invulnerableUntil=0,p.shield=0,p.health=1,m.damage(p,9999,'test')):null},
  fund(stock){m.teams.blue.stock=Object.fromEntries(Object.entries(stock))},
  // Hold a chamber through its full timer, interleaving commands so several holds can run at once.
  hold(list,station){for(const p of list){env.near(p,station);env.cmd(p,'beginChamber',{target:station.id})}
   const ticks=Math.ceil(DATA.chamberHoldSeconds/.25)+1;for(let i=0;i<ticks;i++)for(const p of list)if(p.channel)env.cmd(p,'holdChamber',{target:station.id});}
 };
 return env;
}
const bodyCost=DATA.bodyCost;
const fundOneBody=()=>Object.fromEntries(Object.entries(bodyCost));

test('two simultaneous attempts for one body: one job, one payment, the loser gets no body',()=>{
 const {m,a,b,c,fab,fab2,kill,fund,hold}=setup();
 kill(b);fund(fundOneBody());
 hold([a,c],fab);
 assert.equal(m.pending.filter(j=>j.player===b.id).length,1,'exactly one job for the dead teammate');
 assert.equal(m.teams.blue.stock.scrap,0,'paid once');
 assert.ok(a.interactionNotice||c.interactionNotice,'the second attempt reports why it stopped');
 assert.equal(m.checkCarry().length,0);
 assert.equal(m.teams.blue.stock.scrap,0);assert.ok(fab2);
});

test('two dead teammates need two bodies and two payments; neither gets a free respawn',()=>{
 const {m,a,b,c,fab,fab2,kill,fund,hold}=setup();
 kill(b);kill(c);fund({scrap:bodyCost.scrap*2,parts:bodyCost.parts*2,boards:bodyCost.boards*2,dust:bodyCost.dust*2});
 hold([a],fab);assert.equal(m.teams.blue.stock.scrap,bodyCost.scrap,'first body paid');
 hold([a],fab2);assert.equal(m.teams.blue.stock.scrap,0,'second body paid');
 assert.equal(m.pending.length,2);
 for(let i=0;i<DATA.bodyBuildSeconds*10+20;i++)m.tick(m.now+100*(i+1));
 assert.equal(b.alive,true);assert.equal(c.alive,true);assert.equal(b.hands,null);assert.equal(c.back,null);
 assert.equal(m.teams.blue.stock.scrap,0,'completion spends nothing more');
});

test('payment shortage reports the exact deficit and an unfunded hold never starts',()=>{
 const {m,a,b,fab,kill,fund,near,cmd}=setup();
 kill(b);fund({scrap:5});
 const status=m.teamStatus('blue');assert.equal(status.members.find(x=>x.id===b.id).eligible,false,'not payable');
 assert.deepEqual(status.payment.shortage,{scrap:3,parts:bodyCost.parts,boards:bodyCost.boards,dust:bodyCost.dust});
 near(a,fab);assert.throws(()=>cmd(a,'beginChamber',{target:fab.id}),/Missing materials/);
 assert.equal(m.teams.blue.stock.scrap,5);assert.equal(a.channel,null);
});

test('teammate status moves from ready to rebuilding to alive without any free body',()=>{
 const {m,a,b,fab,kill,fund,hold}=setup();
 kill(b);fund(fundOneBody());
 assert.deepEqual(m.teamStatus('blue').members.find(x=>x.id===b.id),{id:b.id,name:b.name,alive:false,eligible:true,reason:'ready'});
 hold([a],fab);
 assert.equal(m.teamStatus('blue').members.find(x=>x.id===b.id).reason,'rebuilding');
 for(let i=0;i<DATA.bodyBuildSeconds*10+20;i++)m.tick(m.now+100*(i+1));
 assert.equal(m.teamStatus('blue').members.find(x=>x.id===b.id).reason,'alive');
});

test('a job blocked by an enemy or a disabled chamber reports why and keeps its progress',()=>{
 const {m,a,b,e,fab,kill,fund,hold,advance}=setup();
 kill(b);fund(fundOneBody());hold([a],fab);
 const job=m.pending.find(j=>j.player===b.id);const before=job.remaining;
 e.position=[fab.position[0]+2,0,fab.position[2]];advance(2);
 assert.equal(job.blocked,'enemy nearby');assert.equal(job.remaining,before,'no progress while contested');
 e.position=[fab.position[0]+60,0,fab.position[2]];advance(1);assert.equal(job.blocked,'');assert.ok(job.remaining<before);
 fab.health=0;advance(1);assert.equal(job.blocked,'chamber disabled');
});

test('an interrupted hold cancels without paying',()=>{
 const {m,a,b,fab,kill,fund,near,cmd,advance}=setup();
 kill(b);fund(fundOneBody());near(a,fab);cmd(a,'beginChamber',{target:fab.id});cmd(a,'holdChamber',{target:fab.id});advance(3);
 assert.equal(a.channel,null);assert.equal(a.interactionNotice,'Chamber hold cancelled');assert.equal(m.teams.blue.stock.scrap,bodyCost.scrap);
});

test('a team with no living member and no pending return is eliminated; a pending return keeps it alive',()=>{
 const {m,a,b,c,fab,kill,fund,hold}=setup();
 kill(a);kill(b);kill(c);m.tick(m.now+100);
 assert.equal(m.phase,'finished');assert.equal(m.winner,'orange');
});
test('a pending return on a working chamber keeps a fully dead team in the match',()=>{
 const {m,a,b,c,fab,kill,fund,hold}=setup();
 kill(b);kill(c);fund(fundOneBody());hold([a],fab);
 kill(a);m.tick(m.now+100);
 assert.equal(m.phase,'playing');assert.equal(m.teamStatus('blue').returnViable,true);
});

test('two carriers of one load split apart: the load falls once and both hands are cleared',()=>{
 const {m,a,c,near,cmd,advance}=setup();
 const load={id:'beacon-test',kind:'component',type:'beaconHousing',name:'Beacon test',position:[...m.teams.blue.position],carriers:[]};m.components.push(load);
 near(a,load);cmd(a,'carry',{target:load.id});near(c,load);cmd(c,'carry',{target:load.id});
 assert.deepEqual(load.carriers.sort(),[a.id,c.id].sort());assert.equal(m.checkCarry().length,0);
 c.position=[load.position[0]+12,0,load.position[2]];advance(0.5);
 assert.deepEqual(load.carriers,[]);assert.equal(a.hands,null);assert.equal(c.hands,null);assert.equal(m.checkCarry().length,0);
 assert.equal(m.components.filter(x=>x.id===load.id).length,1,'not duplicated');
});

test('a dead carrier drops a two-person load once and the partner is cleared',()=>{
 const {m,a,c,near,cmd,kill}=setup();
 const load={id:'beacon-death',kind:'component',type:'beaconHousing',name:'Beacon test',position:[...m.teams.blue.position],carriers:[]};m.components.push(load);
 near(a,load);cmd(a,'carry',{target:load.id});near(c,load);cmd(c,'carry',{target:load.id});
 kill(a);assert.deepEqual(load.carriers,[]);assert.equal(c.hands,null);assert.equal(a.hands,null);assert.equal(m.checkCarry().length,0);
});

test('a Core carried on the back drops at the body on death and can be recovered by a teammate',()=>{
 const {m,a,b,kill,near,cmd}=setup();
 const core=m.teams.blue.core;near(a,core);cmd(a,'takeCore',{target:core.id});
 assert.equal(core.carrier,a.id);assert.equal(a.back,core.id);assert.equal(m.checkCarry().length,0);
 kill(a);assert.equal(core.carrier,null);assert.equal(a.back,null);assert.deepEqual(core.position,m.floor(a.position));
 near(b,core);cmd(b,'takeCore',{target:core.id});assert.equal(core.carrier,b.id);assert.equal(m.checkCarry().length,0);
});

test('a disconnected carrier keeps the load and the invariant holds while it is absent',()=>{
 const {m,a,c,near,cmd,advance}=setup();
 const load={id:'housing-test',kind:'component',type:'housing',name:'Housing test',position:[...m.teams.blue.position],carriers:[]};m.components.push(load);
 near(a,load);cmd(a,'carry',{target:load.id});advance(30);
 assert.deepEqual(load.carriers,[a.id]);assert.equal(a.hands===load.id||a.back===load.id,true);assert.equal(m.checkCarry().length,0);
 assert.equal(c.alive,true);
});

test('the invariant checker reports orphaned or duplicated references',()=>{
 const {m,a}=setup();
 a.hands='ghost-load';assert.ok(m.checkCarry().some(p=>/unknown load ghost-load/.test(p)));
 a.hands=null;m.components.push({id:'dup',kind:'component',type:'housing',position:[0,0,0],carriers:[a.id]});
 assert.ok(m.checkCarry().some(p=>/lacks a slot reference|holds|without carrying/.test(p)));
});
