// Run from project root: node --test tests/match-persistence.test.cjs
// Save/resume, token isolation, schema versioning, atomic writes and request limits for the match API.
'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const {Readable}=require('node:stream');
const {createFloorfallApi}=require('../lib/floorfall-api.cjs');
const {saveAtomic,loadState,SCHEMA_VERSION,serializeMatch,restoreMatch}=require('../lib/floorfall-persist.cjs');
const {FloorfallMatch}=require('../lib/floorfall-match.cjs');
const manifest=require('../public/assets/floorfall-buildings/manifest.json');

function tempFile(){const dir=fs.mkdtempSync(path.join(os.tmpdir(),'otw-save-'));return path.join(dir,'state.json')}
function call(api,{method='POST',code='ROOM01',kind='join',body=null,token=null,url}={}){
 const raw=body==null?'':JSON.stringify(body);
 const headers={host:'localhost:3100','content-type':'application/json'};if(token)headers.authorization='Bearer '+token;
 const req=Readable.from(raw?[Buffer.from(raw)]:[]);req.method=method;req.headers=headers;
 return new Promise((resolve,reject)=>{
  const res={writeHead(status){return {end(data){resolve({status,body:JSON.parse(data)})}}}};
  api(req,res,new URL(url||`http://localhost/api/floorfall/${code}/${kind}`,'http://localhost')).catch(reject);
 });
}
const join=(api,name='Alpha',code='ROOM01')=>call(api,{code,kind:'join',body:{name,team:'blue',classId:'basic'}});

test('a match and its session survive a restart; the token keeps working',async()=>{
 const file=tempFile();
 const first=createFloorfallApi({stateFile:file});
 const joined=await join(first,'Alpha');assert.equal(joined.status,200);
 const token=joined.body.token,playerId=joined.body.state.me.id;
 first.flush();
 const second=createFloorfallApi({stateFile:file});
 const state=await call(second,{method:'GET',kind:'state',token});
 assert.equal(state.status,200);assert.equal(state.body.me.id,playerId,'same body after restart');
});

test('the save file and the public snapshot never contain a usable session token',async()=>{
 const file=tempFile();const api=createFloorfallApi({stateFile:file});
 const joined=await join(api);const token=joined.body.token;
 api.flush();
 assert.equal(fs.readFileSync(file,'utf8').includes(token),false,'no token in the save file');
 assert.equal(JSON.stringify(joined.body.state).includes(token),false,'no token in the snapshot');
});

test('a wrong token, or a token from another room, is refused after restart',async()=>{
 const file=tempFile();const api=createFloorfallApi({stateFile:file});
 const token=(await join(api)).body.token;api.flush();
 const again=createFloorfallApi({stateFile:file});
 assert.equal((await call(again,{method:'GET',kind:'state',token:'not-a-token'})).status,400);
 assert.equal((await call(again,{method:'GET',code:'OTHER1',kind:'state',token})).status,400,'a token is bound to its room');
});

test('an unknown save version is refused, never silently discarded',()=>{
 const file=tempFile();fs.mkdirSync(path.dirname(file),{recursive:true});
 fs.writeFileSync(file,JSON.stringify({schemaVersion:999,matches:{},sessions:[]}));
 assert.throws(()=>createFloorfallApi({stateFile:file}),/Unsupported match save version/);
 assert.equal(JSON.parse(fs.readFileSync(file,'utf8')).schemaVersion,999,'the file is untouched');
});

test('atomic save leaves a complete file and no temporary leftovers',()=>{
 const file=tempFile();
 saveAtomic(file,{schemaVersion:SCHEMA_VERSION,matches:{},sessions:[]});
 saveAtomic(file,{schemaVersion:SCHEMA_VERSION,matches:{A:{}},sessions:[]});
 assert.deepEqual(JSON.parse(fs.readFileSync(file,'utf8')).matches,{A:{}});
 assert.deepEqual(fs.readdirSync(path.dirname(file)).filter(f=>f.endsWith('.tmp')),[]);
});

test('flooded commands are rate limited and oversized bodies are refused',async()=>{
 const api=createFloorfallApi({persist:false,clock:()=>1700000000000});
 const token=(await join(api)).body.token;
 let last=null;for(let i=0;i<31;i++)last=await call(api,{kind:'action',token,body:{seq:i+1,action:'reload'}});
 assert.match(last.body.error,/Too many commands/);
 const big=await call(api,{kind:'join',body:{name:'x'.repeat(9000),team:'blue'}});
 assert.match(big.body.error,/Request too large/);
});

test('the room limit is enforced',async()=>{
 const api=createFloorfallApi({persist:false});
 for(let i=0;i<32;i++){const code='R'+String(i).padStart(3,'0');assert.equal((await join(api,'P',code)).status,200)}
 assert.match((await join(api,'P','R999')).body.error,/room limit/);
});

// Clock is injected so each test controls simulation time; autoTick is off so the test calls api.tick(now) itself.
function timed(file,now){return createFloorfallApi({stateFile:file,clock:()=>now.t,autoTick:false})}
const afterMs=(api,now,ms,step=100)=>{for(let t=step;t<=ms;t+=step){now.t+=step;api.tick(now.t)}};

test('a craft that finishes with no command is saved by the next checkpoint (R4)',async()=>{
 const file=tempFile(),now={t:1_000_000};
 const first=timed(file,now);
 const joined=await join(first,'Alpha');const token=joined.body.token,id=joined.body.state.me.id;
 const body=first.rooms.get('ROOM01').players[id];body.inventory.dust=8;body.inventory.bioflesh=1;
 assert.equal((await call(first,{kind:'action',token,body:{seq:1,action:'quickCraft',recipe:'syringe'}})).status,200);
 afterMs(first,now,200);                       // the accepted command is written; the craft is still in progress
 assert.equal(loadState(file).matches.ROOM01.players[id].craft.recipe,'syringe');
 afterMs(first,now,5000);                      // no more commands: the craft finishes, then a checkpoint writes it
 const restarted=timed(file,{t:now.t+60_000});
 const state=await call(restarted,{method:'GET',kind:'state',token});
 assert.equal(state.body.me.craft,null,'the finished craft is not replayed');
 assert.equal(state.body.me.inventory.syringe,1,'the output appears exactly once after restart');
});

test('a failed write keeps the state dirty, logs once, does not throw, and the next write persists the newer state (R4)',async()=>{
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'otw-save-'));const blocker=path.join(dir,'blocker');fs.writeFileSync(blocker,'not a folder');
 const file=path.join(blocker,'state.json'),now={t:1_000_000},logs=[];
 const originalError=console.error;console.error=(...args)=>logs.push(args.join(' '));
 try{
  const api=timed(file,now);
  await join(api,'Alpha','ROOM01');
  assert.doesNotThrow(()=>afterMs(api,now,300));
  await join(api,'Bravo','ROOM01');
  assert.doesNotThrow(()=>afterMs(api,now,300));
  assert.equal(logs.length,1,'one log line for the failure streak');
  assert.match(logs[0],/1 room\(s\)/);
  fs.unlinkSync(blocker);fs.mkdirSync(blocker);   // the path can be written again
  afterMs(api,now,200);
  assert.equal(logs.length,1);
  assert.equal(Object.keys(loadState(file).matches.ROOM01.players).length,2,'both joins persisted by the next successful write');
 }finally{console.error=originalError}
});

test('offline time is not played: a 30 s reconstruction job is still about 30 s after a restart 10 minutes later (R5)',()=>{
 const t0=1_000_000;
 const match=new FloorfallMatch(manifest,'SEED',t0);
 const p=match.join('Alpha','blue',null,t0,'basic');p.alive=false;
 match.pending.push({player:p.id,team:'blue',station:'blue-fabricator',remaining:30});
 match.tick(t0+1000);                          // 29.5 s left when saved
 const saved=JSON.parse(JSON.stringify(serializeMatch(match)));
 const resumeAt=t0+1000+600_000;
 const restored=restoreMatch(manifest,saved,resumeAt);
 restored.tick(resumeAt);
 assert.ok(Math.abs(restored.pending[0].remaining-29.5)<0.01,'remaining '+restored.pending[0].remaining);
 assert.equal(restored.pending[0].blocked,'','the job is not blocked by the restart');
});

test('a player whose lastSeen is old is not killed on restart (R5)',()=>{
 const t0=1_000_000;
 const match=new FloorfallMatch(manifest,'SEED',t0);
 const p=match.join('Alpha','blue',null,t0,'basic');p.lastSeen=t0-3_600_000;p.lastMove=t0-3_600_000;
 const resumeAt=t0+600_000;
 const restored=restoreMatch(manifest,JSON.parse(JSON.stringify(serializeMatch(match))),resumeAt);
 for(let i=1;i<=50;i++)restored.tick(resumeAt+i*100);
 const body=restored.players[p.id];
 assert.equal(body.alive,true);
 assert.equal(body.health,100);
});
