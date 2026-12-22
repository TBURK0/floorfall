import {createEntryVisuals} from './match-entries.js';
import {GLTFLoader} from './vendor/loaders/GLTFLoader.js';
import {loadDistrictScene} from './district-scene.js';
import {platformAt,rampSurfaceAt} from './building-interiors.js';
import {ceilingHit,cameraSurfaceFraction,cameraRampFraction} from './world-physics.js';
import {createCityDressing} from './city-dressing.js';
import {applyGrit,applyPhoto,guessGrit} from './grit-textures.js';
import {createFeatures,takeLoot,featureInReach} from './template-loot.js';

// Adapter: the template yard uses the real game movement/camera, not a second controller.
export async function createTemplateWorld({THREE,scene,camera,player,obstacles,seed,matchMode=false}){
 const district=new URLSearchParams(location.search).get('district')==='1',room=(new URLSearchParams(location.search).get('room')||'FALL01').toUpperCase();
 let response=await fetch(district?`/api/floorfall/${encodeURIComponent(room)}/manifest?world=district`:'/api/floorfall/yard-manifest').catch(()=>null);
 if(!district&&!response?.ok)response=await fetch('./assets/floorfall-buildings/manifest.json');if(!response.ok)throw Error('Building manifest unavailable');
 const manifest=await response.json();
 const gltf=district?await loadDistrictScene(THREE,manifest):await new GLTFLoader().loadAsync('./assets/floorfall-buildings/buildings.glb');
 gltf.scene.traverse(o=>{if(o.isMesh){o.castShadow=![].concat(o.material).some(m=>m.transparent);o.receiveShadow=true;for(const m of [].concat(o.material)){if(m.map){m.map.magFilter=THREE.LinearFilter;m.map.minFilter=THREE.LinearMipmapLinearFilter;m.map.anisotropy=4;m.map.needsUpdate=true}
  if(m.isMeshStandardMaterial&&new URLSearchParams(location.search).get('grit')!=='0'){const g=guessGrit(m,o.name);if(g)applyGrit(THREE,m,g,{scale:g==='corrugated'?3:g==='brick'?3:4,detail:m.map?.3:.75,bump:m.map?0:.8,rough:m.map?.5:1})}}}});
 scene.add(gltf.scene);scene.background=new THREE.Color('#788891');scene.fog=new THREE.Fog('#788891',120,420);
 scene.add(new THREE.AmbientLight('#b9c8d1',.65));
 const bounds=manifest.bounds,warehouse=manifest.buildings.find(b=>b.templateId==='small_warehouse');
 const shape=new THREE.Shape();shape.moveTo(bounds.minX,-bounds.minZ);shape.lineTo(bounds.maxX,-bounds.minZ);shape.lineTo(bounds.maxX,-bounds.maxZ);shape.lineTo(bounds.minX,-bounds.maxZ);shape.closePath();
 const wx0=warehouse.x-warehouse.width/2,wx1=warehouse.x+warehouse.width/2,wz0=warehouse.z-warehouse.depth/2,wz1=warehouse.z+warehouse.depth/2;
 const hole=new THREE.Path();hole.moveTo(wx0,-wz0);hole.lineTo(wx0,-wz1);hole.lineTo(wx1,-wz1);hole.lineTo(wx1,-wz0);hole.closePath();shape.holes.push(hole);
 const ground=new THREE.Mesh(new THREE.ShapeGeometry(shape),applyPhoto(THREE,new THREE.MeshStandardMaterial({roughness:.95}),'worn_asphalt',{scale:5,tint:'#9a9ea2'}));ground.rotation.x=-Math.PI/2;ground.position.y=-.14;ground.receiveShadow=true;scene.add(ground);
 const entryVisuals=matchMode?createEntryVisuals({THREE,scene,obstacles}):null;
 const isWalkingGuard=c=>c.walkingGuard;
 obstacles.push(...manifest.colliders.filter(c=>!isWalkingGuard(c)).map(c=>({...c,h:c.yMax})));
 // Replace walking-only infinite guards with jumpable, slope-following handrails.
 for(const r of manifest.navigation.ramps)for(const sign of [-1,1])for(let i=0;i<16;i++){
  const t=(i+.5)/16,y=r.y0+(r.y1-r.y0)*t;
  obstacles.push({x:r.x+sign*(r.width/2+.1),z:r.z0+(r.z1-r.z0)*t,w:.12,d:Math.abs(r.z1-r.z0)/16+.01,yMin:y,h:y+1,yMax:y+1});
 }
 const dressing=new URLSearchParams(location.search).get('dressing')==='0'?null:createCityDressing({THREE,scene,manifest,obstacles,seed:district?manifest.seed||room:seed});
 for(const x of [bounds.minX,bounds.maxX])obstacles.push({x,z:(bounds.minZ+bounds.maxZ)/2,w:.2,d:bounds.maxZ-bounds.minZ,yMin:-10,h:100,yMax:100});
 for(const z of [bounds.minZ,bounds.maxZ])obstacles.push({x:(bounds.minX+bounds.maxX)/2,z,w:bounds.maxX-bounds.minX,d:.2,yMin:-10,h:100,yMax:100});
 // Horizontal collision and ceiling collision share the exact exported floor supports.
 const floors=[...manifest.navigation.platforms],ceilings=[];
 for(const b of manifest.buildings){
  const holes=manifest.navigation.holes.filter(p=>Math.abs(p.x-b.x)<b.width/2&&Math.abs(p.z-b.z)<b.depth/2);
  let regions=[{x:b.x,z:b.z,w:b.width,d:b.depth,y:0}];
  for(const cut of holes){
   const out=[];
   for(const p of regions){
    const x0=p.x-p.w/2,x1=p.x+p.w/2,z0=p.z-p.d/2,z1=p.z+p.d/2,a=cut.x-cut.w/2,c=cut.x+cut.w/2,d=cut.z-cut.d/2,e=cut.z+cut.d/2;
    for(const [l,r,f,k]of [[x0,a,z0,z1],[c,x1,z0,z1],[a,c,z0,d],[a,c,e,z1]])if(r>l&&k>f)out.push({x:(l+r)/2,z:(f+k)/2,w:r-l,d:k-f,y:0});
   }
   regions=out;
  }
  floors.push(...regions);
  if(b.templateId!=='small_warehouse')ceilings.push({x:b.x,z:b.z,w:b.width,d:b.depth,y:b.height+.24,thickness:.24});
 }
 const slopes=manifest.navigation.ramps.map(r=>({...r,minZ:Math.min(r.z0,r.z1),maxZ:Math.max(r.z0,r.z1)}));
 // The warehouse has a pitched roof, with no invisible flat ceiling below its ridge.
 slopes.push(...manifest.navigation.roofs);
 const surfaces=[...floors,...ceilings];
 // Fixed-size light pool. Distance weights are continuous, avoiding hard visibility swaps.
 const lights=Array.from({length:8},()=>{const l=new THREE.PointLight();l.intensity=0;scene.add(l);return l});
 const features=createFeatures(manifest.slots,district?manifest.seed:seed),inventory={},lids=new Map(),featureGroups=new Map(),solidFeatures=new Set();let checkpoint=null,opened=null,match=null;
 const panel=document.getElementById('world-panel');
 panel.insertAdjacentHTML('beforeend','<div id="yard-buildings"></div><p id="yard-hint" role="status">E · loot / chamber · R · checkpoint</p><p id="yard-inventory">Inventory empty</p><small>Session loot - R tests a linked chamber. Reload resets progress.</small>');
 document.body.insertAdjacentHTML('beforeend','<dialog id="yard-loot"><h2>Supply crate</h2><p id="yard-items"></p><button id="yard-take">Take all</button><button id="yard-close">Close</button></dialog>');
 const dialog=document.getElementById('yard-loot'),hint=document.getElementById('yard-hint');
 function addSolid(f,x,z,w,d,h){if(matchMode)return;const c={slotId:f.id,x:f.position[0]+x,z:f.position[2]+z,w,d,yMin:f.position[1],h:f.position[1]+h,yMax:f.position[1]+h};obstacles.push(c)}
 function part(group,x,y,z,w,h,d,color,emissive=false){const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),new THREE.MeshStandardMaterial({color,roughness:.8,emissive:emissive?color:0,emissiveIntensity:emissive?.6:0}));m.position.set(x,y,z);m.castShadow=true;m.receiveShadow=true;group.add(m);return m}
 for(const f of features.filter(f=>matchMode||f.active)){
  const group=new THREE.Group();group.position.set(...f.position);scene.add(group);featureGroups.set(f.id,group);
  if(f.kind==='loot'){
   part(group,0,.4,0,1,.8,.8,'#5d817c');addSolid(f,0,0,1,.8,.9);
   const lid=new THREE.Group();lid.position.set(0,.82,-.4);group.add(lid);part(lid,0,0,.4,1.08,.12,.88,'#bcaa6a');lids.set(f.id,lid);
  }else if(f.kind==='respawn'){
   part(group,0,.07,0,1.9,.14,1.9,'#547679');part(group,0,1.25,-.85,1.8,2.4,.15,'#547679');addSolid(f,0,-.85,1.8,.15,2.5);
   for(const x of [-.85,.85]){part(group,x,1.25,0,.15,2.4,1.8,'#547679');addSolid(f,x,0,.15,1.8,2.5);part(group,x*.85,1.3,.86,.06,2,.06,'#80ffe5',true)}
   part(group,0,2.45,0,1.9,.15,1.9,'#9ce5d0');
  }else{part(group,0,.65,0,1,1.3,.7,'#554b71');part(group,0,1.45,0,.8,.3,.6,'#a3b8e5');addSolid(f,0,0,1,.7,1.6)}
 }
 function updateInventory(){document.getElementById('yard-inventory').textContent='Inventory: '+(Object.entries(inventory).map(([id,n])=>id+' × '+n).join(', ')||'empty')}
 document.getElementById('yard-close').onclick=()=>dialog.close();
 document.getElementById('yard-take').onclick=()=>{if(opened&&takeLoot(opened,inventory)){lids.get(opened.id).rotation.x=-1.1;updateInventory();document.getElementById('yard-items').textContent='Empty';document.getElementById('yard-take').disabled=true}};
 function nearbyFeature(){return featureInReach(camera.position,camera.getWorldDirection(new THREE.Vector3()),features,obstacles)}
 function interact(){
  if(matchMode)return match?.interact()||false;
  const f=nearbyFeature();if(!f)return false;
  if(f.kind==='loot'){opened=f;document.exitPointerLock();document.getElementById('yard-items').textContent=f.taken?'Empty':f.items.map(i=>i.name+' × '+i.count).join(' · ');document.getElementById('yard-take').disabled=f.taken;dialog.showModal()}
  else if(f.kind==='respawn'){checkpoint=[f.approach[0],f.approach[1],f.approach[2]];hint.textContent='Chamber linked · R returns here'}
  else if(!f.taken){inventory.battery=(inventory.battery||0)+1;f.taken=true;updateInventory()}
  return true;
 }
 function resetAt(pos){player.pos.set(...pos);player.vel.set(0,0,0);player.grounded=true;player.yaw=0;player.pitch=0}
 const sites=manifest.buildings.map(b=>({id:b.templateId,type:b.templateId,name:b.name,x:b.x,z:b.z,tilesX:1,tilesZ:1,building:b}));
 function visitSite(id){if(matchMode&&match)return null;const s=sites.find(s=>s.id===id);if(!s)return null;resetAt([s.building.spawn[0],s.building.spawn[1]-1.7,s.building.spawn[2]]);document.dispatchEvent(new Event('template-teleport'));return s}
 for(const s of sites){const button=document.createElement('button');button.textContent=s.name;button.onclick=()=>visitSite(s.id);document.getElementById('yard-buildings').append(button)}
 visitSite(sites[0].id);
 const basement=manifest.slots.find(s=>s.id==='warehouse-basement').position[1];
 function groundAt(x,z){return x>wx0+.15&&x<wx1-.15&&z>wz0+.15&&z<wz1-.15?basement:0}
 function surfaceAt(x,z,y){
  let highest=null;
  for(const p of surfaces){const h=platformAt(p,x,z);if(h!==null&&h<=y+.48&&(!highest||h>highest.height))highest={height:h,slope:0}}
  for(const r of slopes){const h=rampSurfaceAt(r,x,z);if(h!==null&&h<=y+.62&&(!highest||h>highest.height))highest={height:h,slope:r.axis==='x'?0:(r.y1-r.y0)/(r.z1-r.z0)}}
  return highest;
 }
 let lastTime=performance.now();
 function update(){
  const nearest=manifest.fixtures.map(f=>({f,d:Math.hypot(f.position[0]-camera.position.x,f.position[1]-camera.position.y,f.position[2]-camera.position.z)})).sort((a,b)=>a.d-b.d).slice(0,8),edge=nearest.at(-1)?.d||1;
  nearest.forEach(({f,d},i)=>{const l=lights[i];l.position.set(...f.position);l.color.set(f.color);l.distance=f.distance;l.decay=2;l.intensity=f.intensity*THREE.MathUtils.clamp((edge-d)/Math.max(2,edge*.25),0,1)});
  if(matchMode){match?.update();return}
  const f=nearbyFeature();if(performance.now()-lastTime>200){hint.textContent=f?'E · '+(f.kind==='loot'?(f.taken?'Empty crate':'Open loot crate'):f.kind==='respawn'?'Link respawn chamber':'Salvage equipment'):'E · interact · R · linked chamber';lastTime=performance.now()}
 }
 const map={activeRadius:26,tileMeters:16};
 return {dressing,manifest,features,inventory,get dialog(){return match?.dialog||dialog},interact,update,map,seed:district?manifest.seed:seed,groundAt,surfaceAt,
  get match(){return match},setMatch(client){match=client},hasFeature:id=>featureGroups.has(id),
  showMatchSnapshot(state){
   entryVisuals?.render(state.entries);
   const active=new Set(state.stations.map(s=>s.id));
   for(const id of ['workshop-machine-control','data_center-control','capitol_beacon-control'])active.add(id);
   for(const f of features){const group=featureGroups.get(f.id);if(group)group.visible=(f.kind==='loot'||active.has(f.id))&&!(matchMode&&f.id==='capitol_beacon-control');const crate=state.crates.find(c=>c.id===f.id);if(crate&&lids.has(f.id))lids.get(f.id).rotation.x=Object.values(crate.items).some(n=>n>0)?0:-1.1}
   for(const f of features.filter(f=>f.kind==='loot'||(f.kind==='respawn'&&active.has(f.id))))if(!solidFeatures.has(f.id)){
    solidFeatures.add(f.id);const [x,y,z]=f.position;
    const parts=f.kind==='loot'?[[0,0,1,.8,.9]]:[[0,-.85,1.8,.15,2.5],[-.85,0,.15,1.8,2.5],[.85,0,.15,1.8,2.5]];
    for(const [dx,dz,w,d,h]of parts)obstacles.push({slotId:f.id,x:x+dx,z:z+dz,w,d,yMin:y,yMax:y+h,h:y+h});
   }
  },
  layout:{sites,critical:sites,buildings:manifest.buildings,tiles:[],referenceHouseId:null},plan:{counters:{buildings:manifest.buildings.length,multiBlock:6,park:0}},
  isWater:()=>false,ceilingAt:(a,b,x,z)=>ceilingHit(a,b,x,z,obstacles,surfaces,slopes,rampSurfaceAt),
  cameraPlaneFraction:(a,b,r)=>Math.min(cameraSurfaceFraction(a,b,surfaces,r),cameraRampFraction(a,b,slopes,rampSurfaceAt,r)),
  inReferenceHouse:()=>false,referenceView:()=>null,visitReferenceHouse:()=>false,visitSite,
  getScanMeshes:()=>[...gltf.scene.children,...(entryVisuals?.blockers||[])],identifyHit:hit=>({id:'yard-'+hit.object.id,name:'Template structure',type:'STRUCTURE',position:hit.point}),toggleCollisionDebug:()=>false,setRetroArt:()=>{},
  respawn(){if(matchMode)return false;if(!checkpoint)return false;resetAt(checkpoint);return true},get checkpoint(){return checkpoint},
  get district(){return district?'ABANDONED CIVIC DISTRICT':'BUILDING TEMPLATE YARD'},get stats(){return {loadedNear:manifest.buildings.length,loadedFar:0,loadedSolid:obstacles.length,queued:0,activeInteriors:manifest.buildings.length}}
 };
}
