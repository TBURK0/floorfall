const crypto=require('node:crypto');
const catalog=require('../public/assets/floorfall-buildings/district-templates/catalog.json');
const entries=require('../public/floorfall-data.json').entries;
const yard=require('../public/assets/floorfall-buildings/manifest.json');
const {applyCityInfill}=require('./city-infill.cjs');
const clone=value=>JSON.parse(JSON.stringify(value));
function buildDistrictManifest(seed){
 if(typeof seed!=='string'||!/^[A-Z0-9]{1,8}$/.test(seed))throw Error('Invalid district seed');
 const roll=key=>crypto.createHash('sha256').update(seed+':'+key).digest().readUInt32LE();
 const shuffle=ids=>ids.sort((a,b)=>roll('place:'+a)-roll('place:'+b)||(a<b?-1:a>b?1:0));
 // shortcut: one instance per template keeps existing station/slot IDs; namespace them before repeating prefabs.
 const locations={safehouse:[-144,-144],industrial_office:[144,144],capitol_beacon:[0,0]};
 const civic=['government_office','hospital','transit_hub','data_center','city_landmark'];
 const civicLots=[[-120,0],[0,-120],[120,-120],[120,0],[0,120]];
 shuffle(civic).forEach((id,i)=>locations[id]=civicLots[i]);
 const small=shuffle(Object.keys(catalog.templates).filter(id=>!Object.hasOwn(locations,id)));
 const smallLots=[];for(const [x,z]of [[-120,-120],[120,120],[-120,120]])for(const dx of [-24,24])for(const dz of [-24,24])if(![[...locations.safehouse],[...locations.industrial_office]].some(p=>p[0]===x+dx&&p[1]===z+dz))smallLots.push([x+dx,z+dz]);
 small.forEach((id,i)=>locations[id]=smallLots[i]);
 const manifest={schemaVersion:1,seed,assetRevision:catalog.assetRevision,buildings:[],colliders:[],fixtures:[],slots:[],entries:[],navigation:{ramps:[],platforms:[],holes:[],roofs:[]},bounds:{minX:-192,maxX:192,minZ:-192,maxZ:192},eyeHeight:yard.eyeHeight,playerRadius:yard.playerRadius,streets:{centers:[-180,-60,60,180],width:24,blockSize:96},provenance:yard.provenance};
 for(const id of Object.keys(catalog.templates).sort()){
  const t=catalog.templates[id],[x,z]=locations[id],position=p=>[p[0]+x,p[1],p[2]+z];
  const translate=part=>{const p=clone(part);if('x'in p)p.x+=x;if('z'in p)p.z+=z;if('z0'in p){p.z0+=z;p.z1+=z}for(const k of ['position','approach'])if(p[k])p[k]=position(p[k]);return p};
  manifest.buildings.push({id,templateId:id,name:t.name,x,z,width:t.width,depth:t.depth,height:t.height,floors:t.floors,basements:t.basements,floorHeight:t.floorHeight,gridSpan:t.gridSpan,entranceWidth:t.entranceWidth,entranceHeight:t.entranceHeight,landmarkHeight:t.landmarkHeight,spawn:position(t.spawn),templateAsset:t.asset,assetHash:t.assetHash,featureSlots:clone(t.slots)});
  manifest.colliders.push(...t.colliders.map((c,i)=>({...translate(c),id:id+':collider:'+i,buildingId:id})));
  manifest.slots.push(...t.slots.map(s=>({...translate(s),buildingId:id})));
  manifest.fixtures.push(...t.fixtures.map(f=>({...translate(f),buildingId:id})));
  for(const [kind,parts]of Object.entries(t.navigation))manifest.navigation[kind].push(...parts.map(p=>{
   if(kind!=='roofs')return {...translate(p),buildingId:id};
   return {...p,cross:p.cross+(p.axis==='x'?z:x),coord0:p.coord0+(p.axis==='x'?x:z),coord1:p.coord1+(p.axis==='x'?x:z),buildingId:id};
  }));
  for(const e of entries.filter(e=>e.building===id)){
   const old=yard.buildings.find(b=>b.templateId===id),box={...e.box,x:e.box.x-old.x+x,z:e.box.z-old.z+z,id:id+':entry:'+e.box.id};
   manifest.entries.push({...clone(e),buildingId:id,box,position:[box.x,box.yMin,box.z],colliderIds:[box.id]});
  }
 }
 const site=id=>manifest.buildings.find(b=>b.id===id),slot=id=>manifest.slots.find(s=>s.id===id),spawn=id=>{const p=site(id).spawn;return [p[0],0,p[2]+3]};
 const warehouse=site('small_warehouse');
 manifest.anchors={blueSpawn:spawn('safehouse'),orangeSpawn:spawn('industrial_office'),forge:slot('workshop-machine-control').position,charger:slot('data_center-control').position,beacon:slot('capitol_beacon-control').position,ascension:[warehouse.x,0,warehouse.z+warehouse.depth/2+8]};
 if(process.env.FLOORFALL_INFILL!=='0')applyCityInfill(manifest,seed);
 manifest.manifestId=crypto.createHash('sha256').update(JSON.stringify(manifest)).digest('hex').slice(0,24);
 return manifest;
}
module.exports={buildDistrictManifest};
