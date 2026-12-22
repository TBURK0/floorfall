// OUTSIDE THE WALL — procedural "rundown tech city" dressing.
// Reads the existing building footprints and layers on density without
// touching navigation: a ring of derelict megablocks that encloses the play
// space (the Wall), wall-mounted pipes / AC units / vents / grime, rooftop
// tanks / antennas / dishes, sagging cables across streets, overhead gantries,
// scrap piles, barrels, rain puddles and wrecked vehicle hulks.
// Everything is InstancedMesh (a handful of draw calls). Only the vehicle
// hulks and scrap heaps get colliders, and they are placed in open lots away
// from entrances, loot slots and ramps.
function rng(seed){let h=2166136261;for(const c of String(seed))h=Math.imul(h^c.charCodeAt(0),16777619);return()=>{h+=0x6D2B79F5;let t=h;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296}}

import {applyGrit,applyPhoto,gritState} from './grit-textures.js';
export function createCityDressing({THREE,scene,manifest,obstacles,seed='city'}){
 const R=rng(seed+':dress'),pick=a=>a[Math.floor(R()*a.length)],rand=(a,b)=>a+R()*(b-a);
 const lamps=[]; // light sources for the dynamic light pool: {x,y,z,color,intensity,range,mat?,base?}
 const group=new THREE.Group();group.name='city-dressing';scene.add(group);
 const B=manifest.bounds,core=manifest.buildings,infill=manifest.infill||[];
 const buildings=[...core,...infill.map(b=>({x:b.x,z:b.z,width:b.w,depth:b.d,height:b.h,infill:b}))];
 const blocked=[ // keep-clear zones: entrances (spawn side), loot slots, ramps
  ...buildings.map(b=>({x:b.spawn?.[0]??b.x,z:b.spawn?.[2]??b.z,r:5})),
  ...(manifest.slots||[]).map(s=>({x:s.position[0],z:s.position[2],r:3})),
  ...(manifest.navigation?.ramps||[]).map(r=>({x:r.x,z:(r.z0+r.z1)/2,r:Math.abs(r.z1-r.z0)/2+3}))
 ];
 const clear=(x,z,pad=0)=>!blocked.some(k=>Math.hypot(k.x-x,k.z-z)<k.r+pad);
 const insideBuilding=(x,z,pad)=>buildings.some(b=>Math.abs(x-b.x)<b.width/2+pad&&Math.abs(z-b.z)<b.depth/2+pad);
 // Muted, weathered palette — concrete, rust, oxidised copper, tar.
 const M=(color,o={})=>new THREE.MeshStandardMaterial({color,roughness:o.r??.9,metalness:o.m??.1,...(o.e?{emissive:o.e,emissiveIntensity:o.ei??1}:{})});
 const mats={concrete:M('#4a5054'),darkConcrete:M('#2c3236'),rust:M('#6b4a36',{m:.4,r:.8}),metal:M('#58626a',{m:.6,r:.6}),copper:M('#4f6e66',{m:.5,r:.7}),tar:M('#1d2124',{r:.95}),hazard:M('#8a7a3a',{r:.8}),
  window:M('#2a3238',{r:.35,m:.3}),lit:M('#c9a36a',{e:'#c9a36a',ei:.9}),signal:M('#d8574a',{e:'#d8574a',ei:1.4}),puddle:new THREE.MeshStandardMaterial({color:'#20282d',roughness:.05,metalness:.85,transparent:true,opacity:.75,depthWrite:false})};
 applyPhoto(THREE,mats.concrete,'dirty_concrete',{scale:4,tint:'#b9bdbf'});applyPhoto(THREE,mats.darkConcrete,'dirty_concrete',{scale:4,tint:'#7c8286'});applyPhoto(THREE,mats.rust,'rusty_metal_02',{scale:1.5});applyPhoto(THREE,mats.metal,'rusty_metal_02',{scale:2,tint:'#a8b0b6'});applyPhoto(THREE,mats.tar,'worn_asphalt',{scale:3,tint:'#6a6a6a'});
 const box=new THREE.BoxGeometry(1,1,1),cyl=new THREE.CylinderGeometry(.5,.5,1,10),disc=new THREE.CircleGeometry(.5,14);
 const batches=new Map(),m4=new THREE.Matrix4(),q=new THREE.Quaternion(),e=new THREE.Euler(),p=new THREE.Vector3(),s=new THREE.Vector3();
 function put(geo,mat,x,y,z,sx,sy,sz,rx=0,ry=0,rz=0){const k=geo.uuid+mat.uuid;if(!batches.has(k))batches.set(k,{geo,mat,list:[]});
  m4.compose(p.set(x,y,z),q.setFromEuler(e.set(rx,ry,rz)),s.set(sx,sy,sz));batches.get(k).list.push(m4.clone())}
 const B3=(mat,x,y,z,w,h,d,ry=0,rx=0,rz=0)=>put(box,mat,x,y,z,w,h,d,rx,ry,rz);
 const C3=(mat,x,y,z,r,h,rx=0,ry=0,rz=0)=>put(cyl,mat,x,y,z,r*2,h,r*2,rx,ry,rz);

 // 1) The Wall: dense derelict megablocks ringing the district, 2–6x taller
 // than the playable buildings so the skyline always reads as "packed city".
 const ring=[];const margin=18;
 for(let x=B.minX-margin;x<=B.maxX+margin;x+=rand(14,24)){ring.push([x,B.minZ-margin-rand(0,30)]);ring.push([x,B.maxZ+margin+rand(0,30)])}
 for(let z=B.minZ-margin;z<=B.maxZ+margin;z+=rand(14,24)){ring.push([B.minX-margin-rand(0,30),z]);ring.push([B.maxX+margin+rand(0,30),z])}
 for(const [x,z] of ring){
  const w=rand(12,22),d=rand(12,22),h=rand(35,120),mat=pick([mats.concrete,mats.darkConcrete,mats.darkConcrete]);
  B3(mat,x,h/2,z,w,h,d);
  if(R()<.55){const h2=rand(8,26);B3(mats.darkConcrete,x+rand(-2,2),h+h2/2,z+rand(-2,2),w*rand(.4,.7),h2,d*rand(.4,.7))}
  // Sparse lit windows: most of the city is dark/abandoned.
  for(let i=0,n=Math.floor(rand(2,9));i<n;i++){const wy=rand(6,h-4),side=Math.floor(R()*4),lit=R()<.35;
   const ox=side<2?(side?1:-1)*(w/2+.05):rand(-w/2+1,w/2-1),oz=side>=2?(side===3?1:-1)*(d/2+.05):rand(-d/2+1,d/2-1);
   B3(lit?mats.lit:mats.window,x+ox,wy,z+oz,side<2?.1:rand(1.5,4),rand(1,2.5),side<2?rand(1.5,4):.1)}
  if(R()<.4){C3(mats.metal,x,h+rand(4,10),z,.12,rand(8,18));B3(mats.signal,x,h+16,z,.4,.4,.4)}
 }

 // 1b) Tenement infill bodies (colliders come from the manifest).
 const tenement=[M('#5b6266'),M('#6a645b'),M('#525a5e'),M('#666a64')],shutter=M('#3a3f40',{m:.5,r:.6}),sign=[M('#6f5a3c'),M('#3f5a5a'),M('#5a3b38'),M('#55583c')],dimSign=M('#b08a58',{e:'#8a6a40',ei:.6});
 applyPhoto(THREE,tenement[0],'dark_brick_wall',{scale:2.6});applyPhoto(THREE,tenement[1],'worn_plaster_wall',{scale:3,tint:'#d9d2c6'});applyPhoto(THREE,tenement[2],'dirty_concrete',{scale:4});applyPhoto(THREE,tenement[3],'dark_brick_wall',{scale:2.4,tint:'#cdb2a2'});applyPhoto(THREE,shutter,'rusty_corrugated_iron',{scale:2.5});
 for(const t of infill){
  B3(tenement[t.style%4],t.x,t.h/2,t.z,t.w,t.h,t.d);
  B3(mats.darkConcrete,t.x,t.h+.25,t.z,t.w+.3,.5,t.d+.3); // parapet cap
  const floors=Math.floor((t.h-1)/3.2);
  for(const [sx,sz] of [[1,0],[-1,0],[0,1],[0,-1]]){const len=sx?t.d:t.w,cols=Math.max(1,Math.floor(len/3.4)),ox=t.x+sx*(t.w/2+.04),oz=t.z+sz*(t.d/2+.04);
   for(let f=1;f<=floors;f++)for(let c=0;c<cols;c++){const u=-len/2+(c+.5)*len/cols,y=f*3.2+.4,x=sx?ox:t.x+u,z=sx?t.z+u:oz,r=R();
    if(r<.06)B3(mats.lit,x,y,z,sx?.08:1.3,1.5,sx?1.3:.08);else if(r<.18)B3(mats.tar,x,y,z,sx?.09:1.4,1.6,sx?1.4:.09);else B3(mats.window,x,y,z,sx?.08:1.3,1.5,sx?1.3:.08);
    if(r>.85)B3(mats.rust,x+sx*.15,y-.9,z+sz*.15,sx?.3:1.5,.12,sx?1.5:.3)} // sill / planter
   // Ground floor: roll-down shutters and faded shop signs.
   for(let c=0;c<Math.max(1,Math.floor(len/6));c++){if(R()<.4)continue;const u=-len/2+(c+.5)*len/Math.max(1,Math.floor(len/6)),x=sx?ox:t.x+u,z=sx?t.z+u:oz;
    B3(shutter,x,1.4,z,sx?.1:3,2.8,sx?3:.1);if(R()<.6)B3(R()<.12?dimSign:pick(sign),x+sx*.2,3.3,z+sz*.2,sx?.15:2.6,.7,sx?2.6:.15)}
   // Fire escape on one long side.
   if(R()<.45&&floors>1){const fl=Math.min(len*.5,7);for(let f=1;f<=floors;f++){const y=f*3.2,x=ox+sx*.6,z=oz+sz*.6;B3(mats.rust,x,y,z,sx?1.1:fl,.06,sx?fl:1.1);B3(mats.rust,x+sx*.55,y+.5,z+sz*.55,sx?.04:fl,.04,sx?fl:.04);
     put(box,mats.rust,x,y-1.6,z,sx?.5:.06,.06,sx?.06:.5,0,0,0);B3(mats.rust,x,y-1.6,z,sx?.06:.5,3.4,sx?.5:.06,0,sx?0:.75,sx?.75:0)}}
  }
 }
 // 1c) Glow details: access panels with status LEDs and small screens.
 const led=[M('#3fe07a',{e:'#3fe07a',ei:2.2}),M('#e04a3f',{e:'#e04a3f',ei:2.2}),M('#e0b03f',{e:'#e0b03f',ei:2})],screen=M('#58c3d6',{e:'#2d8fa3',ei:1.4,r:.2});
 // Own random stream so adding detail never shifts collider placement below.
 const G=rng(seed+':glow');
 for(const t of infill)if(G()<.55){const sx=G()<.5?1:-1,x=t.x+sx*(t.w/2+.06),z=t.z+(-t.d/2+1+G()*(t.d-2));
  B3(mats.darkConcrete,x,1.5,z,.08,.5,.32);for(let i=0;i<3;i++)B3(led[Math.floor(G()*3)],x+sx*.05,1.68-i*.09,z-.1,.02,.035,.035);if(G()<.5)B3(screen,x+sx*.05,1.45,z+.06,.015,.16,.14)}
 // 2) Wall clutter and roofs on each playable building.
 for(const b of buildings){
  const hx=b.width/2,hz=b.depth/2,H=b.height,sides=[[1,0],[-1,0],[0,1],[0,-1]];
  const front=b.spawn?[Math.sign(b.spawn[0]-b.x)*(Math.abs(b.spawn[0]-b.x)>hx?1:0),Math.sign(b.spawn[2]-b.z)*(Math.abs(b.spawn[2]-b.z)>hz?1:0)]:[0,1];
  for(const [sx,sz] of sides){
   const isFront=sx===front[0]&&sz===front[1],len=sx?b.depth:b.width,wx=b.x+sx*(hx+.18),wz=b.z+sz*(hz+.18),ry=sx?0:Math.PI/2;
   const along=(t)=>sx?[wx,b.z+t]:[b.x+t,wz];
   // Vertical drain/utility pipes.
   for(let i=0,n=Math.floor(len/7);i<n;i++){const t=rand(-len/2+1,len/2-1);if(isFront&&Math.abs(t)<4)continue;const [x,z]=along(t);C3(pick([mats.rust,mats.metal,mats.copper]),x,H/2,z,rand(.07,.16),H)}
   // Horizontal conduit run.
   if(R()<.7){const y=rand(2.6,H-.6),[x,z]=along(0);put(cyl,mats.metal,x,y,z,.18,len*.92,.18,sx?Math.PI/2:0,0,sx?0:Math.PI/2)}
   // AC units / vent boxes / junction panels.
   for(let i=0,n=Math.floor(rand(1,len/5));i<n;i++){const t=rand(-len/2+1.2,len/2-1.2);if(isFront&&Math.abs(t)<4)continue;const y=rand(2.4,Math.max(2.6,H-1)),[x,z]=along(t),o=.35;
    const kind=R();if(kind<.5){B3(mats.metal,x+sx*o,y,z+sz*o,sx?.7:1.1,.75,sx?1.1:.7);B3(mats.tar,x+sx*(o+.36),y,z+sz*(o+.36),sx?.02:.8,.55,sx?.8:.02)}
    else if(kind<.8)B3(mats.darkConcrete,x+sx*.1,y,z+sz*.1,sx?.2:.9,1.1,sx?.9:.2);
    else B3(mats.hazard,x+sx*.08,y-1,z+sz*.08,sx?.15:.6,.8,sx?.6:.15)}
   // Grime/rust streaks under the roofline.
   for(let i=0,n=Math.floor(len/4);i<n;i++){const t=rand(-len/2+.5,len/2-.5),[x,z]=along(t),h=rand(1,H*.6);B3(pick([mats.tar,mats.rust]),x-sx*.13,H-h/2,z-sz*.13,sx?.01:rand(.3,.9),h,sx?rand(.3,.9):.01,0)}
   // Ground clutter hugging non-entrance walls (visual only, low).
   if(!isFront)for(let i=0,n=Math.floor(rand(0,len/6));i<n;i++){const t=rand(-len/2+1,len/2-1),[x0,z0]=along(t),x=x0+sx*.5,z=z0+sz*.5;if(!clear(x,z))continue;
    const k=R();if(k<.4)C3(pick([mats.rust,mats.hazard,mats.copper]),x,.45,z,.3,.9);else if(k<.7)B3(mats.darkConcrete,x,.3,z,rand(.6,1.2),.6,rand(.5,1),R()*3);else for(let j=0;j<4;j++)B3(pick([mats.rust,mats.metal,mats.tar]),x+rand(-.5,.5),.08+j*.06,z+rand(-.5,.5),rand(.3,1),.06,rand(.1,.4),R()*3,rand(-.3,.3))}
  }
  // Rooftop: tanks, antennas, dishes, vents.
  for(let i=0,n=Math.floor(rand(2,5+b.width*b.depth/250));i<n;i++){const x=b.x+rand(-hx+1.5,hx-1.5),z=b.z+rand(-hz+1.5,hz-1.5),k=R(),y=H+.3;
   if(k<.25){C3(mats.rust,x,y+1.2,z,rand(.9,1.4),2);for(const a of [0,1,2,3])C3(mats.metal,x+Math.cos(a*1.57)*.9,y+.1,z+Math.sin(a*1.57)*.9,.06,.5)}
   else if(k<.5){const h=rand(3,8);C3(mats.metal,x,y+h/2,z,.05,h);B3(mats.metal,x,y+h*.7,z,1.2,.04,.04,R()*3);if(R()<.5)B3(mats.signal,x,y+h,z,.18,.18,.18)}
   else if(k<.7){put(cyl,mats.metal,x,y+.9,z,1.6,.08,1.6,-.7,R()*6,0);C3(mats.metal,x,y+.4,z,.06,.8)}
   else B3(pick([mats.metal,mats.darkConcrete]),x,y+.4,z,rand(.8,2),.8,rand(.8,2),R()*3)}
 }

 // 3) Sagging cable bundles between neighbouring buildings, plus gantries.
 const cableMat=new THREE.LineBasicMaterial({color:'#15191c'}),cablePts=[];
 for(let i=0;i<buildings.length;i++)for(let j=i+1;j<buildings.length;j++){const a=buildings[i],b=buildings[j],dist=Math.hypot(a.x-b.x,a.z-b.z);if(dist>(a.infill||b.infill?26:60)||((a.infill||b.infill)&&R()<.6))continue;
  for(let c=0,n=Math.floor(rand(1,4));c<n;c++){const ya=Math.min(a.height,b.height)-rand(.3,2.5),ox=rand(-.3,.3),oz=rand(-.3,.3);
   const A=new THREE.Vector3(a.x+(b.x-a.x)*(a.width/2/Math.max(1,Math.abs(b.x-a.x)||1e9))+ox,ya,a.z+oz),Bv=new THREE.Vector3(b.x-(b.x-a.x)*(b.width/2/Math.max(1,Math.abs(b.x-a.x)||1e9))+ox,ya+rand(-1,1),b.z+oz);
   if(Math.abs(b.z-a.z)>Math.abs(b.x-a.x)){A.set(a.x+ox,ya,a.z+Math.sign(b.z-a.z)*a.depth/2);Bv.set(b.x+ox,ya+rand(-1,1),b.z-Math.sign(b.z-a.z)*b.depth/2)}
   const sag=Math.max(.6,A.distanceTo(Bv)*rand(.04,.09));let prev=A;for(let t=1;t<=12;t++){const u=t/12,P=A.clone().lerp(Bv,u);P.y-=Math.sin(u*Math.PI)*sag;cablePts.push(prev,P);prev=P}}}
 if(cablePts.length){const g=new THREE.BufferGeometry().setFromPoints(cablePts);group.add(new THREE.LineSegments(g,cableMat))}
 for(let i=0;i<18;i++){const x=rand(B.minX+20,B.maxX-20),z=rand(B.minZ+20,B.maxZ-20);if(insideBuilding(x,z,3)||!clear(x,z,4))continue;const span=rand(10,18),h=rand(6.5,9),ry=R()<.5?0:Math.PI/2;
  const dx=Math.cos(ry)*span/2,dz=-Math.sin(ry)*span/2;if(insideBuilding(x+dx,z+dz,1)||insideBuilding(x-dx,z-dz,1))continue;
  for(const sgn of [-1,1])B3(mats.rust,x+sgn*dx,h/2,z+sgn*dz,.35,h,.35);B3(mats.metal,x,h,z,span,.5,.8,ry);B3(mats.hazard,x,h-.4,z,span*.6,.25,.82,ry);
  obstacles.push({x:x+dx,z:z+dz,w:.4,d:.4,yMin:0,h,yMax:h},{x:x-dx,z:z-dz,w:.4,d:.4,yMin:0,h,yMax:h})}

 // 4) Street scrap: hulks + heaps (with colliders), barrels, puddles (visual).
 let hulks=0;for(let i=0;i<220;i++){const x=rand(B.minX+8,B.maxX-8),z=rand(B.minZ+8,B.maxZ-8);if(insideBuilding(x,z,2.5)||!clear(x,z,2))continue;const k=R();
  if(k<.10&&hulks<22){hulks++;const ry=R()*Math.PI,len=rand(3.8,4.6),w=1.8,tilt=rand(-.08,.08);
   B3(pick([mats.rust,mats.darkConcrete,mats.copper]),x,.7,z,len,.8,w,ry,0,tilt);B3(mats.tar,x+Math.cos(ry)*.3,1.35,z-Math.sin(ry)*.3,len*.5,.55,w*.92,ry);
   const cw=Math.abs(Math.cos(ry))*len+Math.abs(Math.sin(ry))*w,cd=Math.abs(Math.sin(ry))*len+Math.abs(Math.cos(ry))*w;obstacles.push({x,z,w:cw*.85,d:cd*.85,yMin:0,h:1.6,yMax:1.6})}
  else if(k<.22){const r=rand(1,2.2);for(let j=0;j<9;j++)B3(pick([mats.rust,mats.metal,mats.tar,mats.darkConcrete]),x+rand(-r,r)*.6,rand(.1,r*.5),z+rand(-r,r)*.6,rand(.4,1.4),rand(.1,.5),rand(.2,1),R()*3,rand(-.5,.5),rand(-.5,.5));obstacles.push({x,z,w:r*1.1,d:r*1.1,yMin:0,h:r*.5,yMax:r*.5})}
  else if(k<.40)C3(pick([mats.rust,mats.hazard]),x,.45,z,.3,.9,R()<.2?Math.PI/2:0,0,0);
  else if(k<.75)put(disc,mats.puddle,x,.02,z,rand(1.2,4),rand(.8,2.5),1,-Math.PI/2,0,R()*3);
  else B3(mats.tar,x,.015,z,rand(.4,1.2),.03,rand(.4,1.2),R()*3)}

 // 4b) Interiors: fluorescent strips, warning signage, hazard tape, conduit.
 const strip=M('#f2f6f8',{e:'#e8f2f6',ei:2.6}),stripFlick=M('#f2f6f8',{e:'#e8f2f6',ei:2.6}),stripDead=M('#5a6064',{r:.4}),housing=M('#9aa0a4',{m:.6,r:.5});
 const holes=manifest.navigation?.holes||[],inHole=(x,z)=>holes.some(h=>Math.abs(x-h.x)<h.w/2+.4&&Math.abs(z-h.z)<h.d/2+.4);
 const SIGNS=[['AUTHORISED PERSONNEL ONLY','#b8322a'],['NO ENTRY BEYOND THIS POINT','#b8322a'],['WARNING · HIGH VOLTAGE','#c99a1e'],['CAUTION · STRUCTURAL DAMAGE','#c99a1e'],['QUARANTINE ZONE 4','#2f6b8a'],['ALL VISITORS MUST REPORT','#2f6b8a'],['FIRE EXIT · KEEP CLEAR','#2e7d4f'],['SECTOR C · MAINTENANCE','#59606a']];
 const signMats=SIGNS.map(([text,color])=>{const c=document.createElement('canvas');c.width=512;c.height=256;const g=c.getContext('2d');g.fillStyle='#e9e6dd';g.fillRect(0,0,512,256);g.fillStyle=color;g.fillRect(0,0,512,72);
  g.fillStyle='#fff';g.font='bold 46px sans-serif';g.fillText(color==='#b8322a'?'DANGER':color==='#c99a1e'?'WARNING':'NOTICE',22,54);g.fillStyle='#1d1f21';g.font='bold 30px sans-serif';
  const words=text.split(' ');let line='',y=124;for(const w of words){if(g.measureText(line+w).width>460){g.fillText(line,22,y);line='';y+=40}line+=w+' '}g.fillText(line,22,y);
  for(let i=0;i<500;i++){g.fillStyle=`rgba(70,60,45,${Math.random()*.12})`;g.fillRect(Math.random()*512,Math.random()*256,2+Math.random()*14,1+Math.random()*3)}
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return new THREE.MeshStandardMaterial({map:t,roughness:.7,emissiveMap:t,emissive:'#3a3a3a',emissiveIntensity:1})});
 const plane=new THREE.PlaneGeometry(1,1);
 const tape=(()=>{const c=document.createElement('canvas');c.width=128;c.height=16;const g=c.getContext('2d');for(let i=-2;i<12;i++){g.fillStyle=i%2?'#1a1a1a':'#d6b326';g.beginPath();g.moveTo(i*16,16);g.lineTo(i*16+16,0);g.lineTo(i*16+32,0);g.lineTo(i*16+16,16);g.fill()}
  const t=new THREE.CanvasTexture(c);t.wrapS=THREE.RepeatWrapping;t.colorSpace=THREE.SRGBColorSpace;return t})();
 const tapeMat=new THREE.MeshStandardMaterial({map:tape,roughness:.6,polygonOffset:true,polygonOffsetFactor:-2});
 for(const b of core){const fh=b.floorHeight||b.height,floors=Math.max(1,b.floors||1),hx=b.width/2-1.2,hz=b.depth/2-1.2;
  for(let f=0;f<floors;f++){const y=f*fh+fh-.12;
   for(let x=-hx+1.5;x<=hx-1.5;x+=4)for(let z=-hz+1.5;z<=hz-1.5;z+=5){const wx=b.x+x,wz=b.z+z;if(inHole(wx,wz))continue;const r=R();
    B3(housing,wx,y+.04,wz,.28,.06,1.35);B3(r<.08?stripDead:r<.18?stripFlick:strip,wx,y,wz,.16,.03,1.25);if(r>=.08)lamps.push({room:{x:b.x,z:b.z,hw:b.width/2,hd:b.depth/2},x:wx,y:y-.05,z:wz,color:0xe4eef4,intensity:38,range:11,angle:1.15,mat:r<.18?stripFlick:null,base:2.6})}
   // Signs and conduit on interior walls.
   for(const [sx,sz] of [[1,0],[-1,0],[0,1],[0,-1]]){const len=sx?b.depth:b.width,ix=b.x+sx*(b.width/2-.36),iz=b.z+sz*(b.depth/2-.36),ry=sx?(sx>0?-Math.PI/2:Math.PI/2):(sz>0?Math.PI:0);
    if(R()<.75){const t=rand(-len/2+2,len/2-2),x=sx?ix:b.x+t,z=sx?b.z+t:iz;const m=new THREE.Mesh(plane,pick(signMats));m.scale.set(.9,.45,1);m.position.set(x,f*fh+1.75,z);m.rotation.y=ry;group.add(m)}
    const cy=f*fh+fh-.45,[cx,cz]=sx?[ix-sx*.02,b.z]:[b.x,iz-sz*.02];put(cyl,mats.metal,cx,cy,cz,.06,len*.85,.06,sx?Math.PI/2:0,0,sx?0:Math.PI/2)}
  }
  // Hazard tape across the entrance threshold.
  if(b.spawn){const dx=b.spawn[0]-b.x,dz=b.spawn[2]-b.z,alongX=Math.abs(dz)/b.depth>Math.abs(dx)/b.width,w=(b.entranceWidth||3)+.6;
   const m=new THREE.Mesh(plane,tapeMat);m.scale.set(w,.22,1);tape.repeat.set(4,1);m.rotation.x=-Math.PI/2;if(!alongX)m.rotation.z=Math.PI/2;
   m.position.set(alongX?b.x+(Math.abs(dx)<b.width/2?dx:0):b.x+Math.sign(dx)*(b.width/2),.02,alongX?b.z+Math.sign(dz)*(b.depth/2):b.z+(Math.abs(dz)<b.depth/2?dz:0));group.add(m)}
 }
 for(const {geo,mat,list} of batches.values()){const im=new THREE.InstancedMesh(geo,mat,list.length);list.forEach((m,i)=>im.setMatrixAt(i,m));im.castShadow=mat!==mats.puddle&&list.length<4000;im.receiveShadow=true;if(mat===mats.puddle){im.castShadow=false;im.renderOrder=1}group.add(im)}
 // 5) Life: flickering sodium lamps, street-grate steam, patrol drones.
 const flick=[0,1,2].map(i=>M('#d9a25a',{e:'#d9a25a',ei:1.2})),lampAt=[];
 for(let i=0;i<260&&lampAt.length<70;i++){const x=rand(B.minX+6,B.maxX-6),z=rand(B.minZ+6,B.maxZ-6);if(insideBuilding(x,z,.6)||!insideBuilding(x,z,3.5)||!clear(x,z,1))continue;
  lampAt.push([x,z]);const fm=flick[lampAt.length%3];C3(mats.metal,x,2.6,z,.07,5.2);B3(mats.metal,x+.5,5.15,z,1.1,.08,.12);B3(fm,x+.95,5.05,z,.35,.08,.2);lamps.push({x:x+.95,y:4.95,z,color:0xffb768,intensity:170,range:26,angle:1.05,mat:fm,base:1.25});
  if(R()<.5){B3(mats.tar,x,.02,z+1,1,.03,.6)}}
 const steamGeo=new THREE.PlaneGeometry(1,1),steamTex=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),r=g.createRadialGradient(32,32,2,32,32,31);r.addColorStop(0,'rgba(220,225,230,.55)');r.addColorStop(1,'rgba(220,225,230,0)');g.fillStyle=r;g.fillRect(0,0,64,64);return new THREE.CanvasTexture(c)})();
 const steamMat=new THREE.MeshBasicMaterial({map:steamTex,transparent:true,depthWrite:false,opacity:.5,fog:true}),vents=[],puffs=[];
 for(let i=0;i<200&&vents.length<16;i++){const x=rand(B.minX+8,B.maxX-8),z=rand(B.minZ+8,B.maxZ-8);if(insideBuilding(x,z,1)||!clear(x,z,1))continue;vents.push([x,z]);B3(mats.metal,x,.03,z,1.2,.05,.8)}
 for(let i=0;i<vents.length*6;i++){const m=new THREE.Mesh(steamGeo,steamMat.clone());m.userData={v:i%vents.length,t:R()*4};group.add(m);puffs.push(m)}
 const drones=Array.from({length:5},(_,i)=>{const g=new THREE.Group();const body=new THREE.Mesh(box,mats.metal);body.scale.set(1.4,.35,.8);g.add(body);const light=new THREE.Mesh(box,mats.signal);light.scale.set(.2,.2,.2);light.position.y=-.25;g.add(light);
  const beam=new THREE.Mesh(new THREE.ConeGeometry(4,28,12,1,true),new THREE.MeshBasicMaterial({color:'#c8d4dc',transparent:true,opacity:.05,depthWrite:false,side:THREE.DoubleSide}));beam.position.y=-14;beam.visible=i%2===0;g.add(beam);
  group.add(g);return {g,light,r:rand(60,160),cx:rand(B.minX/2,B.maxX/2),cz:rand(B.minZ/2+B.maxZ/2-60,(B.minZ+B.maxZ)/2+60),h:rand(32,55),sp:rand(.03,.07)*(R()<.5?-1:1),ph:R()*6}});
 let clock=0;
 function update(dt,camera){clock+=dt;
  {const n=Math.sin(clock*23)*Math.sin(clock*7.3)+Math.sin(clock*51);stripFlick.emissiveIntensity=n>1.05?.05:n>.9?1.2:2.6}
  flick.forEach((m,i)=>{const n=Math.sin(clock*(13+i*7))*Math.sin(clock*(3.1+i))+Math.sin(clock*41+i);m.emissiveIntensity=i===0&&n>1.1?.1:1.1+.15*Math.sin(clock*2+i)});
  for(const p of puffs){p.userData.t+=dt;const life=4,t=(p.userData.t%life)/life,[vx,vz]=vents[p.userData.v];p.position.set(vx+Math.sin(t*5+p.userData.v)*.4*t,.2+t*4.5,vz+t*.8);const sc=.8+t*3.5;p.scale.set(sc,sc,1);p.material.opacity=.32*Math.sin(t*Math.PI);if(camera)p.quaternion.copy(camera.quaternion)}
  for(const d of drones){const a=clock*d.sp+d.ph;d.g.position.set(d.cx+Math.cos(a)*d.r,d.h+Math.sin(clock*.7+d.ph)*1.5,d.cz+Math.sin(a)*d.r);d.g.rotation.y=-a;d.light.visible=Math.sin(clock*6+d.ph)>.6}
 }
 return {group,lamps,update,setWetness(v){gritState.wet.value=v;mats.puddle.opacity=.2+.6*v;for(const k of ['concrete','darkConcrete','metal','rust'])mats[k].roughness=.9-.45*v}};
}
