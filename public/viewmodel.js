// OUTSIDE THE WALL — first-person weapon viewmodel.
//
// Default ("modern"): a modelled M4-pattern carbine (CC0 glTF, PBR textures)
// with a turned red-dot optic built here, held by rigged human arms (CC0,
// MakeHuman-derived mesh + bone rig) that are dressed at load time as
// tactical gloves and sleeves by splitting the skin by bone weight.
// Both hands are placed by targets that live in the gun's space and the arm
// chains are solved with two-bone IK every frame, so the arms follow the
// weapon through sway, recoil, sprint and reload. The reload is a keyframed
// AnimationClip (AnimationMixer) driving the support-hand target, finger
// curl, the magazine attachment, the weapon cant and the bolt-release slap.
// Asset credits: public/assets/weapons/credits.json.
//
// Fallback ("classic", also ?viewmodel=classic): the original procedural
// carbine from extruded profiles; it is also shown while the models load and
// kept if loading fails.
//
// Everything is drawn after the world with a cleared depth buffer (renderOrder
// 999 clear + 1000 meshes) so the weapon never clips into walls.
import {applyGrit} from './grit-textures.js';
import {GLTFLoader} from './vendor/loaders/GLTFLoader.js';

const WEAPON_DIR=new URL('./assets/weapons/',import.meta.url).href;
const RELOAD=1.9;

export function createViewmodel({THREE,camera,scene}){
 if(!camera.parent)scene.add(camera);
 let params;try{params=new URLSearchParams(location.search)}catch{params=new URLSearchParams()}
 const mode=params.get('viewmodel')||'';
 const V3=THREE.Vector3;
 const root=new THREE.Group(),rig=new THREE.Group();root.name='viewmodel';root.add(rig);camera.add(root);
 // Depth clear: an invisible draw with renderOrder 999 runs just before the
 // viewmodel meshes (1000) and wipes the world's depth.
 const clearGeo=new THREE.BufferGeometry();clearGeo.setAttribute('position',new THREE.Float32BufferAttribute(new Float32Array(9),3));
 const clearer=new THREE.Mesh(clearGeo,new THREE.MeshBasicMaterial({colorWrite:false,depthWrite:false,depthTest:false}));
 clearer.name='vm-depth-clear';clearer.renderOrder=999;clearer.frustumCulled=false;clearer.onBeforeRender=r=>r.clearDepth();root.add(clearer);
 const onTop=o=>o.traverse(m=>{if(m.isMesh||m.isSprite){if(m!==clearer)m.renderOrder=1000;m.frustumCulled=false;m.castShadow=false;m.receiveShadow=false}});

 // ---- Shared effects: muzzle flash + light, brass, fill light.
 const flashTex=(()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),r=g.createRadialGradient(32,32,1,32,32,31);
  r.addColorStop(0,'rgba(255,250,235,1)');r.addColorStop(.25,'rgba(255,210,140,.85)');r.addColorStop(1,'rgba(255,140,50,0)');g.fillStyle=r;g.fillRect(0,0,64,64);
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t})();
 const flashMat=new THREE.MeshBasicMaterial({color:'#ffd9a0',map:flashTex,transparent:true,opacity:0,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide});
 const flashG=new THREE.Group();flashG.name='vm-flash';
 for(let i=0;i<3;i++){const p=new THREE.Mesh(new THREE.PlaneGeometry(.2,.06).rotateY(Math.PI/2).translate(0,0,-.085),flashMat);p.rotation.z=i*Math.PI/3;flashG.add(p)}
 flashG.add(new THREE.Mesh(new THREE.PlaneGeometry(.12,.12),flashMat));
 const flashLight=new THREE.PointLight('#ffb870',0,6,2);flashLight.position.set(0,0,-.1);flashG.add(flashLight);
 const fill=new THREE.PointLight('#c9d4dc',.55,2.2,2);fill.position.set(-.18,.22,-.42);root.add(fill);
 const brass=new THREE.MeshStandardMaterial({color:'#b08a45',roughness:.3,metalness:.9});
 const caseGeo=new THREE.LatheGeometry([[0,0],[.0048,0],[.0048,.002],[.0046,.0025],[.0046,.03],[.0042,.034],[.0031,.036],[.0031,.042],[0,.042]].map(([r,y])=>new THREE.Vector2(r,y)),8).translate(0,-.021,0);
 const casings=Array.from({length:10},()=>{const c=new THREE.Mesh(caseGeo,brass);c.visible=false;c.userData={v:new V3(),w:new V3(),life:0};root.add(c);return c});let ci=0;
 onTop(root);

 const st={lastYaw:0,lastPitch:0,swayX:0,swayY:0,kick:0,kickRot:0,flash:0,sprint:0,dip:0,time:0,bolt:0,reload:0,trigger:0};
 const classic=buildClassic(THREE,rig);let impl=classic;
 classic.muzzle.add(flashG);onTop(classic.group);
 const tmp=new V3();
 const api={root,fire,reload,update,get reloading(){return st.reload>0},set visible(v){root.visible=v},get visible(){return root.visible},
  get kind(){return impl.kind},get impl(){return impl},muzzleWorld,portWorld,ready:null};
 if(mode!=='classic'){
  api.ready=buildModern(THREE).then(m=>{impl=m;classic.group.visible=false;rig.add(m.group);m.muzzle.add(flashG);onTop(m.group);return m})
   .catch(e=>{console.warn('[viewmodel] model load failed, keeping classic carbine:',e);return classic});
 }else api.ready=Promise.resolve(classic);
 return api;

 // Muzzle / ejection-port positions in world space (for tracers etc.).
 function muzzleWorld(out=new V3()){root.updateWorldMatrix(true,true);return impl.muzzle.getWorldPosition(out)}
 function portWorld(out=new V3()){root.updateWorldMatrix(true,true);return impl.port.getWorldPosition(out)}
 function fire(){if(st.reload>0)return;st.kick=Math.min(1,st.kick+.55);st.kickRot=Math.min(1,st.kickRot+.6);st.flash=1;st.flashHold=true;st.bolt=1;st.trigger=1;
  flashG.rotation.z=Math.random()*Math.PI;
  const c=casings[ci++%casings.length];root.updateWorldMatrix(true,true);impl.port.getWorldPosition(tmp);root.worldToLocal(tmp);c.position.copy(tmp);
  c.rotation.set(Math.random(),0,Math.PI/2);c.userData.v.set(1+Math.random()*.4,.9+Math.random()*.4,.25+Math.random()*.2);c.userData.w.set(10+Math.random()*20,Math.random()*20,0);c.userData.life=.8;c.visible=true}
 function reload(){if(st.reload<=0){st.reload=RELOAD;impl.startReload?.()}}
 function update(dt,{yaw=0,pitch=0,speed=0,sprinting=false,grounded=true,bob=0,landDip=0,visible=true}={}){
  dt=Math.min(dt,.05);st.time+=dt;
  root.visible=visible;if(!visible)return;
  let dy=yaw-st.lastYaw;dy=Math.atan2(Math.sin(dy),Math.cos(dy));const dp=pitch-st.lastPitch;st.lastYaw=yaw;st.lastPitch=pitch;
  const k=1-Math.exp(-dt*9);
  st.swayX+=(Math.max(-.06,Math.min(.06,dy*.9))-st.swayX)*k;st.swayY+=(Math.max(-.05,Math.min(.05,-dp*.9))-st.swayY)*k;
  st.sprint+=((sprinting&&grounded&&st.reload<=0?1:0)-st.sprint)*(1-Math.exp(-dt*7));
  st.kick*=Math.exp(-dt*14);st.kickRot*=Math.exp(-dt*10);if(st.flashHold)st.flashHold=false;else st.flash*=Math.exp(-dt*40); // first frame after a shot always shows the full flash
  st.dip+=(landDip-st.dip)*k;st.bolt*=Math.exp(-dt*30);st.trigger*=Math.exp(-dt*18);
  const walk=Math.min(1,speed/9),t=bob,breathe=Math.sin(st.time*1.6)*.002;
  rig.position.set(st.swayX*.35+Math.sin(t)*.012*walk+st.sprint*.03,
   -st.swayY*.3-Math.abs(Math.cos(t))*.012*walk+breathe-st.sprint*.06-st.dip*.05,
   st.kick*.05);
  rig.rotation.set(st.kickRot*.08+st.swayY*.6-st.sprint*.32,-st.swayX*.8+st.sprint*.6,-st.swayX*.9+Math.sin(t)*.015*walk+st.sprint*.3);
  if(impl.pivot){tmp.copy(impl.pivot).applyQuaternion(rig.quaternion);rig.position.add(impl.pivot).sub(tmp)} // rotate about the weapon, not the eye
  if(st.reload>0)st.reload=Math.max(0,st.reload-dt);
  // Pose/IK is solved unscaled; then x/y are widened to emulate a narrower
  // viewmodel FOV (same as rendering the weapon with its own projection).
  root.scale.set(1,1,1);impl.update(dt,st);
  const f=impl.fovDeg?Math.tan(THREE.MathUtils.degToRad(camera.fov||75)/2)/Math.tan(THREE.MathUtils.degToRad(impl.fovDeg)/2):1;root.scale.set(f,f,1);
  for(const c of casings){if(!c.visible)continue;c.userData.life-=dt;if(c.userData.life<=0){c.visible=false;continue}c.userData.v.y-=9*dt;c.position.addScaledVector(c.userData.v,dt);c.rotation.x+=c.userData.w.x*dt;c.rotation.z+=c.userData.w.y*dt}
  flashMat.opacity=st.flash>.05?Math.min(1,st.flash*1.4):0;for(const m of flashG.children)if(m.isMesh)m.visible=flashMat.opacity>0; // the light stays in the scene (intensity 0) so the light count never changes and no shaders recompile
  flashG.scale.setScalar(.7+st.flash*.6);
  flashLight.intensity=st.flash*18;
 }
}

// ===========================================================================
// Modern viewmodel: glTF carbine + rigged arms with IK.
async function buildModern(THREE){
 const V3=THREE.Vector3,Q=THREE.Quaternion;
 const loader=new GLTFLoader();
 const [gunG,armsG]=await Promise.all([loader.loadAsync(WEAPON_DIR+'m4a1/m4a1.glb'),loader.loadAsync(WEAPON_DIR+'fps-arms/fps_arms.glb')]);
 const group=new THREE.Group();group.name='vm-modern';
 const gun=new THREE.Group();gun.name='vm-carbine';group.add(gun);
 const model=gunG.scene;gun.add(model);gun.updateMatrixWorld(true);
 const part=n=>model.getObjectByName(n);
 // Material: keep the PBR maps, lift the near-black albedo a touch so the form reads at night.
 const seen=new Set();model.traverse(o=>{if(o.isMesh&&!seen.has(o.material)){seen.add(o.material);const m=o.material;m.color?.setScalar(1.3);m.envMapIntensity=1.4}});
 for(const n of ['Sight','Sight_2','Switch1','Switch2']){const p=part(n);if(p)p.visible=false} // rear flip-up sight folded under the optic
 const stock=part('Stock');if(stock)stock.visible=false;                                         // sits at the shoulder; would fill the lower frame
 const mag=part('Magazine'),boltP=part('Ejector_2'),trigger=part('Trigger');
 const restOf=o=>o&&{p:o.position.clone(),q:o.quaternion.clone()};
 const magRest=restOf(mag),boltRest=restOf(boltP),trigRest=restOf(trigger),BOLT_DROP=1.3; // bolt release slapped at 1.3 s
 // Gun-space measurements (gun group is at identity here).
 const barrel=part('Barrel');let muzzlePos=new V3(0,.028,-.54);
 if(barrel){const pos=barrel.geometry.attributes.position,v=new V3();let minZ=Infinity;
  for(let i=0;i<pos.count;i++){v.fromBufferAttribute(pos,i).applyMatrix4(barrel.matrixWorld);if(v.z<minZ)minZ=v.z}
  const acc=new V3();let n=0;for(let i=0;i<pos.count;i++){v.fromBufferAttribute(pos,i).applyMatrix4(barrel.matrixWorld);if(v.z<minZ+.004){acc.add(v);n++}}
  if(n)muzzlePos=acc.divideScalar(n).setZ(minZ-.004)}
 const muzzle=new THREE.Object3D();muzzle.name='vm-muzzle';muzzle.position.copy(muzzlePos);gun.add(muzzle);
 const port=new THREE.Object3D();port.name='vm-port';port.position.set(.024,.024,-.045);gun.add(port);
 const magGunRest=mag?mag.matrixWorld.clone():null,magParentInv=mag?mag.parent.matrixWorld.clone().invert():null;
 gun.add(buildOptic(THREE));

 // ---- Arms (rest data measured with the arms root at identity = "arms space").
 const arms=armsG.scene;arms.name='vm-arms';arms.updateMatrixWorld(true);
 let skinned=null;arms.traverse(o=>{if(o.isSkinnedMesh&&!skinned)skinned=o});
 if(!skinned)throw new Error('arms mesh missing');
 const B=n=>{const b=arms.getObjectByName(n);if(!b)throw new Error('bone '+n);return b};
 const wp=o=>o.getWorldPosition(new V3());
 const basis=(f,n)=>{const F=f.clone().normalize(),N=n.clone().sub(F.clone().multiplyScalar(n.dot(F))).normalize();return new Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(F,N,new V3().crossVectors(F,N)))};
 const sides={};
 for(const S of ['R','L']){
  const s={upper:B('upper_arm'+S),fore:B('forearm'+S),foreEnd:B('forearm'+S+'_end'),hand:B('hand'+S),
   fingers:['index','middle','ring','pinky'].map(f=>[1,2,3].map(i=>B(`f_${f}0${i}${S}`))),thumb:[1,2,3].map(i=>B(`thumb0${i}${S}`))};
  s.a=wp(s.upper).distanceTo(wp(s.fore));s.b=wp(s.fore).distanceTo(wp(s.foreEnd));
  const hand=wp(s.hand),mid=wp(B('f_middle01'+S)),tip=wp(B('f_middle03'+S+'_end'));
  const F=mid.clone().sub(hand).normalize(),t=tip.clone().sub(mid),N=t.sub(F.clone().multiplyScalar(t.dot(F))).normalize();
  s.F=F;s.N=N;s.restBasis=basis(F,N);s.handRestW=s.hand.getWorldQuaternion(new Q());
  s.palm=hand.clone().lerp(mid,.5).addScaledVector(N,.024).sub(hand); // wrist -> palm contact point
  s.restRel=s.fore.getWorldQuaternion(new Q()).invert().multiply(s.handRestW.clone());
  for(const b of [s.upper,s.fore,s.hand,...s.fingers.flat(),...s.thumb])b.userData.rq=b.quaternion.clone();
  sides[S]=s;
 }
 dressArms(THREE,skinned,sides);
 // Shoulders, in rig space (the arms root carries no rotation).
 arms.position.set(0,-.24,.06);arms.updateMatrixWorld(true);
 const shoulder={R:new V3(.19,-.22,.05),L:new V3(-.1,-.25,-.14)};
 for(const S of ['R','L']){const u=sides[S].upper;u.position.copy(u.parent.worldToLocal(shoulder[S].clone()))}
 group.add(arms);
 const pole={R:new V3(.55,-1,.25).normalize(),L:new V3(-.8,-1,.15).normalize()};

 // ---- Hand poses in gun space: p = palm contact, f = wrist->knuckles, n = palm normal.
 const P=(p,f,n)=>({p:new V3(...p),q:basis(new V3(...f),new V3(...n))});
 const POSE={
  grip:P([.014,-.072,.1],[-.45,-.3,-.85],[-1,0,-.25]),
  guard:P([-.004,-.034,-.19],[.85,.25,-.45],[.05,1,.05]),
  mag:P([-.022,-.105,-.07],[.15,-.35,-1],[1,0,0]),
  slap:P([-.004,-.186,-.078],[.3,-.1,-1],[0,1,.25]),
  catch:P([-.034,-.004,-.03],[0,.35,-1],[1,0,0])};
 const GRIP_CURL=[[1.25,1.0,.55],[1.35,1.1,.6],[1.4,1.15,.65],[1.4,1.2,.65]],TRIGGER_CURL=[.55,.75,.35],THUMB_R=[.3,.5,.4];
 const GUARD_CURL=[[.9,.8,.5],[1.0,.85,.55],[1.05,.9,.55],[1.1,.9,.6]],THUMB_L=[.15,.25,.2];
 const OPEN=[[.15,.1,.05],[.15,.1,.05],[.15,.1,.05],[.15,.1,.05]];

 // ---- Reload clip: keyframes on empties, read back each frame.
 const anim=new THREE.Group();anim.name='vm-anim';group.add(anim);
 const mk=n=>{const o=new THREE.Object3D();o.name=n;anim.add(o);return o};
 const lh=mk('vmLH'),lhCurl=mk('vmLHCurl'),attach=mk('vmMagAttach'),tilt=mk('vmTilt');
 const keys=[ // time, pose, offset, curl (0 open .. 1 grip), magazine attached to hand
  [0,'guard',[0,0,0],1,0],[.07,'guard',[0,-.01,0],.9,0],[.22,'mag',[-.05,-.04,0],.1,0],[.3,'mag',[0,0,0],1,0],[.31,'mag',[0,0,0],1,1],
  [.46,'mag',[-.05,-.2,.05],1,1],[.62,'mag',[-.2,-.5,.16],1,1],[.78,'mag',[-.06,-.3,.03],1,1],[.9,'mag',[0,-.07,-.005],1,1],[.98,'mag',[0,0,0],1,1],
  [.99,'mag',[0,0,0],.6,0],[1.04,'slap',[0,-.03,0],.3,0],[1.09,'slap',[0,.006,0],.35,0],[1.17,'slap',[-.02,-.04,.04],.2,0],
  [1.24,'catch',[-.03,-.01,0],.35,0],[1.3,'catch',[0,0,0],.45,0],[1.36,'catch',[-.02,-.005,0],.4,0],
  [1.68,'guard',[0,-.01,0],.8,0],[RELOAD,'guard',[0,0,0],1,0]];
 const T=keys.map(k=>k[0]),pv=[],qv=[],cv=[],av=[];
 for(const [,n,o,c,a] of keys){const p=POSE[n];pv.push(...new V3(...o).add(p.p).toArray());qv.push(...p.q.toArray());cv.push(c,0,0);av.push(!!a)}
 const tiltT=[0,.18,.95,1.12,1.3,1.5,1.75,RELOAD];
 const tq=[[0,0,0],[.22,.12,-.6],[.2,.1,-.55],[.14,.05,-.2],[.05,-.06,.16],[.04,-.04,.12],[0,0,0],[0,0,0]].flatMap(e=>new Q().setFromEuler(new THREE.Euler(...e)).toArray());
 const tp=[[0,0,0],[-.06,.075,.03],[-.055,.07,.03],[-.03,.06,.01],[-.02,.03,0],[-.015,.02,0],[0,0,0],[0,0,0]].flat();
 const clip=new THREE.AnimationClip('reload',RELOAD,[
  new THREE.VectorKeyframeTrack('vmLH.position',T,pv),new THREE.QuaternionKeyframeTrack('vmLH.quaternion',T,qv),
  new THREE.VectorKeyframeTrack('vmLHCurl.position',T,cv),new THREE.BooleanKeyframeTrack('vmMagAttach.visible',T,av),
  new THREE.QuaternionKeyframeTrack('vmTilt.quaternion',tiltT,tq),new THREE.VectorKeyframeTrack('vmTilt.position',tiltT,tp,THREE.InterpolateSmooth)]);
 const mixer=new THREE.AnimationMixer(anim),action=mixer.clipAction(clip);action.setLoop(THREE.LoopOnce,1);action.clampWhenFinished=true;
 // Magazine relative to the support hand at the grab pose; the same pose is the insert pose, so it seats exactly.
 const magRel=mag?new THREE.Matrix4().compose(POSE.mag.p,POSE.mag.q,new V3(1,1,1)).invert().multiply(magGunRest):null;

 const base={p:new V3(.16,-.17,-.40),r:new THREE.Euler(.07,.2,.12)};
 gun.position.copy(base.p);gun.rotation.copy(base.r);

 // ---- IK (world space).
 const X=new V3(1,0,0);
 const _m=new THREE.Matrix4(),_m2=new THREE.Matrix4(),_q=new Q(),_q2=new Q(),_q3=new Q(),_v=new V3(),_v2=new V3(),_v3=new V3(),_s=new V3();
 const gq=new Q(),aq=new Q();
 function setWorldQuat(bone,qW){bone.parent.getWorldQuaternion(_q3).invert();bone.quaternion.copy(_q3.multiply(qW))}
 function aimBone(bone,childPos,target){ // rotate bone so (child - bone) points at target
  const o=bone.getWorldPosition(_v3);const cur=_v.copy(childPos).sub(o).normalize(),want=_v2.copy(target).sub(o).normalize();
  const d=new Q().setFromUnitVectors(cur,want);bone.getWorldQuaternion(_q2);setWorldQuat(bone,d.multiply(_q2));bone.updateMatrixWorld(true)}
 function solveSide(S,poseP,poseQ,curls,thumb){
  const s=sides[S];
  gun.getWorldQuaternion(gq);arms.getWorldQuaternion(aq);
  const pW=poseP.clone().applyMatrix4(gun.matrixWorld);
  const R=new Q().copy(gq).multiply(poseQ).multiply(_q2.copy(aq).multiply(s.restBasis).invert()); // rest basis -> target basis
  const handQ=new Q().copy(R).multiply(_q3.copy(aq).multiply(s.handRestW));
  arms.getWorldScale(_s);const sc=_s.x;
  const wrist=pW.sub(_v2.copy(s.palm).multiplyScalar(sc).applyQuaternion(aq).applyQuaternion(R));
  // Hand bone (parented to its IK control, not the forearm).
  s.hand.getWorldScale(_s);_m.compose(wrist,handQ,_s);_m2.copy(s.hand.parent.matrixWorld).invert().multiply(_m);
  _m2.decompose(s.hand.position,s.hand.quaternion,s.hand.scale);
  // Arm chain: two-bone IK with a pole direction for the elbow.
  s.upper.quaternion.copy(s.upper.userData.rq);s.fore.quaternion.copy(s.fore.userData.rq);s.upper.updateMatrixWorld(true);
  const sh=s.upper.getWorldPosition(new V3()),a=s.a*sc,b=s.b*sc;
  const d=wrist.clone().sub(sh);let L=d.length();d.normalize();L=Math.min(Math.max(L,Math.abs(a-b)+1e-4),(a+b)*.9995);
  const cosA=(a*a+L*L-b*b)/(2*a*L),sinA=Math.sqrt(Math.max(0,1-cosA*cosA));
  const pl=pole[S].clone().applyQuaternion(aq);pl.sub(d.clone().multiplyScalar(pl.dot(d))).normalize();
  const elbow=sh.clone().addScaledVector(d,a*cosA).addScaledVector(pl,a*sinA);
  aimBone(s.upper,s.fore.getWorldPosition(new V3()),elbow);
  aimBone(s.fore,s.foreEnd.getWorldPosition(new V3()),wrist);
  // Forearm roll partly follows the hand to avoid a twisted wrist.
  const fq=s.fore.getWorldQuaternion(new Q()),ideal=handQ.clone().multiply(_q.copy(s.restRel).invert());
  const diff=fq.clone().invert().multiply(ideal),tw=new Q(0,diff.y,0,diff.w).normalize();
  setWorldQuat(s.fore,fq.multiply(new Q().slerp(tw,.6)));s.fore.updateMatrixWorld(true);
  // Fingers curl about each bone's local X.
  s.fingers.forEach((ch,i)=>ch.forEach((bn,j)=>bn.quaternion.copy(bn.userData.rq).multiply(_q.setFromAxisAngle(X,curls[i][j]))));
  s.thumb.forEach((bn,j)=>bn.quaternion.copy(bn.userData.rq).multiply(_q.setFromAxisAngle(X,thumb[j])));
 }
 const curlMix=(t)=>GUARD_CURL.map((r,i)=>r.map((v,j)=>OPEN[i][j]+(v-OPEN[i][j])*t));
 let reloading=false;
 function startReload(){reloading=true;action.reset().play()}
 function update(dt,st){
  if(reloading){const t0=action.time;mixer.update(dt);if(t0<BOLT_DROP&&action.time>=BOLT_DROP)st.bolt=1;if(st.reload<=0)reloading=false}
  gun.position.copy(base.p);gun.quaternion.setFromEuler(base.r);
  if(reloading){gun.position.add(tilt.position);gun.quaternion.multiply(tilt.quaternion)}
  gun.position.z+=st.kick*.012;
  // Moving parts (model units are centimetres under the glTF root).
  if(boltP)boltP.position.copy(boltRest.p).add(_v.set(0,0,st.bolt*3.2));
  if(trigger)trigger.quaternion.copy(trigRest.q).multiply(_q.setFromAxisAngle(X,st.trigger*.25));
  if(mag){if(reloading&&attach.visible){_m.compose(lh.position,lh.quaternion,_s.set(1,1,1)).multiply(magRel);_m2.copy(magParentInv).multiply(_m);_m2.decompose(mag.position,mag.quaternion,_s)}
   else{mag.position.copy(magRest.p);mag.quaternion.copy(magRest.q)}}
  group.updateWorldMatrix(true,true);
  const rc=GRIP_CURL.map((r,i)=>i?r:TRIGGER_CURL.map((v,j)=>v+st.trigger*(j?.25:.15)));
  solveSide('R',POSE.grip.p,POSE.grip.q,rc,THUMB_R);
  if(reloading)solveSide('L',lh.position,lh.quaternion,curlMix(Math.max(0,Math.min(1,lhCurl.position.x))),THUMB_L);
  else solveSide('L',POSE.guard.p,POSE.guard.q,GUARD_CURL,THUMB_L);
 }
 return {kind:'modern',fovDeg:68,pivot:new V3(.14,-.19,-.42),group,gun,muzzle,port,arms,update,startReload,debug:{sides,POSE,base,gun,arms,shoulder,pole,solveSide,mixer,action}};
}

// ---------------------------------------------------------------------------
// Dress the bare arms as gloves + sleeves: triangles mostly weighted to
// hand/finger bones become the glove (two-tone: dark back, suede palm), the
// rest becomes a sleeve pushed out along the normal for fabric thickness.
function dressArms(THREE,mesh,sides){
 const g0=mesh.geometry,g=g0.index?g0.toNonIndexed():g0;
 const pos=g.attributes.position,nrm=g.attributes.normal,si=g.attributes.skinIndex,sw=g.attributes.skinWeight;
 const bones=mesh.skeleton.bones;
 const handish=bones.map(b=>/^(hand[LR]|palm_|f_|thumb)/.test(b.name)),tipB=bones.map(b=>/03[LR]$/.test(b.name)),sideOf=bones.map(b=>/R$/.test(b.name)?'R':'L');
 const n=pos.count,h=new Float32Array(n),tipW=new Float32Array(n),side=new Array(n);
 for(let i=0;i<n;i++){let s=0,t=0,best=0,bs='R';for(let k=0;k<4;k++){const w=sw.getComponent(i,k),b=si.getComponent(i,k);if(handish[b])s+=w;if(tipB[b])t+=w;if(w>best){best=w;bs=sideOf[b]}}h[i]=s;tipW[i]=t;side[i]=bs}
 mesh.updateMatrixWorld(true);
 const scale=mesh.matrixWorld.getMaxScaleOnAxis()||1,nm=new THREE.Matrix3().getNormalMatrix(mesh.matrixWorld),v=new THREE.Vector3();
 const col=new Float32Array(n*3),back=new THREE.Color('#25272a'),palm=new THREE.Color('#2e2c28'),tipC=new THREE.Color('#302f2c'),white=new THREE.Color('#ffffff'),c=new THREE.Color();
 const glove=[],sleeve=[];for(let t=0;t<n/3;t++)((h[t*3]+h[t*3+1]+h[t*3+2])/3>.5?glove:sleeve).push(t);
 const isGlove=new Uint8Array(n);for(const t of glove)isGlove[t*3]=isGlove[t*3+1]=isGlove[t*3+2]=1;
 for(let i=0;i<n;i++){
  v.fromBufferAttribute(nrm,i);
  const push=isGlove[i]?.0022:.011+.006*Math.max(0,1-h[i]*4);
  pos.setXYZ(i,pos.getX(i)+v.x*push/scale,pos.getY(i)+v.y*push/scale,pos.getZ(i)+v.z*push/scale);
  if(isGlove[i]){v.applyMatrix3(nm).normalize();const pd=v.dot(sides[side[i]].N);
   c.copy(back).lerp(palm,THREE.MathUtils.smoothstep(pd,-.05,.35)).lerp(tipC,Math.min(1,tipW[i]*1.2)*.6)}
  else c.copy(white);
  col[i*3]=c.r;col[i*3+1]=c.g;col[i*3+2]=c.b}
 pos.needsUpdate=true;g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));
 const idx=[];for(const t of glove)idx.push(t*3,t*3+1,t*3+2);const gl=idx.length;for(const t of sleeve)idx.push(t*3,t*3+1,t*3+2);
 g.setIndex(idx);g.clearGroups();g.addGroup(0,gl,0);g.addGroup(gl,idx.length-gl,1);g.computeBoundingSphere();mesh.geometry=g;
 const leather=noiseTexture(THREE,'leather'),twill=noiseTexture(THREE,'twill');leather.repeat.set(10,10);twill.repeat.set(14,14);
 mesh.material=[
  new THREE.MeshStandardMaterial({name:'vm-glove',vertexColors:true,roughness:.78,metalness:0,bumpMap:leather,bumpScale:.6}),
  new THREE.MeshStandardMaterial({name:'vm-sleeve',color:'#3a3f33',vertexColors:true,roughness:.96,metalness:0,bumpMap:twill,bumpScale:.9})];
}

// Tileable value-noise bump textures (smooth, no per-pixel sparkle).
function noiseTexture(THREE,kind){
 const S=256,cv=document.createElement('canvas');cv.width=cv.height=S;const g=cv.getContext('2d'),img=g.createImageData(S,S),d=img.data;
 let seed=kind==='twill'?11:29;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
 const octs=[8,16,32,64].map(p=>{const a=new Float32Array(p*p);for(let i=0;i<a.length;i++)a[i]=rnd();return {p,a}});
 const sm=t=>t*t*(3-2*t);
 const sample=({p,a},x,y)=>{const fx=x/S*p,fy=y/S*p,x0=Math.floor(fx),y0=Math.floor(fy),tx=sm(fx-x0),ty=sm(fy-y0),X0=x0%p,Y0=y0%p,X1=(x0+1)%p,Y1=(y0+1)%p;
  const A=a[Y0*p+X0],B=a[Y0*p+X1],C=a[Y1*p+X0],D=a[Y1*p+X1],top=A+(B-A)*tx;return top+((C+(D-C)*tx)-top)*ty};
 for(let y=0;y<S;y++)for(let x=0;x<S;x++){let v;
  if(kind==='twill')v=.5+Math.sin(((x+y)%8)/8*Math.PI*2)*.25+Math.sin(y/4*Math.PI*2)*.06+(sample(octs[2],x,y)-.5)*.25+(sample(octs[0],x,y)-.5)*.2;
  else v=.5+(sample(octs[3],x,y)-.5)*.5+(sample(octs[2],x,y)-.5)*.3+(sample(octs[0],x,y)-.5)*.2;
  const b=Math.max(0,Math.min(255,v*255))|0,i=(y*S+x)*4;d[i]=d[i+1]=d[i+2]=b;d[i+3]=255}
 g.putImageData(img,0,0);const t=new THREE.CanvasTexture(cv);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=4;return t;
}

// Original turned red-dot optic on a cantilever mount, sized for the carbine's
// flat-top rail (gun space, metres, muzzle toward -Z).
function buildOptic(THREE){
 const o=new THREE.Group();o.name='vm-optic';
 const anod=new THREE.MeshStandardMaterial({color:'#2c2f32',roughness:.42,metalness:.65});
 const rubber=new THREE.MeshStandardMaterial({color:'#1d1e1f',roughness:.85,metalness:0});
 const glass=new THREE.MeshStandardMaterial({color:'#0d1d22',roughness:.05,metalness:.9,emissive:'#0a2128',emissiveIntensity:.4});
 const lathe=(pts,seg=28)=>{const g=new THREE.LatheGeometry(pts.map(([r,y])=>new THREE.Vector2(r,y)),seg);g.rotateX(-Math.PI/2);return g}; // axis -> -Z
 const add=(geo,mat,pos=[0,0,0],rot=[0,0,0])=>{const m=new THREE.Mesh(geo,mat);m.position.set(...pos);m.rotation.set(...rot);o.add(m);return m};
 const cy=.087,z0=.05; // optic axis height, rear face
 add(lathe([[0,0],[.0175,0],[.0185,.004],[.0185,.016],[.0165,.02],[.0155,.02],[.0155,.085],[.0185,.095],[.0195,.1],[.0195,.115],[.0175,.118],[0,.118]]),anod,[0,cy,z0]);
 add(new THREE.CircleGeometry(.0162,28),glass,[0,cy,z0-.1185],[0,Math.PI,0]);
 add(new THREE.CircleGeometry(.016,28),glass,[0,cy,z0+.0005]);
 add(new THREE.TorusGeometry(.0176,.0022,8,28),rubber,[0,cy,z0+.002]);
 const dotTex=(()=>{const c=document.createElement('canvas');c.width=c.height=32;const g=c.getContext('2d'),r=g.createRadialGradient(16,16,0,16,16,15);r.addColorStop(0,'rgba(255,90,70,1)');r.addColorStop(.25,'rgba(255,40,30,.8)');r.addColorStop(1,'rgba(255,0,0,0)');g.fillStyle=r;g.fillRect(0,0,32,32);return new THREE.CanvasTexture(c)})();
 add(new THREE.PlaneGeometry(.006,.006),new THREE.MeshBasicMaterial({map:dotTex,transparent:true,depthWrite:false,depthTest:false,blending:THREE.AdditiveBlending}),[0,cy,z0+.001]);
 add(new THREE.CylinderGeometry(.0085,.0085,.016,18),anod,[0,cy+.021,z0-.052]);
 add(new THREE.CylinderGeometry(.0075,.0075,.004,18),rubber,[0,cy+.031,z0-.052]);
 add(new THREE.CylinderGeometry(.0085,.0085,.016,18),anod,[.021,cy,z0-.052],[0,0,Math.PI/2]);
 for(const z of [z0-.03,z0-.085]){add(new THREE.TorusGeometry(.0185,.0035,8,28),anod,[0,cy,z]);add(new THREE.BoxGeometry(.012,.03,.012),anod,[0,cy-.03,z])}
 add(new THREE.BoxGeometry(.03,.008,.085),anod,[0,.0555,z0-.058]);
 add(new THREE.BoxGeometry(.008,.012,.03),anod,[.017,.05,z0-.058]);
 add(new THREE.CylinderGeometry(.005,.005,.012,12),anod,[.024,.05,z0-.058],[0,0,Math.PI/2]);
 return o;
}

// ---------------------------------------------------------------------------
// Classic procedural carbine (fallback): extruded profiles + lathe parts and
// capsule-built gloved hands.
function buildClassic(THREE,rig){
 const group=new THREE.Group();group.name='vm-classic';rig.add(group);
 const gun=new THREE.Group();group.add(gun);
 const std=(color,roughness,metalness,extra={})=>new THREE.MeshStandardMaterial({color,roughness,metalness,...extra});
 const M={
  anod:std('#3b3f43',.42,.7),steel:std('#2a2c2e',.35,.85),polymer:std('#34373a',.7,.08),coyote:std('#6b5d47',.75,.05),
  glass:std('#0b1a20',.04,.9,{emissive:'#0b2a30',emissiveIntensity:.35}),
  glove:std('#575b5f',.95,0),gloveDark:std('#2a2c2f',.8,.02),sleeve:std('#4d5240',.97,0),
  laser:new THREE.MeshBasicMaterial({color:'#d2402e'})
 };
 applyGrit(THREE,M.glove,'concrete',{scale:.2,space:'object',rough:.2,detail:.35,bump:.3});
 applyGrit(THREE,M.gloveDark,'concrete',{scale:.2,space:'object',rough:.2,detail:.3,bump:.25});
 applyGrit(THREE,M.sleeve,'plaster',{scale:.35,space:'object',rough:.2,detail:.35,bump:.3});
 const add=(geo,mat,parent=gun,pos=[0,0,0],rot=[0,0,0])=>{const o=new THREE.Mesh(geo,mat);o.position.set(...pos);o.rotation.set(...rot);parent.add(o);return o};
 function profile(pts,width,{holes=[],bevel=.0025}={}){
  const s=new THREE.Shape();s.moveTo(pts[0][0],pts[0][1]);
  for(let i=1;i<pts.length;i++){const p=pts[i];if(p.length===4)s.quadraticCurveTo(p[0],p[1],p[2],p[3]);else s.lineTo(p[0],p[1])}s.closePath();
  for(const h of holes){const p=new THREE.Path();p.moveTo(h[0][0],h[0][1]);for(let i=1;i<h.length;i++){const q=h[i];if(q.length===4)p.quadraticCurveTo(q[0],q[1],q[2],q[3]);else p.lineTo(q[0],q[1])}p.closePath();s.holes.push(p)}
  const g=new THREE.ExtrudeGeometry(s,{depth:Math.max(.001,width-bevel*2),bevelEnabled:bevel>0,bevelThickness:bevel,bevelSize:bevel,bevelSegments:2,curveSegments:10});
  g.translate(0,0,-(width-bevel*2)/2);g.rotateY(-Math.PI/2);return g;
 }
 const slot=(u0,u1,v0,v1)=>{const r=(v1-v0)/2;return [[u0+r,v0],[u1-r,v0],[u1,v0,u1,v0+r],[u1,v1,u1-r,v1],[u0+r,v1],[u0,v1,u0,v1-r],[u0,v0,u0+r,v0]]};
 const lathe=(pts,seg=24)=>{const g=new THREE.LatheGeometry(pts.map(([r,y])=>new THREE.Vector2(r,y)),seg);g.rotateX(-Math.PI/2);return g};
 add(profile([[-.11,0],[.16,0],[.16,.055],[.12,.062],[-.09,.062],[-.11,.05]],.05),M.anod);
 add(new THREE.BoxGeometry(.006,.022,.065),M.steel,gun,[.026,.03,-.03]);
 add(new THREE.CylinderGeometry(.009,.009,.03,12),M.anod,gun,[.03,.045,.1],[0,0,Math.PI/2]);
 const bolt=add(new THREE.BoxGeometry(.006,.016,.05),M.steel,gun,[.022,.03,-.01]);
 const charge=add(new THREE.BoxGeometry(.05,.008,.012),M.anod,gun,[0,.058,.15]);
 add(profile([[-.10,0],[.15,0],[.15,-.03],[.10,-.035],[.07,-.035],[.055,-.055],[.0,-.055],[-.012,-.095],[-.07,-.095],[-.075,-.03],[-.10,-.025]],.046,{holes:[slot(.035,.09,-.052,-.037)]}),M.anod);
 add(new THREE.BoxGeometry(.004,.022,.004),M.steel,gun,[0,-.04,.06],[-.3,0,0]);
 add(new THREE.CylinderGeometry(.006,.006,.054,10),M.steel,gun,[0,-.012,.11],[0,0,Math.PI/2]);
 add(profile([[-.005,0],[.035,0],[.04,-.02,.03,-.03],[.04,-.05,.028,-.06],[.042,-.085,.03,-.1],[.025,-.12],[-.012,-.12],[-.02,-.06],[-.015,-.02]],.034,{bevel:.004}),M.polymer,gun,[0,-.035,.085],[-.32,0,0]);
 const mag=new THREE.Group();gun.add(mag);
 add(profile([[.03,0],[-.03,0],[-.036,-.06,-.05,-.13],[.012,-.14],[.008,-.06,.03,0]],.03,{bevel:.003}),M.polymer,mag,[0,-.06,-.035]);
 for(let i=0;i<3;i++)add(new THREE.BoxGeometry(.032,.004,.012),M.polymer,mag,[0,-.17+i*.018,-.05+i*.006],[-.25,0,0]);
 add(new THREE.BoxGeometry(.034,.012,.05),M.gloveDark,mag,[0,-.2,-.07],[-.3,0,0]);
 add(profile([[-.47,-.03],[-.14,-.03],[-.14,.052],[-.47,.052]],.062,{holes:[1,2,3,4,5].map(i=>slot(-.44+i*.055,-.405+i*.055,-.012,.014))}),M.anod,gun,[0,0,0]);
 const railTooth=new THREE.BoxGeometry(.026,.007,.006);
 for(let i=0;i<22;i++)add(railTooth,M.anod,gun,[0,.068,.1-i*.025]);
 add(new THREE.BoxGeometry(.022,.01,.58),M.anod,gun,[0,.06,-.18]);
 add(lathe([[0,0],[.011,0],[.011,.1],[0,.1]]),M.steel,gun,[0,.01,-.47]);
 add(lathe([[0,0],[.024,0],[.026,.006],[.026,.02],[.024,.022],[.024,.17],[.026,.172],[.026,.19],[.02,.198],[.008,.2],[0,.2]],28),M.polymer,gun,[0,.01,-.555]);
 for(let i=0;i<5;i++)add(new THREE.TorusGeometry(.0255,.0016,6,24),M.steel,gun,[0,.01,-.6-i*.025]);
 add(lathe([[0,0],[.024,0],[.026,.012],[.019,.03],[.017,.03],[.017,.12],[.02,.135],[.028,.16],[.028,.175],[0,.175]],28),M.anod,gun,[0,.115,.01]);
 add(new THREE.CircleGeometry(.024,24),M.glass,gun,[0,.115,-.166]);
 for(const z of [-.03,-.1]){add(new THREE.TorusGeometry(.02,.004,8,20),M.anod,gun,[0,.115,z]);add(new THREE.BoxGeometry(.024,.04,.016),M.anod,gun,[0,.087,z])}
 add(new THREE.CylinderGeometry(.009,.009,.014,14),M.anod,gun,[0,.141,-.065]);
 add(new THREE.CylinderGeometry(.009,.009,.014,14),M.anod,gun,[.025,.115,-.065],[0,0,Math.PI/2]);
 const mark=(()=>{const c=document.createElement('canvas');c.width=512;c.height=96;const g=c.getContext('2d');g.clearRect(0,0,512,96);
  g.fillStyle='rgba(205,208,210,.55)';g.font='bold 22px monospace';g.fillText('OTW ARMS  MK-7',18,34);g.font='16px monospace';g.fillText('CAL 6.8 · SN 07-4419-W',18,62);
  g.fillText('SAFE   SEMI   AUTO',300,84);g.strokeStyle='rgba(205,208,210,.4)';g.strokeRect(290,64,200,28);
  for(let i=0;i<260;i++){g.fillStyle=`rgba(190,195,198,${Math.random()*.25})`;g.fillRect(Math.random()*512,Math.random()<.5?Math.random()*6:90+Math.random()*6,2+Math.random()*10,1)}
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t})();
 add(new THREE.PlaneGeometry(.2,.0375),new THREE.MeshStandardMaterial({map:mark,transparent:true,roughness:.6,metalness:.3,polygonOffset:true,polygonOffsetFactor:-2}),gun,[.0245,-.02,.03],[0,Math.PI/2,0]);
 const worn=std('#7d8287',.3,.9);for(const [y,z,l] of [[.062,-.01,.2],[-.03,-.3,.3],[.052,-.3,.3]])for(const x of [-.031,.031])add(new THREE.BoxGeometry(.0015,.0015,l),worn,gun,[x*(y>.06?.8:1),y,z]);
 add(profile([[-.38,-.018],[-.31,-.018],[-.31,.022],[-.38,.022]],.03,{bevel:.003}),M.coyote,gun,[.045,0,0]);
 add(new THREE.CylinderGeometry(.006,.006,.006,10),M.laser,gun,[.05,.012,-.383],[Math.PI/2,0,0]);
 add(new THREE.TorusGeometry(.012,.003,6,12),M.steel,gun,[-.032,-.005,.12],[0,Math.PI/2,0]);
 const capsule=(r,len)=>new THREE.CapsuleGeometry(r,len,4,8);
 function finger(parent,x,y,z,len,curl,mat=M.glove){
  const g=new THREE.Group();g.position.set(x,y,z);parent.add(g);let p=g;
  for(let s=0;s<3;s++){const seg=new THREE.Group();seg.position.set(0,0,s?-len[s-1]:0);seg.rotation.x=curl[s];p.add(seg);
   add(capsule(.0085-s*.0006,len[s]),mat,seg,[0,0,-len[s]/2],[Math.PI/2,0,0]);
   if(s===1)add(new THREE.BoxGeometry(.013,.004,.012),M.gloveDark,seg,[0,.008,-len[s]/2]);p=seg}
  return g}
 function hand(pos,rot,curls,thumb){
  const h=new THREE.Group();h.position.set(...pos);h.rotation.set(...rot);gun.add(h);
  add(profile([[-.045,-.034],[.045,-.034],[.05,0,.045,.034],[-.045,.034],[-.05,0,-.045,-.034]],.03,{bevel:.008}),M.glove,h,[0,0,0],[0,Math.PI/2,0]);
  add(new THREE.BoxGeometry(.074,.008,.05),M.gloveDark,h,[0,.022,-.03]);
  for(let i=0;i<4;i++)finger(h,-.027+i*.018,0,-.06,[.032,.024,.02],curls[i]);
  finger(h,.048,-.004,-.02,[.028,.022,.018],thumb);
  add(new THREE.CylinderGeometry(.036,.034,.045,16),M.gloveDark,h,[0,0,.06],[Math.PI/2,0,0]);
  add(new THREE.BoxGeometry(.06,.012,.03),M.glove,h,[0,.036,.06]);
  add(new THREE.CylinderGeometry(.048,.04,.26,14),M.sleeve,h,[0,0,.2],[Math.PI/2,0,0]);
  add(new THREE.TorusGeometry(.046,.006,6,16),M.sleeve,h,[0,0,.095]);
  return h}
 hand([.0,-.11,.1],[1.05,0,0],[[1.25,1.1,.7],[1.3,1.15,.7],[1.35,1.2,.75],[1.4,1.2,.8]],[.4,.6,.4]);
 hand([-.012,-.05,-.33],[.15,.15,-.9],[[1,.9,.6],[1.05,.95,.6],[1.1,1,.6],[1.1,1,.65]],[.2,.4,.3]);
 const muzzle=new THREE.Object3D();muzzle.position.set(0,.01,-.77);gun.add(muzzle);
 const port=new THREE.Object3D();port.position.set(.03,.03,-.01);gun.add(port);
 gun.position.set(.135,-.145,-.46);gun.rotation.set(.015,.045,0);
 function update(dt,st){
  bolt.position.z=-.01+st.bolt*.04;
  if(st.reload>0){const p=1-st.reload/RELOAD,ease=x=>x<0?0:x>1?1:x*x*(3-2*x);
   const tilt=ease(p/.15)-ease((p-.85)/.15);rig.rotation.z+=tilt*.45;rig.rotation.x+=tilt*.12;rig.position.y-=tilt*.03;
   const out=ease((p-.12)/.15),gone=ease((p-.3)/.12),back=ease((p-.45)/.2);mag.position.set(0,-.05*out-.25*gone+.3*back*(gone>0?1:0),.02*out);if(p>.42&&p<.45)mag.position.y=-.3;
   if(p>.65)mag.position.set(0,0,0);if(p>.65&&p<.72)rig.position.y+=.012*Math.sin((p-.65)/.07*Math.PI);
   const pull=ease((p-.72)/.06)-ease((p-.8)/.05);charge.position.z=.15+pull*.06;rig.rotation.y-=pull*.08}
  else{mag.position.set(0,0,0);charge.position.z=.15}
 }
 return {kind:'classic',group,gun,muzzle,port,update};
}
