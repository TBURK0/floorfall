// Run from project root: node --test tests/center-status.test.cjs
// Seeded human centre status: reproducible seeds, the warehouse occupation split, and destroyed centres having no survivor trader.
'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const {FloorfallMatch}=require('../lib/floorfall-match.cjs');
const manifest=require('../public/assets/floorfall-buildings/manifest.json');

test('the same seed gives the same centre occupation and status',()=>{
 const one=new FloorfallMatch(manifest,'repeat-me',10000),two=new FloorfallMatch(manifest,'repeat-me',10000);
 const pick=m=>m.centers.map(c=>[c.id,c.occupation,c.status]);
 assert.deepEqual(pick(one),pick(two));
});

test('warehouses keep the 70/20/10 abandoned, gang and infected split across seeds',()=>{
 const counts={abandoned:0,gang:0,zombie:0};const N=400;
 for(let i=0;i<N;i++){const m=new FloorfallMatch(manifest,'split-'+i,10000);const w=m.centers.find(c=>c.id==='small_warehouse');counts[w.occupation]++}
 assert.ok(counts.abandoned/N>.6&&counts.abandoned/N<.8,'abandoned near 70%: '+counts.abandoned/N);
 assert.ok(counts.gang/N>.13&&counts.gang/N<.27,'gang near 20%');
 assert.ok(counts.zombie/N>.03&&counts.zombie/N<.17,'infected near 10%');
});

test('a destroyed survivor centre has no trader and no survivor NPCs',()=>{
 let seed=null;for(let i=0;i<500&&!seed;i++){const m=new FloorfallMatch(manifest,'destroy-'+i,10000);if(m.centers.find(c=>c.id==='community_center').status==='destroyed')seed='destroy-'+i}
 assert.ok(seed,'some seed destroys the survivor centre');
 const m=new FloorfallMatch(manifest,seed,10000);const c=m.centers.find(x=>x.id==='community_center');
 assert.equal(m.survivorNpcAt(c),undefined);
 assert.equal(m.npcs.filter(n=>n.id.startsWith('npc-community_center-')).length,0);
});
