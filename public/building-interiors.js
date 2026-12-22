import {makeReferenceHouse} from './residential-reference.js';
// A testable, renderer-agnostic collision + mesh description for enterable
// low-poly buildings. Geometry is simple PS1-era/abandoned-industrial blockout,
// not copied game assets. Every building has a ground entrance. Multi-storey
// buildings have climbable switchback ramps; some have a basement level.
export function createInteriorPlan(b){
 if(b?.referenceHouse)return makeReferenceHouse(b);
 if(!b||b.width<7||b.depth<8)throw Error('Interior requires a reasonably sized building');
 const parts=[],colliders=[],platforms=[],ramps=[];
 const W=b.width,D=b.depth,F=b.floorHeight||3.55,N=b.floors||1;
 const minX=b.worldX-W/2,maxX=b.worldX+W/2,minZ=b.worldZ-D/2,maxZ=b.worldZ+D/2;
 const hasStair=N>1||!!b.basements,stairWidth=hasStair?Math.min(4.8,Math.max(2.8,W*.27)):0;
 const mainRight=maxX-stairWidth,wall=.32,door=Math.min(3.7,W*.30);
 const portal=b.entrance?.side||'south';
 function piece(kind,x,y,z,w,h,d,color='#7c827f',solid=false,metadata=null){
  if(w<.08||h<.08||d<.08)return;
  const part={kind,x,y,z,w,h,d,color,...metadata};
  parts.push(part);
  if(solid)colliders.push({x,z,w,d,h:y+h/2,yMin:y-h/2,kind:'wall',buildingId:b.id});
  return part;
 }
 function platform(x,z,w,d,y,kind='floor',color='#777b73'){
  piece(kind,x,y-.11,z,w,.22,d,color);
  platforms.push({x,z,w,d,y,buildingId:b.id});
 }
 function wallSides(level){
  const baseY=level*F,y=baseY+F*.5,wallColor=level<0?'#515d60':b.color;
  const portal=b.entrance?.side||'south';
  const door=Math.min(b.style==='industrial'?5:3.7,W*.30);
  // Module-based exterior facades with REAL openings, not dark rectangles
  // drawn over solid walls. Open doorways and glass-filled window apertures
  // use the same colliders as their visible counterparts.
  function facadeZ(z,face){
   const openings=[];
   if(level===0&&portal===face)openings.push({center:b.worldX,width:door,low:0,high:2.83,type:'door'});
   if(level>=0){
    const count=Math.min(5,Math.max(1,Math.floor(W/6)));
    for(let i=0;i<count;i++){
     const center=minX+(i+.5)*W/count;
     if(level===0&&Math.abs(center-b.worldX)<door*.75)continue;
     openings.push({center,width:Math.min(1.54,W/count*.40),low:1.08,high:2.46,type:'glass'});
    }
   }
   openings.sort((a,b)=>a.center-b.center);
   let cursor=minX;
   for(const o of openings){
    const left=Math.max(cursor,o.center-o.width*.5),right=Math.min(maxX,o.center+o.width*.5);
    if(right-left<.20)continue;
    if(left-cursor>.05)piece('wall',(cursor+left)*.5,y,z,left-cursor,F,wall,wallColor,true);
    if(o.low>.05)piece('wall',(left+right)*.5,baseY+o.low*.5,z,right-left,o.low,wall,wallColor,true);
    if(F-o.high>.05)piece('lintel',(left+right)*.5,baseY+(o.high+F)*.5,z,right-left,F-o.high,wall,wallColor,true);
    if(o.type==='glass'){
     // Occupied, breakable window locations need actual thin glass colliders.
     piece('window',(left+right)*.5,baseY+(o.low+o.high)*.5,z,right-left,o.high-o.low,.12,
       (level+iSafe(o.center))%3?'#546a71':'#7c8884',true);
     piece('window-frame',(left+right)*.5,baseY+o.low,z,right-left+.24,.10,.25,'#a3a296');
     piece('window-frame',(left+right)*.5,baseY+o.high,z,right-left+.25,.10,.25,'#a3a296');
    }
    cursor=right;
   }
   if(maxX-cursor>.05)piece('wall',(cursor+maxX)*.5,y,z,maxX-cursor,F,wall,wallColor,true);
  }
  function iSafe(value){return Math.round(value*10)}
  facadeZ(minZ,'south');facadeZ(maxZ,'north');
  // Side facades: physical entrance apertures on street-facing east/west side.
  const sideDoor=level===0?Math.min(3.8,D*.31):0;
  function sideWall(x,side){
   if(portal===side&&sideDoor){
    const segment=(D-sideDoor)/2;
    piece('wall',x,y,minZ+segment/2,wall,F,segment,wallColor,true);
    piece('wall',x,y,maxZ-segment/2,wall,F,segment,wallColor,true);
    piece('lintel',x,baseY+(2.83+F)*.5,b.worldZ,wall,F-2.83,sideDoor,wallColor,true);
   }else piece('wall',x,y,b.worldZ,wall,F,D,wallColor,true);
  }
  sideWall(minX,'west');sideWall(maxX,'east');
  if(level===0){
   const xf=portal==='east'?maxX:portal==='west'?minX:b.worldX;
   const zf=portal==='south'?minZ:portal==='north'?maxZ:b.worldZ;
   const alongZ=portal==='east'||portal==='west';
   piece('trim',xf,F-.1,zf,alongZ?.32:door+.4,.27,alongZ?sideDoor+.4:.32,'#bcb28c');
   for(const sign of [-1,1]){
    const px=alongZ?xf:xf+sign*door/2,pz=alongZ?zf+sign*sideDoor/2:zf;
    piece('trim',px,1.47,pz,alongZ?.24:.24,2.94,alongZ?.24:.24,'#8f947b');
   }
   piece('sign',xf,F+.46,zf,alongZ?.17:Math.min(W*.6,5.5),.54,alongZ?Math.min(D*.6,5.5):.17,'#9cbeb6');
  }
 }
 for(let level=0;level<N;level++)wallSides(level);
 if(b.basements)wallSides(-1);
 // Ground level floor is divided between main rooms and the open staircase.
 for(let level=b.basements?-1:0;level<N;level++){
  const y=level*F;
  const color=level<0?'#454e50':level===0?'#5d645e':'#717773';
  if(hasStair){
   const mainWidth=W-stairWidth+.16;
   platform(minX+mainWidth/2,b.worldZ,mainWidth,D-.65,y,'floor',color);
   // Ramps alternate directions. The end landings connect the stair strip to
   // the main floor with no visible vertical teleportation or elevator logic.
   platform(maxX-stairWidth/2,minZ+2.5,stairWidth+.25,5,y,'landing',color);
   platform(maxX-stairWidth/2,maxZ-2.5,stairWidth+.25,5,y,'landing',color);
  }else platform(b.worldX,b.worldZ,W-.6,D-.6,y,'floor',color);
 }
 // One-level switchbacks; basement ramp ascends to ground.
 for(let from=b.basements?-1:0;from<N;from++){
  const span=D-7.2;
  if(span<3.5)continue;
  const clockwise=(from+1)%2===0;
  const zStart=b.worldZ+(clockwise?span/2:-span/2);
  const zEnd=b.worldZ+(clockwise?-span/2:span/2);
  const rise=F,deltaZ=zEnd-zStart;
  const yawSlope=-Math.atan(rise/deltaZ);
  const length=Math.hypot(deltaZ,rise);
  const x=maxX-stairWidth/2;
  const lowY=from*F,highY=(from+1)*F;
  piece('ramp',x,(lowY+highY)/2,(zStart+zEnd)/2,
   stairWidth-.45,.28,length,'#9a9786',false,{rx:yawSlope});
  ramps.push({x,z0:zStart,z1:zEnd,width:stairWidth-.4,minZ:Math.min(zStart,zEnd),maxZ:Math.max(zStart,zEnd),
   y0:lowY,y1:highY,buildingId:b.id});
 }
 // Top floor and roof access; roof is physically traversable.
 if(hasStair){
  const mainWidth=W-stairWidth+.16;
  platform(minX+mainWidth/2,b.worldZ,mainWidth+.3,D+.45,N*F,'roof','#4b5556');
  platform(maxX-stairWidth/2,minZ+2.5,stairWidth+.25,5,N*F,'roof','#4b5556');
  platform(maxX-stairWidth/2,maxZ-2.5,stairWidth+.25,5,N*F,'roof','#4b5556');
 }else platform(b.worldX,b.worldZ,W+.45,D+.45,N*F,'roof','#4b5556');
 // Interior divisions with readable door apertures; these are *real* colliders.
 const roomsPerFloor=b.style==='industrial'?0:b.style==='medical'?Math.min(4,Math.max(2,Math.floor(D/10))):W>=20?2:1;
 for(let level=0;level<N;level++){
  const innerW=hasStair?W-stairWidth:W;
  if(innerW<6)continue;
  const y=level*F+F*.43;
  for(let i=0;i<roomsPerFloor;i++){
   const z=b.worldZ+(i-(roomsPerFloor-1)/2)*(D*.38);
   // Street-facing side entrances need a clear arrival hall. A mid-span room
   // divider at z=0 used to bisect side doors and immediately block entry.
   if(level===0&&['east','west'].includes(b.entrance?.side)&&Math.abs(z-b.worldZ)<2.1)continue;
   const clearDoor=Math.min(3.4,innerW*.27);
   // Interior corridor follows the actual entrance center. Old main-room
   // centering shifted the door toward the stairwell by ~1.5–2.4 meters,
   // creating an invisible choke point for high-speed movement.
   const corridorX=Math.max(minX+clearDoor/2+.30,
    Math.min(b.worldX,minX+innerW-clearDoor/2-.30));
   const leftW=Math.max(.16,corridorX-clearDoor/2-minX);
   const rightW=Math.max(.16,minX+innerW-(corridorX+clearDoor/2));
   piece('partition',minX+leftW/2,y,z,leftW,F*.84,.2,'#536367',true);
   piece('partition',minX+innerW-rightW/2,y,z,rightW,F*.84,.2,'#536367',true);
   piece('trim',corridorX,level*F+F*.82,z,clearDoor,.16,.25,'#bdab88');
  }
 }
 // Inset metal beams and lamps: deliberately rough, almost PS1-era silhouettes.
 for(let level=0;level<N;level++){
  const y=level*F+F*.91;
  piece('light',b.worldX-stairWidth*.28,y,b.worldZ,Math.min(3.6,W*.26),.12,.45,'#ead19e');
  if(W>20)piece('beam',b.worldX,y,b.worldZ,W*.92,.2,.5,'#575f62');
 }
 // HOSPITAL / CLINIC KIT — wide central circulation spine with actual
 // patient-room doors on both sides. It stays open at z=0 so east/west
 // entrances can reach the lobby instead of hitting a solid partition.
 if(b.style==='medical'&&W>23&&D>19){
  const hallHalf=Math.min(3.4,Math.max(2.35,W*.095));
  for(let level=0;level<N;level++)for(const side of [-1,1]){
   const x=b.worldX+side*hallHalf,y=level*F+F*.43;
   const gapCenters=[-D*.29,0,D*.29].map(z=>b.worldZ+z);
   const gaps=gapCenters.map((z,i)=>({a:z-(i===1?3.2:1.55),b:z+(i===1?3.2:1.55)}));
   let cursor=minZ+.45;
   for(const gap of gaps){
    const start=Math.max(cursor,gap.a),end=Math.min(maxZ-.45,gap.b);
    if(start-cursor>.20)piece('partition',x,y,(cursor+start)/2,.21,F*.86,start-cursor,'#9ba79e',true);
    if(end>start){
     piece('lintel',x,level*F+F-.30,(start+end)/2,.21,.60,end-start,'#bac4b2',true);
     piece('trim',x,level*F+2.68,(start+end)/2,.40,.16,end-start,'#a8bcb8');
     piece('sign',x+side*.18,level*F+2.77,(start+end)/2,.15,.32,Math.min(1.55,end-start),'#8bb9ad');
     cursor=end;
    }
   }
   if(maxZ-.45-cursor>.20)piece('partition',x,y,(cursor+maxZ-.45)/2,.21,F*.86,maxZ-.45-cursor,'#9ba79e',true);
   // Wall-mounted emergency lamps in hall, keeping headroom.
   for(const zz of [-D*.34,D*.34]){
    piece('light',x-side*.22,level*F+2.87,b.worldZ+zz,.26,.18,.46,'#c1e3c9');
   }
  }
 }
 // Archetype-specific functional rooms: furnishings, service details, utilities.
 // Solid cover pieces get the SAME colliders as their visuals. Positioning keeps
 // door centers, corridor intersections and stair strips walkable.
 const roomX=minX+Math.min(4.1,W*.20),rightRoomX=maxX-stairWidth-Math.min(3.1,W*.16);
 const roomZ=b.worldZ+Math.min(5,D*.24);
 for(let level=0;level<N;level++){
  const y=level*F;
  if(b.style==='medical'){
   // Reception + diagnostics: exam beds, cabinets, counters and surgical lamps.
   for(const side of [-1,1]){
    const z=b.worldZ+side*Math.min(D*.28,10);
    piece('fixture',roomX,y+.48,z,2.2,.96,3.6,'#8d9f98',true);
    piece('fixture',roomX,y+1.07,z,1.88,.17,3.2,'#c0c8b7');
    piece('metal',minX+.76,y+1.2,z,1.3,2.4,2.8,'#758785',true);
    piece('glass',roomX,y+2.8,z,.20,.16,1.3,'#c5dcd0');
   }
   if(level===0){
    piece('fixture',rightRoomX-1.2,y+.58,b.worldZ,2.6,1.16,2.5,'#8b9692',true);
    piece('metal',rightRoomX-1.2,y+1.46,b.worldZ,2.4,.14,2.5,'#b4c0b6');
    piece('accent',b.worldX,y+2.91,minZ+.4,Math.min(W*.36,9),.42,.15,'#9fc6bd');
   }
   for(const side of [-1,1])piece('light',b.worldX-stairWidth*.45,y+F-.27,b.worldZ+side*D*.26,Math.min(5,W*.29),.13,.44,'#d9eedf');
  }else if(b.style==='industrial'){
   const z=b.worldZ+Math.min(D*.22,9);
   piece('machine',roomX+1.4,y+1.35,z,3.6,2.7,2.6,'#667a79',true);
   piece('metal',roomX+1.4,y+2.9,z,4.1,.2,3,'#abb1a1');
   if(W>20){
    piece('machine',maxX-5,y+1.2,b.worldZ-D*.22,3.4,2.4,2.9,'#687b7d',true);
    piece('metal',maxX-5,y+2.5,b.worldZ-D*.22,3.6,.18,3,'#9c9c8f');
   }
   piece('pipe',b.worldX,y+F-.48,minZ+.8,Math.min(W-1.6,15),.32,.32,'#b18d69');
   piece('light',b.worldX,y+F-.38,b.worldZ,Math.min(W*.5,9),.22,.46,'#d3bd8f');
  }else if(b.style==='residential'){
   // General residential lots share the hero-house movement rule: no furniture
   // volumes block the player. Only a sparse perimeter fixture on each side.
   piece('fixture',minX+1.12,y+.37,b.worldZ-D*.22,1.36,.74,1.12,'#827d73',false);
   if(W>15)piece('fixture',maxX-1.12,y+.39,b.worldZ+D*.23,1.45,.78,1.08,'#7e8379',false);
   // A thin floor accent adds wear with no collision or obstacle silhouette.
   piece('rug',b.worldX,y+.018,b.worldZ,Math.min(W*.23,2.4),.035,
    Math.min(D*.22,2.2),'#776f62',false);
   piece('light',b.worldX-stairWidth*.3,y+F-.25,b.worldZ,.48,.12,.48,'#f0d4a0');
  }else{
   // Offices, hotels, civic buildings, retail: counters and cover islands.
   const z=b.worldZ+Math.min(D*.23,7);
   piece('fixture',roomX,y+.51,z,2.6,1.02,1.45,'#858a7d',true);
   piece('accent',roomX,y+1.07,z,2.5,.12,1.3,'#bab6a4');
   if(W>19)piece('fixture',rightRoomX-1.25,y+.56,b.worldZ-D*.20,2.5,1.12,1.65,'#687c7d',true);
   piece('light',b.worldX-stairWidth*.25,y+F-.2,b.worldZ,3.5,.16,.46,'#e6d4b1');
  }
  // Exposed utilities/lighting and door headers make rooms readable at speed.
  if(W>13){
   piece('pipe',minX+.56,y+F-.50,b.worldZ,.20,.20,Math.max(4,D-1.4),'#7a8c89');
   piece('trim',minX+.19,y+.20,b.worldZ,.19,.38,Math.max(4,D-1.2),'#827f71');
  }
 }
 // Walkable sloped gable roofing matches exterior pitched roof geometry.
 // This turns residential roofs into real traversal surfaces instead of
 // visually decorative meshes that a player could pass straight through.
 if(b.style==='residential'){
  const half=D/2+.48,rise=Math.min(3.0,1.1+D*.10);
  for(const slope of [
   {z0:b.worldZ-half,z1:b.worldZ,y0:N*F,y1:N*F+rise},
   {z0:b.worldZ,z1:b.worldZ+half,y0:N*F+rise,y1:N*F}
  ]){
   ramps.push({x:b.worldX,z0:slope.z0,z1:slope.z1,minZ:Math.min(slope.z0,slope.z1),
    maxZ:Math.max(slope.z0,slope.z1),width:W+1.25,y0:slope.y0,y1:slope.y1,
    roof:true,buildingId:b.id});
  }
 }
 // Basement: utilitarian exposed service pipes and power-box silhouettes.
 if(b.basements){
  piece('pipe',minX+1,-F*.4,b.worldZ,.35,F*.86,.35,'#b17e61');
  piece('machine',minX+2.7,-F+.85,minZ+2.6,2.5,1.7,1.8,'#677b7b');
  piece('light',b.worldX-stairWidth*.2,-F*.12,b.worldZ,3,.12,.5,'#c9a67c');
 }
 return {
  buildingId:b.id,parts,colliders,platforms,ramps,
  floors:N,basements:b.basements,door:{...b.entrance},roofHeight:N*F,
  bounds:{minX,maxX,minZ,maxZ}
 };
}
// Interpolated walkable surfaces, used directly by the existing momentum physics.
export function rampSurfaceAt(r,x,z){
 // General stair/roof slopes can run along either world axis. Buildings whose
 // entrances face east/west rotate their local stairs into world X.
 if(r.axis==='x'||r.axis==='z'){
  const axis=r.axis==='x'?x:z,cross=r.axis==='x'?z:x;
  if(Math.abs(cross-r.cross)>r.width/2||axis<Math.min(r.coord0,r.coord1)
     ||axis>Math.max(r.coord0,r.coord1))return null;
  const t=(axis-r.coord0)/(r.coord1-r.coord0);
  return r.y0+(r.y1-r.y0)*t;
 }
 if(Math.abs(x-r.x)>r.width/2||z<r.minZ||z>r.maxZ)return null;
 const t=(z-r.z0)/(r.z1-r.z0);
 return r.y0+(r.y1-r.y0)*t;
}
export function platformAt(p,x,z){
 return Math.abs(x-p.x)<=p.w/2&&Math.abs(z-p.z)<=p.d/2?p.y:null;
}
