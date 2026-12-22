const {test}=require('node:test'),assert=require('node:assert/strict'),http=require('node:http');
const {createFloorfallApi}=require('../lib/floorfall-api.cjs');
const {buildDistrictManifest}=require('../lib/floorfall-district.cjs');
const {FloorfallMatch}=require('../lib/floorfall-match.cjs');
test('district HTTP identity, shared finite loot, reconnect and world mismatch rejection',async()=>{
 const api=createFloorfallApi({persist:false}),server=http.createServer((req,res)=>api(req,res,new URL(req.url,'http://localhost')));await new Promise(r=>server.listen(0,'127.0.0.1',r));const base='http://127.0.0.1:'+server.address().port;
 async function request(room,kind,body,token){const res=await fetch(`${base}/api/floorfall/${room}/${kind}`,{method:body?'POST':'GET',headers:{...(body?{'Content-Type':'application/json'}:{}),...(token?{Authorization:'Bearer '+token}:{})},...(body?{body:JSON.stringify(body)}:{})});return {status:res.status,value:await res.json()}}
 try{
  const m=(await request('CITY01','manifest?world=district')).value;assert.equal(m.manifestId,buildDistrictManifest('CITY01').manifestId);assert(!JSON.stringify(m).includes('token'));assert(!m.players);
  assert.equal((await request('CITY01','state')).status,400);
  const join={world:'district',manifestId:m.manifestId,name:'Alpha',team:'blue'};
  assert.equal((await request('CITY01','join',{...join,manifestId:'stale'})).status,400);
  const a=(await request('CITY01','join',join)).value,b=(await request('CITY01','join',{...join,name:'Beta',team:'orange'})).value;
  assert(a.token);assert.equal(a.state.manifestId,m.manifestId);assert.equal(a.state.world,'district');assert.equal(a.state.assetRevision,m.assetRevision);assert.equal(b.state.manifestId,m.manifestId);assert.deepEqual(a.state.me.position,m.anchors.blueSpawn);assert.deepEqual(b.state.me.position,m.anchors.orangeSpawn);assert.equal(a.state.crates.length,67);assert.equal(a.state.crates.reduce((n,c)=>n+(c.items.robotCore||0),0),1);
  assert.deepEqual((await request('CITY01','manifest?world=district')).value,m);
  assert.equal((await request('CITY01','join',{name:'wrong yard'},a.token)).status,400);
  const resume=(await request('CITY01','join',join,a.token)).value;assert.equal(resume.state.me.id,a.state.me.id);assert.equal(resume.state.players.length,1);
  let state=(await request('CITY01','action',{action:'dropItem',seq:1,item:'ammo',amount:2},a.token)).value;assert.equal(state.me.inventory.ammo,16);assert.equal(state.drops.length,1);
  assert.equal((await request('CITY01','state',null,b.token)).value.drops[0].items.ammo,2);
  state=(await request('CITY01','action',{action:'lootAll',seq:2,target:state.drops[0].id},a.token)).value;assert.equal(state.me.inventory.ammo,18);assert.equal(state.drops.reduce((n,d)=>n+(d.items.ammo||0),0),0);
  assert.equal((await request('BADJOIN','join',{world:'district',manifestId:buildDistrictManifest('BADJOIN').manifestId,classId:'invalid'})).status,400);assert.equal((await request('BADJOIN','join',{name:'First valid deployment'})).status,200,'a rejected join cannot freeze a room world');
  const yard=(await request('YARD01','join',{name:'Legacy'})).value;assert.equal(yard.state.world,'yard');assert.equal((await request('YARD01','manifest?world=district')).status,400);assert.equal((await request('YARD01','join',{...join,manifestId:buildDistrictManifest('YARD01').manifestId})).status,400);
  assert.notEqual((await request('CITY02','manifest?world=district')).value.manifestId,m.manifestId);
 }finally{await new Promise(r=>server.close(r))}
});
test('translated starts, stations, loot, basement and closed service approaches remain usable across seeds',()=>{
 for(const seed of ['CITY01','CITY02','FALL01','ABC','99']){
  const manifest=buildDistrictManifest(seed),m=new FloorfallMatch(manifest,seed,10000),p=m.join('Probe','blue');m.npcs=[];
  for(const t of Object.values(m.teams)){assert(m.canMove(t.position),'team start');assert(m.canMove(t.core.position),'team core')}
  for(const target of [...m.crates,...m.stations]){
   const slot=manifest.slots.find(s=>s.id===target.id||(target.id==='forge'&&s.id==='workshop-machine-control')||(target.id==='charger'&&s.id==='data_center-control')||(target.id==='beacon'&&s.id==='capitol_beacon-control'));
   p.position=slot?[...slot.approach]:target.approach||[target.position[0],target.position[1],target.position[2]+2];
   assert(m.canMove(p.position),seed+' '+target.id+' approach collides');assert.doesNotThrow(()=>m.near(p,target,target.kind==='objective'?5:4),seed+' '+target.id);
  }
  assert.deepEqual(m.stations.find(s=>s.id==='ascension').position,manifest.anchors.ascension);
  const basement=manifest.slots.find(s=>s.id==='warehouse-basement');assert.equal(m.floor(basement.approach)[1],-5.6);
  for(const e of m.entries){assert(m.solids.includes(e.box));assert(m.canMove([e.box.x,0,e.box.z-2.4]));assert(!m.canMove([e.box.x,0,e.box.z]))}
 }
});
test('every building front has a walking route to the connected street grid',()=>{
 for(const seed of ['CITY01','FALL01','99']){
  const manifest=buildDistrictManifest(seed),match=new FloorfallMatch(manifest,seed,10000);
  for(const b of manifest.buildings){
   const bx=Math.round(b.x/120)*120,bz=Math.round(b.z/120)*120,start=[b.spawn[0],b.spawn[2]],queue=[start],seen=new Set([start.join(',')]);let reached=false;
   for(let i=0;i<queue.length&&i<5000;i++){
    const [x,z]=queue[i];if(manifest.streets.centers.some(c=>Math.abs(x-c)<2||Math.abs(z-c)<2)){reached=true;break}
    for(const [dx,dz]of [[2,0],[-2,0],[0,2],[0,-2]]){const p=[x+dx,z+dz],key=p.join(',');if(seen.has(key)||Math.abs(p[0]-bx)>61||Math.abs(p[1]-bz)>61)continue;seen.add(key);if(match.canMove([p[0],0,p[1]])&&match.canMove([x+dx/2,0,z+dz/2]))queue.push(p)}
   }
   assert(reached,seed+' '+b.id+' entrance has no walking route to streets');
  }
  for(const x of manifest.streets.centers)for(let z=-180;z<=180;z+=6){assert(match.canMove([x,0,z]));assert(match.canMove([z,0,x]))}
 }
});
