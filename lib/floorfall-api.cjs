const crypto=require('node:crypto');
const path=require('node:path');
const {FloorfallMatch}=require('./floorfall-match.cjs');
const {applyCityInfill}=require('./city-infill.cjs');
const {serializeMatch,restoreMatch,saveAtomic,loadState,SCHEMA_VERSION}=require('./floorfall-persist.cjs');
const manifest=require('../public/assets/floorfall-buildings/manifest.json');
let yardCache=null;
const yardManifest=()=>yardCache??=(process.env.FLOORFALL_INFILL==='0'?manifest:applyCityInfill(structuredClone(manifest),'yard'));
const {buildDistrictManifest}=require('./floorfall-district.cjs');
const {createIpLimiter}=require('./floorfall-limits.cjs');
// Session tokens and join nonces are only ever stored as SHA-256 digests, so a save file or a log never holds a usable token.
const digest=text=>crypto.createHash('sha256').update(String(text)).digest('hex');
const tokenKey=t=>digest(t);
// A join nonce is scoped to its room: the stored key is digest(room + ':' + nonce).
const NONCE_RE=/^[A-Za-z0-9_-]{16,64}$/;
const nonceKey=(code,nonce)=>digest(code+':'+nonce);
const MAX_ROOMS=32,STALE_MS=2*60*60*1000,CHECKPOINT_MS=5000;
// Nonce entries kept per room. Team limits (4 bodies per team) already bound this, the cap guards future changes.
const NONCES_PER_ROOM=64;
function createFloorfallApi({stateFile=process.env.FLOORFALL_STATE||path.join(__dirname,'..','data','floorfall-state.json'),persist=process.env.FLOORFALL_PERSIST!=='0',clock=()=>Date.now(),autoTick=true,noncesPerRoom=NONCES_PER_ROOM}={}){
 const matches=new Map(),sessions=new Map(),nonces=new Map(),districts=new Map(),allowIp=createIpLimiter(clock);
 function district(code){if(!districts.has(code)){if(districts.size>=32)districts.delete(districts.keys().next().value);districts.set(code,buildDistrictManifest(code))}return districts.get(code)}
 // dirty: a command or join changed state, write on the next 100 ms flush. Checkpoints set dirty every 5 s while a room exists,
 // so simulation changes (crafts, reconstruction, NPC state, dropped loot, objective clocks) are saved without a request.
 let dirty=false,lastCheckpoint=clock(),saveFailing=false;
 const saved=persist?loadState(stateFile):null;
 if(saved){
  for(const [code,data] of Object.entries(saved.matches||{}))matches.set(code,restoreMatch(data.world==='district'?district(code):yardManifest(),data,clock()));
  for(const s of saved.sessions||[])sessions.set(s.key,{code:s.code,player:s.player});
  for(const n of saved.joinNonces||[])nonces.set(n.key,{code:n.code,player:n.player});
 }
 // Never throws: a failed write keeps the state dirty for the next attempt and logs once per failure streak.
 const flush=()=>{
  if(!dirty||!persist)return true;
  dirty=false;
  try{
   saveAtomic(stateFile,{schemaVersion:SCHEMA_VERSION,matches:Object.fromEntries([...matches].map(([c,m])=>[c,serializeMatch(m)])),sessions:[...sessions].map(([key,s])=>({key,code:s.code,player:s.player})),joinNonces:[...nonces].map(([key,n])=>({key,code:n.code,player:n.player}))});
   saveFailing=false;return true;
  }catch(error){
   dirty=true;
   if(!saveFailing){saveFailing=true;console.error(`Floorfall save failed for ${matches.size} room(s) (${error.code||'write error'}); retrying`)}
   return false;
  }
 };
 const step=now=>{
  for(const match of matches.values())match.tick(now);
  if(matches.size&&now-lastCheckpoint>=CHECKPOINT_MS){lastCheckpoint=now;dirty=true}
  flush();
 };
 const timer=autoTick?setInterval(()=>step(clock()),100):null;timer?.unref();if(autoTick)setTimeout(yardManifest,50).unref();
 const reply=(res,status,data)=>res.writeHead(status,{'Content-Type':'application/json','Cache-Control':'no-store'}).end(JSON.stringify(data));
 const bearer=req=>(req.headers.authorization||'').replace(/^Bearer /,'');
 function auth(req,code){const session=sessions.get(tokenKey(bearer(req)));if(!session||session.code!==code)throw Error('Invalid match session');return session}
 const forgetRoom=code=>{for(const [token,s] of sessions)if(s.code===code)sessions.delete(token);for(const [key,n] of nonces)if(n.code===code)nonces.delete(key)};
 function recordNonce(code,nonce,player){
  const own=[...nonces].filter(([,n])=>n.code===code);
  for(const [key] of own.slice(0,Math.max(0,own.length-noncesPerRoom+1)))nonces.delete(key);
  nonces.set(nonceKey(code,nonce),{code,player});
 }
 const handler=async function(req,res,url){
  if(!url.pathname.startsWith('/api/floorfall/'))return false;
  if(url.pathname==='/api/floorfall/yard-manifest'){reply(res,200,yardManifest());return true}
  const route=url.pathname.match(/^\/api\/floorfall\/([A-Z0-9]{1,8})\/(join|state|action|manifest)$/);
  if(!route){reply(res,404,{error:'Unknown match route'});return true}
  const [,code,kind]=route;
  if(!allowIp(req,kind==='join'?'join':kind==='action'?'action':'read')){reply(res,429,{error:'Too many requests; try again shortly'});return true}
  try{
   if(kind==='manifest'){
    if(req.method!=='GET'||url.searchParams.get('world')!=='district')throw Error('District manifest GET required');
    const active=matches.get(code);if(active&&!active.manifest.manifestId)throw Error('This room uses the template yard. Choose another room.');
    reply(res,200,active?.manifest||district(code));return true;
   }
   if(kind==='state'){
    if(req.method!=='GET')throw Error('GET required');const session=auth(req,code),match=matches.get(code);match.tick(clock());reply(res,200,match.snapshot(session.player));return true;
   }
   if(req.method!=='POST'||!String(req.headers['content-type']).startsWith('application/json'))throw Error('JSON POST required');
   if(req.headers.origin&&req.headers.origin!==`http://${req.headers.host}`&&req.headers.origin!==`https://${req.headers.host}`)throw Error('Cross-origin request rejected');
   let size=0,raw='';for await(const chunk of req){size+=chunk.length;if(size>8192)throw Error('Request too large');raw+=chunk.toString()}
   const data=JSON.parse(raw);if(!data||typeof data!=='object'||Array.isArray(data))throw Error('Invalid request');
   if(kind==='join'){
    // Validate everything before touching state, so a rejected join reserves neither a room nor a nonce.
    if(data.world!==undefined&&!['yard','district'].includes(data.world))throw Error('Unknown world');
    const requested=data.world==='district'?district(code):yardManifest();
    if(data.world==='district'&&data.manifestId!==requested.manifestId)throw Error('District changed. Reload before joining.');
    const active=matches.get(code);
    if(active&&(active.manifest.manifestId||null)!==(requested.manifestId||null))throw Error('Room world differs. Choose another room.');
    const nonce=data.joinNonce;
    if(nonce!==undefined&&(typeof nonce!=='string'||!NONCE_RE.test(nonce)))throw Error('Malformed join nonce');
    const now=clock();
    for(const [key,m]of matches)if(now-Math.max(m.createdAt,...Object.values(m.players).map(p=>p.lastSeen))>STALE_MS){matches.delete(key);forgetRoom(key);dirty=true}
    const previous=sessions.get(tokenKey(bearer(req))),previousPlayer=previous?.code===code?previous.player:null;
    const known=nonce===undefined?null:nonces.get(nonceKey(code,nonce))||null;
    if(known&&previousPlayer&&previousPlayer!==known.player)throw Error('Join nonce belongs to another body');
    if(!matches.has(code)&&matches.size>=MAX_ROOMS)throw Error('Server room limit reached');
    const match=matches.get(code)||new FloorfallMatch(requested,code,now);
    const player=match.join(data.name,data.team,known?.player??previousPlayer,now,data.classId);
    if(!matches.has(code))matches.set(code,match);
    let token;
    if(previousPlayer===player.id)token=bearer(req);
    else{
     // A replay has no token to resume, so it rotates: the old token for this body stops working.
     if(known){for(const [t,s] of sessions)if(s.code===code&&s.player===player.id)sessions.delete(t)}
     token=crypto.randomBytes(32).toString('hex');
    }
    if(nonce!==undefined&&!known)recordNonce(code,nonce,player.id);
    sessions.set(tokenKey(token),{code,player:player.id});
    dirty=true;
    if(!flush())throw Error('Save unavailable; retry this deployment');
    reply(res,200,{token,state:match.snapshot(player.id)});
   }else{
    const session=auth(req,code);const second=Math.floor(clock()/1000);if(session.second!==second){session.second=second;session.commands=0}if(++session.commands>30)throw Error('Too many commands');
    dirty=true;reply(res,200,matches.get(code).command(session.player,data,clock()));
   }
  }catch(error){reply(res,400,{error:error.message||'Request failed'})}
  return true;
 };
 handler.flush=()=>{if(matches.size)dirty=true;return flush()};
 handler.tick=step;
 handler.rooms=matches;
 return handler;
}
module.exports={createFloorfallApi};
