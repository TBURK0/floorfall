const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const helpers=import('data:text/javascript;base64,'+Buffer.from(fs.readFileSync(path.join(__dirname,'../public/movement-modifiers.js'))).toString('base64'));
test('match uses only combined server movement and never reads sandbox gear',async()=>{
 const {movementModifiers}=await helpers,poison=new Proxy({},{ownKeys(){throw Error('Sandbox state leaked')}});
 assert.deepEqual(movementModifiers('match',{speed:1.3,jump:1.5,cling:'unlimited',jetBursts:3,airJumps:1},poison),{speed:1.3,jump:1.5,sprint:1,cling:Infinity,jetBursts:3,airJumps:1});
 assert.deepEqual(movementModifiers('world',{},poison),{speed:1,jump:1,sprint:1,cling:0,jetBursts:0,airJumps:0});
 assert.equal(movementModifiers('sandbox',{}, {speed:1.15,jump:1.25,sprint:1.3,cling:2}).sprint,1.3);
});
test('finite cling consumes one airtime budget, never consumes ascent, and cannot reset by touching another wall',async()=>{
 const {applyWallCling}=await helpers,p={vel:{y:4},clingUsed:0};assert.equal(applyWallCling(p,2,.1),false);assert.equal(p.clingUsed,0);
 p.vel.y=-3;for(let i=0;i<20;i++)assert.equal(applyWallCling(p,2,.1),true);assert.equal(p.vel.y,0);assert(p.clingLeft<1e-8);
 p.vel.y=-2;assert.equal(applyWallCling(p,2,.1),false);assert.equal(p.vel.y,-2);
 p.clingUsed=0;assert.equal(applyWallCling(p,2,.1),true);
});
test('Charged claws remain unlimited beyond two seconds; removing claws immediately removes cling',async()=>{
 const {applyWallCling}=await helpers,p={vel:{y:-1},clingUsed:0};for(let i=0;i<100;i++)assert.equal(applyWallCling(p,Infinity,.1),true);assert.equal(p.clingLeft,Infinity);assert(p.clingUsed>9);
 p.vel.y=-1;assert.equal(applyWallCling(p,0,.1),false);assert.equal(p.vel.y,-1);
});
