// Match save/resume for the Floorfall server. Versioned JSON, written atomically (temp file then rename).
// Static geometry (walls, slots, seeded layout) is rebuilt from the manifest and seed; only mutable state is stored.
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const {FloorfallMatch,DATA}=require('./floorfall-match.cjs');
const SCHEMA_VERSION=2;
const MUTABLE=['now','phase','winner','reason','players','events','pending','components','corpses','drops','teams','npcs','combatEvents','combatSeq'];
// Absolute timestamps in the mutable state. On restore they move forward by the offline gap, so offline time is never played.
const TIME_KEYS=new Set(['invulnerableUntil','heatUntil','lastShot','reloadUntil','lastMove','lastSeen','lastHeld','attackAt','lastAttackAt','at']);

const record=value=>value!==null&&typeof value==='object'&&!Array.isArray(value);
const vector=value=>Array.isArray(value)&&value.length===3&&value.every(Number.isFinite);
function requireSave(ok){if(!ok)throw Error('Malformed match save; preserve the file for recovery')}
function itemCounts(items){return record(items)&&Object.entries(items).every(([item,n])=>Object.hasOwn(DATA.items,item)&&Number.isSafeInteger(n)&&n>=0)}
function validateMatch(data,match){
 requireSave(record(data)&&MUTABLE.every(k=>Object.hasOwn(data,k))&&Number.isFinite(data.createdAt)&&Number.isFinite(data.now));
 requireSave(['playing','finished'].includes(data.phase)&&record(data.players)&&Object.keys(data.players).length<=8&&record(data.teams));
 for(const key of ['events','pending','components','corpses','drops','npcs','combatEvents'])requireSave(Array.isArray(data[key]));
 requireSave(data.drops.length<=256&&Number.isSafeInteger(data.combatSeq)&&data.combatSeq>=0);
 for(const [id,p]of Object.entries(data.players))requireSave(record(p)&&p.id===id&&['blue','orange'].includes(p.team)&&Object.hasOwn(DATA.classes,p.classId)&&typeof p.alive==='boolean'&&vector(p.position)&&itemCounts(p.inventory)&&Number.isSafeInteger(p.seq)&&p.seq>=0);
 for(const team of ['blue','orange']){const t=data.teams[team];requireSave(record(t)&&itemCounts(t.stock)&&vector(t.position)&&Number.isFinite(t.crystal)&&t.crystal>=0&&record(t.core)&&vector(t.core.position))}
 for(const key of ['centers','crates','stations','entries']){
  requireSave(Array.isArray(data[key])&&data[key].length===match[key].length);
  const ids=new Set(match[key].map(x=>x.id));for(const saved of data[key]){requireSave(record(saved)&&ids.delete(saved.id));if(key==='crates')requireSave(itemCounts(saved.items));if(key==='entries')requireSave(typeof saved.opened==='boolean')}requireSave(ids.size===0);
 }
 for(const drop of data.drops)requireSave(record(drop)&&typeof drop.id==='string'&&vector(drop.position)&&itemCounts(drop.items)&&(drop.velocity===null||vector(drop.velocity)));
}

function serializeMatch(match){
 const out={schemaVersion:SCHEMA_VERSION,seed:match.seed,createdAt:match.createdAt,world:match.manifest.manifestId?'district':'yard',manifestId:match.manifest.manifestId||null,assetRevision:match.manifest.assetRevision||null};
 for(const k of MUTABLE)out[k]=match[k];
 out.centers=match.centers.map(c=>({id:c.id,occupation:c.occupation,status:c.status}));
 out.crates=match.crates.map(c=>({id:c.id,items:c.items}));
 out.stations=match.stations.map(s=>({...s}));
 out.entries=match.entries.map(e=>({id:e.id,opened:e.opened,openedBy:e.openedBy}));
 return JSON.parse(JSON.stringify(out));
}

// Shift every saved non-zero timestamp by delta milliseconds. Durations such as job.remaining are not touched.
function shiftTimes(value,delta){
 if(Array.isArray(value))return value.map(v=>shiftTimes(v,delta));
 if(value&&typeof value==='object'){
  for(const k of Object.keys(value)){const v=value[k];if(TIME_KEYS.has(k)&&typeof v==='number'&&v>0)value[k]=v+delta;else if(v&&typeof v==='object')shiftTimes(v,delta)}
 }
 return value;
}

// Offline clamp: the match resumes at resumeAt and the time between save and restore counts as zero.
// Jobs keep their remaining seconds, cooldowns keep their remaining time, and no lastSeen/lastMove gap kills or completes anything.
function restoreMatch(manifest,data,resumeAt=Date.now()){
 if(!data||data.schemaVersion!==SCHEMA_VERSION)throw Error('Unsupported match save version');
 if(data.world!==(manifest.manifestId?'district':'yard')||data.manifestId!==(manifest.manifestId||null)||data.assetRevision!==(manifest.assetRevision||null))throw Error('Saved world revision differs; preserve the save and restore its original assets');
 data=JSON.parse(JSON.stringify(data));
 const match=new FloorfallMatch(manifest,data.seed,data.createdAt);
 validateMatch(data,match);
 const delta=resumeAt-(data.now??resumeAt);
 for(const k of MUTABLE)if(data[k]!==undefined)match[k]=shiftTimes(data[k],delta);
 match.now=resumeAt;
 const byId=(list,id)=>list.find(x=>x.id===id);
 for(const saved of data.centers||[]){const c=byId(match.centers,saved.id);if(c){c.occupation=saved.occupation;c.status=saved.status}}
 for(const saved of data.crates||[]){const c=byId(match.crates,saved.id);if(c)c.items=saved.items}
 for(const saved of data.stations||[]){const s=byId(match.stations,saved.id);if(s)Object.assign(s,saved)}
 for(const saved of data.entries||[]){
  const e=byId(match.entries,saved.id);if(!e||!saved.opened)continue;
  e.opened=true;e.openedBy=saved.openedBy;
  match.solids=match.solids.filter(c=>c!==e.box);match.raySolids=match.raySolids.filter(c=>c!==e.box);
 }
 return match;
}

// Write to a temporary file in the same folder, then rename over the target. A crash leaves the previous save intact.
function saveAtomic(file,obj){
 fs.mkdirSync(path.dirname(file),{recursive:true});
 const tmp=file+'.'+process.pid+'.tmp';
 fs.writeFileSync(tmp,JSON.stringify(obj));
 fs.renameSync(tmp,file);
}

// Returns null when there is no save; throws on a corrupt or unknown-version save so a bad file is never silently discarded.
function loadState(file){
 if(!fs.existsSync(file))return null;
 const data=JSON.parse(fs.readFileSync(file,'utf8'));
 if(data.schemaVersion!==SCHEMA_VERSION)throw Error('Unsupported match save version in '+path.basename(file));
 requireSave(record(data.matches)&&Object.keys(data.matches).length<=32&&Array.isArray(data.sessions)&&data.sessions.length<=256&&Array.isArray(data.joinNonces)&&data.joinNonces.length<=2048);
 for(const [code,match]of Object.entries(data.matches))requireSave(/^[A-Z0-9]{1,8}$/.test(code)&&record(match)&&match.seed===code&&record(match.players));
 for(const key of ['sessions','joinNonces']){const ids=new Set();for(const entry of data[key]){requireSave(record(entry)&&/^[a-f0-9]{64}$/.test(entry.key)&&!ids.has(entry.key)&&record(data.matches[entry.code]?.players[entry.player]));ids.add(entry.key)}}
 return data;
}

module.exports={SCHEMA_VERSION,serializeMatch,restoreMatch,saveAtomic,loadState};
