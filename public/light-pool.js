// OUTSIDE THE WALL — dynamic lamp light pool.
// Every street lamp and ceiling strip is a potential real light, but only a
// fixed pool of spotlights exists: each ~0.25 s the nearest lamps (weighted
// toward what is in front of the camera) are assigned to the pool, lights
// fade out before moving and fade back in, and the two closest cast real
// shadows. Light and shadow counts never change, so shaders never recompile.
export function createLightPool({THREE,scene,camera,lamps,size=6,shadowed=2,shadowMap=512}){
 const pool=[],fwd=new THREE.Vector3();
 for(let i=0;i<size;i++){
  const l=new THREE.SpotLight(0xffffff,0,15,1,.65,2);l.castShadow=i<shadowed;
  if(l.castShadow){l.shadow.mapSize.set(shadowMap,shadowMap);l.shadow.bias=-.0004;l.shadow.normalBias=.03;l.shadow.camera.near=.2;l.shadow.autoUpdate=false} // lamps are static: redraw on move + 4 Hz for movers
  scene.add(l);scene.add(l.target);pool.push({light:l,lamp:null,next:null,level:0});
 }
 let timer=0;
 let insideRoom=null;
 // Lamps in the room the camera is in (or street lamps when outdoors) win;
 // lamps behind walls are heavily discounted.
 function where(){const c=camera.position;insideRoom=null;for(const l of lamps)if(l.room&&Math.abs(c.x-l.room.x)<l.room.hw&&Math.abs(c.z-l.room.z)<l.room.hd){insideRoom=l.room;break}}
 function score(lp){const wrong=insideRoom?lp.room!==insideRoom:!!lp.room;const dx=lp.x-camera.position.x,dy=lp.y-camera.position.y,dz=lp.z-camera.position.z,d=Math.hypot(dx,dy,dz);
  const ahead=(dx*fwd.x+dy*fwd.y+dz*fwd.z)/Math.max(d,1e-3);return d*(ahead>0?1:1.6)*(wrong?4:1)}
 function assign(){
  camera.getWorldDirection(fwd);where();
  const near=lamps.map(l=>[score(l),l]).filter(([s,l])=>s<l.range*2.2).sort((a,b)=>a[0]-b[0]).slice(0,size).map(x=>x[1]);
  // Shadow casters (first slots) go to the closest lamps; keep lamps already held to avoid churn.
  const want=new Set(near),held=new Set(pool.map(p=>p.next||p.lamp));
  for(const p of pool){const cur=p.next||p.lamp;if(cur&&!want.has(cur))p.next=null}
  const free=near.filter(l=>!pool.some(p=>(p.next||p.lamp)===l));
  for(const p of pool){if(!(p.next||p.lamp)&&free.length)p.next=free.shift();else if(!p.next&&p.lamp&&!want.has(p.lamp)&&free.length)p.next=free.shift();
   if(p.lamp&&!want.has(p.lamp)&&!p.next)p.next='off'}
  // Promote the closest lamp into a shadowed slot when a non-shadow slot holds it.
  for(let i=0;i<shadowed;i++){const best=near[i];if(!best)continue;const j=pool.findIndex(p=>(p.next||p.lamp)===best);if(j>=shadowed){const a=pool[i],b=pool[j];const ai=a.next||a.lamp;b.next=ai==='off'?null:ai;a.next=best;if(!b.next)b.next='off'}}
 }
 function update(dt){
  timer-=dt;if(timer<=0){timer=.25;assign();for(const p of pool)if(p.light.castShadow&&p.lamp)p.light.shadow.needsUpdate=true}
  for(const p of pool){const l=p.light;
   if(p.next){p.level=Math.max(0,p.level-dt*6);if(p.level===0){p.lamp=p.next==='off'?null:p.next;p.next=null;
     if(p.lamp){l.position.set(p.lamp.x,p.lamp.y,p.lamp.z);l.target.position.set(p.lamp.x,p.lamp.y-5,p.lamp.z);l.color.set(p.lamp.color);l.distance=p.lamp.range;l.angle=p.lamp.angle;l.shadow.needsUpdate=true}}}
   else if(p.lamp)p.level=Math.min(1,p.level+dt*3);
   const flick=p.lamp?.mat?p.lamp.mat.emissiveIntensity/p.lamp.base:1;
   l.intensity=p.lamp?p.lamp.intensity*p.level*Math.max(0,Math.min(1.2,flick)):0;l.visible=l.intensity>.01||l.castShadow;
  }
 }
 return {update,get active(){return pool.filter(p=>p.lamp).length},pool};
}
