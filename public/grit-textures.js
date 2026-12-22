// OUTSIDE THE WALL — procedural "grit" surface system (original artwork).
// Each surface is one tileable 512² texture packed as
//   R = albedo detail (0.5 = neutral), G = roughness, B = height
// and is applied with world-space triplanar projection, so instanced boxes of
// any size get correctly scaled brick/concrete without UV stretching. Height
// drives screen-space bump (derivative normal perturbation), and one shared
// `wet` uniform darkens and glosses every gritty surface when it rains.
const cache=new Map();
export const gritState={wet:{value:0}};

function noiseFactory(seed){
 let s=seed>>>0||1;const rnd=()=>(s=Math.imul(s^s>>>15,2246822519)+0x9e3779b9>>>0)/4294967296;
 const N=256,perm=new Uint8Array(512),grad=new Float32Array(256);for(let i=0;i<256;i++){perm[i]=i;grad[i]=rnd()}
 for(let i=255;i>0;i--){const j=Math.floor(rnd()*(i+1));[perm[i],perm[j]]=[perm[j],perm[i]]}for(let i=0;i<256;i++)perm[i+256]=perm[i];
 // Tileable value noise at integer period p.
 function vnoise(x,y,p){const xi=Math.floor(x),yi=Math.floor(y),xf=x-xi,yf=y-yi,u=xf*xf*(3-2*xf),v=yf*yf*(3-2*yf);
  const h=(a,b)=>grad[perm[(perm[((a%p)+p)%p&255]+(((b%p)+p)%p))&511]];
  return (h(xi,yi)*(1-u)+h(xi+1,yi)*u)*(1-v)+(h(xi,yi+1)*(1-u)+h(xi+1,yi+1)*u)*v}
 function fbm(x,y,p,oct=5){let a=0,amp=.5,f=1;for(let i=0;i<oct;i++){a+=vnoise(x*f,y*f,p*f)*amp;amp*=.5;f*=2}return a}
 return {rnd,vnoise,fbm};
}
const clamp=(v,a=0,b=1)=>v<a?a:v>b?b:v;

const GENERATORS={
 concrete(n,x,y){const f=n.fbm(x*8,y*8,8),fine=n.vnoise(x*96,y*96,96),pit=n.vnoise(x*48,y*48,48)>.86?-.25:0;
  const streak=n.fbm(x*24,y*1.5,24,3)*Math.pow(1-y,.6)*.5; // runoff stains from the top edge
  const seam=(Math.abs(((x*2)%1)-.5)>.495||Math.abs(((y*2)%1)-.5)>.496)?-.18:0; // formwork panel joints
  return [.5+(f-.5)*.35+(fine-.5)*.12-streak*.45+pit+seam,.75+(f-.5)*.2+streak*.1,.55+(f-.5)*.3+pit*1.2+seam*1.5+(fine-.5)*.15]},
 plaster(n,x,y){const f=n.fbm(x*5,y*5,5),crack=Math.abs(n.fbm(x*6,y*6,6,4)-.5)<.012?1:0,stain=clamp(n.fbm(x*3,y*3,3)*1.6-.7);
  return [.52+(f-.5)*.25-crack*.1-stain*.22,.82-stain*.15,.6+(f-.5)*.2-crack*.12]},
 brick(n,x,y){const rows=16,cols=6,ry=y*rows,row=Math.floor(ry),bx=x*cols+(row%2)*.5,col=Math.floor(bx),fx=bx-col,fy=ry-row;
  const mortar=fx<.045||fy<.09;const id=n.vnoise(col*7.13+.5,row*3.71+.5,4096),edge=Math.min(fx,1-fx,fy*2.2,(1-fy)*2.2);
  const chip=n.vnoise(x*120,y*120,120)>.8&&edge<.08,grain=n.vnoise(x*160,y*160,160),soot=clamp(n.fbm(x*3,y*3,3)*1.5-.55);
  if(mortar)return [.62+(grain-.5)*.15-soot*.2,.95,.18+(grain-.5)*.1];
  return [.42+(id-.5)*.35+(grain-.5)*.14-(chip?.12:0)-soot*.25,.7+(grain-.5)*.15,.75+(grain-.5)*.12-(chip?.35:0)-clamp(.08-edge)*3]},
 corrugated(n,x,y){const ridge=.5+.5*Math.sin(x*Math.PI*2*10),rust=clamp(n.fbm(x*4,y*4,4)*1.9-.9+(1-y)*.15),dent=n.fbm(x*3,y*6,3,3);
  const streak=n.fbm(x*40,y*2,40,2)*rust;
  return [.55+(ridge-.5)*.05-rust*.32-streak*.2,.45+rust*.45,ridge*.75+(dent-.5)*.3]},
 metal(n,x,y){const brushed=n.vnoise(x*4,y*220,4),rust=clamp(n.fbm(x*5,y*5,5)*2.1-1.15),scratch=n.vnoise(x*300,y*6,300)>.93?1:0;
  return [.5+(brushed-.5)*.18-rust*.3+scratch*.15,.38+rust*.5-scratch*.15+(brushed-.5)*.1,.5+rust*.25-scratch*.2]},
 asphalt(n,x,y){const g=n.vnoise(x*200,y*200,200),f=n.fbm(x*6,y*6,6),crack=Math.abs(n.fbm(x*4,y*4,4,5)-.5)<.01?1:0,patch=n.vnoise(x*3,y*3,3)>.72?1:0;
  const oil=clamp(n.fbm(x*5+3,y*5,5)*2-1.25);
  return [.45+(g-.5)*.1+(f-.5)*.22-crack*.25+patch*.06-oil*.25,.85-oil*.5-patch*.08,.55+(g-.5)*.12-crack*.45+patch*.05]}
};

function makeTexture(THREE,type){
 if(cache.has(type))return cache.get(type);
 const size=512,c=document.createElement('canvas');c.width=c.height=size;const ctx=c.getContext('2d',{alpha:false}),img=ctx.createImageData(size,size);
 const n=noiseFactory([...type].reduce((a,ch)=>a*31+ch.charCodeAt(0),7)),gen=GENERATORS[type];
 for(let y=0;y<size;y++)for(let x=0;x<size;x++){const [a,r,h]=gen(n,x/size,y/size),i=(y*size+x)*4;img.data[i]=clamp(a)*255;img.data[i+1]=clamp(r)*255;img.data[i+2]=clamp(h)*255;img.data[i+3]=255}
 ctx.putImageData(img,0,0);
 const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.colorSpace=THREE.NoColorSpace;t.anisotropy=8;t.generateMipmaps=true;t.minFilter=THREE.LinearMipmapLinearFilter;
 cache.set(type,t);return t;
}

// Patch a MeshStandardMaterial in place. scale = metres per texture tile.
export function applyGrit(THREE,material,type,{scale=4,bump=1,detail=1,rough=1,space='world'}={}){
 if(!GENERATORS[type]||material.userData.grit)return material;
 const tex=makeTexture(THREE,type);material.userData.grit=type;
 const prev=material.onBeforeCompile;
 material.onBeforeCompile=(sh,r)=>{prev?.(sh,r);
  Object.assign(sh.uniforms,{tGrit:{value:tex},uGritScale:{value:1/scale},uGritBump:{value:bump},uGritDetail:{value:detail},uGritRough:{value:rough},uWet:gritState.wet});
  sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vGritPos;varying vec3 vGritNrm;')
   .replace('#include <project_vertex>',`#include <project_vertex>
    vec4 gW=vec4(transformed,1.);vec3 gN=objectNormal;
    #ifdef USE_INSTANCING
     gW=instanceMatrix*gW;gN=mat3(instanceMatrix)*gN;
    #endif
    ${space==='object'?'vGritPos=transformed;vGritNrm=normalize(objectNormal);':'gW=modelMatrix*gW;vGritPos=gW.xyz;vGritNrm=normalize(mat3(modelMatrix)*gN);'}`);
  sh.fragmentShader=sh.fragmentShader.replace('#include <common>',`#include <common>
   varying vec3 vGritPos;varying vec3 vGritNrm;uniform sampler2D tGrit;uniform float uGritScale,uGritBump,uGritDetail,uGritRough,uWet;
   vec3 gritSample(){vec3 w=pow(abs(vGritNrm),vec3(4.));w/=(w.x+w.y+w.z+1e-5);vec3 p=vGritPos*uGritScale;
    // Walls: u runs along the wall, v runs DOWN from above so stains drip downward.
    return texture2D(tGrit,vec2(p.z,-p.y)).rgb*w.x+texture2D(tGrit,vec2(p.x,p.z)).rgb*w.y+texture2D(tGrit,vec2(p.x,-p.y)).rgb*w.z;}
   vec3 gritBump(vec3 n,float h){vec3 vp=-vViewPosition,dpx=dFdx(vp),dpy=dFdy(vp);float dhx=dFdx(h),dhy=dFdy(h);
    vec3 r1=cross(dpy,n),r2=cross(n,dpx);float det=dot(dpx,r1);vec3 g=sign(det)*(dhx*r1+dhy*r2);return normalize(abs(det)*n-g*uGritBump*.6);}`)
   .replace('#include <map_fragment>',`#include <map_fragment>
    vec3 grit=gritSample();
    float wetMask=uWet*(abs(vGritNrm.y)>.5?1.:.7);
    diffuseColor.rgb*=mix(1.,.3+grit.r*1.4,uGritDetail)*(1.-wetMask*.35);`)
   .replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
    roughnessFactor=clamp(roughnessFactor*mix(1.,.45+grit.g*1.1,uGritRough)*(1.-wetMask*.6),.04,1.);`)
   .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
    normal=gritBump(normal,grit.b);`);
 };
 material.customProgramCacheKey=()=>'grit-'+type+space;
 material.needsUpdate=true;return material;
}

// Pick a grit type for an untextured imported material from its name/colour.
const NAMED={roof:'corrugated',cargo:'corrugated',cladding:'corrugated',steel:'metal',rust:'metal',hazard:'metal','cream-pack':'plaster','red-pack':'plaster','blue-pack':'plaster',paint:'plaster',concrete:'concrete'};
const SKIP=/glass|glazing|window|lamp|light|emiss|screen|sign|tile|timber|wood|fabric|rug/;
export function guessGrit(material,meshName=''){
 const n=(material.name+' '+meshName).toLowerCase(),c=material.color;
 if(SKIP.test(material.name.toLowerCase()))return null;
 if(NAMED[material.name.toLowerCase()])return NAMED[material.name.toLowerCase()];
 if(/glass|window|light|lamp|emiss|screen|sign/.test(n)||material.transparent||material.emissiveIntensity>.3&&material.emissive?.getHex())return null;
 if(/brick/.test(n))return 'brick';if(/road|asphalt|street|ground|floor_ext|pavement/.test(n))return 'asphalt';
 if(/metal|steel|rail|pipe|door|shutter|roof/.test(n)||material.metalness>.4)return /roof|shutter/.test(n)?'corrugated':'metal';
 if(/plaster|interior|wall_int|ceiling/.test(n))return 'plaster';
 if(c&&c.r>c.b*1.25&&c.r>.25&&c.g<c.r*.8)return 'brick';
 return 'concrete';
}

// ---------------------------------------------------------------------------
// Photo-scanned CC0 surfaces (Poly Haven, see assets/cc0-textures/credits.json)
// Same world-space triplanar projection as grit, but with real albedo,
// roughness and a tangent-space normal map blended per axis ("whiteout"
// blend) and rotated into view space. Tint multiplies the photo albedo.
const photoCache=new Map();
export const PHOTO_SETS=['dark_brick_wall','dirty_concrete','worn_asphalt','rusty_metal_02','rusty_corrugated_iron','worn_plaster_wall','concrete_floor_worn_001'];
function photoMaps(THREE,id){
 if(photoCache.has(id))return photoCache.get(id);
 const L=new THREE.TextureLoader(),base='./assets/cc0-textures/'+id+'/';
 const load=(f,srgb)=>{const t=L.load(base+f);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;t.colorSpace=srgb?THREE.SRGBColorSpace:THREE.NoColorSpace;return t};
 const maps={diff:load('diff.jpg',true),nor:load('nor.jpg'),rough:load('rough.jpg'),disp:load('disp.jpg')};photoCache.set(id,maps);return maps;
}
export function applyPhoto(THREE,material,id,{scale=3,tint=null,normal=1,depth=.035,space='world'}={}){
 if(new URLSearchParams(location.search).get('relief')==='0')depth=0;
 if(!PHOTO_SETS.includes(id)||material.userData.photo)return material;
 const maps=photoMaps(THREE,id);material.userData.photo=id;
 const tintColor=new THREE.Color(tint??'#ffffff');material.color.set('#ffffff');
 material.onBeforeCompile=sh=>{
  Object.assign(sh.uniforms,{tPDiff:{value:maps.diff},tPNor:{value:maps.nor},tPRough:{value:maps.rough},tPDisp:{value:maps.disp},uPDepth:{value:space==='world'?depth:0},uPScale:{value:1/scale},uPTint:{value:tintColor},uPNormal:{value:normal},uWet:gritState.wet});
  sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vPPos;varying vec3 vPNrm;')
   .replace('#include <project_vertex>',`#include <project_vertex>
    vec4 pW=vec4(transformed,1.);vec3 pN=objectNormal;
    #ifdef USE_INSTANCING
     pW=instanceMatrix*pW;pN=mat3(instanceMatrix)*pN;
    #endif
    ${space==='object'?'vPPos=transformed;vPNrm=normalize(objectNormal);':'pW=modelMatrix*pW;vPPos=pW.xyz;vPNrm=normalize(mat3(modelMatrix)*pN);'}`);
  sh.fragmentShader=sh.fragmentShader.replace('#include <common>',`#include <common>
   varying vec3 vPPos;varying vec3 vPNrm;uniform sampler2D tPDiff,tPNor,tPRough,tPDisp;uniform float uPScale,uPNormal,uWet,uPDepth;uniform vec3 uPTint;
   // Relief (parallax occlusion) mapping on the dominant projection axis:
   // march the view ray through the height field and shift the lookup so
   // recesses (mortar, cracks, corrugation troughs) occlude correctly.
   float pH(vec3 p,vec3 a){vec2 uv=a.x!=0.?p.zy:a.y!=0.?p.xz:p.xy;return texture2D(tPDisp,uv).r;}
   vec3 pPom(vec3 p,vec3 n,vec3 w){
    float fade=uPDepth*smoothstep(28.,6.,distance(cameraPosition,vPPos));if(fade<=1e-4)return vec3(0.);
    vec3 a=w.x>w.y&&w.x>w.z?vec3(sign(n.x),0.,0.):w.y>w.z?vec3(0.,sign(n.y),0.):vec3(0.,0.,sign(n.z));
    if(max(w.x,max(w.y,w.z))<.6)return vec3(0.);
    vec3 V=normalize(cameraPosition-vPPos);float nv=max(dot(V,a),.2);
    vec3 dir=-(V-a*dot(V,a))/nv*fade;
    const int N=14;float layer=1./float(N),cur=0.,h=pH(p,a),prevH=h,prevCur=0.;vec3 off=vec3(0.);
    for(int i=0;i<N;i++){if(cur>=1.-h)break;prevCur=cur;prevH=h;cur+=layer;off=dir*cur;h=pH(p+off,a);}
    float after=(1.-h)-cur,before=(1.-prevH)-prevCur,t=after/(after-before+1e-5);
    return dir*mix(cur,prevCur,clamp(t,0.,1.));}
   vec3 pW3(){vec3 w=pow(abs(vPNrm),vec3(4.));return w/(w.x+w.y+w.z+1e-5);}
   vec3 pTri(sampler2D t,vec3 p,vec3 w){return texture2D(t,p.zy).rgb*w.x+texture2D(t,p.xz).rgb*w.y+texture2D(t,p.xy).rgb*w.z;}`)
   .replace('#include <map_fragment>',`#include <map_fragment>
    vec3 pP=vPPos*uPScale,pw=pW3();pP+=pPom(pP,normalize(vPNrm),pw);
    float pWet=uWet*(abs(vPNrm.y)>.5?1.:.7);
    diffuseColor.rgb*=pTri(tPDiff,pP,pw)*uPTint*(1.-pWet*.35);`)
   .replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
    roughnessFactor=clamp(pTri(tPRough,pP,pw).g*(1.-pWet*.65),.04,1.);`)
   .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
    {vec3 n=normalize(vPNrm);
     vec3 tx=texture2D(tPNor,pP.zy).xyz*2.-1.,ty=texture2D(tPNor,pP.xz).xyz*2.-1.,tz=texture2D(tPNor,pP.xy).xyz*2.-1.;
     tx.xy*=uPNormal;ty.xy*=uPNormal;tz.xy*=uPNormal;
     vec3 nx=vec3(tx.xy+n.zy,abs(tx.z)*n.x),ny=vec3(ty.xy+n.xz,abs(ty.z)*n.y),nz=vec3(tz.xy+n.xy,abs(tz.z)*n.z);
     vec3 wn=normalize(nx.zyx*pw.x+ny.xzy*pw.y+nz.xyz*pw.z);
     normal=normalize((viewMatrix*vec4(wn,0.)).xyz);}`);
 };
 material.customProgramCacheKey=()=>'photo-'+id+space;material.needsUpdate=true;return material;
}
