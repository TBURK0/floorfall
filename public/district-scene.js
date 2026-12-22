import {GLTFLoader} from './vendor/loaders/GLTFLoader.js';
import {mergeGeometries} from './vendor/utils/BufferGeometryUtils.js';

export async function loadDistrictScene(THREE,manifest){
 const scene=new THREE.Group(),batches=new Map(),loader=new GLTFLoader();
 // Merge the placed buildings back into the same material batches as the yard.
 for(const b of manifest.buildings){
  const gltf=await loader.loadAsync('./assets/floorfall-buildings/'+b.templateAsset);
  gltf.scene.position.set(b.x,0,b.z);gltf.scene.updateMatrixWorld(true);
  gltf.scene.traverse(o=>{if(!o.isMesh)return;
   if(Array.isArray(o.material))throw Error('District template must use one material per mesh');
   const geometry=o.geometry.index?o.geometry.toNonIndexed():o.geometry.clone();
   for(const key of Object.keys(geometry.attributes))if(!['position','normal','uv'].includes(key))geometry.deleteAttribute(key);
   geometry.applyMatrix4(o.matrixWorld);
   const key=o.material.name;if(!batches.has(key))batches.set(key,{material:o.material,parts:[]});
   batches.get(key).parts.push(geometry);o.geometry.dispose();
   if(batches.get(key).material!==o.material){o.material.map?.dispose();o.material.dispose()}
  });
 }
 for(const {material,parts}of batches.values()){
  const geometry=mergeGeometries(parts);if(!geometry)throw Error('District geometry could not be merged');
  scene.add(new THREE.Mesh(geometry,material));parts.forEach(p=>p.dispose());
 }
 const slab=new THREE.BoxGeometry(96,.1,96),concrete=new THREE.MeshStandardMaterial({color:'#747b7b',roughness:1});
 const blocks=new THREE.InstancedMesh(slab,concrete,9),matrix=new THREE.Matrix4();let i=0;
 for(const x of [-120,0,120])for(const z of [-120,0,120])blocks.setMatrixAt(i++,matrix.makeTranslation(x,-.1,z));
 // Leave the warehouse basement open through the street slab as well as the ground.
 // Blocks are rendered as four rectangles around that building's footprint below.
 const warehouse=manifest.buildings.find(b=>b.templateId==='small_warehouse');
 const bx=Math.round(warehouse.x/120)*120,bz=Math.round(warehouse.z/120)*120;
 blocks.setMatrixAt((bx/120+1)*3+bz/120+1,matrix.makeScale(0,0,0));scene.add(blocks);
 const x0=bx-48,x1=bx+48,z0=bz-48,z1=bz+48,wx0=warehouse.x-warehouse.width/2,wx1=warehouse.x+warehouse.width/2,wz0=warehouse.z-warehouse.depth/2,wz1=warehouse.z+warehouse.depth/2;
 for(const [l,r,f,k]of [[x0,wx0,z0,z1],[wx1,x1,z0,z1],[wx0,wx1,z0,wz0],[wx0,wx1,wz1,z1]]){
  const part=new THREE.Mesh(new THREE.BoxGeometry(r-l,.1,k-f),concrete);part.position.set((l+r)/2,-.1,(f+k)/2);scene.add(part);
 }
 const marks=[];for(const c of manifest.streets.centers)for(let p=-186;p<=186;p+=12)if(!manifest.streets.centers.some(q=>Math.abs(p-q)<16)){marks.push([c,p,false],[p,c,true])}
 const paint=new THREE.InstancedMesh(new THREE.BoxGeometry(.16,.012,4),new THREE.MeshStandardMaterial({color:'#cfbf81',roughness:1}),marks.length);
 marks.forEach(([x,z,turn],i)=>{matrix.makeRotationY(turn?Math.PI/2:0);matrix.setPosition(x,-.127,z);paint.setMatrixAt(i,matrix)});scene.add(paint);
 return {scene};
}
