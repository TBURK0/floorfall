const {test}=require('node:test'),assert=require('node:assert/strict'),http=require('node:http');
const {createFloorfallApi}=require('../lib/floorfall-api.cjs');
test('HTTP sessions, shared room state, replay protection and request validation',async()=>{
 const api=createFloorfallApi({stateFile:require('node:path').join(require('node:os').tmpdir(),'otw-api-'+process.pid+'-'+Date.now()+'.json')}),server=http.createServer((req,res)=>api(req,res,new URL(req.url,'http://localhost')));await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));const base='http://127.0.0.1:'+server.address().port;
 async function request(room,kind,body,token,extra={}){const res=await fetch(`${base}/api/floorfall/${room}/${kind}`,{method:body?'POST':'GET',headers:{...(body?{'Content-Type':'application/json'}:{}),...(token?{Authorization:'Bearer '+token}:{}),...extra},...(body?{body:JSON.stringify(body)}:{})});return {status:res.status,value:await res.json()}}
 try{
  const {value:a}=await request('TEST','join',{name:'A',team:'blue',classId:'crafter'}),{value:b}=await request('TEST','join',{name:'B',team:'orange'});assert.equal(a.state.me.classId,'crafter');assert.equal(a.state.me.largeSlots,5);assert(a.token.length===64);assert.notEqual(a.token,a.state.me.id);
  assert.equal((await request('TEST','state',null,a.state.me.id)).status,400);assert.equal((await request('OTHER','state',null,a.token)).status,400);
  let snap=(await request('TEST','state',null,a.token)).value;assert.equal(snap.players[0].id,b.state.me.id);assert(!JSON.stringify(snap).includes(b.token));
  const resume=await request('TEST','join',{name:'new',team:'orange'},a.token);assert.equal(resume.value.state.me.id,a.state.me.id);assert.equal(resume.value.state.me.team,'blue');assert.equal(resume.value.state.me.classId,'crafter');
  const core=a.state.team.core;const move={seq:1,action:'move',position:[...core.position],yaw:0};assert.equal((await request('TEST','action',move,a.token)).status,200);
  const take={seq:2,action:'takeCore',target:core.id};assert.equal((await request('TEST','action',take,a.token)).value.me.back,core.id);assert.equal((await request('TEST','action',take,a.token)).status,200);
  assert.equal((await request('TEST','action',{seq:3,action:'move',position:[9999,0,0],yaw:0},a.token)).status,400);
  assert.equal((await request('TEST','join',{name:'blocked'},null,{Origin:'https://other.example'})).status,400);
  assert.equal((await request('TEST','join',{name:'x'.repeat(9000)})).status,400);
  assert.equal((await request('TEST','action',{seq:4,action:'loot',target:'unknown',item:'scrap',amount:1},a.token)).status,400);
  snap=(await request('TEST','state',null,a.token)).value;assert.equal(snap.me.back,core.id);assert.equal(snap.me.seq,4);
  const other=(await request('OTHER','join',{name:'C',team:'blue'})).value;assert.notEqual(other.state.me.id,a.state.me.id);assert.equal(other.state.me.back,null);
 }finally{await new Promise(resolve=>server.close(resolve))}
});
