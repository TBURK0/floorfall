// Collision queries for OUTSIDE THE WALL streamed buildings.
// Pure JS: visual meshes, physics contact, camera avoidance share the same plan.
// Player position = feet; every solid uses x,z,w,d,yMin,h (maximum Y).
export const PLAYER_RADIUS=.36;
export const PLAYER_HEIGHT=2.05;
export const CONTACT_EPS=.002;

export function verticalOverlap(feet,height,solid,margin=0){
 const min=solid.yMin??0,max=solid.h;
 return feet<max+margin && feet+height>min-margin;
}
export function horizontalOverlap(x,z,r,solid){
 return Math.abs(x-solid.x)<solid.w/2+r && Math.abs(z-solid.z)<solid.d/2+r;
}
// Swept circle-vs-AABB in the XZ plane. A full two-axis slab test is required:
// independent X/Z sweeps can miss diagonal high-speed impacts with small posts.
function firstImpact(x,z,dx,dz,solid,r){
 const minX=solid.x-solid.w*.5-r,maxX=solid.x+solid.w*.5+r;
 const minZ=solid.z-solid.d*.5-r,maxZ=solid.z+solid.d*.5+r;
 let enterX=-Infinity,exitX=Infinity,enterZ=-Infinity,exitZ=Infinity;
 if(Math.abs(dx)<1e-10){if(x<=minX||x>=maxX)return null}
 else {
  const a=(minX-x)/dx,b=(maxX-x)/dx;
  enterX=Math.min(a,b);exitX=Math.max(a,b);
 }
 if(Math.abs(dz)<1e-10){if(z<=minZ||z>=maxZ)return null}
 else {
  const a=(minZ-z)/dz,b=(maxZ-z)/dz;
  enterZ=Math.min(a,b);exitZ=Math.max(a,b);
 }
 const enter=Math.max(enterX,enterZ),exit=Math.min(exitX,exitZ);
 if(enter>exit||exit<0||enter>1||enter<0)return null;
 const axis=enterX>enterZ?'x':'z';
 return {t:enter,normalX:axis==='x'?-Math.sign(dx):0,
  normalZ:axis==='z'?-Math.sign(dz):0};
}
export function sweepHorizontal(pos,delta,solids,{radius=PLAYER_RADIUS,height=PLAYER_HEIGHT,epsilon=CONTACT_EPS}={}){
 let x=pos.x,z=pos.z,dx=delta.x||0,dz=delta.z||0;
 let hitX=false,hitZ=false,normalX=0,normalZ=0;
 // First impact + up to two planar slides around successive wall corners.
 for(let iteration=0;iteration<3;iteration++){
  let closest=null;
  for(const solid of solids){
   if(!verticalOverlap(pos.y,height,solid,-epsilon))continue;
   const hit=firstImpact(x,z,dx,dz,solid,radius);
   if(hit&&(!closest||hit.t<closest.t))closest=hit;
  }
  if(!closest){x+=dx;z+=dz;break}
  const length=Math.max(1e-5,Math.hypot(dx,dz));
  const fraction=Math.max(0,closest.t-(epsilon+.002)/length);
  x+=dx*fraction;z+=dz*fraction;
  const remaining=1-fraction;dx*=remaining;dz*=remaining;
  if(closest.normalX){hitX=true;normalX=closest.normalX;dx=0}
  if(closest.normalZ){hitZ=true;normalZ=closest.normalZ;dz=0}
  if(Math.abs(dx)+Math.abs(dz)<1e-6)break;
 }
 return {x,z,hitX,hitZ,normalX,normalZ};
}
export function ceilingHit(oldFeet,newFeet,x,z,colliders,platforms=[],ramps=[],rampAt=null,height=PLAYER_HEIGHT,radius=PLAYER_RADIUS){
 if(newFeet<=oldFeet)return null;
 let candidate=Infinity;
 const oldHead=oldFeet+height,newHead=newFeet+height;
 for(const o of colliders){
  if(!horizontalOverlap(x,z,radius,o))continue;
  const underneath=o.yMin??0;
  if(oldHead<=underneath+CONTACT_EPS && newHead>=underneath){
   candidate=Math.min(candidate,underneath-height-CONTACT_EPS);
  }
 }
 for(const p of platforms){
  if(Math.abs(x-p.x)>p.w/2+radius*.35||Math.abs(z-p.z)>p.d/2+radius*.35)continue;
  const underside=p.y-(p.thickness??.22);
  if(oldHead<=underside+CONTACT_EPS&&newHead>=underside)
   candidate=Math.min(candidate,underside-height-CONTACT_EPS);
 }
 if(rampAt)for(const r of ramps){
  const y=rampAt(r,x,z);
  if(y===null)continue;
  const underside=y-.18;
  if(oldHead<=underside+CONTACT_EPS&&newHead>=underside)
   candidate=Math.min(candidate,underside-height-CONTACT_EPS);
 }
 return Number.isFinite(candidate)?candidate:null;
}
export function cameraSurfaceFraction(anchor,goal,platforms=[],radius=.26){
 let fraction=1;
 const dy=goal.y-anchor.y;
 if(Math.abs(dy)<1e-8)return fraction;
 for(const p of platforms){
  const planes=[p.y+radius+.07,p.y-(p.thickness??.22)-radius-.07];
  for(const plane of planes){
   const f=(plane-anchor.y)/dy;
   if(f<=.0001||f>=fraction)continue;
   const x=anchor.x+(goal.x-anchor.x)*f,z=anchor.z+(goal.z-anchor.z)*f;
   if(Math.abs(x-p.x)<=p.w/2+radius&&Math.abs(z-p.z)<=p.d/2+radius){
    // Only collide when crossing a real plane, not when camera is already
    // on the same side: protects against snapping out of a room.
    if((anchor.y-plane)*(goal.y-plane)<=0)fraction=Math.max(0,f-.006);
   }
  }
 }
 return fraction;
}

export function cameraRampFraction(anchor,goal,ramps,rampAt,radius=.26){
 if(!ramps.length)return 1;
 let best=1;
 for(let i=1;i<=24;i++){
  const t=i/24;
  if(t>best)break;
  const prev=(i-1)/24,x0=anchor.x+(goal.x-anchor.x)*prev,
   z0=anchor.z+(goal.z-anchor.z)*prev,
   y0=anchor.y+(goal.y-anchor.y)*prev,
   x1=anchor.x+(goal.x-anchor.x)*t,
   z1=anchor.z+(goal.z-anchor.z)*t,
   y1=anchor.y+(goal.y-anchor.y)*t;
  for(const ramp of ramps){
   const h0=rampAt(ramp,x0,z0),h1=rampAt(ramp,x1,z1);
   if(h0===null||h1===null)continue;
   // Sloped flooring is a thin physical plane. Both upward and downward
   // crossings retract the camera before it hits the surface.
   const a=y0-h0,b=y1-h1;
   if(a*b<=0 && Math.abs(a-b)>.001 &&
      (Math.abs(a)<radius+.25||Math.abs(b)<radius+.25)){
    const local=Math.max(0,Math.min(1,a/(a-b)));
    best=Math.min(best,Math.max(0,prev+local/24-.004));
   }
  }
 }
 return best;
}
