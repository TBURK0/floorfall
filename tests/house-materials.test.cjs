// node tests/house-materials.test.cjs
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../public');
function load(file,names,deps={}){
 const source=fs.readFileSync(path.join(root,file),'utf8')
  .replace(/^import .*$/gm,'').replace(/\bexport\s+(?=(?:const|function|class)\b)/g,'');
 return Function(...Object.keys(deps),source+'\nreturn {'+names.join(',')+'};')(...Object.values(deps));
}
const rng=load('map-generator.js',['seededRandom']);
const art=load('house-surfaces.js',['applyHouseSurfaceQuality'],rng);
class DataTexture{
 constructor(bytes,width,height){this.image={data:bytes,width,height};this.repeat={set:(x,y)=>{this.uv=[x,y]}};this.disposed=false}
 dispose(){this.disposed=true}
}
const THREE={DataTexture,RGBAFormat:1023,RepeatWrapping:1000,
 LinearFilter:1006,LinearMipmapLinearFilter:1008,SRGBColorSpace:'srgb'};
const names=['plaster','siding','wood','roof','tile','rug'];
const make=()=>Object.fromEntries(names.map(k=>[k,{}]));
const matA=make(),r1=art.applyHouseSurfaceQuality(THREE,matA,'fixture',{quality:'low'});
const matB=make(),r2=art.applyHouseSurfaceQuality(THREE,matB,'fixture',{quality:'low'});
const matC=make(),r3=art.applyHouseSurfaceQuality(THREE,matC,'new-seed',{quality:'low'});
assert.equal(r1.textures.length,18);
for(const name of names){
 const x=matA[name],y=matB[name],z=matC[name];
 assert.ok(x.map&&x.roughnessMap&&x.bumpMap&&x.bumpScale>0);
 assert.equal(x.map.image.width,192);
 assert.equal(x.map.colorSpace,'srgb');
 assert.equal(x.map.image.data.length,192*192*4);
 assert.equal(x.roughnessMap.image.data.length,x.map.image.data.length);
 assert.deepEqual(x.map.image.data,y.map.image.data,'same seed same material');
 assert.notDeepEqual(x.map.image.data,z.map.image.data,'new seed changes material');
 assert.ok([...x.map.image.data.subarray(0,100)].every(v=>Number.isInteger(v)&&v>=0&&v<=255));
}
r1.dispose();r2.dispose();r3.dispose();
assert.ok(r1.textures.every(x=>x.disposed));
console.log('PASS house materials: 6 repeatable PBR triplets, 18 texture slots, seeded differences and disposal');
