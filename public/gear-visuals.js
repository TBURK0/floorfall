// Crafting slice 5 presentation: station models, rare pickup models, Jet Pack and Grav Boots on the avatar.
// Procedural low-poly meshes only (no new asset files). Every effect is bounded and reused.
export function createGearVisuals({THREE,scene,avatar}){
 const std=(color,o={})=>new THREE.MeshStandardMaterial({color,roughness:.6,metalness:.3,...o});
 const steel=std(0x48545a,{metalness:.7,roughness:.35}),dark=std(0x23292c),wood=std(0x6b4a2f,{metalness:0,roughness:.85});
 const mesh=(geo,m,x=0,y=0,z=0,parent)=>{const o=new THREE.Mesh(geo,m);o.position.set(x,y,z);o.castShadow=true;o.receiveShadow=true;parent?.add(o);return o};
 const animated=[];

 // Workbench: plank top, steel legs, vise, tool rack and a flickering work lamp. flash() = welding sparks.
 function bench(x,z){
  const g=new THREE.Group();g.position.set(x,0,z);scene.add(g);
  mesh(new THREE.BoxGeometry(2.6,.14,1.3),wood,0,1,0,g);
  for(const [lx,lz] of [[-1.15,-.5],[1.15,-.5],[-1.15,.5],[1.15,.5]])mesh(new THREE.BoxGeometry(.12,1,.12),steel,lx,.5,lz,g);
  mesh(new THREE.BoxGeometry(2.3,.08,1),dark,0,.35,0,g);
  const vise=mesh(new THREE.BoxGeometry(.4,.3,.3),steel,-.9,1.22,.3,g);mesh(new THREE.CylinderGeometry(.03,.03,.6,6),steel,0,0,.3,vise).rotation.x=Math.PI/2;
  const rack=mesh(new THREE.BoxGeometry(2.4,1.1,.08),dark,0,1.7,-.62,g);
  for(let i=0;i<5;i++){const tool=mesh(new THREE.BoxGeometry(.06,.5-.06*i,.04),steel,-.9+i*.42,0,.07,rack);tool.rotation.z=(i%2?.15:-.15)}
  const bulbMat=new THREE.MeshBasicMaterial({color:0xffd99a}),bulb=mesh(new THREE.SphereGeometry(.09,8,6),bulbMat,.95,2.35,-.45,g);
  mesh(new THREE.CylinderGeometry(.02,.02,.6,5),steel,.95,2.05,-.55,g);
  const lamp=new THREE.PointLight(0xffc27a,6,7,2);lamp.position.set(.95,2.2,-.3);g.add(lamp);
  const sparks=[];for(let i=0;i<14;i++){const s=mesh(new THREE.BoxGeometry(.05,.05,.05),new THREE.MeshBasicMaterial({color:0xffc95c}),0,0,0,g);s.visible=false;sparks.push({s,v:new THREE.Vector3()})}
  let sparkTime=0;
  animated.push((t,dt)=>{
   const flicker=.85+.15*Math.sin(t*23)*Math.sin(t*7.3);lamp.intensity=6*flicker;bulbMat.color.setRGB(flicker,flicker*.85,flicker*.6);
   sparkTime=Math.max(0,sparkTime-dt);
   for(const p of sparks){if(!p.s.visible)continue;p.v.y-=14*dt;p.s.position.addScaledVector(p.v,dt);if(p.s.position.y<1.05||sparkTime===0)p.s.visible=false}
  });
  return {group:g,flash(){sparkTime=.7;for(const p of sparks){p.s.visible=true;p.s.position.set(-.9,1.35,.3);p.v.set((Math.random()-.5)*4,2+Math.random()*3,(Math.random()-.5)*4)}}};
 }

 // Forge: stone plinth, glowing crucible, a floating crystal that spins faster while charging. flash() = shockwave ring.
 function forge(x,z){
  const g=new THREE.Group();g.position.set(x,0,z);scene.add(g);
  const stone=std(0x3b3640,{metalness:.1,roughness:.9});
  mesh(new THREE.CylinderGeometry(1,1.2,.8,8),stone,0,.4,0,g);
  const glowMat=std(0x2a0f4a,{emissive:0x8a3cff,emissiveIntensity:1.2});
  mesh(new THREE.CylinderGeometry(.75,.55,.35,16,1,true),steel,0,.98,0,g);
  mesh(new THREE.CircleGeometry(.7,16),glowMat,0,1.05,0,g).rotation.x=-Math.PI/2;
  for(let i=0;i<4;i++){const a=i*Math.PI/2+Math.PI/4;mesh(new THREE.BoxGeometry(.14,1.6,.14),stone,Math.cos(a)*.95,1.4,Math.sin(a)*.95,g)}
  const crystalMat=std(0xc9a2ff,{emissive:0x9b55ff,emissiveIntensity:1,metalness:.1,roughness:.15,transparent:true,opacity:.92});
  const gem=mesh(new THREE.OctahedronGeometry(.32),crystalMat,0,2.1,0,g);gem.scale.y=1.6;gem.castShadow=false;
  const light=new THREE.PointLight(0xa45cff,8,9,2);light.position.set(0,2,0);g.add(light);
  const ring=mesh(new THREE.TorusGeometry(1,.05,6,32),new THREE.MeshBasicMaterial({color:0xc8a0ff,transparent:true,opacity:0}),0,1.1,0,g);ring.rotation.x=Math.PI/2;ring.castShadow=false;ring.visible=false;
  let surge=0;
  animated.push((t,dt)=>{
   surge=Math.max(0,surge-dt*.8);
   gem.rotation.y+=dt*(1.2+surge*12);gem.position.y=2.1+Math.sin(t*1.7)*.12;
   const pulse=.8+.2*Math.sin(t*3)+surge*2;light.intensity=8*pulse;crystalMat.emissiveIntensity=pulse;glowMat.emissiveIntensity=1.2*pulse;
   ring.visible=surge>0;ring.scale.setScalar(1+(1-surge)*2.2);ring.material.opacity=surge*.9;
  });
  return {group:g,flash(){surge=1}};
 }

 // Rare pickups: each rare has its own silhouette so players recognise it on sight.
 function rareMesh(kind,color){
  const g=new THREE.Group(),glow=std(color,{emissive:color,emissiveIntensity:.9});
  if(kind==='jetTurbine'){
   mesh(new THREE.CylinderGeometry(.42,.5,.6,14,1,true),steel,0,0,0,g).rotation.x=Math.PI/2;
   const fan=new THREE.Group();g.add(fan);for(let i=0;i<6;i++){const b=mesh(new THREE.BoxGeometry(.06,.36,.04),glow,0,.18,0);const arm=new THREE.Group();arm.rotation.z=i*Math.PI/3;arm.add(b);b.rotation.y=.5;fan.add(arm)}
   mesh(new THREE.SphereGeometry(.09,8,6),glow,0,0,0,fan);
   animated.push((t,dt)=>{fan.rotation.z+=dt*14});
  }else if(kind==='gravityLens'){
   const lens=mesh(new THREE.SphereGeometry(.4,20,10),std(color,{emissive:color,emissiveIntensity:.8,transparent:true,opacity:.75,roughness:.05}),0,0,0,g);lens.scale.z=.3;
   const rings=[0,1].map(i=>{const r=mesh(new THREE.TorusGeometry(.6+i*.15,.025,6,36),new THREE.MeshBasicMaterial({color}),0,0,0,g);return r});
   animated.push(t=>{rings[0].rotation.set(t*1.3,t*.7,0);rings[1].rotation.set(-t*.9,0,t*1.1);lens.rotation.y=t*.6});
  }else{
   mesh(new THREE.OctahedronGeometry(.45),glow,0,0,0,g);
   const halo=mesh(new THREE.TorusGeometry(.7,.035,6,28),new THREE.MeshBasicMaterial({color}),0,0,0,g);halo.rotation.x=Math.PI/2;
  }
  g.userData.glow=glow;return g;
 }

 // Jet Pack: twin tanks on the back with nozzle flames that burst on use and idle-flicker while airborne.
 const jet=new THREE.Group();jet.visible=false;jet.position.set(0,1.35,.3);avatar.add(jet);
 const jetMetal=std(0x5d666b,{metalness:.8,roughness:.3,emissive:0x5a1fc0,emissiveIntensity:0});
 mesh(new THREE.BoxGeometry(.5,.55,.14),dark,0,0,-.05,jet);
 const flames=[];
 for(const s of [-1,1]){
  mesh(new THREE.CylinderGeometry(.13,.13,.7,10),jetMetal,s*.17,.05,.1,jet);
  mesh(new THREE.ConeGeometry(.1,.16,10,1,true),steel,s*.17,-.38,.1,jet).rotation.x=Math.PI;
  const flame=mesh(new THREE.ConeGeometry(.11,.6,10),new THREE.MeshBasicMaterial({color:0x7fd3ff,transparent:true,opacity:.85}),s*.17,-.75,.1,jet);flame.rotation.x=Math.PI;flame.castShadow=false;flame.scale.setScalar(.01);flames.push(flame);
 }
 let thrust=0;

 // Grav Boots: glowing ankle rings; each air jump leaves a ring in the world that expands and fades.
 const boots=new THREE.Group();boots.visible=false;avatar.add(boots);
 const bootMat=std(0x1f2a30,{emissive:0x46e0ff,emissiveIntensity:.6});
 for(const x of [-.23,.23]){mesh(new THREE.BoxGeometry(.3,.22,.38),dark,x,.11,.04,boots);mesh(new THREE.TorusGeometry(.18,.035,6,20),bootMat,x,.3,0,boots).rotation.x=Math.PI/2}
 const shocks=[0,1,2].map(()=>{const r=mesh(new THREE.TorusGeometry(.5,.05,6,32),new THREE.MeshBasicMaterial({color:0x7ff0ff,transparent:true,opacity:0}));r.rotation.x=Math.PI/2;r.castShadow=false;scene.add(r);return {r,life:0}});
 let shockIndex=0,bootKick=0;

 return {
  bench,forge,rareMesh,
  jetBurst(){thrust=1},
  airJump(pos){const s=shocks[shockIndex++%shocks.length];s.life=1;s.r.position.set(pos.x,pos.y+.1,pos.z);bootKick=1},
  // equip: {jet, jetCharged, boots, bootsCharged}; airborne keeps a pilot flame on the jets.
  update(t,dt,equip,airborne){
   for(const f of animated)f(t,dt);
   jet.visible=!!equip.jet;boots.visible=!!equip.boots;
   jetMetal.emissiveIntensity=equip.jetCharged?.7:0;
   thrust=Math.max(0,thrust-dt*2.2);
   const idle=airborne&&equip.jet?.18:0,power=Math.max(idle,thrust);
   for(const f of flames){f.scale.set(.6+power*.6,.05+power*(1.4+Math.random()*.4),.6+power*.6);f.material.color.setHex(equip.jetCharged?0xc79bff:0x7fd3ff)}
   bootKick=Math.max(0,bootKick-dt*3);bootMat.emissiveIntensity=(equip.bootsCharged?1.1:.6)+bootKick*2+.15*Math.sin(t*5);
   for(const s of shocks){if(s.life<=0){s.r.material.opacity=0;continue}s.life=Math.max(0,s.life-dt*2);s.r.scale.setScalar(1+(1-s.life)*4);s.r.material.opacity=s.life*.8}
  }
 };
}
