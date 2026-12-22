// Pure, browser-and-test-friendly seeded grid/ring generator.
// No Three.js or DOM dependency: gameplay can consume the returned cell metadata.
export function seedNumber(seed){
 const input=String(seed??'outside-the-wall');
 let hash=2166136261;
 for(let i=0;i<input.length;i++){hash^=input.charCodeAt(i);hash=Math.imul(hash,16777619)}
 return hash>>>0;
}
export function seededRandom(seed){
 let state=seedNumber(seed);
 return function(){
  state=(state+0x6D2B79F5)|0;
  let t=Math.imul(state^(state>>>15),1|state);
  t^=t+Math.imul(t^(t>>>7),61|t);
  return ((t^(t>>>14))>>>0)/4294967296;
 };
}
export function weightedPick(options,random){
 const total=options.reduce((sum,item)=>sum+item.percent,0);
 let needle=random()*total;
 for(const entry of options){needle-=entry.percent;if(needle<0)return entry.type}
 return options[options.length-1].type;
}
export function validateMapSchema(schema){
 if(!schema||typeof schema!=='object')throw Error('Map schema must be an object');
 const {grid,rings,roads}=schema;
 if(!Number.isInteger(grid?.diameter)||grid.diameter%2!==1||grid.diameter<15)throw Error('Grid diameter must be odd and at least 15');
 if(!(grid.tileMeters>0)||!(grid.activeRadius>0)||grid.activeRadius>(grid.diameter-1)/2)throw Error('Invalid tileMeters or activeRadius');
 if(!Array.isArray(rings)||rings.length<2)throw Error('At least two concentric rings are required');
 let prev=0;
 for(const ring of rings){
  if(!ring.id||!(ring.maxRadius>prev))throw Error('Ring radii must be strictly increasing');
  prev=ring.maxRadius;
  if(!Array.isArray(ring.essential)||!Array.isArray(ring.filler))throw Error('Ring requires essential and filler arrays: '+ring.id);
  const total=ring.filler.reduce((n,entry)=>n+entry.percent,0);
  if(Math.abs(total-100)>1e-8||ring.filler.some(e=>!e.type||e.percent<0))throw Error('Filler percentages must total 100 for '+ring.id);
  if(ring.essential.some(e=>!e.type||!Number.isInteger(e.count)||e.count<1))throw Error('Bad essential count for '+ring.id);
 }
 if(Math.abs(prev-grid.activeRadius)>1e-8)throw Error('Last ring must end at activeRadius');
 if(!Number.isInteger(roads?.radialSpokes)||roads.radialSpokes<4)throw Error('Need at least four radial spokes');
 return true;
}
export function roadAt(dx,dz,r,roads){
 if(r<1.65)return true;
 for(let i=0;i<roads.radialSpokes;i++){
  const a=2*Math.PI*i/roads.radialSpokes;
  const along=dx*Math.cos(a)+dz*Math.sin(a);
  const lateral=Math.abs(dx*Math.sin(a)-dz*Math.cos(a));
  if(along>=0&&lateral<=roads.spokeHalfWidth)return true;
 }
 return roads.ringRadii.some(radius=>Math.abs(r-radius)<=roads.ringHalfWidth);
}
function neighbors(tile,grid,n){
 const {x,z}=tile,out=[];
 if(x>0&&grid[z*n+x-1])out.push(grid[z*n+x-1]);
 if(x<n-1&&grid[z*n+x+1])out.push(grid[z*n+x+1]);
 if(z>0&&grid[(z-1)*n+x])out.push(grid[(z-1)*n+x]);
 if(z<n-1&&grid[(z+1)*n+x])out.push(grid[(z+1)*n+x]);
 return out;
}
function reachableRoadSet(start,grid,n){
 const seen=new Set(),queue=[start];seen.add(start.z*n+start.x);
 for(let cursor=0;cursor<queue.length;cursor++){
  for(const p of neighbors(queue[cursor],grid,n)){
   const id=p.z*n+p.x;
   if(p.kind!=='road'||seen.has(id))continue;
   seen.add(id);queue.push(p);
  }
 }
 return seen;
}
function sectorDistance(x,z,sector,count){
 const a=Math.atan2(z,x),b=sector/count*2*Math.PI;
 const delta=Math.atan2(Math.sin(a-b),Math.cos(a-b));
 return Math.abs(delta);
}
function chooseEssentialCell(ring,placed,available,random,settings,preferredSector){
 if(!available.length)throw Error('No road-accessible building lot available in '+ring.id);
 const others=placed.filter(p=>p.ring===ring.id);
 const minSpace=settings.essentialMinSpacingCells;
 let eligible=available.filter(t=>others.every(p=>Math.hypot(t.x-p.x,t.z-p.z)>=minSpace));
 if(!eligible.length)eligible=available;
 const inner=ring.innerRadius;
 const desired=inner+(ring.maxRadius-inner)*.57;
 const ranked=eligible.map(tile=>{
  let closest=14;
  for(const item of others)closest=Math.min(closest,Math.hypot(tile.x-item.x,tile.z-item.z));
  let score=Math.min(closest,13)*.8-Math.abs(tile.radius-desired)*.25+random()*2;
  if(preferredSector!==null)score+=4*(1-sectorDistance(tile.dx,tile.dz,preferredSector,8)/Math.PI);
  return {tile,score};
 }).sort((a,b)=>b.score-a.score);
 return ranked[0].tile;
}
export function generateMap(schema,seed='run-001'){
 validateMapSchema(schema);
 const random=seededRandom(seed),n=schema.grid.diameter,mid=(n-1)/2;
 const tiles=Array(n*n).fill(null),ringById=new Map();
 let low=0;
 for(const ring of schema.rings){ringById.set(ring.id,{...ring,innerRadius:low});low=ring.maxRadius}
 for(let z=0;z<n;z++)for(let x=0;x<n;x++){
  const dx=x-mid,dz=z-mid,radius=Math.hypot(dx,dz);
  if(radius>schema.grid.activeRadius)continue;
  const ring=schema.rings.find(q=>radius<=q.maxRadius);
  tiles[z*n+x]={x,z,dx,dz,radius,ring:ring.id,kind:roadAt(dx,dz,radius,schema.roads)?'road':'lot',building:null,essential:false,haunted:false};
 }
 const center=tiles[mid*n+mid];
 // Beacon replaces central road cell, with road-accessible adjacent plaza approach.
 center.kind='essential';center.building='capitol_beacon';center.essential=true;
 const essential=[{id:'capitol_beacon-1',type:'capitol_beacon',ring:'capitol',x:mid,z:mid,worldX:0,worldZ:0,haunted:false}];
 const centerRoad=tiles[mid*n+mid+1];
 if(!centerRoad||centerRoad.kind!=='road')throw Error('Beacon must have an adjacent road');
 const reachable=reachableRoadSet(centerRoad,tiles,n);
 const accessible=tile=>neighbors(tile,tiles,n).some(nb=>nb.kind==='road'&&reachable.has(nb.z*n+nb.x));
 const criticalOrder=['neighborhood','industrial','vertical'];
 // One signal core per gameplay ring, separated by approximate sectors.
 for(let c=0;c<criticalOrder.length;c++){
  const id=criticalOrder[c],ring=ringById.get(id);
  if(!ring)throw Error('Missing gameplay ring '+id);
  const candidates=tiles.filter(t=>t&&t.ring===id&&t.kind==='lot'&&accessible(t));
  const cell=chooseEssentialCell(ring,essential,candidates,random,schema.generation,[1,4,6][c]);
  cell.kind='essential';cell.building='signal_core';cell.essential=true;
  essential.push({id:'signal_core-'+(c+1),type:'signal_core',ring:id,x:cell.x,z:cell.z,worldX:cell.dx*schema.grid.tileMeters,worldZ:cell.dz*schema.grid.tileMeters,haunted:false});
 }
 // Everything else is quota-driven and must be placed before probabilistic fillers.
 for(const schemaRing of schema.rings){
  const ring=ringById.get(schemaRing.id);
  for(const entry of ring.essential){
   if(entry.center||entry.type==='signal_core')continue;
   for(let i=0;i<entry.count;i++){
    const candidates=tiles.filter(t=>t&&t.ring===ring.id&&t.kind==='lot'&&accessible(t));
    const cell=chooseEssentialCell(ring,essential,candidates,random,schema.generation,null);
    cell.kind='essential';cell.building=entry.type;cell.essential=true;
    essential.push({id:entry.type+'-'+(i+1),type:entry.type,ring:ring.id,x:cell.x,z:cell.z,worldX:cell.dx*schema.grid.tileMeters,worldZ:cell.dz*schema.grid.tileMeters,haunted:false});
   }
  }
 }
 // World-changing haunted building is a modifier, not another occupied lot.
 const hauntCandidates=essential.filter(x=>x.type!=='signal_core'&&x.type!=='capitol_beacon');
 if(hauntCandidates.length){
  const haunt=hauntCandidates[Math.floor(random()*hauntCandidates.length)];
  haunt.haunted=true;tiles[haunt.z*n+haunt.x].haunted=true;
 }
 const groupedThemes=new Map();
 for(const cell of tiles){
  if(!cell||cell.kind!=='lot')continue;
  const ring=ringById.get(cell.ring);
  const key=cell.ring+':'+Math.floor(cell.x/4)+':'+Math.floor(cell.z/4);
  if(!groupedThemes.has(key))groupedThemes.set(key,weightedPick(ring.filler,random));
  const coherence=schema.generation.neighborhoodCoherence;
  cell.kind='building';
  cell.building=random()<coherence?groupedThemes.get(key):weightedPick(ring.filler,random);
 }
 const spawnOptions=tiles.filter(t=>t&&t.ring==='neighborhood'&&t.kind==='road'&&reachable.has(t.z*n+t.x));
 if(!spawnOptions.length)throw Error('No valid outer-ring player spawn');
 spawnOptions.sort((a,b)=>Math.abs(a.radius-22)-Math.abs(b.radius-22));
 const spawn=spawnOptions[Math.floor(random()*Math.min(24,spawnOptions.length))];
 const counts={};let built=0,roads=0;
 for(const cell of tiles){
  if(!cell)continue;
  const stats=counts[cell.ring]??={roads:0,buildings:0,essential:0,distribution:{}};
  if(cell.kind==='road'){stats.roads++;roads++}
  else{stats[cell.kind==='essential'?'essential':'buildings']++;if(cell.kind==='building')built++}
  if(cell.building)stats.distribution[cell.building]=(stats.distribution[cell.building]||0)+1;
 }
 const allRequired=schema.rings.flatMap(r=>r.essential.map(e=>({ring:r.id,type:e.type,count:e.count})));
 const missing=allRequired.filter(req=>essential.filter(p=>p.ring===req.ring&&p.type===req.type).length!==req.count);
 if(missing.length)throw Error('Missing mandatory essential: '+JSON.stringify(missing));
 if(essential.some(p=>p.type!=='capitol_beacon'&&!accessible(tiles[p.z*n+p.x])))throw Error('One or more essentials have no connected road access');
 const objectives={
  signalCoreIds:essential.filter(x=>x.type==='signal_core').map(x=>x.id),
  beaconId:'capitol_beacon-1',
  hauntedId:essential.find(x=>x.haunted)?.id||null
 };
 if(objectives.signalCoreIds.length!==schema.objectives.signalCores)throw Error('Signal core quota unmet');
 if(essential.length!==schema.objectives.approxSpecialPOIs)throw Error('Special POI quota differs from expected '+schema.objectives.approxSpecialPOIs);
 return {
  seed:String(seed),schemaVersion:schema.schemaVersion,
  diameter:n,tileMeters:schema.grid.tileMeters,
  activeRadius:schema.grid.activeRadius,tiles,essential,objectives,
  spawn:{x:spawn.x,z:spawn.z,worldX:spawn.dx*schema.grid.tileMeters,worldZ:spawn.dz*schema.grid.tileMeters,ring:spawn.ring},
  stats:{counts,roads,buildings:built,essential:essential.length,reachableRoads:reachable.size,totalRoadCells:roads}
 };
}
export function getMapTile(map,x,z){
 if(!Number.isInteger(x)||!Number.isInteger(z)||x<0||z<0||x>=map.diameter||z>=map.diameter)return null;
 return map.tiles[z*map.diameter+x];
}
