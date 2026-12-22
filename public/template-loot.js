const TABLES={
 supplies:[['scrap','Scrap',3],['bioflesh','Bioflesh',1],['rations','Rations',2]],
 industrial:[['alloy','Alloy fragments',4],['battery','Power cell',1],['scrap','Scrap',5]],
 technical:[['circuit','Circuit boards',2],['battery','Power cell',2],['bioflesh','Bioflesh',1]]
};
function randomFor(seed,id){
 let h=2166136261;
 for(const char of seed+':'+id)h=Math.imul(h^char.charCodeAt(0),16777619);
 return ()=>{h+=0x6D2B79F5;let t=Math.imul(h^(h>>>15),1|h);t^=t+Math.imul(t^(t>>>7),61|t);return ((t^(t>>>14))>>>0)/4294967296};
}
export function placeTemplateSlots(template,x,z,instanceId){
 if(!Number.isFinite(x)||!Number.isFinite(z)||typeof instanceId!=='string'||!instanceId)throw Error('Invalid template placement');
 return template.featureSlots.map(s=>({...s,id:instanceId+':'+s.id,position:[s.position[0]+x,s.position[1],s.position[2]+z],approach:[s.approach[0]+x,s.approach[1],s.approach[2]+z]}));
}
export function createFeatures(slots,seed){
 const ids=new Set();
 return slots.map(s=>{
  if(ids.has(s.id)||!s.id||!['loot','respawn','special'].includes(s.kind)||s.position?.length!==3||!s.position.every(Number.isFinite)||s.reservedSize?.length!==3||!s.reservedSize.every(n=>Number.isFinite(n)&&n>0)||!Number.isFinite(s.spawnChance)||s.spawnChance<0||s.spawnChance>1||!TABLES[s.lootTable])throw Error('Invalid reserved feature '+s.id);
  ids.add(s.id);const random=randomFor(String(seed),s.id),active=random()<s.spawnChance;
  const items=s.kind==='loot'?TABLES[s.lootTable].filter(()=>random()<.8).map(([id,name,max])=>({id,name,count:1+Math.floor(random()*max)})):[];
  if(s.kind==='loot'&&!items.length)items.push({id:'scrap',name:'Scrap',count:1});
  return {...s,active,items,taken:false};
 });
}
export function takeLoot(feature,inventory){
 if(feature.kind!=='loot'||!feature.active||feature.taken)return false;
 for(const item of feature.items)inventory[item.id]=(inventory[item.id]||0)+item.count;
 feature.items=[];feature.taken=true;return true;
}
export function featureInReach(position,direction,features,colliders){
 return features.filter(f=>f.active).map(f=>{
  const target={x:f.position[0],y:f.position[1]+.8,z:f.position[2]},v={x:target.x-position.x,y:target.y-position.y,z:target.z-position.z};
  const distance=Math.hypot(v.x,v.y,v.z);
  if(distance>3||Math.abs(f.position[1]-(position.y-1.7))>1||v.x*direction.x+v.y*direction.y+v.z*direction.z<distance*.35)return null;
  // Segment/AABB test prevents interaction through walls or other floors.
  for(const c of colliders){
   if(c.slotId===f.id)continue;
   let lo=0,hi=1;
   for(const [axis,min,max] of [['x',c.x-c.w/2,c.x+c.w/2],['y',c.yMin,c.yMax],['z',c.z-c.d/2,c.z+c.d/2]]){
    if(Math.abs(v[axis])<1e-8){if(position[axis]<min||position[axis]>max){hi=-1;break}}
    else{const a=(min-position[axis])/v[axis],b=(max-position[axis])/v[axis];lo=Math.max(lo,Math.min(a,b));hi=Math.min(hi,Math.max(a,b))}
   }
   if(lo<=hi&&hi>=0&&lo<=1)return null;
  }
  return {feature:f,distance};
 }).filter(Boolean).sort((a,b)=>a.distance-b.distance)[0]?.feature||null;
}
