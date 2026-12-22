export function canStand(x,z,colliders,radius=.3,feet=0){
 return x>-180&&x<180&&z>-80&&z<350&&!colliders.some(c=>c.yMax>feet+.15&&c.yMin<feet+1.8&&Math.abs(x-c.x)<c.w/2+radius&&Math.abs(z-c.z)<c.d/2+radius);
}
export function floorAt(x,z,feet,navigation={}){
 const inside=p=>Math.abs(x-p.x)<=p.w/2&&Math.abs(z-p.z)<=p.d/2;
 const heights=(navigation.holes||[]).some(inside)?[]:[0];
 for(const p of navigation.platforms||[])if(inside(p))heights.push(p.y);
 for(const r of navigation.ramps||[]){
  if(Math.abs(x-r.x)>r.width/2||z<Math.min(r.z0,r.z1)||z>Math.max(r.z0,r.z1))continue;
  const y=r.y0+(r.y1-r.y0)*(z-r.z0)/(r.z1-r.z0);
  if(Math.abs(y-feet)<.4)heights.push(y);
  else if(y>feet+.2&&y<feet+1.8)return null;
 }
 const valid=heights.filter(y=>y<=feet+.4&&y>=feet-.4);
 return valid.length?Math.max(...valid):null;
}
export function walk(position,dx,dz,colliders,navigation={}){
 // Sweep in small steps so frame hitches cannot skip a thin wall.
 const steps=Math.max(1,Math.ceil(Math.hypot(dx,dz)/.1));
 for(let i=0;i<steps;i++){
  for(const axis of ['x','z']){
   const x=position.x+(axis==='x'?dx/steps:0),z=position.z+(axis==='z'?dz/steps:0);
   const feet=(position.y??1.7)-1.7,y=floorAt(x,z,feet,navigation);
   if(y!==null&&canStand(x,z,colliders,.3,y)){position.x=x;position.z=z;if(position.y!==undefined)position.y=y+1.7}
  }
 }
}
