// Run with: node tests/cc0-assets.test.cjs
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../public/assets/kenney-furniture');
const names=['bedsingle','beddouble','loungesofa','table','desk','bookcaseclosed','bathroomcabinet','bench'];
let bytes=0;
for(const name of names){
 const text=fs.readFileSync(path.join(root,name+'.glb.b64'),'utf8');
 const data=Buffer.from(text.replace(/\s/g,''),'base64');
 assert.ok(data.byteLength>1000,name+' not an empty asset');
 assert.equal(data.toString('ascii',0,4),'glTF',name+' GLB magic');
 assert.equal(data.readUInt32LE(4),2,name+' GLB version');
 assert.equal(data.readUInt32LE(8),data.byteLength,name+' declared byte size');
 assert.equal(data.toString('ascii',16,20),'JSON',name+' first chunk');
 const jsonLength=data.readUInt32LE(12);
 const json=JSON.parse(data.toString('utf8',20,20+jsonLength).trim());
 assert.ok(json.asset?.version?.startsWith('2'),name+' glTF asset metadata');
 assert.ok((json.meshes||[]).length>0,name+' needs real mesh geometry');
 bytes+=data.byteLength;
}
console.log('PASS '+names.length+' actual self-contained CC0 GLB assets checked; '+bytes+' bytes.');
