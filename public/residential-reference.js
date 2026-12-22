// Reference residential house v1. All dimensions are meters, player feet at y.
// This single, hand-composed procedural archetype deliberately replaces generic
// residential geometry for ONE QA house per world seed. Room geometry, stairs,
// collision, facade apertures and roof profiles share the same coordinates.
// Playtest 22: curated, traversal-first room plan for the ONE hero house.
// All coordinates are local to the street-facing house (U across, V front/back).
// Center circulation and both stair strips are reserved, never furnished.
// Every furnishing is VISUAL-ONLY; architecture defines collision.
export function referenceHouseRoomSpec(b){
 const side=b.entrance?.side||'south',swap=side==='east'||side==='west';
 const W=swap?b.depth:b.width,D=swap?b.width:b.depth,F=b.floorHeight||3.65;
 const stairW=Math.max(2.55,Math.min(2.95,W*.205));
 const left=-W/2,right=W/2,front=-D/2,back=D/2;
 const west=left+stairW+1.01,east=right-stairW-1.00;
 const centralClear=Math.max(3.35,3.86); // partitions at ±1.93
 // Six LARGE zones across three levels instead of many compartmentalized
 // rooms. The west great room contains both living and kitchen functions;
 // upper level is one loose sleeping loft, not a maze of bedroom walls.
 const rooms=[
  {id:'entry-hall',floor:0,zone:'center',purpose:'full-length unobstructed entry route',clearWidth:centralClear},
  {id:'great-room',floor:0,zone:'west',purpose:'one large open living/kitchen room with wall-only props'},
  {id:'open-flex',floor:0,zone:'east',purpose:'large deliberately empty traversal / combat space'},
  {id:'sleeping-loft',floor:1,zone:'both wings',purpose:'two wall-side beds in one open level'},
  {id:'cellar',floor:-1,zone:'whole basement',purpose:'single open utility volume'},
  {id:'stairwells',floor:'all',zone:'side strips',purpose:'unfurnished continuous stair lanes'}
 ];
 const furnishings=[
  // A furnishing may be seen and scanned but NEVER enters the physics list.
  {room:'living',furniture:'sofa',kind:'fixture',u:west,y:.48,v:front+2.68,w:1.83,h:.96,d:1.22,color:'#81776b'},
  {room:'kitchen',furniture:'kitchenCabinet',kind:'machine',u:west-.18,y:.49,v:back-3.05,w:.94,h:.98,d:1.12,color:'#999386'},
  {room:'kitchen',furniture:'electricStove',kind:'machine',u:west-.18,y:.52,v:back-4.55,w:.93,h:1.04,d:1.02,color:'#8b8a80'},
  {room:'kitchen',furniture:'kitchenFridge',kind:'machine',u:west-.14,y:1.06,v:back-.91,w:.93,h:2.12,d:.97,color:'#7c8984'},
  {room:'bedroom-a',furniture:'doubleBed',kind:'fixture',u:west,y:F+.41,v:back-1.72,w:1.80,h:.82,d:2.02,color:'#a69b8a'},
  {room:'bedroom-a',furniture:'cabinet',kind:'fixture',u:west-.1,y:F+.70,v:back-4.25,w:.92,h:1.40,d:.83,color:'#817b71'},
  {room:'bedroom-b',furniture:'singleBed',kind:'fixture',u:east,y:F+.39,v:front+1.70,w:1.72,h:.78,d:1.90,color:'#b6ab9a'},
  {room:'cellar',furniture:'cabinet',kind:'machine',u:west,y:-F+1.02,v:back-1.18,w:.81,h:2.04,d:.83,color:'#677b77'}
 ];
 const reserved={
  centralHall:{uMin:-centralClear/2,uMax:centralClear/2,vMin:front+.5,vMax:back-.5},
  frontDoor:{uMin:-1.425,uMax:1.425,vMin:front-1.1,vMax:front+2.6},
  upstairs:{uMin:right-stairW-.25,uMax:right+.15,vMin:front+1.65,vMax:back-1.65},
  basement:{uMin:left-.15,uMax:left+stairW+.25,vMin:front+1.65,vMax:back-1.65}
 };
 return {W,D,F,side,rooms,furnishings,reserved,
  decorativeCollision:false,roomsMostlyOpen:true,requestedClearHall:centralClear,
  decorativeLayers:['dust','scuffs','socks','paper','floor-wear','water-stains']};
}

export function makeReferenceHouse(b){
 const side=b.entrance?.side||'south';
 const swap=side==='east'||side==='west';
 const W=swap?b.depth:b.width,D=swap?b.width:b.depth;
 const X=b.worldX,Z=b.worldZ,F=b.floorHeight||3.65,N=2,H=N*F;
 const left=-W/2,right=W/2,front=-D/2,back=D/2;
 const stairW=Math.max(2.55,Math.min(2.95,W*.205)),halfHall=1.65;
 const upperU=right-stairW/2,basementU=left+stairW/2;
 const stairFront=front+2.1,stairBack=back-2.1;
 const parts=[],colliders=[],platforms=[],ramps=[],lights=[],markers=[];
 const tones={plaster:'#a5a498',aged:'#84887e',lower:'#6d7873',paint:'#b3afa1',
  timber:'#8a755b',wood:'#74695b',dark:'#3c4749',brass:'#b9a07b',
  floor:'#79766c',attic:'#495359',tile:'#717b78',basement:'#444b4a',
  glazing:'#536b75',linen:'#c6bba9',moss:'#526657',light:'#f7d49e'};
 const toWorld=(u,v)=>{
  if(side==='south')return {x:X+u,z:Z+v};
  if(side==='north')return {x:X-u,z:Z-v};
  if(side==='east')return {x:X-v,z:Z+u};
  return {x:X+v,z:Z-u};
 };
 function box(kind,u,y,v,w,h,d,color=tones.plaster,solid=false,extra={}){
  if(w<.075||h<.075||d<.075)return null;
  const p=toWorld(u,v),bw=swap?d:w,bd=swap?w:d;
  const part={kind,x:p.x,y,z:p.z,w:bw,h,d:bd,color,...extra};
  parts.push(part);
  if(solid)colliders.push({x:p.x,z:p.z,w:bw,d:bd,yMin:y-h/2,h:y+h/2,
   buildingId:b.id,kind:'house-solid'});
  return part;
 }
 function slab(u,v,w,d,y,kind='floor',color=tones.floor){
  box(kind,u,y-.12,v,w,.24,d,color);
  const p=toWorld(u,v);
  platforms.push({x:p.x,z:p.z,w:swap?d:w,d:swap?w:d,y,thickness:.24,buildingId:b.id});
 }
 function ramp(u,v0,v1,y0,y1,width,kind='stair'){
  const p0=toWorld(u,v0),p1=toWorld(u,v1);
  const r={axis:swap?'x':'z',x:(p0.x+p1.x)/2,z:(p0.z+p1.z)/2,
   coord0:swap?p0.x:p0.z,coord1:swap?p1.x:p1.z,cross:swap?p0.z:p0.x,
   width,minZ:Math.min(p0.z,p1.z),maxZ:Math.max(p0.z,p1.z),
   y0,y1,buildingId:b.id,kind,roof:kind==='roof'};
  ramps.push(r);
  return r;
 }
 function wallU(u,level,v0,v1,gaps=[],color=tones.paint){
  let cursor=v0;const bottom=level*F,top=bottom+F;
  for(const [gc,gw] of [...gaps].sort((a,b)=>a[0]-b[0])){
   const a=Math.max(cursor,gc-gw/2),c=Math.min(v1,gc+gw/2);
   if(a>cursor+.06)box('partition',u,bottom+F/2,(cursor+a)/2,.20,F,a-cursor,color,true);
   if(c>a+.06){
    box('beam',u,bottom+3.05,(a+c)/2,.22,F-3.05,c-a,tones.wood,true);
    for(const edge of [a,c])box('trim',u,bottom+1.43,edge,.31,2.86,.12,tones.timber);
    cursor=c;
   }
  }
  if(v1>cursor+.06)box('partition',u,bottom+F/2,(cursor+v1)/2,.20,F,v1-cursor,color,true);
 }
 function wallV(v,level,u0,u1,gaps=[],color=tones.paint){
  let cursor=u0;const bottom=level*F;
  for(const [gc,gw] of [...gaps].sort((a,b)=>a[0]-b[0])){
   const a=Math.max(cursor,gc-gw/2),c=Math.min(u1,gc+gw/2);
   if(a>cursor+.06)box('partition',(cursor+a)/2,bottom+F/2,v,a-cursor,F,.20,color,true);
   if(c>a+.06){
    box('beam',(a+c)/2,bottom+3.04,v,c-a,F-3.04,.22,tones.wood,true);
    for(const edge of [a,c])box('trim',edge,bottom+1.43,v,.13,2.86,.31,tones.timber);
    cursor=c;
   }
  }
  if(u1>cursor+.06)box('partition',(cursor+u1)/2,bottom+F/2,v,u1-cursor,F,.20,color,true);
 }
 // Perimeter apertures are true geometry gaps. Entry is never blocked by a
 // decorative fake door; glazing has corresponding thin collision volumes.
 function outerV(v,level,isFront){
  const base=level*F,color=level<0?tones.lower:tones.plaster,open=[];
  if(level===0&&isFront)open.push({u:0,w:2.85,low:0,high:3,type:'door'});
  if(level>=0){
   for(const u of [-W*.30,W*.30]){
    if(level===0&&isFront&&Math.abs(u)<2.1)continue;
    open.push({u,w:1.65,low:level===0?1.04:.98,high:2.55,type:'glass'});
   }
  }
  let cursor=left;
  for(const aperture of open.sort((a,b)=>a.u-b.u)){
   const a=Math.max(cursor,aperture.u-aperture.w/2),c=Math.min(right,aperture.u+aperture.w/2);
   if(c<a+.1)continue;
   if(a>cursor+.06)box('wall',(cursor+a)/2,base+F/2,v,a-cursor,F,.26,color,true);
   if(aperture.low>.05)box('wall',(a+c)/2,base+aperture.low/2,v,c-a,aperture.low,.26,color,true);
   const headerHeight=F-aperture.high;
   if(headerHeight>.05)box('lintel',(a+c)/2,base+aperture.high+headerHeight/2,v,c-a,headerHeight,.26,color,true);
   if(aperture.type==='glass'){
    box('window',(a+c)/2,base+(aperture.low+aperture.high)/2,v,c-a,
     aperture.high-aperture.low,.105,tones.glazing,true);
    for(const edge of [a,c])box('window-frame',edge,base+(aperture.low+aperture.high)/2,v,.12,aperture.high-aperture.low+.22,.28,tones.timber);
    for(const h of [aperture.low,aperture.high])box('window-frame',(a+c)/2,base+h,v,c-a+.18,.12,.28,tones.timber);
    box('trim',(a+c)/2,base+aperture.low-.13,v+(isFront?-.14:.14),c-a+.35,.16,.46,tones.wood);
   }else{
    box('trim',(a+c)/2,base+3.04,v,c-a+.40,.13,.43,tones.wood);
    for(const edge of [a,c])box('trim',edge,base+1.50,v,.17,3.0,.42,tones.timber);
    // Open 90-degree door leaf: visible and collidable, but outside the
    // central player's 2.85m wide approach corridor.
    box('door',a+.14,base+1.41,v+.88,.16,2.79,1.69,tones.timber,true);
    box('metal',a+.20,base+1.41,v+1.45,.19,.09,.16,tones.brass);
   }
   cursor=c;
  }
  if(right>cursor+.05)box('wall',(cursor+right)/2,base+F/2,v,right-cursor,F,.26,color,true);
 }
 function outerU(u,level){
  const base=level*F,color=level<0?tones.lower:tones.plaster;
  const opens=level>=0?[{v:-D*.23,w:1.60},{v:D*.27,w:1.60}]:[];
  let cursor=front;
  for(const o of opens){
   const a=Math.max(cursor,o.v-o.w/2),c=Math.min(back,o.v+o.w/2);
   if(a>cursor+.06)box('wall',u,base+F/2,(cursor+a)/2,.26,F,a-cursor,color,true);
   box('wall',u,base+.57,(a+c)/2,.26,1.14,c-a,color,true);
   box('lintel',u,base+3.06,(a+c)/2,.26,F-2.56,c-a,color,true);
   box('window',u,base+1.86,(a+c)/2,.11,1.42,c-a,tones.glazing,true);
   for(const z of [a,c])box('window-frame',u,base+1.86,z,.30,1.66,.13,tones.timber);
   box('trim',u,base+1.07,(a+c)/2,.43,.15,c-a+.28,tones.wood);
   cursor=c;
  }
  if(back>cursor+.05)box('wall',u,base+F/2,(cursor+back)/2,.26,F,back-cursor,color,true);
 }
 for(let level=-1;level<N;level++){
  outerV(front,level,true);outerV(back,level,false);
  outerU(left,level);outerU(right,level);
 }
 // A continuous central floor, with physical stair wells on opposite sides.
 // Every opening has a navigable ramp or a guarded edge; no arbitrary holes.
 const coreLeft=left+stairW,coreRight=right-stairW;
 for(let level=-1;level<N;level++){
  const y=level*F,color=level<0?tones.basement:level===0?tones.floor:tones.wood;
  slab(0,0,coreRight-coreLeft,D-.48,y,'floor',color);
  // Left strip contains basement descent, opening in ground slab only.
  if(level===1)slab(left+stairW/2,0,stairW,D-.54,y,'floor',tones.wood);
  else if(level===0)slab(left+stairW/2,front+1.0,stairW,2.0,y,'landing',tones.floor);
  else slab(left+stairW/2,back-1.0,stairW,2.0,y,'landing',tones.basement);
  // Right strip contains upper stairs, with access landings on both levels.
  if(level===-1)slab(right-stairW/2,0,stairW,D-.5,y,'floor',tones.basement);
  else if(level===0)slab(right-stairW/2,front+1.0,stairW,2.0,y,'landing',tones.floor);
  else slab(right-stairW/2,back-1.0,stairW,2.0,y,'landing',tones.wood);
  // Rug runners and tile threshold zones; they do not alter collisions.
  box('rug',0,y+.015,front+D*.24,3.05,.035,Math.min(D*.36,5.2),
   level===0?'#67584a':level<0?'#535856':'#697267');
 }
 const plankCount=7;
 // Up to bedrooms: ground (front) to upper landing (back).
 ramp(upperU,stairFront,stairBack,0,F,stairW-.30,'upstairs');
 // Down to basement: ground (front) to cellar (back).
 ramp(basementU,stairFront,stairBack,0,-F,stairW-.30,'cellar');
 for(const {u,direction,label} of [
  {u:upperU,direction:1,label:'upstairs'},
  {u:basementU,direction:-1,label:'cellar'}
 ]){
  const steps=16,span=stairBack-stairFront;
  for(let i=0;i<steps;i++){
   const z=stairFront+(i+.5)*span/steps,y=direction*F*((i+.5)/steps);
   box('stair',u,y-.065,z,stairW-.31,.13,span/steps+.03,i%3?'#918476':'#786e65');
   box('trim',u-stairW*.42,y+.14,z,.09,.28,.17,tones.wood);
  }
  // Rails flank both runs but never block the 2.5m clear stair lane.
  for(const edge of [-1,1]){
   const uu=u+edge*(stairW*.51);
   for(let i=0;i<5;i++){
    const t=i/4,z=stairFront+t*span,y=direction*F*t;
    box('rail',uu,y+.53,z,.095,1.06,.095,tones.wood,true);
   }
   for(let i=0;i<steps;i++){
    const t=(i+.5)/steps,z=stairFront+t*span,y=direction*F*t;
    box('rail',uu,y+1.08,z,.12,.14,span/steps+.08,tones.timber,true);
   }
  }
 }
 // Upper landing gate; physically open so the player can walk from the final
 // stair ramp to the bedroom corridor without jumping over a ghost floor.
 for(let level=0;level<N;level++){
  // Living/kitchen on ground, bedrooms above, one central hallway.
  wallU(-halfHall-.28,level,front+.62,back-.62,
   [[front+D*.31,2.22],[front+D*.70,2.18]],tones.aged);
  wallU(halfHall+.28,level,front+.62,back-.62,
   [[front+D*.31,2.22],[front+D*.71,2.18]],tones.aged);
  // No mid-room walls: each wing is a single generous contiguous space.
 }
 // Basement is ONE open volume; no mid-cellar divider.
 // One composed furnishing plan, shared with room QA, replaces the old
 // scatter of physical boxes. No movable household prop is a collider.
 const roomSpec=referenceHouseRoomSpec(b);
 for(const item of roomSpec.furnishings){
  box(item.kind,item.u,item.y,item.v,item.w,item.h,item.d,item.color,false,
   {furniture:item.furniture,room:item.room,decorative:true});
 }
 // Architectural utilities are thin and perimeter-mounted, with NO collision.
 box('tile',left+stairW+.20,1.49,back-D*.27,.12,.82,3.8,'#b2b1a5');
 box('wood',left+stairW+.23,1.98,back-D*.27,.24,.13,3.2,'#aaa394');
 box('pipe',left+.39,-F+2.78,0,.14,.16,D-1.0,'#9a927f');
 for(let i=0;i<5;i++){
  const v=front+2.45+i*2.25;
  box('beam',0,F- .32,v,coreRight-coreLeft,.25,.17,tones.timber);
  box('beam',0,2*F-.32,v,coreRight-coreLeft,.24,.17,tones.timber);
 }
 for(const level of [-1,0,1]){
  for(const v of [front+D*.25,front+D*.74]){
   box('light',0,level*F+F-.26,v,1.12,.12,.36,
    level<0?'#b5e4d4':tones.light);
   lights.push({x:toWorld(0,v).x,z:toWorld(0,v).z,y:level*F+F-.44,
    color:level<0?0xaddfce:0xffd8a7,intensity:level<0?.84:1.06,distance:11});
  }
 }
 // Porch structure must be physical, not a decorative mesh a player can
 // dash or jump through. The openings remain 2.85m wide and 3m high.
 for(const [u,y,v,w,h,d] of [
  [0,3.25,front-1.25,5.4,.22,2.85],
  [-2.40,1.48,front-2.23,.20,2.93,.20],
  [ 2.40,1.48,front-2.23,.20,2.93,.20]
 ]){
  const q=toWorld(u,v),rw=swap?d:w,rd=swap?w:d;
  colliders.push({x:q.x,z:q.z,w:rw,d:rd,yMin:y-h/2,h:y+h/2,
   buildingId:b.id,kind:'porch'});
 }
 // Sparse architectural detail, never clutter across walking paths.
 // Laundry, paper scraps, water staining and floor wear are painted into
 // transparent material overlays (house-floor-detail.js), not 3D obstacles.
 for(const level of [-1,0,1]){
  const floorY=level*F;
  for(const v of [front+.35,back-.35]){
   box('wood',0,floorY+.13,v,coreRight-coreLeft-.6,.16,.11,
    level<0?'#747a73':'#a19c8c');
  }
 }
 // Low-profile living-room radiator stays against the outer wall.
 box('metal',right-stairW-.30,.58,back-1.14,.15,1.02,1.12,'#848e87');
 // Two shallow trim strips imply a kitchen backsplash without piled props.
 box('tile',left+stairW+.17,1.58,back-2.30,.10,.42,2.10,'#9ca7a1');
 // Cellar pipes run on the wall and ceiling, leaving its full floor free.
 box('pipe',left+.40,-F+2.82,0,.17,.18,D-1.05,'#968a74');
 box('pipe',0,-.52,back-1.13,coreRight-coreLeft-.4,.18,.17,'#697871');
 // Exterior chimney physically extends through the gable; the shell's roof is
 // shared with the dedicated facade so jumping onto it cannot ignore the model.
 const rise=Math.min(2.8,1.1+D*.11),roofHalf=D/2+.54;
 for(const [v0,v1,y0,y1] of [
  [-roofHalf,0,H,H+rise],[0,roofHalf,H+rise,H]
 ])ramp(0,v0,v1,y0,y1,W+.9,'roof');
 slab(0,0,W-.35,D-.35,H,'roof',tones.attic);
 const chimneyV=back-D*.21,chimneyU=W*.27;
 box('chimney',chimneyU,H+1.3,chimneyV,.84,2.6,.92,'#8d8070',true);
 // Gable end walls are at LEFT/RIGHT because roof pitch rises along V.
 // Trim courses follow that same physical roof axis. No perpendicular fake
 // triangular end that disagrees with the walkable roof ramps.
 for(const u of [left-.14,right+.14])for(let step=0;step<5;step++){
  const t=step/5;
  box('trim',u,H+rise*t+.15,0,.19,.11,D*(1-t)+.4,tones.timber);
 }
 const roof={rise,half:roofHalf,center:H,chimneyU,chimneyV};
 return {buildingId:b.id,parts,colliders,platforms,ramps,lights,markers,
  floors:N,basements:1,roomSpec,door:{...b.entrance},bounds:{minX:X-b.width/2,maxX:X+b.width/2,
   minZ:Z-b.depth/2,maxZ:Z+b.depth/2},roofHeight:H,roof,
  house:true,reference:true,orientation:side};
}

// Coordinates in returned plan are shared by both rendering and collision.
// Facade parts are independent detailed/instanced geometry only.
export function makeReferenceHouseExterior(b){
 const side=b.entrance?.side||'south',swap=side==='east'||side==='west';
 const W=swap?b.depth:b.width,D=swap?b.width:b.depth,F=b.floorHeight||3.65;
 const H=2*F,left=-W/2,right=W/2,front=-D/2,back=D/2;
 const output={masonry:[],siding:[],metal:[],glass:[],light:[],roof:[],accent:[]};
 const toWorld=(u,v)=>{
  if(side==='south')return{x:b.worldX+u,z:b.worldZ+v};
  if(side==='north')return{x:b.worldX-u,z:b.worldZ-v};
  if(side==='east')return{x:b.worldX-v,z:b.worldZ+u};
  return{x:b.worldX+v,z:b.worldZ-u};
 };
 function part(type,u,y,v,w,h,d,color,rx=0,ry=0,rz=0){
  const p=toWorld(u,v);
  output[type].push({x:p.x,z:p.z,y,w:swap?d:w,d:swap?w:d,h,color,rx,ry,rz});
 }
 const plankColors=['#a4a597','#959c94','#a4a18f','#818b83'];
 // Sideboard courses are physically cut around the TRUE wall openings.
 // Full-width decorative slats used to cross doors and glazing in earlier
 // builds, visually hiding a door that was traversable by the physics engine.
 function intervals(min,max,holes){
  let at=min;const result=[];
  for(const [a,b] of holes.sort((x,y)=>x[0]-y[0])){
   const from=Math.max(at,Math.min(max,a)),to=Math.min(max,Math.max(at,b));
   if(from>at+.12)result.push([at,from]);
   if(to>at)at=to;
  }
  if(max>at+.12)result.push([at,max]);
  return result;
 }
 for(let level=0;level<2;level++){
  const base=level*F;
  for(let i=1;i<=11;i++){
   const y=base+i*F/12,relative=y-base,shade=plankColors[(i+level)%4];
   for(const isFront of [true,false]){
    const v=isFront?front-.17:back+.17,holes=[];
    if(isFront&&level===0&&relative<3.03)holes.push([-1.49,1.49]);
    if(relative>=.97&&relative<=2.61){
     for(const center of [-W*.30,W*.30])holes.push([center-.86,center+.86]);
    }
    for(const [a,c] of intervals(left-.11,right+.11,holes))
     part('siding',(a+c)/2,y,v,c-a,.082,.16,shade);
   }
  }
  for(const u of [left-.16,right+.16])for(let i=1;i<=13;i++){
   const y=base+i*F/14,relative=y-base,holes=[];
   if(relative>=1.1&&relative<=2.61){
    for(const center of [-D*.23,D*.27])holes.push([center-.85,center+.85]);
   }
   for(const [a,c] of intervals(front-.10,back+.10,holes))
    part('siding',u,y,(a+c)/2,.16,.072,c-a,plankColors[(i+level)%4]);
  }
 }
 // Exposed coursed brick-and-stone foundation beneath the walls.
 for(let i=0;i<4;i++){
  const v=i%2?back+.30:front-.30;
  part('masonry',0,.18+i*.13,v,W+.5,.19,.30,i%2?'#786d61':'#706a5f');
  const u=i%2?right+.30:left-.30;
  part('masonry',u,.18+i*.13,0,.30,.19,D+.4,'#797164');
 }
 for(const u of [left,right])for(const v of [front,back]){
  part('metal',u,3.7,v,.20,7.36,.20,'#6c746c');
  part('masonry',u,.65,v,.42,1.26,.42,'#8f8174');
 }
 const rise=Math.min(2.8,1.1+D*.11),half=D/2+.54,length=Math.hypot(half,rise);
 const theta=Math.atan(rise/half);
 for(const sign of [-1,1]){
  const v=sign*half*.5;
  let rx=0,rz=0;
  if(side==='south')rx=sign*theta;
  if(side==='north')rx=-sign*theta;
  if(side==='east')rz=sign*theta;
  if(side==='west')rz=-sign*theta;
  part('roof',0,H+rise/2,v,W+1.8,.23,length,
   (b.variant%2)?'#444f54':'#535a59',rx,0,rz);
  part('metal',0,H+.09,sign*(half+.21),W+1.8,.18,.22,'#9b9b8c');
  part('metal',0,H+rise+.06,0,W+1.35,.17,.24,'#b5ac94');
 }
 // Roofing shingles: dark, thin lines follow the roof's actual pitch, not
 // fake horizontal planes. Each strip is a tiny geometric course.
 const courses=5;
 for(const sign of [-1,1])for(let i=0;i<courses;i++){
  const t=(i+.5)/courses,v=sign*(half*t),y=H+rise*(1-t)+.14;
  part('roof',0,y,v,W+1.66,.05,.16,i%2?'#73736a':'#5e6562');
 }
 // Porch / entry front aligned with the real portal on all four orientations.
 const canopyV=front-1.25;
 part('roof',0,3.25,canopyV,5.4,.22,2.85,'#73766a');
 for(const u of [-2.40,2.40]){
  part('masonry',u,1.48,front-2.23,.20,2.93,.20,'#a3a497');
  part('masonry',u,.18,front-2.23,.56,.36,.56,'#7a7770');
 }
 part('masonry',0,.11,front-1.22,5.4,.22,2.85,'#847967');
 for(let i=0;i<3;i++)part('masonry',0,.08+i*.10,front-2.75-i*.26,4.20-i*.23,.15,.28,'#999181');
 part('light',0,3.78,front-.26,1.1,.36,.2,'#d5bd90');
 part('accent',0,3.67,front-.43,3.05,.16,.22,'#7a8b86');
 // Working front door is modeled swung open inside, with a warm jamb and lock.
 part('metal',-1.4,1.5,front-.16,.20,2.88,.28,'#756e64');
 part('metal',1.4,1.5,front-.16,.20,2.88,.28,'#756e64');
 // Downpipes, gutters and vent cast real silhouettes.
 for(const u of [-W*.40,W*.40]){
  part('metal',u,H*.53,front-.35,.14,H+.2,.17,'#596970');
  part('metal',u,H+.24,front-.30,.26,.22,.40,'#89928d');
 }
 for(const v of [-D*.17,D*.22]){
  part('metal',right+.36,3.2,v,.30,3.9,.22,'#68797a');
  part('metal',right+.44,5.18,v,.43,.24,.30,'#a5a18e');
 }
 part('metal',W*.27,H+1.3,D*.29,.94,2.6,1.02,'#8d8177');
 part('metal',W*.27,H+2.68,D*.29,1.17,.17,1.22,'#aa9d8a');
 // Aged exterior walkway and garden boundaries: not structural navigation
 // blockers. Path lines form a readable route from roadside to door.
 for(let i=0;i<4;i++)part('masonry',0,.055,front-2.6-i*.60,2.0,.11,.47,i%2?'#888c81':'#9b998c');
 // Vegetation and debris turn a perfect cuboid parcel into an inhabited house.
 for(const u of [-W*.39,W*.37])for(const v of [front-2.25,back+1.0]){
  part('masonry',u,.35,v,1.25,.7,1.1,'#696e5d');
  part('accent',u,1.05,v,1.6,1.3,1.5,'#465f4d');
  part('accent',u,1.45,v,1.15,1.1,1.15,'#557351');
 }
 // Reference-house visual language: weathered cedar clapboard, aged metal,
 // lintel projections, offset shutters, downspouts and personalized porch.
 // This is all subgeometry of the hero prefab, so it is never blindly copied
 // to hundreds of unloaded district lots.
 const shutters=['#5b6f68','#53635d','#66726b','#778074'];
 for(let floor=0;floor<2;floor++)for(const face of [-1,1]){
  const y=floor*F+1.8,u=face*W*.30;
  for(const v of [front-.30,back+.30]){
   const outside=face*1.14;
   part('metal',u+outside,y,v,.48,1.65,.10,shutters[(floor+face+3)%4]);
   for(let j=0;j<7;j++)part('siding',u+outside,y-.64+j*.195,v-.045,.41,.07,.065,'#7c8981');
   part('metal',u+outside,y- .82,v,.52,.09,.18,'#999688');
   part('metal',u+outside,y+ .83,v,.52,.09,.18,'#999688');
  }
 }
 // Second-storey structural sill belt and geometric stormwater drip edge.
 for(const v of [front-.24,back+.24]){
  part('metal',0,F+.08,v,W+.55,.16,.36,'#827f74');
  part('masonry',0,F-.07,v,W+.65,.14,.39,'#9f9b8d');
 }
 for(const u of [left-.25,right+.25]){
  part('metal',u,F+.08,0,.36,.16,D+.32,'#777e77');
  // Drainpipe outlets extend away from occupied doors.
  for(const v of [front+.55,back-.45]){
   part('metal',u,.52,v,.17,.85,.17,'#6e7772');
   part('metal',u,.12,v+.24,.15,.16,.52,'#6f7e74');
  }
 }
 // Porch lamp housings and entry numbering complement, rather than occlude,
 // the true 3.0m-high doorway.
 for(const u of [-1.92,1.92]){
  part('metal',u,2.52,front-.52,.23,.45,.28,'#5e6664');
  part('light',u,2.50,front-.69,.18,.30,.16,'#f0d3a1');
  part('metal',u,2.73,front-.53,.35,.09,.38,'#9b9687');
 }
 part('metal',2.17,1.48,front-.49,.54,.61,.12,'#625f56');
 part('accent',2.17,1.48,front-.57,.37,.13,.09,'#d3c2a2');
 // Broken landscaping and a shallow raised planter, offset from the walkway.
 for(const u of [-3.60,3.60]){
  part('masonry',u,.35,front-2.5,1.05,.70,1.15,'#807668');
  part('accent',u,1.06,front-2.5,1.30,.79,1.24,'#5d7058');
  for(let j=0;j<3;j++){
   const v=front-2.85+j*.34;
   part('accent',u+(j-1)*.20,1.52,v,.32,.93,.37,j%2?'#6b8064':'#506b58');
  }
 }
 // Extra slate ridge courses are visible from near-camera roof inspections;
 // each one follows the roof ridge rather than crossing the playable slope.
 for(let j=0;j<10;j++){
  const u=left+.72+(j+.5)*(W-1.44)/10;
  part('roof',u,H+rise+.12,0,(W-1.44)/10-.035,.14,.40,'#68706c');
 }
 return output;
}

// Solid, non-rectangular gable infill. Converted into real triangular meshes by
// world-scene.js. Roof and physics elevations share the exact same rise formula.
export function referenceGableTriangles(b){
 if(!b.referenceHouse)return [];
 const side=b.entrance?.side||'south',swap=side==='east'||side==='west';
 const W=swap?b.depth:b.width,D=swap?b.width:b.depth;
 const H=2*(b.floorHeight||3.65),rise=Math.min(2.8,1.1+D*.11);
 const toWorld=(u,v)=>{
  if(side==='south')return{x:b.worldX+u,z:b.worldZ+v};
  if(side==='north')return{x:b.worldX-u,z:b.worldZ-v};
  if(side==='east')return{x:b.worldX-v,z:b.worldZ+u};
  return{x:b.worldX+v,z:b.worldZ-u};
 };
 return [-W/2-.14,W/2+.14].map(u=>{
  // The ridge runs along local U; roof slopes from front/back toward V=0.
  // A gable is therefore a V-axis triangle on the U-min/U-max end wall.
  const front=toWorld(u,-D/2),back=toWorld(u,D/2),tip=toWorld(u,0);
  return [
   {x:front.x,y:H,z:front.z,u:0,v:0},
   {x:back.x,y:H,z:back.z,u:1,v:0},
   {x:tip.x,y:H+rise,z:tip.z,u:.5,v:1}
  ];
 });
}
