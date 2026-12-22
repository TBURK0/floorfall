import {generateMap,seededRandom} from './map-generator.js';
import {buildWorldBlueprint} from './world-blueprint.js';
import {createInteriorPlan,platformAt,rampSurfaceAt} from './building-interiors.js';
import {ceilingHit,cameraSurfaceFraction,cameraRampFraction} from './world-physics.js';
import {createFacadeParts} from './building-architecture.js';
import {applyWorldTextures} from './world-textures.js';
import {applyHouseSurfaceQuality} from './house-surfaces.js';
import {createHouseFloorDetail} from './house-floor-detail.js';
import {referenceGableTriangles} from './residential-reference.js';
import {createModularHouseKit,referenceModularSlots} from './house-modular-kit.js';

// PLAYTEST 18 — larger lots, roads, river, parks and streamable enterable shells.
// Logical city metadata stays deterministic; graphics and collisions are allocated
// only near the player. Interiors promote/demote dynamically as you approach.
export async function createWorldScene({THREE,scene,camera,player,obstacles,seed='world-001'}){
 const response=await fetch('./map-schema.json');
 if(!response.ok)throw Error('World schema request failed ('+response.status+')');
 const schema=await response.json();
 const map=generateMap(schema,seed),plan=buildWorldBlueprint(map,seed);
 // Small source-verified CC0 GLBs: visually replace some procedural furniture
 // only after successful load. Never make physics or world startup depend on them.
 let furnitureLibrary=null;
 if(new URLSearchParams(location.search).get('models')!=='0'){
  try{
   const {createCC0FurnitureLibrary}=await import('./cc0-models.js');
   furnitureLibrary=createCC0FurnitureLibrary(THREE);
  }catch(e){console.warn('[OTW] Optional furniture library unavailable; procedural fallback active.',e)}
 }
 // Experimental kit is opt-in in the playable city. Physics and room layout
 // are identical for both variants: add &kit=1 to inspect modular art.
 const modularKit=new URLSearchParams(location.search).get('kit')==='1'?
  createModularHouseKit(THREE):null;
 const layout=plan.layout,CELL=map.tileMeters,CHUNK=plan.chunkCells,MID=(map.diameter-1)/2;
 const worldRoot=new THREE.Group();worldRoot.name='OTW CITY • BLOCKS AND INTERIORS';scene.add(worldRoot);
 const boxGeo=new THREE.BoxGeometry(1,1,1);
 const materials={
  concrete:new THREE.MeshStandardMaterial({color:0xffffff,roughness:.92,flatShading:true}),
  distant:new THREE.MeshLambertMaterial({color:0xffffff}),
  road:new THREE.MeshStandardMaterial({color:0xffffff,roughness:.97}),
  glass:new THREE.MeshStandardMaterial({color:0xffffff,metalness:.15,roughness:.22}),
  metal:new THREE.MeshStandardMaterial({color:0xffffff,metalness:.38,roughness:.77}),
  light:new THREE.MeshStandardMaterial({color:0xffffff,emissive:0x8e7555,emissiveIntensity:.36,roughness:.5}),
  water:new THREE.MeshStandardMaterial({color:0x1b525e,metalness:.25,roughness:.26,transparent:true,opacity:.85}),
  beacon:new THREE.MeshStandardMaterial({color:0xd8bb86,metalness:.45,roughness:.5,emissive:0x69543b,emissiveIntensity:.5}),
  plaster:new THREE.MeshStandardMaterial({color:0xffffff,metalness:0,roughness:.92}),
  siding:new THREE.MeshStandardMaterial({color:0xffffff,metalness:0,roughness:.86,side:THREE.DoubleSide}),
  wood:new THREE.MeshStandardMaterial({color:0xffffff,metalness:0,roughness:.84}),
  roof:new THREE.MeshStandardMaterial({color:0xffffff,metalness:.06,roughness:.92}),
  tile:new THREE.MeshStandardMaterial({color:0xffffff,metalness:0,roughness:.72}),
  rug:new THREE.MeshStandardMaterial({color:0xffffff,metalness:0,roughness:1})
 };
 const surfaceTextures=applyWorldTextures(THREE,materials,seed);
 // Curated home uses proper relief and roughness maps, not only painted boxes.
 // Low quality can be selected for debugging / limited GPU memory.
 const requestedQuality=new URLSearchParams(location.search).get('materials');
 const matQuality=['low','high','ultra'].includes(requestedQuality)?requestedQuality:'high';
 const houseSurfaceTextures=applyHouseSurfaceQuality(THREE,materials,seed,{quality:matQuality});
 // PS-era low-frequency materials: chunky texels and unglossy surfaces
 // deliberately echo the older survival-horror look. Geometry stays modern
 // enough for clean portals and responsive third-person traversal.
 const retroWorld=new URLSearchParams(location.search).get('retro')!=='0';
 const originalMaterials=new Map(Object.values(materials).map(mat=>[mat,{
  metalness:mat.metalness,roughness:mat.roughness,
  maps:[mat.map,mat.bumpMap].filter(Boolean).map(tex=>({tex,mag:tex.magFilter,min:tex.minFilter}))
 }]));
 function setRetroArt(enabled){
  for(const [mat,original] of originalMaterials){
   for(const t of original.maps){
    t.tex.magFilter=enabled?THREE.NearestFilter:t.mag;
    t.tex.minFilter=enabled?THREE.NearestMipmapNearestFilter:t.min;
    t.tex.needsUpdate=true;
   }
   mat.metalness=enabled?Math.min(original.metalness??0,.12):original.metalness;
   mat.roughness=enabled?Math.max(original.roughness??.8,.86):original.roughness;
   mat.needsUpdate=true;
  }
  scene.background.setHex(enabled?0x292f36:0x34474c);
  if(scene.fog){
   scene.fog.color.setHex(enabled?0x292f36:0x34474c);
   scene.fog.near=enabled?65:82;
   scene.fog.far=enabled?205:245;
  }
 }

 const districtColors={neighborhood:'#4c6452',industrial:'#4d5c62',vertical:'#606c77',capitol:'#8d8172'};
 const tmp=new THREE.Object3D(),colorScratch=new THREE.Color(),chunks=new Map(),wanted=new Map(),queue=[],scanMeshes=new Set();
 const active=new Map(),flatSurfaces=[],slopeSurfaces=[];
 const collisionMaterial=new THREE.MeshBasicMaterial({
  color:0xffffff,wireframe:true,transparent:true,opacity:.44,depthTest:false,depthWrite:false
 });
 const collisionView=new THREE.Group();collisionView.name='DEBUG: PHYSICAL COLLIDERS';
 worldRoot.add(collisionView);
 let collisionVisible=false,collisionMesh=null,collisionTimer=0;
 function drawCollisionDebug(){
  if(collisionMesh){collisionView.remove(collisionMesh);collisionMesh.dispose();collisionMesh=null}
  if(!collisionVisible)return;
  const radius=43;
  const close=(x,z)=>Math.abs(player.pos.x-x)<radius&&Math.abs(player.pos.z-z)<radius;
  const solids=obstacles.filter(o=>close(o.x,o.z));
  const floors=flatSurfaces.filter(p=>close(p.x,p.z));
  const entries=[
   ...solids.map(o=>({x:o.x,y:((o.yMin??0)+o.h)/2,z:o.z,w:o.w,h:o.h-(o.yMin??0),d:o.d,color:0x68ebcf})),
   ...floors.map(p=>({x:p.x,y:p.y-.11,z:p.z,w:p.w,h:.22,d:p.d,color:0xf5c48c}))
  ];
  const count=Math.min(1500,entries.length);
  if(count===0)return;
  collisionMesh=new THREE.InstancedMesh(boxGeo,collisionMaterial,count);
  collisionMesh.frustumCulled=false;collisionMesh.renderOrder=80;
  for(let i=0;i<count;i++){
   const o=entries[i];tmp.position.set(o.x,o.y,o.z);
   tmp.scale.set(o.w,Math.max(.06,o.h),o.d);tmp.rotation.set(0,0,0);tmp.updateMatrix();
   collisionMesh.setMatrixAt(i,tmp.matrix);
   collisionMesh.setColorAt(i,new THREE.Color(o.color));
  }
  collisionMesh.instanceMatrix.needsUpdate=true;
  if(collisionMesh.instanceColor)collisionMesh.instanceColor.needsUpdate=true;
  collisionView.add(collisionMesh);
  const counter=document.getElementById('world-collider-status');
  if(counter)counter.textContent=count+' NEARBY COLLIDERS · CYAN WALLS / AMBER FLOORS';
 }
 function toggleCollisionDebug(){
  collisionVisible=!collisionVisible;drawCollisionDebug();
  const button=document.getElementById('world-colliders');
  if(button)button.textContent=collisionVisible?'HIDE COLLIDERS [F6]':'SHOW COLLIDERS [F6]';
  return collisionVisible;
 }

 // Less speculative interior geometry at the street edge. Favor already-open
 // buildings to avoid unloading/reloading meshes while passing the facade.
 const MAX_INTERIORS=4,ENTER_RADIUS=31,EXIT_RADIUS=47,NEAR_RADIUS=1,FAR_RADIUS=2;
 let previousCX=-1,previousCZ=-1,loadedNear=0,loadedFar=0,loadedSolid=0,queued=0;
 let hudTimer=0,interiorTimer=0;
 scene.background=new THREE.Color(retroWorld?0x292f36:0x34474c);
 scene.fog=new THREE.Fog(retroWorld?0x292f36:0x34474c,retroWorld?65:82,retroWorld?205:245);
 setRetroArt(retroWorld);
 camera.far=325;camera.updateProjectionMatrix();
 function batch(group,entries,mat,transform,color,scannable=null){
  if(!entries.length)return null;
  const mesh=new THREE.InstancedMesh(boxGeo,mat,entries.length);
  mesh.frustumCulled=true;
  mesh.castShadow=entries.length<520&&(
   mat===materials.concrete||mat===materials.plaster||mat===materials.roof||
   mat===materials.siding||mat===materials.wood);
  mesh.receiveShadow=true;
  mesh.name='CITY BATCH · '+(scannable?'SCANNABLE':'GEOMETRY');
  if(scannable)mesh.userData.scannables=entries.map((t,i)=>scannable(t,i));
  for(let i=0;i<entries.length;i++){
   const t=transform(entries[i],i);
   tmp.position.set(t.x,t.y,t.z);
   tmp.scale.set(Math.max(.001,t.w),Math.max(.001,t.h),Math.max(.001,t.d));
   tmp.rotation.set(t.rx||0,t.ry||0,t.rz||0);tmp.updateMatrix();
   mesh.setMatrixAt(i,tmp.matrix);
   colorScratch.set(color(entries[i],i));mesh.setColorAt(i,colorScratch);
  }
  mesh.instanceMatrix.needsUpdate=true;
  mesh.computeBoundingSphere();
  if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true;
  group.add(mesh);if(scannable)scanMeshes.add(mesh);
  return mesh;
 }
 function rect(t,x=t.worldX,z=t.worldZ,w=t.width,h=t.height,d=t.depth,y=h/2){
  return {x,y,z,w,h,d};
 }
 function geometryAt(group,kind,params,material){
  const mesh=new THREE.Mesh(kind==='ring'?
   new THREE.TorusGeometry(params.radius,.34,6,24):
   kind==='spike'?new THREE.ConeGeometry(params.radius,params.height,6):
   new THREE.OctahedronGeometry(params.radius,0),material);
  mesh.position.set(params.x,params.y,params.z);
  if(kind==='ring')mesh.rotation.x=Math.PI/2;
  group.add(mesh);return mesh;
 }
 function addLandmark(group,site){
  if(!site.essential)return;
  const b=site.buildings[0];
  if(!b)return;
  if(site.type==='capitol_beacon'){
   geometryAt(group,'spike',{x:b.worldX,y:b.height+8,z:b.worldZ,radius:3.4,height:16},materials.beacon);
   geometryAt(group,'ring',{x:b.worldX,y:b.height+16,z:b.worldZ,radius:8},materials.light);
  }else if(site.type==='signal_core'){
   geometryAt(group,'crystal',{x:b.worldX,y:b.height+4,z:b.worldZ,radius:2.5},materials.light);
  }else{
   geometryAt(group,'ring',{x:b.worldX,y:b.height+1.6,z:b.worldZ,radius:Math.min(5,b.width*.14)},materials.light);
  }
 }
 // Physical ground contains holes under buildings, so real basement stairwells
 // are visible and traversable. There is deliberately no whole-world plane.
 function yardPatches(site){
  const result=[];
  if(site.outdoor)return result;
  const step=7;
  const rows=Math.ceil(site.depth/step),cols=Math.ceil(site.width/step);
  const sx=site.x-site.width/2,sz=site.z-site.depth/2;
  const dx=site.width/cols,dz=site.depth/rows;
  for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){
   const x=sx+(i+.5)*dx,z=sz+(j+.5)*dz;
   if(site.buildings.some(b=>Math.abs(x-b.worldX)<=b.width/2+.05&&Math.abs(z-b.worldZ)<=b.depth/2+.05))continue;
   result.push({worldX:x,worldZ:z,w:dx,h:.14,d:dz,ring:site.ring});
  }
  return result;
 }
 function streetDetails(chunk,group){
  const ground=[],bridges=[],water=[],marks=[],trees=[],trunks=[],crates=[],park=[];
  for(const t of chunk.tiles){
   const ix=t.x,iz=t.z;
   const rand=seededRandom(seed+'|street-props|'+ix+':'+iz);
   if(t.terrain==='road'){
    const raised=t.bridge?.12:0;
    ground.push({x:t.worldX,y:raised-.06,z:t.worldZ,w:CELL*.995,h:.12,d:CELL*.995,color:t.bridge?'#707a74':'#2d383e'});
    if(t.bridge){
     // Edge rails frame the actual travel direction, leaving the bridge
     // itself open for sprinting, carrying and vehicle-sized cargo.
     const a=(layout.getTile(t.x-1,t.z)?.terrain==='road'?1:0)+(layout.getTile(t.x+1,t.z)?.terrain==='road'?1:0);
     const b=(layout.getTile(t.x,t.z-1)?.terrain==='road'?1:0)+(layout.getTile(t.x,t.z+1)?.terrain==='road'?1:0);
     for(const side of [-1,1]){
      if(a>=b)bridges.push({x:t.worldX,y:.43,z:t.worldZ+side*(CELL/2-1.05),w:CELL*.86,h:.48,d:.25,color:'#9b9b89'});
      else bridges.push({x:t.worldX+side*(CELL/2-1.05),y:.43,z:t.worldZ,w:.25,h:.48,d:CELL*.86,color:'#9b9b89'});
     }
    }
    if(rand()<.52)marks.push({x:t.worldX,y:raised+.018,z:t.worldZ,w:.32,h:.035,d:5.5,color:t.roadClass==='local'?'#909b88':'#c1a879'});
   }else if(t.terrain==='water'){
    water.push({x:t.worldX,y:-1.02,z:t.worldZ,w:CELL*.997,h:.14,d:CELL*.997});
   }else if(t.terrain==='park'&&(!t.siteId||t.building==='site_entrance_plaza')){
    ground.push({x:t.worldX,y:-.11,z:t.worldZ,w:CELL*.995,h:.18,d:CELL*.995,color:'#415b4b'});
    for(let i=0;i<2;i++)if(rand()<.72){
     const x=t.worldX+(rand()-.5)*CELL*.7,z=t.worldZ+(rand()-.5)*CELL*.7;
     trunks.push({x,y:1.7,z,w:.55,h:3.4,d:.55,color:'#6a5142'});
     trees.push({x,y:4.4,z,w:3.8+rand()*1.5,h:4.3+rand()*2,d:3.6+rand()*2,color:'#526c51'});
    }
   }else if(!t.siteId){
    ground.push({x:t.worldX,y:-.11,z:t.worldZ,w:CELL*.995,h:.18,d:CELL*.995,color:districtColors[t.ring]});
   }
  }
  for(const site of chunk.sites){
   if(site.outdoor){
    const c=site.style==='park'?'#506b50':site.style==='scrap'?'#555d54':site.style==='plaza'?'#7c8075':'#62695f';
    ground.push({x:site.x,y:-.11,z:site.z,w:site.width+4,h:.18,d:site.depth+4,color:c});
    const rand=seededRandom(seed+'|site-decor|'+site.id);
    const count=Math.min(10,Math.max(2,Math.floor(site.tilesX*site.tilesZ*2)));
    for(let i=0;i<count;i++){
     const x=site.x+(rand()-.5)*site.width*.82,z=site.z+(rand()-.5)*site.depth*.82;
     if(site.style==='park'){
      trunks.push({x,y:1.45,z,w:.55,h:2.9,d:.55,color:'#6d5746'});
      trees.push({x,y:4,z,w:3.9,h:4.5,d:3.9,color:'#5d7959'});
     }else{
      crates.push({x,y:.65,z,w:1.5+rand()*2,h:1.3,d:1.6+rand()*2,color:'#726d5d'});
     }
    }
   }else ground.push(...yardPatches(site).map(t=>({x:t.worldX,y:-.11,z:t.worldZ,w:t.w,h:.18,d:t.d,color:districtColors[t.ring]})));
   if(site.essential)addLandmark(group,site);
  }
  const transform=t=>rect(t,t.x,t.z,t.w,t.h,t.d,t.y);
  batch(group,ground,materials.road,transform,t=>t.color);
  batch(group,marks,materials.light,transform,t=>t.color);
  batch(group,bridges,materials.metal,transform,t=>t.color);
  batch(group,trees,materials.concrete,transform,t=>t.color);
  batch(group,trunks,materials.metal,transform,t=>t.color);
  batch(group,crates,materials.concrete,transform,t=>t.color);
  batch(group,water,materials.water,transform,()=>'#ffffff');
 }
 function addBuildingExtras(chunk,group){
  // Every building receives data-driven, style-aware exterior geometry.
  // Batch identical material layers across the chunk into a handful of draws.
  const layers={masonry:[],siding:[],metal:[],glass:[],light:[],roof:[],accent:[]};
  for(const building of chunk.buildings){
   const facade=createFacadeParts(building);
   for(const kind of Object.keys(layers))layers[kind].push(...(facade[kind]||[]));
  }
  const styleMaterials={
   masonry:materials.concrete,siding:materials.siding,metal:materials.metal,glass:materials.glass,
   light:materials.light,roof:materials.roof,accent:materials.concrete
  };
  for(const [kind,parts] of Object.entries(layers)){
   const mesh=batch(group,parts,styleMaterials[kind],
    t=>({x:t.x,y:t.y,z:t.z,w:t.w,h:t.h,d:t.d,rx:t.rx||0,ry:t.ry||0,rz:t.rz||0}),
    t=>t.color);
   // The building body already casts the street-scale shadow. Small siding,
   // shutters and gutters only add GPU shadow-map work and micro-flicker.
   if(mesh)mesh.castShadow=kind==='roof'&&parts.length<250;
  }
  // Actual filled roof-end triangles create a coherent gable silhouette.
  // Geometry is made only for the single hero house in the loaded chunk.
  for(const house of chunk.buildings.filter(b=>b.referenceHouse)){
   const triangles=referenceGableTriangles(house);
   const vertices=[],uvs=[];
   for(const tri of triangles)for(const v of tri){
    vertices.push(v.x,v.y,v.z);uvs.push(v.u,v.v);
   }
   const geo=new THREE.BufferGeometry();
   geo.setAttribute('position',new THREE.Float32BufferAttribute(vertices,3));
   geo.setAttribute('uv',new THREE.Float32BufferAttribute(uvs,2));
   geo.computeVertexNormals();
   const infill=new THREE.Mesh(geo,materials.siding);
   infill.name='REFERENCE HOUSE · TRIANGULAR GABLE INFILL';
   infill.castShadow=true;infill.receiveShadow=true;group.add(infill);
  }
 }
 function activateInterior(data,index,b){
  if(active.has(b.id))return;
  const interior=createInteriorPlan(b),group=new THREE.Group();group.name='ENTERABLE · '+b.name;
  // Remove the closed silhouette; replace it with real door, separated walls,
  // physical floor plates, basements, stair ramps and room partitions.
  tmp.position.set(b.worldX,b.height/2,b.worldZ);tmp.scale.set(.001,.001,.001);tmp.rotation.set(0,0,0);tmp.updateMatrix();
  data.body.setMatrixAt(index,tmp.matrix);data.body.instanceMatrix.needsUpdate=true;data.body.computeBoundingSphere();
  const collider=data.solidsById.get(b.id);
  if(collider){const i=obstacles.indexOf(collider);if(i>=0)obstacles.splice(i,1)}
  const light=new THREE.PointLight(0xe8c795,b.referenceHouse?.30:1.20,b.referenceHouse?12:21,2);
  light.position.set(b.worldX,2.9,b.worldZ);group.add(light);
  if(interior.lights)for(const entry of interior.lights){
   const bulb=new THREE.PointLight(entry.color,entry.intensity,entry.distance,2);
   bulb.position.set(entry.x,entry.y,entry.z);
   bulb.castShadow=false;group.add(bulb);
  }
  const materialByKind={
   wall:b.referenceHouse?materials.plaster:materials.concrete,
   partition:b.referenceHouse?materials.plaster:materials.concrete,
   lintel:b.referenceHouse?materials.plaster:materials.concrete,
   floor:b.referenceHouse?materials.wood:materials.concrete,
   landing:b.referenceHouse?materials.wood:materials.concrete,
   roof:b.referenceHouse?materials.roof:materials.metal,ramp:materials.metal,
   window:materials.glass,glass:materials.glass,
   light:materials.light,sign:materials.light,accent:materials.light,
   trim:materials.metal,beam:materials.metal,pipe:materials.metal,metal:materials.metal,
   'window-frame':materials.metal,
   fixture:materials.concrete,machine:materials.metal,
   wood:materials.wood||materials.concrete,
   door:materials.wood||materials.concrete,
   stair:materials.wood,
   rail:materials.wood,
   rug:materials.rug,
   chimney:materials.concrete,
   tile:materials.tile
  };
  const grouped=new Map();
  for(const part of interior.parts){
   const mat=materialByKind[part.kind]||materials.concrete;
   if(!grouped.has(mat))grouped.set(mat,[]);
   grouped.get(mat).push(part);
  }
  const tr=p=>({...rect(p,p.x,p.z,p.w,p.h,p.d,p.y),rx:p.rx||0,ry:p.ry||0,rz:p.rz||0});
  const drawBatches=new Map();
  for(const [mat,parts] of grouped){
   const mesh=batch(group,parts,mat,tr,p=>p.color,mat===materials.concrete?()=>b:null);
   // Tiny interior trim/furniture should NEVER generate shadow-map passes.
   // Large shell geometry and the residential roof do the shadow work.
   if(mesh&&b.referenceHouse)mesh.castShadow=(mat===materials.plaster||mat===materials.roof)&&parts.length<220;
   else if(mesh)mesh.castShadow=mat===materials.concrete&&parts.length<180;
   drawBatches.set(mat,{mesh,parts});
  }
  data.group.add(group);
  for(const c of interior.colliders)obstacles.push(c);
  flatSurfaces.push(...interior.platforms);slopeSurfaces.push(...interior.ramps);
  // Three inexpensive transparent floor overlays replace dozens of 3D socks,
  // stains and paper meshes; they have no physics or raycast colliders.
  const floorDecor=b.referenceHouse?createHouseFloorDetail(THREE,b,interior):null;
  if(floorDecor)group.add(floorDecor.group);
  const record={building:b,index,data,group,interior,floorDecor,modularItems:[]};
  active.set(b.id,record);
  if(modularKit&&b.referenceHouse){
   for(const slot of referenceModularSlots(b,interior)){
    modularKit.get(slot.key).then(template=>{
     if(!template||active.get(b.id)!==record)return;
     // Reuse the same source boxes, their dimensions and the same building
     // collision surfaces; loaded modular assets never enter `obstacles`.
     const fallback=part=>{
      const mat=materialByKind[part.kind]||materials.concrete;
      const draw=drawBatches.get(mat),idx=draw?.parts.indexOf(part);
      return idx>=0?{mesh:draw.mesh,index:idx,part}:null;
     };
     const item=modularKit.mount(slot,template,group,fallback);
     if(item)record.modularItems.push(item);
    }).catch(e=>console.warn('Modular house GLB skipped',e));
   }
  }
  // Populate only the hero reference home's imported art. Generic city rooms
  // retain inexpensive native props until their archetypes get authored.
  if(furnitureLibrary&&b.referenceHouse){
   for(const {part,key} of furnitureLibrary.choose(b,interior)){
    furnitureLibrary.fetchModel(key).then(template=>{
     // Async model arrives after this room was streamed away? Ignore it.
     if(!template||active.get(b.id)!==record)return;
     const model=furnitureLibrary.mount(part,template,group);
     if(!model)return;
     // Retain intentional ARCHITECTURAL collision only; furniture is visual.
     const mat=materialByKind[part.kind]||materials.concrete;
     const draw=drawBatches.get(mat),i=draw?.parts.indexOf(part);
     if(i!==undefined&&i>=0&&draw?.mesh){
      const invisible=new THREE.Object3D();invisible.position.set(part.x,part.y,part.z);
      invisible.scale.set(.001,.001,.001);invisible.updateMatrix();
      draw.mesh.setMatrixAt(i,invisible.matrix);
      draw.mesh.instanceMatrix.needsUpdate=true;draw.mesh.computeBoundingSphere();
     }
    }).catch(error=>console.warn('Optional asset placement failed; blockout remains.',error));
   }
  }
 }
 function deactivateInterior(id){
  const a=active.get(id);if(!a)return;
  if(furnitureLibrary)furnitureLibrary.clearCloneMaterials(a.group);
  if(modularKit)modularKit.clear(a.modularItems);
  if(a.floorDecor){a.group.remove(a.floorDecor.group);a.floorDecor.dispose()}
  a.group.traverse(mesh=>{if(mesh.isInstancedMesh)scanMeshes.delete(mesh)});
  a.data.group.remove(a.group);
  a.group.traverse(mesh=>{if(mesh.isInstancedMesh&&mesh.dispose)mesh.dispose()});
  const walls=new Set(a.interior.colliders),floors=new Set(a.interior.platforms),ramps=new Set(a.interior.ramps);
  for(let i=obstacles.length-1;i>=0;i--)if(walls.has(obstacles[i]))obstacles.splice(i,1);
  for(let i=flatSurfaces.length-1;i>=0;i--)if(floors.has(flatSurfaces[i]))flatSurfaces.splice(i,1);
  for(let i=slopeSurfaces.length-1;i>=0;i--)if(ramps.has(slopeSurfaces[i]))slopeSurfaces.splice(i,1);
  const b=a.building;
  tmp.position.set(b.worldX,b.height/2,b.worldZ);tmp.scale.set(b.width,b.height,b.depth);tmp.rotation.set(0,0,0);tmp.updateMatrix();
  a.data.body.setMatrixAt(a.index,tmp.matrix);a.data.body.instanceMatrix.needsUpdate=true;a.data.body.computeBoundingSphere();
  // The hero house is always presented with a hollow, stable facade. Restoring
  // its opaque instanced body when an interior unloads caused opaque windows,
  // a hard silhouette cut and visible wall flashes from the street.
  if(b.referenceHouse){
   tmp.scale.set(.001,.001,.001);tmp.updateMatrix();
   a.data.body.setMatrixAt(a.index,tmp.matrix);a.data.body.instanceMatrix.needsUpdate=true;
  }
  const collider=a.data.solidsById.get(b.id);if(collider)obstacles.push(collider);
  active.delete(id);
 }
 function buildChunk(chunk,level){
  const group=new THREE.Group();group.name='OTW CHUNK '+chunk.key+' · '+(level?'DETAIL':'FOG MASSING');
  const solids=[],solidsById=new Map(),buildingIndex=new Map();
  if(level===1)streetDetails(chunk,group);
  const buildings=chunk.buildings;
  const body=batch(group,buildings,level?materials.concrete:materials.distant,
   b=>rect(b,b.worldX,b.worldZ,b.width,b.height,b.depth,b.height/2),
   b=>level?b.color:new THREE.Color(b.color).multiplyScalar(.53).getStyle(),
   level?b=>b:null);
  if(level===1){
   addBuildingExtras(chunk,group);
   // Hide the hero's crude opaque LOD cube from the FIRST detailed frame,
   // whether its interior has streamed yet or not. Keep physical collision.
   for(let i=0;i<buildings.length;i++)if(buildings[i].referenceHouse){
    const b=buildings[i];
    tmp.position.set(b.worldX,b.height/2,b.worldZ);tmp.scale.set(.001,.001,.001);
    tmp.rotation.set(0,0,0);tmp.updateMatrix();body.setMatrixAt(i,tmp.matrix);
   }
   if(body){body.instanceMatrix.needsUpdate=true;body.computeBoundingSphere()}
   for(let i=0;i<buildings.length;i++){
    const b=buildings[i];buildingIndex.set(b.id,i);
    const solid={x:b.worldX,z:b.worldZ,w:b.width,d:b.depth,h:b.height,yMin:0,mesh:body,chunkKey:chunk.key,buildingId:b.id};
    obstacles.push(solid);solids.push(solid);solidsById.set(b.id,solid);
   }
  }
  worldRoot.add(group);
  return {chunk,level,group,solids,solidsById,buildingIndex,body};
 }
 function releaseChunk(key){
  const data=chunks.get(key);if(!data)return;
  for(const id of [...active.keys()])if(active.get(id).data===data)deactivateInterior(id);
  if(data.body)scanMeshes.delete(data.body);
  worldRoot.remove(data.group);
  data.group.traverse(o=>{
   if(o.isInstancedMesh&&o.dispose)o.dispose();
   else if(o.isMesh&&o.geometry&&o.geometry!==boxGeo)o.geometry.dispose();
  });
  const solids=new Set(data.solids);
  for(let i=obstacles.length-1;i>=0;i--)if(solids.has(obstacles[i]))obstacles.splice(i,1);
  chunks.delete(key);
 }
 function chunkPos(){
  const ix=Math.max(0,Math.min(map.diameter-1,Math.round(player.pos.x/CELL+MID)));
  const iz=Math.max(0,Math.min(map.diameter-1,Math.round(player.pos.z/CELL+MID)));
  return [Math.floor(ix/CHUNK),Math.floor(iz/CHUNK)];
 }
 function planStream(force=false){
  const [cx,cz]=chunkPos();
  if(!force&&cx===previousCX&&cz===previousCZ)return;
  previousCX=cx;previousCZ=cz;wanted.clear();queue.length=0;
  const candidates=[];
  for(const chunk of plan.chunks.values()){
   const dx=Math.abs(chunk.cx-cx),dz=Math.abs(chunk.cz-cz),radius=Math.max(dx,dz);
   if(radius>FAR_RADIUS)continue;
   const level=radius<=NEAR_RADIUS?1:0;
   wanted.set(chunk.key,level);
   const present=chunks.get(chunk.key);
   if(!present||present.level!==level)candidates.push({chunk,level,priority:level?0:1,distance:dx+dz});
  }
  for(const key of [...chunks.keys()])if(!wanted.has(key))releaseChunk(key);
  candidates.sort((a,b)=>a.priority-b.priority||a.distance-b.distance||a.chunk.key.localeCompare(b.chunk.key));
  queue.push(...candidates);
  queued=queue.length;
 }
 function loadJob(){
  const job=queue.shift();if(!job)return;
  if(!wanted.has(job.chunk.key)||wanted.get(job.chunk.key)!==job.level)return;
  if(chunks.has(job.chunk.key))releaseChunk(job.chunk.key);
  chunks.set(job.chunk.key,buildChunk(job.chunk,job.level));
 }
 function refreshInteriors(immediate=false){
  const candidates=[];
  for(const data of chunks.values()){
   if(data.level!==1)continue;
   for(const b of data.chunk.buildings){
    if(!b.enterable)continue;
    // Distance to facade instead of center lets a hospital open before the
    // player reaches the midpoint of a 60 m compound.
    const dx=Math.max(0,Math.abs(player.pos.x-b.worldX)-b.width/2);
    const dz=Math.max(0,Math.abs(player.pos.z-b.worldZ)-b.depth/2);
    const distance=Math.hypot(dx,dz);
    if(distance>(active.has(b.id)?EXIT_RADIUS:ENTER_RADIUS))continue;
    candidates.push({distance,data,b});
   }
  }
  candidates.sort((a,b)=>(a.distance-(active.has(a.b.id)?7:0))-
   (b.distance-(active.has(b.b.id)?7:0))||a.b.id.localeCompare(b.b.id));
  // A loaded interior must NEVER collapse into its solid exterior while the
  // player is standing inside it, on its rooftop or in its basement.
  const pinned=new Set();
  for(const [id,a] of active){
   const b=a.building;
   if(Math.abs(player.pos.x-b.worldX)<b.width/2+1.25 &&
      Math.abs(player.pos.z-b.worldZ)<b.depth/2+1.25 &&
      player.pos.y>=-(b.basements?b.floorHeight:0)-2 &&
      player.pos.y<=b.height+3)pinned.add(id);
  }
  const budget=Math.max(MAX_INTERIORS,pinned.size);
  const keep=new Set([...pinned]);
  for(const c of candidates){if(keep.size>=budget)break;keep.add(c.b.id)}
  // Cap chunk/mesh churn per update. Rapidly moving past a suburb should not
  // instantiate/deactivate four furnished houses in one frame.
  let released=0,loaded=0;
  for(const id of [...active.keys()])if(!keep.has(id)&&(immediate||released<1)){
   deactivateInterior(id);released++;
  }
  for(const c of candidates){
   if(!keep.has(c.b.id)||active.has(c.b.id))continue;
   if(!immediate&&loaded>=1)break;
   activateInterior(c.data,c.data.buildingIndex.get(c.b.id),c.b);loaded++;
  }
  
 }
 function recount(){
  loadedNear=0;loadedFar=0;loadedSolid=0;
  for(const c of chunks.values()){if(c.level===1){loadedNear++;loadedSolid+=c.solids.length}else loadedFar++}
  queued=queue.length;
 }
 const spawn=map.spawn;
 player.pos.set(spawn.worldX,0,spawn.worldZ);player.vel.set(0,0,0);
 player.yaw=Math.atan2(spawn.worldX,spawn.worldZ);player.pitch=0;player.grounded=true;
 planStream(true);
 while(queue.length&&queue[0].level===1)loadJob();
 refreshInteriors();recount();
 const districtNames={
  neighborhood:'OUTER NEIGHBORHOODS',industrial:'INDUSTRIAL WASTES',
  vertical:'VERTICAL CITY',capitol:'CAPITOL CENTER'
 };
 function tileAtWorld(x,z){
  return layout.getTile(Math.round(x/CELL+MID),Math.round(z/CELL+MID));
 }
 function groundAt(x,z){
  const tile=tileAtWorld(x,z);
  if(tile?.water)return -1.1;
  for(const a of active.values()){
   const b=a.building;
   if(!b.basements)continue;
   if(Math.abs(x-b.worldX)<=b.width/2-.15&&Math.abs(z-b.worldZ)<=b.depth/2-.15)return -b.floorHeight;
  }
  return 0;
 }
 function isWater(x,z){return !!tileAtWorld(x,z)?.water}
 function ceilingAt(oldFeet,newFeet,x,z){
  return ceilingHit(oldFeet,newFeet,x,z,obstacles,flatSurfaces,slopeSurfaces,rampSurfaceAt);
 }
 function cameraPlaneFraction(anchor,goal,radius){
  return Math.min(cameraSurfaceFraction(anchor,goal,flatSurfaces,radius),cameraRampFraction(anchor,goal,slopeSurfaces,rampSurfaceAt,radius));
 }
 function surfaceAt(x,z,referenceY){
  let highest=null;
  // All upper-floor and roof landings are separately collidable even when the
  // building exterior is an open shell instead of a solid AABB.
  for(const p of flatSurfaces){
   if(p.y>referenceY+.48)continue;
   const y=platformAt(p,x,z);
   if(y!==null&&(!highest||y>highest.height))highest={height:y,slope:0};
  }
  for(const r of slopeSurfaces){
   const y=rampSurfaceAt(r,x,z);
   if(y===null||y>referenceY+.62)continue;
   if(!highest||y>highest.height)highest={height:y,slope:r.axis==='x'?0:(r.y1-r.y0)/((r.coord1??r.z1)-(r.coord0??r.z0))};
  }
  return highest;
 }
 function locateDistrict(){
  const tile=tileAtWorld(player.pos.x,player.pos.z);
  return tile?districtNames[tile.ring]:'OUTSIDE CITY LIMITS';
 }
 function nearbyBuilding(){
  let nearest=null;
  for(const a of active.values()){
   const b=a.building;
   const dx=Math.max(0,Math.abs(player.pos.x-b.worldX)-b.width/2);
   const dz=Math.max(0,Math.abs(player.pos.z-b.worldZ)-b.depth/2);
   const dist=Math.hypot(dx,dz);
   if(dist<24&&(!nearest||dist<nearest.distance))nearest={name:b.name,building:b,distance:dist};
  }
  if(!nearest)return null;
  const b=nearest.building;
  const floor=Math.max(-b.basements,Math.min(b.floors,Math.round(player.pos.y/b.floorHeight)));
  return {name:nearest.name,floor:floor===-1?'BASEMENT':floor===b.floors?'ROOF':'FLOOR '+(floor+1),basements:b.basements,floors:b.floors};
 }
 let hudTime=0,activationTime=0;
 function update(dt){
  planStream();
  for(let i=0;i<2&&queue.length;i++)loadJob();
  activationTime+=dt;hudTime+=dt;collisionTimer+=dt;
  if(collisionVisible&&collisionTimer>.33){collisionTimer=0;drawCollisionDebug()}
  if(activationTime>.20){activationTime=0;refreshInteriors()}
  if(hudTime>.28){
   hudTime=0;recount();
   const el=document.getElementById('world-district'),stats=document.getElementById('world-chunks'),inside=document.getElementById('world-interior');
   if(el)el.textContent=locateDistrict();
   if(stats)stats.textContent=loadedNear+' DETAILED · '+loadedFar+' FOGGED · '+active.size+' INTERIORS · '+queued+' QUEUED';
   if(inside){const nearby=nearbyBuilding();inside.textContent=nearby?nearby.name+' · '+nearby.floor:'STREETS / PUBLIC SPACE'}
  }
 }
 function getScanMeshes(){return [...scanMeshes]}
 function identifyHit(hit){
  const meta=hit.object?.userData?.scannables;
  if(!meta||!Number.isInteger(hit.instanceId))return null;
  const b=meta[hit.instanceId];if(!b)return null;
  return {mesh:hit.object,instanceId:hit.instanceId,id:b.id,
   name:b.name||b.type.replace(/_/g,' ').toUpperCase(),
   type:b.essential?'KEY LOCATION':b.basements?'STRUCTURE / BASEMENT':'STRUCTURE',
   position:new THREE.Vector3(b.worldX,b.height/2,b.worldZ),building:b};
 }
 function inReferenceHouse(){
  const home=layout.buildings.find(b=>b.referenceHouse);
  if(!home||!active.has(home.id))return false;
  return Math.abs(player.pos.x-home.worldX)<home.width/2-.28 &&
   Math.abs(player.pos.z-home.worldZ)<home.depth/2-.28 &&
   player.pos.y>=-home.floorHeight-.2&&player.pos.y<home.height-1.2;
 }
 // Repeatable inspection cameras use the same local-to-world mapping as the
 // modeled house. They do NOT reposition the player or bypass collision physics;
 // the QA display is a temporary spectator camera in the existing renderer.
 function referenceView(name='street'){
  const b=layout.buildings.find(b=>b.referenceHouse);
  if(!b)return null;
  const side=b.entrance.side,swap=side==='east'||side==='west';
  const W=swap?b.depth:b.width,D=swap?b.width:b.depth,F=b.floorHeight||3.65;
  function local(u,v,y){
   if(side==='south')return {x:b.worldX+u,y,z:b.worldZ+v};
   if(side==='north')return {x:b.worldX-u,y,z:b.worldZ-v};
   if(side==='east')return {x:b.worldX-v,y,z:b.worldZ+u};
   return {x:b.worldX+v,y,z:b.worldZ-u};
  }
  const views={
   street:[[-W*.35,-D/2-22,8],[0,0,4.3]],
   front:[[0,-D/2-9,3.35],[0,-D/2+1.4,2.5]],
   living:[[.10,-D/2+3.4,1.72],[-W*.30,-D*.03,1.7]],
   kitchen:[[-W*.24,D*.06,1.70],[-W*.30,D*.37,1.5]],
   upstairs:[[.05,-D/2+3.5,F+1.73],[-W*.24,D*.16,F+1.65]],
   cellar:[[.03,-D/2+3.8,-F+1.78],[-W*.28,D*.20,-F+1.43]],
   roof:[[-W*.43,-D/2-9,13],[0,0,2*F+1.65]]
  };
  const [a,c]=views[name]||views.street;
  return {name,eye:local(...a),target:local(...c),building:b.id};
 }
 function visitReferenceHouse(){
  const ref=layout.buildings.find(b=>b.referenceHouse);
  if(!ref)return null;
  const outward=ref.entrance.side==='south'?{x:0,z:-1}
   :ref.entrance.side==='north'?{x:0,z:1}
   :ref.entrance.side==='east'?{x:1,z:0}:{x:-1,z:0};
  player.pos.set(ref.entrance.x+outward.x*4.2,0,ref.entrance.z+outward.z*4.2);
  player.vel.set(0,0,0);
  player.yaw=Math.atan2(outward.x,outward.z);
  player.pitch=0;player.grounded=true;
  planStream(true);
  while(queue.length&&queue[0].level===1)loadJob();
  refreshInteriors(true);recount();
  return ref;
 }
 function visitSite(id){
  const site=layout.sites.find(s=>s.id===id||s.type===id);
  if(!site)return null;
  const nearest=layout.tiles.filter(t=>t&&t.terrain==='road')
   .sort((a,b)=>Math.hypot((a.dx*CELL)-site.x,(a.dz*CELL)-site.z)-Math.hypot((b.dx*CELL)-site.x,(b.dz*CELL)-site.z))[0];
  if(!nearest)return null;
  player.pos.set(nearest.dx*CELL,0,nearest.dz*CELL);
  player.vel.set(0,0,0);player.pitch=0;player.grounded=true;
  const dx=site.x-player.pos.x,dz=site.z-player.pos.z;
  player.yaw=Math.atan2(-dx,-dz);
  planStream(true);
  while(queue.length&&queue[0].level===1)loadJob();
  refreshInteriors();recount();
  return site;
 }
 function unload(){
  for(const key of [...chunks.keys()])releaseChunk(key);
  if(collisionMesh){collisionView.remove(collisionMesh);collisionMesh.dispose()}
  scene.remove(worldRoot);collisionMaterial.dispose();boxGeo.dispose();houseSurfaceTextures.dispose();surfaceTextures.dispose();Object.values(materials).forEach(m=>m.dispose());
 }
 return {
  map,layout,plan,seed:String(seed),update,unload,
  groundAt,surfaceAt,isWater,ceilingAt,cameraPlaneFraction,toggleCollisionDebug,setRetroArt,inReferenceHouse,referenceView,nearbyBuilding,visitSite,visitReferenceHouse,getScanMeshes,identifyHit,
  get stats(){return {loadedNear,loadedFar,loadedSolid,queued,activeInteriors:active.size}},
  get district(){return locateDistrict()}
 };
}
