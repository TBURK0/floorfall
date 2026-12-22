// Run from project root: node --test tests/objective-win-paths.test.cjs
// Objective win paths from a new match: ordered status, contest, Core theft, restart, duplicate activation, unaffordable actions and finality.
'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const {FloorfallMatch,DATA}=require('../lib/floorfall-match.cjs');
const manifest=require('../public/assets/floorfall-buildings/manifest.json');

function setup(){
 const m=new FloorfallMatch(manifest,'win-paths',10000);m.npcs=[];
 const a=m.join('Alpha','blue'),b=m.join('Beta','blue'),e=m.join('Enemy','orange');
 for(const p of [a,b,e]){p.invulnerableUntil=0;p.shield=0;p.health=100}
 let time=10000;
 const env={m,a,b,e,
  cmd(p,action,extra={}){time+=250;return m.command(p.id,{seq:p.seq+1,action,...extra},time)},
  advance(seconds){for(let i=0;i<seconds*10;i++)m.tick(time+=100)},
  place(p,pos){p.position=[...pos]},
  load(id,type,pos){const c={id,kind:'component',type,name:id,position:[...pos],carriers:[]};m.components.push(c);return c},
  station(route){return m.stations.find(s=>s.kind==='objective'&&s.route===route)}
 };
 return env;
}

// Builds the frame, delivers the components and seats a charged Core, leaving the Core carrier beside the assembly.
function assemble(env,route){
 const {m,a,b,cmd,place,load}=env;const station=env.station(route),recipe=DATA.objectives[route],spot=[...station.position];
 a.inventory={...recipe.cost};place(a,spot);cmd(a,'buildObjective',{target:station.id});
 if(route==='ascension'){
  const housing=load('housing-1','housing',m.teams.blue.position),engine=load('engine-1','engine',m.teams.blue.position);
  place(a,m.teams.blue.position);cmd(a,'carry',{target:housing.id});
  place(b,m.teams.blue.position);cmd(b,'carry',{target:engine.id});
  place(a,[spot[0]+1,spot[1],spot[2]]);cmd(a,'installComponent',{target:station.id});
  place(b,[spot[0]-1,spot[1],spot[2]]);cmd(b,'installComponent',{target:station.id});
  place(b,m.teams.blue.core.position);cmd(b,'takeCore',{target:m.teams.blue.core.id});
  m.teams.blue.core.charge=80;
  place(b,spot);cmd(b,'installCore',{target:station.id});
  place(b,spot);cmd(b,'activate',{target:station.id});
  return {carrier:b};
 }
 const beacon=load('beacon-1','beaconHousing',m.teams.blue.position);
 place(a,m.teams.blue.position);cmd(a,'carry',{target:beacon.id});
 place(b,m.teams.blue.position);cmd(b,'carry',{target:beacon.id});
 place(a,[spot[0]+1,spot[1],spot[2]]);place(b,[spot[0]-1,spot[1],spot[2]]);cmd(a,'installComponent',{target:station.id});
 m.teams.blue.core.charge=80;place(a,m.teams.blue.core.position);cmd(a,'takeCore',{target:m.teams.blue.core.id});
 place(a,spot);cmd(a,'installCore',{target:station.id});cmd(a,'activate',{target:station.id});
 return {carrier:a};
}

test('the Ascension machine wins after 30 seconds of defended activation',()=>{
 const env=setup();const {m}=env;
 const {carrier}=assemble(env,'ascension');const station=env.station('ascension');
 env.advance(29);assert.equal(m.phase,'playing');env.advance(2);
 assert.equal(m.phase,'finished');assert.equal(m.winner,'blue');assert.equal(m.reason,station.name);
 assert.equal(m.teams.blue.core.charge,80-75,'the win spends 75 charge');assert.ok(carrier.alive);
});

test('the Capital Beacon wins after 45 seconds with two carriers of its housing',()=>{
 const env=setup();const {m}=env;
 assemble(env,'beacon');
 env.advance(44);assert.equal(m.phase,'playing');env.advance(2);
 assert.equal(m.phase,'finished');assert.equal(m.winner,'blue');assert.equal(m.reason,env.station('beacon').name);
});

test('an enemy nearby reverses progress and no win happens while contested',()=>{
 const env=setup();const {m,e}=env;
 assemble(env,'ascension');const station=env.station('ascension');
 env.advance(10);const before=station.progress;assert.ok(before>5);
 env.place(e,[station.position[0]+4,0,station.position[2]]);env.advance(20);
 assert.equal(m.phase,'playing','no win while contested');assert.ok(station.progress<before,'progress is reversed');
 assert.equal(station.contested,true);
 const status=m.objectiveStatus(station);assert.equal(status.contested,true);assert.equal(status.reason,'enemy nearby');
});

test('stealing the Core deactivates the machine and the progress is lost',()=>{
 const env=setup();const {m,e}=env;
 assemble(env,'ascension');const station=env.station('ascension'),core=m.teams.blue.core;
 env.advance(5);assert.ok(station.active);
 env.place(e,core.position);env.cmd(e,'takeCore',{target:core.id});
 assert.equal(station.active,false);assert.equal(station.progress,0);assert.equal(core.carrier,e.id);
 env.advance(40);assert.equal(m.phase,'playing','a stolen Core cannot finish the machine');
});

test('a restart after recovering the Core begins from zero, and a duplicate activation changes nothing',()=>{
 const env=setup();const {m,a,b,e}=env;
 assemble(env,'ascension');const station=env.station('ascension'),core=m.teams.blue.core;
 env.advance(8);
 assert.throws(()=>env.cmd(b,'activate',{target:station.id}),/Already activating/);
 assert.ok(station.progress>7,'the duplicate did not reset progress');
 env.place(e,core.position);env.cmd(e,'takeCore',{target:core.id});env.cmd(e,'drop');
 env.place(e,[station.position[0]+40,0,station.position[2]]);
 env.place(a,core.position);env.cmd(a,'takeCore',{target:core.id});
 env.place(a,station.position);env.cmd(a,'installCore',{target:station.id});env.cmd(a,'activate',{target:station.id});
 assert.equal(station.progress,0,'the restart starts from zero');
 env.advance(29);assert.equal(m.phase,'playing');env.advance(2);assert.equal(m.phase,'finished');
});

test('unaffordable actions mutate nothing',()=>{
 const env=setup();const {m,a,cmd}=env;const station=env.station('ascension');
 a.inventory={scrap:28,parts:12,boards:8};const before=JSON.stringify(a.inventory);
 env.place(a,station.position);
 assert.throws(()=>cmd(a,'buildObjective',{target:station.id}),/Missing materials/);
 assert.equal(JSON.stringify(a.inventory),before);assert.equal(station.built,false);
});

test('the ordered status names the next missing step and tracks progress',()=>{
 const env=setup();const {m,a}=env;const station=env.station('ascension');
 let status=station.objectiveStatus||m.objectiveStatus(station);
 assert.equal(status.missing,'frame');assert.deepEqual(status.steps.map(s=>s.id),['frame','component:housing','component:engine','core','charge','activate']);
 assemble(env,'ascension');status=m.objectiveStatus(station);
 assert.equal(status.missing,null);assert.equal(status.steps.find(s=>s.id==='activate').done,true);
 assert.equal(status.reason,'');
});

test('a finished match refuses every further command',()=>{
 const env=setup();const {m,a}=env;
 assemble(env,'ascension');env.advance(31);assert.equal(m.phase,'finished');
 assert.throws(()=>env.cmd(a,'move',{position:[0,0,0],yaw:0}),/Match has ended/);
});
