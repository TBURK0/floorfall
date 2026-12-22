import {GLTFLoader} from './vendor/loaders/GLTFLoader.js';

// Kenney Modular Buildings, CC0 1.0, locally vendored as text-encoded GLBs.
// Models are ART ONLY; wall, glass, step, roof and doorway collision comes
// exclusively from residential-reference.js and world-physics.js.
const HOST='./assets/kenney-modular/';
export const MODULAR_KEYS=Object.freeze({
 wall:'building-block',window:'building-window-sill',
 windowWide:'building-window-wide',corner:'building-corner',
 entryFrame:'building-door',gable:'roof-gable',steps:'building-steps-wide',
 door:'door-brown',detailWindow:'window-brown-detailed'
});
const VALID=new Set(Object.values(MODULAR_KEYS));
function decodeGLB(encoded){
 const binary=atob(encoded.trim()),bytes=new Uint8Array(binary.length);
 for(let i=0;i<binary.length;i++)bytes[i]=binary.charCodeAt(i);
 if(bytes.length<20||String.fromCharCode(...bytes.slice(0,4))!=='glTF'||
  new DataView(bytes.buffer).getUint32(4,true)!==2)
  throw Error('Kenney modular model has an invalid GLB header');
 return bytes.buffer;
}
export function referenceModularSlots(b,interior){
 if(!b.referenceHouse||!interior?.parts)return [];
 const p=interior.parts;
 // Capture only deterministic street-facing structural pieces. No portal
 // leaf, empty window hole or stair ramp may be sealed by an imported mesh.
 const W=b.width,D=b.depth;
 const front=b.entrance.side==='south'?-D/2:b.entrance.side==='north'?D/2:null;
 const isFront=part=>front===null?
   (b.entrance.side==='east'?Math.abs(part.x-(b.worldX+W/2))<.35:
    Math.abs(part.x-(b.worldX-W/2))<.35):
   Math.abs(part.z-(b.worldZ+front))<.35;
 const slots=[];
 // A/B must be visible from *inside*, not just buried behind the existing
 // exterior clapboard. Use four interior structural wall spans and two facade
 // solid spans; door openings and the 3.86m corridor retain their geometry.
 const partitions=p.filter(x=>x.kind==='partition'&&x.y>.1&&x.y<b.height&&
  x.h>2.8&&Math.max(x.w,x.d)>1.1&&Math.max(x.w,x.d)<6.5);
 const facadeWalls=p.filter(x=>x.kind==='wall'&&x.y>.1&&x.y<b.height&&
  x.h>2.8&&Math.max(x.w,x.d)>1.6&&Math.max(x.w,x.d)<4.4&&isFront(x));
 const windows=p.filter(x=>x.kind==='window'&&x.y>.1&&isFront(x));
 const walls=[...partitions.slice(0,4),...facadeWalls.slice(0,2)];
 for(const part of walls)slots.push({part,key:MODULAR_KEYS.wall,
  role:part.kind==='partition'?'interior-structural-wall':'architectural-wall',replace:true});
 for(const part of windows.slice(0,4))slots.push({part,key:MODULAR_KEYS.window,
  role:'window-unit',replace:true});
 // Frame dressing is placed on the side of the true open door, never across
 // its center. The free passage remains 2.85m wide in all four rotations.
 return slots;
}
export function createModularHouseKit(THREE,{enabled=true,onLoad=null}={}){
 const loader=new GLTFLoader(),cache=new Map(),errors=new Set();
 const live=new Set();
 let desired=enabled;
 async function get(key){
  if(!VALID.has(key))return null;
  if(!cache.has(key))cache.set(key,(async()=>{
   const response=await fetch(HOST+key+'.glb.b64');
   if(!response.ok)throw Error('Missing CC0 modular building component '+key);
   const bin=decodeGLB(await response.text());
   const gltf=await loader.parseAsync(bin,'./assets/kenney-modular/');
   return gltf.scene;
  })().catch(error=>{
   if(!errors.has(key)){errors.add(key);console.warn('[OTW] Optional modular '+key+' failed; original art remains',error)}
   return null;
  }));
  return cache.get(key);
 }
 function mount(slot,template,parent,findFallback){
  if(!template)return null;
  const part=slot.part,model=template.clone(true);
  const bounds=new THREE.Box3().setFromObject(model),size=bounds.getSize(new THREE.Vector3()),
   center=bounds.getCenter(new THREE.Vector3());
  if(Math.min(size.x,size.y,size.z)<.00001)return null;
  // Geometric fit is ART ONLY; never use these bounds for physics.
  // GLB facade modules face along their local Z axis. Rotate X-facing
  // house facades 90° as complete rigid wrappers, not distorted raw meshes.
  const sideFacing=part.d>part.w*1.35;
  const sx=Math.max(.15,sideFacing?part.d:part.w)/size.x*.97,
   sy=Math.max(.15,part.h)/size.y*.97,
   sz=Math.max(.15,sideFacing?part.w:part.d)/size.z*.97;
  const wrapper=new THREE.Group();
  wrapper.name='CC0 MODULAR · '+slot.role;
  wrapper.position.set(part.x,part.y,part.z);
  wrapper.rotation.y=sideFacing?Math.PI/2:0;
  model.scale.set(sx,sy,sz);
  model.position.set(-center.x*sx,-center.y*sy,-center.z*sz);
  wrapper.add(model);
  model.traverse(obj=>{
   if(!obj.isMesh)return;
   obj.castShadow=false;obj.receiveShadow=true;obj.userData.otwSharedGeometry=true;
   // Preserve the imported CC0 object's form; clone material so its
   // weathered coloring/roughness matches the muted survival-world palette.
   const source=Array.isArray(obj.material)?obj.material:[obj.material];
   const cloned=source.map(m=>{
    const material=m.isMeshBasicMaterial?new THREE.MeshStandardMaterial({
     color:m.color?.clone()||new THREE.Color(0xb9b4a6),
     map:m.map||null,vertexColors:!!m.vertexColors,
     roughness:.88,metalness:.06,side:m.side
    }):m.clone();
    material.color?.multiplyScalar(.91);
    material.userData.otwModularMaterial=true;
    return material;
   });
   obj.material=Array.isArray(obj.material)?cloned:cloned[0];
  });
  wrapper.userData.modularRole=slot.role;
  wrapper.userData.collision=false;
  parent.add(wrapper);
  const fallback=findFallback?.(part);
  const item={slot,model:wrapper,fallback};
  live.add(item);
  apply(item);
  return item;
 }
 function apply(item){
  const visible=desired;
  item.model.visible=visible;
  if(item.slot.replace&&item.fallback){
   const {mesh,index,part}=item.fallback;
   const obj=new THREE.Object3D();
   obj.position.set(part.x,part.y,part.z);
   obj.rotation.set(part.rx||0,part.ry||0,part.rz||0);
   obj.scale.set(visible?.001:Math.max(.001,part.w),
    visible?.001:Math.max(.001,part.h),
    visible?.001:Math.max(.001,part.d));
   obj.updateMatrix();mesh.setMatrixAt(index,obj.matrix);
   mesh.instanceMatrix.needsUpdate=true;
   // Recompute only during user-visible A/B swaps / initial successful loads.
   mesh.computeBoundingSphere();
  }
 }
 function setEnabled(value){
  desired=!!value;
  for(const item of live)apply(item);
  return desired;
 }
 function release(item){
  if(!item||!live.has(item))return;
  // Do not restore source fallback after the entire streamed room was removed.
  // Its associated instanced geometry is disposed by the owner.
  live.delete(item);
  item.model.parent?.remove(item.model);
  item.model.traverse(obj=>{
   if(!obj.isMesh)return;
   const mats=Array.isArray(obj.material)?obj.material:[obj.material];
   for(const m of mats)if(m.userData?.otwModularMaterial)m.dispose();
  });
 }
 function clear(items){for(const item of items)release(item)}
 return {get,mount,setEnabled,clear,get enabled(){return desired},
  get modelCount(){return live.size},get cachedModels(){return cache.size},
  source:'Kenney Modular Buildings CC0 1.0. Repackaged from petroulacl/fps-buildings-env-kit'};
}
