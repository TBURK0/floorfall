'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {createFloorfallApi}=require('../lib/floorfall-api.cjs'),{FloorfallMatch}=require('../lib/floorfall-match.cjs'),{loadState}=require('../lib/floorfall-persist.cjs');
const manifest=require('../public/assets/floorfall-buildings/manifest.json');
test('explicit shutdown checkpoint saves autonomous completion before the next periodic checkpoint',()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'floorfall-flush-')),stateFile=path.join(dir,'state.json');let now=10000;
 try{
  const api=createFloorfallApi({stateFile,autoTick:false,clock:()=>now}),match=new FloorfallMatch(manifest,'FORCE',now),p=match.join('Checkpoint','blue');api.rooms.set('FORCE',match);p.inventory.scrap=8;
  match.command(p.id,{seq:1,action:'quickCraft',recipe:'ammo'},now);assert.equal(api.flush(),true);assert(loadState(stateFile).matches.FORCE.players[p.id].craft);
  for(let i=0;i<22;i++)api.tick(now+=100);assert.equal(p.craft,null);assert.equal(p.inventory.ammo,38);assert(loadState(stateFile).matches.FORCE.players[p.id].craft,'no periodic checkpoint has run yet');
  assert.equal(api.flush(),true);const saved=loadState(stateFile).matches.FORCE.players[p.id];assert.equal(saved.craft,null);assert.equal(saved.inventory.ammo,38);
 }finally{fs.rmSync(dir,{recursive:true,force:true})}
});
