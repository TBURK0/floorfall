// Slice 1 of docs/crafting-and-upgrades.md: common materials, satchel, Workbench body mods.
// Slice 5: Jet Turbine -> Jet Pack (pack slot, air bursts), Gravity Lens -> Grav Boots (legs, air jumps).
// Slice 4: first rare (Overclocked Robot Core), Grip Claws (arms), Servo Exo-Frame (legs + arms).
export const MATERIALS=['scrap','wire','cell','spring','gel'];
export const RARES=['robotCore','jetTurbine','gravityLens'];
export const ITEMS=[...MATERIALS,...RARES];
export const ITEM_NAMES={robotCore:'OVERCLOCKED ROBOT CORE',jetTurbine:'JET TURBINE',gravityLens:'GRAVITY LENS'};
export const SATCHEL_SIZE=12;
export const CLING_SECONDS=2;
export const MODS=Object.freeze({
 springLegs:{name:'SPRING LEGS',slot:'legs',cost:{spring:2,scrap:1},stats:{jump:1.25},desc:'+25% jump',charged:{jump:1.5},chargedDesc:'+50% jump'},
 sprintServos:{name:'SPRINT SERVOS',slot:'legs',cost:{spring:1,wire:1,cell:1},stats:{sprint:1.15},desc:'+15% sprint',charged:{sprint:1.3},chargedDesc:'+30% sprint'},
 plateArmor:{name:'PLATE ARMOR',slot:'torso',cost:{scrap:3},stats:{armor:.25,speed:.95},desc:'-25% damage, -5% speed',charged:{armor:.25},chargedDesc:'-25% damage, no speed penalty'},
 gripClaws:{name:'GRIP CLAWS',slot:'arms',cost:{scrap:2,spring:1},stats:{cling:CLING_SECONDS},desc:'2s wall-cling per airtime',charged:{cling:Infinity},chargedDesc:'infinite wall-cling'},
 jetPack:{name:'JET PACK',slot:'pack',cost:{jetTurbine:1,cell:2},stats:{jetBursts:3},desc:'3 midair thrust bursts, refill on landing',charged:{jetBursts:5},chargedDesc:'5 bursts'},
 gravBoots:{name:'GRAV BOOTS',slot:'legs',cost:{gravityLens:1,spring:2},stats:{airJumps:1},desc:'double jump',charged:{airJumps:2,jump:1.15},chargedDesc:'triple jump, +15% jump'},
 servoExo:{name:'SERVO EXO-FRAME',slots:['legs','arms'],cost:{robotCore:1,scrap:3,cell:1},stats:{speed:1.3},desc:'+30% speed · fills legs + arms',charged:{speed:1.5},chargedDesc:'+50% speed'}
});
export function createSatchel(){return Object.fromEntries(ITEMS.map(m=>[m,0]))}
export function satchelCount(s){return ITEMS.reduce((n,m)=>n+s[m],0)}
export function addMaterial(s,m){if(satchelCount(s)>=SATCHEL_SIZE)return false;s[m]++;return true}
export function canCraft(s,id){return Object.entries(MODS[id].cost).every(([m,n])=>s[m]>=n)}
// Slice 3: a charged mod is stored as "<id>+" so it survives Loot Bags unchanged.
export const isCharged=v=>v.endsWith('+'),baseId=v=>v.replace(/\+$/,'');
export const slotsOf=id=>MODS[baseId(id)].slots??[MODS[baseId(id)].slot];
// Equipping into an occupied slot scraps the old mod (all slots it filled): choosing legs is a real choice.
export function craftMod(s,body,id){if(!canCraft(s,id))return false;for(const [m,n] of Object.entries(MODS[id].cost))s[m]-=n;for(const slot of slotsOf(id))if(body[slot])clearMod(body,baseId(body[slot]));for(const slot of slotsOf(id))body[slot]=id;return true}
export function clearMod(body,id){for(const k of Object.keys(body))if(baseId(body[k])===id)delete body[k]}
// One slot per equipped mod, so a two-slot mod is listed once (Forge, HUD).
export function uniqueSlots(body){const seen=new Set(),out=[];for(const k of Object.keys(body)){const id=baseId(body[k]);if(!seen.has(id)){seen.add(id);out.push(k)}}return out}
export function bodyStats(body){
 const out={speed:1,sprint:1,jump:1,armor:0,cling:0,jetBursts:0,airJumps:0},seen=new Set();
 for(const v of Object.values(body)){
  if(seen.has(baseId(v)))continue;seen.add(baseId(v));
  const mod=MODS[baseId(v)];if(!mod)continue;const st=isCharged(v)?mod.charged:mod.stats;
  for(const k in st){if(k==='armor')out.armor+=st.armor;else if(k==='cling'||k==='jetBursts'||k==='airJumps')out[k]=Math.max(out[k],st[k]);else out[k]*=st[k]}
 }
 return out;
}
export const BASIC_BODY_SPEED=.85;
// Slice 2: death strips you. Everything drops in a Loot Bag; half your crystal is lost.
export function dropLootBag(s,body,crystal){
 const bag={materials:{...s},mods:{...body},crystal:Math.floor(crystal.level/2)};
 for(const m of ITEMS)s[m]=0;for(const k in body)delete body[k];crystal.level=0;crystal.heat=0;
 return bag;
}
// Takes what fits; a multi-slot mod goes back only when every slot it needs is free.
export function lootBag(bag,s,body,crystal){
 for(const m of ITEMS)while(bag.materials[m]>0&&addMaterial(s,m))bag.materials[m]--;
 for(const [slot,id] of Object.entries(bag.mods)){
  if(body[slot])continue;
  const slots=slotsOf(id);if(slots.some(x=>body[x]))continue;
  for(const x of slots){body[x]=id;delete bag.mods[x]}
 }
 // Only the crystal that fits moves; the rest stays in the bag instead of vanishing.
 const moved=Math.max(0,Math.min(100-crystal.level,bag.crystal));crystal.level+=moved;bag.crystal-=moved;
 return ITEMS.every(m=>!bag.materials[m])&&!Object.keys(bag.mods).length&&!bag.crystal;
}
export const CHARGE_COST=20,SHARD_VALUE=5;
export function modName(v){return (isCharged(v)?'CHARGED ':'')+MODS[baseId(v)].name}
// Charging applies to every slot the mod fills.
export function chargeMod(body,slot,crystal){const v=body[slot];if(!v||isCharged(v)||crystal.level<CHARGE_COST)return false;crystal.level-=CHARGE_COST;for(const k of Object.keys(body))if(body[k]===v)body[k]=v+'+';return true}
