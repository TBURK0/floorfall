// node tests/house-decor.test.cjs
// No graphics hardware or external dependencies required.
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'../public');
function load(name,exported,dep={}){
 const code=fs.readFileSync(path.join(root,name),'utf8').replace(/^import .*$/gm,'')
  .replace(/\bexport\s+(?=(?:function|const|class)\b)/g,'');
 return Function(...Object.keys(dep),code+'\nreturn {'+exported.join(',')+'}')(...Object.values(dep));
}
const house=load('residential-reference.js',['referenceHouseRoomSpec','makeReferenceHouse']);

class Dummy{
 constructor(){this.children=[];this.rotation={};this.position={set:(x,y,z)=>{this.coords={x,y,z}}}}
 add(x){this.children.push(x)}
}
class Texture{constructor(c){this.canvas=c;this.disposed=false}dispose(){this.disposed=true}}
class Mat{constructor(props){Object.assign(this,props);this.disposed=false}dispose(){this.disposed=true}}
class Plane{constructor(w,d){this.w=w;this.d=d;this.disposed=false}rotateX(){}dispose(){this.disposed=true}}
class Mesh extends Dummy{constructor(g,m){super();this.geometry=g;this.material=m;this.userData={}}}
const ctx=new Proxy({createRadialGradient:()=>({addColorStop(){}})},{get:(obj,key)=>key in obj?obj[key]:(()=>{}) ,
 set:(obj,key,v)=>{obj[key]=v;return true}});
const document={createElement:()=>({width:0,height:0,getContext:()=>ctx})};
const floor=load('house-floor-detail.js',['referenceHouseFloorMarks','createHouseFloorDetail'],{document});
const THREE={Group:Dummy,CanvasTexture:Texture,MeshBasicMaterial:Mat,PlaneGeometry:Plane,
 Mesh,SRGBColorSpace:'srgb',DoubleSide:2};
let totalMarks=0,collisionDecoration=0;
for(const side of ['south','north','east','west']){
 for(let i=0;i<8;i++){
  const b={id:'house-decor-'+i,worldX:0,worldZ:0,width:18,depth:17,
   floors:2,basements:1,floorHeight:3.65,height:7.3,entrance:{side,x:0,z:-8.5}};
  const room=house.referenceHouseRoomSpec(b),interior=house.makeReferenceHouse(b);
  assert.equal(room.furnishings.length,8,'maximum eight wall-side furnishing anchors');
  assert.equal(interior.colliders.filter(c=>c.kind==='furniture').length,0);
  for(const p of interior.parts.filter(p=>p.furniture)){
   assert.ok(p.decorative,'furniture metadata');
   const corresponding=interior.colliders.some(c=>c.x===p.x&&c.z===p.z&&c.w===p.w&&c.d===p.d);
   if(corresponding)collisionDecoration++;
  }
  const marks=floor.referenceHouseFloorMarks(b,room);
  assert.ok(marks.filter(x=>x.type==='sock'&&x.floor===1).length>=2);
  assert.ok(marks.filter(x=>x.type==='water'&&x.floor===-1).length>=1);
  assert.ok(marks.every(x=>x.width<2&&x.depth<1.5),'no giant junk footprints');
  assert.deepEqual(marks,floor.referenceHouseFloorMarks(b,room),'same seed gives same art');
  totalMarks+=marks.length;
  const decor=floor.createHouseFloorDetail(THREE,b,interior,{resolution:128});
  assert.ok(decor,'house should have floor overlays');
  assert.equal(decor.group.children.length,3,'one transparent floor sheet per level');
  for(const mesh of decor.group.children){
   assert.equal(mesh.userData.collision,false,'decal not physical');
   assert.ok(mesh.material.transparent&&mesh.material.depthWrite===false,'GPU decal transparency');
   assert.equal(mesh.geometry.w>0,true);
  }
  decor.dispose();
  assert.ok(decor.group.children.every(mesh=>mesh.material.disposed&&mesh.geometry.disposed),
   'cleanup when reference interior unloads');
 }
}
assert.equal(collisionDecoration,0,'furnishings never produce colliders');
console.log('PASS house decor: 32 orientations/seeds, '+totalMarks+' baked floor markings, zero colliding props');
