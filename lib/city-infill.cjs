// Deterministic tenement infill: packs solid filler blocks into the open
// lots between the playable buildings so the city reads as tight streets and
// 3 m alleys instead of a suburb. Runs on the server when a manifest is
// built; blocks become ordinary colliders (server NPCs/rays and the client
// collide with the same data) plus a `manifest.infill` render list.
// Safety: entrances, loot approaches, chambers, entry panels, ramps, team
// spawns and objective pads are kept clear, and every block is rejected if it
// would make any of those unreachable on foot from the first spawn.
const crypto=require('node:crypto');
const CELL=1;

function applyCityInfill(manifest,seed='yard',opts={}){
 if(manifest.infill)return manifest;
 const roll=(()=>{let n=0;return()=>crypto.createHash('sha256').update(seed+':infill:'+n++).digest().readUInt32LE()/4294967296})();
 const B=manifest.bounds,W=Math.ceil((B.maxX-B.minX)/CELL),H=Math.ceil((B.maxZ-B.minZ)/CELL);
 const ix=x=>Math.floor((x-B.minX)/CELL),iz=z=>Math.floor((z-B.minZ)/CELL),wx=i=>B.minX+(i+.5)*CELL,wz=j=>B.minZ+(j+.5)*CELL;
 // 0 open, 1 building/solid, 2 keep-clear (open, may not be built on)
 const grid=new Uint8Array(W*H);
 const rect=(x,z,w,d,v,pad=0)=>{for(let i=Math.max(0,ix(x-w/2-pad));i<=Math.min(W-1,ix(x+w/2+pad));i++)for(let j=Math.max(0,iz(z-d/2-pad));j<=Math.min(H-1,iz(z+d/2+pad));j++)if(v===1||grid[i+j*W]===0)grid[i+j*W]=v};
 const disc=(x,z,r)=>rect(x,z,0,0,2,r);
 const alley=opts.alley??3.2,front=opts.front??9;
 for(const b of manifest.buildings)rect(b.x,b.z,b.width,b.depth,2,alley); // alley ring
 for(const b of manifest.buildings)rect(b.x,b.z,b.width,b.depth,1);
 const targets=[];
 const keep=(p,r)=>{disc(p[0],p[2],r);targets.push(p)};
 for(const b of manifest.buildings)if(b.spawn){keep(b.spawn,front);// approach lane from the entrance outward
  const dx=b.spawn[0]-b.x,dz=b.spawn[2]-b.z,ax=Math.abs(dx)/b.width>Math.abs(dz)/b.depth;
  for(let t=0;t<18;t+=2)disc(b.spawn[0]+(ax?Math.sign(dx)*t:0),b.spawn[2]+(ax?0:Math.sign(dz)*t),4)}
 for(const s of manifest.slots||[]){const p=s.approach||s.position;const inside=manifest.buildings.some(b=>Math.abs(p[0]-b.x)<b.width/2&&Math.abs(p[2]-b.z)<b.depth/2);if(!inside)keep(p,3.5)}
 for(const e of manifest.entries||[])keep([e.box.x,0,e.box.z],4.5);
 for(const r of manifest.navigation?.ramps||[])rect(r.x,(r.z0+r.z1)/2,r.width,Math.abs(r.z1-r.z0),2,3);
 for(const p of Object.values(manifest.anchors||{}))if(Array.isArray(p))keep(p,6);
 const wh=manifest.buildings.find(b=>b.templateId==='small_warehouse');if(wh)keep([wh.x,0,wh.z+wh.depth/2+8],7);
 // Major avenues stay open (district street grid), narrowed to ~9 m.
 for(const c of manifest.streets?.centers||[]){rect(c,(B.minZ+B.maxZ)/2,9,B.maxZ-B.minZ,2);rect((B.minX+B.maxX)/2,c,B.maxX-B.minX,9,2)}
 // Map edge: leave a perimeter road.
 rect((B.minX+B.maxX)/2,B.minZ+3,B.maxX-B.minX,6,2);rect((B.minX+B.maxX)/2,B.maxZ-3,B.maxX-B.minX,6,2);
 rect(B.minX+3,(B.minZ+B.maxZ)/2,6,B.maxZ-B.minZ,2);rect(B.maxX-3,(B.minZ+B.maxZ)/2,6,B.maxZ-B.minZ,2);

 const start=targets.find(Boolean);
 const reachableAll=()=>{if(!start)return true;const seen=new Uint8Array(W*H),q=new Int32Array(W*H);let h=0,t=0;const s0=ix(start[0])+iz(start[2])*W;q[t++]=s0;seen[s0]=1;
  while(h<t){const c=q[h++],i=c%W,j=(c/W)|0;for(const [a,b2] of [[1,0],[-1,0],[0,1],[0,-1]]){const ni=i+a,nj=j+b2;if(ni<0||nj<0||ni>=W||nj>=H)continue;const n=ni+nj*W;if(seen[n]||grid[n]===1||grid[n]===3)continue;seen[n]=1;q[t++]=n}}
  return targets.every(p=>{const i=ix(p[0]),j=iz(p[2]);return i<0||j<0||i>=W||j>=H||seen[i+j*W]||grid[i+j*W]===1})};
 const free=(i0,j0,i1,j1,pad)=>{for(let i=i0-pad;i<=i1+pad;i++)for(let j=j0-pad;j<=j1+pad;j++){if(i<0||j<0||i>=W||j>=H)return false;const v=grid[i+j*W];if(v===3||(i>=i0&&i<=i1&&j>=j0&&j<=j1&&v!==0))return false}return true};
 const blocks=[],gap=Math.round(alley/CELL),tries=opts.tries??900;
 for(let n=0;n<tries&&blocks.length<(opts.max??160);n++){
  const w=Math.round(6+roll()*10),d=Math.round(6+roll()*10),i0=Math.floor(roll()*(W-w)),j0=Math.floor(roll()*(H-d)),i1=i0+w-1,j1=j0+d-1;
  if(!free(i0,j0,i1,j1,gap))continue;
  for(let i=i0;i<=i1;i++)for(let j=j0;j<=j1;j++)grid[i+j*W]=3;
  if(!reachableAll()){for(let i=i0;i<=i1;i++)for(let j=j0;j<=j1;j++)grid[i+j*W]=0;continue}
  const x=(wx(i0)+wx(i1))/2,z=(wz(j0)+wz(j1))/2,bw=w*CELL,bd=d*CELL,h=Math.round(9+roll()*roll()*24);
  blocks.push({id:'infill:'+blocks.length,x,z,w:bw,d:bd,h,style:Math.floor(roll()*4)});
 }
 manifest.infill=blocks;
 for(const b of blocks)manifest.colliders.push({id:b.id,x:b.x,z:b.z,w:b.w,d:b.d,yMin:0,yMax:b.h,infill:true});
 // Flat roofs are walkable for parkour.
 for(const b of blocks)manifest.navigation.platforms.push({x:b.x,z:b.z,w:b.w,d:b.d,y:b.h,thickness:.3,infill:true});
 return manifest;
}
module.exports={applyCityInfill};
