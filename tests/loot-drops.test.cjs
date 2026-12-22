const {test}=require('node:test'),assert=require('node:assert/strict'),{FloorfallMatch,DATA}=require('../lib/floorfall-match.cjs'),manifest=require('../public/assets/floorfall-buildings/manifest.json');
function setup(){const m=new FloorfallMatch(manifest,'DROPS',10000);m.npcs=[];const a=m.join('Alpha','blue'),b=m.join('Beta','blue');for(const p of [a,b]){p.position=[0,0,110];p.yaw=0;p.inventory={scrap:12,springLegsCharged:1};}let time=10000;return {m,a,b,cmd(p,action,extra={}){return m.command(p.id,{seq:p.seq+1,action,...extra},time+=10)},advance(seconds){for(let i=0;i<seconds*40;i++)m.tick(time+=25)}}}
test('dropping part of a stack is shared physical loot; either player can collect it once',()=>{
 const {m,a,b,cmd}=setup();cmd(a,'dropItem',{item:'scrap',amount:5});assert.equal(a.inventory.scrap,7);let d=m.drops[0];assert.deepEqual(d.items,{scrap:5});assert.equal(d.kind,'loot');assert.equal(d.velocity,null);assert(m.snapshot(b.id).drops.some(q=>q.id===d.id));
 const seq=a.seq;m.command(a.id,{seq,action:'dropItem',item:'scrap',amount:5},m.now);assert.equal(a.inventory.scrap,7);assert.equal(m.drops.length,1,'replayed submit cannot drop twice');
 cmd(b,'lootAll',{target:d.id});assert.equal(b.inventory.scrap,17);assert.equal(d.items.scrap,0);assert.throws(()=>cmd(a,'lootAll',{target:d.id}),/closer/);assert.equal(a.inventory.scrap,7,'a second collector cannot duplicate it');
});
test('invalid stacks, external positions and malformed aim cannot remove inventory',()=>{
 const {m,a,cmd}=setup(),before={...a.inventory};
 for(const amount of [0,-1,.5,13,Infinity,NaN,10000])assert.throws(()=>cmd(a,'dropItem',{item:'scrap',amount}));
 for(const item of ['missing','__proto__','constructor'])assert.throws(()=>cmd(a,'dropItem',{item,amount:1}));
 for(const direction of [[0,0,0],[0,0,99],[0,NaN,1],null])assert.throws(()=>cmd(a,'dropItem',{item:'scrap',amount:1,throw:true,direction}));
 assert.deepEqual(a.inventory,before);assert.equal(m.drops.length,0);cmd(a,'dropItem',{item:'scrap',amount:1,position:[999,999,999]});assert(m.drops[0].position[2]<111,'position comes from the body, not a client coordinate');assert(!Object.hasOwn(m.snapshot(a.id).centers[0],'trade'));assert.throws(()=>cmd(a,'trade',{target:'community_center',offer:'ammo'}),/Unknown action/);
});
test('Charged gear preserves identity, capacity overflow stays on floor, and no loot expires',()=>{
 const {m,a,b,cmd,advance}=setup();cmd(a,'dropItem',{item:'springLegsCharged',amount:1});assert.equal(m.drops[0].items.springLegsCharged,1);b.inventory={scrap:192};assert.throws(()=>cmd(b,'lootAll',{target:m.drops[0].id}),/full/);assert.equal(m.drops[0].items.springLegsCharged,1);advance(60);assert.equal(m.drops[0].items.springLegsCharged,1);b.inventory={};cmd(b,'lootAll',{target:m.drops[0].id});assert.equal(b.inventory.springLegsCharged,1);
});
test('a thrown stack follows an arc, stops at walls and settles without duplication',()=>{
 const {m,a,cmd,advance}=setup();a.position=[0,0,110];m.solids.push({x:0,z:107,w:6,d:.3,yMin:0,yMax:8});m.raySolids.push(m.solids.at(-1));cmd(a,'dropItem',{item:'scrap',amount:4,throw:true,direction:[0,0,-1]});const d=m.drops[0],start=[...d.position];advance(.2);assert(d.position[1]>start[1]);assert(d.position[2]<start[2]);advance(3);assert.equal(d.velocity,null);assert(d.position[2]>107.15,'wall blocks the throw');assert(Math.abs(d.position[1]-.04)<.05);assert.equal(d.items.scrap,4);assert.equal(a.inventory.scrap,8);
});
test('upper-floor drops land on their support; throws cannot cross the basement ceiling',()=>{
 const {m,a,cmd,advance}=setup(),platform=manifest.navigation.platforms.find(p=>p.y>5&&p.w>4&&p.d>4);a.position=[platform.x,platform.y,platform.z];cmd(a,'dropItem',{item:'scrap',amount:1});assert(m.drops[0].position[1]>=platform.y);
 a.position=[30,-2,0];cmd(a,'dropItem',{item:'scrap',amount:1,throw:true,direction:[0,1,0]});const d=m.drops.at(-1);advance(3);assert.equal(d.velocity,null);assert(d.position[1]<0,'sealed ground floor stops an upward throw');
});
test('world-loot bound rejects before spending and a collected stack frees a slot',()=>{
 const {m,a,cmd}=setup();m.drops=Array.from({length:256},(_,i)=>({id:'drop'+i,kind:'loot',position:[0,.04,110],items:{scrap:1},velocity:null}));assert.throws(()=>cmd(a,'dropItem',{item:'scrap',amount:1}),/Too much/);assert.equal(a.inventory.scrap,12);m.drops[0].items.scrap=0;cmd(a,'dropItem',{item:'scrap',amount:1});assert.equal(a.inventory.scrap,11);
});
test('a dropped stack at a ledge falls instead of teleporting to the lower floor',()=>{
 const {m,a,cmd,advance}=setup();m.manifest=structuredClone(manifest);m.manifest.navigation.platforms.push({x:0,z:110,w:3,d:3,y:5.6});a.position=[1.3,5.6,110];a.yaw=-Math.PI/2;cmd(a,'dropItem',{item:'scrap',amount:1});const d=m.drops[0];assert(d.position[1]>5.6);assert(d.velocity);advance(2);assert.equal(d.velocity,null);assert(Math.abs(d.position[1]-.04)<.05);
});
