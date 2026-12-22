// node tests/modular-house.test.cjs — pure JS contract, no renderer dependency.
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../public');
function load(file,deps,exports){
 const code=fs.readFileSync(path.join(root,file),'utf8')
  .replace(/^import .*$/gm,'').replace(/\bexport\s+(?=(?:const|function|class)\b)/g,'');
 return Function(...Object.keys(deps),code+'\nreturn {'+exports.join(',')+'}')(...Object.values(deps));
}
const house=load('residential-reference.js',{},['makeReferenceHouse','referenceHouseRoomSpec']);
const kit=load('house-modular-kit.js',{},['referenceModularSlots','MODULAR_KEYS']);
const names=Object.values(kit.MODULAR_KEYS);
let models=0;
for(const key of names){
 const encoded=fs.readFileSync(path.join(root,'assets/kenney-modular/'+key+'.glb.b64'),'utf8');
 const glb=Buffer.from(encoded.trim(),'base64');
 assert.ok(glb.byteLength>2200,'real CC0 GLB bytes '+key);
 assert.equal(glb.toString('ascii',0,4),'glTF');
 assert.equal(glb.readUInt32LE(4),2);
 assert.equal(glb.readUInt32LE(8),glb.length,'GLB length matches');
 const json=JSON.parse(glb.toString('utf8',20,20+glb.readUInt32LE(12)).trim());
 assert.ok(json.meshes?.length>0,'actual imported mesh geometry '+key);
 models++;
}
let rotations=0,partCount=0;
for(const side of ['south','north','east','west'])for(let i=0;i<20;i++){
 const b={id:'modular-'+side+'-'+i,worldX:i*120,worldZ:i*12,width:18,depth:17,
  floors:2,basements:1,floorHeight:3.65,height:7.3,referenceHouse:true,
  entrance:{side}};
 const original=house.makeReferenceHouse(b);
 const before=JSON.stringify(original.colliders);
 const slots=kit.referenceModularSlots(b,original);
 assert.equal(slots.length,10,'four interior partitions, two solid facade panels and four window units');
 assert.equal(slots.filter(x=>x.role==='architectural-wall').length,2);
 assert.equal(slots.filter(x=>x.role==='interior-structural-wall').length,4);
 assert.equal(slots.filter(x=>x.role==='window-unit').length,4);
 assert.ok(slots.every(x=>x.replace&&original.parts.includes(x.part)));
 assert.ok(slots.every(x=>x.part.kind==='wall'||x.part.kind==='partition'||x.part.kind==='window'));
 assert.equal(JSON.stringify(original.colliders),before,'kit must not modify collision');
 assert.equal(original.roomSpec.rooms.length,6,'spacious rooms unchanged');
 assert.equal(original.roomSpec.furnishings.length,8,'no extra room furniture');
 const realPassage=original.colliders.filter(o=>o.kind==='house-solid');
 assert.ok(realPassage.length>100,'structural collision independent of GLBs');
 rotations++;partCount+=slots.length;
}
console.log('PASS modular house: '+JSON.stringify({cc0GLBs:models,layouts:rotations,
 loadedArtSlots:partCount,newCollisionShapes:0,roomZones:6,furnishings:8}));
