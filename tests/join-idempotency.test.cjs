// Run from project root: node --test tests/join-idempotency.test.cjs
// Join nonces: a lost first join response must not create a second body, and the nonce is stored only as a room-scoped digest.
'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const {Readable}=require('node:stream');
const {createFloorfallApi}=require('../lib/floorfall-api.cjs');
const {loadState}=require('../lib/floorfall-persist.cjs');

function tempFile(){const dir=fs.mkdtempSync(path.join(os.tmpdir(),'otw-join-'));return path.join(dir,'state.json')}
function call(api,{method='POST',code='ROOM01',kind='join',body=null,token=null}={}){
 const raw=body==null?'':JSON.stringify(body);
 const headers={host:'localhost:3100','content-type':'application/json'};if(token)headers.authorization='Bearer '+token;
 const req=Readable.from(raw?[Buffer.from(raw)]:[]);req.method=method;req.headers=headers;
 return new Promise((resolve,reject)=>{
  const res={writeHead(status){return {end(data){resolve({status,body:JSON.parse(data)})}}}};
  api(req,res,new URL(`http://localhost/api/floorfall/${code}/${kind}`,'http://localhost')).catch(reject);
 });
}
const NONCE_A='nonce-alpha-0000001',NONCE_B='nonce-bravo-0000002',NONCE_C='nonce-charlie-000003';
const joinWith=(api,nonce,{name='Alpha',team='blue',code='ROOM01',token=null,classId='basic'}={})=>
 call(api,{code,kind:'join',token,body:{name,team,classId,joinNonce:nonce}});
const roomPlayers=(api,code='ROOM01')=>Object.keys(api.rooms.get(code)?.players||{}).length;

test('a lost first response is recovered by retrying the same nonce: one body, one set of starter supplies',async()=>{
 const api=createFloorfallApi({stateFile:tempFile()});
 const lost=await joinWith(api,NONCE_A);assert.equal(lost.status,200);      // the client never receives this response
 const id=lost.body.state.me.id;
 api.rooms.get('ROOM01').players[id].inventory.ammo=5;                          // the body is played before the retry
 const retry=await joinWith(api,NONCE_A);
 assert.equal(retry.status,200);
 assert.equal(retry.body.state.me.id,id,'same body');
 assert.equal(retry.body.state.me.inventory.ammo,5,'inventory is not reset by a replay');
 assert.equal(roomPlayers(api),1,'no second body');
 assert.equal((await call(api,{method:'GET',kind:'state',token:lost.body.token})).status,400,'the lost token is rotated away');
 assert.equal((await call(api,{method:'GET',kind:'state',token:retry.body.token})).body.me.id,id,'the new token resumes the body');
});

test('a retry after a restart returns the same body, and the save never holds the nonce or any token',async()=>{
 const file=tempFile();
 const first=createFloorfallApi({stateFile:file});
 const lost=await joinWith(first,NONCE_A);first.flush();
 const id=lost.body.state.me.id;
 const saved=fs.readFileSync(file,'utf8');
 assert.equal(saved.includes(NONCE_A),false,'raw nonce not in save');
 assert.equal(saved.includes(lost.body.token),false,'token not in save');
 assert.equal(JSON.stringify(lost.body.state).includes(NONCE_A),false,'nonce not in snapshot');
 const second=createFloorfallApi({stateFile:file});
 const retry=await joinWith(second,NONCE_A);
 assert.equal(retry.status,200);
 assert.equal(retry.body.state.me.id,id,'same body after restart');
 assert.deepEqual(retry.body.state.me.inventory,{ammo:18},'one set of starter supplies');
 assert.equal(roomPlayers(second),1);
 const again=await joinWith(second,NONCE_A);assert.equal(again.body.state.me.id,id,'a second replay is still the same body');
 assert.equal(loadState(file).joinNonces.length,1);
});

test('different nonces are different players; a nonce from one room does not authenticate in another',async()=>{
 const api=createFloorfallApi({stateFile:tempFile()});
 const a=await joinWith(api,NONCE_A,{name:'A'}),b=await joinWith(api,NONCE_B,{name:'B',team:'orange'});
 assert.notEqual(a.body.state.me.id,b.body.state.me.id);
 assert.equal(roomPlayers(api),2);
 const other=await joinWith(api,NONCE_A,{code:'ROOM02',name:'A2'});
 assert.equal(other.status,200);
 assert.notEqual(other.body.state.me.id,a.body.state.me.id,'a room-A nonce in room B is a separate body, not room A\'s body');
 assert.equal((await call(api,{method:'GET',code:'ROOM02',kind:'state',token:a.body.token})).status,400,'room-A token refused in room B');
});

test('malformed nonces are refused with 400 and reserve no room',async()=>{
 const api=createFloorfallApi({stateFile:tempFile()});
 const bad=['short','x'.repeat(65),'has spaces in nonce!!','bad/slash/nonce/0001',12345678901234567,'',['nonce-array-000001']];
 for(const value of bad){
  const res=await call(api,{code:'NEW001',kind:'join',body:{name:'x',team:'blue',joinNonce:value}});
  assert.equal(res.status,400,JSON.stringify(value));
  assert.match(res.body.error,/Malformed join nonce/);
 }
 assert.equal(api.rooms.has('NEW001'),false,'a refused join does not create the room');
});

test('a rejected join reserves neither the room nor its nonce',async()=>{
 const api=createFloorfallApi({stateFile:tempFile()});
 const rejected=await joinWith(api,NONCE_A,{code:'NEW002',classId:'no-such-class'});
 assert.equal(rejected.status,400);
 assert.equal(api.rooms.has('NEW002'),false,'no room reserved');
 const ok=await joinWith(api,NONCE_A,{code:'NEW002'});
 assert.equal(ok.status,200,'the nonce was not reserved by the rejected join');
});

test('a nonce cannot be used with a token that belongs to a different body',async()=>{
 const api=createFloorfallApi({stateFile:tempFile()});
 const a=await joinWith(api,NONCE_A,{name:'A'});await joinWith(api,NONCE_B,{name:'B',team:'orange'});
 const res=await joinWith(api,NONCE_B,{token:a.body.token});
 assert.equal(res.status,400);
 assert.match(res.body.error,/belongs to another body/);
});

test('the per-room nonce cap drops the oldest entry',async()=>{
 const file=tempFile();
 const api=createFloorfallApi({stateFile:file,noncesPerRoom:2});
 const n1=await joinWith(api,NONCE_A,{team:'blue'}),n2=await joinWith(api,NONCE_B,{team:'blue'}),n3=await joinWith(api,NONCE_C,{team:'orange'});
 api.flush();
 assert.equal(loadState(file).joinNonces.filter(n=>n.code==='ROOM01').length,2,'capped at two entries');
 const again1=await joinWith(api,NONCE_A,{team:'orange'});
 assert.notEqual(again1.body.state.me.id,n1.body.state.me.id,'the oldest nonce was dropped, so its retry is a new body');
 assert.equal((await joinWith(api,NONCE_C,{team:'orange'})).body.state.me.id,n3.body.state.me.id,'the newest nonce still maps to its body');
 assert.notEqual(n2.body.state.me.id,n3.body.state.me.id);
});
