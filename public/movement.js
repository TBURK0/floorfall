import * as THREE from 'three';
import {CLASS_DEFS,DEFAULT_CLASS_ID,getClass} from './classes.js';
import {createReconTool} from './recon.js';
import {createWorldScene} from './world-scene.js';
import {createTemplateWorld} from './template-world.js';
import {createFloorfallClient} from './floorfall-match.js';
import {createHouseVisualQA} from './house-visual-qa.js';
import {createRetroRenderer} from './retro-render.js';
import {createEnvironmentCycle} from './environment-cycle.js';
import {createHifiRenderer} from './hifi-render.js';
import {createViewmodel} from './viewmodel.js';
import {createImpactFx} from './impact-fx.js';
import {createLightPool} from './light-pool.js';
import {sweepHorizontal} from './world-physics.js';
import {movementModifiers,applyWallCling} from './movement-modifiers.js';
import {createGearVisuals} from './gear-visuals.js';
import {createCrystal,crystalMultiplier,useSyringe,tickCrystal} from './crystal.js';
import {MODS,SATCHEL_SIZE,BASIC_BODY_SPEED,ITEM_NAMES,RARES,createSatchel,addMaterial,satchelCount,canCraft,craftMod,bodyStats,dropLootBag,lootBag,CHARGE_COST,SHARD_VALUE,isCharged,baseId,modName,chargeMod,slotsOf,uniqueSlots} from './crafting.js';
const crystal=createCrystal();
const worldMode=new URLSearchParams(location.search).get('world')==='1';
const templateMode=worldMode&&new URLSearchParams(location.search).get('templates')==='1';
const matchMode=templateMode&&new URLSearchParams(location.search).get('match')==='1';
if(matchMode)document.body.classList.add('floorfall-match');
if(templateMode)document.body.classList.add('template-yard');
if(!worldMode)document.body.classList.add('movement-sandbox');
const districtMode=templateMode&&new URLSearchParams(location.search).get('district')==='1';
const worldSeed=districtMode?(new URLSearchParams(location.search).get('room')||'FALL01').toUpperCase():new URLSearchParams(location.search).get('seed')||'outside-the-wall-001';
const houseMode=new URLSearchParams(location.search).get('house')==='1';
const autoVisualQA=new URLSearchParams(location.search).get('visual')==='1';
let world=null;
function navigateToWorld(seed){
 if(districtMode){const url=new URL(location.href);url.searchParams.set('room',String(seed||'FALL01').toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,8)||'FALL01');url.searchParams.delete('seed');location.href=url;return}
 const chosen=String(seed||'outside-the-wall-001').trim().slice(0,60)||'outside-the-wall-001';
 location.href='index.html?world=1'+(templateMode?'&templates=1':'')+'&seed='+encodeURIComponent(chosen);
}
function rollWorldSeed(){if(districtMode)return Math.random().toString(36).slice(2,10).toUpperCase();return 'city-'+Date.now().toString(36)+'-'+Math.floor(Math.random()*65536).toString(36)}

const $=id=>document.getElementById(id), canvas=$('game');
const scene=new THREE.Scene();scene.background=new THREE.Color(0x171e27);scene.fog=new THREE.Fog(0x171e27,30,115);
const renderer=new THREE.WebGLRenderer({canvas,antialias:!worldMode||templateMode});renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
if(worldMode){
 renderer.toneMapping=THREE.ACESFilmicToneMapping;
 renderer.toneMappingExposure=1.22;
 renderer.outputColorSpace=THREE.SRGBColorSpace;
 // Default to a more stable GPU budget while traversing the procedural city.
 // `?graphics=ultra` restores the original high-pixel-density test setting.
 const ultra=new URLSearchParams(location.search).get('graphics')==='ultra';
 renderer.setPixelRatio(Math.min(devicePixelRatio,ultra?1.65:1.40));
}
// Retro is the world-mode default, never imposed on the movement-lab baseline.
// Append ?retro=0 to compare full-resolution, higher fidelity rendering.
// Matches default to the rugged high-fidelity look; ?look=retro restores PS2,
// ?look=hifi enables it in other world modes.
const lookParam=new URLSearchParams(location.search).get('look');
const hifiLook=worldMode&&(lookParam==='hifi'||(matchMode&&lookParam!=='retro'));
const retro=hifiLook?createHifiRenderer(THREE,renderer,{enabled:true}):createRetroRenderer(THREE,renderer,{
 enabled:worldMode&&new URLSearchParams(location.search).get('retro')!=='0',
 height:templateMode?540:new URLSearchParams(location.search).get('retroRes')==='low'?224:288,
 profile:templateMode?'ps2':'ps1'
});
const camera=new THREE.PerspectiveCamera(85,1,.05,templateMode?600:200);
const viewmodel=(matchMode||lookParam==='hifi')&&new URLSearchParams(location.search).get('viewmodel')!=='0'?createViewmodel({THREE,camera,scene}):null;
const sunWorld=new THREE.Vector3();
const impacts=viewmodel?createImpactFx({THREE,scene,camera,ignore:[],muzzleWorld:v=>viewmodel.muzzleWorld(v)}):null;
scene.add(new THREE.HemisphereLight(0xb8d3ee,0x3a3630,2));
const sun=new THREE.DirectionalLight(0xffd7ad,2.5);sun.position.set(-20,45,20);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);sun.shadow.camera.left=-65;sun.shadow.camera.right=65;sun.shadow.camera.top=65;sun.shadow.camera.bottom=-65;scene.add(sun);
if(worldMode){
 // Cascading shadows are unnecessary for the one-house QA. A tighter, moving
 // high-resolution directional shadow camera gives actual form to porches,
 // gables, furniture and window jambs in the current neighborhood.
 sun.intensity=2.05;
 sun.shadow.mapSize.set(new URLSearchParams(location.search).get('graphics')==='ultra'?2048:1536,new URLSearchParams(location.search).get('graphics')==='ultra'?2048:1536);
 sun.shadow.camera.left=-49;sun.shadow.camera.right=49;
 sun.shadow.camera.top=49;sun.shadow.camera.bottom=-49;
 sun.shadow.camera.near=1;sun.shadow.camera.far=170;
 sun.shadow.normalBias=.035;sun.shadow.bias=-.00015;
 sun.shadow.camera.updateProjectionMatrix();
 scene.add(sun.target);
 const sky=scene.children.find(obj=>obj.isHemisphereLight);
 if(sky)sky.intensity=1.28;
}
const mat=(c)=>new THREE.MeshStandardMaterial({color:c,roughness:.85});
const floorMat=mat(0x303e43),wallMat=mat(0x53626b),accentMat=mat(0xc48760),playerMat=mat(0xc7bca5);
function block(x,y,z,w,h,d,m=wallMat){const mesh=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m);mesh.position.set(x,y,z);mesh.castShadow=true;mesh.receiveShadow=true;scene.add(mesh);return mesh}
if(!worldMode)block(0,-.25,0,200,.5,200,floorMat);
if(!worldMode){const grid=new THREE.GridHelper(200,100,0x6e8589,0x46565b);grid.position.y=.012;scene.add(grid)}
const obstacles=[];
function obstacle(x,z,w,h,d){const mesh=block(x,h/2,z,w,h,d);obstacles.push({x,z,w,d,h,mesh})}
if(!worldMode)for(const [x,z,w,h,d] of [[-11,-9,5,4,5],[10,-13,7,7,5],[-17,11,5,3,9],[17,12,5,5,7],[-4,-24,10,5,4],[6,25,8,7,4],[-28,0,5,4,10],[28,0,5,4,10]])obstacle(x,z,w,h,d);
if(!worldMode)for(let i=0;i<9;i++){const z=-34+i*8;block(-37,1.5,z,1,3,3);block(37,1.5,z,1,3,3)}
if(!worldMode)for(let i=0;i<12;i++){const x=-33+i*6;block(x,.04,-38,2,.08,2,accentMat)}
// Traversal course: ramps rise toward +Z; downhill points toward -Z.
const ramps=[];
function ramp(x,z,w,length,rise){
 const geometry=new THREE.BufferGeometry();
 const a=-w/2,b=w/2,c=-length/2,d=length/2;
 const vertices=new Float32Array([a,0,c,b,0,c,b,rise,d,a,0,c,b,rise,d,a,rise,d,a,0,c,a,rise,d,b,rise,d,b,0,c,b,rise,d,b,0,c,a,0,c,a,rise,d]);
 geometry.setAttribute('position',new THREE.BufferAttribute(vertices,3));geometry.computeVertexNormals();
 const mesh=new THREE.Mesh(geometry,new THREE.MeshStandardMaterial({color:0x6595a0,side:THREE.DoubleSide,roughness:.75}));
 mesh.position.set(x,0,z);mesh.receiveShadow=true;mesh.castShadow=true;scene.add(mesh);
 ramps.push({x,z,w,length,rise});
 block(x,.035,z-length/2,w,.07,.25,accentMat);
}
if(!worldMode){ramp(-18,27,8,18,7);ramp(18,-25,8,18,6);ramp(0,-7,7,15,5)}
const pads=[];
function jumpPad(x,z,power=19){
 const mesh=new THREE.Mesh(new THREE.CylinderGeometry(2.2,2.2,.22,24),new THREE.MeshStandardMaterial({color:0x38e6ad,emissive:0x087b5c,emissiveIntensity:.65}));
 mesh.position.set(x,.12,z);scene.add(mesh);pads.push({x,z,power,cooldown:0,mesh});
}
if(!worldMode){jumpPad(-18,1);jumpPad(18,0);jumpPad(0,33,22)}
const avatar=new THREE.Group();scene.add(avatar);
const gear=createGearVisuals({THREE,scene,avatar});
// Crafting slice 1: finite material pickups, satchel, Workbench body mods (sandbox only for now).
const satchel=createSatchel(),bodyMods={},pickups=[];
const MATERIAL_COLORS={shard:0xb46bff,scrap:0x9a9a8c,wire:0xd9823b,cell:0x52a8ff,spring:0xd8d24a,gel:0x5fe07a,robotCore:0xffb13b,jetTurbine:0x6fd0ff,gravityLens:0x7ff0ff};
// Rares get a bigger gem silhouette and a floating halo; tickCrafting animates them.
function pickup(x,z,material,ground=0){const rare=RARES.includes(material),color=MATERIAL_COLORS[material];const mesh=rare?gear.rareMesh(material,color):new THREE.Mesh(new THREE.BoxGeometry(.6,.6,.6),new THREE.MeshStandardMaterial({color,emissive:color,emissiveIntensity:.35}));const y=ground+(rare?1:.5);mesh.position.set(x,y,z);scene.add(mesh);pickups.push({x,z,y,ground,material,mesh,rare})}
const bench={x:7,z:6},forge={x:-7,z:6};let benchModel=null,forgeModel=null;
if(!worldMode){
 benchModel=gear.bench(bench.x,bench.z);forgeModel=gear.forge(forge.x,forge.z);
 for(const [x,z,m] of [[-6,4,'scrap'],[-8,18,'scrap'],[24,6,'scrap'],[-26,-4,'scrap'],[3,-30,'scrap'],[-14,-6,'spring'],[14,22,'spring'],[-30,20,'spring'],[22,-6,'wire'],[-4,30,'wire'],[28,-30,'cell'],[-24,-28,'cell'],[30,26,'gel'],[-32,-14,'gel'],[0,-14,'shard'],[12,30,'shard'],[-20,30,'shard'],[32,0,'shard'],[-34,4,'shard'],[16,-34,'shard'],[-12,-34,'shard'],[34,-16,'shard']])pickup(x,z,m);
 pickup(-30,34,'robotCore');pickup(34,34,'jetTurbine');pickup(10,-13,'gravityLens',7); // lens sits on the tallest block: climb for it
}
// Slice 2: health, fall damage, death -> Loot Bag, respawn in a weaker Basic Body.
let health=100,basicBody=false,spawn=null;const bags=[];
function hurt(amount,why){
 health-=amount*(1-bodyStats(bodyMods).armor);
 if(health>0)return abilityNote(why+' · -'+Math.round(amount*(1-bodyStats(bodyMods).armor)));
 const mesh=new THREE.Mesh(new THREE.BoxGeometry(.9,.7,.9),new THREE.MeshStandardMaterial({color:0xd94b4b,emissive:0xd94b4b,emissiveIntensity:.6}));
 mesh.position.set(player.pos.x,player.pos.y+.4,player.pos.z);scene.add(mesh);
 bags.push({x:player.pos.x,y:player.pos.y,z:player.pos.z,mesh,...dropLootBag(satchel,bodyMods,crystal)});
 spawn??=player.pos.clone();player.pos.copy(spawn);player.vel.set(0,0,0);health=100;basicBody=true;
 $('body-mods').textContent='BASIC BODY';
 abilityNote('KILLED · '+why+' · LOOT BAG DROPPED (RED) · RESPAWNED IN BASIC BODY');
}
function tickCrafting(t){
 if(!spawn)spawn=player.pos.clone();
 for(let i=bags.length-1;i>=0;i--){const b=bags[i];b.mesh.rotation.y=t;const d=Math.hypot(b.x-player.pos.x,b.z-player.pos.z);if(d>4)b.armed=true;if(b.armed&&d<1.8&&Math.abs(b.y-player.pos.y)<2.5){const empty=lootBag(b,satchel,bodyMods,crystal);abilityNote(empty?'LOOT BAG RECOVERED':'LOOT BAG · SATCHEL/SLOTS FULL');$('body-mods').textContent=bodyLabel()||(basicBody?'BASIC BODY':'BARE');if(empty){scene.remove(b.mesh);bags.splice(i,1)}}}
 $('health').textContent=Math.max(0,Math.ceil(health));
 for(let i=pickups.length-1;i>=0;i--){const p=pickups[i];p.mesh.rotation.y=t*1.5;if(p.rare){p.mesh.position.y=p.y+Math.sin(t*2.4)*.12;p.mesh.userData.glow.emissiveIntensity=.7+.3*Math.sin(t*4)}if(Math.hypot(p.x-player.pos.x,p.z-player.pos.z)<1.6&&Math.abs(player.pos.y-p.ground)<2){if(p.material==='shard'?(crystal.level=Math.min(100,crystal.level+SHARD_VALUE),true):addMaterial(satchel,p.material)){scene.remove(p.mesh);pickups.splice(i,1);abilityNote('+1 '+(ITEM_NAMES[p.material]??p.material.toUpperCase()))}else abilityNote('SATCHEL FULL')}}
 const near=!worldMode&&Math.hypot(bench.x-player.pos.x,bench.z-player.pos.z)<3.5,panel=$('bench-panel');
 $('satchel').textContent=satchelCount(satchel)+'/'+SATCHEL_SIZE;$('satchel-detail').textContent=Object.entries(satchel).filter(([,n])=>n).map(([m,n])=>m+' '+n).join(' · ')||'empty';
 const nearForge=!worldMode&&Math.hypot(forge.x-player.pos.x,forge.z-player.pos.z)<3.5,fp=$('forge-panel');
 if(fp.hidden!==!nearForge)fp.hidden=!nearForge;
 if(nearForge)$('forge-list').innerHTML=forgeSlots().map((slot,i)=>{const v=bodyMods[slot],m=MODS[baseId(v)];return `<div class="${!isCharged(v)&&crystal.level>=CHARGE_COST?'ok':''}">[${i+1}] ${modName(v)} <small>${isCharged(v)?'already charged':'→ '+m.chargedDesc+' · '+CHARGE_COST+' crystal'}</small></div>`}).join('')||'<div>Equip a mod at the Workbench first.</div>';
 if(panel.hidden!==!near)panel.hidden=!near;
 if(near)$('bench-list').innerHTML=Object.entries(MODS).map(([id,m],i)=>`<div class="${canCraft(satchel,id)?'ok':''}">[${i+1}] ${m.name} <small>${slotsOf(id).join('+')} · ${m.desc} · ${Object.entries(m.cost).map(([k,n])=>n+' '+(ITEM_NAMES[k]?.toLowerCase()??k)).join(' + ')}${slotsOf(id).some(s=>bodyMods[s]&&baseId(bodyMods[s])===id)?' · EQUIPPED':''}</small></div>`).join('');
}
function forgeSlots(){return uniqueSlots(bodyMods)}
const bodyLabel=()=>uniqueSlots(bodyMods).map(s=>modName(bodyMods[s])).join(' + ');
function benchKey(code){
 if(!worldMode&&Math.hypot(forge.x-player.pos.x,forge.z-player.pos.z)<3.5){const slot=forgeSlots()[Number(code.slice(-1))-1];if(!slot)return false;abilityNote(chargeMod(bodyMods,slot,crystal)&&(forgeModel?.flash(),true)?modName(bodyMods[slot])+' · INFUSED':isCharged(bodyMods[slot])?'ALREADY CHARGED':'NEED '+CHARGE_COST+' CRYSTAL');$('body-mods').textContent=bodyLabel();return true}
 if(worldMode||Math.hypot(bench.x-player.pos.x,bench.z-player.pos.z)>=3.5)return false;
 const id=Object.keys(MODS)[Number(code.slice(-1))-1];if(!id)return false;
 const replaced=slotsOf(id).map(s=>bodyMods[s]).find(v=>v&&baseId(v)!==id);
 if(craftMod(satchel,bodyMods,id)&&(benchModel?.flash(),true))abilityNote(MODS[id].name+' EQUIPPED'+(replaced&&replaced!==id?' · '+modName(replaced)+' SCRAPPED':''));else abilityNote('MISSING MATERIALS');
 $('body-mods').textContent=bodyLabel()||'BARE';
 return true;
}
function rampHeight(x,z){
 let best=null;
 for(const r of ramps){const lx=x-r.x,lz=z-r.z;if(Math.abs(lx)<=r.w/2&&Math.abs(lz)<=r.length/2){const t=(lz+r.length/2)/r.length,h=t*r.rise;if(!best||h>best.height)best={height:h,downhill:-1,slope:r.rise/r.length}}}
 return best;
}
const body=block(0,0,0,1,1,1,playerMat);scene.remove(body);body.position.set(0,1.3,0);body.scale.set(.65,1.3,.4);avatar.add(body);
const head=new THREE.Mesh(new THREE.SphereGeometry(.34,12,10),mat(0x91a6ad));head.position.y=2.28;avatar.add(head);
for(const x of [-.23,.23]){const leg=new THREE.Mesh(new THREE.BoxGeometry(.24,.85,.27),mat(0x455b6b));leg.position.set(x,.45,0);avatar.add(leg)}
// Crafting slice 4: Servo Exo-Frame. Hidden until equipped; pistons and gauntlets pump with stride.
const exo=new THREE.Group();exo.visible=false;avatar.add(exo);
const exoSteel=new THREE.MeshStandardMaterial({color:0x3d4a50,roughness:.45,metalness:.6,emissive:0x5a1fc0,emissiveIntensity:0});
const exoRod=new THREE.MeshStandardMaterial({color:0xc9d2d6,roughness:.3,metalness:.8});
const exoParts=[];
for(const s of [-1,1]){
 const plate=new THREE.Mesh(new THREE.BoxGeometry(.3,.95,.34),exoSteel);plate.position.set(s*.23,.45,0);
 const piston=new THREE.Mesh(new THREE.CylinderGeometry(.04,.04,1,8),exoRod);piston.position.set(s*.4,.5,-.22);
 const gauntlet=new THREE.Mesh(new THREE.BoxGeometry(.2,.85,.26),exoSteel);gauntlet.position.set(s*.46,1.2,0);
 exo.add(plate,piston,gauntlet);exoParts.push({piston,gauntlet});
}
let exoPhase=0,exoLast=0;
// Match mode: server equipment drives the visuals and cling; speed/jump come from the server movement stats.
function activeBodyMods(){return matchMode?world?.match?.state?.me.equipment||{}:!worldMode?bodyMods:{}}
function tickGear(t,dt){
 const mods=activeBodyMods(),vals=Object.values(mods).filter(Boolean),charged=matchMode?world?.match?.state?.me.bodyCharged||[]:vals.filter(v=>v.endsWith('+')).map(baseId);
 const has=id=>vals.some(v=>baseId(v)===id);
 gear.update(t,dt,{jet:has('jetPack'),jetCharged:charged.includes('jetPack'),boots:has('gravBoots'),bootsCharged:charged.includes('gravBoots')},!player.grounded);
}
function tickExo(t){
 const dt=exoLast?Math.min(.1,t-exoLast):0;exoLast=t;
 const mods=activeBodyMods(),on=Object.values(mods).filter(Boolean).some(v=>baseId(v)==='servoExo');exo.visible=on;if(!on)return;
 const charged=matchMode?(world?.match?.state?.me.bodyCharged||[]).includes('servoExo')||Object.values(mods).includes('servoExo+'):Object.values(mods).includes('servoExo+');exoSteel.emissiveIntensity=charged?.6:0;
 const speed=Math.hypot(player.vel.x,player.vel.z);exoPhase+=dt*(3+speed*1.2);
 const swing=Math.sin(exoPhase)*Math.min(1,speed/9);
 for(const p of exoParts){p.piston.scale.y=1+swing*.25;p.gauntlet.rotation.x=-swing*.35}
}
if(!worldMode)block(0,.07,-20,3,.14,3,accentMat);
const defaults={distance:3,height:2.3,angle:23,fov:68,shoulder:0.8,sensitivity:1,walk:9,sprint:15,accel:12,jump:10,slideBoost:1.85,slideFriction:2.4,airControl:6,wallSlideSpeed:2.5,wallRebound:14.5,wallLift:1.15,leanShift:3.5,wallBuffer:0.3,jumpBuffer:0.2,airDrag:.12,groundDrag:20,fallGravity:1.9,lean:12,rampBoost:19,padPower:20,cannonForce:24,cannonUp:0,cannonVertical:0.55,cannonCooldown:1.1,cameraTurnLag:0.035,cameraFollowLag:0.085,cameraRadius:0.26,speedFov:7,turnBank:1.2,motionBob:0.028,landingKick:0.12,visualFX:1};
const cfg={...defaults};
if(templateMode){cfg.fov=75;cfg.leanShift=.35}
const player={airJumpsUsed:0,jetUsed:0,pos:new THREE.Vector3(0,0,12),vel:new THREE.Vector3(),yaw:Math.PI,pitch:0,grounded:true,slide:0,wallNormal:new THREE.Vector3(),wallContact:false,wallTimer:0,reboundCooldown:0,wallCharged:0,wallJumpReady:true,lastJumpPress:-10,wallJumpQueued:false,wallGrace:0,wallGraceNormal:new THREE.Vector3(),jumpQueue:0,leanAngle:0,lastWallIndex:-1,wallExitTime:0,wallLock:0,airSpeedCap:0,leanOffset:0,cannonTimer:0,padFlash:0,abilityCooldown:0,abilityImpulseTime:0,abilityMessageTime:0,clingLeft:0,clingUsed:0};
let playing=false,locked=false,keys={},last=performance.now(),frames=0,frameTime=0,firstPerson=templateMode;
let selectedClassId=DEFAULT_CLASS_ID;
try{const saved=localStorage.getItem('otw-selected-class');if(CLASS_DEFS[saved])selectedClassId=saved}catch{}
const classCards=Array.from(document.querySelectorAll('[data-class]'));
function selectClass(id){
 if(!CLASS_DEFS[id])return;
 selectedClassId=id;
 try{localStorage.setItem('otw-selected-class',id)}catch{}
 classCards.forEach(el=>{const active=el.dataset.class===id;el.classList.toggle('selected',active);el.setAttribute('aria-pressed',String(active))});
 const cl=getClass(id);
 playerMat.color.set(cl.color);
 $('selected-class-name').textContent=cl.name;
 $('selected-class-role').textContent=cl.title;
 $('selected-class-ability').textContent=cl.abilityName;
 $('selected-class-description').textContent=cl.description;
 $('selected-class-passive').textContent=cl.passive;
 $('selected-class-ability-description').textContent=cl.abilityDescription;
 $('class-name').textContent=cl.name;
 $('ability-name').textContent=cl.abilityName.toUpperCase();
 document.documentElement.style.setProperty('--class-accent',cl.color);
 player.abilityCooldown=0;player.abilityImpulseTime=0;
 updateAbilityHUD();
}
classCards.forEach(el=>el.addEventListener('click',()=>selectClass(el.dataset.class)));
function updateAbilityHUD(){
 const cl=getClass(matchMode?(player.classId||'basic'):selectedClassId),out=$('ability-status');
 if(player.abilityCooldown>.05)out.textContent=player.abilityCooldown.toFixed(1)+'S COOLDOWN';
 else if(cl.id==='acrobat'&&player.grounded)out.textContent='JUMP FIRST';
 else out.textContent='READY · PRESS F';
}
function abilityNote(message){
 const el=$('ability-note');el.textContent=message;el.hidden=false;player.abilityMessageTime=1.6;
}
function openClassSelection(){
 if(!playing)return;
 playing=false;keys={};$('menu').hidden=false;$('hud').hidden=true;$('settings').hidden=true;
 if(document.pointerLockElement===canvas)document.exitPointerLock();
}
$('change-class').addEventListener('click',openClassSelection);
selectClass(selectedClassId);
function resize(){renderer.setSize(innerWidth,innerHeight,false);retro.resize(innerWidth,innerHeight);camera.aspect=innerWidth/innerHeight;camera.fov=cfg.fov;camera.updateProjectionMatrix()}addEventListener('resize',resize);resize();
let env=null,lightPool=null;
// Software rasterisers (no GPU) get a lighter lamp pool without shadow maps.
const softwareGPU=(()=>{try{const gl=renderer.getContext(),ext=gl.getExtension('WEBGL_debug_renderer_info');return /swiftshader|llvmpipe|software|basic render/i.test(ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):'')}catch{return false}})();
addEventListener('keydown',e=>{if(e.code==='KeyR'&&!e.repeat&&playing&&matchMode)viewmodel?.reload()});
addEventListener('keydown',e=>{if(e.code==='F8'&&env){e.preventDefault();const list=env.weathers;env.setWeather(list[(list.indexOf(env.weather)+1)%list.length])}});
const shakeQ=new THREE.Quaternion(),shakeE=new THREE.Euler();
addEventListener('floorfall:damage',e=>{camRig.shake=Math.min(1,camRig.shake+.35+Math.min(.4,(e.detail?.damage||0)/60));retro.pulse(.6+Math.min(.4,(e.detail?.damage||0)/50),0xb4140c)});
addEventListener('floorfall:hit',e=>{camRig.shake=Math.min(1,camRig.shake+(e.detail?.lethal?.25:.08));impacts?.hitConfirm(!!e.detail?.lethal)});
function clamp(v,a,b){return Math.max(a,Math.min(b,v))}
const forward=new THREE.Vector3(),right=new THREE.Vector3(),desired=new THREE.Vector3(),camGoal=new THREE.Vector3();
let houseCameraBlend=0;
const camRig={
 yaw:player.yaw,pitch:player.pitch,pivot:new THREE.Vector3(),
 pos:new THREE.Vector3(),initialized:false,collision:false,collisionDist:0,
 bank:0,landDip:0,recoil:0,shake:0,bobTime:0,fov:cfg.fov,
 rejectedMouse:0,lastMouseX:0,lastMouseY:0,lastStep:0,showDebug:false
};
const axisX=new THREE.Vector3(1,0,0),axisY=new THREE.Vector3(0,1,0),axisZ=new THREE.Vector3(0,0,1);
const yawQ=new THREE.Quaternion(),pitchQ=new THREE.Quaternion(),rollQ=new THREE.Quaternion();
const cameraFrom=new THREE.Vector3(),cameraSafe=new THREE.Vector3(),cameraProjected=new THREE.Vector3();
const motionVignette=$('motion-vignette'),motionFlash=$('motion-flash'),speedFill=$('speed-fill'),cameraDebug=$('camera-debug');
function easing(dt,seconds){return 1-Math.exp(-Math.max(0,dt)/Math.max(.003,seconds))}
function smoothAngle(from,to,blend){return from+Math.atan2(Math.sin(to-from),Math.cos(to-from))*blend}
function segmentBoxFraction(a,b,o,r){
 // 3D slab intersection against an expanded obstruction box (camera has a radius).
 let entry=0,exit=1;
 for(const axis of ['x','y','z']){
  const half=axis==='x'?o.w/2:axis==='y'?(o.h-(o.yMin??0))/2:o.d/2;
  const center=axis==='x'?o.x:axis==='y'?((o.yMin??0)+o.h)/2:o.z;
  const lower=center-half-r,upper=center+half+r;
  const delta=b[axis]-a[axis];
  if(Math.abs(delta)<1e-7){if(a[axis]<lower||a[axis]>upper)return null;continue}
  let t0=(lower-a[axis])/delta,t1=(upper-a[axis])/delta;
  if(t0>t1){const tmp=t0;t0=t1;t1=tmp}
  entry=Math.max(entry,t0);exit=Math.min(exit,t1);
  if(entry>exit)return null;
 }
 return entry;
}
function constrainCamera(anchor,goal,out){
 const distance=anchor.distanceTo(goal),radius=cfg.cameraRadius;
 if(distance<1e-5){out.copy(anchor);return false}
 let limit=1;
 // Broad-phase camera occlusion: skip buildings nowhere near the camera arm.
 // Previously we solved three 3D slabs for EVERY collidable city wall, twice
 // per frame; this is a frequent exterior frame-time hitch source.
 const loX=Math.min(anchor.x,goal.x)-radius,hiX=Math.max(anchor.x,goal.x)+radius;
 const loY=Math.min(anchor.y,goal.y)-radius,hiY=Math.max(anchor.y,goal.y)+radius;
 const loZ=Math.min(anchor.z,goal.z)-radius,hiZ=Math.max(anchor.z,goal.z)+radius;
 for(const o of obstacles){
  if(o.x+o.w/2<loX||o.x-o.w/2>hiX||o.z+o.d/2<loZ||o.z-o.d/2>hiZ||
    o.h<loY||(o.yMin??0)>hiY)continue;
  const t=segmentBoxFraction(anchor,goal,o,radius);
  if(t!==null)limit=Math.min(limit,t);
 }
 // Prevent the spring arm and leaning camera from passing through the floor.
 const floorY=world?world.groundAt(anchor.x,anchor.z):0;
 if(goal.y<floorY+radius+.06&&anchor.y>floorY+radius+.06){
  limit=Math.min(limit,(anchor.y-floorY-radius-.06)/(anchor.y-goal.y));
 }
 if(world)limit=Math.min(limit,world.cameraPlaneFraction(anchor,goal,radius));
 // The terrain ramps are sloped surfaces, not full axis-aligned solid blocks.
 for(let i=1;i<=20;i++){
  const t=i/20;if(t>=limit)break;
  const x=THREE.MathUtils.lerp(anchor.x,goal.x,t);
  const z=THREE.MathUtils.lerp(anchor.z,goal.z,t);
  const surface=rampHeight(x,z);
  if(surface&&THREE.MathUtils.lerp(anchor.y,goal.y,t)<surface.height+radius){
   limit=Math.min(limit,(i-1)/20);break;
  }
 }
 const safeT=Math.max(0,limit-.035/distance);
 out.copy(anchor).lerp(goal,safeT);
 return limit<.999;
}
function contact(x,z,y,r=.36){
 for(const o of obstacles){
  if(y>=o.h-.05||y+2.05<=(o.yMin??0))continue;
  const dx=x-o.x,dz=z-o.z,px=o.w/2+r-Math.abs(dx),pz=o.d/2+r-Math.abs(dz);
  if(px>0&&pz>0)return px<pz?new THREE.Vector3(Math.sign(dx)||1,0,0):new THREE.Vector3(0,0,Math.sign(dz)||1);
 }
 if(worldMode&&world){
  const radius=world.map.activeRadius*world.map.tileMeters-4,dist=Math.hypot(x,z);
  if(dist>radius)return new THREE.Vector3(-x/dist,0,-z/dist);
  return null;
 }
 if(x>47)return new THREE.Vector3(-1,0,0);
 if(x< -47)return new THREE.Vector3(1,0,0);
 if(z>47)return new THREE.Vector3(0,0,-1);
 if(z< -47)return new THREE.Vector3(0,0,1);
 return null;
}
function nearbyWall(range=cfg.wallBuffer){
 const p=player.pos;for(const o of obstacles){if(p.y>=o.h-.05||p.y+2.05<=(o.yMin??0))continue;const dx=p.x-o.x,dz=p.z-o.z,px=o.w/2+.36+range-Math.abs(dx),pz=o.d/2+.36+range-Math.abs(dz);if(px>0&&pz>0)return px<pz?new THREE.Vector3(Math.sign(dx)||1,0,0):new THREE.Vector3(0,0,Math.sign(dz)||1)}return null;
}
function currentMovement(){
 if(matchMode)return movementModifiers('match',world?.match?.movement);
 if(worldMode)return movementModifiers('world');
 const body=bodyStats(bodyMods),reserve=crystalMultiplier(crystal);
 return movementModifiers('sandbox',{}, {speed:reserve*(basicBody?BASIC_BODY_SPEED:1)*body.speed,jump:reserve*body.jump,sprint:body.sprint,cling:body.cling,jetBursts:body.jetBursts,airJumps:body.airJumps});
}
function jumpPressed(){
 const now=performance.now()/1000,second=now-player.lastJumpPress<.34;player.lastJumpPress=now;
 if(player.grounded){player.vel.y=cfg.jump*currentMovement().jump;player.grounded=false;player.wallJumpReady=true;player.airSpeedCap=Math.max(cfg.walk,Math.hypot(player.vel.x,player.vel.z));return}
 const atWall=player.wallTimer>.08||player.wallGrace>0||player.wallContact;
 if(!atWall&&airMove()) return;
 if(player.wallJumpReady){player.jumpQueue=cfg.jumpBuffer;if(second||player.wallTimer>.08||player.wallGrace>0)player.wallJumpQueued=true}
}
// Crafting slice 5: Grav Boots air jumps first, then Jet Pack bursts. Both refill on landing.
function airMove(){
 const m=currentMovement();
 if(player.airJumpsUsed<m.airJumps){player.airJumpsUsed++;player.vel.y=cfg.jump*m.jump;gear.airJump(player.pos);abilityNote('GRAV JUMP '+(m.airJumps-player.airJumpsUsed)+' LEFT');return true}
 if(player.jetUsed<m.jetBursts){player.jetUsed++;player.vel.y=Math.max(player.vel.y,0)+cfg.jump*.9;const f=new THREE.Vector3(-Math.sin(player.yaw),0,-Math.cos(player.yaw));player.vel.addScaledVector(f,4);gear.jetBurst();abilityNote('JET BURST '+(m.jetBursts-player.jetUsed)+' LEFT');return true}
 return false;
}
function fireCannon(){viewmodel?.fire();impacts?.fire();
 if(!playing||!locked||player.cannonTimer>0)return;
 player.cannonTimer=cfg.cannonCooldown;
 // Recoil opposes the camera aim. Pitch near vertical produces near-pure vertical recoil.
 const pitch=camRig.pitch;
 const horizontal=Math.cos(pitch)*cfg.cannonForce;
 const vertical=-Math.sin(pitch)*cfg.cannonForce*cfg.cannonVertical;
 player.vel.x+=Math.sin(camRig.yaw)*horizontal;
 player.vel.z+=Math.cos(camRig.yaw)*horizontal;
 player.vel.y+=vertical+cfg.cannonUp;
 player.grounded=false;
 player.airSpeedCap=Math.max(player.airSpeedCap,Math.hypot(player.vel.x,player.vel.z));
 player.padFlash=.22;camRig.recoil=Math.min(.16,camRig.recoil+.08);
}
canvas.addEventListener('mousedown',e=>{if(e.button===0&&playing&&document.pointerLockElement===canvas&&!recon.open){if(matchMode){world?.match?.fire();viewmodel?.fire();impacts?.fire();camRig.recoil=Math.min(.16,camRig.recoil+.06);camRig.shake=Math.min(1,camRig.shake+.18)}else if(!recon.tag())fireCannon()}});

function buildClassPad(){
 if(!player.grounded){abilityNote('CRAFTER · LAND TO DEPLOY');return false}
 const x=player.pos.x+forward.x*3,z=player.pos.z+forward.z*3;
 if(contact(x,z,player.pos.y)){abilityNote('CRAFTER · PATH BLOCKED');return false}
 let floorY=0;
 for(const o of obstacles){if(Math.abs(x-o.x)<=o.w/2&&Math.abs(z-o.z)<=o.d/2)floorY=Math.max(floorY,o.h)}
 const slope=rampHeight(x,z);if(slope)floorY=Math.max(floorY,slope.height);
 if(Math.abs(floorY-player.pos.y)>1.1){abilityNote('CRAFTER · NEED NEARBY SURFACE');return false}
 const mesh=new THREE.Mesh(new THREE.CylinderGeometry(1.5,1.5,.22,24),
  new THREE.MeshStandardMaterial({color:0x75d8b9,emissive:0x238c69,emissiveIntensity:.75,roughness:.48}));
 mesh.position.set(x,floorY+.12,z);scene.add(mesh);
 pads.push({x,z,y:floorY,power:19,cooldown:0,mesh,portable:true,life:14,radius:1.5});
 abilityNote('FIELD PAD DEPLOYED · 14S');return true;
}
function useClassAbility(){
 if(!playing||!locked||!$('settings').hidden||player.abilityCooldown>.01)return;
 const cl=getClass(matchMode?(player.classId||'basic'):selectedClassId);
 const dir=desired.lengthSq()>.01?desired.clone().normalize():forward.clone().normalize();
 if(cl.id==='acrobat'&&player.grounded){abilityNote('AIR DASH · JUMP FIRST');return}
 if(cl.id==='crafter'&&!buildClassPad())return;
 if(cl.id==='basic'){
  player.vel.addScaledVector(dir,7);
  if(!player.grounded)player.vel.y=Math.max(player.vel.y,2);
  abilityNote('MOMENTUM STEP');
 }else if(cl.id==='fighter'){
  player.vel.addScaledVector(forward,19);
  player.abilityImpulseTime=.42;
  player.vel.y=Math.max(player.vel.y,1.7);
  abilityNote('BREACH RUSH');
 }else if(cl.id==='acrobat'){
  player.vel.addScaledVector(dir,16);
  player.vel.y=Math.max(player.vel.y,3.4);
  player.airSpeedCap=Math.max(player.airSpeedCap,Math.hypot(player.vel.x,player.vel.z));
  abilityNote('AIR DASH');
 }
 player.abilityCooldown=cl.cooldown;player.padFlash=Math.max(player.padFlash,.16);
 camRig.recoil=Math.min(.16,camRig.recoil+.025);updateAbilityHUD();
}
function start(){if(matchMode&&(!world?.match?.joined||!world.match.connected)){world?.match?.openLobby();return}if(worldMode&&!world){const status=$('world-load-status');if(status)status.textContent='GENERATING NEARBY CHUNKS…';return}recon.setOpen(false);playing=true;$('menu').hidden=true;$('hud').hidden=false;updateAbilityHUD();if(autoVisualQA&&worldMode)visualQA.open();else canvas.requestPointerLock()}
$('start').onclick=start;
canvas.onclick=()=>{if(visualQA.active||world?.dialog?.open||(matchMode&&world?.match&&!world.match.connected))return;if(playing&&!$('settings').hidden)return;if(playing)canvas.requestPointerLock()};
document.addEventListener('pointerlockchange',()=>{locked=document.pointerLockElement===canvas;if(locked&&matchMode&&world?.match&&!world.match.connected){document.exitPointerLock();return}if(!locked)keys={};$('lockhint').hidden=locked||!playing});
document.addEventListener('mousemove',e=>{if(!locked)return;const dx=e.movementX,dy=e.movementY;
 if(!Number.isFinite(dx)||!Number.isFinite(dy))return;
 // Some pointer-lock/browser transitions inject enormous deltas that look like camera flips.
 if(Math.abs(dx)>400||Math.abs(dy)>400){camRig.rejectedMouse++;return}
 if(world?.match?.mouseMove(e))return;
 camRig.lastMouseX=dx;camRig.lastMouseY=dy;
 player.yaw=THREE.MathUtils.euclideanModulo(player.yaw-dx*.0024*cfg.sensitivity+Math.PI,Math.PI*2)-Math.PI;player.pitch=clamp(player.pitch-dy*.0021*cfg.sensitivity,-Math.PI/2,Math.PI/2)});
document.addEventListener('keydown',e=>{if(e.target.matches('input,textarea,select'))return;if(matchMode&&world?.dialog.open&&e.target.matches('button')&&['Space','Enter'].includes(e.code))return;
 if(matchMode&&world?.match){if(world.match.key(e)){if(world.dialog.open||!world.match.alive)keys={};e.preventDefault();return}if(['KeyN','KeyT','KeyH','KeyV','KeyC','KeyB','KeyG','KeyM','KeyF'].includes(e.code)){e.preventDefault();return}}
 if(templateMode&&world){
  if(world.dialog.open){keys={};return}
  if(e.code==='KeyE'&&!e.repeat&&world.interact()){keys={};e.preventDefault();return}
  if(e.code==='KeyR'&&!e.repeat&&world.respawn()){keys={};camRig.initialized=false;camRig.yaw=player.yaw;camRig.pitch=player.pitch;return}
 }
 if(worldMode&&playing&&e.code==='F9'&&!e.repeat){
  e.preventDefault();const on=retro.setEnabled(!retro.enabled);
  world?.setRetroArt(on);
  const label=$('retro-status');if(label)label.textContent=on?
    (templateMode?'PS2-INSPIRED 540P · SOFT FILTERING':'RETRO 288P · DITHER · 22 COLORS / CHANNEL'):'ORIGINAL HI-RES RENDER';
  return;
 }
 if(worldMode&&!templateMode&&playing&&e.code==='F8'&&!e.repeat){
  e.preventDefault();visualQA.toggle();return;
 }
 if(worldMode&&visualQA.active){
  if(e.code==='Escape'){visualQA.close();e.preventDefault();return}
  if(['Digit1','Digit2','Digit3','Digit4','Digit5','Digit6','Digit7'].includes(e.code)){
   visualQA.setShot(['street','front','living','kitchen','upstairs','cellar','roof'][Number(e.code.slice(-1))-1]);
   e.preventDefault();return
  }
  if(e.code==='KeyP'){visualQA.save();e.preventDefault();return}
  if(e.code==='F6'&&!e.repeat){world?.toggleCollisionDebug();return}
  e.preventDefault();return;
 }
if(worldMode&&world&&playing&&e.code==='KeyH'&&!e.repeat){
  if(world.visitReferenceHouse()){
   camRig.initialized=false;camRig.yaw=player.yaw;camRig.pitch=player.pitch;
  }
  e.preventDefault();return;
 }
 if(worldMode&&playing&&e.code==='F6'&&!e.repeat){
  e.preventDefault();world?.toggleCollisionDebug();return
 }
 if(worldMode&&playing&&e.code==='KeyN'&&!e.repeat){navigateToWorld(rollWorldSeed());return}if(playing&&recon.key(e)){e.preventDefault();return}if(recon.open)return;if(worldMode&&playing&&e.code==='KeyT'&&!e.repeat){cycleWorldInspection();return}if(e.code==='KeyB'&&!e.repeat&&playing){openClassSelection();return}if(playing&&e.code==='KeyK'&&!e.repeat&&!worldMode){hurt(999,'SELF-DESTRUCT');return}if(playing&&/^Digit[1-9]$/.test(e.code)&&!e.repeat&&benchKey(e.code))return;if(!worldMode&&e.code==='KeyX'&&!e.repeat&&playing){abilityNote(useSyringe(crystal)?'HEAT SYRINGE · BOOST':'NOT ENOUGH CRYSTAL');return}if(e.code==='KeyF'&&!e.repeat){useClassAbility();return}if(e.code==='KeyC'&&playing){toggleSettings();return}if(e.code==='F3'&&!e.repeat){camRig.showDebug=!camRig.showDebug;if(cameraDebug)cameraDebug.hidden=!camRig.showDebug;return}if(e.code==='KeyV'&&!e.repeat&&playing){firstPerson=!firstPerson;$('view').textContent=firstPerson?'FIRST PERSON':'THIRD PERSON';return}keys[e.code]=true;if(['Space','ArrowUp','ArrowDown'].includes(e.code))e.preventDefault();if(e.code==='Space'&&!e.repeat)jumpPressed();if((e.code==='ControlLeft'||e.code==='ControlRight')&&!e.repeat&&player.grounded&&Math.hypot(player.vel.x,player.vel.z)>11){player.vel.x*=cfg.slideBoost;player.vel.z*=cfg.slideBoost}});
document.addEventListener('keyup',e=>{keys[e.code]=false;world?.match?.keyUp(e)});
addEventListener('blur',()=>{keys={};world?.match?.cancelInput()});
document.addEventListener('visibilitychange',()=>{if(document.hidden){keys={};world?.match?.cancelInput()}});
function toggleSettings(){const panel=$('settings');panel.hidden=!panel.hidden;if(!panel.hidden)document.exitPointerLock();else canvas.requestPointerLock()}
$('toggle').onclick=toggleSettings;$('close').onclick=toggleSettings;
for(const key of Object.keys(cfg)){const el=$('s-'+key),out=$('v-'+key);el.value=cfg[key];out.textContent=cfg[key];el.addEventListener('input',()=>{cfg[key]=Number(el.value);out.textContent=cfg[key];resize();report()})}
function report(){$('report').value=JSON.stringify({build:'PLAYTEST 15 — SELECTABLE CLASSES',view:firstPerson?'first-person':'third-person',...cfg},null,2)}
report();$('copy').onclick=async()=>{try{await navigator.clipboard.writeText($('report').value);$('copy').textContent='COPIED'}catch{$('report').select();$('copy').textContent='SELECTED — CTRL+C'}setTimeout(()=>$('copy').textContent='COPY SETTINGS',1500)};
$('reset').onclick=()=>{Object.assign(cfg,defaults);for(const key of Object.keys(cfg)){$('s-'+key).value=cfg[key];$('v-'+key).textContent=cfg[key]}resize();report()};
function update(dt){
 if(matchMode&&world?.match&&(!playing||world.dialog.open||!world.match.alive||!world.match.connected)){player.sprinting=false;world.update(dt);return}
 if(!playing||recon.open)return;
 if(templateMode&&world?.dialog.open)return;
 if(visualQA.active){world?.update(dt);return}
 if(world){
  world.update(dt);
  sun.position.set(player.pos.x-34,player.pos.y+61,player.pos.z+26);
  sun.target.position.set(player.pos.x,player.pos.y+2,player.pos.z);
  sun.target.updateMatrixWorld();
 }
 forward.set(-Math.sin(player.yaw),0,-Math.cos(player.yaw));right.set(-forward.z,0,forward.x);
 const z=(keys.KeyW?1:0)-(keys.KeyS?1:0),x=(keys.KeyD?1:0)-(keys.KeyA?1:0);
 desired.copy(forward).multiplyScalar(z).addScaledVector(right,x);if(desired.lengthSq()>1)desired.normalize();
 const moving=desired.lengthSq()>.01;
 const sprint=keys.ShiftLeft||keys.ShiftRight;
 player.sprinting=!!(sprint&&moving);
 const horizontalSpeed=Math.hypot(player.vel.x,player.vel.z);
 const surface=world?world.surfaceAt(player.pos.x,player.pos.z,player.pos.y):rampHeight(player.pos.x,player.pos.z);
 const crouching=!!(keys.ControlLeft||keys.ControlRight);
 const sliding=crouching&&player.grounded&&horizontalSpeed>11;
 player.slide=sliding?1:0;
 // Crouch settles toward speed 3, not walking speed 9.
 if(!worldMode){tickCrystal(crystal,dt);tickCrafting(performance.now()/1000)}tickExo(performance.now()/1000);tickGear(performance.now()/1000,dt);
 const movement=currentMovement();
 const targetSpeed=movement.speed*(world?.isWater(player.pos.x,player.pos.z)&&player.grounded?(crouching?3:4):player.grounded?(crouching?3:(sprint?cfg.sprint*movement.sprint:cfg.walk)):Math.min(cfg.walk,player.airSpeedCap||cfg.walk));
 if(sliding){
  if(surface){player.vel.z-=cfg.rampBoost*surface.slope*dt;player.slide=1}
  const decay=Math.exp(-cfg.slideFriction*dt);
  player.vel.x*=decay;player.vel.z*=decay;
  if(moving){player.vel.x+=desired.x*cfg.accel*.32*dt;player.vel.z+=desired.z*cfg.accel*.32*dt}
 }else{
  const cl=getClass(matchMode?(player.classId||'basic'):selectedClassId);
  const moveAccel=player.grounded?(player.abilityImpulseTime>0?cfg.accel*.075:cfg.accel):cfg.airControl*cl.airControlMultiplier;
  const blend=1-Math.exp(-moveAccel*dt);
  // Accelerate toward input; do not forcibly erase momentum when switching sprint/walk.
  if(moving){const along=player.vel.x*desired.x+player.vel.z*desired.z;const target=Math.max(targetSpeed,along>targetSpeed?along*Math.exp(-(player.grounded?cfg.groundDrag*.23:cfg.airDrag)*dt):targetSpeed);player.vel.x=THREE.MathUtils.lerp(player.vel.x,desired.x*target,blend);player.vel.z=THREE.MathUtils.lerp(player.vel.z,desired.z*target,blend);
  }else{const drag=Math.exp(-(player.grounded?cfg.groundDrag:cfg.airDrag)*dt);player.vel.x*=drag;player.vel.z*=drag}
 }
 player.wallContact=false;
 player.cannonTimer=Math.max(0,player.cannonTimer-dt);player.padFlash=Math.max(0,player.padFlash-dt);
 player.abilityCooldown=Math.max(0,player.abilityCooldown-dt);
 player.abilityImpulseTime=Math.max(0,player.abilityImpulseTime-dt);
 player.abilityMessageTime=Math.max(0,player.abilityMessageTime-dt);
 if(player.abilityMessageTime===0)$('ability-note').hidden=true;
 player.reboundCooldown=Math.max(0,player.reboundCooldown-dt);player.wallLock=Math.max(0,player.wallLock-dt);
 if(world){
  // Swept capsule-vs-wall motion: prevents sprint/boost/dash tunneling through
  // thin interior partitions. Axis sweeps preserve wall sliding and momentum.
  const sweep=sweepHorizontal(player.pos,{x:player.vel.x*dt,z:player.vel.z*dt},obstacles);
  player.pos.x=sweep.x;player.pos.z=sweep.z;
  if(sweep.hitX){player.wallContact=true;player.wallNormal.set(sweep.normalX,0,0);player.vel.x=0}
  if(sweep.hitZ){player.wallContact=true;player.wallNormal.set(0,0,sweep.normalZ);player.vel.z=0}
  const radius=world.map.activeRadius*world.map.tileMeters-4,dist=Math.hypot(player.pos.x,player.pos.z);
  if(dist>radius){
   const nx=player.pos.x/dist,nz=player.pos.z/dist;
   player.pos.x=nx*radius;player.pos.z=nz*radius;
   const outward=player.vel.x*nx+player.vel.z*nz;
   if(outward>0){player.vel.x-=outward*nx;player.vel.z-=outward*nz}
  }
 }else{
  const nx=player.pos.x+player.vel.x*dt,nz=player.pos.z+player.vel.z*dt;
  const cx=contact(nx,player.pos.z,player.pos.y);
  if(!cx)player.pos.x=nx;else{player.wallContact=true;player.wallNormal.copy(cx);player.vel.x=0}
  const cz=contact(player.pos.x,nz,player.pos.y);
  if(!cz)player.pos.z=nz;else{player.wallContact=true;player.wallNormal.copy(cz);player.vel.z=0}
 }
 if(!player.grounded){
  for(const n of [new THREE.Vector3(1,0,0),new THREE.Vector3(-1,0,0),new THREE.Vector3(0,0,1),new THREE.Vector3(0,0,-1)]){
   const c=contact(player.pos.x+n.x*.12,player.pos.z+n.z*.12,player.pos.y);
   if(c){player.wallContact=true;player.wallNormal.copy(c);break}
  }
 }
 const near=nearbyWall();
 if(near&&!player.grounded){player.wallGrace=.18;player.wallGraceNormal.copy(near)}else player.wallGrace=Math.max(0,player.wallGrace-dt);
 player.jumpQueue=Math.max(0,player.jumpQueue-dt);
 if(player.jumpQueue>0&&player.wallGrace>0&&player.reboundCooldown===0){player.wallContact=true;player.wallNormal.copy(player.wallGraceNormal);player.wallJumpQueued=true}
 let wallClinging=false;
 if(player.wallContact&&!player.grounded){
  player.wallTimer+=dt;
  // Grip Claws: hold the wall without sliding while the cling budget lasts (charged = unlimited).
  wallClinging=applyWallCling(player,movement.cling,dt);
  if(keys.Space&&player.vel.y<0)player.vel.y=Math.max(player.vel.y,-cfg.wallSlideSpeed);
  if(player.wallJumpQueued&&player.reboundCooldown===0){
   const n=player.wallNormal;
   // Repeated jumps require a different wall, or leaving the previous wall's reach first.
   const wallId=obstacles.findIndex(o=>player.pos.y<o.h-.05&&player.pos.y+2.05>(o.yMin??0)&&Math.abs(player.pos.x-o.x)<o.w/2+.36+cfg.wallBuffer&&Math.abs(player.pos.z-o.z)<o.d/2+.36+cfg.wallBuffer);
   const differentWall=wallId>=0&&wallId!==player.lastWallIndex;
   const sameWallAllowed=player.wallJumpReady&&player.wallLock===0;
   if(!differentWall&&!sameWallAllowed){player.wallJumpQueued=false;player.jumpQueue=0;}else{
   player.lastWallIndex=wallId;player.wallLock=.42;
   player.wallCharged=.10;camRig.recoil=Math.min(.16,camRig.recoil+.04);player.wallJumpReady=false;player.reboundCooldown=.35;player.jumpQueue=0;player.wallGrace=0;
   player.vel.x=n.x*cfg.wallRebound+player.vel.x*.5;
   player.vel.z=n.z*cfg.wallRebound+player.vel.z*.5;
   player.vel.y=Math.max(player.vel.y,cfg.jump*movement.jump*cfg.wallLift*getClass(matchMode?(player.classId||'basic'):selectedClassId).wallLiftMultiplier);
   player.pos.x+=n.x*.22;player.pos.z+=n.z*.22;player.airSpeedCap=Math.max(player.airSpeedCap,cfg.wallRebound);
   }
  }
 }else{player.wallTimer=0;if(player.grounded){player.wallJumpReady=true;player.lastWallIndex=-1;player.wallLock=0;player.clingUsed=0;player.clingLeft=movement.cling;player.airJumpsUsed=0;player.jetUsed=0}}
 // Re-arm only after escaping the previous wall's interaction radius.
 if(!near&&player.wallGrace===0&&player.wallLock===0)player.wallJumpReady=true;
 player.wallJumpQueued=false;
 if(player.wallCharged>0){player.wallCharged=Math.max(0,player.wallCharged-dt);player.vel.x*=Math.exp(-4*dt);player.vel.z*=Math.exp(-4*dt)}
 const wasGrounded=player.grounded,landingVelocity=player.vel.y;
 const oldY=player.pos.y;
 const rampSurface=world?world.surfaceAt(player.pos.x,player.pos.z,oldY):rampHeight(player.pos.x,player.pos.z);
 if(!wallClinging||player.vel.y>0)player.vel.y-=(player.vel.y<0?24*cfg.fallGravity:24)*dt;player.vel.y=Math.max(player.vel.y,-55);player.pos.y+=player.vel.y*dt;
 if(world&&player.vel.y>0){
  const ceiling=world.ceilingAt(oldY,player.pos.y,player.pos.x,player.pos.z);
  if(ceiling!==null){player.pos.y=ceiling;player.vel.y=0;player.grounded=false}
 }
 if(player.vel.y<=0)for(const o of obstacles){
  if(oldY>=o.h-.05&&player.pos.y<=o.h&&Math.abs(player.pos.x-o.x)<o.w/2+.2&&Math.abs(player.pos.z-o.z)<o.d/2+.2){
   player.pos.y=o.h;player.vel.y=0;player.grounded=true;break;
  }
 }
 if(rampSurface&&player.vel.y<=0&&player.pos.y<=rampSurface.height+.3&&oldY>=rampSurface.height-.65){player.pos.y=rampSurface.height;player.vel.y=0;player.grounded=true}
 const lowestGround=world?world.groundAt(player.pos.x,player.pos.z):0;
 if(player.pos.y<=lowestGround){player.pos.y=lowestGround;player.vel.y=0;player.grounded=true}
 if(player.pos.y>lowestGround&&player.vel.y!==0)player.grounded=false;
 for(let i=pads.length-1;i>=0;i--){
  const pad=pads[i];
  if(pad.portable){
   pad.life-=dt;
   if(pad.life<=0){scene.remove(pad.mesh);pad.mesh.geometry.dispose();pad.mesh.material.dispose();pads.splice(i,1);continue}
   pad.mesh.material.emissiveIntensity=.45+.25*Math.sin(performance.now()*.01);
  }
  pad.cooldown=Math.max(0,pad.cooldown-dt);
  const footY=pad.y||0;
  if(pad.cooldown===0&&Math.hypot(player.pos.x-pad.x,player.pos.z-pad.z)<(pad.radius||2.15)&&Math.abs(player.pos.y-footY)<.6){
   player.vel.y=pad.power*(cfg.padPower/20);
   player.grounded=false;player.airSpeedCap=Math.max(player.airSpeedCap,Math.hypot(player.vel.x,player.vel.z));
   pad.cooldown=.9;player.padFlash=.3;camRig.recoil=Math.min(.16,camRig.recoil+.05);
  }
 }
 if(!wasGrounded&&player.grounded&&landingVelocity< -5){camRig.landDip=Math.min(cfg.landingKick*1.9,cfg.landingKick*Math.abs(landingVelocity)/14);if(landingVelocity< -14)camRig.shake=Math.min(1,camRig.shake+Math.min(.5,(-landingVelocity-14)/30))}
 avatar.position.copy(player.pos);avatar.rotation.y=player.yaw;avatar.visible=!firstPerson;
 const leanTarget=((keys.KeyQ?1:0)-(keys.KeyE?1:0))*cfg.lean*Math.PI/180;
 player.leanAngle=THREE.MathUtils.lerp(player.leanAngle,leanTarget,1-Math.exp(-12*dt));
 player.leanOffset=THREE.MathUtils.lerp(player.leanOffset,-Math.sign(leanTarget)*cfg.leanShift,1-Math.exp(-12*dt));
 avatar.scale.y=crouching?.65:1;
 // Separate camera yaw/pitch from raw pointer target; shortest-arc yaw prevents seam jumps.
 camRig.yaw=smoothAngle(camRig.yaw,player.yaw,easing(dt,cfg.cameraTurnLag));
 camRig.pitch=THREE.MathUtils.lerp(camRig.pitch,player.pitch,easing(dt,cfg.cameraTurnLag));
 const rigForwardX=-Math.sin(camRig.yaw),rigForwardZ=-Math.cos(camRig.yaw);
 const rigRightX=-rigForwardZ,rigRightZ=rigForwardX;
 const speed=Math.hypot(player.vel.x,player.vel.z);
 const speed01=clamp((speed-cfg.walk)/Math.max(10,cfg.sprint*2-cfg.walk),0,1);
 camRig.bobTime+=dt*Math.min(speed*.65,20);
 const bob=(player.grounded&&!sliding?Math.sin(camRig.bobTime*2)*cfg.motionBob*Math.min(speed/cfg.sprint,1):0)*cfg.visualFX;
 camRig.landDip=THREE.MathUtils.lerp(camRig.landDip,0,easing(dt,.16));
 camRig.recoil=THREE.MathUtils.lerp(camRig.recoil,0,easing(dt,.18));
 camRig.shake=Math.max(0,camRig.shake-dt*2.6);
 // Tight-house framing is a continuous WORLD-ONLY camera correction.
 // The approved Playtest 14 distance, shoulder and height sliders stay intact.
 houseCameraBlend=THREE.MathUtils.lerp(houseCameraBlend,
  world?.inReferenceHouse()?1:0,easing(dt,.23));
 const followHeight=firstPerson?(templateMode?1.72:2.1):cfg.height-houseCameraBlend*.30;
 const crouchHeight=crouching?(firstPerson?.5:.35):0;
 const targetHeight=player.pos.y+followHeight-crouchHeight+bob-camRig.landDip*cfg.visualFX;
 cameraFrom.set(player.pos.x,targetHeight,player.pos.z);
 if(!camRig.initialized)camRig.pivot.copy(cameraFrom);
 else camRig.pivot.lerp(cameraFrom,easing(dt,firstPerson?.018:cfg.cameraFollowLag*.55));
 const a=cfg.angle*Math.PI/180;
 const shoulder=firstPerson?player.leanOffset:cfg.shoulder-houseCameraBlend*.30+player.leanOffset;
 camGoal.copy(camRig.pivot).add(new THREE.Vector3(
  rigRightX*shoulder-(firstPerson?0:rigForwardX*(cfg.distance-houseCameraBlend*.70)*Math.cos(a)),
  firstPerson?0:(cfg.distance-houseCameraBlend*.70)*Math.sin(a),
  rigRightZ*shoulder-(firstPerson?0:rigForwardZ*(cfg.distance-houseCameraBlend*.70)*Math.cos(a))
 ));
 // Separate collision target and recovery; double-project to keep the camera outside geometry.
 camRig.collision=constrainCamera(cameraFrom,camGoal,cameraSafe);
 camRig.collisionDist=camGoal.distanceTo(cameraSafe);
 if(!camRig.initialized){camRig.pos.copy(cameraSafe);camRig.initialized=true}
 else{
  const retract=camRig.pos.distanceToSquared(cameraFrom)>cameraSafe.distanceToSquared(cameraFrom);
  const tau=camRig.collision&&retract?Math.min(.025,cfg.cameraFollowLag):firstPerson?.035:cfg.cameraFollowLag;
  camRig.pos.lerp(cameraSafe,easing(dt,tau));
 }
 constrainCamera(cameraFrom,camRig.pos,cameraProjected);
 camRig.pos.copy(cameraProjected);
 camera.position.copy(camRig.pos);
 // Quaternion composition avoids Euler's gimbal singularity at +/-90 degree pitch.
 const sideways=(player.vel.x*rigRightX+player.vel.z*rigRightZ)/Math.max(10,cfg.sprint);
 const desiredBank=clamp(sideways,-1,1)*cfg.turnBank*Math.PI/180*cfg.visualFX;
 camRig.bank=THREE.MathUtils.lerp(camRig.bank,desiredBank,easing(dt,.17));
 yawQ.setFromAxisAngle(axisY,camRig.yaw);
 pitchQ.setFromAxisAngle(axisX,camRig.pitch);
 rollQ.setFromAxisAngle(axisZ,player.leanAngle+camRig.bank);
 camera.quaternion.copy(yawQ).multiply(pitchQ).multiply(rollQ);
 // Trauma-style shake (squared falloff) plus a small upward kick from recoil.
 if(camRig.shake>0||camRig.recoil>.001){const tr=camRig.shake*camRig.shake*cfg.visualFX,tt=performance.now()*.001;
  shakeE.set(-camRig.recoil*.22*cfg.visualFX+Math.sin(tt*47)*tr*.035,Math.sin(tt*39+1.3)*tr*.035,Math.sin(tt*53+2.1)*tr*.05);
  camera.quaternion.multiply(shakeQ.setFromEuler(shakeE))}
 // Controlled, speed-proportional optical feedback. None of this changes gameplay velocity.
 const fovTarget=cfg.fov+cfg.speedFov*speed01*cfg.visualFX;
 camRig.fov=THREE.MathUtils.lerp(camRig.fov,fovTarget,easing(dt, fovTarget>camRig.fov?.14:.26));
 if(Math.abs(camera.fov-camRig.fov)>.015){camera.fov=camRig.fov;camera.updateProjectionMatrix()}
 if(motionVignette)motionVignette.style.opacity=String(clamp(speed01*.46*cfg.visualFX,0,.7));
 if(motionFlash)motionFlash.style.opacity=String(clamp((camRig.recoil+camRig.landDip*.7+player.padFlash*.3)*cfg.visualFX,0,.45));
 if(speedFill)speedFill.style.width=Math.round(clamp(speed/45,0,1)*100)+'%';
 if(camRig.showDebug&&cameraDebug){
  cameraDebug.textContent='CAMERA DEBUG [F3]\n'
   +'yaw '+(camRig.yaw*180/Math.PI).toFixed(1)+'°  pitch '+(camRig.pitch*180/Math.PI).toFixed(1)+'°\n'
   +'mouse '+camRig.lastMouseX+' / '+camRig.lastMouseY+'  rejected '+camRig.rejectedMouse+'\n'
   +'collision '+(camRig.collision?'YES':'NO')+'  retract '+camRig.collisionDist.toFixed(2)+'m\n'
   +'speed '+speed.toFixed(1)+'  fov '+camRig.fov.toFixed(1)+'°';
 }
 recon.tick();
 updateAbilityHUD();
 $('speed').textContent=Math.round(Math.hypot(player.vel.x,player.vel.z));if(!worldMode)$('crystal').textContent=Math.round(crystal.level)+(crystal.heat>0?' ⚡':'');$('view').textContent=firstPerson?'FIRST PERSON':'THIRD PERSON';
 $('state').textContent=player.wallCharged>0?'WALL REBOUND':player.wallContact&&!player.grounded?(keys.Space?'WALL SLIDE':'WALL CONTACT'):player.grounded?(sliding?'SLIDING':crouching?'CROUCHING':sprint&&moving?'SPRINTING':moving?'RUNNING':'IDLE'):'AIRBORNE';
}
let worldInspectionIndex=0;
function inspectWorldSite(id){
 if(!world)return;
 const site=id===world.layout.referenceHouseId?
 world.visitReferenceHouse()&&world.layout.sites.find(x=>x.referenceHouse):world.visitSite(id);
 if(!site)return;
 camRig.initialized=false;camRig.yaw=player.yaw;camRig.pitch=player.pitch;
 $('world-jump-target').value=site.id;
 if($('world-district'))$('world-district').textContent=world.district;
 if($('world-interior'))$('world-interior').textContent='INSPECTING · '+site.type.replace(/_/g,' ').toUpperCase();
}
function cycleWorldInspection(){
 const options=[...$('world-jump-target').options].filter(x=>x.value);
 if(!options.length)return;
 const next=options[worldInspectionIndex%options.length];worldInspectionIndex++;
 inspectWorldSite(next.value);
}
$('world-jump').addEventListener('click',()=>inspectWorldSite($('world-jump-target').value));
const recon=createReconTool({THREE,scene,camera,player,obstacles,pads,ramps,$,canvas,worldMode});
const visualQA=createHouseVisualQA({
 THREE,renderer,scene,camera,sun,player,canvas,getWorld:()=>world,$,
 renderFrame:(scene,camera)=>retro.draw(scene,camera),
 onExit:()=>{camRig.initialized=false;$('lockhint').hidden=false}
});
$('world-seed').value=worldMode?worldSeed:rollWorldSeed();
$('world-launch').addEventListener('click',()=>navigateToWorld($('world-seed').value));
$('world-random').addEventListener('click',()=>{$('world-seed').value=rollWorldSeed()});
$('world-seed').addEventListener('keydown',e=>{if(e.code==='Enter')navigateToWorld($('world-seed').value)});
$('world-reroll').addEventListener('click',()=>navigateToWorld(rollWorldSeed()));
$('world-house-launch').addEventListener('click',()=>{
 location.href='index.html?world=1&house=1&visual=1&seed='+encodeURIComponent($('world-seed').value.trim()||worldSeed);
});
$('world-house').addEventListener('click',()=>{
 if(world?.visitReferenceHouse()){
  camRig.initialized=false;camRig.yaw=player.yaw;camRig.pitch=player.pitch;
 }
});
$('world-colliders').addEventListener('click',()=>{if(world)world.toggleCollisionDebug()});
if(worldMode){
 const description=$('menu').querySelector('p');
 if(description)description.textContent='NEW WORLD EVERY RUN. Scout the outer neighborhoods, move inward through industry and high-rises, and reach the Capitol. Structures stream near you; the distant skyline fades into fog.';
 $('world-load-status').hidden=false;
 $('world-launch').textContent='REGENERATE WITH THIS SEED ↻';
}
if(worldMode){
 const startButton=$('start'),status=$('world-load-status');
 startButton.disabled=true;startButton.textContent='GENERATING WORLD…';
 if(status)status.textContent='BUILDING RING DISTRICTS AND SPAWN AREA…';
 (templateMode?createTemplateWorld:createWorldScene)({THREE,scene,camera,player,obstacles,seed:worldSeed,matchMode}).then(async w=>{
  world=w;recon.setWorld(w);
  const inspector=$('world-jump-target');inspector.textContent='';
  const overview=templateMode?w.layout.sites:[
   ...w.layout.sites.filter(site=>site.referenceHouse),
   ...w.layout.critical,
   ...['neighborhood_block','residential_compound','detached_house','rowhouse','small_warehouse','apartment_tower','office_tower','small_park','civic_plaza'].map(type=>w.layout.sites.find(s=>s.type===type)).filter(Boolean)
  ];
  for(const site of overview){
   const opt=document.createElement('option');
   opt.value=site.id;
   opt.textContent=templateMode?site.name+' · '+site.building.floors+' FLOORS':site.referenceHouse?'★ REFERENCE HOUSE · 2 FLOORS + CELLAR':
    (site.essential?'★ ':'')+site.type.replace(/_/g,' ').toUpperCase()+' · '+site.tilesX+'×'+site.tilesZ+' TILES';
   inspector.append(opt);
  }

  if(houseMode)w.visitReferenceHouse();
  camRig.yaw=player.yaw;camRig.pitch=player.pitch;camRig.initialized=false;
  if(houseMode&&w.layout.referenceHouseId){
   const home=w.layout.buildings.find(b=>b.referenceHouse);
   const site=w.layout.sites.find(x=>x.referenceHouse);
   if(site)$('world-jump-target').value=site.id;
  }
  const panel=$('world-panel');if(panel)panel.hidden=false;
  if($('world-seed-value'))$('world-seed-value').textContent=w.seed;
  if($('world-district'))$('world-district').textContent=w.district;
  if($('world-total'))$('world-total').textContent=w.plan.counters.buildings+' BUILDINGS · '+w.plan.counters.multiBlock+' LARGE SITES · '+w.plan.counters.park+' PARK PARCELS';
  if($('world-interior'))$('world-interior').textContent='STREETS / PUBLIC SPACE';
  if(status)status.textContent='READY · SPAWN DISTRICT GENERATED. NEIGHBORING CHUNKS STREAM AS YOU MOVE.';
  startButton.textContent=houseMode?'ENTER RESIDENTIAL HOUSE LAB':'ENTER PROCEDURAL WORLD';startButton.disabled=false;
  w.update(0);
  if(templateMode){
   document.title='Floorfall · Building exploration';
   $('world-panel').querySelector('.world-panel-tag').textContent=districtMode?'FLOORFALL · ABANDONED CIVIC DISTRICT':'FLOORFALL · BUILDING YARD';
   $('world-total').textContent=w.manifest.buildings.length+(districtMode?' BUILDINGS · 9 BLOCKS · 24m STREETS':' BUILDING TEMPLATES · REAL GAME MOVEMENT');
   $('world-chunks').textContent='ALL '+w.manifest.buildings.length+' BUILDINGS LOADED';
   if(status)status.textContent=districtMode?'READY · DISTRICT '+w.manifest.seed:'READY · BUILDING TEMPLATE YARD';
   $('retro-status').textContent=retro.profile==='hifi'?'HIGH FIDELITY · BLOOM + GLARE · F9 RAW':'PS2-INSPIRED 540P · SOFT FILTERING · F9 NATIVE';
   startButton.textContent='ENTER BUILDING EXPLORATION';
   for(const id of ['world-house','world-house-launch','house-qa-open','world-colliders'])$(id).hidden=true;
   $('menu').querySelector('p').textContent='Explore the Blender building templates with the game’s running, sprinting, jumping, sliding, wall rebounds and class abilities. E opens loot; R returns to a linked chamber.';
   document.addEventListener('template-teleport',()=>{keys={};camRig.initialized=false;camRig.yaw=player.yaw;camRig.pitch=player.pitch});
   if(matchMode){$('top').querySelector('strong').textContent='FLOORFALL';$('top').querySelector('small').textContent='RESOURCE MATCH';$('class-select').hidden=true;w.setMatch(await createFloorfallClient({THREE,scene,camera,player,world:w}));document.title='Floorfall · Resource wars';startButton.textContent='ENTER FLOORFALL MATCH';$('menu').querySelector('.muted').textContent='WASD move · Shift sprint · Space jump · E interact · I satchel · O objectives / stations · R reload · X heat syringe · J drop · Left click fire';}
   window.buildingPlaytest={ready:true,impacts,viewmodel,get lightPool(){return lightPool},get match(){return w.match},scene,camera,renderer,retro,player,get scanMeshes(){return w.getScanMeshes()},manifest:w.manifest,features:w.features,inventory:w.inventory,get checkpoint(){return w.checkpoint},get cameraDebug(){return {rejectedMouse:camRig.rejectedMouse,collision:camRig.collision}},get playing(){return playing},get movement(){return currentMovement()},get exoVisible(){return exo.visible}};
  }
 }).catch(error=>{
  console.error('World initialization failed:',error);
  if(status)status.textContent='WORLD ERROR: '+error.message;
  const note=$('load-error');if(note){note.hidden=false;note.textContent='WORLD GENERATION ERROR: '+error.message}
  startButton.textContent='WORLD GENERATION FAILED';startButton.disabled=true;
 });
}
if(!worldMode)window.movementPlaytest={ready:true,player,scene,camera,renderer,crystal,bodyMods,get movement(){return currentMovement()},get playing(){return playing}};
let perfHitches=0,perfLongest=0;
function loop(t){
 const elapsed=Math.max(0,(t-last)/1000),dt=Math.min(elapsed,.04);
 last=t;update(dt);impacts?.update(dt);viewmodel?.update(dt,{yaw:player.yaw,pitch:player.pitch,speed:Math.hypot(player.vel.x,player.vel.z),sprinting:player.sprinting,grounded:player.grounded,bob:camRig.bobTime*2,landDip:camRig.landDip,visible:playing&&firstPerson&&(!matchMode||!!world?.match?.alive)});if(worldMode&&world){env??=createEnvironmentCycle({THREE,scene,renderer,camera,sun,hemi:scene.children.find(o=>o.isHemisphereLight),retro});env.update(dt);if(retro.setSun){sunWorld.copy(sun.position).sub(sun.target.position).normalize();const day=sunWorld.y>.05?Math.min(1,sun.intensity/1.6):0;sunWorld.multiplyScalar(400).add(camera.position);retro.setSun(camera,sunWorld,day,sun.color)}world.dressing?.setWetness(env.wetness);world.dressing?.update(dt,camera);if(world.dressing?.lamps&&new URLSearchParams(location.search).get('lamps')!=='0'){lightPool??=createLightPool({THREE,scene,camera,lamps:world.dressing.lamps,size:softwareGPU?3:hifiLook?6:4,shadowed:hifiLook&&!softwareGPU?2:0});lightPool.update(dt)}}visualQA.frame();retro.draw(scene,camera);
 frames++;frameTime+=elapsed; // Real elapsed time, not the physics 40ms cap.
 if(playing&&worldMode&&!visualQA.active&&elapsed>.055){perfHitches++;perfLongest=Math.max(perfLongest,elapsed)}
 if(frameTime>=.75){
  const measuredFPS=Math.round(frames/Math.max(.001,frameTime));
  $('fps').textContent=measuredFPS;
  const perf=$('world-perf');
  if(perf&&worldMode)perf.textContent=measuredFPS+' FPS · '+perfHitches+
   ' HITCHES >55ms · WORST '+Math.round(perfLongest*1000)+'ms · '+
   (retro.stats.calls+retro.stats.postprocessCalls)+' DRAWS'+(env?' · '+String(Math.floor(env.hour)).padStart(2,'0')+':'+String(Math.floor(env.hour%1*60)).padStart(2,'0')+' '+env.weather.toUpperCase():'');
  frames=0;frameTime=0;perfHitches=0;perfLongest=0;
 }
 requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
