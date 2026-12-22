// Playtest 16 reconnaissance tool. Local single-player simulation: shared team intel
// is a preview only; server-authoritative multiplayer synchronization comes later.
export function createReconTool({THREE,scene,camera,player,obstacles,pads,ramps,$,canvas,worldMode=false}){
 const markers=[],seen=new Set(),raycaster=new THREE.Raycaster(),rayDir=new THREE.Vector3();
 const overlay=$('recon-map'),mapCanvas=$('recon-canvas'),ctx=mapCanvas.getContext('2d');
 const feed=$('recon-feed'),targetLabel=$('recon-target'),toolState=$('recon-state');
 let SIZE=100,scale=mapCanvas.width/(SIZE*2),world=null;
 const origin=mapCanvas.width/2;
 let equipped=false,open=false,aim=null,seq=0,lastDiscover='',lastDiscoverTime=0;
 const targets=[];
 function addTarget(mesh,type,name,position,meta={}){
  targets.push({mesh,type,name,position,meta});
 }
 if(!worldMode){
 for(let i=0;i<obstacles.length;i++){
  const o=obstacles[i];
  addTarget(o.mesh,'STRUCTURE','UNIDENTIFIED STRUCTURE '+String(i+1).padStart(2,'0'),new THREE.Vector3(o.x,o.h/2,o.z));
 }
 for(let i=0;i<pads.length;i++){
  const p=pads[i];addTarget(p.mesh,'TECH','LAUNCH PAD '+(i+1),new THREE.Vector3(p.x,.1,p.z));
 }
 // A handful of test-only salvage objects for scanner identification and mapping.
 const salvage=[
  {x:-15,z:-15,name:'POWER CELL CACHE',type:'LOOT',color:0xe6ad64},
  {x:14,z:20,name:'BODY FABRICATION MODULE',type:'TECH',color:0x85d6cb},
  {x:-26,z:24,name:'CAPITOL ACCESS TERMINAL',type:'TECH',color:0xa6a1e9},
  {x:22,z:-26,name:'HEAVY MACHINE FRAME',type:'LOOT',color:0xd4a47a},
  {x:2,z:30,name:'ABANDONED SURVIVAL HAVEN',type:'HAVEN',color:0x9ec9a0}
 ];
 for(const p of salvage){
  const mesh=new THREE.Mesh(new THREE.BoxGeometry(1.2,1.4,1.2),new THREE.MeshStandardMaterial({color:p.color,emissive:p.color,emissiveIntensity:.16,roughness:.7}));
  mesh.position.set(p.x,.7,p.z);scene.add(mesh);
  addTarget(mesh,p.type,p.name,mesh.position.clone(),{prototype:true});
 }
 }
 const candidates=targets.map(t=>t.mesh);
 const label=(target)=>target?target.name+' · '+Math.round(camera.position.distanceTo(target.position))+'m':'AIM AT A BUILDING OR TECH';
 function announce(message){
  const line=document.createElement('div');line.className='recon-feed-entry';line.textContent=message;
  feed.prepend(line);while(feed.children.length>5)feed.lastChild.remove();
 }
 function setEquipped(value){
  equipped=value;
  toolState.textContent=equipped?'SCANNER EQUIPPED · LMB TAG':'SCANNER STOWED · PRESS G';
  $('recon-tool').classList.toggle('active',equipped);
  $('recon-crosshair').hidden=!equipped;
  if(!equipped)targetLabel.textContent='';else targetLabel.textContent='AIM AT A BUILDING OR TECH';
 }
 function updateAim(){
  if(!equipped||!player)return;
  camera.getWorldDirection(rayDir);
  raycaster.set(camera.position,rayDir);
  raycaster.far=90;
  const hits=raycaster.intersectObjects(world?world.getScanMeshes():candidates,false);
  aim=null;
  for(const hit of hits){
   if(world){const t=world.identifyHit(hit);if(t){aim=t;break}continue}
   const t=targets.find(t=>t.mesh===hit.object);
   if(!t)continue;
   // Don't tag targets through unrelated solid buildings.
   const obstruction=raycaster.intersectObjects(obstacles.map(o=>o.mesh),false)[0];
   if(obstruction&&obstruction.distance<hit.distance-.1&&obstruction.object!==hit.object)continue;
   aim=t;break;
  }
  targetLabel.textContent=label(aim);
 }
 function tag(){
  if(!equipped||open)return false;
  updateAim();
  if(!aim){announce('NO VALID TARGET · AIM AT A STRUCTURE OR OBJECT');return true}
  const match=markers.find(m=>(m.entityId&&m.entityId===aim.id)||(!m.entityId&&m.name===aim.name&&Math.hypot(m.x-aim.position.x,m.z-aim.position.z)<3));
  if(match){announce('ALREADY MAPPED · '+match.name);return true}
  const m={id:++seq,entityId:aim.id||null,x:aim.position.x,z:aim.position.z,name:aim.name,type:aim.type,source:'LASER TAG',time:Date.now()};
  markers.push(m);seen.add(world?Math.round(m.x/world.map.tileMeters)+','+Math.round(m.z/world.map.tileMeters):Math.floor(m.x/10)+','+Math.floor(m.z/10));
  announce('TEAM INTEL + '+m.name);drawMap();return true;
 }
 function manualPin(x,z,type='CUSTOM',name='TEAM WAYPOINT'){
  const m={id:++seq,x,z,name,type,source:'MANUAL PIN',time:Date.now()};
  markers.push(m);announce('WAYPOINT + '+name);drawMap();return m;
 }
 function reveal(){
  const unit=world?world.map.tileMeters:10;
  const cx=world?Math.round(player.pos.x/unit):Math.floor(player.pos.x/10),cz=world?Math.round(player.pos.z/unit):Math.floor(player.pos.z/10);
  for(let dz=-1;dz<=1;dz++)for(let dx=-1;dx<=1;dx++)seen.add((cx+dx)+','+(cz+dz));
 }
 function drawMap(){
  const w=mapCanvas.width,h=mapCanvas.height;
  ctx.fillStyle='#09171d';ctx.fillRect(0,0,w,h);
  ctx.lineWidth=.5;
  if(world){
   const T=world.map.tileMeters;
   const regionColors={neighborhood:'#506958',industrial:'#536b6f',vertical:'#67768b',capitol:'#988673'};
   for(const t of world.layout.tiles){
    if(!t||!seen.has(t.dx+','+t.dz))continue;
    ctx.fillStyle=t.water?'#326e80':t.bridge?'#9d9c87':t.terrain==='road'?'#253d47':t.terrain==='park'?'#4b7656':t.essential?'#b3a17d':regionColors[t.ring];
    const bx=origin+(t.dx-.5)*T*scale,bz=origin+(t.dz-.5)*T*scale;
    ctx.fillRect(bx+.4,bz+.4,T*scale-.8,T*scale-.8);
    if(t.siteId&&t.terrain==='parcel'){
     ctx.fillStyle='#172a32';ctx.fillRect(bx+T*scale*.22,bz+T*scale*.22,T*scale*.56,T*scale*.56);
    }
   }
   ctx.strokeStyle='#65808c';ctx.lineWidth=.8;
   ctx.beginPath();ctx.arc(origin,origin,world.map.activeRadius*T*scale,0,Math.PI*2);ctx.stroke();
  }else{
   for(let x=-100;x<=100;x+=10)for(let z=-100;z<=100;z+=10){
    const gx=x/10,gz=z/10;
    if(!seen.has(gx+','+gz))continue;
    ctx.fillStyle='#243841';ctx.fillRect(origin+x*scale,origin+z*scale,10*scale-.7,10*scale-.7);
   }
   ctx.strokeStyle='#37515b';ctx.beginPath();
   for(let i=-100;i<=100;i+=10){ctx.moveTo(origin+i*scale,0);ctx.lineTo(origin+i*scale,h);ctx.moveTo(0,origin+i*scale);ctx.lineTo(w,origin+i*scale)}
   ctx.stroke();
   // Only discovered geometry is visible; marker pins remain visible once tagged.
   for(const o of obstacles){
    if(!seen.has(Math.floor(o.x/10)+','+Math.floor(o.z/10)))continue;
    ctx.fillStyle='#58727c';ctx.fillRect(origin+(o.x-o.w/2)*scale,origin+(o.z-o.d/2)*scale,o.w*scale,o.d*scale);
   }
  }
  for(const m of markers){
   const x=origin+m.x*scale,z=origin+m.z*scale;
   ctx.beginPath();ctx.arc(x,z,5,0,Math.PI*2);
   ctx.fillStyle=m.type==='LOOT'?'#eebc78':m.type==='HAVEN'?'#9de4b7':m.type==='CUSTOM'?'#faf4c4':'#8adce6';ctx.fill();
   ctx.strokeStyle='#101b23';ctx.lineWidth=1.8;ctx.stroke();
   ctx.font='10px monospace';ctx.fillStyle='#f0e7d7';ctx.fillText(m.name,x+9,z-6);
  }
  const px=origin+player.pos.x*scale,pz=origin+player.pos.z*scale;
  ctx.save();ctx.translate(px,pz);ctx.rotate(-player.yaw);
  ctx.fillStyle='#fff4bd';ctx.beginPath();ctx.moveTo(0,-8);ctx.lineTo(5,6);ctx.lineTo(-5,6);ctx.closePath();ctx.fill();ctx.restore();
  $('recon-count').textContent=markers.length+' TEAM MARKERS';
 }
 function setOpen(value){
  if(open===value)return;
  open=value;overlay.hidden=!open;
  if(open){document.exitPointerLock();reveal();drawMap()}
  else if(document.pointerLockElement!==canvas)canvas.requestPointerLock();
 }
 mapCanvas.addEventListener('click',e=>{
  const rect=mapCanvas.getBoundingClientRect();
  const x=((e.clientX-rect.left)/rect.width*mapCanvas.width-origin)/scale;
  const z=((e.clientY-rect.top)/rect.height*mapCanvas.height-origin)/scale;
  if(Math.abs(x)>SIZE||Math.abs(z)>SIZE)return;
  const name=window.prompt('Label this location for your team:','TEAM WAYPOINT');
  if(name===null)return;
  manualPin(Math.round(x),Math.round(z),'CUSTOM',name.trim().slice(0,42)||'TEAM WAYPOINT');
 });
 $('recon-close').addEventListener('click',()=>setOpen(false));
 $('recon-clear').addEventListener('click',()=>{markers.length=0;announce('TEAM PINS CLEARED');drawMap()});
 $('recon-tool').addEventListener('click',()=>setEquipped(!equipped));
 $('recon-open').addEventListener('click',()=>setOpen(!open));
 function key(e){
  if(!player||e.repeat||e.target.matches('input,textarea'))return false;
  if(e.code==='KeyG'){setEquipped(!equipped);return true}
  if(e.code==='KeyM'){setOpen(!open);return true}
  if(e.code==='Escape'&&open){setOpen(false);return true}
  return false;
 }
 function tick(){
  reveal();
  if(equipped&&!open)updateAim();
 }
 announce('RECON KIT READY · G EQUIP · M MAP');
 function setWorld(next){
  world=next||null;
  if(world){SIZE=world.map.tileMeters*world.map.activeRadius+world.map.tileMeters;scale=mapCanvas.width/(SIZE*2);seen.clear();markers.length=0;seq=0;reveal();announce('NEW WORLD SEED · SCOUT TO REVEAL YOUR MAP')}
  drawMap();
 }
 return {key,tick,tag,drawMap,setOpen,setWorld,get open(){return open},get equipped(){return equipped},get markers(){return markers}};
}
