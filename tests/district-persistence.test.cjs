'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path'),{Readable}=require('node:stream');
const {FloorfallMatch}=require('../lib/floorfall-match.cjs');
const {buildDistrictManifest}=require('../lib/floorfall-district.cjs');
const {serializeMatch,restoreMatch}=require('../lib/floorfall-persist.cjs');
const {createFloorfallApi}=require('../lib/floorfall-api.cjs');
function call(api,kind,body,token){const req=Readable.from(body?[Buffer.from(JSON.stringify(body))]:[]);req.method=body?'POST':'GET';req.headers={host:'localhost','content-type':'application/json',...(token?{authorization:'Bearer '+token}:{})};return new Promise((resolve,reject)=>api(req,{writeHead(status){return {end(raw){resolve({status,value:JSON.parse(raw)})}}}},new URL('http://localhost/api/floorfall/SAVEQA/'+kind)).catch(reject))}

test('district restore preserves depleted loot, Charged ground stacks, thrown loot and the exact open door aperture',()=>{
 const manifest=buildDistrictManifest('SAVEQA'),match=new FloorfallMatch(manifest,'SAVEQA',10000),p=match.join('Saver','blue');match.npcs=[];
 p.inventory={ammo:18,scrap:4,springLegsCharged:1};let now=10000;
 const cmd=(action,extra={})=>match.command(p.id,{seq:p.seq+1,action,...extra},now+=100);
 cmd('dropItem',{item:'springLegsCharged',amount:1});cmd('dropItem',{item:'ammo',amount:2,throw:true,direction:[0,0,-1]});
 const entry=match.entries.find(e=>e.id==='warehouse-access-panel');p.position=[entry.box.x,0,entry.box.z-2.4];cmd('openEntry',{target:entry.id});
 const slot=manifest.slots.find(s=>s.id==='safehouse-kitchen');p.position=[...slot.approach];cmd('lootAll',{target:slot.id});
 const saved=serializeMatch(match),text=JSON.stringify(saved),restored=restoreMatch(manifest,saved,now+600000);
 assert.equal(JSON.stringify(saved),text,'restore cannot mutate its source checkpoint');
 assert.deepEqual(restored.drops,match.drops);assert(restored.drops.some(d=>d.items.springLegsCharged===1));assert(restored.drops.some(d=>d.items.ammo===2&&d.velocity));
 assert.deepEqual(restored.players[p.id].inventory,p.inventory);assert.deepEqual(restored.crates.find(c=>c.id===slot.id).items,match.crates.find(c=>c.id===slot.id).items);
 const open=restored.entries.find(e=>e.id===entry.id);assert(open.opened);assert(!restored.solids.includes(open.box));assert(!restored.raySolids.includes(open.box));assert(restored.canMove([open.box.x,0,open.box.z]));assert(restored.clear([open.box.x,1.4,open.box.z-1],[open.box.x,1.4,open.box.z+1]));
 for(const closed of restored.entries.filter(e=>!e.opened)){assert(restored.solids.includes(closed.box));assert(restored.raySolids.includes(closed.box));assert(!restored.canMove([closed.box.x,0,closed.box.z]))}
 const snap=restored.snapshot(p.id);assert.equal(snap.manifestId,manifest.manifestId);assert.equal(snap.assetRevision,manifest.assetRevision);assert.equal(snap.world,'district');
});

test('district API survives restart and lost first JOIN, rotates tokens, and refuses a changed asset revision without overwriting saves',async()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'floorfall-district-save-')),stateFile=path.join(dir,'state.json');let now=10000;
 const options={stateFile,clock:()=>now,autoTick:false},first=createFloorfallApi(options),manifest=(await call(first,'manifest?world=district')).value,join={name:'Saver',team:'blue',classId:'crafter',world:'district',manifestId:manifest.manifestId,joinNonce:'district-first-join-0001'};
 try{
  const lost=(await call(first,'join',join)).value;const dropped=await call(first,'action',{seq:1,action:'dropItem',item:'ammo',amount:2},lost.token);assert.equal(dropped.status,200);first.flush();
  const bytes=fs.readFileSync(stateFile,'utf8');assert(!bytes.includes(lost.token));assert(!bytes.includes(join.joinNonce));now+=600000;
  const second=createFloorfallApi(options),resume=await call(second,'join',{...join,team:'orange',classId:'fighter'});assert.equal(resume.status,200);const state=resume.value.state;
  assert.equal(state.me.id,lost.state.me.id);assert.equal(state.me.classId,'crafter');assert.equal(state.me.team,'blue');assert.equal(state.me.inventory.ammo,16);assert.equal(state.players.length,0);assert.equal(state.drops[0].items.ammo,2);assert.equal(state.manifestId,manifest.manifestId);
  assert.equal((await call(second,'state',null,lost.token)).status,400);assert.equal((await call(second,'state',null,resume.value.token)).status,200);
  assert.equal((await call(second,'join',{...join,manifestId:'stale'})).status,400);assert.equal((await call(second,'join',{name:'wrong yard'},resume.value.token)).status,400);
  second.flush();const bad=JSON.parse(fs.readFileSync(stateFile,'utf8'));bad.matches.SAVEQA.assetRevision='unavailable-revision';fs.writeFileSync(stateFile,JSON.stringify(bad));const before=fs.readFileSync(stateFile,'utf8');assert.throws(()=>createFloorfallApi(options),/Saved world revision/);assert.equal(fs.readFileSync(stateFile,'utf8'),before);
 }finally{fs.rmSync(dir,{recursive:true,force:true})}
});

test('malformed schema2 checkpoints are rejected without minting fresh loot or replacing the file',async()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'floorfall-corrupt-')),stateFile=path.join(dir,'state.json'),api=createFloorfallApi({stateFile,autoTick:false});
 try{
  const manifest=(await call(api,'manifest?world=district')).value;assert.equal((await call(api,'join',{name:'Saver',world:'district',manifestId:manifest.manifestId,joinNonce:'corrupt-check-join-00001'})).status,200);api.flush();const good=JSON.parse(fs.readFileSync(stateFile,'utf8'));
  const corruptions=[d=>delete d.matches,d=>delete d.matches.SAVEQA.drops,d=>delete d.matches.SAVEQA.players,d=>{d.matches.SAVEQA.crates.pop()},d=>{d.matches.SAVEQA.crates[0].id='unknown-crate'},d=>{d.sessions[0].player='missing-body'},d=>{d.matches.SAVEQA.crates[0].items.scrap=-1}];
  for(const corrupt of corruptions){const changed=JSON.parse(JSON.stringify(good));corrupt(changed);fs.writeFileSync(stateFile,JSON.stringify(changed));const before=fs.readFileSync(stateFile,'utf8');assert.throws(()=>createFloorfallApi({stateFile,autoTick:false}),/Malformed match save/);assert.equal(fs.readFileSync(stateFile,'utf8'),before)}
 }finally{fs.rmSync(dir,{recursive:true,force:true})}
});
