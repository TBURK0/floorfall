import * as THREE from 'three';
import {OrbitControls} from './vendor/controls/OrbitControls.js';
import {makeReferenceHouse,makeReferenceHouseExterior,referenceGableTriangles} from './residential-reference.js';
import {applyHouseSurfaceQuality} from './house-surfaces.js';
import {createHouseFloorDetail} from './house-floor-detail.js';
import {createModularHouseKit,referenceModularSlots} from './house-modular-kit.js';
import {createRetroRenderer} from './retro-render.js';

const $=id=>document.getElementById(id),canvas=$('showroom');
const ciMode=new URLSearchParams(location.search).get('ci')==='1';
const W=18,D=17,F=3.65,H=F*2;
const building={
 id:'reference-house-showroom',referenceHouse:true,worldX:0,worldZ:0,
 width:W,depth:D,floors:2,basements:1,floorHeight:F,height:H,
 type:'detached_house',style:'residential',variant:2,color:'#a4a597',
 entrance:{side:'south',x:0,z:-D/2}
};
const inside=makeReferenceHouse(building),facade=makeReferenceHouseExterior(building);
const scene=new THREE.Scene();scene.background=new THREE.Color(0x71818b);
scene.fog=new THREE.FogExp2(0x71818b,.0048);
const camera=new THREE.PerspectiveCamera(65,innerWidth/innerHeight,.07,260);
const retroRequested=new URLSearchParams(location.search).get('retro')!=='0';
const renderer=new THREE.WebGLRenderer({canvas,antialias:!retroRequested,preserveDrawingBuffer:true,powerPreference:'high-performance'});
renderer.setPixelRatio(ciMode?1:Math.min(devicePixelRatio,1.5));renderer.setSize(innerWidth,innerHeight,false);
renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=1.28;
const retro=createRetroRenderer(THREE,renderer,{enabled:retroRequested,height:288});
renderer.shadowMap.enabled=!ciMode;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
const sky=new THREE.HemisphereLight(0xcad8d8,0x58605b,1.25);scene.add(sky);
const sun=new THREE.DirectionalLight(0xffe5ba,2.08);
sun.position.set(-28,37,21);sun.target.position.set(0,3,0);sun.castShadow=!ciMode;
sun.shadow.mapSize.set(ciMode?512:2048,ciMode?512:2048);
Object.assign(sun.shadow.camera,{left:-29,right:29,top:28,bottom:-28,near:1,far:95});
sun.shadow.normalBias=.032;sun.shadow.bias=-.00022;
sun.shadow.camera.updateProjectionMatrix();scene.add(sun,sun.target);
const tone=(options={})=>new THREE.MeshStandardMaterial({color:0xffffff,roughness:.82,...options});
const materials={
 siding:tone({roughness:.86,side:THREE.DoubleSide}),plaster:tone({roughness:.92}),
 wood:tone({roughness:.78}),roof:tone({roughness:.93,side:THREE.DoubleSide}),
 tile:tone({roughness:.76}),rug:tone({roughness:.98}),concrete:tone({roughness:.92}),
 masonry:tone({roughness:.89}),metal:tone({metalness:.28,roughness:.65}),
 glass:tone({metalness:.16,roughness:.19,transparent:true,opacity:.72,side:THREE.DoubleSide,depthWrite:false}),
 light:tone({emissive:0xd6af72,emissiveIntensity:.42,roughness:.58}),
 accent:tone({roughness:.90})
};
const quality=ciMode?'low':new URLSearchParams(location.search).get('materials')==='ultra'?'ultra':'high';
const surfaces=applyHouseSurfaceQuality(THREE,materials,building.id,{quality});
if(retroRequested){
 for(const mat of Object.values(materials)){
  if(mat.map){mat.map.magFilter=THREE.NearestFilter;mat.map.minFilter=THREE.NearestMipmapNearestFilter;mat.map.needsUpdate=true}
  if(mat.bumpMap){mat.bumpMap.magFilter=THREE.NearestFilter;mat.bumpMap.minFilter=THREE.NearestMipmapNearestFilter;mat.bumpMap.needsUpdate=true}
  mat.metalness=Math.min(mat.metalness??0,.14);
  mat.roughness=Math.max(mat.roughness??.8,.85);
  mat.needsUpdate=true;
 }
 scene.background.setHex(0x33393c);
 scene.fog.color.setHex(0x33393c);
}

const box=new THREE.BoxGeometry(1,1,1),tmp=new THREE.Object3D(),tempColor=new THREE.Color();
const root=new THREE.Group();root.name='EXACT REFERENCE HOUSE ASSET';scene.add(root);
const outsideGroup=new THREE.Group(),insideGroup=new THREE.Group(),cutGroup=new THREE.Group();
root.add(outsideGroup,insideGroup,cutGroup);
const batches=[],fixtureMap=new Map();
function batch(group,parts,material,key){
 if(!parts.length)return;
 const mesh=new THREE.InstancedMesh(box,material,parts.length);
 mesh.name='REFERENCE '+key;mesh.frustumCulled=true;
 mesh.castShadow=!ciMode&&(['plaster','roof','masonry'].includes(key)&&parts.length<230);
 mesh.receiveShadow=true;
 parts.forEach((p,i)=>{
  tmp.position.set(p.x,p.y,p.z);
  tmp.rotation.set(p.rx||0,p.ry||0,p.rz||0);
  tmp.scale.set(Math.max(.001,p.w),Math.max(.001,p.h),Math.max(.001,p.d));
  tmp.updateMatrix();mesh.setMatrixAt(i,tmp.matrix);
  tempColor.set(p.color||'#999b90');mesh.setColorAt(i,tempColor);
  fixtureMap.set(p,{mesh,index:i});
 });
 mesh.instanceMatrix.needsUpdate=true;mesh.instanceColor.needsUpdate=true;
 mesh.computeBoundingSphere();group.add(mesh);batches.push(mesh);
}
const materialKind={
 wall:'plaster',lintel:'plaster',partition:'plaster',floor:'wood',landing:'wood',
 window:'glass',glass:'glass','window-frame':'wood',door:'wood',
 trim:'wood',wood:'wood',rail:'wood',stair:'wood',roof:'roof',
 chimney:'masonry',metal:'metal',pipe:'metal',beam:'wood',
 fixture:'wood',machine:'metal',tile:'tile',rug:'rug',light:'light',sign:'accent',
 masonry:'masonry',siding:'siding',accent:'accent'
};
const byKey=(entries,resolve)=>{
 const grouped=new Map();
 for(const p of entries){
  const kind=resolve(p);
  if(!grouped.has(kind))grouped.set(kind,[]);
  grouped.get(kind).push(p);
 }
 return grouped;
};
const frontZ=-D/2;
const exteriorItems=Object.entries(facade).flatMap(([kind,parts])=>parts.map(p=>({part:p,kind})));
// Cutaway reveals ONLY the front facade and pitched roof — previously it hid
// ALL exterior geometry, making the whole building visibly disappear.
const exteriorKeep=[],exteriorCut=[];
for(const entry of exteriorItems){
 if(entry.kind==='roof'||(entry.part.z<frontZ-.06&&entry.part.y>.2 &&
   ['siding','masonry','glass','metal'].includes(entry.kind)))exteriorCut.push(entry);
 else exteriorKeep.push(entry);
}
for(const [key,entries] of byKey(exteriorKeep,x=>x.kind))
 batch(outsideGroup,entries.map(x=>x.part),materials[materialKind[key]||key]||materials.concrete,key);
for(const [key,entries] of byKey(exteriorCut,x=>x.kind))
 batch(cutGroup,entries.map(x=>x.part),materials[materialKind[key]||key]||materials.concrete,key);
const cutParts=[],normalParts=[];
for(const p of inside.parts){
 if(['roof','wall','window','window-frame','lintel'].includes(p.kind)&&
   p.z<frontZ+.52&&p.y>-0.5){cutParts.push(p)}
 else if(p.kind==='roof'&&p.y>H-.4){cutParts.push(p)}
 else normalParts.push(p);
}
for(const [key,parts] of byKey(normalParts,p=>materialKind[p.kind]||'concrete'))
 batch(insideGroup,parts,materials[key]||materials.concrete,key);
for(const [key,parts] of byKey(cutParts,p=>materialKind[p.kind]||'concrete'))
 batch(cutGroup,parts,materials[key]||materials.concrete,key);
// Texture-only floor storytelling: socks and dust never become colliders.
// The showroom uses exactly the same overlay geometry as the playable world.
// A/B architectural mesh experiment. Every model is non-colliding and its
// procedural structural fallback remains until a verified GLB has loaded.
const modularKit=createModularHouseKit(THREE,{enabled:new URLSearchParams(location.search).get('kit')!=='0'});
const modularItems=[];
const modularSlots=referenceModularSlots(building,inside);
const kitLoaded=Promise.allSettled(modularSlots.map(async slot=>{
 const template=await modularKit.get(slot.key);if(!template)return;
 const visualLayer=cutParts.includes(slot.part)?cutGroup:insideGroup;
 const item=modularKit.mount(slot,template,visualLayer,part=>fixtureMap.get(part));
 if(item)modularItems.push(item);
}));
// Never block game/showroom startup on an optional GLB.
const floorDecor=createHouseFloorDetail(THREE,building,inside);
if(floorDecor)insideGroup.add(floorDecor.group);
const tris=referenceGableTriangles(building);
const triangleGeo=new THREE.BufferGeometry(),vertices=[];
for(const tri of tris)for(const v of tri)vertices.push(v.x,v.y,v.z);
triangleGeo.setAttribute('position',new THREE.Float32BufferAttribute(vertices,3));
triangleGeo.computeVertexNormals();
const triangles=new THREE.Mesh(triangleGeo,materials.siding);triangles.castShadow=!ciMode;
outsideGroup.add(triangles);
// A physical ground rim: cellar stays visible because there's deliberately
// no terrain slab directly under the interior stairwell.
const groundMat=new THREE.MeshStandardMaterial({color:0x576b59,roughness:.96});
const paving=new THREE.MeshStandardMaterial({color:0x898d82,roughness:.92});
function solid(w,d,x,z,mat,y=-.15){
 const mesh=new THREE.Mesh(new THREE.BoxGeometry(w,.25,d),mat);
 mesh.position.set(x,y,z);mesh.receiveShadow=true;mesh.castShadow=false;
 scene.add(mesh);return mesh;
}
solid(72,21,0,-D/2-10.5,groundMat);
solid(72,21,0,D/2+10.5,groundMat);
solid(21,D, -W/2-10.5,0,groundMat);
solid(21,D, W/2+10.5,0,groundMat);
solid(70,3,0,-D/2-28,paving,-.13);
// Porch stepping stones and garden vegetation for judging scale and shadows.
for(let i=0;i<8;i++){
 const mesh=new THREE.Mesh(new THREE.BoxGeometry(1.5,.11,1.18),paving);
 mesh.position.set(i%2?-.10:.1,-.04,frontZ-3.2-i*1.5);
 mesh.receiveShadow=true;scene.add(mesh);
}
const bark=new THREE.MeshStandardMaterial({color:0x68584b,roughness:1}),
 leaves=new THREE.MeshStandardMaterial({color:0x4b6652,roughness:.97,flatShading:true});
for(const [x,z,size] of [[-15,-13,1.1],[15,-11,.95],[-19,15,1.25],[17,14,1.2]]){
 const trunk=new THREE.Mesh(new THREE.CylinderGeometry(.16*size,.27*size,3.9*size,7),bark);
 trunk.position.set(x,1.9*size,z);trunk.castShadow=!ciMode;scene.add(trunk);
 for(let i=0;i<3;i++){
  const crown=new THREE.Mesh(new THREE.IcosahedronGeometry((2.2+i*.26)*size,1),leaves);
  crown.position.set(x+(i%2-.5)*.42,4.1*size+i*.65,z);crown.castShadow=!ciMode;scene.add(crown);
 }
}
// Real room lighting uses the curated floor-plan light coordinates and local
// color. No emissive-only fake light bulbs.
const roomLightGroup=new THREE.Group();scene.add(roomLightGroup);
for(const l of inside.lights){
 const bulb=new THREE.PointLight(l.color,Math.min(2,l.intensity*.78),Math.max(5,l.distance),2);
 bulb.position.set(l.x,l.y,l.z);bulb.castShadow=false;
 roomLightGroup.add(bulb);
}
const porchLight=new THREE.SpotLight(0xffd5a0,6,11,Math.PI/3,.65,1.6);
porchLight.position.set(0,3.35,frontZ-1.2);
porchLight.target.position.set(0,0,frontZ-4);
scene.add(porchLight,porchLight.target);
let modelsReady=0,modelFailures=0;
try{
 const {createCC0FurnitureLibrary}=await import('./cc0-models.js');
 const library=createCC0FurnitureLibrary(THREE);
 // The curated house now has only a handful of intentional perimeter props.
 const jobs=library.choose(building,inside);
 await Promise.allSettled(jobs.map(async ({part,key})=>{
  const model=await library.fetchModel(key);
  if(!model){modelFailures++;return}
  const placed=library.mount(part,model,insideGroup);
  if(!placed){modelFailures++;return}
  const slot=fixtureMap.get(part);
  if(slot){
   tmp.position.set(part.x,part.y,part.z);
   tmp.rotation.set(0,0,0);tmp.scale.set(.001,.001,.001);tmp.updateMatrix();
   slot.mesh.setMatrixAt(slot.index,tmp.matrix);
   slot.mesh.instanceMatrix.needsUpdate=true;
  }
  modelsReady++;
 }));
}catch(e){console.warn('Optional model art unavailable, using geometry stand-ins',e);modelFailures++}
const controls=new OrbitControls(camera,canvas);
controls.enableDamping=true;controls.dampingFactor=.065;
controls.maxDistance=100;controls.minDistance=.75;
controls.enablePan=true;controls.maxPolarAngle=Math.PI*.96;
const viewpoints={
 street:{eye:[-9,8,-35],target:[0,4,0],fov:56},
 front:{eye:[-4,3.8,-18],target:[0,2.55,frontZ+.9],fov:65},
 living:{eye:[0,1.70,frontZ+3.5],target:[-4.0,1.72,1],fov:74},
 kitchen:{eye:[-4,1.72,1.8],target:[-3.8,1.55,5.7],fov:78},
 upstairs:{eye:[0,F+1.7,frontZ+3.4],target:[-4,F+1.6,2.1],fov:75},
 cellar:{eye:[0,-F+1.70,frontZ+3.5],target:[-3.6,-F+1.65,3.8],fov:76},
 roof:{eye:[-15,13,-21],target:[0,H+1.8,0],fov:61}
};
const lights={
 day:{sun:2.08,sunColor:0xffe3bd,sky:1.25,skyColor:0xcad8d8,ground:0x54605c,exposure:1.28,background:0x71818b,room:1,porch:1},
 dusk:{sun:1.20,sunColor:0xffb17f,sky:.78,skyColor:0xe1bfa9,ground:0x535252,exposure:1.34,background:0x75656a,room:1.3,porch:1.8},
 night:{sun:.18,sunColor:0x7fa8cc,sky:.35,skyColor:0x7897b0,ground:0x1d282f,exposure:1.62,background:0x172d3d,room:1.8,porch:2.3}
};
let view='street',time='day',cutaway=false,wireframe=false,surfacesOn=true,ready=false;
function selectButtons(){
 for(const el of document.querySelectorAll('[data-view]'))el.classList.toggle('selected',el.dataset.view===view);
 for(const el of document.querySelectorAll('[data-time]'))el.classList.toggle('selected',el.dataset.time===time);
}
function setShot(name){
 const p=viewpoints[name];if(!p)return false;
 view=name;camera.position.set(...p.eye);controls.target.set(...p.target);
 camera.fov=p.fov;camera.updateProjectionMatrix();controls.update();
 selectButtons();status();
 return true;
}
function setTime(name){
 const p=lights[name];if(!p)return false;
 time=name;sun.intensity=p.sun;sun.color.setHex(p.sunColor);
 sky.intensity=p.sky;sky.color.setHex(p.skyColor);sky.groundColor.setHex(p.ground);
 renderer.toneMappingExposure=p.exposure;
 scene.background.setHex(p.background);scene.fog.color.setHex(p.background);
 roomLightGroup.children.forEach((obj,i)=>{obj.intensity=Math.min(2.7,inside.lights[i].intensity*.78*p.room)});
 porchLight.intensity=6*p.porch;selectButtons();status();return true;
}
function cut(value){
 cutaway=!!value;cutGroup.visible=!cutaway;
 outsideGroup.visible=true;triangles.visible=true;status();return true;
}
function textures(value){
 surfacesOn=!!value;
 for(const key of ['siding','plaster','wood','roof','tile','rug']){
  const mat=materials[key];mat.map=surfacesOn?surfaceMaps[key].map:null;
  mat.bumpMap=surfacesOn?surfaceMaps[key].bumpMap:null;
  mat.roughnessMap=surfacesOn?surfaceMaps[key].roughnessMap:null;mat.needsUpdate=true;
 }
 status();
}
const surfaceMaps=Object.fromEntries(['siding','plaster','wood','roof','tile','rug'].map(key=>[
 key,{map:materials[key].map,bumpMap:materials[key].bumpMap,roughnessMap:materials[key].roughnessMap}
]));
function status(){
 $('render-status').textContent=view.toUpperCase()+' / '+time.toUpperCase()+
  ' · '+modelsReady+' FURNISHINGS · '+modularKit.modelCount+' MODULAR COMPONENTS · '+(retro.enabled?'RETRO 288P':'HI-RES')+' · '+quality.toUpperCase()+' PBR';
}
function capture(){
 controls.update();retro.draw(scene,camera);
 return canvas.toDataURL('image/png');
}
function save(){
 const link=document.createElement('a');link.href=capture();
 link.download='outside-the-wall-showroom-'+view+'-'+time+'.png';
 document.body.appendChild(link);link.click();link.remove();
 $('render-status').textContent='CAPTURED PNG · '+view.toUpperCase()+' / '+time.toUpperCase();
}
document.querySelectorAll('[data-view]').forEach(el=>el.addEventListener('click',()=>setShot(el.dataset.view)));
document.querySelectorAll('[data-time]').forEach(el=>el.addEventListener('click',()=>setTime(el.dataset.time)));
$('cutaway').addEventListener('change',e=>cut(e.target.checked));
$('wireframe').addEventListener('change',e=>{
 wireframe=e.target.checked;
 for(const mat of Object.values(materials))if(!mat.transparent){mat.wireframe=wireframe;mat.needsUpdate=true}
});
$('textures').addEventListener('change',e=>textures(e.target.checked));
$('retro-render').checked=retro.enabled;
$('retro-render').addEventListener('change',e=>{retro.setEnabled(e.target.checked);status()});
$('modular-kit').checked=modularKit.enabled;
$('modular-kit').addEventListener('change',e=>{modularKit.setEnabled(e.target.checked);status()});
kitLoaded.then(()=>status());
$('screenshot').addEventListener('click',save);
function resize(){
 camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();
 renderer.setSize(innerWidth,innerHeight,false);retro.resize(innerWidth,innerHeight);
}
addEventListener('resize',resize);
setShot('street');setTime('day');ready=true;
let lastCIFrame=0;
function render(timestamp=0){
 requestAnimationFrame(render);
 // A software GPU on hosted CI needs a deliberately low frame cadence.
 // Human-facing builds retain the original unrestricted rendering loop.
 if(ciMode&&timestamp-lastCIFrame<155)return;
 lastCIFrame=timestamp;controls.update();retro.draw(scene,camera);
 const draw=retro.stats;
 $('stats').textContent=draw.calls+' DRAWS · '+draw.triangles.toLocaleString()+
  ' TRIANGLES · '+modelsReady+' ASSETS'+(modelFailures?' · '+modelFailures+' FALLBACKS':'');
}
render();
window.__OTW_HOUSE_SHOWROOM__={
 get ready(){return ready},get view(){return view},get time(){return time},
 get renderInfo(){return {...retro.stats,modelsReady,modelFailures,modularModels:modularKit.modelCount}},
 get geometry(){return {interiorParts:inside.parts.length,exteriorParts:Object.values(facade).flat().length,colliders:inside.colliders.length,stairs:inside.ramps.length}},
 setShot,setLighting:setTime,setCutaway:cut,setRetro:value=>{retro.setEnabled(value);$('retro-render').checked=!!value;status()},setModularKit:value=>{modularKit.setEnabled(value);$('modular-kit').checked=!!value;status()},capture
};
