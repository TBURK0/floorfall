// Run from project root: node --test tests/heal-items.test.cjs
// Bioflesh rename and heal items: the heat syringe and the medkit are the only heals, each a fixed amount.
'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const {FloorfallMatch,DATA}=require('../lib/floorfall-match.cjs');
const manifest=require('../public/assets/floorfall-buildings/manifest.json');

function setup(){
 const m=new FloorfallMatch(manifest,'heal-test',10000);m.npcs=[];
 const a=m.join('Alpha','blue');a.invulnerableUntil=0;a.health=40;
 let time=10000;
 return {m,a,cmd(p,action,extra={}){time+=250;return m.command(p.id,{seq:p.seq+1,action,...extra},time)}};
}

test('medgel is gone from the data and bioflesh replaces it everywhere in the model',()=>{
 const text=JSON.stringify(DATA);
 assert.equal(text.includes('medgel'),false);
 assert.ok(DATA.items.bioflesh,'bioflesh is an item');
 assert.deepEqual(DATA.recipes.syringe.cost,{dust:8,bioflesh:1});
});

test('the medkit costs bioflesh and scrap and heals more than the syringe',()=>{
 assert.deepEqual(DATA.recipes.medkit.cost,{bioflesh:3,scrap:1});
 assert.ok(DATA.heals.medkit.amount>DATA.heals.syringe.amount);
});

test('a syringe heals a fixed 25 and a medkit heals a fixed 60, capped at full health',()=>{
 const {a,cmd}=setup();a.inventory={syringe:1,medkit:1};
 cmd(a,'heat');assert.equal(a.health,65);
 cmd(a,'heal',{item:'medkit'});assert.equal(a.health,100,'capped at 100');
 assert.throws(()=>cmd(a,'heal',{item:'medkit'}),/Body is healthy/);
});

test('heal refuses items that are not heals and changes nothing',()=>{
 const {a,cmd}=setup();a.inventory={bioflesh:3};
 assert.throws(()=>cmd(a,'heal',{item:'bioflesh'}),/Not a heal item/);
 assert.equal(a.inventory.bioflesh,3);assert.equal(a.health,40);
});
