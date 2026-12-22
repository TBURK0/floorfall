const STYLES={
 human:{label:'SURVIVOR REFUGE',detail:'Neutral survivors · do not fire',color:'#a6d9c3',variant:'refuge'},
 abandoned:{label:'ABANDONED',detail:'Evacuated · supplies are finite',color:'#a8b6bd',variant:'abandoned'},
 gang:{label:'GANG OCCUPIED',detail:'Armed defenders · approach with cover',color:'#e1a276',variant:'barricaded'},
 zombie:{label:'INFESTED',detail:'Infected inside · close-range danger',color:'#b8ca7c',variant:'quarantine'},
 robot:{label:'SECURITY LOCKDOWN',detail:'Automated defenses are active',color:'#9fbfe4',variant:'security'}
};
export function centerPresentation(center){return {...(center.status==='destroyed'?{label:'DESTROYED',detail:'Site lost · no active occupants',color:'#8e9599',variant:'destroyed'}:STYLES[center.occupation]||{label:'UNKNOWN OCCUPATION',detail:'Scout before entering',color:'#a8b6bd',variant:'unknown'}),id:center.id,name:center.name}}
export function createMatchCenters({THREE,scene,manifest,context}){
 const box=new THREE.BoxGeometry(1,1,1),steel=new THREE.MeshStandardMaterial({color:'#394951',roughness:.9,metalness:.25}),dark=new THREE.MeshStandardMaterial({color:'#253039',roughness:1});
 const groups=new Map(),label=document.createElement('section');label.id='match-center';label.hidden=true;label.setAttribute('aria-label','Current building occupation');label.innerHTML='<strong></strong><small></small>';context.append(label);
 function part(group,material,x,y,z,w,h,d){const m=new THREE.Mesh(box,material);m.position.set(x,y,z);m.scale.set(w,h,d);group.add(m);return m}
 function create(center,building){
  const v=centerPresentation(center),group=new THREE.Group(),glow=new THREE.MeshBasicMaterial({color:v.color});group.name='center-identity:'+center.id;group.userData.variant=v.variant;
  // Facade-mounted details stay outside doors, floor routes and reserved loot/chamber clearances.
  group.position.set(building.x+building.width/2-1.3,0,building.z+building.depth/2+.16);
  part(group,steel,0,2.2,0,1.7,1.3,.1);part(group,dark,0,2.2,.07,1.5,1.1,.06);
  part(group,glow,0,2.7,.12,1.3,.07,.04);
  if(v.variant==='refuge'){
   part(group,glow,0,2.2,.12,.12,.65,.05);part(group,glow,0,2.2,.13,.65,.12,.05);part(group,steel,0,3,0,1.9,.12,.65);
  }else if(v.variant==='barricaded'){
   for(const s of [-1,1]){const p=part(group,steel,s*.25,2.2,.16,.16,1.1,.12);p.rotation.z=s*.8}part(group,glow,0,1.35,.1,1.6,.1,.08);
  }else if(v.variant==='quarantine'){
   for(let i=0;i<4;i++){const p=part(group,glow,-.55+i*.36,2.15,.12,.1,.7,.05);p.rotation.z=-.4}part(group,dark,0,1.05,.03,.9,.6,.08);
  }else if(v.variant==='security'){
   part(group,steel,0,3.05,.2,.7,.3,.55);part(group,glow,0,3.05,.5,.45,.08,.06);for(const s of [-1,1])part(group,glow,s*.5,2.15,.12,.08,.6,.05);
  }else{
   group.children[2].visible=false;const plate=part(group,steel,.12,1.65,.13,1.3,.25,.08);plate.rotation.z=-.4;part(group,dark,-.5,1.2,.1,.06,1.4,.08);
  }
  scene.add(group);return {group,glow,occupation:center.occupation};
 }
 function render(state){
  const present=new Set();let nearest=null,distance=Infinity;
  for(const c of state.centers){
   const b=manifest.buildings.find(b=>(b.id||b.templateId)===c.id);if(!b)continue;present.add(c.id);let entry=groups.get(c.id);
  if(entry&&(entry.occupation!==c.occupation||entry.group.userData.variant!==centerPresentation(c).variant)){scene.remove(entry.group);entry.glow.dispose();groups.delete(c.id);entry=null}
   if(!entry){entry=create(c,b);groups.set(c.id,entry)}
   const [x,y,z]=state.me.position,d=Math.hypot(x-b.x,z-b.z);if(Math.abs(x-b.x)<=b.width/2+3&&Math.abs(z-b.z)<=b.depth/2+3&&y>=-6&&y<=b.height+3&&d<distance){nearest=c;distance=d}
  }
  for(const [id,e]of groups)if(!present.has(id)){scene.remove(e.group);e.glow.dispose();groups.delete(id)}
  label.hidden=!nearest||!state.me.alive||state.phase!=='playing';if(!label.hidden){const v=centerPresentation(nearest);label.dataset.center=nearest.id;label.dataset.variant=v.variant;label.style.borderColor=v.color;label.querySelector('strong').textContent=nearest.name+' · '+v.label;label.querySelector('small').textContent=v.detail}
 }
 return {render};
}
