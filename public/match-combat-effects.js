const STYLES={robot:{label:'SECURITY ROBOT',color:'#8499a5',accent:'#f6b966',health:120},zombie:{label:'INFECTED',color:'#70896b',accent:'#b5ce79',health:110},gang:{label:'GANG DEFENDER',color:'#5d6475',accent:'#e5a17f',health:80},human:{label:'SURVIVOR',color:'#8c9686',accent:'#b1e2cb',health:80}};
export const combatStyle=kind=>STYLES[kind]||{label:'SCAVENGER',color:'#7897a6',accent:'#c1dce5',health:100};
export function damageBearing(position,yaw,source){return ((Math.atan2(source[0]-position.x,-(source[2]-position.z))+yaw)*180/Math.PI+540)%360-180}

export function createMatchCombatEffects({THREE,scene,camera,player,world}){
 const box=new THREE.BoxGeometry(1,1,1),puff=new THREE.IcosahedronGeometry(1,0),ray=new THREE.Raycaster(),direction=new THREE.Vector3(),target=new THREE.Vector3();
 const steel=new THREE.MeshStandardMaterial({color:'#35434c',roughness:.8,metalness:.45}),dark=new THREE.MeshStandardMaterial({color:'#232e35',roughness:.9}),glow=new THREE.MeshBasicMaterial({color:'#efc07c'});
 document.body.insertAdjacentHTML('beforeend','<div id="combat-hit" hidden aria-hidden="true"><span>×</span><small></small></div><div id="combat-damage" hidden aria-hidden="true"></div><div id="combat-direction" hidden aria-hidden="true"></div><section id="combat-target" hidden aria-label="Nearby character"><strong></strong><small></small><progress max="100" value="100" aria-label="Target health"></progress></section>');
 const hit=document.getElementById('combat-hit'),damage=document.getElementById('combat-damage'),arrow=document.getElementById('combat-direction'),health=document.getElementById('combat-target');
 let hitUntil=0,damageUntil=0,directionUntil=0,source=null,lastEvent=0,started=false,lastAim=0,aimId=null,hitCount=0,damageCount=0;
 const flashes=new Map(),reacts=new Map(),pool=Array.from({length:12},()=>{
  const group=new THREE.Group(),smoke=new THREE.MeshBasicMaterial({color:'#87929a',transparent:true,opacity:.3,depthWrite:false});group.visible=false;
  for(let i=0;i<3;i++){const part=new THREE.Mesh(box,i===0?steel:glow);group.add(part)}
  for(let i=0;i<3;i++)group.add(new THREE.Mesh(puff,smoke));
  const line=new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(),new THREE.Vector3()]),new THREE.LineBasicMaterial({color:'#e6bd82',transparent:true,opacity:.7}));group.add(line);scene.add(group);return {group,smoke,line,until:0,start:0,type:'',robot:false};
 });let cursor=0;
 function part(group,material,x,y,z,w,h,d){const mesh=new THREE.Mesh(box,material);mesh.position.set(x,y,z);mesh.scale.set(w,h,d);mesh.castShadow=true;group.add(mesh);return mesh}
 function createBody(e){
  const style=combatStyle(e.kind),group=new THREE.Group(),skin=new THREE.MeshStandardMaterial({color:e.color||style.color,roughness:.85,metalness:e.kind==='robot'?.5:.08}),accent=new THREE.MeshBasicMaterial({color:style.accent});group.name='combat-actor:'+e.id;group.userData.kind=e.kind||'player';group.userData.skin=skin;
  const robot=e.kind==='robot',infected=e.kind==='zombie',torso=part(group,skin,0,1.25,0,robot?.8:.57,robot?.78:.65,.38),head=part(group,robot?steel:skin,0,1.9,infected?-.12:0,robot?.46:.36,.36,.34);
  const legs=[-1,1].map(s=>part(group,robot?steel:dark,s*.19,.47,0,.23,.85,.26));
  const arms=[-1,1].map(s=>part(group,skin,s*(robot?.56:.39),1.24,infected?-.18:0,robot?.25:.18,.72,.23));
  if(robot){part(group,accent,0,1.94,-.18,.3,.07,.04);part(group,steel,0,1.28,-.23,.6,.36,.15);for(const s of [-1,1])part(group,accent,s*.2,.8,-.2,.08,.1,.06)}
  else if(infected){torso.rotation.x=.22;head.rotation.z=.18;arms[0].rotation.x=-.65;arms[1].rotation.x=-.4;part(group,dark,-.1,1.37,-.21,.22,.24,.05)}
  else if(e.kind==='gang'){part(group,steel,0,1.28,-.23,.49,.45,.09);part(group,dark,0,1.88,-.18,.38,.15,.06);part(group,accent,.24,1.38,-.29,.08,.18,.04);part(group,dark,.33,1.12,-.4,.12,.16,.52)}
  else if(e.kind==='human'){part(group,dark,0,1.25,.29,.45,.5,.25);part(group,accent,0,1.25,-.21,.1,.27,.04);part(group,accent,0,1.25,-.23,.27,.1,.04)}
  else part(group,steel,0,1.24,-.21,.46,.4,.05);
  group.userData.legs=legs;group.userData.arms=arms;group.userData.torso=torso;return group;
 }
 function createWreck(e){
  const group=new THREE.Group(),robot=/robot chassis/i.test(e.name);group.name='combat-wreck:'+e.id;group.userData.robot=robot;
  if(robot){part(group,steel,0,.25,0,.9,.42,.65);part(group,steel,.6,.12,.2,.55,.2,.23);part(group,dark,-.55,.16,-.22,.42,.26,.3);part(group,glow,0,.48,-.12,.28,.035,.1)}
  else{part(group,dark,0,.22,0,.85,.42,.58);part(group,steel,0,.27,0,.12,.45,.6);part(group,glow,.22,.46,0,.1,.03,.16)}return group;
 }
 function spawn(type,position,from,robot=false){
  const fx=pool[cursor++%pool.length],now=performance.now();fx.type=type;fx.robot=robot;fx.start=now;fx.until=now+(type==='death'?1400:type==='attack'?170:260);fx.group.position.set(...position);fx.group.visible=true;
  fx.group.children.forEach(child=>child.visible=false);
  if(type==='attack'&&from){const a=fx.line.geometry.attributes.position;a.setXYZ(0,from[0]-position[0],from[1]+1.4-position[1],from[2]-position[2]);a.setXYZ(1,0,1,0);a.needsUpdate=true;fx.line.geometry.computeBoundingSphere();fx.line.visible=true}
  else for(let i=0;i<(type==='death'&&robot?6:3);i++)fx.group.children[i].visible=true;
 }
 function sync(previous,next,meshes){
  const now=performance.now(),events=next.combatEvents||[];
  // Seed from the first snapshot: joining/reconnecting must not replay old shots.
  if(!started){lastEvent=Math.max(0,...events.map(e=>Number.isSafeInteger(e.id)?e.id:0));started=true}
  else for(const event of events){
   if(!Number.isSafeInteger(event.id)||event.id<=lastEvent)continue;lastEvent=event.id;if(next.now-event.at>1500||next.now<event.at)continue;
   if(['hit','death'].includes(event.kind)&&event.damage>0){
    if(event.sourceId===next.me.id&&event.targetId!==next.me.id){hitUntil=now+250;hitCount++;reacts.set(event.targetId,{t:now,lethal:event.kind==='death',side:Math.random()<.5?-1:1});dispatchEvent(new CustomEvent('floorfall:hit',{detail:{damage:event.damage,lethal:event.kind==='death'}}));hit.querySelector('small').textContent=String(Math.round(event.damage));hit.dataset.target=event.targetId;hit.dataset.lethal=String(event.kind==='death')}
    if(event.targetId===next.me.id){damageUntil=now+450;damageCount++;dispatchEvent(new CustomEvent('floorfall:damage',{detail:{damage:event.damage}}));if(event.sourcePosition){source=event.sourcePosition;directionUntil=now+900}}
    if(event.position)spawn('hit',event.position);
   }
   if(event.kind==='attack'&&event.position&&event.sourcePosition)spawn('attack',event.position,event.sourcePosition);
  }
  if(previous&&previous.me.life===next.me.life&&next.me.health<previous.me.health)damageUntil=now+450;
  if(previous){const old=new Map(previous.npcs.map(n=>[n.id,n]));for(const npc of next.npcs){const before=old.get(npc.id);if(!before)continue;if(npc.kind!=='zombie'&&npc.lastAttackAt>before.lastAttackAt){const target=npc.targetId===next.me.id?next.me:next.players.find(p=>p.id===npc.targetId);if(target)spawn('attack',target.position,npc.position)}if(npc.health>=before.health)continue;if(npc.health<=0&&before.health>0)spawn('death',npc.position,null,npc.kind==='robot');else{flashes.set(npc.id,now+180);const mesh=meshes.get(npc.id);if(mesh?.userData.skin)mesh.userData.skin.emissive.set('#b96845')}}}
  if(previous&&previous.me.life!==next.me.life){damageUntil=directionUntil=hitUntil=0;source=null;aimId=null}
 }
 function tick(state,meshes,dialogOpen){
  const now=performance.now(),active=state.me.alive&&state.phase==='playing';hit.hidden=!active||now>=hitUntil;damage.hidden=!active||now>=damageUntil;arrow.hidden=!active||!source||now>=directionUntil;
  if(!arrow.hidden)arrow.style.transform=`translate(-50%,-50%) rotate(${damageBearing(player.pos,player.yaw,source)}deg)`;
  // Hit reactions: torso snaps back, head jerks, brief emissive flash.
  for(const [id,r]of reacts){const g=meshes.get(id),age=(now-r.t)/1000,torso=g?.userData.torso;if(!g||age>.45){if(torso&&torso.userData.baseRx!=null){torso.rotation.x=torso.userData.baseRx;torso.rotation.z=torso.userData.baseRz}g?.userData.skin?.emissive.set(0);reacts.delete(id);continue}
   const k=Math.sin(Math.min(1,age/.45)*Math.PI)*(1-age/.45)*(r.lethal?1.6:1);
   if(torso){torso.userData.baseRx??=torso.rotation.x;torso.userData.baseRz??=torso.rotation.z;torso.rotation.x=torso.userData.baseRx-.45*k;torso.rotation.z=torso.userData.baseRz+.18*k*r.side}
   g.userData.skin?.emissive.setRGB(.5*k,.25*k,.18*k)}
  for(const [id,until]of flashes)if(now>=until){meshes.get(id)?.userData.skin?.emissive.set(0);flashes.delete(id)}
  for(const fx of pool){if(now>=fx.until){fx.group.visible=false;continue}const t=(now-fx.start)/(fx.until-fx.start);fx.smoke.opacity=(1-t)*.28;for(let i=0;i<3;i++){const part=fx.group.children[i];part.position.set((i-1)*(.15+t*.25),fx.type==='death'?.18+Math.sin(t*Math.PI)*.3:.85+(i-1)*t*.3,(i-1)*t*.2);part.scale.setScalar(fx.type==='death'?.23:(1-t)*.07);if(fx.type==='death'){part.scale.y=.14;part.rotation.z=t*(i-1)*1.4}const smoke=fx.group.children[i+3];smoke.position.set((i-1)*t*.3,.3+t*1.4,0);smoke.scale.setScalar(.08+t*.35)}}
  for(const npc of state.npcs){const group=meshes.get(npc.id);if(!group?.visible)continue;const attacking=state.now-npc.lastAttackAt<250,moving=(npc.state==='chase'||npc.state==='return')&&!attacking;const stride=moving?Math.sin(now*.009)*.3:0;group.userData.legs?.forEach((leg,i)=>leg.rotation.x=(i?1:-1)*stride);group.userData.arms?.forEach(arm=>arm.rotation.x=npc.kind==='zombie'?-.5:(attacking?-.7:0));if(npc.targetId){const p=npc.targetId===state.me.id?state.me:state.players.find(p=>p.id===npc.targetId);if(p)group.rotation.y=Math.atan2(npc.position[0]-p.position[0],npc.position[2]-p.position[2])}}
  if(now-lastAim>120){lastAim=now;aimId=null;if(active&&!dialogOpen){camera.getWorldDirection(direction);let best=28;for(const e of [...state.npcs.filter(n=>n.health>0),...state.players.filter(p=>p.alive&&p.team!==state.me.team)]){target.set(...e.position);target.y+=1.3;target.sub(camera.position);const d=target.length();if(d>=best||d<.1||target.dot(direction)/d<.985)continue;ray.set(camera.position,target.normalize());ray.far=d-.35;if(!ray.intersectObjects(world.getScanMeshes(),true).length){best=d;aimId=e.id}}}}
  const e=[...state.npcs,...state.players].find(n=>n.id===aimId&&n.health>0);health.hidden=!active||dialogOpen||!e;
  if(e&&!health.hidden){const style=combatStyle(e.kind),neutral=e.kind==='human'&&!e.hostile;health.querySelector('strong').textContent=e.name||style.label;health.querySelector('small').textContent=(neutral?'NEUTRAL':e.state==='attack'?'ATTACKING':'')+' · '+Math.round(player.pos.distanceTo(target.set(...e.position)))+'m';health.querySelector('progress').max=e.maxHealth||style.health;health.querySelector('progress').value=e.health;health.dataset.target=e.id;health.dataset.kind=e.kind||'player'}
 }
 return {createBody,createWreck,sync,tick,get diagnostics(){return {hitCount,damageCount,lastDamageSource:source,lastEvent,aimId,poolSize:pool.length,activeEffects:pool.filter(f=>f.group.visible).length}}};
}
