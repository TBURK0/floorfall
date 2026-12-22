// OUTSIDE THE WALL — shot impacts (original): camera ray -> surface hit,
// spark burst, dust puff, persistent bullet-hole decals, and a synthesized
// layered gunshot (sharp crack + low thump + short tail), all pooled.
// Tracers start at the weapon muzzle when a source is given: either
// createImpactFx({...,muzzleWorld:v=>viewmodel.muzzleWorld(v)}), setMuzzleSource(fn)
// or fire({muzzle:Vector3}); otherwise a point ahead/right of the camera is used.
export function createImpactFx({THREE,scene,camera,ignore=[],muzzleWorld=null}){
 const ray=new THREE.Raycaster();ray.far=140;const dir=new THREE.Vector3(),n=new THREE.Vector3(),m3=new THREE.Matrix3();
 const sparkMat=new THREE.MeshBasicMaterial({color:'#ffcf8a',blending:THREE.AdditiveBlending,transparent:true,depthWrite:false});
 const sparkGeo=new THREE.BoxGeometry(.012,.012,.09);
 const sparks=Array.from({length:60},()=>{const s=new THREE.Mesh(sparkGeo,sparkMat);s.visible=false;s.userData.v=new THREE.Vector3();s.userData.life=0;scene.add(s);return s});let si=0;
 const puffTex=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),r=g.createRadialGradient(32,32,2,32,32,31);r.addColorStop(0,'rgba(150,145,138,.8)');r.addColorStop(1,'rgba(150,145,138,0)');g.fillStyle=r;g.fillRect(0,0,64,64);return new THREE.CanvasTexture(c)})();
 const puffs=Array.from({length:12},()=>{const p=new THREE.Sprite(new THREE.SpriteMaterial({map:puffTex,transparent:true,depthWrite:false,opacity:0}));p.visible=false;p.userData.life=0;scene.add(p);return p});let pi=0;
 const holeTex=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d');const r=g.createRadialGradient(32,32,1,32,32,30);r.addColorStop(0,'rgba(8,8,8,1)');r.addColorStop(.18,'rgba(15,14,13,.95)');r.addColorStop(.35,'rgba(60,56,50,.5)');r.addColorStop(1,'rgba(60,56,50,0)');g.fillStyle=r;g.fillRect(0,0,64,64);
  g.strokeStyle='rgba(20,20,20,.5)';for(let i=0;i<7;i++){const a=Math.random()*6.28;g.beginPath();g.moveTo(32,32);g.lineTo(32+Math.cos(a)*(10+Math.random()*14),32+Math.sin(a)*(10+Math.random()*14));g.stroke()}return new THREE.CanvasTexture(c)})();
 const holeMat=new THREE.MeshBasicMaterial({map:holeTex,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-4});
 const holeGeo=new THREE.PlaneGeometry(.16,.16);const holes=Array.from({length:80},()=>{const h=new THREE.Mesh(holeGeo,holeMat);h.visible=false;scene.add(h);return h});let hi=0;
 // Tracer: short additive streak from the muzzle toward the hit, ~70 ms.
 const tracerMat=new THREE.MeshBasicMaterial({color:'#ffe2a8',transparent:true,opacity:0,blending:THREE.AdditiveBlending,depthWrite:false});
 const tracer=new THREE.Mesh(new THREE.CylinderGeometry(.006,.006,1,6,1,true).rotateX(Math.PI/2).translate(0,0,.5),tracerMat);tracer.frustumCulled=false;tracer.visible=false;scene.add(tracer);
 // Impact flash: one pooled point light that pops at the hit point.
 const flash=new THREE.PointLight('#ffc070',0,5,2);scene.add(flash);let tracerLife=0,flashLife=0;
 const muzzle=new THREE.Vector3();
 const skip=new Set([...ignore,...sparks,...puffs,...holes,tracer]);
 const targets=()=>scene.children.filter(o=>!skip.has(o)&&o!==camera&&!o.isLight&&!o.isPoints&&!o.isLineSegments&&!o.isSprite);
 // Audio.
 let ctx=null,noise=null;
 function sound(dist=0){try{ctx??=new (window.AudioContext||window.webkitAudioContext)();if(!noise){const len=ctx.sampleRate*.6;noise=ctx.createBuffer(1,len,ctx.sampleRate);const d=noise.getChannelData(0);for(let i=0;i<len;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/len,2.5)}
  const t=ctx.currentTime,out=ctx.createGain();out.gain.value=.5/(1+dist*.02);out.connect(ctx.destination);
  const crack=ctx.createBufferSource();crack.buffer=noise;const hp=ctx.createBiquadFilter();hp.type='highpass';hp.frequency.value=1800;const cg=ctx.createGain();cg.gain.setValueAtTime(.9,t);cg.gain.exponentialRampToValueAtTime(.001,t+.12);crack.connect(hp).connect(cg).connect(out);crack.start(t);
  const thump=ctx.createOscillator();thump.frequency.setValueAtTime(140,t);thump.frequency.exponentialRampToValueAtTime(42,t+.12);const tg=ctx.createGain();tg.gain.setValueAtTime(.8,t);tg.gain.exponentialRampToValueAtTime(.001,t+.16);thump.connect(tg).connect(out);thump.start(t);thump.stop(t+.2);
  const tail=ctx.createBufferSource();tail.buffer=noise;const lp=ctx.createBiquadFilter();lp.type='lowpass';lp.frequency.value=700;const lg=ctx.createGain();lg.gain.setValueAtTime(.0001,t);lg.gain.linearRampToValueAtTime(.35,t+.03);lg.gain.exponentialRampToValueAtTime(.001,t+.55);tail.connect(lp).connect(lg).connect(out);tail.start(t)}catch{}}
 function hitConfirm(lethal=false){try{ctx??=new (window.AudioContext||window.webkitAudioContext)();const t=ctx.currentTime;
  for(const [f,d,v] of lethal?[[520,.0,.35],[260,.05,.4]]:[[1900,0,.18],[1400,.025,.12]]){const o=ctx.createOscillator(),g=ctx.createGain();o.type=lethal?'triangle':'square';o.frequency.value=f;g.gain.setValueAtTime(v,t+d);g.gain.exponentialRampToValueAtTime(.001,t+d+(lethal?.35:.05));o.connect(g).connect(ctx.destination);o.start(t+d);o.stop(t+d+.4)}}catch{}}
 function impactAt(point,normal,metal){
  for(let i=0;i<(metal?9:4);i++){const s=sparks[si++%sparks.length];s.position.copy(point);s.userData.v.copy(normal).multiplyScalar(2+Math.random()*3).add(new THREE.Vector3((Math.random()-.5)*4,Math.random()*3,(Math.random()-.5)*4));s.userData.life=.25+Math.random()*.25;s.visible=true}
  const p=puffs[pi++%puffs.length];p.position.copy(point).addScaledVector(normal,.1);p.userData.life=1;p.userData.n=normal.clone();p.visible=true;p.scale.setScalar(.2);
  const h=holes[hi++%holes.length];h.position.copy(point).addScaledVector(normal,.012);h.lookAt(point.clone().add(normal));h.rotateZ(Math.random()*6.28);h.visible=true;
 }
 let muzzleSource=typeof muzzleWorld==='function'?muzzleWorld:null;
 function setMuzzleSource(fn){muzzleSource=typeof fn==='function'?fn:null}
 function muzzleAt(opts){
  if(opts?.muzzle?.isVector3)return muzzle.copy(opts.muzzle);
  if(muzzleSource){try{const r=muzzleSource(muzzle);if(r?.isVector3&&r!==muzzle)muzzle.copy(r);if(Number.isFinite(muzzle.x+muzzle.y+muzzle.z))return muzzle}catch{}}
  muzzle.copy(camera.position).addScaledVector(dir,.9);const right=new THREE.Vector3().crossVectors(dir,camera.up).normalize();muzzle.addScaledVector(right,.12).y-=.1;return muzzle;
 }
 function fire(opts){
  sound();camera.getWorldDirection(dir);ray.set(camera.position,dir);
  const hit=ray.intersectObjects(targets(),true).find(h=>h.distance>.7&&h.face&&h.object.visible&&!h.object.material?.transparent);
  if(!hit)return null;
  n.copy(hit.face.normal);
  if(hit.object.isInstancedMesh&&hit.instanceId!=null){const im=new THREE.Matrix4();hit.object.getMatrixAt(hit.instanceId,im);im.premultiply(hit.object.matrixWorld);n.applyMatrix3(m3.getNormalMatrix(im))}
  else n.applyMatrix3(m3.getNormalMatrix(hit.object.matrixWorld));
  n.normalize();if(n.dot(dir)>0)n.negate();
  impactAt(hit.point,n,(hit.object.material?.metalness||0)>.4);
  muzzleAt(opts);
  const len=muzzle.distanceTo(hit.point);if(len>2){tracer.position.copy(muzzle);tracer.lookAt(hit.point);tracer.scale.set(1,1,Math.min(len,18));tracer.position.addScaledVector(dir,Math.max(0,len-18)*Math.random());tracerLife=.07;tracer.visible=true}
  flash.position.copy(hit.point).addScaledVector(n,.25);flashLife=.06;return hit;
 }
 function update(dt){
  tracerLife-=dt;tracerMat.opacity=Math.max(0,tracerLife/.07)*.9;tracer.visible=tracerLife>0;
  flashLife-=dt;flash.intensity=flashLife>0?14*flashLife/.06:0;
  for(const s of sparks){if(!s.visible)continue;s.userData.life-=dt;if(s.userData.life<=0){s.visible=false;continue}s.userData.v.y-=12*dt;s.position.addScaledVector(s.userData.v,dt);s.lookAt(s.position.clone().add(s.userData.v))}
  for(const p of puffs){if(!p.visible)continue;p.userData.life-=dt*1.6;if(p.userData.life<=0){p.visible=false;continue}const t=1-p.userData.life;p.scale.setScalar(.2+t*1.1);p.position.addScaledVector(p.userData.n,dt*.4);p.position.y+=dt*.25;p.material.opacity=.55*p.userData.life}
 }
 return {fire,update,sound,hitConfirm,setMuzzleSource};
}
