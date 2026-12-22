import {GLTFLoader} from './vendor/loaders/GLTFLoader.js';

// VERIFIED CC0 kit: https://kenney.nl/assets/furniture-kit
// Pre-converted self-contained GLBs mirrored from Hidencod/tge-assets, now
// vendored into our own public/assets/ folder as base64 ASCII resources.
// This preserves true source geometry and avoids external runtime image/model
// requests. The original procedural room collider remains authoritative.
const HOST='./assets/kenney-furniture/';
const MODELS={
 singleBed:'bedsingle.glb',
 doubleBed:'beddouble.glb',
 sofa:'loungesofa.glb',
 table:'table.glb',
 desk:'desk.glb',
 bookcase:'bookcaseclosed.glb',
 cabinet:'bathroomcabinet.glb',
 bench:'bench.glb',
 kitchenFridge:'kitchenfridge.glb',
 kitchenCabinet:'kitchencabinet.glb',
 electricStove:'kitchenstoveelectric.glb',
 bathroomSink:'bathroomsink.glb',
 chair:'chair.glb',
 plant:'pottedplant.glb',
 lamp:'lamproundtable.glb'
};
const STYLES={
 medical:['singleBed','cabinet','singleBed'],
 residential:['sofa','table','doubleBed'],
 industrial:['cabinet','desk'],
 civic:['desk','bench'],
 retail:['table','cabinet'],
 tower:['desk','bookcase','bench'],
 technical:['cabinet','desk'],
 generic:['desk','table']
};
export function createCC0FurnitureLibrary(THREE,{enabled=true}={}){
 const loader=new GLTFLoader(),cache=new Map(),failures=new Set();
 const validKeys=new Set(Object.keys(MODELS));
 function fetchModel(key){
  if(!enabled||!validKeys.has(key))return Promise.resolve(null);
  if(!cache.has(key)){
   const path=HOST+MODELS[key]+'.b64';
   const task=fetch(path).then(response=>{
    if(!response.ok)throw Error('Missing local CC0 asset: '+path+' HTTP '+response.status);
    return response.text();
   }).then(encoded=>{
    const binary=atob(encoded.trim()),bytes=new Uint8Array(binary.length);
    for(let i=0;i<binary.length;i++)bytes[i]=binary.charCodeAt(i);
    return loader.parseAsync(bytes.buffer,'./assets/kenney-furniture/');
   }).then(gltf=>gltf.scene).catch(error=>{
    if(!failures.has(key)){
     failures.add(key);console.warn('[OTW] CC0 '+key+' not available: procedural fallback will remain.',error);
    }
    return null;
   });
   cache.set(key,task);
  }
  return cache.get(key);
 }
 function choose(building,interior){
  if(!enabled)return [];
  if(building.referenceHouse){
   // Curated hero-house slots: each piece has a deliberate furnishing role.
   return interior.parts.filter(p=>p.furniture&&validKeys.has(p.furniture))
    .slice(0,12).map(part=>({part,key:part.furniture}));
  }
  const keys=STYLES[building.style]||STYLES.generic;
  const fixtures=interior.parts.filter(p=>p.kind==='fixture'||(p.kind==='machine'&&building.style==='industrial'));
  return fixtures.slice(0,Math.min(keys.length,3)).map((part,i)=>({part,key:keys[i]}));
 }
 function mount(target,template,parent){
  const model=template.clone(true);
  const bounds=new THREE.Box3().setFromObject(model);
  const size=bounds.getSize(new THREE.Vector3()),center=bounds.getCenter(new THREE.Vector3());
  if(Math.min(size.x,size.y,size.z)<1e-6)return null;
  const fit=Math.min(target.w/size.x,target.h/size.y,target.d/size.z)*.94;
  model.scale.setScalar(fit);
  model.position.set(target.x-center.x*fit,target.y-center.y*fit,target.z-center.z*fit);
  model.traverse(obj=>{
   if(!obj.isMesh)return;
   // Small interior furniture does not contribute costly shadow-map passes.
   obj.castShadow=false;obj.receiveShadow=true;
   if(obj.material){
    const mats=Array.isArray(obj.material)?obj.material:[obj.material];
    const clones=mats.map(m=>{
     // Kenney's GLBs use KHR_materials_unlit by design. Convert their simple
     // colors to scene-lit PBR to avoid bright cartoon objects in dark rooms.
     const c=m.isMeshBasicMaterial?new THREE.MeshStandardMaterial({
      color:m.color?.clone()||new THREE.Color(0xdad4c8),map:m.map||null,
      vertexColors:!!m.vertexColors,side:m.side,transparent:!!m.transparent,
      opacity:m.opacity??1,roughness:.86,metalness:.07
     }):m.clone();
     c.color?.multiplyScalar(.90);
     c.roughness=Math.max(.55,c.roughness??.8);
     c.userData.otwModelClone=true;
     return c;
    });
    obj.material=Array.isArray(obj.material)?clones:clones[0];
   }
   obj.userData.otwSharedGeometry=true;
  });
  model.userData.otwRemoteAsset=true;
  parent.add(model);
  return model;
 }
 function clearCloneMaterials(group){
  group.traverse(obj=>{
   if(!obj.isMesh||!obj.material||!obj.userData.otwSharedGeometry)return;
   const materials=Array.isArray(obj.material)?obj.material:[obj.material];
   for(const material of materials)if(material.userData?.otwModelClone)material.dispose();
  });
 }
 return {enabled,choose,fetchModel,mount,clearCloneMaterials,
  get readyModels(){return cache.size},
  attribution:'Kenney Furniture Kit, CC0 1.0. Converted GLBs courtesy Hidencod/tge-assets; vendored into this repository.'};
}
