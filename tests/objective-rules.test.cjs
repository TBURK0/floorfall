// Run from project root: node --test tests/objective-rules.test.cjs
// Objective installation rules: the server installs the component the objective needs, even when other loads are carried first.
'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const {FloorfallMatch,DATA}=require('../lib/floorfall-match.cjs');
const manifest=require('../public/assets/floorfall-buildings/manifest.json');

function setup(){
 const m=new FloorfallMatch(manifest,'objective',10000);m.npcs=[];
 const a=m.join('Alpha','blue'),b=m.join('Beta','blue'),e=m.join('Enemy','orange');
 let time=10000;
 const env={m,a,b,e,
  cmd(p,action,extra={}){time+=250;return m.command(p.id,{seq:p.seq+1,action,...extra},time)},
  place(p,pos){p.position=[pos[0],pos[1],pos[2]]},
  load(id,type,pos){const c={id,kind:'component',type,name:id,position:[...pos],carriers:[]};m.components.push(c);return c}
 };
 return env;
}

test('an objective installs the carried load it needs when another load is carried first on the back',()=>{
 const {m,a,b,cmd,place,load}=setup();
 const station=m.stations.find(s=>s.id==='beacon');station.built=true;station.team='blue';
 const spot=[...station.position];
 const housing=load('housing-first','housing',spot);
 const beacon=load('beacon-second','beaconHousing',spot);
 place(a,spot);cmd(a,'carry',{target:housing.id});
 place(a,spot);cmd(a,'carry',{target:beacon.id});
 place(b,spot);cmd(b,'carry',{target:beacon.id});
 assert.equal(a.back,housing.id,'the reactor housing rides on the back');
 assert.equal(a.hands,beacon.id,'the beacon housing is in the hands');
 assert.equal(m.checkCarry().length,0);
 place(a,[spot[0]+1,spot[1],spot[2]]);place(b,[spot[0]-1,spot[1],spot[2]]);
 cmd(a,'installComponent',{target:station.id});
 assert.ok(station.installed.includes('beaconHousing'),'the beacon housing is installed');
 assert.equal(m.components.includes(beacon),false,'the installed load leaves the world');
 assert.equal(a.back,housing.id,'the unrelated load stays on the back');
 assert.equal(a.hands,null);assert.equal(b.hands,null,'both allied carriers are released');
 assert.equal(m.checkCarry().length,0);
});

test('a load that is not needed is refused without any mutation',()=>{
 const {m,a,cmd,place,load}=setup();
 const station=m.stations.find(s=>s.id==='beacon');station.built=true;station.team='blue';
 const spot=[...station.position];
 const housing=load('housing-only','housing',spot);
 place(a,spot);cmd(a,'carry',{target:housing.id});place(a,[spot[0]+1,spot[1],spot[2]]);
 const before=JSON.stringify({installed:station.installed,back:a.back,carriers:housing.carriers});
 assert.throws(()=>cmd(a,'installComponent',{target:station.id}),/Carry a missing component/);
 assert.equal(JSON.stringify({installed:station.installed,back:a.back,carriers:housing.carriers}),before);
});
