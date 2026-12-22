import {generateMap,validateMapSchema} from './map-generator.js';
import {buildWorldBlueprint} from './world-blueprint.js';

const $=id=>document.getElementById(id);
const canvas=$('map'),ctx=canvas.getContext('2d',{alpha:false}),side=canvas.width;
let schema=null,current=null,worldPlan=null,hovered=null,selected=null,hoveredIndex=-1;
const readable=key=>String(key||'unknown').replace(/_/g,' ').replace(/\b\w/g,c=>c.toUpperCase());
const escapeHtml=v=>String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const mix=(a,b,t)=>{
 const rgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
 const va=rgb(a),vb=rgb(b);return '#'+va.map((v,i)=>Math.round(v+(vb[i]-v)*t).toString(16).padStart(2,'0')).join('');
};
const typeHash=s=>{let v=0;for(const c of s)v=Math.imul(v,31)+c.charCodeAt(0)|0;return Math.abs(v)};
function cellColor(t){
 if(t.water)return '#276a78';
 if(t.bridge)return '#a1a48e';
 if(t.terrain==='road')return t.roadClass==='local'?'#344751':'#263b46';
 if(t.terrain==='park')return t.ring==='capitol'?'#637362':'#4e7959';
 const ring=schema.rings.find(r=>r.id===t.ring);
 if(t.essential)return t.haunted?'#b778c2':'#e0b781';
 return mix(ring.color,'#162630',.40+(typeHash(t.building||'lot')%8)*.015);
}
function regionLines(){
 const cs=side/current.diameter;
 for(let i=schema.rings.length-1;i>=0;i--){
  const ring=schema.rings[i],radius=ring.maxRadius*cs;
  ctx.beginPath();ctx.arc(side/2,side/2,radius,0,Math.PI*2);
  ctx.setLineDash([5,8]);ctx.strokeStyle=mix(ring.color,'#c1dad8',.35)+'b4';ctx.lineWidth=1.4;ctx.stroke();ctx.setLineDash([]);
  const angle=-2.5+i*.46;
  ctx.textBaseline='middle';ctx.textAlign='center';ctx.fillStyle='#e6eadecc';ctx.font='bold 9px Consolas,monospace';
  ctx.fillText(ring.label.toUpperCase(),side/2+Math.cos(angle)*(radius-16),side/2+Math.sin(angle)*(radius-16));
 }
}
function paintMarker(site,cs,isSelected){
 const x=(site.tileMinX+site.tilesX*.5)*cs,z=(site.tileMinZ+site.tilesZ*.5)*cs;
 const core=site.type==='signal_core',beacon=site.type==='capitol_beacon';
 const color=site.haunted?'#e9a3fa':core?'#79e5f0':beacon?'#ffd19a':'#f6c07d';
 ctx.save();ctx.shadowBlur=isSelected?19:6;ctx.shadowColor=color;
 ctx.beginPath();ctx.arc(x,z,isSelected?7:5.6,0,Math.PI*2);ctx.fillStyle='#19232a';ctx.fill();ctx.lineWidth=2;ctx.strokeStyle=color;ctx.stroke();ctx.shadowBlur=0;
 if($('show-labels').checked){
  const tag=beacon?'B':core?'SC':site.haunted?'H':site.type.includes('landmark')?'★':'●';
  ctx.textAlign='center';ctx.textBaseline='middle';ctx.font='bold 9px Consolas,monospace';ctx.fillStyle=color;ctx.fillText(tag,x,z+.5);
 }
 ctx.restore();
}
function render(){
 if(!worldPlan||!schema)return;
 const n=current.diameter,cs=side/n;
 ctx.fillStyle='#0b141c';ctx.fillRect(0,0,side,side);
 const lines=$('show-grid').checked;
 for(const t of worldPlan.layout.tiles){
  if(!t)continue;
  const gap=lines?1.2:.65;
  ctx.fillStyle=cellColor(t);
  ctx.fillRect(t.x*cs+gap*.5,t.z*cs+gap*.5,cs-gap,cs-gap);
 }
 // Physically reserved multi-cell footprints are drawn on top of the base grid.
 for(const site of worldPlan.sites){
  if(site.tilesX*site.tilesZ<2&&!site.essential)continue;
  const active=!!(selected&&selected.siteId===site.id);
  ctx.strokeStyle=active?'#fff3d3':site.essential?'#e9c28d':site.type==='neighborhood_block'?'#9fb59f':'#c0d0ca9c';
  ctx.lineWidth=active?2.6:site.essential?2:1.1;
  ctx.strokeRect(site.tileMinX*cs+2,site.tileMinZ*cs+2,site.tilesX*cs-4,site.tilesZ*cs-4);
  if(site.type==='neighborhood_block'){
   ctx.fillStyle='#d5ead2a8';ctx.font='bold 9px Consolas,monospace';ctx.textAlign='center';ctx.fillText(site.buildings.length+'H',(site.tileMinX+site.tilesX*.5)*cs,(site.tileMinZ+site.tilesZ*.5)*cs+3);
  }
 }
 regionLines();
 for(const site of worldPlan.layout.critical)paintMarker(site,cs,!!(selected&&selected.siteId===site.id));
 const spawn=current.spawn,sx=(spawn.x+.5)*cs,sz=(spawn.z+.5)*cs;
 ctx.beginPath();ctx.moveTo(sx,sz-cs*.48);ctx.lineTo(sx+cs*.42,sz+cs*.35);ctx.lineTo(sx-cs*.42,sz+cs*.35);ctx.closePath();
 ctx.fillStyle='#eef7bd';ctx.strokeStyle='#0b1820';ctx.lineWidth=2;ctx.fill();ctx.stroke();
 const focus=selected||hovered;
 if(focus){ctx.strokeStyle='#f9f3e5';ctx.lineWidth=2.2;ctx.strokeRect(focus.x*cs+1,focus.z*cs+1,cs-2,cs-2)}
}
function describeTile(t){
 if(!t){$('cell-detail').innerHTML='<h2>Unexplored exterior</h2><p>This tile is outside the generated world disk.</p>';return}
 const site=t.siteId&&worldPlan.layout.getSite(t.siteId),ring=schema.rings.find(r=>r.id===t.ring);
 const terrain=t.water?'RIVER / WATER':t.bridge?'BRIDGE':t.terrain==='road'?(t.roadClass||'ROAD').toUpperCase():t.terrain==='park'?'PARK / OPEN SPACE':'DEVELOPED LOT';
 const label=site?readable(site.type):readable(t.building||terrain);
 const detail=site&&site.buildings.length?site.buildings.map(b=>b.name+' · '+b.floors+' FLOORS'+(b.basements?' + BASEMENT':'')).slice(0,5).join(', '):'PUBLIC OPEN SPACE';
 $('cell-detail').innerHTML='<h2>'+escapeHtml(label)+'</h2><p>'+escapeHtml(ring.description)+'</p>'
 +'<dl class="inspect-meta"><dt>DISTRICT</dt><dd>'+escapeHtml(ring.label)+'</dd>'
 +'<dt>GRID</dt><dd>'+t.x+', '+t.z+'</dd><dt>TERRAIN</dt><dd>'+escapeHtml(terrain)+'</dd>'
 +'<dt>PHYSICAL SITE</dt><dd>'+escapeHtml(site?site.tilesX+' × '+site.tilesZ+' TILES': 'UNASSIGNED')+'</dd>'
 +'<dt>STRUCTURES</dt><dd>'+escapeHtml(detail)+'</dd><dt>STATUS</dt><dd>'+escapeHtml(site?.essential?'GUARANTEED LANDMARK':site?.type==='neighborhood_block'?'RESIDENTIAL CLUSTER':t.bridge?'CROSSABLE BRIDGE':'PROCEDURAL')+'</dd></dl>';
}
function tileAtPointer(event){
 const r=canvas.getBoundingClientRect();
 const x=Math.floor((event.clientX-r.left)/r.width*current.diameter),z=Math.floor((event.clientY-r.top)/r.height*current.diameter);
 return worldPlan.layout.getTile(x,z);
}
canvas.addEventListener('mousemove',event=>{
 if(!current)return;const t=tileAtPointer(event),idx=t?t.z*current.diameter+t.x:-1;
 if(idx===hoveredIndex)return;
 hoveredIndex=idx;hovered=t;$('hover-coordinates').textContent=t?'CELL '+t.x+' / '+t.z:'OUT OF BOUNDS';
 if(!selected)describeTile(t);render();
});
canvas.addEventListener('mouseleave',()=>{hovered=null;hoveredIndex=-1;if(!selected)describeTile(null);render()});
canvas.addEventListener('click',event=>{
 if(!current)return;selected=tileAtPointer(event);describeTile(selected);
 for(const el of $('poi-list').querySelectorAll('.poi-row'))el.classList.toggle('active',!!selected&&selected.siteId===el.dataset.id);
 render();
});
function buildPOIList(){
 const root=$('poi-list');root.textContent='';
 const order={neighborhood:0,industrial:1,vertical:2,capitol:3};
 const sorted=[...worldPlan.layout.critical].sort((a,b)=>order[a.ring]-order[b.ring]||a.type.localeCompare(b.type));
 for(const site of sorted){
  const el=document.createElement('button');el.className='poi-row';el.dataset.id=site.id;
  const name=document.createElement('span'),dot=document.createElement('i');dot.className='poi-bullet';dot.style.background=site.type==='signal_core'?'#7fe4f4':site.haunted?'#e19afb':'#f5c581';
  name.append(dot,document.createTextNode(readable(site.type)+(site.haunted?' [HAUNT]':'')));
  const info=document.createElement('small');info.textContent=site.tilesX+'×'+site.tilesZ+' · '+site.ring.toUpperCase();
  el.append(name,info);
  el.addEventListener('click',()=>{
   selected=worldPlan.layout.getTile(Math.round(site.tileMinX+(site.tilesX-1)/2),Math.round(site.tileMinZ+(site.tilesZ-1)/2));
   hovered=null;hoveredIndex=-1;describeTile(selected);
   root.querySelectorAll('.poi-row').forEach(e=>e.classList.toggle('active',e===el));render();
  });
  root.append(el);
 }
 $('poi-total').textContent=sorted.length+' GUARANTEED';
}
function buildRingCards(){
 const root=$('ring-cards');root.textContent='';
 const ascending=[...schema.rings].reverse();
 for(const [i,ring] of ascending.entries()){
  const base=current.stats.counts[ring.id],modelCount=worldPlan.buildings.filter(b=>b.ring===ring.id).length;
  const siteCount=worldPlan.sites.filter(s=>s.ring===ring.id).length;
  const card=document.createElement('article');card.className='ring-card';
  const essential=ring.essential.reduce((n,e)=>n+e.count,0);
  const req=ring.essential.map(e=>e.count+'× '+readable(e.type)).join(' · ');
  const weights=ring.filler.map(e=>{
   const actual=base.buildings?100*(base.distribution[e.type]||0)/base.buildings:0;
   return '<div class="weight-item"><span>'+escapeHtml(readable(e.type))+'</span><b>'+e.percent+'% target</b>'
    +'<div class="weight-track"><span style="width:'+e.percent+'%;--weight-color:'+ring.color+'"></span></div>'
    +'<small>Zoned '+actual.toFixed(1)+'%</small></div>';
  }).join('');
  card.innerHTML='<header><span class="ring-index" style="border-color:'+ring.color+'">'+(i+1)+'</span><h3>'+escapeHtml(ring.label)+'</h3></header>'
   +'<div class="sub">'+escapeHtml(ring.description)+'</div>'
   +'<div class="quota"><strong>'+essential+' GUARANTEED · '+modelCount+' MODELS</strong>'+siteCount+' SITES · '+escapeHtml(req)+'</div>'
   +'<div class="weights-title">INITIAL ZONING WEIGHTS</div>'+weights;
  root.append(card);
 }
}
function generate(){
 if(!schema)return;
 const seed=$('seed').value.trim()||'outside-the-wall-001';
 try{current=generateMap(schema,seed);worldPlan=buildWorldBlueprint(current,seed)}
 catch(e){$('error').textContent='MAP ERROR: '+e.message;$('error').hidden=false;return}
 $('error').hidden=true;selected=null;hovered=null;hoveredIndex=-1;
 $('stat-pois').textContent=worldPlan.counters.essential;
 $('stat-cores').textContent=current.objectives.signalCoreIds.length;
 $('stat-buildings').textContent=worldPlan.counters.buildings.toLocaleString();
 $('stat-roads').textContent=Math.round(100*current.stats.reachableRoads/current.stats.totalRoadCells)+'%';
 const good=worldPlan.counters.essential===schema.objectives.approxSpecialPOIs;
 $('contract-status').classList.toggle('bad',!good);
 $('contract-status').textContent=good?
  'PASS · '+worldPlan.counters.multiBlock+' multi-block sites · '+worldPlan.counters.park+' park parcels · '+worldPlan.counters.water+' water cells · '+worldPlan.counters.bridge+' bridges · '+worldPlan.counters.housingBlocks+' housing blocks.':
  'WARNING · A mandatory landmark was not reserved.';
 buildPOIList();buildRingCards();describeTile(null);render();
}
$('generate').addEventListener('click',generate);
$('seed').addEventListener('keydown',e=>{if(e.key==='Enter')generate()});
$('shuffle').addEventListener('click',()=>{
 $('seed').value='city-'+Math.floor(Math.random()*0xFFFFFFFF).toString(36);
 generate();
});
$('explore-3d').addEventListener('click',()=>{location.href='index.html?world=1&seed='+encodeURIComponent($('seed').value.trim()||'outside-the-wall-001')});
$('download').addEventListener('click',()=>{
 if(!current||!worldPlan)return;
 const layout=worldPlan.layout;
 const data={map:current,landscape:{terrain:layout.tiles,sites:layout.sites,buildings:layout.buildings,terrainStats:layout.terrainStats}};
 const blob=new Blob([JSON.stringify(data,null,2)],{type:'application/json'});
 const uri=URL.createObjectURL(blob),a=document.createElement('a');a.href=uri;
 a.download='otw-world-'+current.seed.replace(/[^a-zA-Z0-9_-]/g,'-')+'.json';
 document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(uri),1000);
});
$('show-grid').addEventListener('change',render);
$('show-labels').addEventListener('change',render);
(async()=>{
 try{
  const response=await fetch('./map-schema.json');
  if(!response.ok)throw Error('HTTP '+response.status+' loading map-schema.json');
  schema=await response.json();validateMapSchema(schema);generate();
 }catch(e){$('error').textContent='GENERATOR FAILED TO LOAD: '+e.message;$('error').hidden=false;$('contract-status').textContent='ERROR · Schema unavailable';$('contract-status').classList.add('bad');console.error(e)}
})();
