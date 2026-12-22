const crypto=require('node:crypto');
const DATA=require('../public/floorfall-data.json');
const id=()=>crypto.randomBytes(12).toString('hex');
const clone=value=>JSON.parse(JSON.stringify(value));
// NPC combat tuning lives in floorfall-data.json (npcRules). Sight and leash are server-authored.
const NPC_RULES=DATA.npcRules;
const emptyEquipment=()=>({weapon:null,tool:null,mobility:null,utility:null,legs:null,arms:null,torso:null});
const VALID_SLOTS=['weapon','tool','mobility','utility','legs','arms','torso'];
const CATEGORIES=['weapons','gear','misc','crystal','machines'];
// Stabilize the data: a broken item or recipe fails at startup, never in the middle of a match.
function validateData(data){
 const fail=m=>{throw Error('floorfall-data: '+m)},known=k=>Object.hasOwn(data.items,k);
 for(const [k,item] of Object.entries(data.items)){
  if(!(item.weight>0))fail(k+' needs a positive weight');
  if(item.slot&&!VALID_SLOTS.includes(item.slot))fail(k+' has unknown slot '+item.slot);
  for(const c of item.covers||[])if(!VALID_SLOTS.includes(c))fail(k+' covers unknown slot '+c);
  if(item.variantOf&&!(known(item.variantOf)&&data.items[item.variantOf].bodyMod))fail(k+' is a variant of a non-body item');
 }
 for(const [k,r] of Object.entries(data.recipes)){
  if(!(r.seconds>0))fail('recipe '+k+' needs positive seconds');
  if(!CATEGORIES.includes(r.category))fail('recipe '+k+' has unknown category');
  for(const item of [...Object.keys(r.cost),...Object.keys(r.output||{})])if(!known(item))fail('recipe '+k+' uses unknown item '+item);
  for(const n of [...Object.values(r.cost),...Object.values(r.output||{})])if(!(Number.isInteger(n)&&n>0))fail('recipe '+k+' has a non-integer amount');
  if(r.component&&!data.components[r.component])fail('recipe '+k+' makes unknown component '+r.component);
 }
 for(const [k,h] of Object.entries(data.heals||{})){
  if(!known(k))fail('heal '+k+' is not an item');
  if(!(h.amount>0))fail('heal '+k+' needs a positive amount');
 }
 for(const [k,r] of Object.entries(data.npcRules||{})){
  for(const f of ['aggro','leash','patience','range','speed','damage','reloadMs','burst'])if(!(r[f]>0))fail('npc rule '+k+' needs positive '+f);
 }
 const entryIds=new Set();for(const e of data.entries||[]){
  const b=e.box;if(!e.id||entryIds.has(e.id)||!b?.id||entryIds.has(b.id))fail('duplicate or missing entry id');entryIds.add(e.id);entryIds.add(b.id);
  if(!['x','z','w','d','yMin','yMax'].every(k=>Number.isFinite(b[k]))||b.w<=0||b.d<=0||b.yMax<=b.yMin||!(e.reach>0))fail('invalid entry box '+e.id);
  if(e.tool&&!known(e.tool))fail('unknown entry tool '+e.id);
  for(const [item,n]of Object.entries(e.cost))if(!known(item)||!Number.isSafeInteger(n)||n<1)fail('invalid entry cost '+e.id);
 }
 return data;
}
validateData(DATA);
const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]);
const roll=(seed,key)=>crypto.createHash('sha256').update(seed+':'+key).digest().readUInt32LE()/4294967296;
const has=(stock,cost)=>Object.entries(cost).every(([k,n])=>(stock[k]||0)>=n);
// Exact deficit per material; empty when the cost is payable. Shown to players so they know what to bring.
const shortfall=(stock,cost)=>Object.fromEntries(Object.entries(cost).map(([k,n])=>[k,Math.max(0,n-(stock[k]||0))]).filter(([,n])=>n>0));
function spend(stock,cost){if(!has(stock,cost))throw Error('Missing materials');for(const [k,n]of Object.entries(cost))stock[k]-=n}
function add(stock,items){for(const [k,n]of Object.entries(items))stock[k]=(stock[k]||0)+n}
function weight(stock){return Object.entries(stock).reduce((n,[k,v])=>n+(DATA.items[k]?.weight||0)*v,0)}
function crystal(stock){return Object.entries(stock).reduce((n,[k,v])=>n+(DATA.items[k]?.energy||0)*v,0)}
function segmentBox(a,b,c){
 let lo=0,hi=1;
 for(const [axis,min,max]of [[0,c.x-c.w/2,c.x+c.w/2],[1,c.yMin,c.yMax],[2,c.z-c.d/2,c.z+c.d/2]]){
  const d=b[axis]-a[axis];if(Math.abs(d)<1e-8){if(a[axis]<min||a[axis]>max)return false}
  else{const t=(min-a[axis])/d,u=(max-a[axis])/d;lo=Math.max(lo,Math.min(t,u));hi=Math.min(hi,Math.max(t,u))}
  if(lo>hi)return false;
 }
 return hi>=0&&lo<=1;
}
class FloorfallMatch{
 constructor(manifest,seed='floorfall',now=Date.now()){
  this.manifest=manifest;this.seed=seed;this.createdAt=now;this.now=now;this.phase='playing';this.winner=null;this.reason='';this.players={};this.events=[];this.pending=[];this.components=[];this.corpses=[];this.drops=[];
  this.solids=manifest.colliders.filter(c=>!c.walkingGuard);
  this.entries=(manifest.entries||DATA.entries).map(e=>({...e,box:{...e.box},position:[e.box.x,e.box.yMin,e.box.z],opened:false,openedBy:null}));
  this.solids.push(...this.entries.map(e=>e.box));
  this.raySolids=[...this.solids,...manifest.navigation.platforms.map(p=>({x:p.x,z:p.z,w:p.w,d:p.d,yMin:p.y-(p.thickness||.22),yMax:p.y}))];
  // Ground slabs must also block shots and interactions from the warehouse basement.
  for(const b of manifest.buildings){
   let regions=[{x:b.x,z:b.z,w:b.width,d:b.depth}];
   for(const cut of manifest.navigation.holes.filter(h=>Math.abs(h.x-b.x)<b.width/2&&Math.abs(h.z-b.z)<b.depth/2)){
    const out=[];for(const p of regions){const x0=p.x-p.w/2,x1=p.x+p.w/2,z0=p.z-p.d/2,z1=p.z+p.d/2,a=Math.max(x0,cut.x-cut.w/2),c=Math.min(x1,cut.x+cut.w/2),d=Math.max(z0,cut.z-cut.d/2),e=Math.min(z1,cut.z+cut.d/2);
     if(a>=c||d>=e){out.push(p);continue}for(const [l,r,f,k]of [[x0,a,z0,z1],[c,x1,z0,z1],[a,c,z0,d],[a,c,e,z1]])if(r>l&&k>f)out.push({x:(l+r)/2,z:(f+k)/2,w:r-l,d:k-f});
    }regions=out;
   }
   this.raySolids.push(...regions.map(p=>({...p,yMin:-.24,yMax:0})));
  }
  const site=type=>manifest.buildings.find(b=>b.templateId===type);
  const spawn=type=>{const b=site(type);return[b.spawn[0],0,b.spawn[2]+3]};
  this.teams={};
  for(const [key,type]of [['blue','safehouse'],['orange','industrial_office']]){
   const position=spawn(type);
   this.teams[key]={id:key,position,stock:{scrap:16,parts:4,boards:3,dust:16,battery:2},crystal:DATA.startingCrystal,core:{id:key+'-core',team:key,position:[position[0]+3,0,position[2]],carrier:null,station:null,charge:0}};
  }
  this.centers=manifest.buildings.map(b=>{
   const n=roll(seed,b.templateId+'-occupation');
   const occupation=b.templateId==='small_warehouse'?(n<.7?'abandoned':n<.9?'gang':'zombie'):['hospital','city_landmark','data_center'].includes(b.templateId)?['zombie','gang','robot'][Math.floor(n*3)]:b.templateId==='community_center'?'human':'abandoned';
   // Seeded status: about one centre in eight is destroyed for the whole match.
   const status=roll(seed,b.templateId+'-status')<.12?'destroyed':'active';
   return {id:b.templateId,name:b.name,position:[b.x,0,b.z],occupation,status};
  });
  this.crates=manifest.slots.filter(s=>s.kind==='loot').map(s=>{
   const center=this.centers.find(c=>c.id===s.buildingId),rich=center.occupation==='zombie'?2:center.occupation==='gang'?1.5:1;
   const items={scrap:Math.ceil((4+roll(seed,s.id+'scrap')*8)*rich),parts:1+Math.floor(roll(seed,s.id+'parts')*4),dust:2+Math.floor(roll(seed,s.id+'dust')*9)};
   if(s.lootTable==='technical'||roll(seed,s.id+'boards')>.45)items.boards=2+Math.floor(roll(seed,s.id+'electronics')*5);
   if(roll(seed,s.id+'battery')>.65)items.battery=1;if(s.lootTable==='supplies')items.bioflesh=1+Math.floor(roll(seed,s.id+'med')*2);
   return {id:s.id,name:center.name+' supply crate',kind:'crate',position:clone(s.position),items};
  });
  // One of each rare per match, each in its own seeded supply crate (slice 4: Robot Core; slice 5: Jet Turbine, Gravity Lens).
  for(const rare of ['robotCore','jetTurbine','gravityLens']){const crate=this.crates[Math.floor(roll(seed,rare)*this.crates.length)];if(crate)crate.items[rare]=1}
  this.stations=[];
  for(const team of Object.values(this.teams)){
   this.stations.push({id:team.id+'-bank',kind:'bank',name:team.id+' team cache',team:team.id,position:[team.position[0]-3,0,team.position[2]]});
   this.stations.push({id:team.id+'-crystal',kind:'crystal',name:team.id+' crystal stockpile',team:team.id,position:[team.position[0],0,team.position[2]+3]});
   this.stations.push({id:team.id+'-fabricator',kind:'fabricator',name:team.id+' body fabricator',team:team.id,position:[team.position[0]+6,0,team.position[2]],approach:[team.position[0]+6,0,team.position[2]+2],health:100});
  }
  for(const s of manifest.slots.filter(s=>s.kind==='respawn'&&roll(seed,s.id+'pod')<s.spawnChance))this.stations.push({id:s.id,kind:'fabricator',name:'Recovery chamber',position:clone(s.position),approach:clone(s.approach),team:null,health:100});
  const workshop=manifest.slots.find(s=>s.id==='workshop-machine-control'),charger=manifest.slots.find(s=>s.id==='data_center-control'),beacon=manifest.slots.find(s=>s.id==='capitol_beacon-control');
  this.stations.push({id:'forge',kind:'forge',name:'Forge / chem station',position:clone(workshop.position),outputPosition:spawn('workshop')});
  this.stations.push({id:'charger',kind:'charger',name:'Core charging station',position:clone(charger.position)});
  this.stations.push({id:'ascension',kind:'objective',route:'ascension',name:'Ascension assembly pad',position:[site('small_warehouse').x,0,site('small_warehouse').z+site('small_warehouse').depth/2+8],team:null,built:false,installed:[],progress:0,active:false});
  this.stations.push({id:'beacon',kind:'objective',route:'beacon',name:'Capital Beacon coupler',position:clone(beacon.position),team:null,built:false,installed:[],progress:0,active:false});
  this.npcs=[];
  this.combatEvents=[];this.combatSeq=0;
  for(const c of this.centers.filter(c=>c.occupation!=='abandoned'&&c.status!=='destroyed')){
   const anchors=manifest.slots.filter(s=>s.buildingId===c.id&&s.kind==='loot'&&s.approach[1]===0);
   for(const [i,a]of anchors.slice(0,2).entries())this.npcs.push({id:'npc-'+c.id+'-'+i,name:c.occupation==='human'?'Survivor':c.occupation==='zombie'?'Mutated human':c.occupation==='robot'?'Security robot':'Gang defender',kind:c.occupation,position:clone(a.approach),home:clone(a.approach),health:c.occupation==='zombie'?110:c.occupation==='robot'?120:80,maxHealth:c.occupation==='zombie'?110:c.occupation==='robot'?120:80,attackAt:0,hostile:c.occupation!=='human',state:'idle',targetId:null,lastAttackAt:0,lostFor:0});
  }
 }
 join(name,team,token,now=this.now,classId='basic'){
  if(token&&this.players[token])return this.players[token];
  if(this.phase!=='playing')throw Error('This match has ended. Create a new room.');
  if(typeof classId!=='string'||!Object.hasOwn(DATA.classes,classId))throw Error('Unknown class');
  const counts=t=>Object.values(this.players).filter(p=>p.team===t).length;
  team=['blue','orange'].includes(team)?team:counts('blue')<=counts('orange')?'blue':'orange';
  if(counts(team)>=4)throw Error('Team is full (four bodies)');
  const key=id(),base=this.teams[team].position;
  const p={id:key,name:String(name||'Scavenger').replace(/[\x00-\x1f<>]/g,'').slice(0,24),team,classId,craft:null,channel:null,interactionNotice:'',pitch:0,position:[base[0],0,base[2]],yaw:0,alive:true,health:100,shield:0,stamina:100,inventory:{ammo:18},equipment:{...emptyEquipment(),weapon:'rifle',tool:'tool'},bodyCharged:[],back:null,hands:null,mag:12,infused:false,heatUntil:0,invulnerableUntil:now+3000,lastShot:0,reloadUntil:0,lastMove:now,lastSeen:now,seq:0,life:1,sprinting:false};
  this.players[key]=p;this.event(p.name+' deployed for '+team);return p;
 }
 event(message){this.events.push({at:this.now,text:message});if(this.events.length>12)this.events.shift()}
 near(p,target,range=4){
  if(!target||distance(p.position,target.position)>range)throw Error('Move closer');
  if(!this.clear([p.position[0],p.position[1]+1.6,p.position[2]],[target.position[0],target.position[1]+.8,target.position[2]]))throw Error('Blocked by structure');
 }
 clear(a,b){return !this.raySolids.some(c=>segmentBox(a,b,c))}
 largeLimit(p){return DATA.classes[p.classId||'basic'].largeSlots}
 reservedWeight(p){if(!p.craft)return 0;const r=DATA.recipes[p.craft.recipe];return Math.max(weight(r.cost),weight(r.output||{}))}
 reservedSlots(p){if(!p.craft)return 0;const r=DATA.recipes[p.craft.recipe],count=items=>Object.entries(items).reduce((n,[k,v])=>n+(DATA.items[k]?.slot?v:0),0);return Math.max(count(r.cost),count(r.output||{}))}
 largeUsed(p,inventory=p.inventory){return this.reservedSlots(p)+ Object.entries(inventory).reduce((n,[k,v])=>n+(DATA.items[k]?.slot?v:0),0)+(p.back?1:0)+(p.hands?1:0)}
 checkCapacity(p,inventory){if(weight(inventory)+this.reservedWeight(p)>DATA.capacity+.001)throw Error('Satchel full');if(this.largeUsed(p,inventory)>this.largeLimit(p))throw Error('Large-item slots full')}
 chamberOption(p,s){
  if(s.team&&s.team!==p.team)return {available:false,label:'Enemy chamber',reason:'Enemy chamber',cost:{}};
  const job=this.pending.find(j=>j.station===s.id);if(job)return {available:false,label:'Reconstructing '+this.players[job.player].name,remaining:job.remaining,cost:{},reason:'Chamber is busy'};
  let action,label,cost,player,payer='satchel';
  if(!s.team){action='claimPod';label='Claim chamber';cost={boards:1,battery:1};}
  else if(s.health<100){action='repairPod';label='Repair chamber';cost={scrap:5,parts:1};}
  else{player=Object.values(this.players).find(q=>q.team===p.team&&!q.alive&&!this.pending.some(j=>j.player===q.id))?.id;action='fabricate';label=player?'Rebuild '+this.players[player].name:'No teammate needs a body';cost=DATA.bodyCost;payer='team cache';}
  const available=!!(action!=='fabricate'||player)&&has(payer==='team cache'?this.teams[p.team].stock:p.inventory,cost);
  return {action,label,cost,player,payer,available,shortage:shortfall(payer==='team cache'?this.teams[p.team].stock:p.inventory,cost),reason:available?'':action==='fabricate'&&!player?'No teammate needs a body':'Missing materials'};
 }
 finishChamber(p,s,channel){
  const option=this.chamberOption(p,s);if(!option.available||option.action!==channel.action||option.player!==channel.player)throw Error(option.reason||'Chamber state changed');
  spend(option.payer==='team cache'?this.teams[p.team].stock:p.inventory,option.cost);
  if(option.action==='claimPod')s.team=p.team;
  else if(option.action==='repairPod')s.health=100;
  else{this.pending.push({player:option.player,team:p.team,station:s.id,remaining:DATA.bodyBuildSeconds});this.event('Body reconstruction started for '+this.players[option.player].name)}
 }
 floor(position){
  const [x,y,z]=position,warehouse=this.manifest.buildings.find(b=>b.templateId==='small_warehouse');
  const hole=this.manifest.navigation.holes.some(p=>Math.abs(x-p.x)<p.w/2&&Math.abs(z-p.z)<p.d/2);
  const basement=warehouse&&Math.abs(x-warehouse.x)<warehouse.width/2&&Math.abs(z-warehouse.z)<warehouse.depth/2&&y<-.1;
  let ground=hole||basement?-5.6:0;
  for(const p of this.manifest.navigation.platforms)if(p.y<=y+.1&&Math.abs(x-p.x)<=p.w/2&&Math.abs(z-p.z)<=p.d/2)ground=Math.max(ground,p.y);
  for(const r of this.manifest.navigation.ramps)if(Math.abs(x-r.x)<=r.width/2&&z>=Math.min(r.z0,r.z1)&&z<=Math.max(r.z0,r.z1)){
   const h=r.y0+(r.y1-r.y0)*(z-r.z0)/(r.z1-r.z0);if(h<=y+.5)ground=Math.max(ground,h);
  }
  return [x,ground,z];
 }
 canMove(pos){
  const [x,y,z]=pos,b=this.manifest.bounds;
  return x>b.minX+.4&&x<b.maxX-.4&&z>b.minZ+.4&&z<b.maxZ-.4&&y>=-6&&y<=90&&!this.solids.some(c=>y<c.yMax-.03&&y+2.05>c.yMin+.03&&Math.abs(x-c.x)<c.w/2+.35&&Math.abs(z-c.z)<c.d/2+.35);
 }
 stats(p){
  const energy=crystal(p.inventory),heat=p.heatUntil>this.now;
  let speed=.75+Math.min(.45,energy/120)+(heat?.2:0),jump=.85+Math.min(.2,energy/240)+(heat?.12:0);
  if(p.equipment.mobility==='boots'){speed+=.08;jump+=.08}
  const body=this.bodyStats(p);speed*=body.speed;jump*=body.jump;
  if(p.hands){speed*=.55;jump*=.65}
  if(p.back&&p.back!==p.team+'-core')speed*=.85;
  const maxStamina=Math.min(150,70+energy);
  if(p.stamina<5)speed*=.65;
  // Jets share the back with carried loads (Core harness, components): a back load grounds the pack.
  return {speed,jump,energy,maxStamina,cling:body.cling===Infinity?'unlimited':body.cling,jetBursts:p.back?0:body.jetBursts,airJumps:p.hands?0:body.airJumps};
 }
 // Body mods (legs/arms/torso) are server-owned; a two-slot mod such as the Exo-Frame counts once.
 bodyStats(p){
  const out={speed:1,jump:1,damage:1,cling:0,jetBursts:0,airJumps:0};
  for(const id of new Set(Object.values(p.equipment).filter(Boolean))){
   const mod=DATA.items[id]?.bodyMod;if(!mod)continue;
   for(const [k,v] of Object.entries(p.bodyCharged.includes(id)?mod.charged:mod.stats)){if(k==='cling')out.cling=Math.max(out.cling,v==='unlimited'?Infinity:v);else if(k==='jetBursts'||k==='airJumps')out[k]=Math.max(out[k],v);else out[k]*=v}
  }
  return out;
 }
 // Charged body mods are stored as "<id>Charged" items when out of a slot, so swaps, wrecks and deposits keep the charge.
 storedId(p,id){return p.bodyCharged.includes(id)&&DATA.items[id+'Charged']?id+'Charged':id}
 unequipBody(p,id){for(const k of Object.keys(p.equipment))if(p.equipment[k]===id)p.equipment[k]=null;p.bodyCharged=p.bodyCharged.filter(x=>x!==id)
 }
 take(p,source,item,amount){
  if(!Object.hasOwn(DATA.items,item)||!Number.isInteger(amount)||amount<1||amount>9999)throw Error('Invalid quantity');
  if((source[item]||0)<amount)throw Error('No longer available');
  const next={...p.inventory,[item]:(p.inventory[item]||0)+amount};this.checkCapacity(p,next);
  source[item]-=amount;p.inventory=next;
 }
 // Team recovery status: who can be rebuilt, what the team cache is missing, and whether any return is still possible.
 teamStatus(team){
  const rebuilding=new Set(this.pending.filter(j=>j.team===team).map(j=>j.player)),stock=this.teams[team].stock,payable=has(stock,DATA.bodyCost);
  const members=Object.values(this.players).filter(p=>p.team===team).map(p=>{
   if(p.alive)return {id:p.id,name:p.name,alive:true,eligible:false,reason:'alive'};
   if(rebuilding.has(p.id))return {id:p.id,name:p.name,alive:false,eligible:false,reason:'rebuilding'};
   return {id:p.id,name:p.name,alive:false,eligible:payable,reason:payable?'ready':'short materials'};
  });
  const enemy=Object.values(this.players).filter(p=>p.team!==team);
  const returnViable=this.pending.some(j=>{const station=this.stations.find(s=>s.id===j.station);return j.team===team&&station.health>0&&!enemy.some(p=>p.alive&&distance(p.position,station.position)<6)});
  return {members,returnViable,payment:{cost:DATA.bodyCost,shortage:shortfall(stock,DATA.bodyCost)}};
 }
 // One serializable carry state: every held core or component, with its carriers. Presentation reads this; the server is the only writer.
 carrySnapshot(){
  return [...Object.values(this.teams).map(t=>t.core).filter(c=>c.carrier).map(c=>({id:c.id,kind:'core',carriers:[c.carrier],position:clone(c.position)})),
   ...this.components.map(c=>({id:c.id,kind:'component',type:c.type,carriers:[...c.carriers],position:clone(c.position)}))];
 }
 // Invariant checker for tests and debugging: every load has consistent references, nothing is duplicated, dead bodies carry nothing.
 checkCarry(){
  const problems=[],cores=Object.values(this.teams).map(t=>t.core);
  for(const c of this.components){
   const max=DATA.components[c.type].carry==='two'?2:1;
   if(c.carriers.length>max)problems.push(c.id+' over capacity');
   for(const k of c.carriers){const q=this.players[k];if(!q||!q.alive)problems.push(c.id+' carried by missing or dead '+k);else if(q.hands!==c.id&&q.back!==c.id)problems.push(c.id+' carrier '+k+' lacks a slot reference')}
  }
  for(const core of cores)if(core.carrier){const q=this.players[core.carrier];if(!q||!q.alive||q.back!==core.id)problems.push(core.id+' carrier slot mismatch')}
  for(const q of Object.values(this.players)){
   for(const slot of ['hands','back']){const key=q[slot];if(!key)continue;
    const comp=this.components.find(c=>c.id===key),core=cores.find(c=>c.id===key);
    if(!comp&&!core)problems.push(q.id+' references unknown load '+key);
    if(comp&&!comp.carriers.includes(q.id))problems.push(q.id+' holds '+key+' without carrying it');
    if(core&&core.carrier!==q.id)problems.push(q.id+' holds core '+key+' without carrying it');
   }
   if(!q.alive&&(q.hands||q.back))problems.push(q.id+' is dead but still holds a load');
  }
  const ids=[...this.components.map(c=>c.id),...cores.map(c=>c.id)];if(new Set(ids).size!==ids.length)problems.push('duplicate load id');
  return problems;
 }
 // Ordered objective status for presentation: what is missing next, and the authoritative reason progress is blocked.
 objectiveStatus(station){
  const recipe=DATA.objectives[station.route],core=station.team?this.teams[station.team].core:null;
  const steps=[{id:'frame',label:'Build the frame',done:!!station.built,cost:recipe.cost}];
  for(const type of recipe.components)steps.push({id:'component:'+type,label:DATA.components[type].name,done:station.installed.includes(type)});
  steps.push({id:'core',label:'Install your charged Core',done:core?.station===station.id});
  steps.push({id:'charge',label:'Core at 75 or more charge',done:(core?.charge||0)>=75,charge:core?.charge||0,required:75});
  steps.push({id:'activate',label:'Activate and defend',done:!!station.active,progress:station.progress,seconds:recipe.seconds});
  const missing=steps.find(s=>!s.done&&s.id!=='activate')?.id||null;
  const reason=missing?'':station.contested?'enemy nearby':'';
  return {steps,missing,contested:!!station.contested,reason,finished:this.phase==='finished'&&this.winner===station.team&&this.reason===station.name};
 }
 entryView(e,p){
  const reason=e.opened?'':e.tool&&p.equipment.tool!==e.tool?'Equip a salvage tool':distance(p.position,e.position)>e.reach?'Move within '+e.reach+' m':this.raySolids.some(c=>c!==e.box&&segmentBox([p.position[0],p.position[1]+1.4,p.position[2]],[e.position[0],e.position[1]+1.4,e.position[2]],c))?'Blocked by structure':!has(p.inventory,e.cost)?'Missing materials':'';
  return {...e,reason,shortage:shortfall(p.inventory,e.cost)};
 }
 openEntry(p,key){
  const e=this.entries.find(e=>e.id===key);if(!e)throw Error('Unknown entry');if(e.opened)throw Error('Already open');
  const view=this.entryView(e,p);if(view.reason)throw Error(view.reason);spend(p.inventory,e.cost);e.opened=true;e.openedBy=p.team;
  this.solids=this.solids.filter(c=>c!==e.box);this.raySolids=this.raySolids.filter(c=>c!==e.box);this.event(p.name+' opened '+e.name);
 }
 dropItem(p,message){
  const {item,amount}=message;
  if(!Object.hasOwn(DATA.items,item)||!Number.isSafeInteger(amount)||amount<1||amount>9999)throw Error('Invalid stack');
  if((p.inventory[item]||0)<amount)throw Error('Stack no longer available');
  if(message.throw!==undefined&&typeof message.throw!=='boolean')throw Error('Invalid throw');
  if(this.drops.filter(d=>Object.values(d.items).some(n=>n>0)).length>=256)throw Error('Too much ground loot nearby; collect some first');
  let position,velocity=null;
  if(message.throw){
   const d=message.direction;if(!Array.isArray(d)||d.length!==3||!d.every(Number.isFinite)||Math.abs(Math.hypot(...d)-1)>.01)throw Error('Invalid aim');
   position=[p.position[0],p.position[1]+1.2,p.position[2]];velocity=[d[0]*7,3+d[1]*4,d[2]*7];
  }else{
   const origin=[p.position[0],p.position[1]+.3,p.position[2]],ahead=[origin[0]-Math.sin(p.yaw)*.8,origin[1],origin[2]-Math.cos(p.yaw)*.8];
   const b=this.manifest.bounds,inside=ahead[0]>b.minX+.2&&ahead[0]<b.maxX-.2&&ahead[2]>b.minZ+.2&&ahead[2]<b.maxZ-.2;
   const spot=inside&&this.clear(origin,ahead)?ahead:p.position,support=this.floor(spot);
   if(p.position[1]-support[1]>.25){position=[spot[0],p.position[1]+.15,spot[2]];velocity=[0,0,0]}
   else{position=support;position[1]+=.04}
  }
  const drop={id:id(),kind:'loot',name:DATA.items[item].name+' × '+amount,position,items:{[item]:amount},velocity};
  p.inventory[item]-=amount;this.drops.push(drop);
 }
 tickDrops(dt){
  for(const d of this.drops){
   if(!d.velocity)continue;
   for(let elapsed=0;elapsed<dt&&d.velocity;){
    const step=Math.min(.025,dt-elapsed);elapsed+=step;const v=d.velocity,old=d.position;v[1]-=10*step;
    let next=old.map((n,i)=>n+v[i]*step),b=this.manifest.bounds;
    if(next[0]<b.minX+.2||next[0]>b.maxX-.2||next[2]<b.minZ+.2||next[2]>b.maxZ-.2||!this.clear(old,[next[0],old[1],next[2]])){v[0]=0;v[2]=0;next[0]=old[0];next[2]=old[2]}
    const ground=this.floor([next[0],old[1],next[2]])[1]+.04;
    if(v[1]<=0&&next[1]<=ground){next[1]=ground;d.velocity=null;}
    else if(!this.clear([next[0],old[1],next[2]],next)){next[1]=old[1];if(v[1]<=0)d.velocity=null;else v[1]=0}
    d.position=next;
   }
  }
 }
 // Neutral survivors become hostile when attacked.
 survivorNpcAt(center){return this.npcs.find(n=>n.kind==='human'&&n.id.startsWith('npc-'+center.id+'-'))}
 dropCarry(p){
  for(const slot of ['hands','back']){
   const key=p[slot];if(!key)continue;
   const core=Object.values(this.teams).map(t=>t.core).find(c=>c.id===key);
   if(core){core.carrier=null;core.position=this.floor(p.position);p[slot]=null;continue}
   const component=this.components.find(c=>c.id===key);if(component){component.position=this.floor(p.position);for(const token of component.carriers){const q=this.players[token];if(q){if(q.hands===key)q.hands=null;if(q.back===key)q.back=null}}component.carriers=[]}
  }
 }
 // Sight is a building-aware line from the NPC's head to the target's body, within a one-floor height band.
 sees(npc,p){return Math.abs(p.position[1]-npc.position[1])<=2&&this.clear([npc.position[0],npc.position[1]+1.4,npc.position[2]],[p.position[0],p.position[1]+1,p.position[2]])}
 stepNpc(npc,goal,step){
  const a=Math.atan2(goal[2]-npc.position[2],goal[0]-npc.position[0]);
  for(const offset of [0,.6,-.6,1.2,-1.2]){const next=[npc.position[0]+Math.cos(a+offset)*step,0,npc.position[2]+Math.sin(a+offset)*step];if(this.canMove(next)&&!this.manifest.navigation.holes.some(h=>Math.abs(next[0]-h.x)<h.w/2&&Math.abs(next[2]-h.z)<h.d/2)){npc.position=next;return true}}
  return false;
 }
 // Hostile NPCs acquire sighted targets, chase, shoot with cooldowns or bursts, lose interest when leashed or unseen, then return home.
 tickNpcs(now,dt){
  for(const npc of this.npcs){
   if(npc.health<=0){npc.state='dead';npc.targetId=null;continue}
   if(!npc.hostile){npc.state='idle';npc.targetId=null;continue}
   const rule=NPC_RULES[npc.kind]||NPC_RULES.gang;
   let target=npc.targetId?this.players[npc.targetId]:null;
   if(target&&(!target.alive||target.invulnerableUntil>now))target=null;
   if(target&&distance(target.position,npc.home)>rule.leash)target=null;
   if(target&&!this.sees(npc,target)){npc.lostFor=(npc.lostFor||0)+dt;if(npc.lostFor>rule.patience)target=null}else if(target)npc.lostFor=0;
   if(!target){
    npc.targetId=null;npc.lostFor=0;
    const found=Object.values(this.players).filter(p=>p.alive&&p.invulnerableUntil<=now&&distance(p.position,npc.position)<=rule.aggro&&distance(p.position,npc.home)<=rule.leash&&this.sees(npc,p)).sort((a,b)=>distance(a.position,npc.position)-distance(b.position,npc.position))[0];
    if(found){target=found;npc.targetId=found.id;npc.state='chase'}
   }
   if(!target){
    if(distance(npc.position,npc.home)>.8){npc.state='return';this.stepNpc(npc,npc.home,rule.speed*dt)}
    else{npc.state='idle';npc.position=clone(npc.home)}
    continue;
   }
   npc.state='chase';
   if(distance(target.position,npc.position)>rule.range||!this.sees(npc,target)){this.stepNpc(npc,target.position,rule.speed*dt);continue}
   if(now<npc.attackAt)continue;
   const left=(npc.burst??rule.burst)-1;npc.burst=left>0?left:rule.burst;
   npc.attackAt=now+(left>0?(rule.cadenceMs??rule.reloadMs):rule.reloadMs);npc.lastAttackAt=now;npc.state='attack';
   this.damage(target,rule.damage,npc.name,npc);
  }
 }
 // Authoritative combat receipts: only damage the server accepted (never blocked, friendly or invulnerable shots).
 recordCombat(kind,source,target,position,dealt){
  if(!(dealt>0))return;
  this.combatEvents.push({id:++this.combatSeq,at:this.now,kind,sourceId:source?.id??null,targetId:target.id,damage:Math.round(dealt*10)/10,sourcePosition:source?clone(source.position):null,position:clone(position)});
  if(this.combatEvents.length>40)this.combatEvents.shift();
 }
 combatEventsFor(token){
  const p=this.players[token];if(!p)return [];
  return this.combatEvents.filter(e=>e.sourceId===token||e.targetId===token||distance(e.position,p.position)<=35).slice(-12);
 }
 damage(target,amount,attacker,source){
  if(!target.alive||target.invulnerableUntil>this.now)return;
  amount*=this.bodyStats(target).damage;
  const pool=target.health+target.shield;
  const absorbed=Math.min(target.shield,amount);target.shield-=absorbed;target.health=Math.max(0,target.health-amount+absorbed);
  this.recordCombat(target.health>0?'hit':'death',source,target,target.position,pool-(target.health+target.shield));
  if(target.health>0)return;
  target.alive=false;target.channel=null;target.sprinting=false;this.dropCarry(target);
  const items={...target.inventory};if(target.craft){add(items,DATA.recipes[target.craft.recipe].cost);target.craft=null;}for(const item of new Set(Object.values(target.equipment)))if(item)add(items,{[this.storedId(target,item)]:1});if(target.mag)add(items,{ammo:target.mag});
  this.corpses.push({id:id(),kind:'corpse',name:target.name+' body wreck',position:this.floor(target.position),items});target.inventory={};target.equipment=emptyEquipment();target.bodyCharged=[];target.mag=0;target.infused=false;target.heatUntil=0;
  this.event(target.name+' lost a body'+(attacker?' to '+attacker:''));
 }
 fire(p,direction){
  if(p.hands)throw Error('Hands occupied');
  if(!Array.isArray(direction)||direction.length!==3||!direction.every(Number.isFinite))throw Error('Invalid aim');
  const norm=Math.hypot(...direction);if(norm<.99||norm>1.01)throw Error('Invalid aim');
  if(this.now-p.lastShot<220||p.reloadUntil>this.now)throw Error('Weapon cycling');p.lastShot=this.now;p.invulnerableUntil=0;
  const rifle=p.equipment.weapon==='rifle',range=rifle?70:2.8;
  if(rifle){if(p.mag<1)throw Error('Reload [R]');p.mag--}
  const origin=[p.position[0],p.position[1]+1.65,p.position[2]],end=origin.map((v,i)=>v+direction[i]*range);
  const candidates=[...Object.values(this.players).filter(q=>q.alive&&q.team!==p.team).map(q=>({q,player:true})),...this.npcs.filter(q=>q.health>0).map(q=>({q,player:false})),...this.stations.filter(q=>q.kind==='fabricator'&&q.health>0&&q.team&&q.team!==p.team).map(q=>({q,structure:true}))].map(hit=>{
   const point=[hit.q.position[0],hit.q.position[1]+1,hit.q.position[2]],v=point.map((n,i)=>n-origin[i]),along=v.reduce((n,a,i)=>n+a*direction[i],0),radius=hit.player?.7:.85;
   return {...hit,point,along,miss:Math.hypot(...v.map((n,i)=>n-direction[i]*along)),radius};
  }).filter(h=>h.along>=0&&h.along<=range&&h.miss<h.radius&&this.clear(origin,h.point)).sort((a,b)=>a.along-b.along);
  const hit=candidates[0];if(!hit)return;
  const amount=(rifle?26:24)*(p.infused?1.4:1)*(p.heatUntil>this.now?1.15:1);
  if(hit.player)this.damage(hit.q,amount,p.name,p);
  else if(hit.structure){const before=hit.q.health;hit.q.health=Math.max(0,hit.q.health-amount);this.recordCombat(hit.q.health>0?'hit':'death',p,hit.q,hit.q.position,before-hit.q.health);if(!hit.q.health)this.event(hit.q.name+' disabled')}
  else{
   const before=hit.q.health;hit.q.health=Math.max(0,hit.q.health-amount);hit.q.hostile=true;this.recordCombat(hit.q.health>0?'hit':'death',p,hit.q,hit.q.position,before-hit.q.health);
   if(hit.q.health===0){const robot=hit.q.kind==='robot';this.corpses.push({id:id(),kind:'corpse',name:robot?'Broken robot chassis':hit.q.name+' remains',position:clone(hit.q.position),items:{scrap:robot?12:6,parts:robot?5:2,boards:robot?4:1,dust:hit.q.kind==='zombie'?16:6,bioflesh:1}});this.event(hit.q.name+' neutralized')}
  }
 }
 command(token,message,now=Date.now()){
  this.tick(now);const p=this.players[token];if(!p)throw Error('Unknown session');p.lastSeen=now;
  if(!Number.isSafeInteger(message.seq)||message.seq<1)throw Error('Invalid command sequence');
  if(message.seq<=p.seq)return this.snapshot(token);p.seq=message.seq;
  if(this.phase!=='playing')throw Error('Match has ended');if(!p.alive)throw Error('A teammate must fabricate your next body');
  const a=message.action;
  if(a==='move'){
   const pos=message.position;if(!Array.isArray(pos)||pos.length!==3||!pos.every(Number.isFinite)||!Number.isFinite(message.yaw))throw Error('Invalid position');
   // shortcut: client predicts locomotion; use authoritative fixed-step physics before competitive hosting.
   const elapsed=Math.min(2,Math.max(.05,(now-p.lastMove)/1000));
   if(distance(pos,p.position)>elapsed*80+2||!this.canMove(pos))throw Error('Movement rejected');
   if(message.pitch!==undefined&&(!Number.isFinite(message.pitch)||Math.abs(message.pitch)>Math.PI/2))throw Error('Invalid aim');
   for(const core of Object.values(this.teams).map(t=>t.core))if(core.carrier===token)core.position=clone(pos);
   p.position=clone(pos);p.yaw=message.yaw;p.pitch=message.pitch??0;p.sprinting=!!message.sprinting;p.lastMove=now;
  }else if(a==='fire')this.fire(p,message.direction);
  else if(a==='reload'){
   if(p.equipment.weapon!=='rifle'||p.hands||p.reloadUntil>now)throw Error('Cannot reload');
   const count=Math.min((p.infused?16:12)-p.mag,p.inventory.ammo||0);if(count<1)throw Error('No rounds to reload');p.mag+=count;p.inventory.ammo-=count;p.reloadUntil=now+1000;
  }else if(a==='loot'){
   const box=[...this.crates,...this.corpses,...this.drops].find(c=>c.id===message.target);this.near(p,box,3.5);this.take(p,box.items,message.item,message.amount);
  }else if(a==='lootAll'){
   const box=[...this.crates,...this.corpses,...this.drops].find(c=>c.id===message.target);this.near(p,box,3.5);let taken=0;
   for(const [item,available]of Object.entries(box.items)){
    if(!Object.hasOwn(DATA.items,item))continue;const byWeight=Math.floor((DATA.capacity-weight(p.inventory)-this.reservedWeight(p)+.0001)/DATA.items[item].weight),bySlots=DATA.items[item].slot?this.largeLimit(p)-this.largeUsed(p):available;
    const amount=Math.max(0,Math.min(available,byWeight,bySlots));if(amount){this.take(p,box.items,item,amount);taken+=amount}
   }if(!taken&&Object.values(box.items).some(n=>n>0))throw Error('Satchel or large-item slots full');
  }else if(a==='withdrawCrystal'){
   const station=this.stations.find(s=>s.id===message.target&&s.kind==='crystal'&&s.team===p.team);this.near(p,station);
   const n=message.amount,team=this.teams[p.team];if(!Number.isInteger(n)||n<1||n>team.crystal)throw Error('Invalid crystal split');this.take(p,{dust:team.crystal},'dust',n);team.crystal-=n;
  }else if(a==='deposit'||a==='withdraw'){
   const station=this.stations.find(s=>s.id===message.target&&s.kind==='bank');this.near(p,station);const stock=this.teams[station.team].stock;
   if(a==='withdraw')this.take(p,stock,message.item,message.amount);
   else{if(station.team!==p.team)throw Error('Use your team cache');if(!Object.hasOwn(DATA.items,message.item)||!Number.isInteger(message.amount)||message.amount<1)throw Error('Invalid transfer');spend(p.inventory,{[message.item]:message.amount});add(stock,{[message.item]:message.amount})}
  }else if(a==='craft'||a==='quickCraft'){
   const recipe=Object.hasOwn(DATA.recipes,message.recipe)?DATA.recipes[message.recipe]:null;if(!recipe)throw Error('Unknown recipe');
   let station;if(a==='quickCraft'){if(!recipe.quick)throw Error('This recipe requires a forge')}else{station=this.stations.find(s=>s.id===message.target&&s.kind==='forge');this.near(p,station);}
   if(p.craft)throw Error('Finish or cancel the current batch first');
   if(!has(p.inventory,recipe.cost))throw Error('Missing materials');const next={...p.inventory};spend(next,recipe.cost);const completed={...next};if(recipe.output)add(completed,recipe.output);this.checkCapacity(p,completed);
   p.inventory=next;p.craft={recipe:message.recipe,remaining:recipe.seconds,duration:recipe.seconds,station:station?.id||null};
  }else if(a==='cancelCraft'){
   if(p.craft){add(p.inventory,DATA.recipes[p.craft.recipe].cost);p.craft=null;}
  }else if(a==='equip'){
   const item=DATA.items[message.item];if(!item?.slot)throw Error('Not equipment');const base=item.variantOf||message.item,mod=DATA.items[base];
const next={...p.inventory};spend(next,{[message.item]:1});const slots=[mod.slot,...(mod.covers||[])],removed=new Set(slots.map(s=>p.equipment[s]).filter(Boolean));
for(const old of removed)add(next,{[this.storedId(p,old)]:1});this.checkCapacity(p,next);p.inventory=next;
for(const old of removed)this.unequipBody(p,old);for(const s of slots)p.equipment[s]=base;if(item.variantOf)p.bodyCharged.push(base);
  }
  else if(a==='heal'||a==='heat'){
   // Heat (X) uses a syringe; heal takes a named heal item. Both are quick heals with fixed amounts from the data.
   const kind=a==='heat'?'syringe':message.item;if(!Object.hasOwn(DATA.heals,kind))throw Error('Not a heal item');
   if(p.health>=100)throw Error('Body is healthy');spend(p.inventory,{[kind]:1});p.health=Math.min(100,p.health+DATA.heals[kind].amount);
  }
  else if(a==='rechargeShield'){if(p.equipment.utility!=='shield')throw Error('Equip shield armor first');if(p.shield>=60)throw Error('Shield full');spend(p.inventory,{dust:4});p.shield=Math.min(60,p.shield+30)}
  else if(a==='infuse'){const station=this.stations.find(s=>s.id===message.target&&s.kind==='forge');this.near(p,station);if(p.equipment.weapon!=='rifle'||p.infused)throw Error('Equip an uninfused rifle');spend(p.inventory,{chunk:1,boards:2});p.infused=true}
  else if(a==='chargeBody'){const station=this.stations.find(s=>s.id===message.target&&s.kind==='forge');this.near(p,station);const id=p.equipment[message.slot];if(!id||!DATA.items[id]?.bodyMod)throw Error('Equip a body mod in that slot');if(p.bodyCharged.includes(id))throw Error('Already charged');spend(p.inventory,{chunk:1});p.bodyCharged.push(id)}
  else if(a==='dropItem')this.dropItem(p,message);
  else if(a==='openEntry')this.openEntry(p,message.target);
  else if(a==='takeCore'){
   const core=Object.values(this.teams).map(t=>t.core).find(c=>c.id===message.target);this.near(p,core,3.5);if(core.carrier||p.back)throw Error('Back slot occupied');if(this.largeUsed(p)>=this.largeLimit(p))throw Error('Large-item slots full');
   if(core.station){const station=this.stations.find(s=>s.id===core.station);station.active=false;station.progress=0;core.station=null;this.event(core.team+' Core removed from '+station.name)}core.carrier=token;p.back=core.id;
  }else if(a==='drop')this.dropCarry(p);
  else if(a==='carry'){
   const c=this.components.find(c=>c.id===message.target);this.near(p,c,3.5);const slot=DATA.components[c.type].carry==='back'?'back':'hands',max=DATA.components[c.type].carry==='two'?2:1;
   if(p[slot]||c.carriers.includes(token)||c.carriers.length>=max)throw Error('Carry slot occupied');if(this.largeUsed(p)>=this.largeLimit(p))throw Error('Large-item slots full');p[slot]=c.id;c.carriers.push(token);
  }else if(a==='chargeCore'){
   const station=this.stations.find(s=>s.id===message.target&&s.kind==='charger');this.near(p,station);const core=this.teams[p.team].core;
   if(core.carrier!==token||core.charge>=100)throw Error('Carry your uncharged Core here');spend(p.inventory,DATA.coreChargeCost);core.charge=Math.min(100,core.charge+25);
  }else if(a==='beginChamber'||a==='holdChamber'){
   const station=this.stations.find(s=>s.id===message.target&&s.kind==='fabricator');if(!station||distance(p.position,station.position)>3.5)throw Error('Stay near the chamber');
   if(a==='beginChamber'){const option=this.chamberOption(p,station);if(!option.available)throw Error(option.reason||'Chamber unavailable');p.channel={target:station.id,action:option.action,player:option.player,progress:0,lastHeld:now};p.interactionNotice='';}
   else if(p.channel){if(p.channel.target!==station.id)throw Error('Start holding again');p.channel.lastHeld=now;}
  }else if(a==='cancelChamber'){p.channel=null;
  }else if(a==='buildObjective'||a==='installComponent'||a==='installCore'||a==='activate'){
   const station=this.stations.find(s=>s.id===message.target&&s.kind==='objective');this.near(p,station,5);const recipe=DATA.objectives[station.route];
   if(station.team&&station.team!==p.team)throw Error('Enemy assembly');
   if(a==='buildObjective'){if(station.built)throw Error('Frame already built');spend(p.inventory,recipe.cost);station.built=true;station.team=p.team;this.event(p.team+' built '+station.name)}
   else if(a==='installComponent'){
    if(!station.built)throw Error('Build the machine frame first');// Choose the carried load this objective needs, not simply the first one carried (mixed back and hands loads).
    const c=this.components.find(q=>q.carriers.includes(token)&&recipe.components.includes(q.type)&&!station.installed.includes(q.type));
    if(!c)throw Error('Carry a missing component here');
    if(DATA.components[c.type].carry==='two'&&(c.carriers.length!==2||c.carriers.some(k=>!this.players[k].alive||this.players[k].team!==p.team||distance(this.players[k].position,station.position)>5)))throw Error('Two allied carriers must reach the assembly');
    station.installed.push(c.type);for(const k of c.carriers){const q=this.players[k];if(q.back===c.id)q.back=null;if(q.hands===c.id)q.hands=null}this.components=this.components.filter(q=>q!==c);
   }else if(a==='installCore'){
    const core=this.teams[p.team].core;if(!station.built||core.carrier!==token||core.charge<75)throw Error('Bring your Core with at least 75 charge');core.carrier=null;core.station=station.id;core.position=clone(station.position);p.back=null;
   }else{
    const core=this.teams[p.team].core;if(station.active)throw Error('Already activating');if(!station.built||core.station!==station.id||core.charge<75||!recipe.components.every(k=>station.installed.includes(k)))throw Error('Assembly, components and charged Core required');station.active=true;this.event(p.team+' activating '+station.name);
   }
  }else throw Error('Unknown action');
  return this.snapshot(token);
 }
 tick(now=Date.now()){
  const dt=Math.min(.5,Math.max(0,(now-this.now)/1000));this.now=now;if(this.phase!=='playing')return;
  for(const p of Object.values(this.players).filter(p=>p.alive)){
   if(p.craft){const job=p.craft;job.remaining=Math.max(0,job.remaining-dt);
    if(job.remaining<=0){const recipe=DATA.recipes[job.recipe];p.craft=null;if(recipe.output)add(p.inventory,recipe.output);
     if(recipe.component){const station=this.stations.find(s=>s.id===job.station),position=clone(station.outputPosition);position[0]+=((this.components.length%3)-1)*3.5;this.components.push({id:id(),kind:'component',type:recipe.component,name:DATA.components[recipe.component].name,position,carriers:[]});this.event(DATA.components[recipe.component].name+' fabricated on the workshop apron');}
    }
   }
   if(p.channel){const h=p.channel,s=this.stations.find(s=>s.id===h.target);
    try{if(!s||distance(p.position,s.position)>3.5||now-h.lastHeld>DATA.holdHeartbeatMs)throw Error('Chamber hold cancelled');
     h.progress+=dt;if(h.progress>=DATA.chamberHoldSeconds){p.channel=null;this.finishChamber(p,s,h);p.interactionNotice='Chamber activated';}
    }catch(error){p.channel=null;p.interactionNotice=error.message;}
   }
   const stats=this.stats(p);p.stamina=Math.max(0,Math.min(stats.maxStamina,p.stamina+(p.sprinting?-14:12)*dt));p.shield=Math.max(0,p.shield-dt*.3);
  }
  for(const c of this.components){
   const carriers=c.carriers.map(k=>this.players[k]);
   if(carriers.some(p=>!p?.alive)||(carriers.length===2&&distance(carriers[0].position,carriers[1].position)>5)){if(carriers[0])this.dropCarry(carriers[0]);continue}
   if(carriers.length===(DATA.components[c.type].carry==='two'?2:1))c.position=carriers[0].position.map((_,i)=>carriers.reduce((n,p)=>n+p.position[i],0)/carriers.length);
   else if(carriers[0]&&distance(carriers[0].position,c.position)>3)this.dropCarry(carriers[0]);
  }
  this.drops=this.drops.filter(d=>Object.values(d.items).some(n=>n>0));this.tickDrops(dt);
  this.tickNpcs(now,dt);
  for(const job of [...this.pending]){
   const station=this.stations.find(s=>s.id===job.station),contested=Object.values(this.players).some(p=>p.alive&&p.team!==job.team&&distance(p.position,station.position)<6);
   // A blocked job keeps its progress and says why; it never spends or completes while blocked.
   job.blocked=station.health<=0?'chamber disabled':contested?'enemy nearby':'';if(job.blocked)continue;job.remaining-=dt;
   if(job.remaining<=0){const p=this.players[job.player];p.alive=true;p.health=100;p.shield=0;p.position=clone(station.approach);p.life++;p.invulnerableUntil=now+3000;p.lastMove=now;this.pending=this.pending.filter(j=>j!==job);this.event(p.name+' reconstructed; materials spent')}
  }
  for(const station of this.stations.filter(s=>s.kind==='objective'&&s.active)){
   const core=this.teams[station.team].core;if(core.station!==station.id||core.charge<75){station.active=false;station.progress=0;continue}
   const contested=Object.values(this.players).some(p=>p.alive&&p.team!==station.team&&distance(p.position,station.position)<10)||this.npcs.some(n=>n.health>0&&n.hostile&&distance(n.position,station.position)<8);
   station.contested=contested;station.progress=Math.max(0,station.progress+(contested?-dt:dt));
   if(station.progress>=DATA.objectives[station.route].seconds){this.phase='finished';this.winner=station.team;this.reason=station.name;core.charge-=75;this.event(station.team+' won by '+station.name);return}
  }
  for(const team of Object.values(this.teams)){
   const roster=Object.values(this.players).filter(p=>p.team===team.id),enemy=Object.values(this.players).filter(p=>p.team!==team.id);
   const viable=this.pending.some(j=>{const station=this.stations.find(s=>s.id===j.station);return j.team===team.id&&station.health>0&&!enemy.some(p=>p.alive&&distance(p.position,station.position)<6)});
   if(roster.length&&enemy.some(p=>p.alive)&&!roster.some(p=>p.alive)&&!viable){this.phase='finished';this.winner=enemy[0].team;this.reason='Total attrition';this.event(this.winner+' won by total attrition')}
  }
 }
 snapshot(token){
  const p=this.players[token];if(!p)throw Error('Unknown session');
  const cores=Object.values(this.teams).map(t=>t.core).filter(c=>c.team===p.team||c.station||distance(p.position,c.position)<=25);
  const stations=this.stations.map(s=>s.kind==='bank'&&distance(p.position,s.position)<4?{...s,items:this.teams[s.team].stock}:s.kind==='fabricator'?{...s,interaction:this.chamberOption(p,s)}:s.kind==='objective'?{...s,objectiveStatus:this.objectiveStatus(s)}:s);
  return clone({world:this.manifest.manifestId?'district':'yard',manifestId:this.manifest.manifestId||null,assetRevision:this.manifest.assetRevision||null,seed:this.seed,now:this.now,phase:this.phase,winner:this.winner,reason:this.reason,me:{...p,stats:this.stats(p),weight:weight(p.inventory),reservedWeight:this.reservedWeight(p),largeSlots:this.largeLimit(p),largeUsed:this.largeUsed(p)},players:Object.values(this.players).filter(q=>q.id!==token).map(q=>({id:q.id,name:q.name,team:q.team,position:q.position,yaw:q.yaw,alive:q.alive,health:q.health,back:q.back,hands:q.hands})),team:this.teams[p.team],cores,crates:this.crates,corpses:this.corpses,components:this.components,stations,npcs:this.npcs,centers:this.centers,drops:this.drops,entries:this.entries.map(e=>this.entryView(e,p)),pending:this.pending.filter(j=>j.team===p.team),teamStatus:this.teamStatus(p.team),carries:this.carrySnapshot(),combatEvents:this.combatEventsFor(token),events:this.events});
 }
}
module.exports={FloorfallMatch,DATA,crystal,weight,has,validateData};
