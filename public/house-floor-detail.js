// Playtest 22: atmospheric floor stories are FLAT TEXTURES, not clutter meshes.
// A single transparent decal sheet per level creates scuffs, subtle dirt,
// dropped paper and socks without ever changing the collision plan.
export function referenceHouseFloorMarks(b,roomSpec){
 const seed=String(b.id||'house').split('').reduce((h,c)=>Math.imul(h^c.charCodeAt(0),16777619)>>>0,2166136261);
 const random=(n)=>{let x=(seed+Math.imul(n+1,2654435761))|0;
  x^=x>>>16;x=Math.imul(x,2246822507);x^=x>>>13;return((x>>>0)%10000)/10000};
 const {W,D,F}=roomSpec,marks=[];
 for(const floor of [-1,0,1]){
  // A few tiny tonal stains, not visible piles of props.
  const n=floor===-1?8:floor===0?5:4;
  for(let i=0;i<n;i++){
   const u=(random(i+floor*30+121)-.5)*Math.min(W-6,9.1);
   const v=(random(i+floor*30+246)-.5)*(D-3.2);
   marks.push({floor,type:floor===-1?'water':'scuff',u,v,
    width:.26+random(i+62)*.72,depth:.18+random(i+73)*.48,
    rotation:random(i+37)*Math.PI*2,alpha:floor===-1?.15:.095});
  }
 }
 // Distinct room-scale hints: recognizable when inspecting, not a carpet of
 // 3D props and not in the 3.86 m central corridor.
 const west=-W/2+Math.max(2.55,Math.min(2.95,W*.205))+1.55;
 const east=W/2-Math.max(2.55,Math.min(2.95,W*.205))-1.58;
 marks.push(
  {floor:1,type:'sock',u:east,v:-D/2+3.15,width:.33,depth:.53,rotation:-.43,alpha:.67},
  {floor:1,type:'sock',u:east-.42,v:-D/2+3.58,width:.31,depth:.51,rotation:.74,alpha:.56},
  {floor:1,type:'fabric',u:west,v:D/2-3.65,width:.42,depth:.29,rotation:.18,alpha:.16},
  {floor:0,type:'paper',u:west,v:-D/2+4.0,width:.34,depth:.42,rotation:.23,alpha:.19},
  {floor:0,type:'scuff',u:west+.38,v:D/2-3.8,width:.50,depth:.32,rotation:1.28,alpha:.17},
  {floor:-1,type:'water',u:west,v:D/2-4.4,width:1.40,depth:.54,rotation:0,alpha:.14}
 );
 return marks;
}
export function createHouseFloorDetail(THREE,b,interior,{resolution=384}={}){
 if(!interior?.reference||!interior.roomSpec)return null;
 const room=interior.roomSpec,{W,D,F,side}=room,stairW=Math.max(2.55,Math.min(2.95,W*.205));
 const width=W-2*stairW-.14,depth=D-.62;
 const marks=referenceHouseFloorMarks(b,room),group=new THREE.Group();
 group.name='REFERENCE HOUSE · BAKED FLOOR DRESSING (NON-COLLIDING)';
 const textures=[],geometries=[],materials=[];
 function paintFloor(floor){
  const canvas=document.createElement('canvas');canvas.width=resolution;canvas.height=resolution;
  const ctx=canvas.getContext('2d');if(!ctx)return null;
  ctx.clearRect(0,0,resolution,resolution);
  const factor=resolution/Math.max(width,depth);
  function xy(u,v){return [resolution/2+u*factor,resolution/2+v*factor]}
  const subset=marks.filter(m=>m.floor===floor);
  // Fine stain pigment is translucent: visual storytelling instead of clutter.
  for(const m of subset){
   const [x,y]=xy(m.u,m.v),w=m.width*factor,h=m.depth*factor;
   ctx.save();ctx.translate(x,y);ctx.rotate(m.rotation||0);
   if(m.type==='sock'){
    ctx.fillStyle='rgba(192,185,169,'+m.alpha+')';
    ctx.beginPath();ctx.moveTo(-w*.24,-h*.48);ctx.lineTo(w*.24,-h*.48);
    ctx.lineTo(w*.24,h*.13);ctx.bezierCurveTo(w*.55,h*.10,w*.57,h*.42,w*.21,h*.47);
    ctx.lineTo(-w*.25,h*.38);ctx.closePath();ctx.fill();
    ctx.strokeStyle='rgba(106,102,94,.20)';ctx.lineWidth=Math.max(1,factor*.026);ctx.stroke();
    ctx.fillStyle='rgba(131,130,121,.26)';ctx.fillRect(-w*.24,-h*.42,w*.48,h*.10);
   }else if(m.type==='paper'){
    ctx.fillStyle='rgba(185,181,162,'+m.alpha+')';
    ctx.fillRect(-w*.5,-h*.5,w,h);
    ctx.fillStyle='rgba(105,100,91,.16)';
    for(let i=0;i<3;i++)ctx.fillRect(-w*.38,-h*.28+i*h*.19,w*.53,h*.026);
   }else if(m.type==='fabric'){
    ctx.fillStyle='rgba(145,144,132,'+m.alpha+')';
    ctx.beginPath();ctx.ellipse(0,0,w*.51,h*.50,0,0,Math.PI*2);ctx.fill();
    ctx.strokeStyle='rgba(202,190,172,.12)';ctx.lineWidth=1;ctx.stroke();
   }else{
    const gradient=ctx.createRadialGradient(0,0,0,0,0,Math.max(w,h)*.58);
    gradient.addColorStop(0,'rgba('+(floor===-1?'60,89,86':'85,80,66')+','+m.alpha+')');
    gradient.addColorStop(1,'rgba(72,71,60,0)');
    ctx.fillStyle=gradient;ctx.beginPath();
    ctx.ellipse(0,0,w*.6,h*.60,0,0,Math.PI*2);ctx.fill();
   }
   ctx.restore();
  }
  const texture=new THREE.CanvasTexture(canvas);
  texture.colorSpace=THREE.SRGBColorSpace;
  texture.anisotropy=4;texture.needsUpdate=true;
  const material=new THREE.MeshBasicMaterial({map:texture,transparent:true,
   depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2,
   toneMapped:false,side:THREE.DoubleSide});
  const geometry=new THREE.PlaneGeometry(width,depth);
  geometry.rotateX(-Math.PI/2);
  const mesh=new THREE.Mesh(geometry,material);
  // The house local U,V axes are rotated into cardinal front-entrance axes.
  const yaw=side==='north'?Math.PI:side==='east'?-Math.PI/2:side==='west'?Math.PI/2:0;
  mesh.rotation.y=yaw;
  mesh.position.set(b.worldX,floor*F+.025,b.worldZ);
  mesh.receiveShadow=false;mesh.castShadow=false;mesh.renderOrder=7;
  mesh.userData.decorative=true;mesh.userData.collision=false;
  group.add(mesh);textures.push(texture);materials.push(material);geometries.push(geometry);
 }
 for(const floor of [-1,0,1])paintFloor(floor);
 return {group,marks,dispose(){
  for(const x of textures)x.dispose();for(const m of materials)m.dispose();
  for(const g of geometries)g.dispose();
 }};
}
