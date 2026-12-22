import {seededRandom} from './map-generator.js';

// Small procedurally generated surface textures. Original artwork generated
// at runtime; no network dependency, no copied textures, no asset licensing risk.
// Real CC0 PBR texture maps / GLBs can replace these later via the asset manifest.
export function applyWorldTextures(THREE,materials,seed){
 const specs=[
  ['concrete','plaster',186,7],
  ['metal','steel',199,10],
  ['road','asphalt',213,10],
  ['wood','wood',182,9],
  ['siding','siding',194,6],
  ['roof','shingles',138,11],
  ['tile','tile',179,9],
  ['rug','fabric',164,6]
 ];
 const textures=[];
 function make(name,type,base,grain){
  const canvas=document.createElement('canvas');
  const res=['wood','siding','shingles','tile','fabric'].includes(type)?512:256;
  canvas.width=res;canvas.height=res;
  const ctx=canvas.getContext('2d',{alpha:false});
  const random=seededRandom('otw-surfaces-v1|'+name);
  ctx.fillStyle='rgb('+base+','+(base+2)+','+(base+2)+')';ctx.fillRect(0,0,res,res);
  // Fine mottling makes large surfaces read as material rather than flat color.
  for(let i=0;i<(res===512?5500:1450);i++){
   const x=random()*res,y=random()*res,size=.5+random()*5;
   const bright=Math.floor(base+(random()-.5)*grain*3);
   const alpha=.035+random()*.18;
   ctx.fillStyle='rgba('+bright+','+bright+','+bright+','+alpha+')';
   ctx.fillRect(x,y,size,size*.65);
  }
  if(type==='plaster'){
   ctx.strokeStyle='rgba(76,76,75,.14)';ctx.lineWidth=1;
   for(let y=25;y<256;y+=38){
    ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(256,y);ctx.stroke();
    for(let x=((y/38|0)%2)*45;x<256;x+=74){
     ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x,y+38);ctx.stroke();
    }
   }
   for(let i=0;i<38;i++){
    const x=random()*256,y=random()*256,r=3+random()*14;
    ctx.fillStyle='rgba(66,83,84,.035)';ctx.beginPath();ctx.ellipse(x,y,r,r*.36,random()*6,0,Math.PI*2);ctx.fill();
   }
  }else if(type==='steel'){
   for(let x=0;x<256;x+=18){
    ctx.fillStyle='rgba(66,66,66,.07)';ctx.fillRect(x,0,1.8,256);
    ctx.fillStyle='rgba(255,255,255,.085)';ctx.fillRect(x+3,0,1,256);
   }
   for(let i=0;i<34;i++){
    const y=random()*256,x=random()*256;
    ctx.fillStyle='rgba(103,67,48,.13)';ctx.fillRect(x,y,12+random()*27,1+random()*5);
   }
  }else if(type==='asphalt'){
   ctx.fillStyle='rgba(50,54,54,.05)';
   for(let i=0;i<85;i++){
    const x=random()*256,y=random()*256;
    ctx.beginPath();ctx.ellipse(x,y,1+random()*4,1+random()*2,random()*6,0,Math.PI*2);ctx.fill();
   }
   ctx.strokeStyle='rgba(73,69,69,.11)';ctx.lineWidth=.6;
   for(let i=0;i<12;i++){
    const x=random()*256,y=random()*256;
    ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x+random()*23,y+random()*15);ctx.stroke();
   }
  }
  if(type==='wood'){
   // Alternating flooring planks with end joints, bevel shadows and fine grain.
   for(let y=0;y<res;y+=54){
    ctx.fillStyle=(Math.floor(y/54)%3===1)?'rgba(93,70,44,.055)':'rgba(226,194,142,.035)';
    ctx.fillRect(0,y,res,53);
    ctx.fillStyle='rgba(50,44,36,.26)';ctx.fillRect(0,y,res,2);
    ctx.fillStyle='rgba(246,222,180,.18)';ctx.fillRect(0,y+3,res,1);
    const offset=(Math.floor(y/54)%2)*162;
    for(let x=-offset;x<res;x+=308){
     ctx.fillStyle='rgba(47,41,36,.18)';ctx.fillRect(x,y,2,54);
     ctx.fillStyle='rgba(242,209,174,.08)';ctx.fillRect(x+4,y+5,1,43);
    }
    for(let j=0;j<19;j++){
     const x=random()*res;
     ctx.fillStyle='rgba(47,37,30,.07)';ctx.fillRect(x,y+9+random()*32,20+random()*92,.7);
    }
   }
  }else if(type==='siding'){
   for(let y=0;y<res;y+=29){
    ctx.fillStyle='rgba(43,56,52,.17)';ctx.fillRect(0,y,res,3);
    ctx.fillStyle='rgba(235,233,215,.22)';ctx.fillRect(0,y+4,res,1.5);
    if((y/29)%4===0){
     const x=random()*res;
     ctx.fillStyle='rgba(49,62,55,.08)';ctx.fillRect(x,y+2,1.5,27);
    }
   }
   for(let j=0;j<25;j++){
    const x=random()*res,y=random()*res;
    ctx.fillStyle='rgba(51,64,55,.065)';ctx.fillRect(x,y,1+random()*42,2+random()*2);
   }
  }else if(type==='shingles'){
   const row=38,column=69;
   for(let y=0;y<res;y+=row){
    const offset=(Math.floor(y/row)%2)*column*.5;
    for(let x=-offset;x<res;x+=column){
     ctx.fillStyle='rgba(31,34,34,.20)';ctx.fillRect(x,y,column-2,row-1);
     ctx.fillStyle='rgba(198,199,188,.12)';ctx.fillRect(x+2,y+2,column-6,2);
     ctx.strokeStyle='rgba(30,34,35,.32)';ctx.lineWidth=1;
     ctx.strokeRect(x+1,y+1,column-2,row-2);
    }
   }
  }else if(type==='tile'){
   for(let y=0;y<res;y+=72)for(let x=0;x<res;x+=72){
    ctx.fillStyle='rgba(35,43,44,.18)';ctx.fillRect(x,y,72,72);
    ctx.fillStyle='rgba(214,218,209,.11)';ctx.fillRect(x+3,y+3,66,66);
    ctx.fillStyle='rgba(235,240,231,.07)';ctx.fillRect(x+5,y+5,62,1);
   }
  }else if(type==='fabric'){
   for(let i=0;i<res;i+=5){
    ctx.fillStyle='rgba(238,218,193,.085)';ctx.fillRect(0,i,res,1);
    ctx.fillStyle='rgba(54,45,39,.11)';ctx.fillRect(i,0,1,res);
   }
   ctx.strokeStyle='rgba(211,198,177,.16)';
   for(let inset=12;inset<51;inset+=13){ctx.lineWidth=2;ctx.strokeRect(inset,inset,res-2*inset,res-2*inset)}
  }
  const texture=new THREE.CanvasTexture(canvas);
  texture.wrapS=THREE.RepeatWrapping;texture.wrapT=THREE.RepeatWrapping;
  const tiling={steel:[3,2.2],wood:[2.0,2.0],siding:[2,2],shingles:[2.8,2.8],tile:[1.6,1.6],fabric:[1,1]};
  const repeat=tiling[type]||[2.2,2];
  texture.repeat.set(repeat[0],repeat[1]);
  texture.colorSpace=THREE.SRGBColorSpace;
  texture.anisotropy=4;
  texture.needsUpdate=true;
  textures.push(texture);
  return texture;
 }
 for(const [key,type,base,grain] of specs){
  if(materials[key]){materials[key].map=make(key,type,base,grain);materials[key].needsUpdate=true}
 }
 return {textures,dispose(){for(const texture of textures)texture.dispose()}};
}
