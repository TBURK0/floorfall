import {seededRandom} from './map-generator.js';

// Playtest 21. Seed-stable microgeometry material maps for the curated home.
// All data generated client-side once (albedo, bump, roughness); no licensing,
// network, image decoding, or shader extensions needed. These multiply the
// existing intentionally authored per-part colors, not replace them.
export function applyHouseSurfaceQuality(THREE,materials,seed,{quality='high'}={}){
 const size=quality==='ultra'?512:quality==='high'?384:192;
 const recipes={
  siding:{base:222,variation:15,rough:.89,bump:.052,repeat:[2,2],pattern:'lap'},
  plaster:{base:227,variation:13,rough:.94,bump:.028,repeat:[1.45,1.55],pattern:'plaster'},
  wood:{base:222,variation:20,rough:.76,bump:.042,repeat:[2.1,1.65],pattern:'plank'},
  roof:{base:209,variation:23,rough:.96,bump:.050,repeat:[2.55,2.55],pattern:'shingle'},
  tile:{base:223,variation:14,rough:.69,bump:.031,repeat:[1.45,1.45],pattern:'tile'},
  rug:{base:219,variation:19,rough:.98,bump:.024,repeat:[1,1],pattern:'fabric'}
 };
 const textures=[];
 const clamp=v=>Math.max(0,Math.min(255,Math.round(v)));
 function hash(x,y,k){
  let n=(Math.imul(x|0,374761393)+Math.imul(y|0,668265263)+Math.imul(k|0,1274126177))|0;
  n=Math.imul(n^(n>>>13),1274126177);return((n^(n>>>16))>>>0)/4294967295;
 }
 function noise(x,y,scale,key){
  const px=x/scale,py=y/scale,ix=Math.floor(px),iy=Math.floor(py);
  const fx=px-ix,fy=py-iy,s=fx*fx*(3-2*fx),t=fy*fy*(3-2*fy);
  const a=hash(ix,iy,key),b=hash(ix+1,iy,key),c=hash(ix,iy+1,key),d=hash(ix+1,iy+1,key);
  return (a+(b-a)*s)+(c+(d-c)*s-a-(b-a)*s)*t;
 }
 function create(recipe,key){
  const albedo=new Uint8Array(size*size*4),height=new Uint8Array(size*size*4),rough=new Uint8Array(size*size*4);
  const rng=seededRandom('house-material-v3|'+seed+'|'+key);
  const variation=rng()*10,keySeed=Math.floor(rng()*1000000);
  const pat=recipe.pattern;
  for(let y=0;y<size;y++)for(let x=0;x<size;x++){
   const n1=noise(x,y,60,keySeed),n2=noise(x,y,15,keySeed+1),n3=noise(x,y,3,keySeed+2);
   let relief=(n1-.5)*.47+(n2-.5)*.35+(n3-.5)*.18;
   let dark=0,lines=0,colorShift=0;
   if(pat==='lap'){
    const row=(y%34),idx=Math.floor(y/34);
    if(row<3){dark+=57;relief-=.55}
    if(row>=3&&row<7){colorShift+=10;relief+=.26}
    if(row>28){dark+=6;}
    if(x%167<1&&idx%3===0){dark+=7}
    const streak=noise(x,y,120,keySeed+8);
    if(streak>.73&&row>8)dark+=21*(streak-.73)/.27;
   }else if(pat==='plaster'){
    const p=noise(x,y,120,keySeed+6);
    if(p>.68)dark+=25*(p-.68)/.32;
    if(n2<.27&&n1>.58){dark+=17;relief-=.17}
    if(n3>.92)colorShift+=5;
   }else if(pat==='plank'){
    const row=y%54,i=Math.floor(y/54),offset=(i%2)*size*.38;
    const joint=(x+offset)%190;
    if(row<2||joint<2){dark+=53;relief-=.52}
    if(row>=2&&row<5){colorShift+=8;relief+=.18}
    const grain=Math.sin((x*0.46)+noise(x,y,24,keySeed+9)*22);
    colorShift+=grain*7;relief+=grain*.07;
    if(noise(x,y,34,keySeed+16)>.81)dark+=8;
   }else if(pat==='shingle'){
    const row=y%42,i=Math.floor(y/42),joint=(x+(i%2)*37)%75;
    if(row<3||joint<2){dark+=55;relief-=.51}
    if(row>=3&&row<5)colorShift+=7;
    if(joint>66&&row>35){dark+=20;}
    relief+=(n3-.5)*.15;
   }else if(pat==='tile'){
    const row=y%73,col=x%73;
    if(row<3||col<3){dark+=59;relief-=.45}
    if(row>3&&row<8)colorShift+=7;
    if(n1>.76)dark+=7;
   }else if(pat==='fabric'){
    if(x%5===0||y%5===0){dark+=18;relief-=.16}
    if((x+y)%31===0)colorShift+=5;
    const edge=Math.min(x,y,size-x,size-y);
    if(edge>9&&edge<15||edge>27&&edge<32)dark+=22;
   }
   const grains=(n1-.5)*recipe.variation*.8+(n2-.5)*recipe.variation*.7+
    (n3-.5)*recipe.variation*.55;
   const light=recipe.base+grains+colorShift-dark+(variation-5);
   const v=clamp(light),b=clamp(124+relief*76+(dark>30?-45:0));
   const r=clamp((recipe.rough*.83+.16+(n1-.5)*.22)*255);
   const p=(y*size+x)*4;
   albedo[p]=v;albedo[p+1]=clamp(v+(pat==='wood'?3:0));albedo[p+2]=clamp(v+(pat==='plaster'?-2:0));albedo[p+3]=255;
   height[p]=height[p+1]=height[p+2]=b;height[p+3]=255;
   rough[p]=rough[p+1]=rough[p+2]=r;rough[p+3]=255;
  }
  function make(bytes,color=false){
   const tex=new THREE.DataTexture(bytes,size,size,THREE.RGBAFormat);
   tex.wrapS=tex.wrapT=THREE.RepeatWrapping;
   tex.repeat.set(...recipe.repeat);
   tex.magFilter=THREE.LinearFilter;tex.minFilter=THREE.LinearMipmapLinearFilter;
   tex.generateMipmaps=true;tex.anisotropy=quality==='high'?8:4;
   if(color)tex.colorSpace=THREE.SRGBColorSpace;
   tex.needsUpdate=true;textures.push(tex);return tex;
  }
  return {map:make(albedo,true),bumpMap:make(height),roughnessMap:make(rough)};
 }
 // Avoid generating unused extra maps when world is merely previewed.
 for(const [key,recipe] of Object.entries(recipes)){
  const mat=materials[key];if(!mat)continue;
  const maps=create(recipe,key);
  mat.map=maps.map;mat.bumpMap=maps.bumpMap;mat.bumpScale=recipe.bump;
  mat.roughnessMap=maps.roughnessMap;mat.roughness=recipe.rough;
  mat.needsUpdate=true;
 }
 return {textures,quality,dispose(){for(const t of textures)t.dispose()}};
}
