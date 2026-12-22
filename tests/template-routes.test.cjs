const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const root=path.resolve(__dirname,'../public');
const {canStand,floorAt}=Function(fs.readFileSync(path.join(root,'building-playtest-physics.js'),'utf8').replaceAll('export ','')+';return {canStand,floorAt}')();
const m=JSON.parse(fs.readFileSync(path.join(root,'assets/floorfall-buildings/manifest.json')));
for(const b of m.buildings){
 const step=.4,ox=b.x-b.width/2-2,oz=b.z-b.depth/2-2;
 const sx=Math.round((b.spawn[0]-ox)/step),sz=Math.round((b.spawn[2]-oz)/step);
 const queue=[[sx,sz,0]],seen=new Set([sx+','+sz+',0']);
 for(let i=0;i<queue.length;i++){
  const [ix,iz,y]=queue[i];
  for(const [dx,dz] of [[1,0],[-1,0],[0,1],[0,-1]]){
   const xx=ix+dx,zz=iz+dz,x=ox+xx*step,z=oz+zz*step;
   if(xx<0||zz<0||xx>(b.width+4)/step||zz>(b.depth+6)/step)continue;
   const height=floorAt(x,z,y,m.navigation);
   if(height===null)continue;
   const key=xx+','+zz+','+Math.round(height*1000);
   if(seen.has(key)||!canStand(x,z,m.colliders,.3,height))continue;
   seen.add(key);queue.push([xx,zz,height]);
  }
 }
 for(const slot of m.slots.filter(s=>s.buildingId===b.templateId)){
  assert(queue.some(([x,z,y])=>Math.hypot(ox+x*step-slot.approach[0],oz+z*step-slot.approach[2])<.48&&Math.abs(y-slot.approach[1])<.15),'reachable from street, correct floor: '+slot.id);
 }
 if(b.templateAsset){
  const asset=fs.readFileSync(path.join(root,'assets/floorfall-buildings',b.templateAsset));assert.equal(asset.toString('ascii',0,4),'glTF');
  const local=JSON.parse(fs.readFileSync(path.join(root,'assets/floorfall-buildings',b.templateManifest)));
  assert.equal(local.id,b.templateId);assert.equal(local.slots.length,b.featureSlots.length);
  assert(fs.statSync(path.resolve(root,'../docs/blender/templates',b.templateId+'.blend')).size>10000,'editable Blender template exists');
 }
 console.log('Routes passed:',b.name,queue.length,'supported positions');
}
