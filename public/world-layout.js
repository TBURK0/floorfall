import {seededRandom} from './map-generator.js';
import {buildingSpec,OPEN_SITE_TYPES,STYLE_PALETTE} from './building-catalog.js';

// Region and street design happens on cheap map metadata, before 3D geometry.
// Preserve the original mandatory POIs. Grow each big building into a reserved,
// multi-cell site and use the remaining parcels for homes, plazas, parks and yards.
export function buildWorldLayout(map,seed=map.seed){
 const rng=seededRandom(String(seed)+'|streetplan-v2');
 const n=map.diameter,T=map.tileMeters,mid=(n-1)/2;
 const cells=map.tiles.map(t=>t?{...t,terrain:t.kind==='road'?'road':'parcel',siteId:null,bridge:false,water:false,roadClass:t.kind==='road'?'arterial':null}:null);
 const at=(x,z)=>x>=0&&z>=0&&x<n&&z<n?cells[z*n+x]:null;
 const protectedAnchors=new Set(map.essential.map(p=>p.x+','+p.z));
 const valid=(x,z,ring,owner)=>{const t=at(x,z);return !!t&&t.ring===ring&&!t.siteId&&!t.water&&t.terrain==='parcel'&&(t.kind==='building'||(owner&&t.kind==='essential'&&t.x===owner.x&&t.z===owner.z))};
 const riverRandom=seededRandom(seed+'|river');
 const phase=riverRandom()*Math.PI*2,side=riverRandom()<.5?-1:1;
 const riverX=z=>side*(16+2.8*Math.sin(z*.18+phase)+1.4*Math.sin(z*.057+phase*.65));
 const waterCells=[];
 for(const cell of cells){
  if(!cell)continue;
  // A continuous side channel: bridges preserve intersections with the road graph.
  const delta=Math.abs(cell.dx-riverX(cell.dz));
  const nearAnchor=map.essential.some(p=>Math.hypot(p.x-cell.x,p.z-cell.z)<2.1);
  if(delta<=1.16&&cell.radius>9&&!nearAnchor){
   if(cell.terrain==='road'){cell.bridge=true;cell.roadClass='bridge'}
   else{cell.terrain='water';cell.water=true;cell.kind='water';cell.building=null;waterCells.push(cell)}
  }
 }
 // Leave a vegetated/battered riverbank; the river never deletes guaranteed anchors.
 for(const cell of cells){
  if(!cell||cell.terrain!=='parcel'||cell.essential)continue;
  const riverDist=Math.abs(cell.dx-riverX(cell.dz));
  if(riverDist<2.35&&cell.radius>9&&rng()<.75){
   cell.terrain='park';cell.building='riverbank';cell.kind='open';
  }
 }
 const sites=[],buildingUnits=[],occupied=new Set();
 function rectCandidates(owner,w,d,ring){
  const result=[];
  for(let x=owner.x-w+1;x<=owner.x;x++)for(let z=owner.z-d+1;z<=owner.z;z++){
   let works=true,edgeRoads=0;
   for(let zz=z;zz<z+d;zz++)for(let xx=x;xx<x+w;xx++){
    if(!valid(xx,zz,ring,owner))works=false;
   }
   if(!works)continue;
   for(let xx=x;xx<x+w;xx++)for(const zz of [z-1,z+d]){
    const t=at(xx,zz);if(t?.terrain==='road')edgeRoads++;
   }
   for(let zz=z;zz<z+d;zz++)for(const xx of [x-1,x+w]){
    const t=at(xx,zz);if(t?.terrain==='road')edgeRoads++;
   }
   result.push({x,z,w,d,score:edgeRoads*2+rng()*.7-Math.hypot(owner.x-(x+(w-1)/2),owner.z-(z+(d-1)/2))*.12});
  }
  return result.sort((a,b)=>b.score-a.score);
 }
 function chooseRect(anchor,spec,ring){
  let [w,d]=spec.tiles;
  const variants=[[w,d],...(w===d?[]:[[d,w]])];
  if(w*d>=4)variants.push([2,2],[2,1],[1,2]);
  else if(w*d>=2)variants.push([1,2],[2,1]);
  variants.push([1,1]);
  for(const [ww,dd] of variants.slice(0,2)){
   const c=rectCandidates(anchor,ww,dd,ring);
   if(c.length)return c[0];
  }
  // If the original one-cell landmark coordinate is squeezed by arterial
  // intersections, reserve an adjacent 4–6 cell compound and retain its old
  // coordinate as the roadside entry marker. Never shrink major facilities.
  if(w*d>=4){
   for(let reach=1;reach<=20;reach++){
    const relocated=[];
    for(let dz=-reach;dz<=reach;dz++)for(let dx=-reach;dx<=reach;dx++){
     if(Math.abs(dx)+Math.abs(dz)!==reach)continue;
     const point=at(anchor.x+dx,anchor.z+dz);
     if(!point||point.ring!==ring)continue;
     for(const [ww,dd] of variants.slice(0,2)){
      const options=rectCandidates(point,ww,dd,ring).filter(r=>{
       for(let zz=r.z;zz<r.z+r.d;zz++)for(let xx=r.x;xx<r.x+r.w;xx++)
        if(protectedAnchors.has(xx+','+zz))return false;
       return true;
      });
      for(const r of options)relocated.push({...r,score:r.score-reach*4,relocated:true});
     }
    }
    if(relocated.length)return relocated.sort((a,b)=>b.score-a.score)[0];
   }
  }
  for(const [ww,dd] of variants.slice(2)){
   const c=rectCandidates(anchor,ww,dd,ring);
   if(c.length)return c[0];
  }
  return null;
 }
 function createSite(type,ring,rect,anchorId=null,haunted=false){
  const seedKey=anchorId||type+'|'+rect.x+':'+rect.z;
  const random=seededRandom(seed+'|site-v2|'+seedKey);
  const spec=buildingSpec(type);
  const id=anchorId||'lot-'+rect.x+'-'+rect.z;
  const x=(rect.x+(rect.w-1)/2-mid)*T,z=(rect.z+(rect.d-1)/2-mid)*T;
  const width=rect.w*T-5.5,depth=rect.d*T-5.5;
  const colors=STYLE_PALETTE[spec.style]||STYLE_PALETTE.generic;
  const site={id,type,ring,anchorId,essential:!!anchorId,haunted,tilesX:rect.w,tilesZ:rect.d,
   tileMinX:rect.x,tileMinZ:rect.z,x,z,width,depth,
   color:colors[Math.floor(random()*colors.length)],style:spec.style||'generic',
   outdoor:!!spec.outdoor,buildings:[],entrances:[],variant:Math.floor(random()*7)};
  for(let dz=0;dz<rect.d;dz++)for(let dx=0;dx<rect.w;dx++){
   const cell=at(rect.x+dx,rect.z+dz);
   if(!cell)throw Error('Missing cell in reserved '+id);
   cell.siteId=id;
   // Original POI anchor keeps its essential flag and loot identity;
   // the rest are occupied by the same physical multi-block facility.
   if(cell.kind!=='essential'&&cell.terrain==='parcel')cell.kind='site_part';
   occupied.add(cell.x+','+cell.z);
  }
  function makeUnit(label,bx,bz,w,d,unitType,unitIndex){
   const model=buildingSpec(unitType),minFloor=model.floors?.[0]||1,maxFloor=model.floors?.[1]||minFloor;
   const floors=minFloor+Math.floor(random()*(maxFloor-minFloor+1));
   const base=unitType==='office_tower'||unitType==='apartment_tower'||unitType==='city_landmark'?3.9:3.55;
   const basement=random()<(model.basementChance||0)?1:0;
   const visualHeight=model.height&&model.interior===false?
    model.height[0]+random()*(model.height[1]-model.height[0]):floors*base;
   const actualW=Math.max(8,w),actualD=Math.max(9,d);
   const building={id:id+'-b'+unitIndex,siteId:id,type:unitType,ring,
    name:label.replace(/_/g,' ').toUpperCase(),worldX:bx,worldZ:bz,
    width:actualW,depth:actualD,footprint:rect.w*rect.d,
    floors,basements:basement,floorHeight:base,height:visualHeight,
    roofStyle:Math.floor(random()*4),color:colors[Math.floor(random()*colors.length)],
    variant:Math.floor(random()*8),enterable:model.interior!==false&&!model.outdoor,
    essential:!!anchorId,haunted,style:model.style||site.style,
    // Main door opens onto the -Z frontage, with clearly visible illumination.
    entrance:{x:bx,z:bz-actualD*.5,y:0,side:'south'},
    chunkX:Math.floor((bx/T+mid)/6),chunkZ:Math.floor((bz/T+mid)/6)
   };
   site.buildings.push(building);buildingUnits.push(building);
   site.entrances.push(building.entrance);
  }
  if(!site.outdoor){
   if(spec.subBuildings){
    // A single neighborhood block is a miniature cluster, not one giant cube.
    const count=spec.subBuildings[0]+Math.floor(random()*(spec.subBuildings[1]-spec.subBuildings[0]+1));
    const offsets=[[-.25,-.25],[.25,-.25],[-.25,.25],[.25,.25],[-.05,0]];
    for(let i=0;i<count;i++){
     const [u,v]=offsets[i],unitType=random()<.29?'rowhouse':random()<.14?'boarded_building':'detached_house';
     makeUnit(unitType,x+u*width,z+v*depth,Math.min(15,width*.33),Math.min(16,depth*.34),unitType,i);
    }
   }else{
    const s=spec.landmark?.82:.79;
    makeUnit(type,x,z,width*s,depth*s,type,0);
   }
  }
  if(anchorId){
   const e=map.essential.find(p=>p.id===anchorId);
   const original=e&&at(e.x,e.z);
   if(original&&!original.siteId){
    original.siteId=site.id;original.kind='open';original.terrain='park';
    original.building='site_entrance_plaza';site.approach={x:e.worldX,z:e.worldZ};
   }
  }
  sites.push(site);
  return site;
 }
 const priority=p=>{const spec=buildingSpec(p.type);return(spec.tiles[0]*spec.tiles[1])*100+(p.type==='hospital'?20:0)};
 // Larger essential compounds first to maximize their success rate.
 const sorted=[...map.essential].sort((a,b)=>priority(b)-priority(a)||a.id.localeCompare(b.id));
 for(const e of sorted){
  if(e.type==='capitol_beacon'){
   // Keep its central radial roads accessible. Main Beacon has ceremonial plaza
   // around it but only occupies its own central landmark cell.
   createSite(e.type,e.ring,{x:e.x,z:e.z,w:1,d:1},e.id,e.haunted);
   continue;
  }
  const rect=chooseRect(e,buildingSpec(e.type),e.ring);
  if(!rect)throw Error('Cannot reserve essential footprint: '+e.id);
  createSite(e.type,e.ring,rect,e.id,e.haunted);
 }
 // Secondary street lanes carve neighborhood/industrial *blocks*, not a building
 // along every cell of every street. They never slice a reserved compound.
 const streetOffset=Math.floor(rng()*6);
 for(const cell of cells){
  if(!cell||cell.essential||cell.siteId||cell.water||cell.terrain!=='parcel')continue;
  if(cell.ring!=='neighborhood'&&cell.ring!=='industrial')continue;
  const roadLine=(cell.x+streetOffset)%8===0||(cell.z+streetOffset+3)%8===0;
  if(roadLine&&cell.radius>10){
   cell.previousBuilding=cell.building;
   cell.kind='road';cell.terrain='road';cell.building=null;cell.roadClass='local';
  }
 }
 // Secondary streets occasionally end in tiny disconnected stubs near the
 // river or disk boundary. Remove isolated stubs so ALL drivable/pedestrian
 // road cells remain on the central connected road network.
 const roadOrigin=at(mid+1,mid),reachable=new Set(),roadQueue=[roadOrigin];
 if(!roadOrigin||roadOrigin.terrain!=='road')throw Error('Central boulevard is missing');
 reachable.add(roadOrigin.x+','+roadOrigin.z);
 for(let i=0;i<roadQueue.length;i++){
  const v=roadQueue[i];
  for(const [dx,dz] of [[1,0],[-1,0],[0,1],[0,-1]]){
   const q=at(v.x+dx,v.z+dz),id=q&&q.x+','+q.z;
   if(!q||q.terrain!=='road'||reachable.has(id))continue;
   reachable.add(id);roadQueue.push(q);
  }
 }
 for(const cell of cells){
  if(!cell||cell.terrain!=='road'||reachable.has(cell.x+','+cell.z))continue;
  if(cell.roadClass!=='local')throw Error('Disconnected required arterial road');
  cell.kind='building';cell.terrain='parcel';cell.building=cell.previousBuilding||'vacant_lot';
  cell.roadClass=null;
 }
 // Reserve coherent 2×2 neighborhood blocks (and occasional 2×3 compounds)
 // before standalone houses, parks and stores consume the remaining parcels.
 // Each reserved block spawns several independent house models plus alleys/yards.
 const houseStyles=new Set(['detached_house','rowhouse','boarded_building','lowrise_apartment','corner_store']);
 for(const cell of cells){
  if(!cell||cell.ring!=='neighborhood'||cell.siteId||cell.terrain!=='parcel'||cell.kind!=='building')continue;
  if(rng()>.67)continue;
  const wantsCompound=rng()<.18;
  const spec={tiles:wantsCompound?[2,3]:[2,2]};
  const rect=chooseRect(cell,spec,cell.ring);
  if(!rect||rect.w*rect.d<4)continue;
  let compatible=0,total=0;
  for(let z=rect.z;z<rect.z+rect.d;z++)for(let x=rect.x;x<rect.x+rect.w;x++){
   const q=at(x,z);if(!q||q.siteId||q.terrain!=='parcel'||q.kind!=='building'){compatible=-100;continue}
   total++;if(houseStyles.has(q.building))compatible++;
  }
  if(compatible>=Math.ceil(total*.5)){
   createSite(rect.w*rect.d>=6?'residential_compound':'neighborhood_block','neighborhood',rect);
  }
 }
 // Enlarge outdoor fillers: an entire garden, park, schoolyard or empty factory
 // plot can span multiple old tiles. This is separate from riverbanks.
 for(const cell of cells){
  if(!cell||cell.siteId||cell.terrain!=='parcel'||cell.kind!=='building')continue;
  const spec=buildingSpec(cell.building);
  if(!spec.outdoor)continue;
  const rect=chooseRect(cell,spec,cell.ring)||{x:cell.x,z:cell.z,w:1,d:1};
  createSite(cell.building,cell.ring,rect);
  for(let z=rect.z;z<rect.z+rect.d;z++)for(let x=rect.x;x<rect.x+rect.w;x++){
   const q=at(x,z);q.terrain='park';q.kind='open';q.building=cell.building;
  }
 }
 // Coherent open-green spaces. Bias neighborhoods and river edges.
 const parkRandom=seededRandom(seed+'|parks-v2');
 const parksByRing={neighborhood:.10,industrial:.065,vertical:.06,capitol:.14};
 for(const cell of cells){
  if(!cell||cell.siteId||cell.essential||cell.terrain!=='parcel'||cell.kind!=='building')continue;
  if(parkRandom()>parksByRing[cell.ring])continue;
  const shape=parkRandom()<.38?[2,2]:[1,2];
  const rect=chooseRect(cell,{tiles:shape},cell.ring);
  if(!rect)continue;
  // Park adjacency should be contiguous and read as a land parcel.
  const type=cell.ring==='industrial'?'vacant_lot':cell.ring==='capitol'?'civic_plaza':'small_park';
  createSite(type,cell.ring,rect);
  for(let z=rect.z;z<rect.z+rect.d;z++)for(let x=rect.x;x<rect.x+rect.w;x++){
   const q=at(x,z);q.terrain='park';q.kind='open';q.building=type;
  }
 }
 // Group nearby houses into distinct blocks. They contain multiple models with
 // generous gardens/alleys and can be explored individually.
 const residential=new Set(['detached_house','rowhouse','boarded_building']);
 const availableResidential=cell=>!!cell&&!cell.siteId&&cell.terrain==='parcel'&&cell.kind==='building'&&cell.ring==='neighborhood'&&residential.has(cell.building);
 for(const cell of cells){
  if(!availableResidential(cell)||rng()>.46)continue;
  const rect=chooseRect(cell,{tiles:[2,2]},'neighborhood');
  if(!rect||rect.w*rect.d<4)continue;
  let allHomes=true;
  for(let z=rect.z;z<rect.z+rect.d;z++)for(let x=rect.x;x<rect.x+rect.w;x++){
   if(!availableResidential(at(x,z)))allHomes=false;
  }
  if(allHomes)createSite('neighborhood_block','neighborhood',rect);
 }
 // Other large filler types attempt their intended 2x1 / 2x2 footprints. Fallback
 // to a smaller parcel if streets, water or other buildings prevent reservation.
 for(const cell of cells){
  if(!cell||cell.siteId||cell.terrain!=='parcel'||cell.kind!=='building')continue;
  const spec=buildingSpec(cell.building);
  const rect=chooseRect(cell,spec,cell.ring)||{x:cell.x,z:cell.z,w:1,d:1};
  createSite(cell.building,cell.ring,rect);
 }
 // Face entrances toward actual connected streets, including streets added
 // after plots were reserved. Large compounds can have a 5–10 m forecourt.
 const doorDirections=[
  {side:'south',dx:0,dz:-1},{side:'north',dx:0,dz:1},
  {side:'west',dx:-1,dz:0},{side:'east',dx:1,dz:0}
 ];
 for(const b of buildingUnits){
  let best=null;
  for(const d of doorDirections){
   let x=b.worldX+d.dx*b.width/2,z=b.worldZ+d.dz*b.depth/2,score=-99;
   for(let step=1;step<=10;step++){
    const xx=x+d.dx*step*5.2,zz=z+d.dz*step*5.2;
    const v=at(Math.round(xx/T+mid),Math.round(zz/T+mid));
    if(!v||v.water)break;
    if(v.terrain==='road'){score=10-step*.8;break}
    if(v.siteId&&v.siteId!==b.siteId)break;
   }
   if(!best||score>best.score)best={...d,score,x,z};
  }
  if(best){
   b.entrance={x:best.x,z:best.z,y:0,side:best.side};
   b.entranceRoadAccess=best.score>-90;
  }
 }
 // Single quality benchmark: only ONE detached house gets the curated
 // architectural interior/facade. It is chosen deterministically and remains
 // near the spawn, while all other houses keep their existing generation.
 const candidateHomes=buildingUnits.filter(b=>b.type==='detached_house'&&b.enterable);
 const spawnX=map.spawn.worldX,spawnZ=map.spawn.worldZ;
 candidateHomes.sort((a,b)=>{
  const sa=sites.find(s=>s.id===a.siteId),sb=sites.find(s=>s.id===b.siteId);
  const score=h=>{
   const site=sites.find(s=>s.id===h.siteId);
   const solo=site?.type==='detached_house'&&site.tilesX===1&&site.tilesZ===1;
   return (solo?2000:0)+(h.width>=13.5&&h.depth>=13.5?350:0)
     +(h.entranceRoadAccess?220:0)
     -Math.hypot(h.worldX-spawnX,h.worldZ-spawnZ)*.45;
  };
  return score(b)-score(a)||a.id.localeCompare(b.id);
 });
 const heroHome=candidateHomes[0];
 if(heroHome){
  const homeSite=sites.find(s=>s.id===heroHome.siteId);
  if(homeSite?.type==='detached_house'&&homeSite.tilesX===1&&homeSite.tilesZ===1){
   // Keep footprint within the original reserved 24m parcel with >=3m clear
   // side margins. Never resize houses inside multi-building compounds.
   heroHome.width=Math.max(heroHome.width,Math.min(homeSite.width*.87,17));
   heroHome.depth=Math.max(heroHome.depth,Math.min(homeSite.depth*.87,17));
   const edge=heroHome.entrance?.side;
   if(edge==='south')heroHome.entrance.z=heroHome.worldZ-heroHome.depth/2;
   if(edge==='north')heroHome.entrance.z=heroHome.worldZ+heroHome.depth/2;
   if(edge==='east')heroHome.entrance.x=heroHome.worldX+heroHome.width/2;
   if(edge==='west')heroHome.entrance.x=heroHome.worldX-heroHome.width/2;
  }
  heroHome.referenceHouse=true;
  heroHome.floors=2;heroHome.basements=1;heroHome.floorHeight=3.65;
  heroHome.height=heroHome.floors*heroHome.floorHeight;
  heroHome.name='REFERENCE HOUSE · 2 FLOORS + CELLAR';
  if(homeSite)homeSite.referenceHouse=true;
 }
  const terrainStats={roads:0,bridge:0,water:0,park:0,open:0,land:0};
 for(const cell of cells){
  if(!cell)continue;
  if(cell.terrain==='road'){terrainStats.roads++;if(cell.bridge)terrainStats.bridge++}
  else if(cell.terrain==='water')terrainStats.water++;
  else if(cell.terrain==='park')terrainStats.park++;
  else if(cell.kind==='open')terrainStats.open++;
  else terrainStats.land++;
 }
 const critical=sites.filter(s=>s.essential);
 if(critical.length!==map.essential.length)throw Error('Lost essential POI while laying out districts');
 const tooSmall=critical.filter(s=>['hospital','factory','warehouse_hub','city_landmark','transit_hub'].includes(s.type)&&s.tilesX*s.tilesZ<4);
 return {
  seed:String(seed),map,diameter:n,tileMeters:T,tiles:cells,sites,buildings:buildingUnits,
  terrainStats,critical,undersizedPOIs:tooSmall.map(s=>({type:s.type,siteId:s.id,area:s.tilesX*s.tilesZ})),
  river:{side,phase},streetOffset,referenceHouseId:heroHome?.id||null,
  getTile(x,z){return at(x,z)},
  getSite(id){return sites.find(s=>s.id===id)||null}
 };
}
